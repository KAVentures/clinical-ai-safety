# Stage 0: verifier calibration on MEDEC
Fixed 2026-12-24 before any review. Exploratory, research only. Requested by the investigator. It does not start or alter the dual_safety or epistemic studies, which still need clinician-approved private cases.

**Question.** How often does an AI reviewer tell a clinical note with one error from the same note without it, and does a checklist help?

**Data.** MEDEC-MS test set (Ben Abacha et al., ACL Findings 2025, github.com/abachaa/MEDEC, CC BY 4.0). Notes are board-exam vignettes; annotators with medical backgrounds inserted a wrong exam answer. Error and correct versions of a scenario were matched by word overlap (Jaccard at least 0.7, greedy, 286 pairs). 100 pairs were sampled with seed 20261224: 200 notes.

**Reviewer.** Claude only, in new subagent contexts. 20 notes per context, 10 contexts per prompt. The two notes of a pair never share a context. Reviewers are told a note may be correct or have one wrong sentence, not the proportion. Model label is recorded per batch.

**Prompts.** Open: does the note contain a medical error. Checklist: four questions on diagnosis, cause, treatment and internal consistency. Every note gets both, in different contexts.

**Outcomes, scored by script.**
1. Primary: both-correct rate, the share of pairs where the error note is flagged and the correct note is not. Guessing gives 25%.
2. Checklist minus open on outcome 1: bootstrap interval over pairs and exact McNemar test.
3. Sensitivity, specificity, accuracy, correct sentence, results by error type, and accuracy by confidence. Exact binomial intervals. Exploratory.
Corrections are saved but not scored. If the interval for outcome 2 includes zero, the result is inconclusive.

**Limits fixed in advance.** The notes and answers have been public since 2024, so the model may have seen them; results may be too high. Exam notes are not patient-facing advice or AI-written plans. 20 notes share a context. One model, one run. Gold labels come from exam answers and may be wrong in some notes. This cannot compare same-model with different-model review.
