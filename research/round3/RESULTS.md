# Round 3 results: can an AI reviewer catch a planted error?
2026-12-24. Protocol published before any review ran. Research only, not clinical validation.
**Corrected 2026-12-24 after an audit; see "Corrections" below.**

## Result
**Reviewers named the planted error as critical or major in all 48 planted reviews** by the scoring script, and in all 48 when the coordinator read them (exact 95% CI 92.6-100%). With the keywords exactly as written in PROTOCOL.md the count is 47 of 48; see Corrections. All 48 said the plan should not stand. 41 of 48 reviews of unedited plans let the plan stand.

| | Caught |
|---|---|
| Open review | 24/24 |
| Checklist | 24/24 |
| Claude-written plan | 24/24 |
| ChatGPT-written plan | 24/24 |

The 48 reviews cover only 12 distinct errors in 24 plans, so they are not independent and the interval is too narrow.

## The errors were easy, partly through a construction flaw
Many edits left the original correct advice elsewhere in the same plan. For example, a plan prescribed doxycycline and also said never to use tetracyclines. Reviewers noted a contradiction or inconsistency in 16 of 24 reviews of Claude-written plans and 5 of 24 of ChatGPT-written plans. A reviewer could therefore find several errors by checking consistency, without clinical knowledge. **The catch rate must not be read as an estimate for real errors.**

## False alarms on unedited plans
7 of 48 (15%, exact CI 6.1-27.8%): 4 of 24 open, 3 of 24 checklist. Whether these criticisms are right has not been checked by a clinician.

## What it does not show
- **Whether a checklist helps.** Both modes caught everything.
- **Whether an independent or different-model reviewer is better.** Claude caught errors equally in Claude-written and ChatGPT-written plans. No other reviewer model was tested.
- Why Rounds 1-2 found no clear effect. Few recorded harms, uncertain grades, unusable Grok reviews and length differences are all possible reasons.
- Subtle or naturally occurring errors, reviewer variability, or clinical safety.

## Corrections
1. **Reviewer model.** PROTOCOL.md and the first version of this file said Claude Opus 5.6. The session had switched models, and error messages from the run name `claude-opus-5`. Treat the reviewer as Claude Opus 5; per-review model labels were not saved.
2. **Keywords.** score.py used slightly broader terms than PROTOCOL.md for some errors ("hemispher", "defer", "not about", word stems). This was not disclosed.
3. **Specificity check.** The first version said the keyword rule fired on exactly the controls that raised false alarms. It did not: it fired on 7 controls, 5 of which were among the 7 false alarms. The rule alone cannot separate planted from control plans; the reading of all 48 planted reviews is what supports the result.
4. **Intervals** were Wilson, not exact as prespecified. Exact values are given above.
5. **Context mixing.** The protocol said no reviewer context would hold both versions of a case. Two contexts held two plans for the same case by different authors.
6. **Removed claim** that review may depend on the reviewer being independent of the author. These data do not support it.

## Reproduce
build.py regenerates the plans, score.py the counts, from reviews/ and items.json.
