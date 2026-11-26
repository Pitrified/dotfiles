---
status: in progress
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
