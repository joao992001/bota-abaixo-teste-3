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

### Combate destrói demais o mapa (JOGO TODO) → depois Cargueiro jogável + .exe
- Quem: sessão 01HthQDxRkYCgN9XMLafZiZ5 · Desde: 2026-11-29 · Última atualização: 2026-11-29
- Pedido do usuário: "o combate está muito destrutivo… você faz praticamente nada e destrói o mapa todo arremessando seus adversários… 2 minutos de mapa e já está tudo quebrado… fazer esse equilíbrio dentro do combate, no jogo todo, todos os mapas" + "colocar o mapa disponível, com as engenhocas e os eventos de mapa (os que já existem) para eu testar, e mandar o executável" (engenhocas/eventos NOVOS: definir depois com ele).
- Arquivos reservados: `game/modes/canteiro.gd` (dano das peças), `data/modos.json` (números de dano), `game/player/robot.gd` (só se o dano vier do golpe).
- Passos:
  - [x] 1. (medido: arremesso 10–11 HP × marretada 5–7 por partida) Medir de onde vem a destruição (marretada direta × robô arremessado batendo × engenhocas × eventos) com bots, no Canteiro e no Cargueiro (`--estudo-destruicao`).
  - [x] 2. (A62: `modos.json` impacto_vel 950/dano 1, forte 1500/dano 2, luta_mult 1; 1 dano por colisão; 64→22% aos 60 s; testes `luta,canteiro,etapas,verificacao,fachada,cargueiro,…` 0 falhas) Rebalancear (números em modos.json) para o arremesso deixar de ser a fonte principal; medir de novo; anotar A62.
  - [x] 3. (no menu com miniatura `game/assets/ui/arena_cargueiro_perdido.png`; eventos G02, G06, G10; engenhocas as 27 do Canteiro; partida de bots 150 s sem erro) Cargueiro no menu do Derruba (`modos[derruba].arenas`), engenhocas e eventos da biblioteca ligados; testes; vitrine.
  - [ ] 4. Bateria completa + `.exe` (`tools/exportar.sh`) → usuário.
- **Próximo passo exato:** passo 4: bateria completa (`--autotest`, ~25 min, em segundo plano) → `bash tools/exportar.sh` (modelos 4.7.1; se faltarem, baixar e conferir SHA512, ver COMO_TRABALHAR §4) → testar o build Linux com `tools/captura_etapas.sh` → zip do .exe → SendUserFile.
- Decisões pendentes do usuário: nenhuma.

## AGUARDANDO USUÁRIO

## FILA (pedido pelo usuário, ninguém pegou ainda)
- **Fase 2 · engenhocas e eventos NOVOS do Cargueiro** (definir com o usuário depois que ele testar o mapa) · bloco D (o que resta de obra no palco).
- Desempenho: cartões do HUD (~1,2 ms/quadro constante) — ver `docs/manuais/desempenho.md` §7.

## CONCLUÍDO (últimos; detalhes no "Retomar aqui" do ESTADO)
- 2026-11-29 · Fase 2: TODOS os perigos M1–M12 no padrão de animação e APROVADOS (M7 = A60 cúpula inteira alaga; M12 Kraken novo); transições v2 A61 (tempestade → ilha · Kraken → Atlântida) aprovadas; plataformas A57 nas 3 cenas (Destroços = A59 mangue); bateria 702 ok — sessão 01HthQDx…
- 2026-11-28 · M3 onda procedural aprovada; manual de animação; plataformas da cena 1 no tema aprovadas (A57, prancha); kit de passagem de bastão (`COMO_TRABALHAR.md` §8–§9, `PROMPT_UNIVERSAL.md`, `tools/folha_quadros.py`) — sessão 018QUPBQ…
- 2026-11-28 · Fase 2 bloco C: água + perigos M1–M11 no jogo (`--so=agua,m1..m11` verdes; capturas `art/out/fase2/uso/`); visual a lapidar (FILA) — sessões 017desNJ… e 018QUPBQ…
- 2026-11-28 · Fase 2 bloco B: cena viva do Cargueiro (`cena_cargueiro.gd`, `f2_jogo.py`); usuário aprovou a composição — sessão 017desNJ…
- 2026-11-28 · Correções urgentes do Canteiro (A56 regra dos 90 s, caixas no subterrâneo, FPS da G03, controle principal); bateria 623 ok, .exe — sessão 017desNJ…
- 2026-11-28 · Fase 2 bloco A: `.lvl` + manifesto + teste `--so=cargueiro` (2 rotas de verdade) + vitrine `--cargueiro=DIR` — sessão 017desNJ…
- 2026-11-28 · Dossiê da Fase 2 completo e APROVADO pelo usuário (A55) — sessão 017desNJ…
- 2026-11-28 · Protocolo de desempenho (2ª passada) + 2 vazamentos — sessão 017desNJ…
- 2026-11-28 · Projetos de Demolição v2 (A53), Controles (A51), Bots editáveis (A52), HUD vivo (A50) — outro chat
