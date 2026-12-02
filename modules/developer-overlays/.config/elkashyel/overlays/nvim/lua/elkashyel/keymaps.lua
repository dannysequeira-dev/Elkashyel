local map = vim.keymap.set

local function n(lhs, rhs, desc)
  map("n", lhs, rhs, {
    silent = true,
    desc = desc,
  })
end

-- Original editing habits

map("i", "jk", "<Esc>", {
  desc = "Exit insert mode",
})

n("<leader>nh", "<cmd>nohlsearch<cr>", "Clear search")
n("x", '"_x', "Delete without register")
n("<leader>+", "<C-a>", "Increment number")
n("<leader>;", "A:<Esc>", "Append colon")

map("x", "J", ":m '>+1<CR>gv=gv", {
  silent = true,
  desc = "Move selection down",
})

map("x", "K", ":m '<-2<CR>gv=gv", {
  silent = true,
  desc = "Move selection up",
})

-- Original window management

n("<leader>sv", "<C-w>v", "Vertical split")
n("<leader>sh", "<C-w>s", "Horizontal split")
n("<leader>se", "<C-w>=", "Equalize windows")
n("<leader>sx", "<cmd>close<cr>", "Close window")

-- Tabs

n("<leader>to", "<cmd>tabnew<cr>", "New tab")
n("<leader>tx", "<cmd>tabclose<cr>", "Close tab")
n("<leader>tn", "<cmd>tabnext<cr>", "Next tab")
n("<leader>tp", "<cmd>tabprevious<cr>", "Previous tab")

-- Original Telescope shortcuts, now using Snacks

n("<leader>fs", function()
  Snacks.picker.grep()
end, "Search project text")

n("<leader>fc", function()
  Snacks.picker.grep_word()
end, "Search word under cursor")

n("<leader>fh", function()
  Snacks.picker.help()
end, "Search help")

-- Git

n("<leader>gp", function()
  require("gitsigns").preview_hunk()
end, "Preview git hunk")

n("<leader>gt", function()
  require("gitsigns").toggle_current_line_blame()
end, "Toggle git blame")

-- Claude Code

-- Claude mappings are managed by claudecode.nvim.
