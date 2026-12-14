# Protocolo de combate — como chegar a uma luta fluida (PROPOSTA, 2026-12-13)

**Pedido do usuário (2026-12-13):** parar de "só desenhar" e criar um protocolo geral. Objetivo máximo: os jogadores
sentirem **prazer em trocar golpes leves e pesados** uns com os outros, com fluidez, golpes coreografados e várias
possibilidades de combinação — no nível de Brawlhalla / Stick Fight. A capivara (arte aprovada) é o piloto.

## 1. Diagnóstico: por que desenhar mais quadros não bastou
A fluidez de um jogo de luta vem de **três camadas, nesta ordem**. Nós pulamos direto para a 3ª.

| Camada | O que decide | Situação hoje |
|---|---|---|
| 1. **Sistema** (design) | quais golpes existem, quanto tempo cada fase dura, o que encadeia no quê, o que o atingido sente | 7 golpes já no `robot.gd` (sequência de 3, cima, baixo no ar, investida, pesada); tempos "iniciais, não homologados" (`controller.json`) |
| 2. **Coreografia** | poses-chave por tick, trajetória da marreta, onde está o hitbox em cada tick, reação do alvo | **não existe**: desenhei as poses direto, sem uma ficha por golpe |
| 3. **Acabamento** (desenho) | traço, borrão (smear), efeitos, som, tremor | o que fizemos até agora (vídeos a 24 quadros/s) |

Exemplo do problema: o golpe rápido tem preparo de 0,05 s = **1 quadro** no vídeo a 24/s. Não há desenho que dê
"antecipação" em 1 quadro. Isso é problema de camada 1 (o número) e de taxa de quadros, não de arte.

## 2. Unidade de trabalho: o tick de 60
Tudo é medido em **ticks de 1/60 s** (a física do jogo já roda a 60). É a mesma unidade de "frame data" dos jogos de
luta (Brawlhalla conta assim: preparo = ticks antes do hitbox ligar; recuperação = ticks depois em que não se age).
- **Golpes e reações:** 1 desenho por tick (60/s). É isso que dá a fluidez de Brawlhalla numa ação de 0,1 s.
- **Andar, correr, parado:** 30/s (1 desenho a cada 2 ticks) bastam.
- O jogo escolhe o desenho **pelo tick do golpe** (não por um relógio de animação): o quadro que aparece é sempre o do
  hitbox que está valendo. Assim a animação nunca atrasa o controle.

## 3. Camada 1 — o sistema de combate ("bíblia de combate", 1 documento curto)
Para cada golpe, uma linha numa tabela (vira dados em `data/controller.json`, nunca número no código):

| Campo | Significado |
|---|---|
| preparo / ativo / recuperação | ticks de cada fase |
| encadeia em | quais golpes podem começar durante a recuperação deste, e a partir de qual tick |
| cancela com | esquiva? pulo? (a partir de qual tick) |
| congelada (hitstop) | ticks parados no acerto, para os dois |
| atordoamento do alvo (hitstun) | ticks em que o atingido não age |
| arremesso | ângulo e força (cresce com o Amassômetro %) |
| papel | 1 frase: "abre combo", "anti-aéreo", "pune esquiva", "finaliza"... |

**Regra das combinações (vantagem):** se `atordoamento do alvo > recuperação + preparo do próximo`, o próximo golpe
entra garantido (combo verdadeiro); se for menor, o alvo pode esquivar no meio (sequência escapável). O design escolhe
de propósito onde cada caso acontece: combos curtos e garantidos, e sempre uma saída antes de virar "massacre"
(regra já aprovada no Derruba v2: nada de sequência em que o atingido perde toda a reação).

**Reações do atingido** (metade da graça da troca): leve (encolhe, 2 lados), médio (empurrado), arremessado (gira com
rastro), quica no chão/parede, recupera no ar. Cada golpe diz qual reação provoca.

**Choque de marretas (proposta):** dois golpes que se encontram no mesmo tick → os dois quicam para trás com faísca e
"clang", ninguém leva dano. É o momento mais gostoso de "trocar" golpes e ensina a ler o rival.

## 4. Camada 2 — coreografia ANTES de desenhar
### 4a. Ficha de coreografia (1 por golpe)
1. **Intenção** em 1 frase + papel no combate.
2. **Linha do tempo em ticks:** A antecipação · C contato/impacto · S segura (congelada) · F continuação · V volta à
   guarda. Marcar as poses-chave e os intervalos (com curva: sai rápido/chega devagar).
3. **Trajetória** da cabeça da marreta (arco desenhado) e **hitbox por tick** (retângulos).
4. **Deslocamento do corpo** por tick (o peso do golpe leva o corpo junto).
5. **Reação do alvo** que este golpe provoca.
6. **Efeitos, som e câmera** por tick (borrão, estrela, poeira, tremor, clarão).
7. **Miniaturas em boneco-palito** das poses-chave, geradas pelo mesmo esqueleto da capivara (rápidas de refazer).

### 4b. Cenas de troca (coreografia a dois)
6 a 8 cenas curtas que o sistema TEM de permitir e que têm de ser gostosas, por exemplo:
1. Troca de leves: A acerta, B esquiva para trás e devolve.
2. Pesado errado é punido (a marreta presa abre a guarda).
3. Combo curto: leve baixo → leve no ar de lado → pesado de lado (arremessa).
4. Anti-aéreo: B pula em cima, A responde com o golpe para cima.
5. Choque de marretas e recomeço.
6. Malabarismo: arremessado, perseguido no ar, recupera no ar e escapa.

