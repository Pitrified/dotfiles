---
status: in progress
priority: 0
description: |
  Push clearly planned, easy work from the main agent to smaller subagents (sonnet, haiku) with a set effort,
  run independent sub-phases in parallel worktrees, and run a two-week audit that records how each
  delegation went, so the instructions can be tuned on data.
---

# 08 - feat: delegate planned work to smaller subagents, with an audit trial

## The note

In the user's words, 2026-11-26:

> we want to push more for subagent usage. clearly planned, easy tasks should be delegated to a smaller agent like sonnet and opus.
>
> 1. search online a bit for patterns
> 2. is it better to place this in the general claude or the tracked dev skill or both
> 3. we want to do some auditing as we get used to the subagent approach, so like for a couple of weeks we want some additional instructions after the subagent saying to review the result, gather usage data, dump it somewhere with some metadata of the session - so that we can tweak the instructions.
> like how aggressively we need to plan for a small agent to work well (and whether such a strong plan cost much on the big agent) - how small an agent can be - whether we can set reasoning as well as the agent (like sonnet medium/high/xhigh) - and so on.

This file is the brainstorm only: nothing is written into `CLAUDE.md`, the skill or the rules yet.

## Research

### Mechanics, from the Claude Code subagent docs

Read 2026-11-26 against Claude Code 2.1.331 (`code.claude.com/docs/en/sub-agents`).

- **Model.** The `Agent` call takes a per-call `model` (aliases `sonnet`, `opus`, `haiku`, `fable`).
  Precedence, first match wins: the per-call parameter, the agent definition's `model` frontmatter, `CLAUDE_CODE_SUBAGENT_MODEL`, the parent's model.
  `CLAUDE_CODE_SUBAGENT_MODEL_FORCE=1` pins one model on every subagent and ignores the other two; forks always run on the parent's model.
- **Effort.** Yes, it can be set with the model, so "sonnet at high" is a real setting.
  Per-call `effort` (`low` / `medium` / `high` / `xhigh` / `max`, available levels depend on the model) overrides the frontmatter `effort`.
  `CLAUDE_CODE_EFFORT_LEVEL` overrides both.
  With neither set, the level comes from the spawner's effort, then `CLAUDE_CODE_SUBAGENT_EFFORT`, then the session's.
  There is no per-subagent thinking toggle.
- **Context.** A subagent does not get the Claude Code system prompt; its prompt is the definition body plus the task text.
  Checked locally: the last 58 `general-purpose` runs on this box all received the user `CLAUDE.md` and rules; the built-in `web-fetch` agent did not.
- **Cost.** Subagent requests count against the same usage limits as the main session.
  There is no per-subagent cost report beyond `/tasks` and the result's `subagent_tokens` / `tool_uses` / `duration_ms` line.

### Harness wording that the new rule has to override

The `Agent` tool description in the main session says: do not spawn agents unless the user asks, and only when the user explicitly says to use a subagent.
It also says to set `effort` only when the user, `CLAUDE.md` or a skill explicitly asks.
So the rule has to be worded as a standing request from the user, naming model and effort, or the harness default wins.
This is the same mechanism as the "Scope" section of `CLAUDE.md` overriding "act when you have enough information".

### Patterns from the web

- **Delegation prompt contract** (Anthropic, multi-agent research system).
  Each subagent prompt states an objective, an output format, which tools and sources to use, and the task boundaries.
  Short prompts ("research X") led to misread tasks and duplicated work.
- **Cost of going multi-agent** (same source).
  Agents use about 4x the tokens of a chat, multi-agent setups about 15x.
  Token usage alone explained 80% of the performance variance in their eval.
  Opus lead with Sonnet subagents beat single Opus by 90.2% on research, but they call most coding tasks a weaker fit: fewer parallel parts, more shared context.
- **Evaluation** (same source).
  About 20 representative cases are enough early on, because early effects are large.
  An LLM judge with one rubric and a pass/fail works best when the answer is checkable; judge the end state, not the steps.
