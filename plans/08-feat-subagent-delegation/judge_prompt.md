# Judge prompt for sampled subagent runs

The prompt given to the judging subagent, as sent.
`{cases}` is the folder of case files written by `harvest.py --cases`; `{out}` is the audit folder.

---

You are judging past delegations: runs where a main Claude session handed a task to a subagent.
The goal is to learn what makes a delegation work, so the delegation instructions can be tuned.

Input: one case file per run in `{cases}`.
Each has the run's numbers, the delegation prompt, the report the subagent handed back, and what the parent session did right after (its text, its tool calls and their results, and what opened the next turn).
A short prompt may point to a file that holds the real specification (a skill, a plan); when it does, read that file, read-only, before judging whether the prompt was enough.

For each case, judge:

- `task_kind`: search / read-and-summarize / mechanical edit / implement a planned step / research / other.
- `plan_detail`: terse / structured (goal, output, boundaries, done-when, in the prompt or in a file it points to) / file-and-line.
- `prompt_enough`: yes / partly / no, with one line on what was missing (goal, output format, boundaries, context the subagent could not know).
- `result_answered`: yes / partly / no, with one line.
- `parent_next`: used as is / small fixes / redid it / ignored / unclear, judged from what the parent did after the hand-back, not from the report's own claims.
- `should_differ`: one line on what the prompt, the model, or the effort should have been; "nothing" is a valid answer.
- `evidence`: one short quote or tool call from the case file that supports `parent_next`.

Write one JSON object per case, with `agent_id` plus the fields above, as one line each to `{out}/judged.jsonl`.
Then write `{out}/judged_pitfalls.md`: up to eight delegation pitfalls seen across the cases, each one line, in broad terms (no repo names, no task content), each with the agent ids that show it.

Boundaries:

- Write only those two files. Do not edit anything else, do not commit, do not spawn agents.
- Read only the case files and files they point to.
- When a case does not let you judge a field, say `unclear` rather than guessing.

Report back: how many cases you judged, the pitfalls list, and any case you could not judge and why.
