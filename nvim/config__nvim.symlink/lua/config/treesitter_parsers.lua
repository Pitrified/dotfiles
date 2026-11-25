-- The treesitter parsers to install: plugins/treesitter.lua installs them on startup,
-- bootstrap's install_neovim.sh waits for the same list so a fresh install has them all.
return {
  "python", "lua", "go", "gomod", "bash",
  "markdown", "markdown_inline", "yaml", "json", "toml",
  "html", "css", "javascript", "typescript", "tsx",
  "gitcommit", "diff", "dockerfile",
  "vim", "vimdoc", "query", "regex",
}
