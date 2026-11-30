# Goals
- Generate an agent skill called `vibe-to-reqs` to extract explicit and implicit software requirements from vibe coding prompts.
- The skill must collect the following infromation: req_id,captured_at,source,user,requirement,category,requirement_type,rationale,evidence,confidence,status,notes.
- The extracted requirements must follow the basic rules: `Non-Ambiguity`, `Atomicity` and `Testable`.
- The software requirements prioritization technique `MoSCoW` must be used.
- The skill must try to collect the user identification of some kind. If that is not possible, just specify a tag - `person`. 
- Produce during the vibe coding sessions, in real time, both a CSV and Excel files with the contents.
- The coder might explicitly ask to the skill to save the session data at any time.
- The skill must run at least on `Codex`, `Claude` and `Cursor` agents, but not limited to these.
- Produce an Installation Manual and an User Manual for the skill.
