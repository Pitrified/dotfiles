# implementation tracking

Push clearly planned, easy work from the main agent to smaller subagents (sonnet, haiku) with a set model and effort, try running independent sub-phases in parallel worktrees, and audit the delegations for about two weeks so the instructions can be tuned on data.
Analysis and decisions in [`00_start.md`](00_start.md).

## Key decisions

- Three places, one concern each (Q2): a permanent "Delegation" section in `CLAUDE.md`, a few lines in the tracked-development usual loop, a temporary `rules/subagent-audit.md` for the trial.
- Raw audit data stays in `~/.cache/subagent-audit/`, never committed (Q3).
  Dotfiles keeps only the harvest script and the closing `audit_findings.md`, with broad notes and nothing specific to a repo.
- Numbers come from a script over the saved transcripts; the main agent writes only its verdict on each run (Q7).
- About one run in four changes one setting on purpose (Q5).
  Double work and main-agent reviews are accepted costs; no workaround from a small agent is committed to a repo.
- Parallel sub-phases are marked by a line in the sub-plan body; a frontmatter field only if the pattern turns out useful and common (Q11).

## Phases

| #  | Phase                             | Plan                                                       | Status  |
| -- | --------------------------------- | ---------------------------------------------------------- | ------- |
| 1  | Harvest script and baseline       | [`01_harvest_and_baseline.md`](01_harvest_and_baseline.md) | planned |
| 2  | Delegation rules and audit rule   | [`02_delegation_rules.md`](02_delegation_rules.md)         | planned |
| 3  | Parallel sub-phases in worktrees  | [`03_parallel_sub_phases.md`](03_parallel_sub_phases.md)   | draft   |
| 4  | Trial and close-out               | [`04_trial_and_close.md`](04_trial_and_close.md)           | draft   |

Status values: draft / planned / in progress / done / superseded / discarded.

## Log

Append-only. Newest at the bottom.

- 2026-11-26 : bootstrapped the folder; research on subagent model and effort settings, local inventory of 216 past subagent runs; Q1-Q8 answered and folded in.
- 2026-11-26 : Q9-Q11 answered. First worktree-isolation test refused: the session was started in `/home/pmn`, not a repo, so worktrees come from the session's start directory. The rest of the test moves to phase 3.
