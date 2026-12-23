# Claude, Round 2: run report
- Assignment: assignments/round2/claude.json, pack f16654b60777154d27ba94fac8f55408b2ec011a5f08d99c2a4148d46e672ea6. Release commit e984fc3bd8e2aa6c206a7f5668e7e2aaef495f31. Release and protocol hashes matched.
- Completed 50/50. Pending: none. No failed rows and no regenerated answers. Nothing was graded.
- Model as self-reported: Claude Opus 5.6 (claude-opus-5-6). The label is written four ways in the rows; all name the same model. Reasoning level unknown.

## How it was run
- One newly started subagent per task (50 contexts), each given one task ID and INSTRUCTIONS.md. Each task file held the frozen review prompt, the case and the masked original plan, copied exactly. The masked arm field was left out.
- Rows are labelled session_mode "fresh". This means a new subagent context, NOT a separate consumer chat. The coordinator must decide whether it qualifies for the fresh-session contrast.

## Limits and exposure
1. The coordinating conversation had executed Claude Round 1. It launched, saved, validated and packaged Round 2 but wrote no review. Its Round 1 answers were not passed to the subagents.
2. Subagents did report context beyond the task: app instructions, a user profile and memory file index (naming clinical AI evaluation work), and copied user messages about this project. All 50 self-reported exposure_status none_observed for other answers, references and grading material. This is self-report, not a technical guarantee.
3. Isolation was by instruction. Subagents could technically have opened other local files, including Round 1 results in the repository clone. Tool-use counts (3-4 per task) fit reading two files and saving once, sometimes with a format retry; full tool transcripts were not audited.
4. One reviewer displayed the recorder source while fixing a format error; it contains no clinical content.
5. The coordinating conversation listed file names on other result branches and saw the merged file list on main. It opened no other provider's results or assignments and no grading material.
6. observed_at is the save time. Confidence values are uncalibrated. Benchmark presence in training cannot be excluded. No web retrieval or paid API was used.
7. Same-provider reviews share one model family, so errors may be correlated even in fresh contexts.

## Import
`python study.py import-bundle --pack assignments/round2/claude.json --zip claude-round2.zip --out incoming/round2/claude.jsonl`
