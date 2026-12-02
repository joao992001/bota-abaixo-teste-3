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

### Fase 2 · engenhocas e eventos do tema (A63)
- Quem: (livre — última: sessão 01HthQDxRkYCgN9XMLafZiZ5, fez a passagem a pedido do usuário) · Desde: 2026-11-29 · Última atualização: 2026-12-02
- Pedido do usuário: "precisamos pensar nas engenhocas e eventos específicos desse tema" → escolheu 5 eventos e 7 engenhocas (A63).
- Arquivos reservados: `game/modes/eventos.gd` (G15–G19), `game/modes/spells.gd` (A09, A10, C06, C07, C08, D07, T08), `data/modos.json` (só os blocos novos), `art/src/cenarios/f2_elementos.py`.
- Passos:
  - [x] 1. Fichas (biblioteca do mapa `eventos.md` e `spells.md`) + A63.
  - [~] 2. (prancha `art/out/fase2/elementos_tema.png`, fonte `art/src/cenarios/f2_elementos.py`; AGUARDA aprovação + ordem) Prancha de conceito dos 12 → aprovação.
  - [ ] 3. Implementar um por vez (prancha aprovada → código → teste → vídeo curto), na ordem que o usuário escolher.
- **Próximo passo exato:** esperar aprovação da prancha e a ordem; começar pelo primeiro da ordem: ficha → código (eventos em `game/modes/eventos.gd` como G13/G14; engenhocas em `spells.gd` como as da mesma classe) → `data/modos.json` → manifesto (`eventos_permitidos`/`spells_permitidas`) → teste `--so=` → vídeo.
- Decisões pendentes do usuário: aprovar a prancha; ordem de implementação.

## AGUARDANDO USUÁRIO
- **Cargueiro jogável + .exe (2026-11-29)**: o usuário vai TESTAR o mapa no .exe enviado e avaliar o A62 (combate menos destrutivo) jogando.

## FILA (pedido pelo usuário, ninguém pegou ainda)
- Fase 2 · bloco D (o que resta de obra no palco).
- Desempenho: cartões do HUD (~1,2 ms/quadro constante) — ver `docs/manuais/desempenho.md` §7.

## CONCLUÍDO (últimos; detalhes no "Retomar aqui" do ESTADO)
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
