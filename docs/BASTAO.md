# BASTÃO — quem está fazendo o quê AGORA (todo chat lê isto antes de qualquer coisa)

Vários chats (contas/sessões) trabalham na MESMA branch (`claude/practical-maxwell-hldv9n`). O contêiner de cada chat
some quando ele para (limite de uso, reinício, conversa encerrada): **o que não está commitado e enviado se perde.**
Este quadro é o que permite outro chat continuar EXATAMENTE de onde o anterior parou. Regras em `docs/COMO_TRABALHAR.md` §6.

## Regras rápidas
1. **Ao começar:** `git pull --rebase origin claude/practical-maxwell-hldv9n` → leia este quadro → leia o bloco da tarefa.
2. **Pegar tarefa:** crie/atualize o seu bloco em EM ANDAMENTO (tarefa, arquivos reservados, passos, próximo passo) e
   faça commit+push **antes** de mexer no resto ("bastão: pega <tarefa>").
3. **Arquivos reservados** por outro bloco EM ANDAMENTO: não mexa sem o usuário mandar (evita conflito entre chats).
4. **Passos pequenos (≤ ~20 min).** Terminou um passo → marque `[x]` com o commit, reescreva **Próximo passo exato**,
   commit+push **junto com o trabalho**. Nunca termine um turno com trabalho só no contêiner.
5. **Continuar o de outro chat:** se o usuário pedir ("continue de onde o outro parou") ou o bloco estiver parado e o
   usuário falar da mesma tarefa, assuma: troque "Quem" e "Desde", siga do **Próximo passo exato**. O que não tinha
   commit está perdido — refaça a partir do último `[x]`.
6. **Esperando o usuário:** mova o bloco para AGUARDANDO USUÁRIO com a pergunta exata (e o que foi enviado a ele).
7. **Terminou:** 1 linha em CONCLUÍDO (o resto vai para o "Retomar aqui" do `docs/ESTADO.md`) e apague o bloco.

## Modelo de bloco (copie)
```
### <tarefa curta>
- Quem: <chat/conta ou id da sessão> · Desde: <data hora> · Última atualização: <data hora>
- Pedido do usuário: "<frase dele>"
- Arquivos reservados: <pastas/arquivos que só este chat mexe>
- Passos:
  - [x] 1. ... (commit abc1234)
  - [ ] 2. ...
- **Próximo passo exato:** <o que fazer, com arquivo e comando>
- Decisões pendentes do usuário: <ou "nenhuma">
```

## EM ANDAMENTO

### Fase 2 · cena 1 (Alto-Mar): plataformas no tema (A57) no jogo + animação dos perigos no padrão novo
- Quem: sessão 01HthQDxRkYCgN9XMLafZiZ5 (assumiu da 018QUPBQ…) · Desde: 2026-11-28 · Última atualização: 2026-11-28
- Pedido do usuário: "lapidar as artes e as animações… a onda tá feia, os contêineres caindo não tão legal" + "o contexto
  visual das plataformas não se encaixa no tema" + "agora vamos colocar mais plataformas" → **"extremamente aprovado, é esse o
  caminho"** (A57: peças do tema + apoio visível; fases recheadas de plataformas).
- Arquivos reservados: `art/src/cenarios/f2_plataformas.py`, `art/src/cenarios/f2_jogo.py`, `game/assets/cargueiro/`,
  `game/modes/mec_onda.gd`, `game/modes/mecanismos.gd` (M1/M2), cena 1 do manifesto `data/mapas/derruba/cargueiro_perdido.json`
