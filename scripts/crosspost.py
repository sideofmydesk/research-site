#!/usr/bin/env python3
"""Cross-post a research edition to DEV and Hashnode, canonical to research.sideofmydesk.com.

Usage: crosspost.py EDITION_DIR [--mode dry-run|publish]

Reads EDITION_DIR/crosspost.md (posted verbatim) and EDITION_DIR/crosspost.json:
  {"title": "...", "tags": ["ai", "devtools", "research", "<topic>"]}
If crosspost.json is missing, the title comes from EDITION_DIR/index.html's <title> (text
before " | ") and the tags default to ai, devtools, research.

Each site is skipped when a post with the same canonical URL already exists, so re-runs are safe.
Secrets come from the environment: DEV_API_KEY, HASHNODE_TOKEN. Stdlib only.
"""
from __future__ import annotations

import argparse
import html
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from dataclasses import dataclass
from pathlib import Path

SITE = "https://research.sideofmydesk.com"
DEV_API = "https://dev.to/api"
HASHNODE_API = "https://gql.hashnode.com"
HASHNODE_HOST = "sideofmydesk-research.hashnode.dev"
DEFAULT_TAGS = ["ai", "devtools", "research"]
USER_AGENT = "somd-research-crosspost/1.0"
EDITION_RE = re.compile(r"^edition-[0-9]+$")
TAG_RE = re.compile(r"^[a-z0-9]{1,30}$")


class CrosspostError(Exception):
    """A problem that must fail the run."""


@dataclass(frozen=True)
class Edition:
    slug: str
    title: str
    tags: list[str]
    body: str

    @property
    def canonical_url(self) -> str:
        return f"{SITE}/{self.slug}/"


def load_edition(edition_dir: Path) -> Edition:
    slug = edition_dir.name
    if not EDITION_RE.match(slug):
        raise CrosspostError(f"{slug} is not an edition folder (edition-N)")
    body_path = edition_dir / "crosspost.md"
    if not body_path.is_file():
        raise CrosspostError(f"{body_path} is missing")
    body = body_path.read_text(encoding="utf-8")
    if not body.strip():
        raise CrosspostError(f"{body_path} is empty")

    meta_path = edition_dir / "crosspost.json"
    meta = json.loads(meta_path.read_text(encoding="utf-8")) if meta_path.is_file() else {}
    title = (meta.get("title") or _title_from_index(edition_dir)).strip()
    if not title:
        raise CrosspostError(f"no title for {slug}: add crosspost.json")
    tags = meta.get("tags") or list(DEFAULT_TAGS)
    if len(tags) > 4:
        raise CrosspostError("DEV allows at most 4 tags")
    bad = [t for t in tags if not TAG_RE.match(t)]
    if bad:
        raise CrosspostError(f"tags must be lowercase letters and digits: {bad}")
    return Edition(slug=slug, title=title, tags=tags, body=body)


def _title_from_index(edition_dir: Path) -> str:
    index = edition_dir / "index.html"
    if not index.is_file():
        return ""
    match = re.search(r"<title>(.*?)</title>", index.read_text(encoding="utf-8"), re.S)
    return html.unescape(match.group(1)).split(" | ")[0].strip() if match else ""


def reply_excerpt(raw: bytes, limit: int = 300) -> str:
    """A short, single-line excerpt of a site's reply, with any secret masked."""
    text = re.sub(r"\s+", " ", raw.decode(errors="replace")).strip()[:limit]
    for name in ("DEV_API_KEY", "HASHNODE_TOKEN"):
        secret = os.environ.get(name)
        if secret:
            text = text.replace(secret, "***")
    return text or "(blank)"


def http_json(url: str, *, method: str = "GET", headers: dict | None = None,
              payload: dict | None = None, attempts: int = 3) -> object:
    data = json.dumps(payload).encode() if payload is not None else None
    hdrs = {"User-Agent": USER_AGENT, "Accept": "application/json"}
    if data is not None:
        hdrs["Content-Type"] = "application/json"
    hdrs.update(headers or {})
    for attempt in range(1, attempts + 1):
        req = urllib.request.Request(url, data=data, headers=hdrs, method=method)
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                raw = resp.read()
                if not raw:
                    return None
                try:
                    return json.loads(raw)
                except json.JSONDecodeError as err:
                    raise CrosspostError(
                        f"{method} {url} -> HTTP {resp.status} "
                        f"({resp.headers.get('Content-Type', 'no content type')}) "
                        f"from {resp.geturl()}, not JSON: {reply_excerpt(raw)}") from err
        except urllib.error.HTTPError as err:
            retryable = err.code == 429 or err.code >= 500
            if not retryable or attempt == attempts:
                detail = err.read().decode(errors="replace")[:300]
                raise CrosspostError(f"{method} {url} -> HTTP {err.code}: {detail}") from err
        except urllib.error.URLError as err:
            if attempt == attempts:
                raise CrosspostError(f"{method} {url} -> {err.reason}") from err
        time.sleep(10 * attempt)
    raise AssertionError("unreachable")