- **Model routing** (community guides, unverified numbers).
  The usual split is the large model for planning and review, sonnet for implementation, haiku for lookups and file navigation.
  One pattern starts at haiku and escalates to sonnet when validation fails.
  Savings claims of 30-50% are not backed by data I could check.
- **SubagentStop hook** (community posts and Claude Code issues).
  The payload carries `agent_id` and `agent_transcript_path` but no token counts.
  Reported bugs: the transcript can be incomplete when the hook fires, and many stop events have no transcript file.

### What is already on this box

- 216 subagent transcripts under `~/.claude/projects/<project>/<session>/subagents/`.
  - 101 `general-purpose` on `sonnet` and 3 `Explore` on `sonnet`, model named in the call.
  - 111 `general-purpose` with no model named, so on the parent's model.
  - 1 `web-fetch` on haiku.
- Each run has `agent-<id>.meta.json`: `agentType`, `description`, `toolUseId`, `model`, `modelNotNamed`, `finished`, `spawnDepth`, `requestShape`.
- Each `agent-<id>.jsonl` holds the task prompt (first user line), every message's `usage` (input, cache creation, cache read, output, thinking tokens), `effort`, `requestedModel`, timestamps, `cwd`, `gitBranch`.
- The parent session's jsonl holds the `Agent` call itself (prompt, model, effort) and the result, joined by `toolUseId` / `agentId`.

So nearly every number the audit wants is already on disk.
The audit only has to add what is not: the main agent's judgment of the result.

## Placement (question 2)

Three places, each holding one concern:

- **`CLAUDE.md`, a new "Delegation" section, permanent.**
  The standing request to delegate, the model and effort ladder, the delegation prompt contract, and "review the result yourself".
  It applies to every repo and every kind of work, tracked or not.
  Short: about ten lines.
- **`tracked-development` skill, a few lines in "The usual loop", permanent.**
  A sub-plan step is the natural unit to delegate: it already has goals, out-of-scope and "Done when", which is the contract a small agent needs.
  The loop's implement step (and some fix steps) may go to a subagent; the review, verify and commit steps stay with the main agent.
  The skill points to the `CLAUDE.md` rule rather than restating it.
- **A temporary rule file, `~/.claude/rules/subagent-audit.md`, for the trial only.**
  Deployed as `claude/claude__rules__subagent-audit.md.symlink`, like `python.md`, and with no `paths:` frontmatter so it loads in every session.
  Superseded by Q15 and Q16: a single-file link of that kind never loads, so it lives at `claude/claude__rules__dotfiles.symlink/subagent-audit.md`, beside `python.md`.
  It holds the after-each-subagent instructions and an end date.
  Ending the trial is deleting one symlink and one file, with no edit to `CLAUDE.md` that has to be undone by hand.

Recommendation: all three, as above.
Putting it only in the skill misses untracked work (a one-off search, a scripted rename); putting it only in `CLAUDE.md` misses the step-level contract the skill already has.

## The audit (question 3)

### Split between what a script reads and what the agent writes

- **Harvested by a script, after the fact:** model, effort, agent type, token totals per kind, tool-use count, duration, task-prompt length, cwd, branch, session id, date.
  A script reads the transcripts and meta files; the main agent spends nothing on it, and it cannot misreport a number.
- **Written by the main agent, right after the review:** one record per subagent run, keyed by `agentId`.
  Only the fields that need judgment:
  - `task_kind`: search / read-and-summarize / mechanical edit / implement a planned step / research / other;
  - `plan_detail`: how much the prompt specified (terse / structured with goals and done-when / file-and-line level);
  - `verdict`: accepted as is / small fixes by the main agent / redone by the main agent / redone by a new subagent;
  - `fix_notes`: what had to be fixed, one or two lines;
  - `would_change`: what the prompt, model or effort should have been, one line;
  - `repo`, `plan` (folder and phase when tracked).

The join on `agentId` gives every run its numbers plus its verdict.

### Where it goes

