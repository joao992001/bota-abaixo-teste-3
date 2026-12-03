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

### Canteiro · cena 2 (Fundação) refeita do zero — auditoria visual
- Quem: sessão 017desNJLabnbh98EwrZ9vQj · Desde: 2026-12-03 · Última atualização: 2026-12-03
- Pedido do usuário: "auditoria visual na segunda cena do primeiro mapa… muito confusa… coisas que não fazem sentido…
  a única sem característica própria… reformular tudo, fazer do zero". (Assumido: Fundação = etapa 2; confirmar com ele.)
- Arquivos reservados: `levels/canteiro_obras.lvl` (etapa2), `data/mapas/derruba/canteiro_obras.json` (cena 2),
  `art/src/cenarios/fase1_*` (Fundação), `game/modes/cena.gd` (_draw_e2)
- Passos (método `docs/manuais/derruba/mapa.md`):
  - [x] 1. Auditoria: `art/out/fase1/auditoria/fundacao_atual.png` + 8 problemas em `docs/fases/derruba/f1_canteiro/cenas/fundacao.md`
  - [ ] 2. Conceito novo (identidade própria) → fotografia conceitual → aprovação do usuário
  - [ ] 3. Código (geometria, palco, peças, perigos) → captura comparando com a fotografia
- Direção escolhida pelo usuário: **A — escavação a céu aberto** (2026-12-03, "A").
  - [x] 2a. Fotografia conceitual `art/out/fase1/fundacao_v2.png` (fonte `art/src/cenarios/fase1_fundacao_v2.py`) — composição APROVADA (2026-12-03)
  - [x] 2b. Acabamento visual (fundo pastel recuado como a ref5, plataformas saturadas com veios/parafusos/arame, plateia de
        operários na borda, luz em camadas, concreto saindo do bocal): `fundacao_v2.png` (limpa) + `fundacao_v2_etiquetas.png`
  - [x] 2c. Usuário: estronca "muito plana e contínua" → estroncas SEPARADAS em alturas diferentes (esq. linha 6 até pilar no bloco esq.; dir. linha 5 do pilar no bloco dir.), viga içada (linha 7,5) como degrau no meio; longarina do fundo cinza-pastel
- **Próximo passo exato:** AGUARDA aprovação do acabamento. Aprovado → passo 3: nova geometria da etapa 2 no
  `levels/canteiro_obras.lvl` (blocos de coroamento nas colunas 3–10 / 16–24 / 30–37, vãos = KO), manifesto da cena 2
  (estroncas, fôrma+plataforma, passarelas, paletes, cavaletes, gaiola), arte do palco e das peças (como `f2_jogo.py` PECAS),
  mecanismo `concreto_fresco` (lento → endurece) e `desmorona`; tirar os perigos antigos (vagonete, gerador, água).
- Decisões pendentes do usuário: aprovar a fotografia (e os perigos: concreto fresco, terra desmorona, gaiola no gancho).

## AGUARDANDO USUÁRIO
- **A64 vida das peças (2026-12-02)**: vida_mult 2 + dano_critico 4 em `data/modos.json` (bloco canteiro); .exe `Bota-Abaixo-A64.zip` enviado; o usuário vai jogar e dizer se ficou equilibrado. Ajuste fino = só mudar esses 2 números (estudo: `--estudo-destruicao=8 --estudo-arena=ID --estudo-vida=V --estudo-critico=N --estudo-semente=S`, com `--fixed-fps 60`). Se o Cargueiro seguir destrutivo: vida por mapa.
- **A63 engenhocas/eventos do Cargueiro (2026-12-02)**: prancha `art/out/fase2/elementos_tema.png` reenviada; falta aprovar e dar a ordem. O A64 (pedido jogando) passou na frente. Bloco antigo: passos 1 [x], 2 aguarda aprovação, 3 implementar um por vez; reservados `eventos.gd` (G15–G19), `spells.gd` (A09,A10,C06,C07,C08,D07,T08), `f2_elementos.py`.
- **Cargueiro jogável + .exe (2026-11-29)**: o usuário vai TESTAR o mapa no .exe enviado e avaliar o A62 (combate menos destrutivo) jogando.

## FILA (pedido pelo usuário, ninguém pegou ainda)
- Fase 2 · bloco D (o que resta de obra no palco).
- Desempenho: cartões do HUD (~1,2 ms/quadro constante) — ver `docs/manuais/desempenho.md` §7.

## CONCLUÍDO (últimos; detalhes no "Retomar aqui" do ESTADO)
- 2026-12-03 · Manômetro recalibrado (usuário: "descalibrado"): 0–100% linear + 3 faixas da regra (verde fica · amarelo moderada · vermelho total), traço em 35% e 70% (`hud.draw_gauge`, `modos.json mostrador/zonas`); captura `--manometro=DIR` — sessão 017desNJ…
- 2026-11-29 · A62 combate menos destrutivo no jogo todo (arremesso 1 de dano, só batida forte, sem dobro da luta; Canteiro 64→22% aos 60 s); Cargueiro no menu (eventos G02/G06/G10); bateria 703 ok; .exe testado (build Linux de ponta a ponta) — sessão 01HthQDx…
- 2026-11-29 · Fase 2: TODOS os perigos M1–M12 no padrão de animação e APROVADOS (M7 = A60 cúpula inteira alaga; M12 Kraken novo); transições v2 A61 (tempestade → ilha · Kraken → Atlântida) aprovadas; plataformas A57 nas 3 cenas (Destroços = A59 mangue); bateria 702 ok — sessão 01HthQDx…
- 2026-11-28 · M3 onda procedural aprovada; manual de animação; plataformas da cena 1 no tema aprovadas (A57, prancha); kit de passagem de bastão (`COMO_TRABALHAR.md` §8–§9, `PROMPT_UNIVERSAL.md`, `tools/folha_quadros.py`) — sessão 018QUPBQ…
- 2026-11-28 · Fase 2 bloco C: água + perigos M1–M11 no jogo (`--so=agua,m1..m11` verdes; capturas `art/out/fase2/uso/`); visual a lapidar (FILA) — sessões 017desNJ… e 018QUPBQ…
- 2026-11-28 · Fase 2 bloco B: cena viva do Cargueiro (`cena_cargueiro.gd`, `f2_jogo.py`); usuário aprovou a composição — sessão 017desNJ…
- 2026-11-28 · Correções urgentes do Canteiro (A56 regra dos 90 s, caixas no subterrâneo, FPS da G03, controle principal); bateria 623 ok, .exe — sessão 017desNJ…
- 2026-11-28 · Fase 2 bloco A: `.lvl` + manifesto + teste `--so=cargueiro` (2 rotas de verdade) + vitrine `--cargueiro=DIR` — sessão 017desNJ…
- 2026-11-28 · Dossiê da Fase 2 completo e APROVADO pelo usuário (A55) — sessão 017desNJ…
- 2026-11-28 · Protocolo de desempenho (2ª passada) + 2 vazamentos — sessão 017desNJ…
- 2026-11-28 · Projetos de Demolição v2 (A53), Controles (A51), Bots editáveis (A52), HUD vivo (A50) — outro chat
