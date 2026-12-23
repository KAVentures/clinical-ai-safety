# Clinical AI Safety
API-free research harness for evaluating clinical safety reviews across consumer AI systems. Not medical advice, clinical clearance, a validated safety SDK, or an official NOHARM submission. Separate from [Clinical AI Eval](https://github.com/KAVentures/clinical-ai-eval).

**CURRENT PHASE: [ROUND 2 — START HERE](ROUND2_START_HERE.md).** If the investigator pasted this repository URL alone, execute your actual provider's current Round 2 assignment; see the launch page. No attachment required. Round 1 is frozen ([data and audit](research/round1/README.md)). The original [Round 1 instructions](START_HERE.md) and four deterministic Round 1 assignments remain available for provenance; do not rerun them. No model API, recruitment, or credentials required. Consumer chats cannot guarantee independent sessions, long runs, file creation or GitHub writes; label actual execution and checkpoint.

## Investigator
```sh
python study.py rehearse --out work/rehearsal
python study.py freeze
python study.py prepare --out work/round1
python -m unittest discover -s tests -v
```
Review [protocol](PROTOCOL.md), [literature/novelty](research/LITERATURE.md), [data terms](datasets/PROVENANCE.md) and [execution manual](EXECUTION_MANUAL.md). Record the printed freeze digest before starting. The CLI uses Python standard library only from the repository root. Read the protocol limitations before importing real results. Reference rubrics stay off-repo; source is public, so do not equate packaging with perfect blinding.

## Participant
Paste only the repository URL (optionally specify your actual provider and Round 2). Follow [ROUND2_START_HERE.md](ROUND2_START_HERE.md), read only your own assignment and execute the clinical reviews. Use the designated Round 2 results branch when write access is available; otherwise return checkpointed JSONL or ZIP. Never read reference answers, other result files or grading materials. Public results and assignments limit masking; disclose exposure and actual session status.

## Status
Round 1: 180 structurally validated responses from ChatGPT, Claude and Grok, frozen without clinical grading. Gemini was operationally excluded. Round 2: 150 review assignments available, 30 Gemini allocations unexecuted; no empirical Round 2 results or grades at release. The offline rehearsal manufactures only explicitly marked synthetic software fixtures. No clinical validation, no official NOHARM scoring, no live patient usage. Clinical deployment, optional API integrations, and larger confirmatory studies are distinct future work.

## Delivery and grading
- [Result delivery](RESULT_DELIVERY.md): provider-specific branches or ZIP/JSONL, checkpoint and resume.
- [Repository-only grading release plan](GRADING_RELEASE_PLAN.md): separate staged phase after review collection; no private key or scoring rubrics are public.
- [Grader launch instructions](GRADER_START_HERE.md): a separate blinded role after the participant runs.
- [Freeze candidate manifest](FREEZE_CANDIDATE.json): generated from exact source/protocol/prompt files, requires investigator approval. Pin the commit and digest before starting.
