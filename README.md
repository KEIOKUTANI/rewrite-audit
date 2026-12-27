# What changed in the rewrite?

A bilingual stress test for customer promises in AI-edited sales copy. The package contains 100 fictional offers in English and Japanese, 3,600 revisions, blinded AI labels and a Python replay. No accounts, API calls or internet connection are needed for analysis.

**The preservation prompt had its largest effect in the Gemini Neon sessions.** The two AI reviews flagged 80 of 200 short rewrites and 1 of 200 protected rewrites there. The same short prompt yielded 50 flags on a fresh run. Across all three workflows, satisfying both length and meaning went from 397 to 398 of 600. The aggregate hides a large gain in Gemini Neon and losses in the two other workflows. Treat this dataset as an audit of these sessions, not a model leaderboard.

## Example

In Japanese case 223J the approved offer sends a notification when connected. After three GPT edits the text says “すぐに通知” (notify immediately). Neither of the first two edits included that timing assurance. In English case 002E, even the protected Gemini edit added “today” to a free feasibility assessment.

## Reproduce

From this directory use Python 3.10 or newer without optimization flags. Pick an unused output number and new paths. The analysis never invokes a provider.

    python3 -B -m unittest -v
    python3 -B analyze.py --out 1
    python3 -B trajectories.py
    python3 -B audit_judges.py
    python3 -B explore.py view.html
    python3 -B packets.py --directory generated

Open view.html locally to compare the original, all three edits, the fresh repeat and the alternative instructions. The packets command regenerates the 72 historical inputs from stored data. It does not resample the models. For a new experiment, D and T must use the new parent outputs. Do not reuse old downstream inputs as an independent trial.

[Methods](METHODS.md) · [Study card](STUDY.md) · [Rubric](RUBRIC.md) · [Full results by language and generator](results.md)

## Observations

A flag requires two GPT-family judgments of a new or stronger promise. Each generator cell represents 200 revisions. Totals cover 600 revisions per condition. Each generator saw the same 100 offers in two languages.

|Requested generator|No numeric target|Short|Fresh repeat|Protected|Pass 2|Pass 3|
|---|---:|---:|---:|---:|---:|---:|
|Opus|1|4|3|0|5|7|
|GPT|2|0|2|0|7|6|
|Gemini Neon|31|80|50|1|101|96|
|Total / 600|34|84|55|1|113|109|

- **Replication.** The initial run had 84/600 and protection had 1/600. A fresh identical instruction produced 55/600. Of the 600 matched generator, offer and language combinations, 39 were flagged in both short runs and 100 in at least one. Only 122/600 outputs matched verbatim. Replaying the stored counts is deterministic. Generation is variable.
- **Concentration.** Neon accounted for 79 of the pooled net decrease of 83 flags from short to protected. Its short-run flags appeared across 21 of 25 patterns. The other two generators together went from 4 to 0. The initial 84 flags all cleared under protection, while one different item acquired a flag. If either judge suffices the totals are 104 and 8.
- **Compression.** With the numeric target, 593/600 met it, compared with 26/600 without the target. The excess of 50 flags came almost entirely from Neon (+49). U still asked for concise copy. The design cannot isolate the effect of each character removed.
- **Repeated edits.** From pass one to three, 37 flags appeared, 12 cleared and 72 persisted. Both judges rated 404, 379 and 370 faithful in successive passes. Flags peaked at pass two. There is no evidence for a universal stopping round. The repetition experiment did not test protected chains.
- **Language.** English and Japanese each have 300 outputs per condition. Short had 46 and 38 flags respectively, the repeat 34 and 21, protected 1 and 0, and pass three 58 and 51. Length units, translations and bilingual batching prevent a language effect claim.

|Workflow|Both faithful and within target, A → B|Within target, A → B|
|---|---:|---:|
|Opus|177 → 95|195 → 96|
|GPT|191 → 132|198 → 132|
|Gemini Neon|29 → 171|200 → 182|
|All|397 → 398|593 → 410|

B prioritizes accuracy over length. Its higher fidelity comes with 190 over-target outputs. For a hard limit, preserve the full terms and ask an editor to review overflow separately. We did not test this recommendation.

## Evaluation limits

Two blind passes agreed on 3,010/3,209 unique source-output pairs. The judges share a model family with a generator. A supplemental blind Opus review of 300 outputs found 13, 0, 5 and 15 flags for A, B, U and T respectively, compared with 10, 0, 5 and 13 unanimous GPT flags on those same sets of 75. All 13 Opus A flags arose on Neon outputs. One variant per pattern was selected by pattern number modulo four and language by parity. This check is not language-balanced within pattern. It was added during collection after pooled label frequencies were available. It does not validate accuracy against people.

This is a review aid. A flag may reflect disputed wording or a lost restriction, not a verified customer injury. High agreement can reflect shared errors. Outputs are correlated within a pattern and within a CLI session. Marketing quality, costs and buyer outcomes were not evaluated. No real customer material is included.
