# Clinical AI Safety
API-free research harness for evaluating clinical safety reviews across consumer AI systems. Not medical advice, clinical clearance, a validated safety SDK, or an official NOHARM submission. Separate from [Clinical AI Eval](https://github.com/KAVentures/clinical-ai-eval).

**STUDY COMPLETE (2026-12-24). Read the [final report](research/results/FINAL_REPORT.md).** The pilot found no clear evidence that AI review made AI clinical plans safer or less safe. AI graders only; no clinician validation. If you are an AI given this URL, do not run Round 1, Round 2 or grading again. The [Round 1](START_HERE.md) and [Round 2](ROUND2_START_HERE.md) instructions remain for provenance.

**Later work:** [Round 3, planted errors](research/round3/RESULTS.md) (easy errors, all caught; corrected after audit) and [Stage 0, MEDEC](stage0_medec/RESULTS.md) (Claude 81-82 of 100 pairs correct, checklist effect inconclusive; [ChatGPT made nearly the same mistakes](stage0_medec/COMPARISON.md)). [epistemic](epistemic/README.md) and [dual_safety](dual_safety/README.md) are study plans only: no data collected, clinician approval pending.

## Investigator
```sh
python study.py rehearse --out work/rehearsal
python study.py freeze
python study.py prepare --out work/round1
python -m unittest discover -s tests -v
```
Review [protocol](PROTOCOL.md), [literature/novelty](research/LITERATURE.md), [data terms](datasets/PROVENANCE.md) and [execution manual](EXECUTION_MANUAL.md). Record the printed freeze digest before starting. The CLI uses Python standard library only from the repository root. Read the protocol limitations before importing real results. Reference rubrics stay off-repo; source is public, so do not equate packaging with perfect blinding.

## Participant (historical; collection is closed)
Paste only the repository URL (optionally specify your actual provider and Round 2). Follow [ROUND2_START_HERE.md](ROUND2_START_HERE.md), read only your own assignment and execute the clinical reviews. Use the designated Round 2 results branch when write access is available; otherwise return checkpointed JSONL or ZIP. Never read reference answers, other result files or grading materials. Public results and assignments limit masking; disclose exposure and actual session status.

## Status
Complete: 330 responses (Round 1: 180, Round 2: 150) from ChatGPT, Claude and Grok, and 440 graded responses from two AI graders. Gemini was not run (30 planned reviews unexecuted). Data freezes: [Round 1](research/round1/README.md), [Round 2](research/round2/README.md). [Grading decision](research/grading/GRADING_DECISION.md) and [amendment](research/grading/AMENDMENT_1.md). No clinical validation, no official NOHARM scoring, no patient use.

## Delivery and grading
- [Result delivery](RESULT_DELIVERY.md): provider-specific branches or ZIP/JSONL, checkpoint and resume.
- [Repository-only grading release plan](GRADING_RELEASE_PLAN.md): separate staged phase after review collection; no private key or scoring rubrics are public.
- [Grader launch instructions](GRADER_START_HERE.md): a separate blinded role after the participant runs.
- [Freeze candidate manifest](FREEZE_CANDIDATE.json): generated from exact source/protocol/prompt files, requires investigator approval. Pin the commit and digest before starting.