Settled by Q3: raw data and reports are temporary, only the closing results are kept.

- `~/.cache/subagent-audit/`, not committed: `records.jsonl` (agent-written) and the harvest output.
  These hold repo names and task text, so they stay there.
- This plan folder, committed: the harvest script, and at the end an `audit_findings.md` with broad good and bad notes that support the rule changes.
  Nothing specific to a repo and no task details go in dotfiles.

### Baseline from past runs

Settled by Q8: the harvest also reads the 216 runs from before the rule, numbers only.
It doubles as the first test of the script, and a read of what went wrong in some of them can tune the instructions before the trial starts (scope in Q10).

### How the main agent's own cost is measured

"Whether a strong plan costs much on the big agent" is the hard number.
Rough proxies the harvest can compute:

- the delegation prompt's length in tokens, which is close to the output tokens the main agent spent writing it;
- the main agent's tokens from the hand-back to the next unrelated action, which is the review and fix cost.

Both are proxies with a known ceiling: they do not see the main agent's thinking spent deciding what to put in the prompt.
They are enough to tell "a 300-token prompt" from "a 3000-token prompt" and to set that against the verdict.
An order of magnitude is the target, not a token-exact count.

### Deliberate variation

Observational data alone will mostly show whatever the default ladder picks.
To learn "how small can it be" and "how much plan is enough", a few runs should move one knob on purpose:
the same kind of step at haiku vs sonnet, or at medium vs high, or with a terse vs structured prompt.
The record notes which knob was varied.
Settled by Q5: about one run in four.
The ratio is rough: a session picks a varied run either by checking the share of varied records in the cache or by a plain random draw (`random() < 0.25`).
Double work when an agent turns out too small is an accepted cost, and so is the main agent's review of every hand-back.
What is not accepted is a workaround from a small agent landing in a repo: a result that needs a hack is fixed properly or redone before it is committed.

### End of the trial

Settled by Q4, roughly: about two weeks (around 2026-12-10) and about 20 records, assessed as the instructions get iterated rather than fixed in advance.
At the end, a session runs the harvest, reads the joined records, writes `audit_findings.md`, and proposes edits to the `CLAUDE.md` ladder and the prompt contract.
The temporary rule file is then removed.

## Parallel sub-phases

Asked in Q6: run two sub-phases of one feature at the same time when they are independent.
This is lighter than the `sibling-worktree` skill, which opens a second full session for a second feature.
Here one main session stays in charge and hands each independent sub-phase to a subagent in its own worktree.

- **Mechanism.** The `Agent` call takes `isolation: "worktree"`: the subagent works in its own git worktree, which is removed if it made no changes.
  Settled by the Q9 test: it lives at `<repo>/.claude/worktrees/agent-<agentId>` on branch `worktree-agent-<agentId>`, is kept with its commits after the run, and is reachable from the main checkout (details in [`03_parallel_sub_phases.md`](03_parallel_sub_phases.md)).
  The worktree subagent commits on that branch (Q12), and `.claude/worktrees/` goes in the global git ignore (Q13).
- **What counts as independent.** Most features are linear, so this is the exception.
  Two sub-phases qualify when neither needs the other's output and they touch disjoint files.
  The tracked-development convention says a phase file has no `depends_on`: "inside a feature, the ordering is the numbering".
  So parallel phases are a new idea for the skill, and how they are marked is Q11.
- **Back in the main tree.** The main agent reviews each worktree's result as for any hand-back, brings it onto the `feat/<NN_name>` branch in phase order (squashed into one commit per sub-phase when the worktree branch has several, Q12), removes the worktree and its branch, runs the gates on the combined result, and commits the plan updates.
- **Pitfalls.** Each worktree needs the repo's setup (venv, installs), which can cost more than the step saves.
  Two sub-plans that look disjoint can still both edit a shared file (an index, a changelog, the tracking file); the plan files themselves are edited by the main agent only.

## A first draft of the ladder

To be tuned by the trial, not fixed:

