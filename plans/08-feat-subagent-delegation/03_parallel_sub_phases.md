---
status: done
---

# Phase 3 - Parallel sub-phases in worktrees

## Overview

Let one main session hand two independent sub-phases of one feature to subagents, each in its own worktree, and bring the results back in phase order.
Lighter than the `sibling-worktree` skill, which opens a second full session for a second feature.
Context: [`00_start.md`](00_start.md) "Parallel sub-phases", Q6, Q9, Q11, Q12, Q13.
Runs after phase 2: both add lines to the skill's "The usual loop", so they are not disjoint files.
The Q9 test that opened this phase is done (findings below) and ran before phase 1.

## Goals

1. Know how `isolation: "worktree"` behaves when the subagent changes and commits something. Done.
2. A few lines in the tracked-development skill: when two sub-phases qualify, how a sub-plan says so, how the results come back.
3. `.claude/worktrees/` ignored in every repo.

## Plan

- Done: the Q9 test from a `claude -p` session in a scratchpad repo; findings below.
- Add `.claude/worktrees/` to `git/config__git__ignore.symlink` (Q13).
- Skill lines, next to phase 2's lines in "The usual loop":
  - two sub-phases qualify when neither needs the other's output and their files are disjoint;
  - the sub-plan says so in a body line, "Runs beside: NN, disjoint files: ...", set at the usual loop's review step (Q11);
  - each goes to a subagent with `isolation: "worktree"`, which commits on its worktree branch only, never on the feature branch, and does not push (Q12);
  - the main agent reviews each worktree branch's diff, brings it onto `feat/<NN_name>` in phase order, squashed into one commit per sub-phase when the branch has several (Q12), removes the worktree and its branch, runs the checks on the combined result, and does all plan-file edits itself.
- The first real use, on a feature with two independent sub-phases, belongs to the trial (phase 4), not to this phase.

## Out of scope

- A `plans.py` field for parallel phases, until the pattern is shown useful and common (Q11).
- Changes to the `sibling-worktree` skill.

## Done when

- The test's findings are recorded here.
- The skill lines are written and reviewed.
- `git check-ignore` reports `.claude/worktrees/x` as ignored in a repo with no local entry for it.

## What the implementation found

Q9 test, 2026-11-26, Claude Code 2.1.332: a throwaway repo in the session scratchpad, a `claude -p` sonnet session started in it, one sonnet subagent with `isolation: "worktree"` that appended a line and committed.

- The worktree is created inside the repo, at `<repo>/.claude/worktrees/agent-<agentId>`, on a new branch `worktree-agent-<agentId>`, started from the commit the main checkout was on.
- The `Agent` result carries `agentId`, `worktreePath` and `worktreeBranch`, so the main agent knows where to look without asking the subagent.
- While the subagent runs the worktree is `locked`; after it returns the lock is gone.
- A worktree with a commit is kept, branch and all, even after the parent session exits.
  The commit is in the same repo, so it is reachable from the main checkout: bringing it back is a `git merge` or `git cherry-pick` of `worktree-agent-<agentId>`, and cleanup is `git worktree remove` plus `git branch -D`.
- `.claude/` shows as untracked in the main checkout: nothing ignores it by default.
  The dotfiles `.gitignore` has no entry for it either.
- Not tested: whether uncommitted changes in the main checkout reach the worktree (presumably not, as it starts from a commit), and which commit it starts from when the main checkout is on a feature branch rather than the default branch.

Phase 3 run, 2026-11-26:

- `.claude/worktrees/` is in `git/config__git__ignore.symlink`; `git check-ignore` reports it ignored in a fresh repo with no local entry.
  Dotfiles already had `**/.claude/worktrees/` in its own `.git/info/exclude`, among other runtime paths that look written by Claude Code itself; the headless probe repo had none, so the global line is still needed.
- The skill's "Parallel sub-phases" section is written.
  The closing review fixed two things: the plan files are excluded from the disjoint-files test, since only the main agent edits them, and the base check uses the commit noted before the subagents start, not the feature branch's tip, which moves once the first branch is brought in.
- Still untested: a real parallel run on a feature branch; it belongs to the trial.
