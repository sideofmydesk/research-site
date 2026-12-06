# Cross-posting to DEV and Hashnode

`.github/workflows/crosspost.yml` posts each edition's `crosspost.md` verbatim to DEV and to the
Hashnode publication `sideofmydesk-research.hashnode.dev`, with the canonical URL set to
`https://research.sideofmydesk.com/edition-N/`.

- **When:** a push to `main` that adds `edition-N/crosspost.md`, or Run workflow by hand.
- **Title and tags:** `edition-N/crosspost.json` (`title`, up to 4 lowercase `tags`). Without it,
  the title comes from `index.html` and the tags are `ai, devtools, research`.
- **Safe re-runs:** a site that already has a post with the same canonical URL is skipped.
- **Waits for the page:** nothing is posted until the edition page answers 200.
- **Kill switch:** a push only publishes while the repository variable `CROSSPOST_ENABLED` is
  `true`. Otherwise it is a dry run. Pull requests never see the secrets.

Secrets (Settings > Secrets and variables > Actions), entered by Ian:

| Secret | Where it comes from |
|---|---|
| `DEV_API_KEY` | dev.to > Settings > Extensions > DEV Community API Keys |
| `HASHNODE_TOKEN` | hashnode.com > Account settings > Developer > Personal Access Token |

Hacker News and Reddit stay manual.
