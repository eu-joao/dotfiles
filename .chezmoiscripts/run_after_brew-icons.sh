#!/bin/sh
# Roda a cada `chezmoi apply` para manter os ícones sincronizados.
script="$HOME/.local/bin/brew-icons"
if [ -x "$script" ]; then
    if ! "$script"; then
        echo "brew-icons: aviso: sincronia de ícones falhou; o apply continua" >&2
    fi
else
    echo "brew-icons: aviso: $script não encontrado; backup ignorado" >&2
fi
