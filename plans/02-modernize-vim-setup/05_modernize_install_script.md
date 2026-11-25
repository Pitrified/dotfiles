---
status: in progress
---

# Phase 5 - Modernize the install script for Neovim

## Overview

`bootstrap/install_vim.sh` needs both the decision-independent fixes noted
in the original assessment and an update for the Neovim move. See
[`00_start.md`](00_start.md#bootstrapinstall_vimsh).

## Goals

1. Install Neovim 0.12+ from the upstream release tarball and the `tree-sitter` CLI (0.26.1+) from its GitHub release, both under `~/.local`, instead of `vim-gtk3`
   (the same method as this box, see `~/repos/plans/2026-11-03_01_neovim_0_12_tarball.md`; apt and the PPA are too old, `00_start.md` decision 14).
   Pin a version and check the release's sha256 digest; re-running with the same version is a no-op.
   ripgrep and fd come from apt (fzf-lua's `live_grep` and file search).
   Any other system tool is installed here only if the final config actually uses it.
2. Drop the `~/.myvim/{swap,undo,backup}` `mkdir` lines: the new config uses Neovim's default state dirs.
3. Non-interactive plugin bootstrap: lazy.nvim auto-installs itself and its
   plugins on first launch (`lazy.setup` handles this without a manual
   `PlugInstall` step), so the "needs to be manually closed" TODO can likely
   go away entirely rather than just being scripted better - confirm during
   this phase.
4. Drop the `cmake`/`python3-dev` apt installs that only
   existed for YouCompleteMe (deleted in phase 3).
   Keep a C compiler (`build-essential` or just `gcc`): nvim-treesitter compiles its parsers with it.
5. Rename the script (e.g. `install_neovim.sh`) if that matches the rest of
   the bootstrap repo's naming, or keep `install_vim.sh` if renaming churns
   references elsewhere - check `bootstrap/`'s other scripts for how they
   reference each other before deciding.
6. Language servers and formatters from phase 4 (decisions 20-22), all outside nvim:
   - `uv tool`: ruff, basedpyright.
   - `go install`: gopls (needs the Go toolchain from `install_go.sh`).
   - GitHub release, pinned with sha256: lua-language-server (not in apt).
   - apt: nodejs + npm (22.x on 26.04), shellcheck, shfmt; then bash-language-server from npm with a user-owned prefix (no root needed for `npm -g`), exact prefix decided here.
   - Dart: nothing, `dart language-server` ships with the Flutter SDK.

## Plan

Facts checked before writing (`~/bootstrap` at `1b0776a`, release pages, this box; 2026-11-18):

- The bootstrap scripts are plain command lists: no `set -e`, `sudo` inside the script, not written to be re-run (`mkdir` without `-p`, `ln -s` without `-f`).
  Nothing calls `install_vim.sh`: no other script names it, and the README never lists it (its `install_basics` list says "vim", which that script does not install).
  Order in the README: `install_basics.sh` (uv, dotfiles + `install.py`, `~/.local/bin` on PATH) then `install_tools.sh` (fzf in `~/.fzf`, shellcheck, xclip, silversearcher-ag).
- `install_vim.sh` today: `vim-gtk3`, two `libcanberra-gtk*` modules (gvim), `~/.myvim/{swap,undo,backup}`, `python3-venv` ("black needs this", the vim Black plugin), `build-essential cmake python3-dev` (YouCompleteMe), `vim +PlugInstall`.
- `install_go.sh` pins Go 1.20.3; gopls v0.24.0's `go.mod` needs Go 1.27, and 1.20 predates automatic toolchain downloads (1.21), so `go install gopls` fails on a machine set up by that script. This box runs Go 1.27.3.
  `~/go/bin` is on PATH through the dotfiles `go` topic (`$(go env GOPATH)/bin`).
- Neovim 0.12 skips a server whose binary is missing: a `.dart` file with `dart` off PATH starts with no client and no message. So machines without Go or Flutter need nothing special.
- `uv tool install` of an installed version prints "already installed" and exits 0; `go install` and `npm install -g` reinstall in place; apt installs are no-ops when present.
- `silversearcher-ag` (`install_tools.sh`) served the old `:Ag`; nothing outside `vim.symlink/` in the dotfiles uses `ag`.
- Current releases: Neovim 0.12.6 (same as this box), tree-sitter 0.27.2 (this box: 0.27.1), lua-language-server 3.19.2, basedpyright 1.40.2, ruff 0.17.5 (this box: 0.17.3), gopls v0.24.0, bash-language-server 5.8.1, Go 1.27.4.
- First launch: lazy.nvim clones itself and installs missing plugins on startup; `Lazy! restore` checks out the `lazy-lock.json` commits (`sync` would update past them).
  nvim-treesitter's `install()` in `treesitter.lua` is async, so a headless `+qa` quits before the parsers compile (seen in phase 3); an interactive first launch compiles them in the background.
  blink downloads its matcher on its first load.

### Open questions for this phase

All settled (`00_start.md`, decisions 40-44): rename yes, tarballs pinned, parsers on first launch, Go bumped, `ag` kept, Docker container test by the user.
The text below is the proposal as asked.

1. **Script name?** Recommended: `git mv install_vim.sh install_neovim.sh`; nothing refers to the old name. The README gets an `install_neovim` section and loses "vim" from `install_basics`.
2. **Versions?** Recommended: pin what this box runs and was tested with (Neovim 0.12.6, tree-sitter 0.27.1, lua-language-server 3.19.2), each with its release sha256; the package-manager tools install their latest (`uv tool`, `go install @latest`, npm), since they check their own downloads and re-running is safe.
   The alternative is pinning those too (basedpyright 1.40.2, gopls v0.24.0, bash-language-server 5.8.1), as the system note did.
3. **Parsers on first launch.** Either leave them to the first interactive launch (a minute of background compiling, no manual step), or have `treesitter.lua` wait for the install when Neovim runs headless, so the script's `nvim --headless "+Lazy! restore" +qa` leaves a ready editor.
   The second is a small `dotfiles` change, outside this phase's stated scope. Recommended: the first; the script prints that the first launch compiles parsers.
4. **Go too old for gopls.** → settled, decision 40: `install_go.sh` bumped to Go 1.27.4 (done 2026-11-18, uncommitted in `~/bootstrap`). Original proposal: the script installs gopls only when `go` is 1.27+ and otherwise prints a skip line; bumping `install_go.sh` (its version, and `sudo rm -rf /usr/local/go`) is a separate change, noted for later.
   Alternative: bump `install_go.sh` to 1.27.4 in this phase.
5. **`silversearcher-ag`.** Recommended: remove it from `install_tools.sh` (it only served `:Ag`; ripgrep replaces it); existing machines keep it until the migration guide says otherwise.
6. **How to test "twice on a clean machine".** This box is not clean.
   Docker is installed and running, and `id -nG` now lists the user in the `docker` and `lxd` groups, although `local-box.md` says Docker commands go through sudo-handoff.
   Options: a throwaway Ubuntu 26.04 container (`docker run --rm -it ubuntu:26.04`, the scripts inside, run twice); a fresh local user account here (sudo to create and delete); or the next real machine the user sets up.
   Recommended: the container, run by the user as a handoff unless they say Claude may run Docker now; it touches nothing on this box outside Docker.

### Steps

1. `git mv install_vim.sh install_neovim.sh` (question 1) and rewrite it, starting with `set -euo pipefail` (unlike the other scripts: it downloads binaries and must stop on a checksum mismatch):
   - apt: `build-essential` (C compiler for the parsers), `curl`, `ripgrep`, `fd-find`, `nodejs`, `npm`, `shfmt`; `shellcheck` and `xclip` stay in `install_tools.sh`.
   - Neovim and tree-sitter: download into a fresh `mktemp -d`, `sha256sum -c` against the pinned digests, unpack into `~/.local/opt/nvim-<v>` / `~/.local/bin/tree-sitter`, `ln -sfn` the `nvim` link; skipped when `nvim --version` / `tree-sitter --version` already report the pinned version.
   - lua-language-server: the same pattern into `~/.local/opt/lua-language-server-<v>`, linked from `~/.local/bin`.
   - `uv tool install ruff` and `uv tool install basedpyright`.
   - `go install golang.org/x/tools/gopls@latest` when `go` is on PATH (else a skip line; `install_go.sh` now brings 1.27, decision 40); `npm install -g --prefix ~/.local bash-language-server`.
   - Dart: nothing (the Flutter SDK ships the server); a comment says so.
   - `nvim --headless "+Lazy! restore" +qa` when `~/.config/nvim` exists (it comes from `install.py` in `install_basics.sh`), else a line saying to run `install.py` first.
   - Then a second headless nvim waits for the parsers in `lua/config/treesitter_parsers.lua` (`install(list):wait()`, 10 minutes at most) and exits 1 unless all are installed (decision 42, revised 2026-11-25).
   - A closing message: the first insert downloads blink's matcher.
   - Removed: `vim-gtk3`, the `libcanberra` modules, `~/.myvim`, `python3-venv`, `cmake`, `python3-dev`, `vim +PlugInstall`, the YouCompleteMe lines.
2. README: the `install_neovim` section (what it installs, run after `install_basics.sh` and `install_tools.sh`), "vim" out of the `install_basics` list.
3. **Check** on this box, unprivileged: `bash -n` and `shellcheck` on the script; the version-skip logic (every pinned binary already present here, so a run must skip the downloads).
   The full script needs sudo for apt, so a real run here is a sudo-handoff; on this box it should install nothing new.
4. **Verify** per question 6 (decision 43): twice on a clean machine, then `nvim` opens a `.py` file with highlighting, ruff and basedpyright attached, and blink's menu.

### Deep probe, not taken (decision 44)

A first-launch rehearsal on this box: run the config with scratch `XDG_DATA_HOME`/`XDG_STATE_HOME`/`XDG_CACHE_HOME` (plugins, parsers and blink's matcher land in the scratchpad), `nvim --headless "+Lazy! restore" +qa`, then check what a first interactive-like start does.
It writes only to the scratchpad and takes about 5 minutes (about 20 plugin clones and 22 parser compiles). It would confirm question 3 and step 1's `Lazy! restore` line without a clean machine.

## Out of scope

- Anything inside `dotfiles/` - this phase only touches
  `bootstrap/install_vim.sh` (or its renamed successor).

## Done when

- Running the script twice in a row on a clean machine succeeds both times
  with no manual steps.
- No apt packages are installed for a plugin or feature that isn't enabled
  in the final config.
