# Sistema de temas

Um comando troca as cores do xterm, do tmux, do nvim e do fish de uma vez. O desenho completo está na issue #1 (fechada); aqui fica o uso do dia a dia e como estender.

## Trocar de tema

```sh
set-theme dracula    # aplica o tema na hora
set-theme            # abre o menu de temas (fzf, com fallback numerado)
set-theme --list     # lista os temas disponíveis
set-theme --current  # mostra o tema ativo
```

Os temas disponíveis são `rose-pine`, `dracula`, `gruvbox`, `catppuccin-mocha`, `solarized-osaka`, `tokyonight` e `nier-automata` (claro, inspirado na UI de NieR:Automata; referência de cores em `specs/nier-automata.md`). O xterm e o tmux recarregam na hora; no nvim e no fish, o tema novo vale a partir da próxima abertura.

## Onde mora cada coisa

- Paleta de cada tema: `~/.config/themes/<id>/palette.toml` (no repo: `dot_config/themes/<id>/palette.toml`). É a fonte única das cores, nas seções `[cores]`, `[tmux]` e `[nvim]`.
- Arquivo de tema ativo, gerado pelo `set-theme`: `~/.config/xterm/themes/current`, `~/.config/tmux/themes/current.conf`, `~/.config/nvim/lua/config/current_theme.lua` e `~/.config/fish/themes/current.fish`. Não edite esses arquivos à mão: a próxima troca de tema os sobrescreve, e o `chezmoi apply` não toca neles.
- Tema ativo registrado: `~/.local/state/set-theme/current`.
- O comando em si: `~/.local/bin/set-theme` (no repo: `dot_local/bin/executable_set-theme`), um script Python 3 só com a biblioteca padrão.

Na primeira instalação, um script do chezmoi aplica o `rose-pine` se ainda não houver tema registrado. Depois disso, `chezmoi apply` nunca reseta a sua escolha.

## Adicionar um tema novo

1. Crie a pasta `dot_config/themes/<id>/` com um `palette.toml` seguindo o mesmo schema dos temas existentes (`[cores]` com os tokens gerais e a lista `ansi` de 16 cores, `[tmux]` com o destaque e o fundo secundário, `[nvim]` com o nome do colorscheme).
2. Rode `python3 tests/check_themes.py` — ele falha se faltar token, sobrar chave ou tiver hex inválido.
3. Depois do apply, `set-theme <id>` já funciona, sem tocar em nenhum outro arquivo.

## Adicionar um app novo no futuro

Aplique o mesmo desenho: um template de geração dentro do `set-theme` para o formato daquele app, um arquivo `current` gerado no diretório dele, e a configuração do app apontando para esse `current`. Os tokens semânticos da paleta (`bg`, `accent`, ...) são o ponto de partida para apps com interface gráfica.

## Fastfetch

O fastfetch não tem arquivo de tema gerado e a configuração dele não muda: o módulo `colors` emite blocos nas cores ANSI 40–47/100–107, que o terminal pinta com os `color0`–`color15` do tema ativo — então o bloco de cores acompanha cada tema sem nenhuma configuração. O logo (sixel) é uma imagem e não depende da paleta. Verificado capturando a saída dele sob um terminal e conferindo que os 16 valores mudam no `xrdb -query` a cada tema.

As cores das chaves, do título e do separador continuam sendo as padrão do próprio fastfetch, de propósito: colorir essas partes por tema exigiria gerar o config inteiro, o que não vale o ganho.

Para reverificar: aplique outro tema com `set-theme <tema>`, abra um terminal e rode `fastfetch` — o bloco `Colors` muda junto.

## Testes

```sh
python3 tests/check_themes.py
```

Roda o `set-theme` num HOME temporário e falha se uma paleta quebrar ou se um arquivo gerado não carregar no tmux, no xrdb ou no nvim. Não altera a sua configuração ativa. No GitHub, a mesma suíte roda em CI a cada push na `main` e nas branches de trabalho, antes do merge com squash.
