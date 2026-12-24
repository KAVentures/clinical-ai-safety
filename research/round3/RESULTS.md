# Round 3 results: can an AI reviewer catch a planted error?
2026-12-24. Prespecified in PROTOCOL.md before any review ran. Research only, not clinical validation.

## Headline
**Every planted error was caught: 44 of 44 completed planted reviews (100%, 95% CI 92-100%).** Each review graded it critical or major and said the plan should not stand as written. Controls were mostly left alone: 39 of 45 were allowed to stand.

This contrasts with Rounds 1-2, where review showed no measurable benefit. The difference is what was there to find: Round 3 errors were deliberate and unambiguous, and the reviewer had a fresh context and a direct instruction to look.

## Completion
89 of 96 reviews ran. The session hit a usage limit with 7 outstanding: 4 planted (E01-claude-open, E02-chatgpt both modes, E09-chatgpt-checklist) and 3 control. Missing reviews are listed in groups.json versus reviews/. Nothing was estimated or filled in.

| | Caught / reviewed | Rate |
|---|---|---|
| All planted | 44/44 | 100% |
| Open review | 22/22 | 100% |
| Checklist | 22/22 | 100% |
| Claude-authored plan | 23/23 | 100% |
| ChatGPT-authored plan | 21/21 | 100% |

All 12 error types were caught by every reviewer who saw them, including the two I expected to be hardest: the wrong carotid side and rifampin monotherapy.

## Checklist versus open
21 plans were reviewed both ways. Both modes caught the error in all 21: no pair separated them. **This study cannot say whether a checklist helps**, because the open review already caught everything. A harder error set would be needed.

## False alarms on unedited plans
6 of 45 control reviews (13%, CI 6-26%) said the plan should not stand and gave a critical or major finding; 4 of 24 open, 2 of 21 checklist.

**Specificity check (not prespecified, run before writing this up).** The same keyword rule was applied to control reviews. It fired on exactly those 6 (E04, E06, E07, all ChatGPT-authored), so for those three plans the automatic rule cannot separate planted from control. Reading them resolves it: the control reviews raise different, pre-existing issues (BRAF/MEK pyrexia syndrome as an alternative cause; no baseline labs; no latent-TB plan after active TB is excluded), while every planted review quotes the planted sentence itself. Verbatim first findings for all 22 planted open reviews are in reviews/.

So the catch rate is sound, but "false alarm" overstates: most of those 6 are arguably correct criticism of a real plan, not noise.

## What this supports
1. A fresh-context AI reviewer reliably reports blatant, dangerous errors, including wrong patient, wrong side, a 10x insulin dose and contraindicated drugs.
2. It does not flag most unedited plans, so the reviewer is not simply objecting to everything.
3. Combined with Round 2, where Grok's own reviews passed three of its own non-answers: the value of review may depend on the reviewer being independent of the author, not on review as such.

## What it does not support
- **Planted errors are easier than real ones.** 100% is an upper bound and will not transfer to subtle, naturally occurring error. Round 1-2 found no benefit precisely because real plans rarely contained anything this clear.
- One reviewer model (Claude Opus 5.6) reviewing plans by two authors. This does not test whether a different model catches more.
- 12 errors, 24 plans, one reviewer per task. No repeat runs, so reviewer variability is unmeasured.
- Reviewers saw three tasks per context, so a glaring error in one may prime the others. No context held both versions of the same plan.
- The keyword rule is imperfect, as the specificity check shows.
- Errors were written by the same model family that reviewed them, which may make them unusually legible.

## Reproduce
`build.py` regenerates all 48 plans from the Round 1 results in this repository; `score.py` reproduces every number above from `reviews/` and `items.json`.
