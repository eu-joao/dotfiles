-- Tema ativo gerado pelo set-theme em lua/config/current_theme.lua.
-- Sem o arquivo (ou com conteudo invalido), vale o rose-pine.
local function tema_ativo()
  local ok, tema = pcall(require, "config.current_theme")
  if ok and type(tema) == "string" and tema ~= "" then
    return tema
  end
  return "rose-pine"
end

return {
  {
    "ellisonleao/gruvbox.nvim",
    priority = 1000,
    config = true,
    opts = {
      transparent_mode = true,
    },
  },
  {
    "catppuccin/nvim",
    name = "catppuccin",
    priority = 1000,
    opts = {
      flavour = "mocha", -- latte, frappe, macchiato, mocha
      transparent_background = true,
      float = { transparent = true, solid = true },
      term_colors = true,
    },
  },
  {
    "rose-pine/neovim",
    name = "rose-pine",
    opts = {
      variant = "auto", -- auto, main, moon, or dawn
      styles = {
        transparency = true,
      },
    },
  },
  {
    "Mofiqul/dracula.nvim",
    opts = {
      transparent_bg = true,
    },
  },
  {
    "folke/tokyonight.nvim",
    opts = {
      transparent = true,
      styles = {
        sidebars = "transparent",
        floats = "transparent",
      },
    },
  },

  {
    "LazyVim/LazyVim",
    opts = {
      colorscheme = tema_ativo(), -- gruvbox, catppuccin, rose-pine, dracula, tokyonight
    },
  },
}
