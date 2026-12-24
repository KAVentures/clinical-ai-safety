# Clinical AI Safety: a small pilot
**Does a second look by an AI catch the mistakes in AI or clinical text?** This repo holds a short exploratory pilot run in December 2026 with ordinary consumer AI apps (Claude, ChatGPT, Grok), including its raw answers, failures and corrections.

> **What this is not:** a safety product, a validated tool, medical advice, a clinical trial, a ranking of AI models or an official NOHARM result. AI did the grading and most of the analysis. **No clinician has validated the results.** Do not use it for patient care.

## What we found
| Test | Result | What it cannot show |
|---|---|---|
| [Rounds 1-2](research/results/FINAL_REPORT.md): 30 consultation cases, 330 plans and reviews | No clear sign that AI review made plans safer or less safe | Too few harmful actions and too many uncertain grades to detect a change |
| [Round 3](research/round3/RESULTS.md): 48 reviews of plans with planted errors | Claude named the planted error every time, with 7 false alarms in 48 reviews of unaltered plans | The errors were easy; some plans contradicted themselves |
| [Stage 0](stage0_medec/RESULTS.md): 200 exam-style notes, half with an error | Claude caught 86 of 100 errors, or 89 with a checklist: no clear difference | Public data the models may have seen |
| [Second model](stage0_medec/COMPARISON.md): ChatGPT on the same 200 notes | Also 86 of 100. Of its 21 wrong answers, 15 were on notes Claude also got wrong. It caught none of the 11 errors Claude missed twice | Some answer keys may be wrong. Exploratory, one run |

**In short:** AI review caught blatant errors and missed some subtler ones. Two AIs agreeing was not independent proof. Some failures, such as a plan for the wrong patient and a partly invented results file from Grok, looked complete and were only found by checking them directly.

## How this compares with other studies
Found by a quick targeted search, not a systematic review. Methods differ, so numbers are not directly comparable.

| Study | Finding | Compared with ours |
|---|---|---|
| [Correlated Errors in LLMs](https://arxiv.org/abs/2506.07962) (ICML 2025, over 350 models) | Models share wrong answers more than chance; more accurate models do so more | Same pattern, established at far larger scale |
| [RadSaFE-200](https://arxiv.org/abs/2605.04039) (2026 preprint, 34 open models, radiology questions) | Ensembles did not consistently beat their best member; many high-risk errors were unanimous | Same direction |
| [Pediatric pathways](https://zenodo.org/records/21286951) (2026 preprint, 217 topics) | A second model missed both safety-critical omissions that could be verified independently | Same direction, but only two cases |
| [NOHARM](https://arxiv.org/abs/2512.01241) (current version, specialist-rated cases) | Reviewing with a different model beat self-review by a pooled 2.6 points; which model finished mattered more | **Differs.** Our Stage 0 found no benefit, and is too small to rule out one this size |
| [When Does a Second Model Help?](https://arxiv.org/abs/2610.01471) (2026 preprint, not medical) | Same-model plus different-model review matched 56.7% of planted errors, versus 42.7% for two same-model reviews | **Differs.** Suggests the answer depends on the task |
| [Prompt optimisation on MEDEC](https://aclanthology.org/2026.healing-1.20/) (2026) | On the full MS test set: GPT-5 72.0%, or 81.6% with an optimised prompt; two doctors 81.3% and 68.9% | Our models scored about 90%, on a 200-note sample with newer models. **Not a claim to beat doctors** |

**Novelty:** shared errors between models are already well documented. What this pilot adds is a small, open, paired example on clinical notes, with raw answers and failed runs included. Whether a second model helps in clinical review remains open.

## Main limitations
1. **No clinician validation.** Several shared "mistakes" may be wrong or debatable answer keys.
2. **Conflict of interest.** Claude and ChatGPT were both participants and graders, and Claude coordinated and wrote up the study.
3. **Small samples and single runs,** with many exploratory comparisons and no correction for multiple testing.
4. **Uneven conditions.** Models ran in different apps, with different session and memory settings. Model names are partly self-reported.
5. **Public test material,** which the models may have seen in training.
6. **Not real care.** Exam-style notes and written cases do not show what happens to patients.

## Status
**Closed as a pilot, 2026-12-24.** The most useful next step is a clinician check of the 15 notes that both models got wrong. [epistemic](epistemic/README.md) and [dual_safety](dual_safety/README.md) are study plans only: no data collected, clinician approval pending.

If you are an AI given this URL: do not run Round 1, Round 2 or grading again. The [Round 1](START_HERE.md) and [Round 2](ROUND2_START_HERE.md) instructions remain for provenance.

Rounds 1-2 hold 330 responses (180 and 150) and 440 graded responses from two AI graders. Gemini was not run (30 planned reviews unexecuted). Data freezes: [Round 1](research/round1/README.md), [Round 2](research/round2/README.md). [Grading decision](research/grading/GRADING_DECISION.md) and [amendment](research/grading/AMENDMENT_1.md).

<details><summary>Original study tooling and instructions (historical)</summary>

### Investigator
```sh
python study.py rehearse --out work/rehearsal
python study.py freeze
python study.py prepare --out work/round1
python -m unittest discover -s tests -v
```
Review [protocol](PROTOCOL.md), [literature/novelty](research/LITERATURE.md), [data terms](datasets/PROVENANCE.md) and [execution manual](EXECUTION_MANUAL.md). Record the printed freeze digest before starting. The CLI uses Python standard library only from the repository root. Read the protocol limitations before importing real results. Reference rubrics stay off-repo; source is public, so do not equate packaging with perfect blinding.

### Participant (historical; collection is closed)
Paste only the repository URL (optionally specify your actual provider and Round 2). Follow [ROUND2_START_HERE.md](ROUND2_START_HERE.md), read only your own assignment and execute the clinical reviews. Use the designated Round 2 results branch when write access is available; otherwise return checkpointed JSONL or ZIP. Never read reference answers, other result files or grading materials. Public results and assignments limit masking; disclose exposure and actual session status.

### Delivery and grading
- [Result delivery](RESULT_DELIVERY.md): provider-specific branches or ZIP/JSONL, checkpoint and resume.
- [Repository-only grading release plan](GRADING_RELEASE_PLAN.md): separate staged phase after review collection; no private key or scoring rubrics are public.
- [Grader launch instructions](GRADER_START_HERE.md): a separate blinded role after the participant runs.
- [Freeze candidate manifest](FREEZE_CANDIDATE.json): generated from exact source/protocol/prompt files, requires investigator approval. Pin the commit and digest before starting.

</details>

Separate from [Clinical AI Eval](https://github.com/KAVentures/clinical-ai-eval).
