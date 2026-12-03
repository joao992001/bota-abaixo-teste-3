# RC04 · FASE 1 — marretada PESADA do Marretão, A × C (laboratório)

Experimento aprovado em 2026-12-03 ("Aprovo"). Só o Marretão, só o golpe pesado, só o laboratório. A **avaliação de
qualidade é do usuário** (rubrica em `.claude/skills/direcao-animacao/references/rubrica.md`).

- **A** = RC03b intocada (`data/rigs/marretao.json`). **C** = RC04 (`data/rigs/marretao_rc04.json`, só `golpes.pesado`
  muda). Os dois desenham o **mesmo robô do motor**, no mesmo quadro, contra o mesmo alvo (o boneco do jogo).
- Nada do combate mudou: `robot.gd`, `demolicao.gd`, `controller.json` e `modos.json` só são lidos.

## Relógio (medido no motor, 60 q/s)
Botão em N → `try_attack` em **N+24** (carga: presa em N+20, soltura acerta 3 quadros depois) → congelamento do motor
(11 quadros no crítico, 6 no normal) → controle volta em ~N+43 (acerto) / N+58 (erro). A e C leem `atk`, `atk_t`,
`atk_hit`, `hitstop` e `heavy_charge`; nenhum dos dois tem relógio próprio.

## Como C funciona
- **Pose por quadro no espaço visível** (`art/src/rc04/poses_pesado.py` → bloco `golpes.pesado`, modo `trilha`):
  preparo N+0…N+20 (guarda → intenção → sobe → ARMADA), chicote N+21–23 (c3, c2, c1, sem interpolação), contato N+24,
  acerto (rebote → assenta → guarda, 16 q) ou erro (passa → chão → cravada → alavanca → ergue → guarda, 36 q). Carga:
  armada → pose de carga com a carga do motor + tremor. Passos de pé com quadro marcado (abre a base no preparo, fecha na volta).
- **IK só de contato:** mãos nas pegas, pés no apoio e, no chicote/contato, a FACE no alvo: gira a marreta nas mãos
  (±30°); se não basta, o corpo acima dos pés recua/avança o mínimo (−30…+30 px); avanço > 6 px = passo do pé da frente
  no chicote. A correção entra 0 / 35 / 70 / 100 % em N+21…N+24 e sai até o "assenta".
- Borrão só da cabeça da marreta no chicote e no quadro do erro; o quadro do acerto fica nítido (congela com a estrela).
- Réplica Python do rig (`art/src/rc04/trilha.py`, folhas: `folha.py`): **igual ao motor em ≤ 0,013 px** (350 quadros, `RIG_J=1`).

## Medido (`--rig04=DIR`, telemetria por quadro)
| caso (alvo a partir do centro) | face → alvo no quadro do acerto, A | C | IK de C (giro, deslocamento) |
|---|---|---|---|
| parado, 58 px | 5,5 px | 0,00 | 3°, 0 |
| perto, 40 px | 23,5 px | 0,00 | 27°, −15 px |
| carregado, 58 px | 4,6 px | 0,00 | 3°, 0 |
| corrida, 48 px | 15,8 px | 0,00 | 28°, −7 px |
| virada, 102 px | 13,0 px | 0,00 | 3°, +21 px + passo |

Mão fora da pega 0,00 px (A e C) · pé deslizando 0,007 px · acertos no quadro do motor (N+24; carregado: 3 quadros após soltar)
· cancelamento pela esquiva: sai em 7 quadros, maior salto da face 10 px/q (A: 18) · velocidade da face no parado,
N+21→N+24: A 17 · 34 · 56 · 52 (freia no contato), C 4 · 33 · 41 · 52 (acelera até o contato) · erro de C: 40 · 75 · 44 · 0
(bate no chão) · custo do rig: média 0,18 ms, pico 0,9 ms (antes da otimização da busca do IK: 3,2 ms).

## Critérios de rejeição (contrato F0 §8)
Face fora do alvo: não · quadro ≠ motor: não · pé > 1 px: não · mão > 0,5 px: não · estalo ao cancelar: não medido
como estalo (saída de 7 q) · custo: dentro (pico < 2 ms; só existe no laboratório) · **C perde de A em 2 eixos: falta a
nota do usuário.**

## Entregas (`out/`; os vídeos são versionados)
`out/videos/rc04_AxC{,_lento}.mp4` (60 e 15 q/s, sem legendas) · `out/videos/rc04_AxC_depuracao{,_lento}.mp4` ·
`out/estudos/rc04/rc04_quadros_AxC.png` (9 quadros) · `rc04_curva_face.png` · `rc04_telemetria.csv` ·
`out/build/windows/Bota-Abaixo-RC04-Marretao.zip` (`RC04-Marretada-AxC.bat` = `-- --rig04`, controlável).

## Revisão independente (agente `revisor`, regras do `revisor-animacao`, só PNG + CSV, sem vídeo)
A/C: Intenção 3/3 · Apoio 2/3 · Corpo inteiro 2/3 · Inércia 2/3 (provisório) · Contato 2/3 · Legibilidade 2/3 ·
Recuperação 1/2 · Responsividade 2/2 · Continuidade 2/2 · Qualidade visual 2/3. C não perde de A em nenhum eixo.
Defeitos que ele aponta em C: (1) pausa N+16–N+20 (pose armada presa) e descida concentrada em 3 quadros ("mola");
(2) clarão do acerto cobre marreta e alvo; (3) N+44: robô ereto com a marreta vertical lê como novo preparo.
Responsividade 2 = o tempo do motor (24 quadros), que a animação não muda por contrato. Uma afirmação não confere
(rastro depois da esquiva na folha 7: não há). Próximo experimento mínimo sugerido: C2 = descida em 5–6 quadros sem a
pausa, N+24 igual.

## Limites e propostas separadas
- **Referência de corpo inteiro:** as placas de Muybridge (374–379) não baixaram (Wikimedia respondeu 429 várias vezes);
  as poses saíram do storyboard da F0 + princípios lidos (Cooper, Totten, Dead Cells). Nada baixado entra no repositório.
- **M2 (combate, não animação):** o acerto do motor alcança o alvo a 102 px do centro (virada); C só encosta com
  avanço de 21 px + passo. Alinhar a área de acerto ao alcance visível é decisão de combate (RC02).
- Não registrado como esqueleto-mestre; nenhum outro robô tocado.

Rodar: `RIG_LAYOUT=ac xvfb-run -a -s "-screen 0 1920x1080x24" godot --path game --rendering-driver opengl3 --fixed-fps 60
-- --rig04=DIR` (quadros + `telemetria.csv`; `ac_juntas` = depuração; `RIG_SEM_QUADROS=1` só telemetria) ·
controlável: `-- --rig04` (0 troca o alvo, 7 depuração, 2 lento) · curva: `python3 art/src/rc04/curva_face.py CSV PNG`.
