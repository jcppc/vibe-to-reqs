# CSV schema

UTF-8 CSV with a header row, comma delimiter, and standard CSV quoting. Keep the columns in this exact order:

| Column | Meaning |
|---|---|
| `req_id` | Stable requirement identifier. Keep it unchanged when updating a requirement; generated when omitted. |
| `captured_at` | UTC capture time in ISO 8601 format; generated when omitted. |
| `source` | Session, conversation, prompt, ticket, or file identifier supplied by the user. |
| `user` | User-provided name or handle, or the fallback tag `person` when no identifier is available. |
| `requirement` | One concise, testable expected behavior or constraint. |
| `category` | `functional`, `usability`, `reliability`, `performance`, `security`, `privacy`, `compatibility`, `accessibility`, `maintainability`, `deployment`, or `other`. |
| `requirement_type` | `explicit` or `implicit`. |
| `rationale` | Why this is a requirement, especially the reasoning for inferred items. |
| `evidence` | Short exact excerpt or a precise pointer to the source. |
| `confidence` | `high`, `medium`, or `low`. |
| `status` | `proposed`, `confirmed`, `implemented`, `deferred`, or `rejected`. Default `proposed`. |
| `notes` | Optional context, dependencies, or unresolved questions. |

Do not place multiple requirements in one row. Empty optional values are represented by empty cells. A repeated `req_id` updates the existing requirement when the serializer synchronizes a session ledger.
