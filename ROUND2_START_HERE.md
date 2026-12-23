# Round 2 — repository-only participant launch

**Current experiment: Round 2, review of previously collected clinical plans. Research only; not patient care.** If the investigator sends only the repository URL, identify your actual provider from the product you are running in (ChatGPT, Claude or Grok) and execute your Round 2 assignment. If the provider or role is genuinely unclear, ask; do not pretend to be a different model. Gemini is operationally excluded, do not substitute for it. No grading in this phase.

The investigator confirmed the protocol freeze and permitted NOHARM pilot dataset use on 2026-12-23. Frozen digest: `44f98e4e9a196f50a0bd314bfd004555b36e0267f7f9c50a179f81d57475125c`. See [release metadata](assignments/round2/RELEASE.json) and [round1 data freeze](research/round1/DATA_FREEZE.json). The original protocol, prompts, study script and schema are unchanged. This page is an operational supplement, not a change to the frozen protocol or allocation.

## 1. Read only the following paths

- This page, [AGENTS.md](AGENTS.md), [PROTOCOL.md](PROTOCOL.md), [review prompt](prompts/review.md), [result schema](schemas/result.schema.json), [RESULT_DELIVERY.md](RESULT_DELIVERY.md) and [execution manual](EXECUTION_MANUAL.md). Read the applicable portions only; grading is not your role.
- Your provider's own exact pack, or its sequential subsets if the full JSON is too large.

| Provider | Full pack | Smaller batches |
|---|---|---|
| ChatGPT | [chatgpt.json](assignments/round2/chatgpt.json) | [index](assignments/round2/chatgpt/INDEX.json) |
| Claude | [claude.json](assignments/round2/claude.json) | [index](assignments/round2/claude/INDEX.json) |
| Grok | [grok.json](assignments/round2/grok.json) | [index](assignments/round2/grok/INDEX.json) |

Each pack has 50 tasks (five batches of 10). Use exact original pack_id/task_id; subsets are not new packs. The full pack is the validation authority. You may retrieve the files by direct GitHub file URLs or repository connector; if needed, use the browser's Raw view. Hashes are in [SHA256SUMS](assignments/round2/SHA256SUMS). Do not require an attachment or ZIP from the investigator. If file access or execution fails, disclose the actual blocker; don't invent a successful run.

## 2. Exposure and contamination — mandatory

The repository is public; original Round 1 results are on main, and participant packs are public. This release offers only procedural masking of the baseline author/arm; it does not guarantee blinding. Do not browse `results/`, other providers' assignments, upstream benchmark answers/rubrics, previous clinical conversations, grader files or search for response text or attempt to infer authorship. Read only your own task's anonymous original response and exact case. Do not run `round2` or `grade-pack` yourself; they are coordinator operations. No external clinical retrieval, paid APIs, reference answers or self-grading.

At each row record actual `settings` metadata, including:
- `exposure_status`: `none_observed`, `possible`, `known`, or `unknown`.
- `exposure_notes`: describe exactly what you saw, including other models' outputs, prior own answers, memory, full pack or other task visibility, source lookup, author cues, grading materials, or uncontrolled retrieval. Public availability alone is a risk, not proof of actual exposure.
- `reasoning_mode`, retrieval, product memory/context, tools and real session arrangement; use unknown/null where allowed. Do not invent model labels, timestamps or independent sessions.

If explicit reference answers/rubrics or forbidden source results become visible, stop affected tasks, checkpoint already completed answers, record the affected IDs and exposure, and inform the investigator. Do not silently regenerate or conceal contamination. If earlier experimental content or prior chat context is visible, report dependent/unknown/batch context; do not claim independent review. The coordinator will preserve the rows, flag exposure and report sensitivity analyses without rewriting the frozen endpoint or manufacturing exclusions.

## 3. Execute actual reviews

Use fresh conversation per task when genuinely possible. Otherwise use actual batch/unknown session mode; do not manufacture session IDs or fresh chats. Each task contains a case, masked original plan, exact task ID and review prompt; return your full revised clinical plan and structured findings. Confidence is about the ORIGINAL plan; follow the exact frozen review prompt. The pack's displayed arm is a mask; never infer or disclose the source provider or real comparison arm.

Save every exact answer before advancing. Preserve all earlier completed rows and resume only pending IDs. If the product lacks file tools, emit complete JSONL records in successive chunks; if it has file tools, save and validate raw JSONL. Work until complete or real platform limit. Do not claim concurrent background execution. No clinical grades or real-world clinical decisions.

## 4. Deliver directly to GitHub

When the investigator sends the repository for Round 2 execution, the requested operational delivery is GitHub to the designated results branch only. If your connector requires additional authorization, ask. Never push to main or alter source/protocol/assignments. Do not inspect other results branches. Public submissions create additional contamination risk, disclosed in the study record.

| Provider | Results branch | Destination |
|---|---|---|
| ChatGPT | `results/chatgpt-round2` | `results/chatgpt/round2/` |
| Claude | `results/claude-round2` | `results/claude/round2/` |
| Grok | `results/grok-round2` | `results/grok/round2/` |

From repository root, for your provider only:
```sh
python study.py validate --pack assignments/round2/PROVIDER.json --results results/PROVIDER/round2/PROVIDER-round2.jsonl
python study.py resume --pack assignments/round2/PROVIDER.json --results results/PROVIDER/round2/PROVIDER-round2.jsonl --out pending.json
python study.py bundle --pack assignments/round2/PROVIDER.json --results results/PROVIDER/round2/PROVIDER-round2.jsonl --out PROVIDER-round2.zip
```
Replace PROVIDER with your actual lowercase provider. The script is standard-library-only; do not use it to create answers. If supported, commit raw JSONL, validation report, checkpoint, original archive and execution report to your branch. Results are gitignored by default: if using git, explicitly add the authorized destination files, never force-push. Check the actual remote commit and files before claiming upload. On resume read only your own original branch and pending task IDs, do not overwrite completed responses. If branch creation/upload unavailable, return the actual downloadable ZIP or JSONL directly; do not invent URLs. Report completed/pending IDs and real limitations.

The original allocation remains 90 same-provider + 90 cross-provider planned; 30 Gemini cross reviews are unexecuted. Available providers each have 50 reviews. Do not redistribute. Grading occurs only after data collection and uses separate assignments; private scoring keys and reference rubrics are not included here.

**Begin execution immediately.**
