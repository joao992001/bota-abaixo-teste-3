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

### Combate x destruição: equilíbrio da progressão (A64)
- Quem: sessão 017desNJd9k7p2kz8hCHQSzt · Desde: 2026-12-02 17:25 · Última atualização: 2026-12-02 17:25
- Pedido do usuário (jogando o .exe, mapas 1 e 2): "o combate é muito destrutivo… bater forte quebra pilastra, bater forte no outro player quebra pilastra, cair em cima da pilastra destrói a pilastra toda… só não destrói se ficar parado"; o % de virada talvez esteja bom, o combate é que é desleal.
- Arquivos reservados: `game/modes/canteiro.gd` (hammer/damage/_cascata), `game/modes/demolicao.gd` (attack/luta_quebra), `game/player/robot.gd` (batida/pouso), bloco `canteiro` do `data/modos.json`, `game/tests/driver.gd` (estudo_destruicao).
- Passos:
  - [x] 1. Medição (4 bots médios, 2 partidas/mapa): Canteiro 23–38% aos 60 s, 27–64% aos 90 s; Cargueiro 22–29% / 40–44%. Robô arremessado (batida+parede) = 6–10 HP por partida, ~30–40% de tudo; marretada pesada conta mesmo quando acerta o RIVAL (`canteiro.hammer` roda sempre); CRÍTICO (ponta/carga, comum em humano) = 9999 → peça inteira cai + cascata racha as de cima.
  - [x] 2. Usuário RECUSOU tirar dano do combate: "dar mais vida às pilastras… rodar muitos testes com os bots". Feito `vida_mult` + `dano_critico` (cc70634).
  - [x] 3a. Varredura feita: escolhido vida_mult 2 + dano_critico 4 (A64 na tabela do `reformulacao_derruba.md`); `--so=luta,canteiro,etapas,verificacao,cargueiro` 0 falhas.
  - [x] 3c. Bateria: 700 ok, 3 falhas → escora (agora 4 marretadas) e SORTEIO (aceita Cargueiro) corrigidos; `renascer` cena 2 falhou com evento G04 (choque) ativo, passou 2× sozinho = instável, não é da A64.
  - [ ] 3b. Varredura vida_mult 1/2/3 (crit 4), 8 partidas/mapa (`/tmp/est/varre.sh VIDA CRIT N SEMENTE`, `--fixed-fps 60` ≈ 40 s/partida) → escolher valor (meta: luta normal aos 90 s < 35% na mediana) → gravar no modos.json → `--so=` canteiro/cargueiro → bateria → vídeo.
- **Próximo passo exato:** `bash tools/exportar.sh` (modelos 4.7.1 já instalados nesta sessão) → zip do .exe → SendUserFile → usuário joga e confirma. Se o Cargueiro ainda parecer destrutivo: vida própria por mapa (2,5 lá).
- Decisões pendentes do usuário: aprovar a regra A64.

## AGUARDANDO USUÁRIO
- **A63 engenhocas/eventos do Cargueiro (2026-12-02)**: prancha `art/out/fase2/elementos_tema.png` reenviada; falta aprovar e dar a ordem. O A64 (pedido jogando) passou na frente. Bloco antigo: passos 1 [x], 2 aguarda aprovação, 3 implementar um por vez; reservados `eventos.gd` (G15–G19), `spells.gd` (A09,A10,C06,C07,C08,D07,T08), `f2_elementos.py`.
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
