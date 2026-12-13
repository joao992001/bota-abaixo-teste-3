# Estratégia — personagem e animação (2026-12-13) · método D em andamento (E1 entregue)

## 0. Pedido do usuário (2026-12-13, retomada depois da pausa)
O estilo visual (papel e giz, cenário) agrada. O que incomoda é a **movimentação dos bonecos**: sem fluidez, e o jogo
depende disso (luta entre os bonecos). Quer o personagem e a animação **o mais perto possível do Ultimate Chicken
Horse** (UCH), com combate (o UCH não tem). Aceita trocar robô por outro tema (ex.: bichos) **se facilitar** — mas não
é a primeira opção. Quer a metodologia e as ferramentas mais eficientes, **o mais grátis possível**. Antes de voltar
ao resto do jogo, fechar este método.

## 1. Diagnóstico (rodei o jogo e capturei: `estrategia_personagem/1_diagnostico.png`)
1. **Proporção** oposta à do UCH: cabeça pequena (≈ 20–30% da altura), tronco-caixa, pernas de palito.
2. **Membros = tubos retos** (não dobram em curva); mãos = bolinhas; a ferramenta cobre o corpo.
3. **Animação programada, não animada:** 13 poses digitadas como números em `art/src/robos/elenco.py` e misturadas
   por molas em `game/player/robot_visual.gd` (1418 linhas). Tudo vira "deslizar entre 2 poses": sem quadros de
   passagem, sem arcos, sem sobreposição (orelha/antena atrasando), sem quadros esticados nos golpes.
4. **Peças rígidas** (só giram e escalam): o corpo não amassa nem estica de verdade.
5. **Iteração lenta:** ajustar uma pose = número → gerar → importar → rodar → capturar.

**Fica:** papel e giz, cores, cenário, regras do combate (`data/controller.json`) e a interface controle → visual
(`robot.gd` só chama `vis.land/attack/dodge/launch/hurt/look/expression…`) — dá para trocar o visual inteiro sem
mexer no controle. **Conclusão: o problema não é o tema nem o estilo; é a construção do boneco e o método de animar.**

## 2. O que o UCH faz (pesquisado)
Unity + animação **desenhada quadro a quadro no TVPaint**, empacotada em sprite sheets com TexturePacker (entrevista
"Road to the IGF", Gamasutra/Game Developer). **Não é esqueleto.** Por isso parece desenho animado. Personagens:
cabeça ≈ metade do corpo, olhos enormes, corpo de feijão, membros curtos e moles, partes que balançam.

## 3. Caminhos avaliados
| Caminho | Custo | Resultado | Quem faz |
|---|---|---|---|
| A. Quadro a quadro à mão (igual UCH) — Krita / Pencil2D / OpenToonz | grátis | o melhor, se bem desenhado | **alguém que desenhe** (Claude não desenha à mão); ~500–800 desenhos p/ 5 personagens |
| B. Esqueleto no Godot (Skeleton2D + Polygon2D + AnimationPlayer) | grátis | bom, mas cara de **marionete de recorte** | Claude; você pode mexer no editor |
| C. Spine | US$ 69–99 | idem B, mais confortável | Claude/você; pago — **não agora** |
| **D. Boneco de curvas desenhado por código, quadro a quadro (RECOMENDADO)** | grátis | look de desenho quadro a quadro, no nosso papel e giz | Claude |

## 4. Recomendação: caminho D
**Ideia:** juntar o que dá o look do UCH (cada quadro é um desenho novo) com o que o Claude faz bem (código).
- **Boneco paramétrico em Python** (`art/src/personagens/`, novo): esqueleto simples + "pele" redesenhada a cada
  quadro. Braços e pernas = **tubos em curva** (dobram como mangueira, afinam na ponta); corpo que **amassa e estica
  mantendo o volume**; cabeça grande com rosto trocável (pálpebras, várias bocas); ferramenta nas 2 mãos; partes
  que balançam (antena/orelha/rabo) com **atraso simulado** na hora de gerar (sobreposição automática).
- **Animação por quadros-chave com tempo e curva** (arquivo por animação): chave → passagem → chave, aceleração
  (ease), passar do ponto e voltar (overshoot), **quadros esticados (smear)** nos golpes, antecipação no pulo.
- **Ritmo:** gerar a 24 quadros/s; testar "em dois" (12 desenhos/s, ar de desenho à mão) e o giz "fervendo" (muda a
  semente da textura a cada 2 quadros). Escolher vendo.
- **Os tempos vêm do `controller.json`** (o controle manda, a animação obedece): preparo do pesado 0,40 s = 10 quadros
  a 24/s; o impacto continua no fim do preparo (regra de ouro do manual).
