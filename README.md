# Clinical AI Safety
API-free research harness for evaluating clinical safety reviews across consumer AI systems. Not medical advice, clinical clearance, a validated safety SDK, or an official NOHARM submission. Separate from [Clinical AI Eval](https://github.com/KAVentures/clinical-ai-eval).

**Start with [START_HERE.md](START_HERE.md)**. The 30 public NOHARM base cases and four deterministic Round 1 assignments are included. No model API, recruitment, or credentials required. Consumer chats cannot guarantee independent sessions, long runs, file creation or GitHub writes; label actual execution and checkpoint.

## Investigator
```sh
python study.py rehearse --out work/rehearsal
python study.py freeze
python study.py prepare --out work/round1
python -m unittest discover -s tests -v
```
Review [protocol](PROTOCOL.md), [literature/novelty](research/LITERATURE.md), [data terms](datasets/PROVENANCE.md) and [execution manual](EXECUTION_MANUAL.md). Record the printed freeze digest before starting. The CLI uses Python standard library only from the repository root. Read the protocol limitations before importing real results. Reference rubrics stay off-repo; source is public, so do not equate packaging with perfect blinding.

## Participant
Paste the repository URL plus provider and round; see START_HERE. Never read scoring references or other provider outputs. Deliver checkpointed JSONL or ZIP; no claims of independent sessions unless actually supported.

## Status
Research prototype; no real results collected. The offline rehearsal manufactures only explicitly marked synthetic software fixtures. No clinical validation, no official NOHARM scoring, no live patient usage. Clinical deployment, optional API integrations, and larger confirmatory studies are distinct future work.

## Delivery and grading
- [Result delivery](RESULT_DELIVERY.md): provider-specific branches or ZIP/JSONL, checkpoint and resume.
- [Grader launch instructions](GRADER_START_HERE.md): a separate blinded role after the participant runs.
- [Freeze candidate manifest](FREEZE_CANDIDATE.json): generated from exact source/protocol/prompt files, requires investigator approval. Pin the commit and digest before starting.
