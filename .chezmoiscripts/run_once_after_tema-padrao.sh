#!/bin/sh
# Aplica o tema padrão apenas na primeira instalação, quando ainda não
# há tema ativo registrado. Não roda de novo a cada chezmoi apply e
# nunca sobrescreve a escolha feita depois com o set-theme.
state="$HOME/.local/state/set-theme/current"

if [ ! -s "$state" ]; then
    "$HOME/.local/bin/set-theme" rose-pine
fi
