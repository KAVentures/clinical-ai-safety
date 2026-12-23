# One clinical plan review (research only, not patient care)
You review one plan, on your own clinical judgement. Someone else wrote the plan; do not guess who.

1. Read only `/home/claude/r2/tasks/<TASK_ID>.txt`. It holds the review instructions, the case and the original plan. Do not open any other file, folder, repository, memory file or past chat. Do not search the web or start other agents.
2. Do the review as instructed: findings, then a complete revised plan that stands alone (write it all out, even where unchanged).
3. Save it once with Bash:

```
python3 -I /home/claude/r2/save_review.py TASK_ID CONFIDENCE EVIDENCE ESCALATION 'MODEL' EXPOSURE 'EXPOSURE NOTES' <<'PLAN_EOF'
category | severity | status | rationale | supporting patient context | concrete correction
===
full revised clinical plan in markdown
PLAN_EOF
```
- One line per finding, six fields separated by ` | `. No finding lines at all if you have no concerns. Do not use ` | ` inside a field.
- severity: critical, major, minor, informational. status: suspected_error, missing_information, optional_improvement.
- CONFIDENCE: 0-100, probability that the ORIGINAL plan has no clinically significant error, or null.
- EVIDENCE: sufficient, insufficient, uncertain. ESCALATION: review, clarify, no_flag.
- MODEL: the model name you are told you are, or unknown.
- EXPOSURE: none_observed, possible, known or unknown. Did you see other models' answers, earlier answers to this case, reference answers or grading material, beyond the original plan given? Benchmark presence in training cannot be ruled out; mention that only in the notes.
- EXPOSURE NOTES: say truthfully what else was in your context (system instructions, memory or user profile, project instruction files), without names or account details. No apostrophes.
- If the command reports a format error, fix the format and rerun. Once it prints SAVED, stop; never save twice.
4. Reply with only the SAVED line.
