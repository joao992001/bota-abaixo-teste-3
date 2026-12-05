# RC03c — Direção de animação do Marretão (poses-chave) — AGUARDA APROVAÇÃO

Pedido do usuário (2026-12-03): a RC03b ainda é rígida (tronco, ombros, jeito de carregar a marreta). Em vez de mais
parâmetros, desenhar **poses-chave** (silhueta, peso, trajetória da ferramenta, espaçamento) e só depois o rig executa.
Nada mudou em dados/código. RC03b guardada em `data/rigs/marretao_rc03b.json`.

Fontes (mesmo boneco, mesmas proporções do `marretao.json`): `art/src/rc03/boneco_rig.py` (réplica do rig em Python),
`poses_marretao.py` (poses), `prancha_direcao.py` → `art/out/rc03/direcao_{pesado,rapido,loco}.png`, `animatic.py` →
`out/videos/rc03c_animatic{,_lento}.mp4`. Gerar: `RC03B_DIR=<quadros rc03b> RC03B_LOG=<log> python3 art/src/rc03/prancha_direcao.py pesado rapido loco`.

## Princípios
- **Silhueta:** ARMADA alta e vertical (peso atrás, peito arqueado, marreta em pé) × CONTATO baixo e diagonal (peso na
  frente, corpo dobrado, uma só linha pé de trás → cabeça da marreta). Têm de ser reconhecíveis só pela sombra.
- **Corpo lidera, ferramenta atrasa:** bacia → peito → ombros → braços; a marreta arrasta 1–2 q e chicoteia nos últimos 3 q.
- **Espaçamento:** preparo lento (smoothstep), descida acelerando (quadros cada vez mais afastados), parada seca no contato.
- **Marreta tem massa sem mola:** na corrida é contrapeso (corpo inclina para a frente), responde ao passo com 1–2 q de
  atraso; na freada os pés param e peito/marreta passam do ponto (q4) e assentam (q11).

## Tempos (alinhados ao `controller.json`; a RC03b usava 8 q no rápido, o jogo usa 3)
| Sequência | Poses (quadro) |
|---|---|
| Pesado | GUARDA 0 · ANTECIPA 6 · ARMADA 16 · ARRASTO 21 · **CONTATO 24** (+5 q hitstop) · CHÃO 33 · ASSENTA 42 · ALAVANCA 54 · GUARDA 66 |
| Rápido | GUARDA 0 · ENROLA 2 (quadril gira, marreta horizontal para trás) · **CONTATO 4** (passo curto) (+2 q) · REBOTE 9 · GUARDA 16 |
| Corrida | ARRANCA 0 · CONTATO 6 · BAIXA 8 · PASSAGEM 9 · IMPULSO 11 |
| Freada | PLANTA 0 · TRANCO 4 (passa do ponto) · ASSENTA 11 |
| Virada | OLHA 0 (cabeça primeiro) · VIRA 2 (corpo troca em 1 quadro) · EMPURRA 6 (marreta passa por cima até q8) |

## Sincronia do impacto (problema achado na RC03b)
RC03b: quadro 1086 a cabeça está acima do alvo, 1087 já dentro (pulou ~40 px); a estrela nasce no centro da cabeça e o
hitstop congela a marreta enterrada. **Proposta:** teste de acerto na FACE que bate (não no centro da ponta); o quadro de
contato é calculado para a face encostar na superfície; estrela nessa face; o hitstop congela essa imagem; o alvo só voa depois.

## O que o rig precisará (na implementação, só após aprovação)
Agachar mais (~13 px), passo da frente maior (~20 px), mãos altas na armada (canais `piv_x/piv_y`), rastro só da cabeça
da marreta, acerto pela face, tempos do rápido iguais ao jogo. Sem esqueleto novo, sem outros robôs, fora do combate.
