# Brew e o Brewfile

O `Brewfile` lista os programas instalados pelo Homebrew (taps, fórmulas e casks) para a máquina poder ser refeita a partir dele. Ele mora na raiz do clone do repo de dotfiles e é um arquivo **gerado** pelo `brew bundle dump` — não é editado à mão e não vai para a home (está no `.chezmoiignore`; o repo é a casa dele).

## Backup automático

A cada `chezmoi apply`, o hook `.chezmoiscripts/run_after_brew-backup.sh` chama o `brew-backup` (`~/.local/bin/brew-backup`; no repo, `dot_local/bin/executable_brew-backup`, um script Python 3 só com a biblioteca padrão). Falha do backup vira aviso no stderr e o apply termina com sucesso.

O que o `brew-backup` faz:

1. Localiza o brew no PATH. Sem brew, avisa e sai sem erro.
2. Localiza o repo de dotfiles com `chezmoi source-path` (a variável `BREW_BACKUP_REPO` sobrescreve esse caminho, para os testes).
3. Roda `brew bundle dump --describe --force --file=<repo>/Brewfile`, com a descrição de cada pacote no arquivo, para ele servir também de referência legível.
4. Se o `Brewfile` mudou, commita **somente ele** (mensagem `atualiza Brewfile`) e faz push na `main`. Antes de commitar, ele confere o índice: se já houver outro arquivo staged que não seja o `Brewfile`, não commita nada e avisa. Mudanças alheias não staged também ficam fora do commit — o script nunca varre mudança alheia para dentro dele.
5. Sem mudança no arquivo, não commita nem faz push.

Essa é a exceção ao fluxo de branches do repo, documentada no `AGENTS.md`: o `brew-backup` é a única coisa que commita direto na `main`, e só o `Brewfile`.

Para rodar o backup na mão, sem esperar um apply:

```sh
brew-backup
```

## Restaurar numa máquina nova

A ordem importa: **instale os programas antes do primeiro `chezmoi apply`**. Se o apply vier antes, o hook despeja um `Brewfile` da máquina vazia por cima do versionado, e a lista se perde.

1. Instale o brew e o chezmoi (pré-requisitos fora do `Brewfile`).
2. Clone este repo.
3. Instale os programas a partir do `Brewfile` versionado:

   ```sh
   brew bundle install --file=<clone>/Brewfile
   ```

4. Aplique os dotfiles:

   ```sh
   chezmoi apply
   ```

Para conferir o que o arquivo instala, sem instalar nada:

```sh
brew bundle list --file=<clone>/Brewfile
```

## Testes

```sh
python3 tests/check_brew.py
```

Roda o `brew-backup` com um brew falso no PATH e um repo git temporário com remote local: prova que o dump gera o arquivo, que a mudança gera commit só do `Brewfile` com push, que mudança alheia fica fora do commit, que a segunda execução sem mudança não commita e que sem brew o script só avisa. Não toca no brew real nem em nenhum remote de verdade. No GitHub, a suíte roda em CI junto com a de temas, a cada push, antes do merge com squash.