- lookups, file search, reading a page: `haiku` or `Explore`, `low` / `medium`;
- a planned, bounded edit with a mechanical check (a rename, a test file from a spec, a sub-plan step with a clear "Done when"): `sonnet`, `medium` / `high`;
- a step that needs design calls the plan does not settle: stays in the main agent, or `opus` at `high` when its context would flood the main one;
- never delegated: decisions that are the user's, reviews of the delegated work, commits.

## Pitfalls

- **Unreviewed hand-backs.** The report is model output; a diff that "passed" in the report has to be re-checked by the main agent (the gate run, a read of the diff).
  This is in the trial instructions and should stay after it.
- **Parallel edits.** Two subagents editing the same tree collide; parallel writers need `isolation: "worktree"` or disjoint files.
- **Lost decisions.** A small agent does not see the conversation, so anything decided in chat and not in the plan or the prompt is lost.
  For tracked work, the sub-plan has to be current before the step is delegated, which the usual loop's review step already makes true.
- **Commits and outward steps.** A subagent gets `CLAUDE.md`, so it already should not commit or push; the delegation prompt should still say "do not commit", and the main agent commits after review.
  The exception is a subagent in its own worktree: it commits on its worktree branch only, never on the feature branch, and never pushes (Q12).
- **Built-in agents without `CLAUDE.md`.** `web-fetch` does not get the user rules, so its output follows none of the style rules; that matters only if its text is pasted into files as is.
- **Box rule on chains.** Subagents get `local-box.md` too, so the one-step-per-call rule applies to them; worth checking in the trial that they follow it.

## Open questions

- Q1: The note says "a smaller agent like sonnet and opus". The main sessions run on Opus 5.5, so `opus` is not smaller. Did you mean sonnet and haiku?
  - a. sonnet and haiku as the delegation targets; opus only for a heavy step that would flood the main context.
  - b. sonnet only for now; haiku stays limited to built-in lookups until the trial shows it works.
  - c. something else (for example `fable`, whose place on the size ladder I have not checked).
  - Recommended: a, because the trial is meant to find how small an agent can go, and haiku is the bottom of that.
  - ANS: a, "opus" was a typo.
- Q2: Placement.
  - a. All three: a permanent "Delegation" section in `CLAUDE.md`, a few lines in the skill's usual loop, a temporary `rules/subagent-audit.md` for the trial.
  - b. `CLAUDE.md` only, audit included, and remove the audit section by hand at the end.
  - c. Skill only.
  - Recommended: a, because each file holds one concern and ending the trial is a delete, not an edit.
  - ANS: a.
- Q3: Where do the audit records live?
  - a. `~/repos/plans/subagent-audit/`, committed in the box-level plans repo.
  - b. `~/dotfiles/plans/08-feat-subagent-delegation/audit/`, next to this plan.
  - c. Not committed: a scratch folder under `~/.cache`.
  - Recommended: a, because the records name repos and tasks from every project, which is box data rather than dotfiles content, and dotfiles is pushed to GitHub.
  - ANS: c. The raw data and reports are temporary artifacts, not kept forever.
    Only the closing audit results that support the decisions are kept, in this dotfiles folder, with the tracking of this effort:
    broad good and bad notes, nothing specific to a repo, no details leaking.
- Q4: Trial length and end date.
  - a. Two weeks, ending 2026-12-10, end date written into the rule file.
  - b. Until about 20-30 records exist, whichever comes later.
  - Recommended: a with a floor of 20 records; the Anthropic post found about 20 cases enough to see the early effects.
  - ANS: a and b, rough, to be assessed as we iterate on the skill.
- Q5: Deliberate variation of model, effort and plan detail during the trial?
  - a. Yes, on about one run in four, varying one knob and recording which one.
  - b. No, observational only.
  - Recommended: a, because observational runs only measure the default ladder and cannot answer "how small can it be".
  - ANS: a. Some risk of double work when an agent is too small is accepted.
    Reviews by the main agent are an accepted cost of the audit, to keep repos clean meanwhile: no hacks leaking into actual codebases.
