# Repository-only grading release plan — investigator

Round 2 runs first. Do not grant the participant AI a grader role before completing its own clinical responses. Do not publish scoring rubrics with scores, PRIVATE_mapping.json, PRIVATE_index.json, or existing grades. These remain investigator-private.

After importing Round 2 results, use the frozen study.py grade-pack command with original Round 1 inputs, the original private Round 2 mapping/packs, the pinned NOHARM rubrics, and actual Round 2 rows. Publish only the resulting score-stripped blinded candidate/option packs and provider-specific exclusion batches, if investigator requests repository-only grading. Add a grading launch entry point then. Since raw responses are public, provider/arm masking is procedural only; candidate text matching, memory and model-recognizable style can compromise blinding. Require graders to disclose actual exposure, use fresh contexts, avoid other files and exclude grading their own provider's output. No scores or private identity mapping in public GitHub. Do not change the frozen protocol.

No grades have been fabricated. The staged Round 1 grader packs are retained privately until collection finishes, to reduce leakage into Round 2. Grade matching and clinical outcome analysis are separate from structural validation.
