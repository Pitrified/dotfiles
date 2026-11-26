---
status: planned
---

# Phase 6 - Documentation, migration guide and vim removal

## Overview

`vim.symlink/README.md` (or its renamed successor once phase 2 picks the
new topic name) is currently a personal vim tips/cheatsheet, not
documentation of the setup itself. See
[`00_start.md`](00_start.md#documentation). Do this last, once phases 1-5
have settled what the setup actually looks like.

## Goals

1. Keep the general vim tips/cheatsheet content, clearly separated from
   setup documentation (either a distinct file, or a clearly labeled
   section boundary).
2. Add a "what's installed and why" section: lazy.nvim and `lazy-lock.json`, the plugin list's intent,
   the LSP setup from phase 4 (native `vim.lsp.config`/`enable`, servers installed by `install_neovim.sh`, blink.cmp),
   the `~/.nvim.local.lua` override, how to add a plugin, a parser or a new language server.
3. Update `dotfiles/README.md` for the new `nvim/` topic (it still names `vim.symlink` as the folder-symlink example).
4. Migration guide for an existing machine, shipped in the same pull as the new config and the updated `~/bootstrap` script:
   remove the stale `~/.vim` link and `~/.myvim`, uninstall `vim-gtk3` and the YouCompleteMe build packages,
   run the bootstrap script and `install.py`, first launch of `nvim`.
   Where it lives (the setup README or a separate file) is decided here.
5. Delete `vim.symlink/` from the repo once phases 2-4 have ported everything that is kept.
6. Update the vim references outside `vim.symlink/`:
   `bash/bash_aliases.bash` `gd()` calls `gvimdiff`, `git/gitconfig.symlink` sets `merge.tool = gvimdiff`
   (both become `nvim -d` / `nvimdiff`), and decide whether an `nvim/aliases.bash` (e.g. `alias vim=nvim`) is wanted.
   `vim.symlink/completion.bash` (commented out, but sourced from `~/.bash_aliases`) goes with the folder; re-run `install.py` so the generated file drops it.

## Plan

Drafted 2026-11-26 from the dotfiles at `71a77d2` and `~/bootstrap` at `05765c7`.

### Findings

- `vim.symlink/README.md` (285 lines): a `## TODO` and a `## Useful tricks to learn` list at the top, then `## Vim tips and tricks` (motions, marks, folds tables).
  Nothing in it describes the setup. `vim.symlink/tips/vim-latex.md` covers vim-latex, dropped in phase 3.
- The `nvim/` topic has no README. `nvim/config__nvim.symlink/` is linked whole to `~/.config/nvim`, so a file put there sits inside the live config folder.
- `dotfiles/README.md` names `vim.symlink` → `~/.vim` as the folder example and `~/.vimrc.local` as the vim override.
- Outside `vim.symlink/` two vim references remain: `gd()` in `bash/bash_aliases.bash` (`gvimdiff`) and `merge.tool = gvimdiff` in `git/gitconfig.symlink`.
  `core.editor` is `code --wait` and no `EDITOR` is set; both stay.
- `install.py` never removes links: after `vim.symlink/` is deleted, `~/.vim` stays as a dangling link until removed by hand.
- `vim.symlink/.gitignore` ignores `plugged`, `sessions`, `spell`, `view`, `.netrwhist`.
  On a machine that used the old setup, `git pull` deletes the tracked files but leaves those folders in `~/dotfiles/vim.symlink/`.
  `spell/*.add` holds the words added with `zg`, the only user data among them; sessions are old Vim sessions. On G7 none of them exist.
- Spell file: the new config sets no `spellfile`, so `zg` writes to the first writable `spell/` folder on `runtimepath`, which is `~/.config/nvim/spell/`, inside the repo. That would leave an untracked file in `dotfiles`.
- The old `install_vim.sh` installed `vim-gtk3`, `libcanberra-gtk-module`, `libcanberra-gtk3-module`, `python3-venv`, `build-essential`, `cmake`, `python3-dev`, and made `~/.myvim/{swap,undo,backup}`.
  `build-essential` is needed again (parsers); `cmake`, `python3-dev` and `python3-venv` are common build dependencies other tools may use.
- G7 has only Ubuntu's `vim-tiny` and `vim-common`, no `vim-gtk3`, no `~/.myvim`; `~/.vim` links to `vim.symlink`.

### Decisions

All settled (`00_start.md`, decisions 45-48): the cheatsheet in its own `nvim/vim_tips.md`; the migration guide in its own `nvim/MIGRATION.md`; `vim` and `v` aliased to `nvim`; the spell file machine-local.
Both files sit at topic level, outside the linked config folder, so neither lands in `~/.config/nvim`.

### Steps

1. Docs: write `nvim/README.md`:
   - layout of `config__nvim.symlink/` (`init.lua`, `lua/config/`, `lua/plugins/`, `after/`, `templates/`);
   - what's installed and why: one line per plugin with its intent, the LSP servers and where each comes from, blink.cmp, conform, the treesitter parsers;
   - how to extend: a plugin (a file in `lua/plugins/`, then `:Lazy` and commit `lazy-lock.json`), a parser (`lua/config/treesitter_parsers.lua`), a server (`vim.lsp.enable` in `lsp.lua` plus its install line in `install_neovim.sh`);
   - updating: `:Lazy sync` and committing the lock, bumping the pins in `install_neovim.sh`;
   - `~/.nvim.local.lua`, the aliases, where the spell words go;
   - a link to `MIGRATION.md` and to `vim_tips.md`.
   `git mv vim.symlink/README.md nvim/vim_tips.md`, with a one-line header saying what it is; content otherwise unchanged.
2. `dotfiles/README.md`: the folder-symlink example becomes `nvim/config__nvim.symlink` → `~/.config/nvim`; the override line becomes `~/.nvim.local.lua`, sourced at the end of `init.lua`.
3. Vim references: `gd()` calls `nvim -d`; `merge.tool = nvimdiff`; new `nvim/aliases.bash` with `alias vim=nvim` and `alias v=nvim`.
4. Spell file: `options.lua` sets `spellfile` to `stdpath('data') .. '/spell/en.utf-8.add'` and creates the folder, as it does for the backup folder.
5. `nvim/MIGRATION.md`, for a machine on the old setup:
   1. `git -C ~/dotfiles pull` and `git -C ~/bootstrap pull`.
   2. Keep the spell words: if `~/dotfiles/vim.symlink/spell/*.add` exists, copy it to `~/.local/share/nvim/spell/en.utf-8.add` (append if that file exists), then run `:mkspell! %` on it in nvim.
   3. `rm ~/.vim` (the dangling link), `rm -rf ~/dotfiles/vim.symlink` (the ignored leftovers), `rm -rf ~/.myvim`.
   4. Remove the GUI Vim with apt: `vim-gtk3 libcanberra-gtk-module libcanberra-gtk3-module`. `cmake`, `python3-dev` and `python3-venv` stay installed, since other tools may use them.
   5. `bash ~/bootstrap/install_neovim.sh` (`install_go.sh` first where gopls is wanted), then `uv run install.py` from `~/dotfiles/install`, so `~/.bash_aliases` drops `completion.bash` and picks up `nvim/aliases.bash`.
   6. Open `nvim` once and run `:checkhealth`.
6. `git rm -r vim.symlink/`.
7. On G7: `rm ~/.vim`, re-run `install.py`, confirm `~/.bash_aliases` no longer names `vim.symlink`.
   These change state outside the repo and get their own approval at that point.

### Verification

- `rg -i 'gvim|vim\.symlink|vimrc'` over the repo outside `plans/` finds nothing.
- `install.py` runs clean; `~/.bash_aliases` sources `nvim/aliases.bash` and not `completion.bash`.
- `gd` on two scratch files opens `nvim -d`; `git mergetool --tool-help` lists `nvimdiff`.
- `zg` on a scratch word (in a headless nvim with a scratch `XDG_DATA_HOME`) writes to `<data>/spell/en.utf-8.add`, and `git status` in `dotfiles` stays clean.
- In a new shell, `type vim v` shows both aliases.
- The README's links and paths resolve.

## Out of scope

- Rewriting the vim tips/cheatsheet content itself - just relocate/label it.

## Done when

- A new reader can tell, from the setup's README alone, what's installed,
  why, and how to extend it, without reading `init.lua` line by line.
- `dotfiles/README.md` accurately describes the symlink mechanism after
  [`../01-install-script-refactor/`](../01-install-script-refactor/)'s
  changes.