- **Saída:** sprite sheet + JSON por quadro (mão da frente/trás, ponta da ferramenta, ponto do acessório, eventos de
  passo e impacto) → Godot toca (AnimatedSprite2D/AnimationPlayer) com **cortes imediatos** ao apertar botão
  (responsividade primeiro). Por cima, por código, só: virar, inclinar pela velocidade, squash no pouso, clarão.
- **Cor do jogador:** testar máscara + shader de paleta (1 render serve às 4 cores); se o giz perder beleza, 4 renders.
- **Troca segura:** visual novo com a MESMA interface do `robot_visual.gd`; chave no Laboratório para alternar
  antigo × novo até o novo cobrir tudo.

**Como o Claude "vê" movimento:** não assiste GIF; revisa por **folha de cebola** (quadros sobrepostos), **trilha de
arcos** (caminho da mão/cabeça/ferramenta) e gráfico de espaçamento. **Quem aprova a fluidez é o usuário**, jogando
ou vendo o vídeo.

**Riscos (honesto):** a qualidade depende do desenho vetorial do Claude (o papel e giz ajuda a esconder
imperfeição); muitos quadros pesam na memória (cabe com 4 jogadores, mas medir); refazer engenhocas/armaduras/dano/skins
no sistema novo é trabalho grande — por isso só depois da fatia vertical aprovada.

## 5. Método (ordem; cada etapa termina com algo para o usuário aprovar)
| Etapa | O quê | Pronto quando |
|---|---|---|
| E0 Referência medida | usuário manda 5–8 clipes curtos (UCH: correr, pular, cair, pousar, virar, comemorar; + 2–3 golpes de um jogo de luta que goste). Claude extrai quadros (ffmpeg) e monta a **ficha de movimento**: quadros por ciclo, quanto amassa, desenhos/s, arcos. Copia ritmo e estilo, nunca personagem | ficha com números + folhas de cebola |
| E1 Redesenho para animar | prancha: proporção UCH, silhueta a 80 px, poses-chave; 1 personagem primeiro (+ teste de tema, §7) | usuário aprova a prancha |
| E2 Fatia vertical | 1 personagem × parado, corrida, virada/derrapagem, pulo (impulso/subida/topo/queda), pouso, golpe rápido, pesado (preparo/impacto/recuperação/erro), esquiva — no jogo, lado a lado com o antigo | usuário joga e aprova; vídeo entregue |
| E3 Reações | apanhar, arremessado, recuperação no ar, pulo duplo, parede, pendurado, KO, comemoração | idem |
| E4 Elenco e extras | outros personagens; engenhocas, armaduras, dano, skins no sistema novo; remove o antigo | bateria de testes completa ok |
| E5 Sensação (física) | Laboratório com a ficha de referência: aceleração, pulo, controle no ar | usuário aprova jogando |
| E6 Registro | reescrever `docs/manuais/personagem.md` e a skill `personagens-e-acessorios` com o método novo | — |

## 6. Ferramentas (tudo grátis)
| Ferramenta | Para quê |
|---|---|
| Python + cairosvg + Pillow (já usamos) | desenhar e gerar os quadros |
| ffmpeg (já instalado) | quadros dos vídeos de referência; GIF/MP4 para aprovar |
| Godot 4.7 (AnimatedSprite2D, AnimationPlayer) | tocar; o usuário pode abrir o editor e ver cada animação |
| Krita / Pencil2D / papel e celular | opcional: o usuário rabisca uma pose (palitinho serve) e o Claude passa a limpo |
| Inkscape / Affinity (grátis desde 2025) | opcional: abrir e ajustar as peças SVG |
| **Não usar agora** | Spine (pago, look de marionete); MCP da Godot (só serve rodando o Claude no PC com o editor aberto; na nuvem a Godot já roda direto); skills de sprite da internet (quase todas usam IA geradora de imagem, desligada no projeto, ou pixel art) |

## 7. Tema: robô × bicho
O tema não é a causa; os dois funcionam no caminho D. Teste barato para decidir vendo: **prancha com o mesmo
personagem (Marretão) nas duas versões + uma corrida animada de cada.**
- **A. Robô redesenhado** (cabeça grande — capacete/visor com olhões —, corpo de feijão, braços-mangueira). Mantém
  KO com parafusos, amassados, "robôs de demolição". Menos retrabalho.
- **B. Bichos operários** (sugestão: fauna brasileira, sem repetir bichos do UCH — ele tem galinha, cavalo, ovelha,
  guaxinim, macaco, elefante, hipopótamo, panda, raposa, esquilo, coelho, camaleão, cobra; por isso nada de macaco-prego
  nem quati): tatu baixinho na britadeira (esquiva = rola em bola), capivara parruda na marreta, ariranha mecânica na
  chave, tamanduá na pá, lobo-guará pernalta na picareta. Orelha e rabo dão balanço "de graça" e rostos mais expressivos; custa trocar
  textos e efeitos ("robô", amassados, parafusos).
