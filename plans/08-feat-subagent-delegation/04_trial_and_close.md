---
status: in progress
---

# Phase 4 - Trial and close-out

## Overview

Run normal work with the rules on for about two weeks, then read the data, write the findings and tune the rules.
Context: [`00_start.md`](00_start.md), Q4, Q5; depends on [`02_delegation_rules.md`](02_delegation_rules.md).

## Goals

1. About two weeks (around 2026-12-10) and about 20 records, both rough and assessed as the instructions get iterated (Q4).
2. `audit_findings.md` in this folder: broad good and bad notes that support the rule changes, nothing specific to a repo.
3. The `CLAUDE.md` ladder and prompt contract tuned from the findings.
4. The temporary audit rule removed.

## Plan

- During the trial, no work in this folder except a log line when the rules are adjusted mid-trial.
- Try parallel sub-phases once, if a feature with two independent sub-phases comes up.
- At the end: run `harvest.py`, join on `agentId` (leaving out records with `plan: "test"`), read the result by model, effort, plan detail and verdict; reuse `judge_prompt.md` for any sample that needs a second read.
- Questions the findings answer:
  - how much plan a small agent needs, and what that plan costs the main agent;
  - how small an agent can go per kind of task;
  - which effort levels paid off;
  - whether the parallel sub-phases were used and worth it.
- Write `audit_findings.md`, propose the rule edits as questions in `00_start.md`, fold them in.
- Delete `claude/claude__rules__dotfiles.symlink/subagent-audit.md`; the folder link stays for `python.md`.
- `~/.cache/subagent-audit/` can then be deleted at any time.

## Out of scope

- Keeping raw records or reports in dotfiles.

## Done when

- `audit_findings.md` is written and the rule edits it supports are folded in.
- The audit rule is no longer loaded in a new session.

## What the implementation found
