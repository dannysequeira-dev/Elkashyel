local opt = vim.opt

opt.number = true
opt.relativenumber = true

opt.tabstop = 2
opt.shiftwidth = 2
opt.expandtab = true
opt.autoindent = true

opt.scrolloff = 8
opt.sidescrolloff = 8

opt.wrap = false
opt.ignorecase = true
opt.smartcase = true

opt.signcolumn = "yes"
opt.termguicolors = true
opt.cursorline = true

opt.splitright = true
opt.splitbelow = true

opt.undofile = true
opt.undolevels = 10000

opt.iskeyword:append("-")

-- Keep Omarchy clipboard and autoformat settings.