- Q6: How strong is the push?
  - a. Default to delegating any step that is planned, bounded and checkable; stay in the main agent otherwise.
  - b. Delegate only when the step would also flood the main context (long reads, many files).
  - Recommended: a for the trial, since the point is to learn where it breaks; the end-of-trial review can narrow it.
  - ANS: a. Also play with running sub-phases in parallel, with lightweight worktrees:
    not a whole new Opus session on a different feature (the `sibling-worktree` skill), but two sub-phases of one feature at once, where they can be, since most features are linear.
    Folded into "Parallel sub-phases".
- Q7: Harvest mechanism.
  - a. A post-hoc script that reads `~/.claude/projects/*/*/subagents/` and joins the agent-written records on `agentId`.
  - b. A `SubagentStop` hook that appends the numbers as each run ends.
  - Recommended: a, because the data is already on disk, it needs no settings change, and the hook has reported bugs with incomplete transcripts.
  - ANS: a.
- Q8: Should the harvest also cover the 216 past runs, as a baseline before the new rule?
  - a. Yes, numbers only (they have no verdicts).
  - b. No, start clean.
  - Recommended: a; a single read of local files, cheap, and it shows what the unnamed-model runs cost on Opus.
  - ANS: a. It also helps polish the scripts and find early delegation pitfalls from past runs: what went wrong that the instructions can already fix.
- Q9: How is the worktree mechanism settled before the rule relies on it?
  The `Agent` tool's `isolation: "worktree"` is documented only as "its own git worktree, auto-cleaned if unchanged"; where a changed one lives, its branch, and how the result returns are unknown.
  - a. One probe: a throwaway git repo in the session scratchpad, one subagent with `isolation: "worktree"` making a one-line commit, then read where it landed. Writes only in the scratchpad, about two minutes, one small sonnet run.
  - b. Read the docs only and design from them.
  - Recommended: a, the docs are thin on exactly this and a wrong assumption here breaks the merge-back step.
  - ANS: a.
  - First attempt, 2026-11-26, from a session started in `/home/pmn`: refused with "Cannot create agent worktree: not in a git repository and no WorktreeCreate hooks are configured".
    So the worktree comes from the session's start directory, not the shell's current directory: a session started outside a repo cannot use it, and a session started in a repo gets worktrees of that repo only.
    The rest of the test (where a changed worktree lands, its branch, how commits come back) needs a session started inside a git repo; it moves to phase 3.
  - Second attempt, 2026-11-26, from a `claude -p` session started in a scratchpad repo: done, findings in [`03_parallel_sub_phases.md`](03_parallel_sub_phases.md); it raised Q12 and Q13.
- Q10: How far does the baseline read of past runs go?
  Numbers for all 216 runs are one cheap script pass. Judging "what went wrong" needs reading each prompt and what the parent did after the hand-back, which is real work.
  - a. Numbers for all; judgment on a sample of about 20, picked to cover sonnet vs unnamed and short vs long prompts, done by a sonnet subagent with a fixed rubric (itself a first delegation to audit).
  - b. Numbers for all; judgment on the sample done by the main agent.
  - c. Numbers only.
  - Recommended: a, it tests the rubric and the delegation at once, and the main agent only checks the sample's findings.
  - ANS: a.
- Q11: How does a sub-plan say it can run beside another?
  - a. A line in the sub-plan body (for example "Runs beside: 03, disjoint files: ..."), set at the usual loop's review step; no new frontmatter key and no checker change during the trial.
  - b. A new frontmatter key such as `parallel_with`, with `plans.py` support.
  - c. No marker: the main agent decides at run time and logs it.
  - Recommended: a; it keeps the trial off the checker, and b can follow if the trial shows the pattern is used.
  - ANS: a, and a proper field (b) only if the pattern turns out useful and common.

Raised by the Q9 test (findings in [`03_parallel_sub_phases.md`](03_parallel_sub_phases.md)):

