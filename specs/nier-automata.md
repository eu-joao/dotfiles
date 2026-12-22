# Tema nier-automata: referência de cores

Referência estética do tema claro inspirado na UI de NieR:Automata (issue #16). Este documento mora só no repositório: guarda de onde cada cor veio, o que foi adaptado e as ideias para um futuro tema de XFCE. O tema em si fica em `dot_config/themes/nier-automata/palette.toml`, com um colorscheme local mínimo em `dot_config/nvim/colors/nier-automata.lua`.

## A regra de cor do jogo

A UI de NieR:Automata se apoia num bege quente e suave, com contraste baixo de propósito. O jogo evita usar cor para comunicar: diferenças são mostradas pelo peso e pela intensidade da fonte. Quando uma cor é indispensável, ela é um vermelho-alaranjado apagado, único destaque. O mesmo esquema aparece no minigame de hacking e na tela de mapa. Isso vale para as telas do sistema, não para a ambientação: cada área do mundo (deserto, floresta, ruínas) tem cores próprias de cenário, que aqui ficam só como contexto de clima, não como fonte de paleta.

## Fontes de cada cor base

| Cor adotada | Uso no tema | Fonte |
| --- | --- | --- |
| `#ddd8c7` | fundo (`bg`), texto sobre o destaque no tmux | `--background-primary` do bloco `.theme-dark` do `theme.css` do tema do Obsidian |
| `#49463d` | texto principal (`fg`, cursor, ponteiro) | `--text-normal` do mesmo bloco |
| `#c3bda8` | fundo secundário do tmux, painéis | paleta medida dos menus do jogo no Color Hex |
| `#594e4a` e `#4b413d` | seleção e barras escuras | tons escuros da mesma paleta medida dos menus |
| `#f0ece0` | texto sobre a seleção | `--text-highlight-bg` do tema do Obsidian |
| `#6e695b` | texto apagado (`inactive_fg`), comentários | `--interactive-accent` do tema do Obsidian |
| `#8f4433` | destaque (`accent`, comandos, palavras-chave) | derivação do vermelho-alaranjado apagado descrito no artigo da PlatinumGames, escurecido para ter contraste sobre o fundo claro |

Links consultados:

- Blog oficial da PlatinumGames sobre a UI de NieR:Automata: https://www.platinumgames.co.jp/dev-nier-automata/article/183
- Paleta “NieR Automata Menu Colors” (Color Hex): https://www.color-hex.com/color-palette/67271
- Tema do Obsidian de exloseur3d (licença MIT): https://github.com/exloseur3d/nier-theme e https://community.obsidian.md/themes/nier

## Paleta adotada

Tema claro, como os menus do jogo. Em tema claro, algumas convenções dos temas escuros se invertem:

- O `ansi[15]` (“branco brilhante”) é o texto escuro `#49463d`, não um branco: sobre o fundo bege, um branco sumiria. O `ansi[7]` vira um cinza-bege médio.
- O `accent_bright` do tmux é mais escuro que o `accent`, pelo mesmo motivo: ele é usado como texto sobre o fundo secundário tingido.
- A seleção do terminal é a barra escura invertida dos menus do jogo (texto claro sobre `#594e4a`), não um bloco claro.

O ANSI normal (vermelho, verde, amarelo, azul, magenta e ciano) é o desvio consciente do jogo: tons quentes e dessaturados, escuros o bastante para continuar distinguíveis sobre o fundo claro. Sem isso, erro, sucesso e sintaxe virariam bege sobre bege no terminal. Os tons brilhantes são versões mais claras dessas mesmas cores e servem para destaque, não para texto comum.

## Contraste conferido

Razões de contraste sobre o fundo `#ddd8c7`, calculadas a partir dos valores finais da paleta:

- Texto principal (`#49463d`): **6,61:1** — acima do mínimo de 4,5:1 para texto comum.
- Destaque (`#8f4433`): **4,84:1**, nas duas direções (destaque sobre o fundo e fundo sobre o destaque, usado no modo de seleção do tmux).
- Seleção (texto `#f0ece0` sobre `#594e4a`): **6,8:1**.
- Texto apagado (`#6e695b`): **3,84:1** — fica para comentários e partes inativas do tmux/fish, não para texto comum.
- `accent_bright` sobre o fundo secundário tingido do tmux: **4,7:1**.

## Desvios do jogo

- ANSI inventado a partir da paleta, dessaturado mas distinguível (ver acima). O jogo praticamente não tem essas cores.
- O destaque é uma derivação escurecida do vermelho-alaranjado apagado, não um valor medido único: sobre fundo claro, o tom literal dos menus não teria contraste.
- O colorscheme do nvim é local e mínimo, com grupos básicos nas cores da paleta. Não existe plugin colorscheme deste tema.
- Fonte, cantos retos e textura de papel/grade foram anotados abaixo, mas não são aplicados ao terminal nem ao nvim: o port envolve só cores, como os outros temas.

## Notas para um futuro tema de XFCE

Ainda fora de escopo (issue própria, se um dia existir):

- Barras de título e cabeçalhos em bloco escuro (`#4b413d`), texto claro por cima — é a cara dos menus do jogo.
- Painéis e fundos em camadas de bege: base `#ddd8c7`, secundário `#c3bda8`, destaques `#b0ab98`.
- Item selecionado invertido: bloco escuro com texto claro, como a seleção do tema.
- Vermelho-alaranjado apagado só em detalhes (foco, erro, ação principal), nunca como cor de fundo grande.
- Cantos retos, bordas finas e uma textura sutil de grade/papel por trás, como no papel de fundo dos menus.
- A fonte dos títulos no jogo tem serifas grossas (o tema do Obsidian se baseia nela para os cabeçalhos); para o XFCE, vale procurar um equivalente livre antes de copiar qualquer fonte do jogo.
- As cores de ambientação das áreas do jogo ficam de fora dessa base: se forem usadas um dia, entram como camada separada, com a própria justificativa, para não virar mistura bege genérica.

## Uso e validação

```sh
set-theme nier-automata   # aplica o tema (o padrão da primeira instalação continua rose-pine)
python3 tests/check_themes.py
```
