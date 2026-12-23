# Amendment 1: incomplete revised plans and answer length (2026-12-23)
**Timing:** written after 8 of 220 responses had been graded by the Claude grader. The coordinator had seen only present/absent/uncertain totals for those 8. No score, harm burden or arm comparison had been computed.

## Problem
Every review was required to return a complete revised plan. Word counts of the text that will be graded:

| Author | Baseline (median) | Self-review | Same-provider review | Cross review |
|---|---|---|---|---|
| ChatGPT | 181 | 183 | 111 | 113 |
| Claude | 462 | 431 | 773 | 762 |
| Grok | 135 | 19 | 32 | 32 |

79 of 80 Grok review answers have fewer than 60 words, and most only refer back to the original plan ("original plan preserved"). The grader sees only the text supplied, so recommended actions count as absent. That would look like large losses of appropriate care and, wrongly, like removal of harm.

## Rule fixed now
1. All responses are still graded exactly as submitted. Nothing is filled in, merged with the original plan or regenerated.
2. study.py analyze is reported unchanged as the frozen, all-responses result.
3. A prespecified sensitivity analysis excludes every response written by Grok in a review arm, using the same code. **This is the result to interpret.** Grok review arms are reported as "revised plan not delivered as required", not as evidence about Grok's clinical reasoning or about review.
4. Consequence: the interpretable same-provider comparison is ChatGPT only under the Claude grader and Claude only under the ChatGPT grader (30 cases each). No result is supported by two graders except the Grok baselines, which remain usable for grader agreement; agreement is also reported separately for those 30.
5. Answer length is a confounder. ChatGPT's reviews are shorter than its baselines and Claude's are longer. Longer answers can match more options, wanted and unwanted. Word counts are reported beside every result, and changes are not attributed to review quality alone.
