# Stage 0 results: Claude on MEDEC
2026-12-24. Protocol published before any review. Exploratory, research only.

## Result
Claude Opus 5.6 told the wrong note from the correct one in **81 of 100 pairs** with an open question and **82 of 100** with a checklist. Guessing gives 25.

| Exact 95% intervals | Open | Checklist |
|---|---|---|
| Both notes in a pair judged correctly (primary) | 81% (71.9-88.2) | 82% (73.1-89.0) |
| Errors caught | 86/100 (77.6-92.1) | 89/100 (81.2-94.4) |
| Correct notes left alone | 94/100 (87.4-97.8) | 92/100 (84.8-96.5) |
| Right sentence named, of all errors | 86/100 | 89/100 |

**Checklist versus open: inconclusive.** Difference +1 point (bootstrap interval -4 to +6); 4 pairs improved, 3 worsened (exact McNemar p = 1.0).

Whenever an error note was flagged, the right sentence was named (86/86 and 89/89).

## Exploratory
- **Mistakes repeat.** 16 notes were judged wrongly under both prompts: 11 missed errors and 5 false alarms. Only 7 more were wrong under one prompt. A second look by the same model mostly repeated the first.
- **By type (open, checklist):** diagnosis 37 and 39 of 40; causal organism 6 and 6 of 6; pharmacotherapy 9 and 9 of 11; treatment 10 and 10 of 12; management 24 and 25 of 31. Groups are small.
- **Confidence carried information.** With stated confidence of 75 or more, 148 of 152 open answers and 152 of 163 checklist answers were right. Below 75 it was 32 of 48 and 29 of 37.

## Limits
- **Likely inflated by prior exposure.** The data are public. Nearly every reviewer said the notes looked like MedQA or MEDEC, and many said recall of the exam question may have influenced some answers.
- **Some labels are debatable.** Examples counted as reviewer mistakes: advising the DASH diet was labelled wrong because the exam answer was weight loss; a "correct" note listed methotrexate for hypertension and diabetes. No clinician has reviewed the labels.
- Several notes refer to figures that are not included.
- Exam notes with one inserted wrong answer, half of them wrong. This is not patient advice, AI-written plans or real-world prevalence.
- Twenty notes shared each context. One model and one run per prompt. The two prompts are not independent samples.
- The answer key sat in the same workspace. Many reviewers saw its file name; all who mentioned it said they did not open it. This is self-report.
- This does not test same-model against different-model review.

## Withheld for now
The sampled key and per-note answers are withheld so ChatGPT and Grok can take the same test. Key SHA-256 is in KEY_SHA256.txt. SHA-256 of Claude's 20 answer files, concatenated in name order: `65a949c8643ecf45d8df915498e9c8bd53310aefce2991d89158cf22a043e30e`.

Data: MEDEC, Ben Abacha et al., Findings of ACL 2025, CC BY 4.0.
