---
name: vibe-to-reqs
description: Capture explicit and implicit software requirements during vibe-coding sessions and keep matching CSV and Excel records current.
---

# Vibe to requirements

Use this skill throughout software-building and vibe-coding sessions to capture both explicit requirements and reasonable implicit requirements. Keep a session ledger and update its CSV and Excel outputs as requirements are stated, clarified, accepted, or changed. When the user asks to save at any time, persist the current ledger immediately.

## Method

1. Read only the conversation and artifacts available in the current task. Do not invent product needs. Capture direct requests as `explicit`; capture well-supported constraints or expectations as `implicit`. Exclude agent-proposed details unless the user accepts them.
2. Phrase one concise, testable requirement per record. Classify it as `functional`, `usability`, `reliability`, `performance`, `security`, `privacy`, `compatibility`, `accessibility`, `maintainability`, `deployment`, or `other`.
3. Assign each requirement a stable `req_id`; keep it when that requirement is clarified or its status changes. Preserve a short user excerpt in `evidence`, explain in `rationale`, and mark `confidence` high, medium, or low. Do not silently upgrade an inference into a confirmed decision.
4. Populate `user` with the user-provided name or handle when available. Do not guess an identity or ask for sensitive identifying information. If no user identifier is available, use the literal tag `person`.
5. Capture changes during the session, not only at the end. After each new or changed requirement, synchronize the session ledger to both CSV and `.xlsx`. If the project has configured output paths, use them; otherwise use `requirements.csv` and `requirements.xlsx` in the project root. If the user requests a save at any point, synchronize immediately.
6. Use `scripts/requirements_to_csv.py` with both `--output` and `--excel`. Feed it the current full ledger, including stable `req_id` values, so existing records are updated rather than duplicated. Never overwrite files with an incompatible schema. Follow the input format in the User Manual.

## CSV

The canonical columns and definitions are documented in [references/csv-schema.md](references/csv-schema.md). CSV and Excel use the same columns. Do not add or rename columns without updating that schema and the serializer.