- Q12: The delegation contract says "do not commit", but in a worktree a commit on `worktree-agent-<agentId>` is how the result comes back: an uncommitted worktree may be removed as unchanged, and a commit is what can be merged or cherry-picked.
  - a. Worktree subagents commit on their own worktree branch, never on the feature branch; the main agent reviews the branch diff and brings it onto `feat/<NN_name>`. "Do not commit" stays for subagents working in the main tree.
  - b. Worktree subagents do not commit either; the main agent commits inside the worktree after review.
  - Recommended: a, because the commit stays on a throwaway branch until review, and b needs the main agent to work inside a second tree.
  - ANS: a. The main agent brings them in, squashing the worktree branch into a single commit for that sub-phase when needed, to keep the history clean.
- Q13: `.claude/worktrees/` lands inside the repo and shows as untracked. How is it kept out of commits?
  - a. A `.claude/worktrees/` line in each repo's `.gitignore` where parallel sub-phases are used, starting with dotfiles.
  - b. One line in the global ignore that dotfiles already deploys, `git/config__git__ignore.symlink` (`~/.config/git/ignore`, read by git when `core.excludesFile` is unset, as it is here), so every repo is covered.
  - c. Nothing: the main agent never runs `git add -A` and removes the worktree before committing.
  - Recommended: b, because the path comes from Claude Code rather than from any repo, and one line in an existing file covers them all.
  - ANS: b, a global ignore of `.claude/worktrees/`.

Raised by the review after folding in Q12-Q13:

- Q14: Subagents load `CLAUDE.md` and the rules (checked on 58 runs), and `general-purpose` has the `Agent` tool.
  So the new "Delegation" section would also push a subagent to delegate further, and the audit rule would ask it to write records; `spawnDepth` in the meta files shows nesting is possible.
  - a. The section says it applies to the main session only: a subagent does the task itself and does not spawn agents; the audit rule says the same about records.
  - b. Allow one level of nesting for a subagent whose task is itself a multi-step plan.
  - Recommended: a, because a nested run is reviewed by an agent that is itself unreviewed, which defeats the main-agent review the trial relies on; b can be tried later as a varied knob.
  - ANS: a, strictly: at most one layer of subagent spawning, to keep things under control.

Add/remove pass, 2026-11-26, answered in chat:

- Added: a harvest summary by `spawnDepth`, to see whether nesting happens at all.
- Added: a line in the audit rule on how to end the trial, since that file is what a session in another repo sees.
- Added: the phase 1 judge rubric saved as a file next to the harvest script, so phase 4 reuses it.
- Skipped: a `worktree` record field (the harvest gets it from the meta files) and a cap on records per session.
- Kept, not removed: both main-agent cost proxies, rough rather than token-exact; the one-in-four variation, rough, picked by a check of the cache ratio or a random draw; phase 3 as its own phase.

Raised by the phase 2 verification:

