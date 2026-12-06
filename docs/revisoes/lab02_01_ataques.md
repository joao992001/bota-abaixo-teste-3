# LAB02.01 — coreografia, expressividade e impacto dos ataques do Marretão V2.0 (MA02)

**Data:** 2026-12-06 · **Branch experimental:** `claude/dv08-marretao-ma02` · só laboratório (nada mudou em dano, alcance,
hitbox, física, controles, tempos de combate ou regras; nenhum combo novo — os três leves usam a sequência que o motor já tem).

## Como ver
`Bota-Abaixo -- --lab01` → **B** troca para o banco LAB02 → **1–8**: AL01, AL02, AL03 isolados · sequência AL01→AL02→AL03 ·
AP01 · AP02 · leves × pesado · interrupções. **E** liga/desliga efeitos · **P** alterna AP01/AP02 no manual (**M**) ·
**L** lento · **ESPAÇO**/**.** pausa e quadro a quadro · **TAB** câmera. O alvo de treino não é robô (o motor não encadeia o
combo nele), então no laboratório a variação de cada leve é escolhida pela ação; no jogo vale o índice do combo do motor.

## O que foi feito (`game/player/rig/rig_ma02.gd`, poses em `art/src/ma02/monta_ma02.py`)
| Item | Como |
|---|---|
| Trilhas de poses-chave | cada golpe é uma trilha `[tempo, pose, curva]` no relógio do MOTOR (preparo → acerto → continuação → fim), curvas não lineares (acelera, explode, freia); corpo adianta 1–2 quadros, marreta no tempo exato, cabeça/antena/lenço com mola própria |
| AL01 varredura | marreta engatilhada atrás e baixa, tronco torcido → varre por baixo até a frente com o peso passando ao pé da frente → continua subindo, tronco passa do ponto |
| AL02 retorno | sai da marreta alta do AL01, sobe por cima do ombro e corta na diagonal; quadril recua enquanto o tronco dobra; cabeça olha o alvo e depois levanta |
| AL03 ascendente | comprime fundo → gancho para cima com as pernas esticando (calcanhares sobem) → pose final com a marreta no alto e rosto de vitória → cai amassando |
| AP01 | mergulho → marreta sobe pela frente → arco para trás (tensão) → descida explosiva → impacto → marreta cravada puxa o corpo (pé de trás sai do chão) → rebote → assenta |
| **AP02 (escolhido)** | preparo CIRCULAR: a marreta cai à frente, passa por baixo para trás, sobe atrás da cabeça (o corpo inteiro balança no calcanhar) e desce pela frente — volta de ~300° antes do impacto; mesmo ponto de carga e mesmo acerto do AP01 |
| Continuidade | cada golpe sai da pose em que o anterior terminou; depois do fim do golpe do motor uma cauda visual (0,22–0,3 s) leva até a guarda sem corte (cancelada por esquiva, pulo, golpe ou dano) |
| Efeitos | smear amostrado no ARCO REAL da trilha (faixa do quadro na cor da ferramenta + rastro claro), borda e linhas de velocidade em traço de giz, quadro de impacto (estouro chapado preso no congelamento do motor), estrela e faíscas, no pesado: onda de choque, cascalho, poeira e tremor de câmera (só no laboratório); leve = pequeno e branco, pesado = grande, amarelo, com contorno |

## Testes
- `--autotest --so=ma02` 13/13 (face da marreta no alvo no quadro do acerto: erro 0,00 px).
- Custo do rig no teste: 0,41 ms/quadro; no laboratório com golpes sem parar: ~0,49 ms (limite do protocolo 0,5 ms).

## Entregas (`out/videos/`, fora do git)
`lab02_ataques.mp4` (perto, com efeitos) · `lab02_ataques_sem_efeitos.mp4` (perto, só o corpo) · `lab02_1x.mp4` (escala
real) · as três em `_lento` (0,25×). Sequência nos vídeos: AL01, AL02, AL03 isolados → sequência → AP01 → AP02 → leves × pesado
→ interrupções. Pranchas (`art/out/ma02/`): `lab02_leves` (AL01/AL02/AL03 lado a lado), `lab02_sequencia`, `lab02_pesado_ap01`,
`lab02_pesado_ap02`, `lab02_leve_x_pesado_sem_efeitos`, `lab02_interrupcoes`.

## Limitações
- Os leves têm só 3 quadros de preparo no motor: a antecipação é curta por regra; o smear carrega a passagem.
- No jogo o combo só avança quando o golpe acerta um robô (regra atual); sem acerto, todo leve é AL01.
- Não testado com controle à mão.
