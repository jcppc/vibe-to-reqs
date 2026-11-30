# User manual

## Extract requirements

Use the `vibe-to-reqs` skill during the coding session. It captures explicit requests and well-supported implicit constraints as they arise, then synchronizes both output files. You can also ask it to save the current session ledger at any time. For a one-time review, ask:

> Review this conversation for explicit and implicit software requirements. List each separately, classify it, quote supporting evidence, explain inferences, and assign confidence. Do not treat your own suggestions as user requirements.

The agent returns concise, testable requirements and marks each as explicit or implicit. Review low-confidence items and update their status or notes as decisions are made. It uses a user-provided name or handle when available and otherwise tags the user as `person`.

## Save as CSV and Excel

Have the agent produce JSON in this format, then run the included serializer:

```json
{
  "requirements": [
    {
      "req_id": "req-001",
      "source": "chat-42",
      "user": "person",
      "requirement": "The interface must remain usable on narrow mobile screens.",
      "category": "usability",
      "requirement_type": "implicit",
      "rationale": "The user repeatedly describes mobile use and requests controls remain visible.",
      "evidence": "I need to use this from my phone while commuting.",
      "confidence": "medium",
      "status": "proposed",
      "notes": "Confirm minimum supported width."
    }
  ]
}
```

```sh
python3 vibe-to-reqs/scripts/requirements_to_csv.py requirements.json \
  --output data/requirements.csv --excel data/requirements.xlsx --source "project-session" --user "person"
```

`--source` and `--user` supply defaults for rows that omit them. Row-level values take precedence. The script generates missing `req_id` values and timestamps, defaults missing users to `person`, and defaults status to `proposed`. It validates category, type, confidence, and status values. Reusing a `req_id` updates the matching row in both files, so the agent can synchronize the full ledger repeatedly without duplicating records. Incompatible existing schemas are rejected. With no paths specified, it writes `requirements.csv` and `requirements.xlsx` in the current directory. Use `--help` for command options.

The Excel workbook contains the same canonical columns as the CSV, with a frozen header row and filters. Both formats are synchronized by `req_id`. The Excel updater supports workbooks created by this serializer and refuses to replace an incompatible workbook. The canonical columns and allowed values are listed in `vibe-to-reqs/references/csv-schema.md`.
