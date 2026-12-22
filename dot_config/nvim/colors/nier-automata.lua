-- Colorscheme local minimo do tema nier-automata (issue #16).
-- As cores vem da paleta documentada em specs/nier-automata.md; em tema
-- claro, as variantes "bright" sao mais escuras que a cor normal, para
-- continuar legiveis sobre o fundo bege.

vim.cmd("highlight clear")
if vim.fn.exists("syntax_on") == 1 then
  vim.cmd("syntax reset")
end

vim.o.background = "light"
vim.g.colors_name = "nier-automata"

local hl = vim.api.nvim_set_hl

local c = {
  bg = "#ddd8c7",
  panel = "#e7e1cf",
  fg = "#49463d",
  muted = "#6e695b",
  faint = "#8f8975",
  ink = "#4b413d",
  bar_fg = "#f0ece0",
  secondary = "#c3bda8",
  secondary_tinted = "#cdc3ab",
  line = "#d2cbb6",
  border = "#b0ab98",
  accent = "#8f4433",
  red = "#a03d2d",
  green = "#55663a",
  yellow = "#7d621a",
  blue = "#4d637d",
  magenta = "#7b5a6e",
  cyan = "#4d6f6a",
  error_fg = "#9c3524",
  error_bg = "#e3c2b4",
  ok_bg = "#c5cfb0",
  warn_bg = "#ddd3ae",
  search_bg = "#c8a64f",
}

-- Base
hl(0, "Normal", { fg = c.fg, bg = c.bg })
hl(0, "NormalFloat", { fg = c.fg, bg = c.panel })
hl(0, "FloatBorder", { fg = c.border, bg = c.panel })
hl(0, "SignColumn", { fg = c.muted, bg = c.bg })
hl(0, "LineNr", { fg = c.faint, bg = c.bg })
hl(0, "CursorLineNr", { fg = c.fg, bg = c.line, bold = true })
hl(0, "CursorLine", { bg = c.line })
hl(0, "ColorColumn", { bg = c.line })
hl(0, "WinSeparator", { fg = c.border })
hl(0, "VertSplit", { fg = c.border })
hl(0, "Folded", { fg = c.muted, bg = c.secondary_tinted })
hl(0, "FoldColumn", { fg = c.faint, bg = c.bg })
hl(0, "EndOfBuffer", { fg = c.border, bg = c.bg })

-- Selecao e busca: barra escura invertida, como nos menus do jogo
hl(0, "Visual", { fg = c.bar_fg, bg = "#594e4a" })
hl(0, "VisualNOS", { fg = c.bar_fg, bg = "#594e4a" })
hl(0, "Search", { fg = c.fg, bg = c.search_bg })
hl(0, "IncSearch", { fg = c.bar_fg, bg = c.accent })
hl(0, "CurSearch", { fg = c.bar_fg, bg = c.accent })

-- Sintaxe
hl(0, "Comment", { fg = c.muted, italic = true })
hl(0, "Constant", { fg = c.yellow })
hl(0, "String", { fg = c.green })
hl(0, "Character", { fg = c.green })
hl(0, "Number", { fg = c.yellow })
hl(0, "Boolean", { fg = c.red })
hl(0, "Float", { fg = c.yellow })
hl(0, "Identifier", { fg = c.fg })
hl(0, "Function", { fg = c.blue })
hl(0, "Statement", { fg = c.accent, bold = true })
hl(0, "Keyword", { fg = c.accent, bold = true })
hl(0, "Operator", { fg = c.fg })
hl(0, "PreProc", { fg = c.magenta })
hl(0, "Type", { fg = c.magenta })
hl(0, "Special", { fg = c.cyan })
hl(0, "SpecialComment", { fg = c.muted, italic = true })
hl(0, "Underlined", { fg = c.blue })
hl(0, "Title", { fg = c.fg, bold = true })
hl(0, "Directory", { fg = c.blue, bold = true })

-- Treesitter: reaproveita os grupos de sintaxe acima
hl(0, "@variable", { link = "Identifier" })
hl(0, "@constant", { link = "Constant" })
hl(0, "@string", { link = "String" })
hl(0, "@number", { link = "Number" })
hl(0, "@function", { link = "Function" })
hl(0, "@keyword", { link = "Keyword" })
hl(0, "@type", { link = "Type" })
hl(0, "@comment", { link = "Comment" })
hl(0, "@operator", { link = "Operator" })

-- Erros, avisos e diff
hl(0, "Error", { fg = c.error_fg, bg = c.error_bg, bold = true })
hl(0, "ErrorMsg", { fg = c.error_fg, bg = c.error_bg })
hl(0, "WarningMsg", { fg = c.yellow, bold = true })
hl(0, "Todo", { fg = c.bar_fg, bg = c.accent, bold = true })
hl(0, "DiagnosticError", { fg = c.error_fg })
hl(0, "DiagnosticWarn", { fg = c.yellow })
hl(0, "DiagnosticInfo", { fg = c.blue })
hl(0, "DiagnosticOk", { fg = c.green })
hl(0, "DiffAdd", { fg = c.green, bg = c.ok_bg })
hl(0, "DiffChange", { fg = c.yellow, bg = c.warn_bg })
hl(0, "DiffDelete", { fg = c.error_fg, bg = c.error_bg })
hl(0, "DiffText", { fg = c.fg, bg = c.warn_bg, bold = true })
hl(0, "Added", { fg = c.green, bg = c.ok_bg })
hl(0, "Changed", { fg = c.yellow, bg = c.warn_bg })
hl(0, "Removed", { fg = c.error_fg, bg = c.error_bg })

-- Barras e menus
hl(0, "StatusLine", { fg = c.bar_fg, bg = c.ink })
hl(0, "StatusLineNC", { fg = c.secondary, bg = "#6e6858" })
hl(0, "TabLine", { fg = c.muted, bg = c.secondary })
hl(0, "TabLineSel", { fg = c.bar_fg, bg = c.ink, bold = true })
hl(0, "TabLineFill", { bg = c.secondary })
hl(0, "Pmenu", { fg = c.fg, bg = c.secondary })
hl(0, "PmenuSel", { fg = c.bar_fg, bg = "#594e4a" })
hl(0, "PmenuSbar", { bg = c.border })
hl(0, "PmenuThumb", { bg = c.accent })
hl(0, "MatchParen", { fg = c.bar_fg, bg = c.accent, bold = true })
hl(0, "NonText", { fg = c.border, bg = c.bg })
hl(0, "SpecialKey", { fg = c.border, bg = c.bg })
hl(0, "Whitespace", { fg = c.border })
