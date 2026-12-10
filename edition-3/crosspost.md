*Originally published at [Side Of My Desk™ Research](https://research.sideofmydesk.com/edition-3/).*

## What I asked

Some say AI proofs are long and tangled; others say the best are as clean as a mathematician's. When a frontier AI model writes a proof of a theorem people already solved, is it longer and harder to follow than the human proof? And is a clean answer just memory?

## What I did

I picked 24 theorems with short published human proofs: six famous results, the same six disguised as everyday puzzles, six olympiad problems set after July 2026, and six research lemmas posted after July 2026.

Three Claude models (Fable 5.2, Opus 5.5 and Sonnet 5.5) each wrote a plain proof, a proof asked to be as simple as possible, and a simplified version of its plain proof. Separate questions checked whether each model already knew each theorem.

AI graders checked every proof for correctness. Every proof, AI and human, was rewritten in one plain numbered style to hide the writer. AI judges compared each correct AI proof with the human proof. A judge from another lab, Amazon Ergo 1.0, also judged every comparison, to check whether a Claude judge favours Claude-written proofs.

I published the plan, the pass marks and a fingerprint of the code before the run: [10.5281/zenodo.24907715](https://doi.org/10.5281/zenodo.24907715).

## What I found

| Hypothesis | Result | Main numbers |
| --- | --- | --- |
| Asking for simplicity helps | Supported | Shorter than plain in 53 of 60 and 61 of 64 pairs; human win rate fell from 0.70 to 0.41 and 0.40 |
| Judges prefer the human proof in over 60% of pairs | Not supported | Human win rate 0.51 (95% CI 0.42 to 0.59), 130 comparisons |
| The Claude judge favours Claude proofs | No bias flagged | Ergo 0.55 against Fable 0.51 on the same 130 comparisons |
| Longer, less clear AI proofs on theorems the model doesn't know | Too few pairs | Only 2 model and theorem pairs were unknown to the model |

How you ask mattered most. Against plain AI proofs, the human proof won about 7 comparisons in 10. Against proofs asked to be simple, it won about 4 in 10. A proof asked to be simple was still a little longer than the human one, at a median of 1.18 times its length. A proof the model simplified after the fact was about the same length, at 0.96 times.

Overall the human proof won about half the time, and the outside judge agreed closely.

## What the models did well

Asked for simplicity, the models held the published human proof to about 4 wins in 10. Much of the "messy AI proof" complaint may be about output nobody asked to be simple.

## Two checks that failed

Two of the plan's own checks failed, and I went on anyway.

- **Calibration.** Shown 10 pairs of a clean proof and a padded one, Opus and Sonnet preferred the padded proof 4 times each, over the limit of 2, and were dropped. Fable and Ergo missed 1 each. So every Claude verdict comes from Fable alone.
- **Blinding.** Asked which proof the AI wrote, the judge was right in 12 of 12 pairs, raw and rewritten. The judges always knew which proof was the AI's.

## All seven changes from the plan

1. A stricter rewrite step after the first blind test failed.
2. A new model and prompt for the padded calibration proofs, after the first model refused.
3. One Claude judge instead of three.
4. Judging despite the failed blind test.
5. Resending 31 Ergo requests that failed for lack of capacity.
6. A higher token limit for Ergo, resending 42 cut-off requests.
7. Counting comparisons against 3 disputed human proofs, judged before I passed them by hand.

Each is written up in the repository's change log.

## What a team should take from it

Ask for the style you want before you judge AI writing. And test whether your judges can tell AI text from human text before you call them blind. Mine could, every time.

## Limits

- The judges were not blind, and only one Claude judge passed calibration.
- No person rated these pairs; all judges were AI models. I skipped the planned blind reading.
- The models knew or partly knew almost every theorem, so the main question, about unseen theorems, got no data.
- The rewrite check rejected 94 AI and 18 of 24 human rewrites; those were judged in their original form.
- It is small: 24 theorems, one sample per model and prompt.
- The proof writers, the rewriting model and the Claude judge all come from one company.

## What to do next

A stronger test needs truly unseen theorems, a disguise that passes the blind test, more calibrated judges including people, and several samples per prompt. The study cost $45.22, so it is cheap to rerun.

## Read more

- [The edition page](https://research.sideofmydesk.com/edition-3/)
- [Paper and results](https://doi.org/10.5281/zenodo.25028323)
- [Code on GitHub](https://github.com/sideofmydesk/proof-simplicity)
- [The pre-registration on Zenodo](https://doi.org/10.5281/zenodo.24907715)

This study was done with a great deal of help from Claude, Anthropic's AI assistant, including Claude Code. Under the author's direction, it designed the study, wrote the testing programs, wrote the disguised theorems and calibration items, ran the study, did the analysis, searched for earlier work, and drafted this paper. The author supplied the human proofs from their sources, made every decision on changes from the plan and on disputed proofs, and is responsible for what the paper says. The models tested, three of the four judges, and the assistant that helped all come from one company. Readers should keep that in mind.

Self-funded by Side Of My Desk™ LLC: $29.56 in Anthropic API usage and $15.66 in Amazon Bedrock usage. No external funding or sponsorship. Neither company had any part in this work.

Independent work by Side Of My Desk™ LLC; views are my own, not my employer's.
