---
status: done
---

# Phase 2 - Delegation rules and audit rule

## Overview

Write the delegation rules where Q2 placed them, using the pitfalls phase 1 found, and switch on the audit trial.
Context: [`00_start.md`](00_start.md), depends on [`01_harvest_and_baseline.md`](01_harvest_and_baseline.md).

## Goals

1. A "Delegation" section in `claude/claude__CLAUDE.md.symlink`, about ten lines.
2. A few lines in the tracked-development skill's "The usual loop", pointing to that section.
3. A temporary rule file, `claude/claude__rules__dotfiles.symlink/subagent-audit.md`, deployed through the folder link `~/.claude/rules/dotfiles/` (Q15, Q16), with `python.md` moved into the same folder.

## Plan

- `CLAUDE.md` section:
  - worded as a standing request from the user, so it overrides the harness default against spawning and against setting effort;
  - when to delegate: a step that is planned, bounded and checkable (Q6);
  - it applies to the main session only: at most one layer of spawning, so a subagent does its task itself and spawns no agents (Q14);
  - the ladder from `00_start.md` ("A first draft of the ladder"), with model and effort named on every call;
  - the prompt contract: goal, output format, tools to use, boundaries, "do not commit" (a worktree subagent commits on its worktree branch only, as phase 3 describes);
  - the main agent reviews every result (reads the diff, runs the checks) before using or committing it.
- Skill lines in "The usual loop": the implement and fix steps may go to a subagent; review, verify, commit and plan-file edits stay with the main agent.
- Audit rule file:
  - the end date (about 2026-12-10) and the record goal (about 20);
  - after each subagent run: review it, then append one record to `~/.cache/subagent-audit/records.jsonl` with `agentId` and the judgment fields from `00_start.md`;
  - about one run in four changes one setting on purpose and records which, picked roughly: by the share of varied records in the cache or by a random draw under 0.25;
  - records are written by the main session only, never by a subagent (Q14);
  - how to end the trial: delete the rule file and its symlink, nothing else to undo;
  - no workaround from a small agent is committed: fix it properly or redo it.
- The rule file and the `CLAUDE.md` section are self-contained: the record fields are written out in the rule file, and neither file names this plan folder or a `Qn`.
  `plans.py check --citations` cannot enforce that here (the dotfiles folders use hyphenated names the script does not match), so check it by reading the diff.
- Deploy through one linked folder, `claude/claude__rules__dotfiles.symlink/` as `~/.claude/rules/dotfiles/`, because a symlinked rule loads only when its target ends in `.md` (Q15); move `python.md` there too, remove the two old links by hand, and update the README, the installer docstring and the `CLAUDE.md` line that name the old path (Q16).

## Out of scope

- Parallel sub-phases (phase 3).
- Any settings, env var or hook change.

## Done when

- The three files are in place and `~/.claude/rules/dotfiles/subagent-audit.md` resolves to the dotfiles copy.
- A new session lists the rule, and one test delegation produces a record that joins with the harvest on `agentId`.

## What the implementation found

- The `Delegation` section works in a fresh `claude -p` session: asked to delegate a line count, it picked `Explore` on `haiku` at `low`, wrote a prompt with goal, purpose, tools, output, boundaries, a check, and the closing subagent line, and reran the check itself.
- The audit rule does not load in a new session, though its symlink resolves; raised as Q15 in `00_start.md`.
  So no test record existed at first, and the phase stayed `in progress` until Q15 and Q16 were settled.
- Cause, from three probes: a symlinked rule loads only when its target ends in `.md`, and not from `/tmp`; every dotfiles rule, `python.md` included, had never loaded.
  Fixed by deploying the rules as one linked folder, `~/.claude/rules/dotfiles/`; README, installer docstring and the `CLAUDE.md` path line updated.
- Re-test in a fresh session: the audit rule loads, `python.md` loads once a `.py` file is read, a test delegation (haiku, low) wrote its record, and all three records so far join the harvest on `agentId`.