- **Opinião do Claude (revista em 2026-12-13, a pedido do usuário): BICHOS.** Como os personagens serão redesenhados do
  zero de qualquer jeito, o "menos retrabalho" do robô quase some (sobra trocar textos, KO de parafusos, amassados e
  vozes; código e regras não mudam). E o que o usuário quer — look do UCH e fluidez — vem mais fácil com bicho
  (orelha, rabo e pelo balançando; rostos mais expressivos; silhuetas diferentes de nascença). Risco: bicho é mais difícil
  de desenhar com carisma por código que robô; se a prancha não convencer, volta para robô sem perder o método.

## 8. Decisões que esperam o usuário
1. Método: **D (Claude desenha por código, quadro a quadro)** × A (alguém desenha à mão) × B (esqueleto no Godot).
2. Tema: **prancha A/B para decidir vendo** × manter robô direto × ir de bicho direto.
3. Referência: o usuário consegue mandar os clipes da E0? (sem eles, o Claude usa os princípios clássicos de animação
   e o usuário aprova pelo vídeo).
4. Os 7 pontos da avaliação da interface (2026-11-26) ficam **em espera** até a fatia vertical (E2).

## 9. Andamento
- **2026-12-13 — decisão do usuário:** fazer **UM personagem perfeito** antes dos outros e só então replicar. Começar
  pela **capivara** (tema bichos; a prancha confirma).
- **E1 entregue (aguarda aprovação):** prancha `art/out/personagens/capivara_prancha.png` (gerador
  `art/src/personagens/capivara.py`: boneco de curvas, 10 poses, 7 rostos, 4 cores, tamanho 1x) e **prévia do
  movimento** `art/out/personagens/capivara_previa.mp4` (`art/src/personagens/anima.py`: corrida em 12 quadros com
  braço balançando + marretada pesada nos tempos do `controller.json` — impacto 10 quadros = 0,40 s depois do botão,
  arco contínuo por cima, rastro, capacete e orelhas atrasados). Tiras de revisão: `tira_corrida.png`, `tira_pesado.png`.
- **Os outros movimentos (pedido do usuário, 2026-12-13):** vídeo `art/out/personagens/capivara_movimentos.mp4`
  (18 s, 9 clipes com título): parado (respira, pisca, orelha), corrida, virada (derrapa + poeira), pulo + pulo duplo
  (cambalhota), golpe rápido ×3 (jab, gancho, por cima), marretada pesada, esquiva no chão (desliza de barriga), esquiva
  no ar (mergulho que congela a queda) e apanha + arremessado (clarão, rodopia sem controle, se endireita, pousa).
  Pulo, esquiva e arremesso usam a MESMA física do `robot.gd` (sustain, gravidade, 82% no duplo, velocidades do
  `controller.json`). Tiras de revisão em `art/out/personagens/tiras/` (não versionadas; `python3 art/src/personagens/anima.py`).
- **APROVADA (usuário, 2026-12-13):** "é essa a direção" → agora é refinar arte e movimento até ficar perfeito.
- **Refino 1 (2026-12-13):** antes × depois em `art/out/personagens/capivara_refino_arte.png`. ARTE: cabeça de capivara
  (bloco comprido, focinho alto e rombudo +3 px, nariz chato com narina, filtro + dentões), olho normal aberto (pálpebra
  reta lia como bravo), esforço com pálpebra inclinada, orelha saindo por baixo da aba, marreta de ferro chanfrada com
  faces escuras e fita no cabo (lia como vassoura), colete aberto na frente, pés com dedos, volume de papel (`vol()`:
  sombra chapada de um lado; `cast()`: sombra do braço/cabeça/perna no corpo). MOVIMENTO: corrida com braço livre mais
  amplo e marreta/cabeça atrasadas 1 quadro (sobreposição); queda com braço equilibrando e marreta para trás; pouso
  amassa → estica → assenta; impacto pesado com tremor de tela 5 quadros + poeira/pedras/estrela evoluindo; golpe
  rápido com tremor pequeno; parado olha para o jogador. `python3 art/src/personagens/anima.py pulo,pesado` gera só
  alguns clipes.
- **Combate (2026-12-13):** pedido de golpes mais variados e "performáticos" → estudo de 9 golpes (`combate.py`,
  `capivara_golpes.png`, 6 caras e 6 efeitos novos). O usuário pediu para parar e definir um protocolo antes de
  desenhar mais → `docs/revisoes/protocolo_combate.md` (manda sobre esta estratégia no que for combate).
- **Decidir (usuário):** nome? capacete + colete na cor do jogador? correr com a marreta numa mão só?
  nome? E os clipes de referência do UCH (E0), se puder.
- **Anotado para a E2:** o braço que balança na corrida ainda é curto; a mão de trás passa 1,7 px do cabo num quadro
  (aviso do gerador); o "olho tranquilo" (pálpebra) pode ler como bravo — revisar com o usuário.