- Feito (commits na branch): manual `docs/manuais/animacao.md`; **M3 onda procedural APROVADA** ("aceitável; dá para melhorar
  depois") `game/modes/mec_onda.gd` + vídeos `out/videos/cargueiro_onda_v2(_lento).mp4`; prancha das plataformas APROVADA
  `art/out/fase2/plataformas_cena1_novas.png` (fonte `f2_plataformas.py`); contêiner de cima da boia REMOVIDO do manifesto.
- Passos:
  - [x] 1. (commit d1a7adc; `--so=cargueiro,mapa,m1,m2,m3,agua,bots` 0 falhas; captura igual à prancha) **Plataformas aprovadas → jogo.** (a) `f2_jogo.py`: `e1_palco()` passa a devolver `f2_plataformas.e1_palco_mar()` e
    `_pecas_e1()` passa a devolver `f2_plataformas.pecas_mar()` (import `f2_plataformas as fpl`); (b) manifesto, cena `alto_mar`,
    `estruturas` (edição pontual): `andaimes` += `[5, 9, 2]`, `[22, 9, 2]`, `[26, 3, 2]` (viram p1_andaime_4/5/6) e `vigas` +=
    `[2, 3, 4]` (p1_viga_1, o bote nos turcos) — confira em `canteiro.gd` (`_add` de andaime/viga) se o retângulo bate com o desenho
    (passarela: x−6, y−4, larg+12, 28 px; bote: topo em 3T); (c) `NODE_PATH=$(npm root -g) python3 art/src/cenarios/f2_jogo.py` →
    copiar `art/out/game/cargueiro/*` para `game/assets/cargueiro/` → `godot --headless --path game --import`; (d) teste
    `--so=cargueiro,mapa,m1,m2,m3` (no `driver.gd` a contagem do Alto-Mar sobe de 11 para 15 peças); (e) captura
    `--cargueiro=DIR` e conferir de perto que cada peça está onde a prancha mostra; bots alcançam (`--so=bots`).
  - [x] 2. (commit c194334; **APROVADO** pelo usuário 2026-11-28: "ficou muito bom"; vídeo `out/videos/cargueiro_conteiner_v2(_lento).mp4`) M1 contêiner no padrão `animacao.md` (`game/modes/mec_conteiner.gd`, como `mec_onda.gd`): sai da PILHA de carga do
    navio no fundo (amarras estalam, balança, escorrega), cai girando e acelerando, achata e quica, poeira/lascas, robô
    esmagado/arremessado (hitstop + `vis.hurt`); vídeo `--video-so=conteiner_cai --video-passo=1` + folha de quadros → usuário.
  - [x] 2b. (commits 2fc6a28 + 8aa00be; **APROVADO** 2026-11-28; vídeo `out/videos/cargueiro_onda_v3(_lento).mp4`) **Onda (M3): melhorar a COMPOSIÇÃO** (usuário 2026-11-28: "a física está muito boa, mas a animação está meio estranha: ela sobe, aí para… vem de um lado, ou só pega nos cantos — vamos melhorar a composição"). Diagnóstico: nasce no canto, cresce PARADA (parede), tomba só no canto. Usuário escolheu **A58 "vem e varre"** → código em `mec_onda.gd` → vídeo.
  - [x] 3. (commit 99a8b8e; vídeo `out/videos/cargueiro_gancho_v2(_lento).mp4`; **APROVADO** 2026-11-28: "prossiga") M2 gancho no mesmo padrão (pêndulo com cabo que verga, antecipação puxando, pancada com hitstop) → vídeo → usuário.
  - [x] 4. (**APROVADO** "muito bom" 2026-11-28; Destroços = A59 mangue; no jogo: `--so=cargueiro,mapa,m4..m11,agua` 0 falhas; capturas `art/out/fase2/uso/f2_3_destrocos_a59.png`, `f2_2_atlantida_a57.png`; fonte `f2_plataformas23.py`) Aplicar A57 nas cenas Destroços e Atlântida (prancha antes × depois, mais plataformas) → aprovação → jogo.
  - [x] 5a. (commit e9025a9; **APROVADO** 2026-11-29; vídeo `out/videos/cargueiro_tubarao_v2(_lento).mp4`)
  - [x] 5b. (commit fee39a0; **APROVADO** "perfeito" 2026-11-29; vídeo `out/videos/cargueiro_mare_v2(_lento).mp4`)
  - [x] 5c. (commit 9714e10; **APROVADO** 2026-11-29; vídeo `out/videos/cargueiro_boia_v2(_lento).mp4`)
  - [x] 5d. (commit 27e5f68; **APROVADO** 2026-11-29; `mec_rede.gd`, peça `oculta` no canteiro)
  - [~] 5e. (v2 visual feito; usuário não entendeu a água de um lado só → **A60: a cúpula inteira alaga e seca** (regra nova em `_cupula`, zona cobre a cena, testes m7/agua reescritos); vídeo v3 aprovado com ajustes ("mais tempo" → 13 s; "vários pontos rachando" → 4 rachas) → v4 `out/videos/cargueiro_cupula_v4.mp4`; teste m11 agora volta ao menu (sujava o `cargueiro`); `--so=m7,m8,m9,m11,agua,cargueiro` 0 falhas; AGUARDA aprovação do v4) M7 cúpula racha (Atlântida) no padrão de animação → vídeo → usuário. M6 rede de carga no padrão de animação → vídeo → usuário. M5 contêiner boiando no padrão de animação → vídeo → usuário. M4 maré no padrão de animação (usuário: "pode seguir com a maré") → vídeo → usuário. M10 tubarão no padrão de animação (usuário 2026-11-28: "pode seguir com o tubarão") → vídeo → usuário.
  - [~] 5f. (`game/modes/mec_lustre.gd`; cai onde está o MEIO dele; vídeo `out/videos/cargueiro_lustre_v2(_lento).mp4`; `--so=m8` ok; AGUARDA avaliação) M8 lustre no padrão de animação → vídeo → usuário (usuário 2026-11-29: "siga com eles").
  - [~] 5g. (`game/modes/mec_concha.gd`; tampa fechada na FRENTE de quem está preso; vídeo `out/videos/cargueiro_concha_v2(_lento).mp4`; `--so=m9` ok; AGUARDA avaliação) M9 concha.
  - [~] 5h. (`game/modes/mec_geiser.gd`; vídeo `out/videos/cargueiro_geiser_v2(_lento).mp4`; `--so=m11` ok; AGUARDA avaliação) M11 gêiser.
  - [ ] 5. (retomado; era PAUSADO pelo usuário 2026-11-29: "vamos pular essa parte agora" — cúpula v4 enviada sem resposta; faltam M8 lustre, M9 concha, M11 gêiser) Depois: perigos da cena 2 (M4 maré, M5 boia, M6 rede, M10 tubarão) e 3 (M7, M8, M9, M11) no padrão de animação.
- **Próximo passo exato:** esperar aprovação da cúpula v4. Aprovado → M8 lustre (Atlântida): ler `_lustre`/`_draw_lustre`, caso no vídeo do driver, gravar atual, diagnóstico, refazer em `game/modes/mec_lustre.gd` → vídeo.
- Decisões pendentes do usuário: aprovar a cúpula v4.

### Fase 2 · TRANSIÇÕES do Alto-Mar (encalha → Destroços · afunda → Atlântida)
- Quem: sessão 01HthQDxRkYCgN9XMLafZiZ5 · Desde: 2026-11-29 · Última atualização: 2026-11-29
- Pedido do usuário: "vamos pular essa parte agora e começar a fazer a parte das transições: do navio para a ilha e do navio para Atlântida" (storyboard APROVADO `art/out/fase2/transicoes.png`, ficha `docs/fases/derruba/f2_cargueiro/cenas/conves.md`).
- Arquivos reservados: `game/modes/etapas.gd` (parte do Cargueiro), `game/modes/cena_cargueiro.gd`, novos `game/modes/trans_*.gd`.
- Passos:
  - [x] 1. Gravadas as viradas de hoje: moderada usava a rampa da Fachada (sem sirene/rocha/tranco), total a queda genérica com andaimes de OBRA caindo.
  - [~] 4. (storyboard v2 APROVADO "pode fazer"; código `trans_cargueiro.gd` v2 + `etapas.gd`; vídeos `out/videos/cargueiro_trans_ilha_v2.mp4` e `cargueiro_trans_kraken_v2.mp4`; `--so=cargueiro,etapas,fachada,m7,agua` 0 falhas; **APROVADO** 2026-11-29) **REPROVADO 2026-11-29 → A61:** storyboard novo (tempestade + parte ao meio + relâmpago → ilha · Kraken afunda o navio + queda até o fundo) → aprovação → código.
  - [~] 2. (v1 reprovada; código `game/modes/trans_cargueiro.gd` + ganchos em `etapas.gd`/`cena_cargueiro.gd`; peças do mar caem com o próprio desenho (`canteiro.gd`); faixa reduz fonte em texto longo (`kit.gd`); vídeo `out/videos/cargueiro_trans_encalha.mp4`; `--so=cargueiro,etapas,fachada` 0 falhas; AGUARDA aprovação) Moderada (encalha → voo em arco → Destroços).
  - [~] 3. (código em `trans_cargueiro.gd` (_update_total/_draw_total) + `etapas.gd` (queda chama tc; cúpula recomeça seca na chegada); vídeo `out/videos/cargueiro_trans_afunda.mp4`; `--so=cargueiro,etapas,fachada,m7,agua` 0 falhas; AGUARDA aprovação das duas) Total (racha, parte ao meio, queda lenta pelo mar → Atlântida).
- **Próximo passo exato:** esperar o usuário avaliar M8 lustre, M9 concha e M11 gêiser (vídeos `cargueiro_lustre_v2`, `cargueiro_concha_v2`, `cargueiro_geiser_v2`). Com isso todos os perigos da Fase 2 estão no padrão de animação. Depois: blocos D/E/F (`docs/fases/derruba/f2_cargueiro/DOSSIE.md` §3) ou o que ele mandar.
- Decisões pendentes do usuário: avaliar M8/M9/M11.

## AGUARDANDO USUÁRIO

## FILA (pedido pelo usuário, ninguém pegou ainda)
- (em andamento acima, passos 2–5) **Lapidar o visual dos perigos M1–M11 no jogo** (usuário 2026-11-28, vendo `art/out/fase2/uso/*.png`: "os perigos existem, mas pelas fotos faltam muitos ajustes visuais, estão bem ruins — pode continuar o fluxo, depois a gente lapida"). Fazer depois de M8/M9: prancha de cada perigo no tema (como a do tubarão) → arte no jogo.
- **Fase 2 · bloco D (contêineres + ARTE DO PALCO no tema: o usuário pediu trocar caixotes/andaimes do canteiro pelos do mar)**, **E (eventos G15–G19)**, **F (entrega)** — ver `DOSSIE.md` §3.
- Desempenho: cartões do HUD (~1,2 ms/quadro constante) — ver `docs/manuais/desempenho.md` §7.

## CONCLUÍDO (últimos; detalhes no "Retomar aqui" do ESTADO)
- 2026-11-28 · M3 onda procedural aprovada; manual de animação; plataformas da cena 1 no tema aprovadas (A57, prancha); kit de passagem de bastão (`COMO_TRABALHAR.md` §8–§9, `PROMPT_UNIVERSAL.md`, `tools/folha_quadros.py`) — sessão 018QUPBQ…
- 2026-11-28 · Fase 2 bloco C: água + perigos M1–M11 no jogo (`--so=agua,m1..m11` verdes; capturas `art/out/fase2/uso/`); visual a lapidar (FILA) — sessões 017desNJ… e 018QUPBQ…
- 2026-11-28 · Fase 2 bloco B: cena viva do Cargueiro (`cena_cargueiro.gd`, `f2_jogo.py`); usuário aprovou a composição — sessão 017desNJ…
- 2026-11-28 · Correções urgentes do Canteiro (A56 regra dos 90 s, caixas no subterrâneo, FPS da G03, controle principal); bateria 623 ok, .exe — sessão 017desNJ…
- 2026-11-28 · Fase 2 bloco A: `.lvl` + manifesto + teste `--so=cargueiro` (2 rotas de verdade) + vitrine `--cargueiro=DIR` — sessão 017desNJ…
- 2026-11-28 · Dossiê da Fase 2 completo e APROVADO pelo usuário (A55) — sessão 017desNJ…
- 2026-11-28 · Protocolo de desempenho (2ª passada) + 2 vazamentos — sessão 017desNJ…
- 2026-11-28 · Projetos de Demolição v2 (A53), Controles (A51), Bots editáveis (A52), HUD vivo (A50) — outro chat
