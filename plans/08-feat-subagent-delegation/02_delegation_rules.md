---
status: planned
---

# Phase 2 - Delegation rules and audit rule

## Overview

Write the delegation rules where Q2 placed them, using the pitfalls phase 1 found, and switch on the audit trial.
Context: [`00_start.md`](00_start.md), depends on [`01_harvest_and_baseline.md`](01_harvest_and_baseline.md).

## Goals

1. A "Delegation" section in `claude/claude__CLAUDE.md.symlink`, about ten lines.
2. A few lines in the tracked-development skill's "The usual loop", pointing to that section.
3. A temporary rule file, `claude/claude__rules__subagent-audit.md.symlink`, deployed to `~/.claude/rules/subagent-audit.md`.

## Plan

- `CLAUDE.md` section:
  - worded as a standing request from the user, so it overrides the harness default against spawning and against setting effort;
  - when to delegate: a step that is planned, bounded and checkable (Q6);
  - the ladder from `00_start.md` ("A first draft of the ladder"), with model and effort named on every call;
  - the prompt contract: goal, output format, tools to use, boundaries, "do not commit";
  - the main agent reviews every result (reads the diff, runs the checks) before using or committing it.
- Skill lines in "The usual loop": the implement and fix steps may go to a subagent; review, verify, commit and plan-file edits stay with the main agent.
- Audit rule file:
  - the end date (about 2026-12-10) and the record goal (about 20);
  - after each subagent run: review it, then append one record to `~/.cache/subagent-audit/records.jsonl` with `agentId` and the judgment fields from `00_start.md`;
  - about one run in four changes one setting on purpose and records which;
  - no workaround from a small agent is committed: fix it properly or redo it.
- Check how `install.py` deploys `claude__rules__*.symlink` and use the same path as `python.md`.

## Out of scope

- Parallel sub-phases (phase 3).
- Any settings, env var or hook change.

## Done when

- The three files are in place and `~/.claude/rules/subagent-audit.md` resolves to the dotfiles copy.
- A new session lists the rule, and one test delegation produces a record that joins with the harvest on `agentId`.

## What the implementation found
