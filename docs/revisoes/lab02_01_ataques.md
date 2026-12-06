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

## LAB02.02 — ajuste fino (2026-12-06, aprovado o LAB02.01)
- **Continuidade:** depois do leve a cauda SEGURA a pose final 0,13 s (AL03 0,06; pesado 0,05) antes de voltar à guarda; os
  fins foram aproximados do preparo seguinte (AL01 termina com a marreta alta = preparo do corte do AL02; AL02 termina baixa
  e comprimida = preparo do gancho do AL03). Correndo, não segura.
- **Pesados:** AP02 com mais corpo (giro 7/−8/−14, cabeça atrasada: olha o alvo → procura a marreta → é jogada, pernas
  afundam embaixo e sobem no calcanhar). Peso: a marreta fica cravada mais tempo, tronco passa mais do ponto, pé de trás
  sobe mais, rebote para trás com a cabeça chicoteando. AP01 preservado (P alterna).
- **Sincronia / tipos de acerto** (decididos no quadro do acerto do motor, nada da mecânica mudou): ALVO (motor acertou robô/
  peça, ou o alvo de treino pelo MESMO critério do laboratório) = achata, estouro, estrela, faíscas, tremor forte, alvo
  congela o mesmo tempo do hitstop (5/2 quadros); CHÃO (pesado sem alvo) = estouro rasteiro, rachadura, onda, cascalho,
  poeira, tremor médio; VAZIO = sem estouro nem tremor, só sopro de ar e o corpo passa do ponto (rosto de susto).
  O alvo de treino foi trazido para a borda bater no ponto de contato da face (antes ficava ~30 px além).
- **Giz de cera:** traço com meio torto + 2º passe falhado; contorno do estouro com 2º passe torto e hachura no pesado;
  borda do smear em 3 chamadas (mais barato que antes).
- **Livre:** `-- --lab01` → **B** até o banco "livre" → **1** (roteiro improvisado por sorteio com semente fixa, pelo caminho do
  manual) ou **M** para jogar à mão. TAB tem câmera nova "meio" (2,5×). Ação **b09** = mesmo golpe no alvo / vazio / chão.
- Testes `--so=ma02` 13/13 (erro de contato 0,00 px); custo no teste 0,45 ms; no laboratório com golpes sem parar 0,50–0,54 ms
  (no limite do protocolo; efeitos de impacto somam).
- Vídeos: `out/videos/lab02_02_coreografia.mp4` (+`_lento`) = sequência, tipos de acerto, AP02, AP01 (perto);
  `lab02_02_livre.mp4` (25 s, câmera meio). Pranchas `art/out/ma02/lab02_02_*.jpg`.
- Limitação: a demonstração "livre" é entrada improvisada por sorteio, não uma pessoa jogando (não há controle aqui).

## LAB02.03 — pernas (2026-12-06)
Vídeo de referência `83278.mp4` não estava no contêiner; diagnóstico feito nos quadros gravados. Causas achadas no rig:
perna podia esticar até 2× (pé subia junto quando não alcançava); o `giro` girava o corpo INTEIRO (o pé de apoio saía do
chão); sinal do ângulo da bota invertido em AL03, pesado (continuação), esquiva e pulo (ponta para cima onde era para ser
calcanhar); joelho de trás dobrava para trás e para cima com o pé atrás; no pesado os pés deslizavam junto com o corpo.
Correções (`rig_ma02.gd` + sinais em `monta_ma02.py`, coreografias e efeitos intactos): comprimento máx. por direção (1,4×
de lado, até 1,65× na vertical; 1,75× só no empurrão do pulo) e no chão o pé fica no piso; alvo de cada pé limitado ao
alcance (o pé dá passo para onde alcança); joelho de trás dobra para a frente fora da vertical, curva some quando estica;
bota gira na ponta (calcanhar sobe) ou no calcanhar; pé travado no mundo também no pesado, erguido só quando a pose pede;
`giro` só da pelve para cima. Teste `--so=ma02` 13/13, custo 0,43 ms. Vídeo `out/videos/lab02_03_pernas.mp4` (antes × depois,
normal + lento). Nova ação `b10` (virado para a esquerda).

## LAB02.04 — redesenho anatômico das pernas (2026-12-06)
Referência: imagem 83296.png do usuário (pernas em tubo grosso arqueadas "( )", botas grandes). Sem arte nova: a textura
CA01-05 foi reaproveitada mais grossa (largura 1,75× a do pacote), com 3,5 dos 7 gomos por perna (gomos maiores,
proporcionais) e sobreposição de 1,5 px no quadril e 2 px dentro da bota. Perna em repouso 15 px; de lado no máximo 1,25×.
Arco para FORA nas duas pernas (some quando a perna estica, limitado a ±0,55); largura mantida na deformação (0,92–1,05).
Perna de longe 7% mais fina e mais escura (profundidade). Pelve com piso mínimo (quadril ≥ 7,5 px acima do tornozelo, piso
macio) para a perna nunca virar mola achatada; perna apoiada nunca passa de ~58° da vertical e o alvo dos pés (também do pé
erguido) é limitado a esse cone → a perna de trás fica sob o corpo empurrando, não deitada. Pesado AP02: pé de trás ergue
menos ([-8,-3]). Animações, relógio, física e hitbox intactos. `--so=ma02` 13/13, custo 0,50 ms.
Vídeo: `out/videos/lab02_04_pernas.mp4` (anterior × novo; perto, escala real 1× e ¼).
