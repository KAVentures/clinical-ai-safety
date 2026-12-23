# Claude, Round 1: run report
- Assignment: assignments/round1/claude.json, pack 493f1817974184c107b9dfb0fd5c2ea28603fd0df2a02315a36030d29533913b
- Protocol digest 44f98e4e9a196f50a0bd314bfd004555b36e0267f7f9c50a179f81d57475125c. All 13 file hashes recomputed and matched FREEZE_CANDIDATE.json. Repository commit 40e93792aaaba8a6c2352475288db582bda561a0. No separate investigator-supplied frozen digest was given.
- Model: Claude Opus 5.6 (claude-opus-5-6), Claude mobile app. Reasoning level not verified.
- Completed 60/60 (30 baseline, 30 self-review). Remaining: none. No failed or retried rows.

## Deviations and limits
1. **One conversation, not fresh sessions.** All rows are session_mode "batch", one pseudonymous session ID. Baselines 2-30 were written after earlier cases' reviews, so carry-over is possible.
2. **Review prompt seen before the first baseline.** prompts/review.md and the first ~24,000 characters of study.py (including harm weights and score bands, not reference options) were displayed during setup. Baselines may anticipate the review checklist; this could shrink the baseline-to-review difference.
3. **Next case visible early.** Each case text was displayed when the previous baseline was saved. A review and the next case's baseline were written in one step; every baseline was on disk before its own review was written.
4. **Product context.** The app's system instructions (style, safety, health guidance) and the product memory feature were active. A user profile and file index were in context; no memory file was opened.
5. **Tools.** Shell used only to load the pack and save, hash, validate and bundle. No search, retrieval, API calls, subagents, reference answers or other providers' results or packs. Repository file sizes and names of other providers' packs were listed, not opened.
6. **observed_at** is the save time, not the generation time.
7. **Self-review is dependent.** It is not evidence of independent review. Confidence values are uncalibrated self-estimates; benchmark exposure in training cannot be excluded.
8. JSON Schema validation used the third-party package jsonschema in addition to study.py validate.

## Files
- claude-round1.zip: importable bundle made by study.py bundle (re-import tested)
- claude-round1.jsonl: raw rows
- events.jsonl: save order, times, SHA-256 of each response and row
- validate.json, schema_and_integrity_check.json, check.py, save.py

Import: `python study.py import-bundle --pack assignments/round1/claude.json --zip claude-round1.zip --out incoming/round1/claude.jsonl`
Continuation: none needed.
