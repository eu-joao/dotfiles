# Tasklist - Refatoração e Sistema de Temas Modular

Este documento mapeia o planejamento para lapidar o repositório e implementar uma arquitetura de temas modular inspirada no estilo Omarchy / Omakub.

---

## Conceito da Arquitetura

1. **Desacoplamento**: A configuração principal de cada aplicativo (ex: `tmux.conf`, `Xresources`, `init.lua`) não deve conter definições rígidas ou diretas de esquemas de cores.
2. **Presets de Temas**: Os arquivos de temas ficam organizados por preset (ex: `rose-pine`, `dracula`, `gruvbox`, `catppuccin`, `solarized`, `tokyonight`).
3. **Tema Ativo (`current_theme`)**: Cada aplicativo aponta/inclui um arquivo padronizado de tema ativo ou simlink/cópia.
4. **Seletor Central**: Um script simples substitui os módulos de tema ativo de cada programa ao alternar a predefinição.

---

## Tarefas

### Fase 1: Estrutura Base de Presets
- [ ] Criar diretório central/padronizado para armazenar os presets de temas (`themes/`).
- [ ] Organizar os fragmentos de tema de cada software dentro do respectivo preset:
  - [ ] `rose-pine`
  - [ ] `dracula`
  - [ ] `gruvbox`
  - [ ] `catppuccin`
  - [ ] `solarized`

### Fase 2: Modularização por Software
- [ ] **xterm / UXTerm**:
  - [ ] Ajustar `Xresources` para incluir um caminho de tema ativo fixo.
  - [ ] Garantir suporte a reload com `xrdb`.
- [ ] **tmux**:
  - [ ] Ajustar `tmux.conf` para carregar `source-file` de um arquivo de tema ativo.
  - [ ] Testar persistência de estilo de janelas e bordas.
- [ ] **Neovim**:
  - [ ] Modificar `lua/plugins/themes.lua` para ler o tema ativo configurado.
- [ ] **Fastfetch / Shell (opcional)**:
  - [ ] Avaliar adequação de temas para fastfetch/zsh/fish.

### Fase 3: Script de Seleção e Aplicação de Temas
- [ ] Criar script executável `set-theme` (ou `theme-select`).
- [ ] Implementar atualização dos arquivos/links de tema ativo de cada programa.
- [ ] Adicionar disparo de reloads dinâmicos nos apps ativos (`xrdb -merge`, `tmux source-file`, etc.).

### Fase 4: Validação e Documentação
- [ ] Testar a alternância entre todos os temas sem quebrar a configuração base.
- [ ] Atualizar a documentação do repositório (`README.md` e arquivos `spec.md`).
