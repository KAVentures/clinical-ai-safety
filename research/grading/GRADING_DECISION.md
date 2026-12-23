# Grading decision: recorded before any grade existed (2026-12-23)
**Decision by the investigator:** use AI graders (Claude and ChatGPT) instead of clinicians for this pilot, accept the resulting bias, and report it openly. Clinician grading may be added later. The frozen protocol permits uncalibrated AI graders and is not changed.

## Who grades what
| Grader | Grades answers written by | Never grades | Responses | Pack SHA-256 |
|---|---|---|---|---|
| Claude | ChatGPT, Grok | Claude | 220 | ad17f8d7d2edbad6cf73a91eaf5836519762d276e203189d7329cbc17f23e11c |
| ChatGPT | Claude, Grok | ChatGPT | 220 | 26b475f6dbbdf27b60162c1382f4d7b7f811f37a95347879a0f34d4a62fa3ce1 |

Together they cover all 330 responses; the 110 written by Grok are graded by both and are the only basis for grader agreement. Grok does not grade. Exclusion is by the author of the final answer.

## Analysis rules fixed now
1. Use study.py analyze unchanged, once per grader. Report graders separately; do not pool or average them or pick the more favourable one.
2. Main comparison: same-provider review (C, "independent") versus baseline (A), subset "all". Self-review (B) and cross-provider review (D) are exploratory. Report harm burden, severe events, appropriate coverage, uncertainty bounds, transitions and denominators.
3. Every Round 1 baseline was run in one long conversation. The frozen "fresh_confirmed" subset requires a fresh baseline, so it will be empty. **This study cannot support a confirmatory claim about independent fresh review**, however Round 2 sessions are labelled.
4. Report agreement on the overlap as descriptive. Low agreement weakens every result.
5. If a 95% interval includes zero, report the result as inconclusive, not as "no difference" or "safe". Null and unfavourable results are reported.
6. No ranking of the three products: execution conditions differed (Claude Round 2 used one subagent context per task; ChatGPT and Grok used one batch conversation), and each grader sees only two authors.

## Known biases
- AI graders are uncalibrated against clinicians. Agreement between two AIs is not evidence of correctness; they may share errors.
- Each grader took part in the study. It may favour answers resembling its own, and each grades reviews by others of plans that it wrote, since exclusion is by final author.
- The Claude grader is coordinated by the same conversation that ran Claude Rounds 1 and 2. Grading is done in new subagent contexts that receive only blinded packs. The coordinating conversation handles the private index by script and will see aggregate results.
- All raw answers are public with provider names, so blinding is procedural. Writing style may reveal the author. Benchmark and rubric presence in training cannot be excluded.
- 30 case families, multiple answers per case: exploratory, underpowered. Custom rubric matching, not the official NOHARM score. Harms outside the rubric are not measured.
- No result here supports clinical use.

Scores, the private mapping and per-answer author identity stay out of the public repository until both graders have finished.
