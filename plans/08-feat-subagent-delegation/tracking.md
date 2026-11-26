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
- At most one layer of subagent spawning: the delegation rule and the audit records are for the main session only (Q14).
- Parallel sub-phases are marked by a line in the sub-plan body; a frontmatter field only if the pattern turns out useful and common (Q11).
- A worktree subagent commits on its own `worktree-agent-<id>` branch only; the main agent brings it onto the feature branch, squashed into one commit per sub-phase when needed (Q12).
  `.claude/worktrees/` is ignored globally, in the git ignore file dotfiles deploys (Q13).

## Phases

| #  | Phase                             | Plan                                                       | Status  |
| -- | --------------------------------- | ---------------------------------------------------------- | ------- |
| 1  | Harvest script and baseline       | [`01_harvest_and_baseline.md`](01_harvest_and_baseline.md) | done        |
| 2  | Delegation rules and audit rule   | [`02_delegation_rules.md`](02_delegation_rules.md)         | done        |
| 3  | Parallel sub-phases in worktrees  | [`03_parallel_sub_phases.md`](03_parallel_sub_phases.md)   | done        |
| 4  | Trial and close-out               | [`04_trial_and_close.md`](04_trial_and_close.md)           | in progress |

Status values: draft / planned / in progress / done / superseded / discarded.

## Log

Append-only. Newest at the bottom.

- 2026-11-26 : bootstrapped the folder; research on subagent model and effort settings, local inventory of 216 past subagent runs; Q1-Q8 answered and folded in.
- 2026-11-26 : Q9-Q11 answered. First worktree-isolation test refused: the session was started in `/home/pmn`, not a repo, so worktrees come from the session's start directory. The rest of the test moves to phase 3.
- 2026-11-26 : cut branch `feat/08-feat-subagent-delegation` from master.
  Q9 test done in a throwaway scratchpad repo via a `claude -p` sonnet session: the worktree is `<repo>/.claude/worktrees/agent-<id>` on branch `worktree-agent-<id>`, kept with its commit after the session ends, reachable from the main checkout; `.claude/` is not ignored by default.
  Findings in `03_parallel_sub_phases.md`; Q12 (committing in a worktree) and Q13 (ignoring `.claude/worktrees/`) raised.
- 2026-11-26 : Q12-Q13 folded in; phase 3 to `planned`, sequenced after phase 2 since both edit the skill's usual loop.
  Review of phases 1-4: claims checked (218 runs on disk, newer meta files carry effort and worktree fields, `~/.config/git/ignore` is a live symlink into dotfiles, `python.md` deploy path confirmed); `plans.py` does not match this repo's hyphenated folder names, so its checks do not run here.
  Corrections: phase 1 reads the new meta fields; phase 2 rule files are self-contained with no plan citations; the first real parallel run moved from phase 3 to phase 4.
  Finding raised as Q14 (subagents inheriting the push to delegate).
- 2026-11-26 : Q14 folded in (one layer of spawning at most). Add/remove pass answered: added a `spawnDepth` summary, an end-of-trial line in the audit rule, and a saved judge rubric; kept both cost proxies (rough), the rough one-in-four variation and phase 3 as its own phase.
- 2026-11-26 : phase 1 done. `harvest.py` reads all 219 saved runs with no gaps; `--cases` writes case files for a sample; `judge_prompt.md` holds the rubric.
  Fixed on the way: duplicate usage records, older and newer hand-back formats, foreground stub results, parallel batches handing back one after another.
  The judge (sonnet, medium) judged 20 sampled runs; 3 re-judged after the case-file fix; its quotes checked. Its own audit record is the first in `records.jsonl`.
  Baseline and eight broad pitfalls in `01_harvest_and_baseline.md`. Closing review: no further defects; the judge's leniency and the one dominant project are noted there as limits.
- 2026-11-26 : phase 2 implemented (commit eddbe83): `Delegation` section in `CLAUDE.md`, delegation lines in the usual loop, `rules/subagent-audit.md` deployed with `install.py`.
  Verification: the `Delegation` section works in a fresh session; the audit rule does not load, likely because its symlink target ends in `.symlink` (and `python.md` likewise never loaded). Raised as Q15; loop stopped.
- 2026-11-26 : Q15 probe: no new symlinked rule loads, whatever the target's extension or a folder layout; `python.md` never loads either; only the older `local-box.md` link does. Cause not found yet; reported back before choosing a fix.
- 2026-11-26 : Q15 second probe and docs check: a plain file and a link to a `.md` under `~/repos/` both load; the first probe's targets were all under `/tmp`, so it did not test the extension. Docs: symlinks supported, skipped only in Cowork or on network paths.
- 2026-11-26 : Q15 third probe: settled, a symlinked rule loads only when its target ends in `.md` (and not from `/tmp`); a linked folder of `.md` files works, path-scoped rules included. Every dotfiles rule, `python.md` included, has never loaded. Fix raised as Q16.
- 2026-11-26 : phase 2 done (commits eddbe83, 0f491d9). Rules deployed as the folder `~/.claude/rules/dotfiles/` (Q16), which also fixes `python.md`; fresh-session re-test passes and the records join the harvest.
  Closing review: phase 4 leaves out `plan: "test"` records; the brainstorm's old deploy path noted as superseded.
- 2026-11-26 : phase 3 done (commit 817ca01 plus review fixes): global ignore of `.claude/worktrees/`, "Parallel sub-phases" in the skill's usual loop. Closing review fixed the disjoint-files wording and the base check.
- 2026-11-26 : phase 4 started: the audit rule loads in new sessions from today; trial to about 2026-12-10 and about 20 records. Records so far: 2 real, 1 test.
- 2026-11-26 : first look at 18 records from three sessions: all valid and joined to the harvest, model and effort accurate; two varied runs gave real findings (label definitions in the prompt, an explicit page-fetch instruction for research).
  Mid-trial rule change: a `batch` field (nine records were one labelling wave judged on one shared sample), a `review or labelling batch` task kind (`other` was used 10 times), and a fixed `plan` format `<folder>/<NN>`. Earlier records stay as written.
