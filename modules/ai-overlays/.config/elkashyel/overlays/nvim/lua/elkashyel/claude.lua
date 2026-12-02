local M = {}
local last_root

function M.toggle()
  if vim.fn.executable("claude") ~= 1 then
    vim.notify(
      "Claude Code is not installed or not in PATH",
      vim.log.levels.WARN
    )
    return
  end

  if vim.bo.buftype ~= "terminal" then
    last_root = LazyVim.root()
  end

  Snacks.terminal.toggle({ "claude" }, {
    cwd = last_root or vim.fn.getcwd(),
    win = {
      position = "float",
      width = 0.90,
      height = 0.85,
      border = "rounded",
      title = " Claude Code ",
      title_pos = "center",
    },
  })
end

return M
