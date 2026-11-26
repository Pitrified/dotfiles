# Subagent audit trial

Temporary, until about 2026-12-10 and about 20 records; both are rough, and the trial ends when its records are read.
For the main session only: a subagent skips this file (its prompt says it is one).

The trial records how each delegation went, so the "Delegation" section of `CLAUDE.md` can be tuned on data.
The numbers (tokens, tools, duration, model, effort) are read later by a script from the saved transcripts; the record holds only the judgment.

## After each subagent run

Review the result first, as `CLAUDE.md` asks: read the diff, rerun the checks.
Then append one JSON line to `~/.cache/subagent-audit/records.jsonl` (create the folder if it is missing):

- `agentId`: from the `Agent` result;
- `date`: `YYYY-MM-DD`;
- `repo`: the repo folder name, or the working folder when it is not a repo;
- `plan`: `<folder>/<NN>` for tracked work, the plan folder and its phase number, e.g. `"24_partial_false_friend_meanings/04"`, with `00` for work on `00_start.md`; else `null`.
  Anything more (a batch id, "brainstorm") goes in `fix_notes`, not here;
- `model`, `effort`: as set on the call;
- `varied`: `null`, or the one setting changed on purpose and from what, e.g. `"model: haiku instead of sonnet"`;
- `batch`: `null`, or `{"id": "<short name>", "size": <runs>}` when the run is one of several alike runs sent for the same step (a labelling or review wave).
  Every run of the batch gets its own record with the same `batch`; when the review was one sample across the whole batch, say so in `fix_notes`;
- `task_kind`: search / read-and-summarize / mechanical edit / implement a planned step / research / review or labelling batch / other;
- `plan_detail`: terse / structured (goal, output, boundaries, checks, in the prompt or in a file it points to) / file-and-line;
- `verdict`: accepted as is / small fixes by the main agent / redone by the main agent / redone by a new subagent;
- `fix_notes`: what had to be fixed, one or two lines;
- `would_change`: what the prompt, model or effort should have been, one line.

## Varying one setting

About one run in four changes one setting on purpose: the model one step down the ladder, the effort one level, or a terse prompt instead of a structured one.
Pick it roughly: by the share of non-null `varied` in the records so far, or by a random draw under 0.25.
Double work when the smaller setting fails is an accepted cost.
A workaround from a subagent is still never committed: fix it properly or redo it.

## Ending the trial

Delete this file in dotfiles, `claude/claude__rules__dotfiles.symlink/subagent-audit.md`; nothing else needs undoing.
The records stay in `~/.cache/subagent-audit/` until they have been read, then that folder can go.
