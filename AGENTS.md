# Instruções para agentes

## Contexto do repositório

Este repositório guarda os dotfiles pessoais, geridos com chezmoi. O clone fonte fica em `~/.local/share/chezmoi` e cada arquivo segue o padrão de nomes do chezmoi (`dot_config/` vira `~/.config/`, `dot_local/bin/` vira `~/.local/bin/`).

- `specs/<app>.md`: referência do comportamento esperado de cada app (hoje, tmux), sobre o deploy. Fica só no repo (ignorado pelo chezmoi), nunca dentro do diretório do app. Leia a spec do app antes de alterar a configuração dele.
- `.chezmoiignore`: arquivos do source que não são deployados para a home (docs, testes e arquivos gerados em tempo de execução).
- `.github/workflows/`: CI que roda a suíte de testes do sistema de temas.
- Sistema de temas: referência de uso e extensão em `specs/temas.md`. Cada etapa nova é uma issue.

## Fluxo de trabalho

- A `main` é a trunk e está protegida contra force-push e deleção, inclusive para admins. Trabalho não entra nela com commit direto.
- Cada etapa vive em uma issue (ou subissue). O trabalho acontece em uma branch `{numero}-{titulo-kebab}`, em worktree própria em `~/github/worktrees/`. Sem issue, use uma branch descritiva curta em kebab.
- Não há Pull Requests neste repositório: a branch vai para o remote (push só dela), o CI roda a cada push em qualquer branch, e o merge com squash é feito direto na `main`.
- Exceção, só para o `Brewfile`: arquivo gerado pelo `brew bundle dump`. O `brew-backup`, rodado pelo hook a cada `chezmoi apply`, é a única coisa que commita direto na `main` — e commita **somente** o `Brewfile` (mensagem `atualiza Brewfile`), com push em seguida. Ver `specs/brew.md`.
- A branch nasce da `main` atualizada, sem misturar alterações não commitadas que já existam no clone fonte.
- O merge com squash só acontece com as validações locais pertinentes ao que mudou **e** o CI verdes. Commits novos na branch disparam o CI de novo.
- Com tudo verde, faça merge com squash da branch na `main` (`git merge --squash`), commit com o padrão de mensagem abaixo e push da `main`.
- Depois do merge, apague a branch local, a branch remota e o worktree. O CI roda de novo na `main` como última verificação.

## Convenções

- Sem Conventional Commits. Mensagens de commit em minúsculo, no imperativo, sem acentuação nem caracteres especiais (ex.: `remove tasklist de temas migrada para a issue 1`).
- A estrutura de diretórios e arquivos segue o padrão do chezmoi. Prefixos como `private_` e `executable_` só quando forem necessários.
- Comentários simples em bloco, para explicar detalhes específicos. Evite comentários inline que poluam o arquivo.
- Se a mudança alterar um comportamento descrito na spec de um app, atualize a spec correspondente na mesma branch.
- Nunca rode `chezmoi apply` a partir de uma branch de trabalho nem sobre a home real para testar uma mudança. Use um HOME temporário (com `--source` da branch e destino temporário) quando precisar conferir o deploy.
- Texto em português do Brasil, em linguagem simples, sem jargão desnecessário.

## Validação

Execute as validações pertinentes aos arquivos alterados:

- Scripts shell: conferir a sintaxe (`bash -n` ou equivalente).
- Python: conferir a sintaxe e rodar os testes do arquivo alterado, quando existirem.
- Configurações de app: carregar a configuração como o app carrega (tmux sobe, nvim em modo headless, xrdb lê o Xresources), sem erro.
- Chezmoi: conferir o diff do deploy num destino temporário antes de confiar na mudança.
- Sistema de temas: `python3 tests/check_themes.py` (o mesmo comando roda no CI a cada push).
- Markdown: reler caminhos, comandos e links citados, para não documentar coisa que não existe.
