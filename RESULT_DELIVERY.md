# Delivery and checkpoints
The safest default is a downloadable ZIP or plain JSONL delivered directly to the investigator, not public GitHub. Results stay private during collection and scoring. When the investigator explicitly authorizes GitHub write access, use a dedicated branch and only the applicable folder:
| Provider | Branch example | Folder |
| --- | --- | --- |
| ChatGPT | results/chatgpt-round1 | results/chatgpt/round1/ |
| Claude | results/claude-round1 | results/claude/round1/ |
| Gemini | results/gemini-round1 | results/gemini/round1/ |
| Grok | results/grok-round1 | results/grok/round1/ |
Use round2 instead of round1 for the later exchange. Public branches can be read by others, so only use them after investigator approval; never merge public results during blinded collection. The repository ignores local results folders by design. Do not force-push, modify protocol, or claim successful GitHub access without verification.

Deliver raw JSONL always; optionally create a ZIP with `python study.py bundle --pack <assignment> --results <jsonl> --out <provider>-round<N>.zip`. It includes assignment, results, checkpoint, validation report and integrity manifest. If you have no shell or file tool, output the raw JSONL in chunks, not a fictional ZIP. Provide completed/remaining task IDs and exact resume instruction. Do not fabricate metadata. Preserve each archive and never overwrite completed records with a different answer. For manual checkpoint continuation the investigator uses resume/import-bundle/validate commands in EXECUTION_MANUAL.md.
