*Originally published at [Side Of My Desk™ Research](https://research.sideofmydesk.com/edition-2/).*

## What I asked

Several dashboards now run many Claude Code agents at once. Do they build working software faster than one plain session? Do they cost more? Does the code come out different?

## What I did

I picked three tools and ran each one against plain Claude Code as a control:

- **Agent Teams**, the experimental switch built into Claude Code 2.1.330 (`CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1`). In that version it started named background helpers, one per app, not a team with a shared task list. I kept the switch's name.
- **Gas Town**, an open-source system where a Mayor hands work to worker agents called polecats.
- **Orchestrator.inc** 0.15.3, a desktop app with an orchestrator and worker agents. Its round 2 run picked up Claude Code 2.1.332.

Each tool got the same prompt: build three apps from the Web-Bench benchmark in one repository, at the same time. The apps were fastify-react, zustand and table. That is 61 tasks and 245 hidden browser tests. Each task was its own commit and added a line to one shared CHANGELOG.md, to force merge conflicts.

Every session used Sonnet 5.5 in auto mode, with nobody approving anything. Each run had a cap of $5 or 90 minutes (Gas Town got $10 in round 2). The agents never saw the hidden tests. I ran everything twice: round 1 on Nov 21 to 23 and round 2 on Nov 25 to 26, 2026.

I scored tests passed, minutes from prompt to done, cost, and code quality from free static tools.

## What I found

Two of the three tools finished faster than plain Claude Code and passed about as many tests, but cost more. Gas Town did not finish in either round.

Round 2 results:

| Tool | Tests passed (of 245) | Minutes | Speed vs control | Cost | Cost per passing test |
|---|---|---|---|---|---|
| Claude Code (control) | 234 | 15.8 | 1.00x | $2.13 | $0.0091 |
| Agent Teams | 236 | 11.0 | 1.44x | $3.44 | $0.0146 |
| Orchestrator.inc | 234 | 8.1 | 1.95x | $2.60 | $0.0111 |
| Gas Town | 57 | stopped at 91.1 | 0.17x | $6.28 | $0.1101 |

![Minutes from prompt to done for each tool in both rounds; Gas Town's bars show when it was stopped](https://research.sideofmydesk.com/edition-2/figures/fig-01-minutes.png)

In round 1 Agent Teams was fastest, at 10.2 minutes against the control's 20.4. Gas Town hit its $5 cap at 34.0 minutes with 77 tests passing.

The pass rate did not separate the three tools that finished. They landed between 230 and 236 tests in both rounds.

![Hidden tests passed out of 245 for each tool in both rounds](https://research.sideofmydesk.com/edition-2/figures/fig-02-tests-passed.png)

Cost per passing test did separate them. Plain Claude Code was cheapest in both rounds.

![Cost per passing test in US dollars for each tool in both rounds](https://research.sideofmydesk.com/edition-2/figures/fig-03-cost-per-passing-test.png)

All three tools split the work the same way: one builder per app, each in its own git worktree. Where they differed was the cost of supervision and how finished work reached main. The planner's share of the bill was 4% to 10% for Agent Teams and Orchestrator.inc, and 53% to 56% for Gas Town, where several supervising sessions watch the builders.

![Share of each run's cost spent on planning and supervision](https://research.sideofmydesk.com/edition-2/figures/fig-04-planner-share.png)

Gas Town merged its first batch of work and then stalled with work waiting: about 15 minutes in round 1 and about 55 minutes in round 2. It left 11 and then 15 finished task commits unmerged.

The code looked much the same from every tool that finished: 3,060 to 3,376 lines, mean cyclomatic complexity near 2, no file over 300 lines. Agent Teams had the fewest code smells in both rounds. No tool wrote any tests of its own, because the prompt did not ask for them.

## What each tool does well

- **Agent Teams** needs one setting and nothing to install. It finished both rounds without help, and its lead resolved the two CHANGELOG conflicts it hit in round 1.
- **Orchestrator.inc** finished both rounds without help and never made a merge commit: its workers rebased and fast-forwarded. In round 1 it noticed a missing table task commit and had it added.
- **Gas Town** left no conflicts and broke nothing on main in the work it did merge. Its design aims at long-running work across many agents, and a 90-minute race is a narrow test of that.
- **Plain Claude Code** was the cheapest per passing test in both rounds and broke main only once, for 90 seconds.

## What a team should take from it

If wall-clock time matters, the two tools that finished ran 1.2x to 2.0x faster than plain Claude Code in these runs, at 1.2x to 1.6x the cost. If the bill matters more, one plain session is hard to beat. Before you choose, watch how a tool merges work, because that is where these tools differed most.

## Limits

- This is a small study: two runs per tool on one machine. It can show large gaps, not small ones. Orchestrator.inc's own two runs differed by more than a factor of two in time.
- Effort was not pinned. The session logs show Gas Town at high, Orchestrator.inc's planner at high and its workers at medium, and the others at medium, which is Claude Code's default. Some of the speed and cost gaps may come from that.
- Orchestrator.inc's round 2 run used Claude Code 2.1.332. Every other run used 2.1.330.
- In this Claude Code version the Agent Teams switch made named background subagents, not a team with shared tasks or messages.
- Gas Town needed a workaround for a known issue (gastown issue 4220). Its stalls happened inside its own scheduler, with nobody touching it.
- Orchestrator.inc bills as Agent SDK usage; the others bill as interactive Claude Code. The cost columns are my watcher's estimates at the same rates, within about 2% of the Console totals.
- fastify-react tops out at 89 of 91 tests because of a spec flaw.
- Not measured yet: an interface scorecard, a blind design review, and repeated runs for reliability.

## What to do next

Run more rounds with effort pinned, add a mid-run change of spec, and score each interface by hand.

## Where to read more

- Edition page: https://research.sideofmydesk.com/edition-2/
- Paper (PDF): https://research.sideofmydesk.com/edition-2/michel-2026-multi-agent-dashboards.pdf
- Harness, prompts and results: https://github.com/sideofmydesk/agentic-dashboards-eval

**How AI was used.** This study was done with a great deal of help from Claude Code, Anthropic's AI coding tool. Under my direction, it wrote the testing programs, set up and ran the tools, did the analysis, searched for earlier work, and drafted the paper. I made the design choices, did the steps in each tool's interface that needed a person, and am responsible for what the paper says. One of the tools tested, the control, the model every tool ran on, and the assistant that helped all come from one company. Keep that in mind.

**Funding.** The runs cost about $45, paid partly from promotional API credit that Anthropic granted to my account and partly from credit I bought. Apart from that credit and my own Anthropic subscription, I have no financial tie to Anthropic, and none to the makers of Gas Town or Orchestrator.inc. None of them had any part in this work.

Independent work by Side Of My Desk™ LLC; views are my own, not my employer's.