- Q15: The deployed rule `~/.claude/rules/subagent-audit.md` does not load: a new `claude -p` session lists `~/.claude/CLAUDE.md` and `local-box.md` only.
  Both rules are symlinks with no `paths:` frontmatter; the visible difference is the target, `local-box.md` points to a `.md` file, the dotfiles one to `...subagent-audit.md.symlink`.
  No saved transcript ever shows `python.md` loaded either, and its target also ends in `.symlink`, so it is likely the same cause, and has been since it was deployed.
  Not yet confirmed. The cause is a guess until a probe settles it.
  - a. First confirm with one probe: two temporary symlinks in `~/.claude/rules/`, one to a scratchpad `probe.md`, one to a scratchpad `probe.md.symlink`, one `claude -p` haiku session that lists its loaded files, then both links removed. About a minute; new sessions started meanwhile would load a one-line probe rule.
    Then, if the extension is the cause, deploy rules as a folder: `claude/claude__rules__dotfiles.symlink/` holding `subagent-audit.md` (and later `python.md`), linked as `~/.claude/rules/dotfiles/`, the same pattern the skills use, so the loaded file ends in `.md` and `install.py` needs no change; this relies on rules being read from subfolders, which the same probe can check.
  - b. Put the audit rule in `CLAUDE.md` for the trial and remove it by hand at the end (the option Q2 turned down).
  - c. Teach `install.py` a naming form whose target keeps the `.md` extension.
  - Recommended: a, the probe is cheap and settles both the cause and the folder layout; c changes the installer for every topic.
    Fixing `python.md` is out of scope here and would be a spin-off, unless the folder layout makes it a one-line move.
  - ANS: a; check whether the dotfiles way of symlinking works or is broken, then report back before choosing a fix.
  - Probe, 2026-11-26, Claude Code 2.1.332: three temporary links in `~/.claude/rules/`, to a scratchpad `.md` file, to a `.md.symlink` file, and to a folder holding a `.md` file; a fresh `claude -p` session, its transcript read for each heading; links removed after.
    None of the three loaded, the `.md` one included, while `local-box.md` did; after the session read a `.py` file, `python.md` did not load either.
    So the extension is not the cause, and the dotfiles way is broken along with any new symlinked rule; `local-box.md` is the exception to explain.
    The loader (read from the CLI bundle) follows symlinks but runs an extra check when a rule's link path and resolved path differ; what that check accepts is not yet known.
  - Second probe, 2026-11-26: a plain file in `~/.claude/rules/` loads, and so does a link to a `.md` file under `~/repos/`.
    So that first probe was confounded: all three of its targets were in the scratchpad under `/tmp`, which alone may explain why they were skipped.
    Still open: whether a link to a `.md.symlink` target outside `/tmp` loads, which is the dotfiles case.
  - Docs check (memory page): symlinks in `~/.claude/rules/` are supported and load without a dialog; the only documented skips are Cowork sessions and network paths; `.md` files are found recursively, so subfolders work. Nothing on target extensions or `/tmp`.
  - Third probe, 2026-11-26: a link to `~/repos/x.md.symlink` does not load; a link to `~/dotfiles/x.md` loads; a linked folder `~/repos/x.symlink/` holding `.md` files loads, including a `paths:`-scoped rule once a matching file is read.
    Settled: a symlinked rule loads only when its target file ends in `.md`, and targets under `/tmp` are skipped too.
    So every dotfiles rule deployed as `claude__rules__<name>.md.symlink` has never loaded, `python.md` included.

- Q16: How are the dotfiles rules deployed, given Q15?
  - a. One linked folder: `claude/claude__rules__dotfiles.symlink/` holding `subagent-audit.md` and `python.md`, linked by `install.py` as `~/.claude/rules/dotfiles/` (the pattern the skills use, no installer change).
    The two old links in `~/.claude/rules/` are removed by hand, since `install.py` does not prune; ending the trial is then deleting one file in that folder.
  - b. The same folder for the audit rule only, and `python.md` left as it is, fixed in a spin-off.
  - c. `install.py` copies rule files instead of linking them.
  - Recommended: a, because the probe showed the folder works for both kinds of rule, the `python.md` fix is a `git mv` in the same commit, and leaving a rule known to be dead is worse than the small scope growth.
  - ANS: a, done in this session and on this branch.

## Sources

- Claude Code docs, subagents: https://code.claude.com/docs/en/sub-agents
- Anthropic, How we built our multi-agent research system: https://www.anthropic.com/engineering/multi-agent-research-system
- Community model-routing guides, for the common split only: https://www.mindstudio.ai/blog/smart-orchestrator-cheaper-sub-agent-models-claude-code, https://dev.to/klement_gunndu/pick-the-right-claude-code-model-for-every-task-1p6a
- SubagentStop payload and bugs: https://claudeissues.com/issue/11726-docs-subagentstop-hook-reference-missing-agent-id-and-agent-transcript-path-adde, https://claudeissues.com/issue/25121-bug-subagentstop-hook-fires-before-agent-transcript-path-is-fully-flushed-to-dis