Entrega: um **vídeo de bonecos-palito lutando** essas cenas nos tempos reais (animatic). Ajustar aqui custa minutos;
ajustar depois do desenho final custa dias.

## 5. Camada 2½ — testar no jogo com boneco simples (antes do desenho final)
- Os números da bíblia vão para o `controller.json`; o `robot.gd` usa os hitboxes por tick.
- A capivara entra no jogo só com as **poses-chave** (sem acabamento) — o "bloqueio" da animação.
- O **Laboratório** (já existe: bonecos, números ao vivo) ganha: câmera lenta, avanço tick a tick, hitbox visível,
  contador de combo e a frame data de cada golpe na tela.
- Você joga (2 pessoas + bot) e eu ajusto. **Critérios para aprovar a sensação:**
  - o golpe sai no tick em que o botão é apertado (resposta);
  - cada golpe é reconhecível em menos de 1 s pela silhueta;
  - os combos curtos entram; nenhuma sequência fica infinita; a esquiva sempre tem uma saída;
  - pesado que acerta recompensa; pesado que erra é punido;
  - dá vontade de jogar "só mais uma".

## 6. Camada 3 — animação final (só depois da sensação aprovada)
- Gerador da capivara (`art/src/personagens/`), 1 desenho por tick nos golpes, seguindo a ficha.
- Princípios de luta 2D (GDC 2014, Skullgirls — "animação fluida e forte dentro das restrições de quadros"): poses-chave
  fortes, antecipação mesmo curta, **borrão** no tick mais rápido, **passar do ponto e voltar** (overshoot) no impacto,
  segurar o quadro de impacto (congelada), continuação na recuperação, e **legibilidade antes de perfeição**.
- Saída: folha de sprites + JSON por golpe (tick → desenho, hitbox, eventos de efeito/som); a cor do jogador por
  máscara (1 folha serve para as 4 cores).

## 7. Camada 4 — replicar para os outros bichos
Mesmo esqueleto de frame data; cada bicho muda ferramenta, personalidade e alguns tempos (±), com a mesma ficha.

## 8. Ordem de trabalho proposta
| Etapa | Entrega | Quem aprova |
|---|---|---|
| C0 | Decisões abaixo + vídeos de referência medidos quadro a quadro (**feito 2026-12-13**: `analise_referencias_combate.md` + 2 pranchas em `analise_referencias/`) | você |
| C1 | Bíblia de combate: lista de golpes + tabela de ticks + reações + regras de encadeamento — **APROVADA 2026-12-13** → `biblia_combate.md` | você |
| C2 | Fichas de coreografia + vídeo de bonecos-palito nas cenas de troca — **APROVADA 2026-12-13** → `coreografia_c2.md` | você |
| C3 | No jogo: boneco greybox (o do animatic) + Laboratório de combate; você joga e calibramos — **entregue 2026-12-14** → `combate_c3.md` | você jogando |
| C4 | Animação final golpe a golpe, 1 desenho por tick, integrada | você jogando |
| C5 | Replicar para os outros bichos | você |

## 9. Decisões (você) — **RESOLVIDAS 2026-12-13: B (matriz) + choque SIM** → `biblia_combate.md` (C1)
1. **Conjunto de golpes:** A) manter os 7 de hoje e polir; **B) matriz estilo Brawlhalla** — direção (parado, lado,
   baixo, cima) × chão/ar × leve/pesado, ~12 golpes, em 2 fases (primeiro 6 leves + 2 pesados). *Recomendo B.*
   Atenção: a reformulação do Derruba v2 (2026-11-25) tinha descartado "combos complexos e golpes direcionais novos";
   escolher B muda essa decisão.
2. **Choque de marretas:** sim *(recomendo)* / não.
3. ~~Referência em vídeo~~ **resolvido:** vídeos enviados e medidos → `analise_referencias_combate.md`. Conclusões que
   entram na bíblia C1: golpe leve ~10–12 t que **segura** a pose esticada 3 t; efeito do golpe dura mais que o golpe
   (8–12 t); **silhueta de dano** em quem apanha; congelada baixa; arremesso que "boia" no topo; marcas de movimento;
   animação dos golpes a 60/s por interpolação de poses-chave do boneco paramétrico.

## 10. O que já existe e é aproveitado
Arte da capivara aprovada; gerador de quadros (`capivara.py`, `anima.py`); estudo de 9 golpes com 6 caras novas
(segura, brilho, satisfeito, preso, negado, tonto) e efeitos (brilho, rachadura, onda, faísca) em
`art/src/personagens/combate.py` e `art/out/personagens/capivara_golpes.png` — viram material da C2/C4.
**Física de referência:** Stick Fight usa bonecos de física (ragdoll movido por forças, herdado do Totally Accurate
Battle Simulator); não é o nosso caminho (perde controle fino e o desenho), mas ensina que o caos físico do
arremesso dá graça — o nosso arremesso pelo Amassômetro cumpre esse papel.

Fontes: [Brawlhalla — frame data (ludo.guide)](https://www.ludo.guide/guide/brawlhalla/frame-data-hitboxes) ·
[GDC 2014 — Fluid and Powerful Animation within Frame Restrictions](https://gdcvault.com/play/1020575/Animation-Bootcamp-Fluid-and-Powerful) ·
[80.lv — resumo da palestra](https://80.lv/articles/tips-on-making-fluid-and-powerful-animations) ·
[Landfall — física e animação (Game Developer)](https://gamedeveloper.com/design/how-landfall-games-finds-the-fun-in-physics-engines) ·
[Brawlhalla — direção de arte (MMOBomb)](https://mmobomb.com/interview-community-creativity-drive-brawlhallas-development)
