return {
  {
    "coder/claudecode.nvim",
    optional = true,

    keys = {
      {
        "<leader>cc",
        "<cmd>ClaudeCode<cr>",
        desc = "Toggle Claude Code",
      },
    },

    opts = {
      terminal = {
        provider = "snacks",

        snacks_win_opts = {
          position = "float",
          width = 0.90,
          height = 0.85,
          border = "rounded",
          title = " Claude Code ",
          title_pos = "center",
          backdrop = 60,

          keys = {
            claude_hide = {
              "<C-q>",
              function(self)
                self:hide()
              end,
              mode = "t",
              desc = "Hide Claude",
            },
          },
        },
      },
    },
  },

  {
    "neovim/nvim-lspconfig",
    opts = function(_, opts)
      local server = (opts.servers or {})["*"] or {}

      for _, key in ipairs(server.keys or {}) do
        if key[1] == "<leader>cc" then
          key[1] = "<leader>cL"
        end
      end
    end,
  },
}
