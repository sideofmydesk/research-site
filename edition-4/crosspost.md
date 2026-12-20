*Originally published at [Side Of My Desk™ Research](https://research.sideofmydesk.com/edition-4/).*

## What I asked

People keep reporting AI progress on the Erdős problems. I wanted to see what one AI agent does with a handful of them when the rules are strict and every step is logged.

## What I did

I picked five open problems from erdosproblems.com: #647, #710 with #711, #661, #7 and #634. An AI coding agent (Claude, running in Claude Code) got one session per problem on a 4-core cloud machine, a one-page brief each, and one rule above all: nothing may be called a proof unless a proof assistant or an independent derivation backs it. Later sessions checked parts of two problems in the Lean proof assistant, and a final session audited that Lean.

## What came back

| Problem | What came back | New? |
| --- | --- | --- |
| #647, a divisor puzzle | No solution up to 10^12, by three cross-checked programs | No: a reproduction of a June 2026 search |
| #710 / #711, multiples in a short interval | Exact f(n) for every n up to 100,000,000; the published table stops at 10,000 | Values past 10,000 not found anywhere else; no theorem |
| #661, distances between two point sets | 1,689 configurations counted exactly up to n = 100,000; no family trends to zero | No: a negative survey |
| #7, odd covering systems | Lean-checked: any odd covering needs lcm above 218,243,024 | No: an earlier public Lean result, from 2 November, is about 7 times bigger |
| #634, a triangle cut into congruent triangles | A triangle (18, 21, 24) cut into 63 triangles (2, 3, 4) | No: found earlier by Vico Bonfioli |

Nothing was solved, and nothing here is new mathematics.

![Problem #7: lower bounds on the lcm of an odd covering system](https://research.sideofmydesk.com/edition-4/figures/fig-01-odd-covering-bounds.png)

For #7, the agent's SAT encoding stalled near N = 5,000, so it switched to a one-line counting bound and a short symmetric search, and ruled out every lcm up to 10^8. A later session proved the counting bound in Lean and pushed the checked bound to 218,243,024. The audit rebuilt it from scratch and replayed it through a second checker. But the counting bound is equation (1.2) of Zhi-Wei Sun's 2006 paper, and a public repository had proved 10^8 for the same statement two days before our Lean session. I built that repository and confirmed its theorem.

*Correction, 20 December 2026:* after publishing, I found an earlier public Lean repository by Ryan Wu, dated 2 November, with a kernel-checked bound of 1,527,701,175. That is about 7 times ours, and it formalizes the same counting bound. So our #7 bound is a smaller reproduction, not a step forward. The first version of this post said otherwise.

For #710, a different algorithm from the one in my brief reached n = 100,000,000 in 24 minutes on one core: f(10^8) = 276,630,465. Values up to n = 1,000 were later checked in Lean. Which growth law wins is still open; the data mildly favour n√(log n).

![f(n) against the two textbook growth shapes](https://research.sideofmydesk.com/edition-4/figures/fig-02-f-of-n-ratios.png)

For #634, the search also found no tiling for twelve values of N up to 60 that no paper the agent could read ruled out. A last check before release found a Bonfioli repository from 1 November that already claims the answer for every N up to 200, partly in Lean. So that part is a reproduction too.

## What I learned

- **Its best habit was checking what was already known, first.** Two of my five briefs were out of date. Each time, the agent found out in its first few turns and told me, instead of handing me an old result as a new one.
- **The good results came from not following my plan.** A new algorithm and a counting argument each took a number from 10^4 to 10^8. Where it did exactly what I wrote, I got a reproduction.
- **Cross-checks caught wrong ideas, not wrong code.** Programs almost never disagreed. The checks caught a family of configurations that broke the problem's rules, a candidate list cut off too early, and a constant off by a factor of two.
- **Don't trust its estimates or its memory.** It predicted hours for a five-second job and over-estimated its own cost by up to five times. It flagged or caught each of these itself.
- **Access was the bottleneck.** It could not read the problem pages, could not read past the first part of long papers, and never read GitHub, where two of the earlier results that undercut this work were.
- **Machine-checking is the expensive part.** The five problem sessions came to $63.94 of API-equivalent usage. The Lean sessions came to $256.45, about four times as much, and every checked result was known in kind.

## Limits

- No specialist has read any of it, and nothing is refereed.
- The problem pages could not be read, so no problem's status was checked at its source.
- Every program, checker and proof was written by one AI model family, so independent implementations may share a misconception.
- One run per problem, with no comparison with another model.
- "Not found" is not "new": the agent searched arXiv and OEIS through a summarising tool.
- The code, Lean proofs and run records will be published once they have been checked for secrets.

## Read more

- [The edition page](https://research.sideofmydesk.com/edition-4/)
- [The full paper on Zenodo](https://doi.org/10.5281/zenodo.25462962)

The subject of this edition is an AI agent, so the AI did most of the work: Claude in Claude Code ran the five sessions, wrote every program, checker and Lean proof, audited the Lean, searched for earlier work, and drafted the paper and this post. I chose the problems, wrote the briefs, approved the Lean statement for #7 in advance, decided what to publish, and am responsible for what it says. The agent, the checkers and the assistant that helped all come from one company. Readers should keep that in mind.

Self-funded by Side Of My Desk™ LLC. The sessions ran on a Claude subscription, so the dollar figures are API-equivalent usage, not money paid. No external funding or sponsorship.

Independent work by Side Of My Desk™ LLC; views are my own, not my employer's.
