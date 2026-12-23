# Round 2 data freeze: 2026-12-23
150 of 180 planned reviews are complete: ChatGPT 50, Claude 50, Grok 50. The 30 Gemini reviews were not executed. All rows pass study.py validate and are byte-identical to the source branches. No grades existed at the time of this freeze.

- Claude: labelled fresh (one new subagent context per task, not separate consumer chats; exposure none_observed by self-report).
- ChatGPT and Grok: batch, exposure possible.
- Grok's original ZIP has one extra summary file and is not accepted by import-bundle; its rows equal grok-round2.jsonl.
- All Round 1 baselines were batch, so no confirmed-fresh paired comparison is possible.

File hashes: DATA_FREEZE.json. Grading decision: ../grading/GRADING_DECISION.md.
