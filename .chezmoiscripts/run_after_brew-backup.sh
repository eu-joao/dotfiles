#!/bin/sh
# Roda a cada `chezmoi apply` para manter o Brewfile do repo atualizado.
# Falha do backup vira aviso no stderr e o apply termina com sucesso:
# o Brewfile desatualizado por um apply nao pode bloquear o resto.
script="$HOME/.local/bin/brew-backup"

if [ -x "$script" ]; then
    if ! "$script"; then
        echo "brew-backup: aviso: backup do Brewfile falhou; o apply continua" >&2
    fi
else
    echo "brew-backup: aviso: $script não encontrado; backup ignorado" >&2
fi
