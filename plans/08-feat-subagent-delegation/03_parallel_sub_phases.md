---
status: draft
---

# Phase 3 - Parallel sub-phases in worktrees

## Overview

Let one main session hand two independent sub-phases of one feature to subagents, each in its own worktree, and bring the results back in phase order.
Lighter than the `sibling-worktree` skill, which opens a second full session for a second feature.
Context: [`00_start.md`](00_start.md) "Parallel sub-phases", Q6, Q9, Q11.
Can run beside phase 2: it edits the skill only, not `CLAUDE.md` or the rule file.

## Goals

1. Know how `isolation: "worktree"` behaves when the subagent changes and commits something.
2. A few lines in the tracked-development skill: when two sub-phases qualify, how a sub-plan says so, how the results come back.

## Plan

- Finish the Q9 test from a session started inside a git repo.
  The first attempt showed worktrees come from the session's start directory.
  Option: start a short `claude -p` session in the scratchpad probe repo, which spawns one sonnet subagent with `isolation: "worktree"` that commits one line.
  Negotiate before running it: it starts a separate Claude session.
- Record: where the worktree lives, its branch name, whether the commit is reachable from the main checkout, whether it is cleaned up after a change.
- Skill lines:
  - two sub-phases qualify when neither needs the other's output and their files are disjoint;
  - the sub-plan says so in a body line, "Runs beside: NN, disjoint files: ...", set at the usual loop's review step (Q11);
  - the main agent reviews each result, brings it onto `feat/<NN_name>` in phase order, runs the checks on the combined result, and does all plan-file edits itself.
- Try it once on a real feature with two independent sub-phases, if one comes up during the trial.

## Out of scope

- A `plans.py` field for parallel phases, until the pattern is shown useful and common (Q11).
- Changes to the `sibling-worktree` skill.

## Done when

- The test's findings are recorded here.
- The skill lines are written and reviewed.

## What the implementation found
