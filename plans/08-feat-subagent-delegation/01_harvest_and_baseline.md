---
status: done
---

# Phase 1 - Harvest script and baseline

## Overview

Build the script that reads the saved subagent runs, run it over the 216 runs from before the rule, and judge a sample of them, so phase 2 writes the rules from what already went wrong rather than from guesses.
Context: [`00_start.md`](00_start.md), Q7, Q8, Q10.

## Goals

1. A script, `harvest.py` in this folder, standard library only, that reads `~/.claude/projects/*/*/subagents/agent-*.{meta.json,jsonl}` and the parent session's `Agent` call, and writes one row per run to `~/.cache/subagent-audit/`.
2. Numbers for every past run.
3. A judgment of about 20 sampled runs, with the main agent checking the result.
4. A short list of delegation pitfalls from the sample, ready for phase 2.

## Plan

- Row fields, per run: date, session id, project dir (the cwd, no repo content), agent type, requested model, model used, effort, whether the model was named, spawn depth, finished, task-prompt length in tokens (estimated from characters), token totals (input, cache creation, cache read, output, thinking), tool-use count, duration.
- Newer `meta.json` files (seen 2026-11-26) also carry `effort`, `pickedEffortModel`, `spawnedWithWorktree`, `worktreePath` and `worktreeBranch`; older ones may not, so read them when present and fall back to the jsonl and the parent call.
- From the parent session: the `Agent` call's `model` / `effort` / `isolation` parameters and the length of the result, joined on `toolUseId`.
- Join point for later: `agentId`, which phase 2's agent-written records will carry.
- Main-agent cost proxies, rough (an order of magnitude, not token-exact): the delegation prompt's length, and the parent's tokens from the hand-back to its next unrelated action.
- Output: `runs.jsonl` and a short summary (counts and medians by model, effort, agent type and `spawnDepth`) in `~/.cache/subagent-audit/`.
- Sample of about 20: cover sonnet vs no model named, short vs long prompts, several projects.
- Judgment by a sonnet subagent with a fixed rubric, saved as `judge_prompt.md` in this folder so phase 4 reuses it; per run:
  - was the prompt enough for the task (goal, output format, boundaries);
  - did the result answer it;
  - what did the parent do next (used as is, fixed, redid, ignored);
  - one line on what should have been different.
  The main agent checks the subagent's findings against a few of the transcripts before using them.
  This run is itself the first delegation, so it gets an audit record.

## Out of scope

- The rules themselves (phase 2).
- Any change to settings, hooks or the Claude Code config.
- Keeping any of the raw output in dotfiles.

## Done when

- `harvest.py` runs over all saved runs without errors and its row count matches the number of `meta.json` files.
- The summary and the judged sample exist in `~/.cache/subagent-audit/`, and `judge_prompt.md` is in this folder.
- The pitfalls list is written in this sub-plan's findings section, in broad terms with no repo details.

## What the implementation found

Run 2026-11-26 over 219 runs (218 from before the rule, plus the judge itself), all rows complete.

The transcript format, as the script reads it:

- An assistant message is split over several records, one per content block, each repeating the usage; counting it once needs a dedupe on the message id.
- A background run hands back as a separate `<agent-message from="<id>">`: in newer sessions a `queued_command` attachment, in older ones (2.1.309) a user message marked `isMeta`.
  A newer foreground run returns a stub tool result that points to that agent-message, so the stub is not the report.
- The harness's `totalTokens` is the size of the run's final context, not a sum.
  The script keeps both: `tokens_processed` (every request summed, cache reads included) and `context_final_tokens`.
- Runs of a parallel batch hand back one after another, so the parent's reaction to one run is often the reaction to the whole batch.
  The review-cost proxy gives each run the whole batch's reaction, which over-counts per run; for the judge, those runs often stay `unclear`.
- Transcripts are kept 365 days (`cleanupPeriodDays`), so the trial's data will still be there at the end.

Baseline numbers (medians, from `summary.md`):

- Half the runs named no model and ran on the parent's Opus: about 350k processed tokens and 95 s per run, against about 230k and 35 s for the runs that named sonnet.
  The two groups did different tasks, so this is not a clean comparison; it is the gap the deliberate variation of phase 4 can check.
- Every run used `medium` effort (inherited), except one test run at `low`; effort has never been set on purpose.
- No run spawned another (`spawnDepth` 1 everywhere).
- Most prompts are short (median about 50 tokens), because most runs point to a skill file that holds the whole specification.

The judged sample (20 runs, stratified over named and unnamed model, prompt length and project; one project dominates the data):

- 19 of 20 prompts were judged enough, 20 of 20 results answered the task, 13 used as is, 2 with small fixes, 5 unclear (parallel batches).
- The judge is lenient: it judged from short case files, which favour success. Its quotes were all found in the case files.

Delegation pitfalls, for phase 2:

1. A prompt that states the current state without checking it (a clean tree, an expected batch size) is wrong at the edges; the subagent has to catch it. State only what was checked.
2. A short prompt that points to a file works when that file holds the goal, the steps, the output format and the boundaries; the pointer is a good pattern, not a terse prompt.
3. One very large multi-part build returns a large diff that the parent re-reads and patches; split it into parts, each with its own check.
4. "Worth a human look" flags from subagents tend to be deferred and pile up; the prompt should say what to do with them, or the parent should handle them before the next batch.
5. Parallel subagents doing judgement work share no glossary or consistency check; give them a shared reference, or check consistency across their results.
6. A survey prompt that does not say which decision it feeds does not get the headline finding first; say what the answer is for.
7. Verification the subagent could run (a gold check, an output check) is left to the parent; ask for it in the prompt.
8. A rulebook the subagent follows can contradict itself; the subagent then flags it instead of finishing, which is the right behaviour to keep.