def wait_for_live(url: str, *, tries: int = 20, delay: int = 30) -> None:
    """The edition page must be live before anything points at it."""
    for _ in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT}, method="HEAD")
            with urllib.request.urlopen(req, timeout=30) as resp:
                if resp.status == 200:
                    return
        except urllib.error.URLError:
            pass
        time.sleep(delay)
    raise CrosspostError(f"{url} is not live yet; nothing was posted")


class Dev:
    name = "DEV"

    def __init__(self, api_key: str):
        self._headers = {"api-key": api_key}

    def find(self, canonical_url: str) -> str | None:
        page = 1
        while True:
            items = http_json(f"{DEV_API}/articles/me/all?per_page=100&page={page}",
                              headers=self._headers)
            for item in items or []:
                if item.get("canonical_url") == canonical_url:
                    return item.get("url")
            if not items or len(items) < 100:
                return None
            page += 1

    def publish(self, ed: Edition) -> str:
        result = http_json(f"{DEV_API}/articles", method="POST", headers=self._headers, payload={
            "article": {"title": ed.title, "body_markdown": ed.body, "published": True,
                        "tags": ed.tags, "canonical_url": ed.canonical_url}})
        return result["url"]


class Hashnode:
    name = "Hashnode"

    def __init__(self, token: str):
        self._headers = {"Authorization": token}
        self._publication_id: str | None = None

    def _gql(self, query: str, variables: dict) -> dict:
        result = http_json(HASHNODE_API, method="POST", headers=self._headers,
                           payload={"query": query, "variables": variables})
        if result.get("errors"):
            raise CrosspostError(f"Hashnode: {result['errors'][0].get('message')}")
        return result["data"]

    def find(self, canonical_url: str) -> str | None:
        after = None
        while True:
            data = self._gql(
                """query($host: String!, $after: String) {
                     publication(host: $host) { id
                       posts(first: 50, after: $after) {
                         edges { node { url canonicalUrl } }
                         pageInfo { hasNextPage endCursor } } } }""",
                {"host": HASHNODE_HOST, "after": after})
            pub = data["publication"]
            if pub is None:
                raise CrosspostError(f"Hashnode publication {HASHNODE_HOST} not found")
            self._publication_id = pub["id"]
            for edge in pub["posts"]["edges"]:
                if (edge["node"].get("canonicalUrl") or "").rstrip("/") == canonical_url.rstrip("/"):
                    return edge["node"]["url"]
            if not pub["posts"]["pageInfo"]["hasNextPage"]:
                return None
            after = pub["posts"]["pageInfo"]["endCursor"]

    def publish(self, ed: Edition) -> str:
        if self._publication_id is None:
            self.find(ed.canonical_url)
        data = self._gql(
            """mutation($input: PublishPostInput!) { publishPost(input: $input) { post { url } } }""",
            {"input": {"title": ed.title, "contentMarkdown": ed.body,
                       "publicationId": self._publication_id,
                       "originalArticleURL": ed.canonical_url,
                       "tags": [{"slug": t, "name": t} for t in ed.tags]}})
        return data["publishPost"]["post"]["url"]


def run(ed: Edition, sites: list, *, publish: bool) -> list[str]:
    lines = [f"Edition: {ed.slug}", f"Title: {ed.title}", f"Tags: {', '.join(ed.tags)}",
             f"Canonical: {ed.canonical_url}"]
    if publish:
        wait_for_live(ed.canonical_url)
    for site in sites:
        existing = site.find(ed.canonical_url)
        if existing:
            lines.append(f"{site.name}: already posted, skipped ({existing})")
        elif publish:
            lines.append(f"{site.name}: posted {site.publish(ed)}")
        else:
            lines.append(f"{site.name}: dry run, would post")
    return lines


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("edition_dir", type=Path)
    parser.add_argument("--mode", choices=["dry-run", "publish"], default="dry-run")
    args = parser.parse_args(argv)
    try:
        ed = load_edition(args.edition_dir)
        sites = []
        dev_key, hn_token = os.environ.get("DEV_API_KEY"), os.environ.get("HASHNODE_TOKEN")
        if dev_key:
            sites.append(Dev(dev_key))
        if hn_token:
            sites.append(Hashnode(hn_token))
        if args.mode == "publish" and len(sites) < 2:
            raise CrosspostError("DEV_API_KEY and HASHNODE_TOKEN must both be set to publish")
        for line in run(ed, sites, publish=args.mode == "publish"):
            print(line)
        if not sites:
            print("No API secrets set: checked the edition files only.")
    except CrosspostError as err:
        print(f"::error::{err}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
