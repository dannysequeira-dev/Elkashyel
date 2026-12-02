return {
  -- Preserve native theme and lualine integrations.
  {
    "nvim-lualine/lualine.nvim",
    opts = function(_, opts)
      opts.options = opts.options or {}

      opts.options.section_separators = {
        left = vim.fn.nr2char(0xe0bc),
        right = vim.fn.nr2char(0xe0b6),
      }

      opts.options.component_separators = {
        left = vim.fn.nr2char(0xe0bb),
        right = vim.fn.nr2char(0xe0b7),
      }

      opts.options.globalstatus = true
    end,
  },

  -- Native explorer.
  {
    "nvim-neo-tree/neo-tree.nvim",
    opts = {
      window = {
        position = "left",
        width = 32,
      },
    },
  },

  -- Compact buffer bar.
  {
    "akinsho/bufferline.nvim",
    opts = {
      options = {
        indicator = {
          style = "underline",
        },
        separator_style = "thin",
      },
    },
  },

  -- Keep existing Snacks configuration.
  {
    "folke/snacks.nvim",
    opts = {
      dashboard = {
        preset = {
          header = [[

  Josué 14:12

]],
        },
      },
      picker = {
        win = {
          input = {
            keys = {
              ["<C-j>"] = {
                "list_down",
                mode = { "i", "n" },
              },
              ["<C-k>"] = {
                "list_up",
                mode = { "i", "n" },
              },
            },
          },
        },
      },
    },
  },

  -- Git workflow.
  {
    "tpope/vim-fugitive",
    cmd = { "Git", "G" },
    keys = {
      {
        "<leader>gC",
        "<cmd>Git commit<cr>",
        desc = "Git commit",
      },
      {
        "<leader>gpu",
        "<cmd>Git pull<cr>",
        desc = "Git pull",
      },
      {
        "<leader>gph",
        "<cmd>Git push<cr>",
        desc = "Git push",
      },
    },
  },

  -- Original window maximizer.
  {
    "szw/vim-maximizer",
    cmd = "MaximizerToggle",
    keys = {
      {
        "<leader>sm",
        "<cmd>MaximizerToggle<cr>",
        desc = "Maximize window",
      },
    },
  },

  -- Seamless Neovim / tmux navigation.
  {
    "christoomey/vim-tmux-navigator",
    cmd = {
      "TmuxNavigateLeft",
      "TmuxNavigateDown",
      "TmuxNavigateUp",
      "TmuxNavigateRight",
      "TmuxNavigatePrevious",
    },
    init = function()
      vim.g.tmux_navigator_no_mappings = 1
    end,
    keys = {
      {
        "<C-h>",
        "<cmd>TmuxNavigateLeft<cr>",
        desc = "Navigate left",
      },
      {
        "<C-j>",
        "<cmd>TmuxNavigateDown<cr>",
        desc = "Navigate down",
      },
      {
        "<C-k>",
        "<cmd>TmuxNavigateUp<cr>",
        desc = "Navigate up",
      },
      {
        "<C-l>",
        "<cmd>TmuxNavigateRight<cr>",
        desc = "Navigate right",
      },
    },
  },
}
