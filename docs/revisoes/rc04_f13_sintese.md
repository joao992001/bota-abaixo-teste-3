# RC04 · Fase 1.3 / P04 — síntese revisada e limites do rig (Marretão)

Pedido do usuário (2026-12-04): P03 como base artística, com soluções pontuais da P01 e da P02. Fazer um impacto novo
(I01/I02/I03) e estudos de viseira, pés e volta. Rodar três microtestes de laboratório (T01–T03) e documentar os limites
estruturais **sem escondê-los**. Tudo foi feito na réplica Python do rig (`art/src/rc04/trilha.py`, igual à Godot ≤ 1 px,
prova na F1.2). **Nada entrou no jogo.** A, C, C2, P01, P02 e P03 continuam intactos. Não há C3 funcional nem esqueleto-mestre
novo, e combate, hitbox, controle e o contrato N+24 não mudaram.

## Como ver (pranchas limpas primeiro)
| Prancha / vídeo | O que mostra |
|---|---|
| `art/out/rc04/f13/p04_sintese.png` | **P04**, 10 momentos, sem sobreposição técnica |
| `art/out/rc04/f13/comparativa_C2_P03_P04.png` | C2 × P03 × P04, mesmos momentos e enquadramento |
| `art/out/rc04/f13/p04_variante_apoios.png` | P04 na variante "apoios" (sem passo no 5–6) |
| `art/out/rc04/f13/p04_silhuetas.png` | silhuetas a 1x (P03 × P04) |
| `art/out/rc04/f13/impacto_variantes.png` · `impacto_silhuetas.png` | P03·8 × I01 × I02 × I03 (B+) |
| `art/out/rc04/f13/estrutura_I03.png` | as duas faces (−17,5° e −7,5°) nas 4 geometrias |
| `art/out/rc04/f13/viseira4.png` · `pes5.png` | estudo da viseira (momento 4) e dos pés (momentos 4–7) |
| `out/videos/rc04_f13_T01.mp4` / `T02` / `T03` | microtestes a 60 q/s (3 voltas + 0,5 s parado); `_lento` = 15 q/s |
| **Técnicas (separadas):** `impacto_tecnica.png`, `estrutura_I03_tecnica.png`, `fronteira_face_maos.png`, `tecnica_P04.png`, `volta_alvo_parado.png`, `volta_x_antecipacao.png`, `T0x_quadros.png`, `out/videos/rc04_f13_T0x_tecnico.mp4` | esqueleto, alcance, centro de massa, rastro da face, números |

Telemetria por quadro: `art/out/rc04/f13/T0x_telemetria.csv`. Os quadros soltos dos vídeos ficam em `out/rc04_f13/quadros/` (não versionados).

## 1. Impacto: I01, I02, I03
**Método.** Fiz uma busca semeada no rig real: 8 sementes × 6000 amostras por (geometria, ângulo da face). As 11 variáveis
são: altura e avanço da bacia, tronco, lombar, posição da marreta, ângulo da face, ombro, calcanhar e os dois pés.
- **Filtros de legibilidade (corte, não nota):** olhar ≤ 25°, equilíbrio ≥ 4 px, bacia ≥ −39, cabo a ≥ 6 px da cabeça e viseira ≥ 85 %.
- **O alvo não se move:** caixa x 49..75, y −70..0, com o topo do saco na altura da cabeça do robô.
- Fonte: `art/src/rc04/f13/variantes.py`, resultados em `variantes.json`.
- O mapa de viabilidade completo está em `impacto.py` (contagens em `impacto_contagem.json`) e a fronteira em `fronteira.py` (`fronteira.json`).

| | P03·8 (F1.2) | **I01** (G0, −17,5°) | I02 (G0, −7,5°) | I03 (B+, −7,5°) |
|---|---|---|---|---|
| ângulo da face no acerto | −24,5° | −17,5° | −7,5° | −7,5° |
| canto que chega antes da face | 7,0 px | 5,1 px | 2,2 px | 2,2 px |
| braços (trás/frente, 1 = esticado) | — | 0,99 / 0,99 | 0,80 / 1,00 | 0,99 / 0,88 |
| altura das mãos | — | −67,7 | −75,4 (no topo da cabeça) | −75,4 |
| bacia (agachamento) | — | −28 | −33 | −28 |
| margem do centro de massa | — | 10,4 px | 17,2 px | 15,1 px |
| viseira visível | — | 97 % | 91 % | 94 % |
| poses viáveis na busca | — | 1021 | 384 | 1585 |

**Escolha para a P04: I01.** É juízo artístico, não superioridade medida. A linha de ação fica diagonal e contínua, do pé de
trás até a cabeça da marreta, com os dois braços esticados. A cabeça do robô fica livre, e o canto que chega antes da face cai
de 7,0 para 5,1 px. A I02 é a alternativa frontal (canto 2,2 px), mas só existe com as mãos no topo da cabeça: a cabeça
fica espremida entre os braços e o cabo (ver `impacto_variantes.png`). Não forcei a face plana (0°) porque isso pede mãos
acima da cabeça, o que é artificial nesta geometria.

## 2. Limite estrutural do impacto (fundamental)
`fronteira_face_maos.png` mostra, para cada ângulo da face, até quanto as mãos conseguem descer abaixo do topo da cabeça
mantendo uma pose legível.
- **G0 (geometria oficial):** −17,5° → 15 px · −15° → 13 · −12,5° → 4 · −10° → 4 · −7,5° → 3 · −5° → 3 · 0° → 2.
- **Há um degrau entre −15° e −12,5° nas quatro geometrias.**
- **Causa geométrica:** o topo do alvo está na altura da cabeça. A face plana pede o cabo em y ≈ −81, cerca de 25 px acima
  do ombro, e isso é exatamente o alcance do braço (13 + 13). Quanto mais plana a face, mais as mãos sobem até o topo da cabeça.
- **Custo do agachamento:** cada 2 px de agachamento custam cerca de 2,5° de face. Com a inclinação da P03 (tronco 50), a face
  não passa de −24,5°, que é o motivo da P03·8 ficar inclinada.
- **Isto não é falha de pose:** é a relação alvo-cabeça-braço-cabo. Só muda com outra altura de alvo (decisão de jogo, não
  minha) ou com outra proporção (I03, abaixo).

## 3. I03 — mudanças estruturais, um parâmetro por vez (só em cópia)
Fiz a mesma busca, com o mesmo alvo, e G0 como controle. `lab13.py` troca a geometria só dentro do laboratório (gerenciador `geometria()`).

| Variante | Mudança | Ganho medido | Custo |
|---|---|---|---|
| **B+** | braços +15 % (13+13 → 15+15) | +2,5° de face no degrau (11 px de mãos a −12,5°); 4× mais poses viáveis a −7,5° (1585 × 384); I02 sem agachar (bacia −28 × −33) | muda a proporção do Marretão (braço longo de gorila); identidade |
| C− | cabo −15 % (60 → 51) | nenhum ganho de face | ferramenta menor (perde o peso visual da marreta); poucas poses: 33 a −7,5°, 1 a −5° |
| P+ | pegas 10 px mais perto da cabeça | nenhum ganho de face | 20 poses a −7,5° e **nenhuma** a −5° |

**Conclusão:** nenhuma mudança estrutural se mostrou necessária para a P04. A geometria oficial fica com I01 e com a I02 apertada.
A B+ amplia o espaço de poses, mas o ganho de face é pequeno (2,5°) e o custo cai na identidade. Recomendo **não** mudar a
estrutura por causa do impacto. As pranchas estão em `estrutura_I03.png` e `estrutura_I03_tecnica.png`.

## 4. P04 — o que veio de onde (momento a momento)
Os números abaixo são da variante **passo**, que é a P04 principal. A variante "apoios" mantém os dois pés no chão do 5 ao 7.

| # | Quadro | Origem | O que mudou | Tipo de equilíbrio |
|---|---|---|---|---|
| 1 | N+0 | P03 | — | estático (margem 9,5 px) |
| 2 | N+3 | P03 | — | estático (13,5) |
| 3 | N+10 | P03 | — | estático (17,2) |
| 4 | N+16 | P03 | mãos para trás da cabeça; a viseira vai de 0 % a **91 %** | estático (18,4) |
| 5 | N+20 | P03 | pé da frente sai do chão (calcanhar, ponta para cima), mãos −14 px | **passagem**: só o pé de trás, margem −0,2 |
| 6 | N+22 | P03 (corpo) | marreta **atrasada** de −64° para −75° (45 % do caminho) | transferência (6,5) |
| 7 | N+23 | refeito | corpo a 75 % entre 6 e 8, marreta a −55° | transferência (17,6) |
| 8 | N+24 | **I01** | pés da P03 | transferência (11,6) |
| 9 | +3 | P01 + P03 | a face fica no alvo a −17° (assenta 0,5°); corpo continua +4 px à frente, tronco +6°, cabeça +6° | transferência (8,4) |
| 10 | +8 | P03 | volta baixa mais perto da guarda: marreta de cabeça para baixo à frente, pé de trás avança −17 → −9 | estático (22,1) |

- **Por que atrasar a marreta no 6:** com a P03 o 6 já ia a −64°, e a face desacelerava antes do acerto (30 → 22 px/quadro).
  Atrasando o 6 e refazendo o 7, a face acelera até o contato: 14 → 22 → 30 → 39 px/quadro. Os saltos de cotovelo caíram de
  62° para 38°, 35° e 31°.
- **Equilíbrio (pedido da direção):** o centro de massa sai da base no quadro 5 (passagem do passo, −0,2 px) e em N+17..N+21.
  Isso é intencional e o tipo está marcado em cada momento. Nos estáticos, o centro de massa fica dentro da base com folga.
- **Viseira no momento 6: 16 %.** É um quadro de passagem com o braço cruzando o rosto no meio do arco. Não troquei a ordem
  de desenho (ver §5). Fica registrado.

## 5. Viseira (momento 4) — `viseira4.png`
| Solução | Viseira | Leitura |
|---|---|---|
| P03 original | 0 % | o braço da frente cobre o rosto |
| trocar a ordem de desenho (cabeça na frente do braço) | 100 % | **artificial**: o braço some atrás da cabeça e a viseira aparece "através" da mecânica |
| **P04: mãos para trás da cabeça** | 91 % | natural: a marreta fica mais armada e o rosto aparece por baixo do braço |

Fiquei com a mudança de pose e descartei a troca de ordem de desenho.

## 6. Pés — `pes5.png` + especificação para a trilha
- **"P04 passo":** o pé da frente sai do chão no 5 (calcanhar, ponta −12°, 5 px de altura) e pisa à frente no 6 (x 19). Mais
  dinâmico; o quadro de passagem é real (só o pé de trás no chão, N+17..N+21).
- **"P04 apoios":** os dois pés ficam plantados. É mais estável (margem ≥ 1 px), porém mais parado.
- **Volta (T03):** primeiro avança o pé de trás (−17 → −9, de +3 a +8, com o peso no pé da frente). Depois ajusta o da frente (19 → 9, de +11 a +15).
  - Na primeira tentativa o pé da frente subia com o centro de massa 26 px à frente, o que é impossível; corrigi a ordem.
  - Deslize de pé no chão: **0 px** em todos os quadros da P04.
- **Especificação para estender a trilha (necessária para levar a P04 ao motor):**
  - Hoje a trilha (`trilha.py` / rig Godot) só tem **x** dos pés, com altura automática 2,5·sen e rolagem 0. A P04 precisa, por
    chave e por pé:
    - `alt` (altura do pé);
    - `rol` (positivo = calcanhar sobe, pivô na ponta; negativo = ponta sobe, pivô no calcanhar);
    - `contato` (bool: o pé sustenta peso).
  - **Regras:**
    - um pé com `contato=true` não pode deslizar em x entre duas chaves;
    - o passo é uma janela [início, fim] com saída pela ponta (`rol` > 0) e chegada pelo calcanhar (`rol` < 0 → 0);
    - a base de apoio do centro de massa usa só os pés com `contato`.
  - Nos microtestes isso é emulado por chaves por pé com arco automático (altura 4, ponta −10·sen). É réplica; não há código no jogo.

## 7. Microtestes (laboratório, fragmentos isolados)
Relógio do motor: contato em N+24, 11 quadros congelados, guarda em +16 (= N+51). As propostas foram comparadas com a mesma
câmera, escala, alvo e quadros.

**T01 — momentos 6–8, contato em N+24** (velocidade da face, px/quadro, do N+21 ao N+24):
| | N+21 | N+22 | N+23 | N+24 | cotovelo máx. | apoio |
|---|---|---|---|---|---|---|
| C2 | 13,9 | 22,8 | 32,5 | 46,1 | 72,9° | dois pés |
| P03 | 15,9 | 24,5 | 30,3 | **22,1** (desacelera) | 39,6° | passagem 2 q |
| **P04** | 14,1 | 22,0 | 30,4 | 39,1 | 37,8° | passagem 2 q |

**T02 — antecipação → transferência → impacto** (N+14..N+35):
- As duas variantes da P04 têm aceleração igual (diferença ≤ 0,3 px/quadro).
- **passo:** 5 quadros de passagem só no pé de trás, margem mínima −2,4 px.
- **apoios:** dois pés o tempo todo, margem mínima −0,1 px.
- Correção de pivô: até 1,3 px (passo) e 2,0 px (apoios). Deslize: 0.

**T03 — impacto → dissipação → volta → guarda** (N+24..+16):
| | marreta dentro do alvo parado | cotovelo máx. | correção de pivô máx. | giro do cabo | pés no ar | viseira mín. |
|---|---|---|---|---|---|---|
| C2 | 3,0 px (no contato) | 24,6° | 0 | sempre no mesmo sentido | **2 quadros no ar** (+13, +14) | 50 % |
| P03 | 8,3 px (+4..+6) | 31,0° | 0,15 | sempre no mesmo sentido | não | 19 % |
| **P04** | 9,0 px (+4..+6) | 40,2° (+5) | 2,65 (+13) | sempre no mesmo sentido | não | 66 % |
| P04 desliza | 6,9 px (+7) | **105,9°** (+7) | 2,65 | sempre no mesmo sentido | não | 69 % |

- **Rotação:** o cabo gira sempre no mesmo sentido na volta, nas quatro propostas (sem rotação errada).
- **Silhueta da antecipação na volta** (`volta_x_antecipacao.png`; IoU = sobreposição das silhuetas):
  - Pico da IoU entre um quadro da volta (+1..+16) e a antecipação: C2 0,39 · P03 0,55 · **P04 0,53** (+10).
  - A própria guarda final já dá 0,38–0,51 com a antecipação. A volta da P04 não se parece com a antecipação mais do que a
    guarda (+0,02). O que diferencia é a marreta: para cima na antecipação, de cabeça para baixo à frente na volta.

## 8. Problema estrutural da volta (não escondido) — `volta_alvo_parado.png`
Com o alvo **parado** (boneco de treino que não recua), a cabeça da marreta entra no alvo entre +4 e +6 em todas as propostas
baixas: P03 8,3 px, P04 9,0 px e P04 desliza 6,9 px.
- **Causa:** o cabo tem 60 px e o alcance do braço é 25 px. Enquanto o corpo ainda está à frente (sustentação do 9), as mãos
  não conseguem puxar a cabeça da marreta para trás e para cima do alvo antes de ela cair.
- **Tentativas:** "puxar e depois soltar" com puxada em +5/+6/+7/+8, K10 entre +9 e +11 e várias curvas. Todas ainda entram
  (≥ 4,4 px), exigem correção de pivô escondida de 6–7 px e criam saltos de cotovelo de 60–106° ou quedas de 70 px/quadro.
  A melhor está nos vídeos como **"P04 desliza"**, só para comparação.
- **Como a C2 escapa:** volta por cima (arco alto, que a direção rejeitou) e fica 2 quadros com os dois pés no ar.
- **Não corrigi com IK, efeito ou tempo**, e o alvo não foi deslocado.
- **Pergunta para a direção:** no jogo o alvo normalmente recua ou quebra no acerto. A volta deve ser julgada contra um alvo
  parado (então a volta baixa não serve com esta geometria) ou contra um alvo que reage?

## 9. Limitações
- Tudo está na réplica Python do rig (igual à Godot ≤ 1 px, F1.2). O motor só entra numa C3 aprovada.
- O alvo é um boneco estático: a reação do alvo, o clarão e o tremor não fazem parte destes testes.
- O equilíbrio é aproximado: centro de massa ponderado pelas peças e base pelos pés em contato. Não é física.
- Microtestes são fragmentos (T01 6–8, T02 antecipação–impacto, T03 impacto–guarda). Não montam uma C3.
- Ainda há uma correção de pivô de 2,65 px na passagem para a guarda (+13), visível só no vídeo técnico.
- Viseira 16 % no momento 6 (um quadro de passagem).
- Quina no arranque N+20 → N+21 (2,9 → 14,1 px/quadro), apontada pelo revisor; não corrigida.

## 10. Recomendação para a C3 (revista depois do parecer)
1. **A geometria oficial basta** (o revisor concorda). Nenhuma mudança estrutural é necessária para o impacto: B+ dá
   +2,5° com custo de identidade, e C− e P+ pioram.
2. **Impacto I01** (o revisor concorda). Falta decidir a altura do corpo sobre as mãos (experimento "I01-alto", abaixo).
3. **P04 ainda não está pronta para a C3.** Antes dela:
   - a volta contra o alvo parado (§8);
   - a quina do arranque em N+20;
   - a forma do impacto, que aponta para cima;
   - a escolha "passo" × "apoios".
4. **Para o motor:** a trilha precisa da extensão de pés (§6: `alt`, `rol` e `contato` por chave). É mudança de dados do rig
   RC04, não de combate; só com aprovação.

## Arquivos (fonte em `art/src/rc04/f13/`)
| Arquivo | Função |
|---|---|
| `lab13.py` | geometrias experimentais G0/B+/C−/P+ em cópia; medidas (olhar, viseira, ponto de toque) |
| `impacto.py` | mapa de viabilidade em grade (contagens em `impacto_contagem.json`; o JSON bruto de 29 MB fica fora do git) |
| `fronteira.py` + `fronteira.json` | fronteira face × altura das mãos |
| `variantes.py` + `variantes.json` | busca semeada I01/I02/I03 |
| `p04.py` | os 10 momentos da P04 (passo/apoios), chaves extras da volta |
| `microtestes.py` | T01–T03: chaves no relógio do motor, curvas por peça, telemetria CSV, vídeos, IoU (`python3 microtestes.py iou`) |
| `pranchas13.py` | pranchas (`impacto` e `p04`) |

**Commits:**
- d8ca0b6 — laboratório;
- db274c7 — impacto e pranchas;
- 1007671 — P04, microtestes e pranchas;
- 0d4187b — este registro, vídeos e IoU;
- commit seguinte — parecer do revisor.

## Revisão independente (`revisor-animacao`, somente leitura)
O revisor olhou os quadros PNG dos vídeos um a um, as 14 pranchas, as 3 tiras e os 3 CSV. Ele não reproduziu vídeo em tempo
real, por isso **Responsividade e Continuidade ficaram "não inspecionadas"**.

**Notas (0–3):**
| Eixo | P04 | C2 | P03 |
|---|---|---|---|
| Intenção, apoio, corpo inteiro, contato, legibilidade a 1x | 3 | 3 | 3 |
| Inércia | 2 | **3** | 2 |
| Recuperação | 2 | 2 | 2 |

Qualidade visual da P04: 2.

**(a) O que ainda impede a C3, segundo o revisor**
1. **A volta atravessa o alvo parado** em +4..+6 (9 px). O mesmo alvo segurou a marreta por 15 quadros e de repente deixa
   de ser sólido. **Rejeitar "P04 desliza"** (teleporte: 70 px e 77,5° de cabo entre +7 e +8).
2. **A linha de ação do impacto termina subindo.** No I01 as mãos ficam ~1 px abaixo do topo da cabeça, com tronco a 40°. A 1x
   a pose lê "agacha e estica para cima", não "desce em cima".
3. **Quina no arranque:** a face anda 1,9 → 2,9 → **14,1** px/quadro (N+19 → N+21). A C2 tinha rampa: 1,4 → 6,5 → 13,9.
   **Eu não tinha apontado isso**; o número está no `T02_telemetria.csv`.
4. **Faltam microtestes:** N+0..N+13 (as poses 1 e 2 têm quase a mesma silhueta a 1x); erro, golpe carregado, corrida,
   virada e cancelamento; e se a volta +9..+16 é interrompida quando o controle volta (N+43).

**(b) O que melhorou em relação a P03 e C2**
- Contato exato (0,0 px; a C2 entra 3,0 px). A face acelera até o acerto (14 · 22 · 30 · 39), enquanto a P03 freava para 22.
- A volta não rebobina: o giro segue o sentido do golpe e chega à guarda freando (14 · 9 · 3 px/quadro).
- Pés sem deslize (0,0 px) e base fechada com passos de verdade.
- Viseira 0,91–1,00 em N+16..N+21 (C2: 0,31–0,00). Mãos para trás é melhor que trocar a ordem de desenho.
- Cotovelo no contato: 30,7° (C2 72,9°, P03 39,6°).

**(c) Onde o revisor discorda das escolhas**
- **I01 com as mãos altas.** A fronteira admite mãos 15 px abaixo do topo da cabeça a −17,5°.
  - **Conferi:** a altura absoluta das mãos é a mesma nas duas poses (y −67,7), porque é fixada pelo alvo.
  - A pose da fronteira ganha os 15 px **levantando a cabeça**: tronco 0° em vez de 40°, bacia −38 em vez de −28 e braço da
    frente dobrado (0,37).
  - Então a troca é a inclinação da P03 contra o "corpo por cima da marreta". Não é um ganho de graça; precisa de comparação visual.
- **Três quadros a mais com a face pregada no alvo (+1..+3, 15 no total).** O revisor começaria a dissipação em +1.
  Observação: a sustentação no 9 foi um pedido da direção (P01).
- **O "passo" é pequeno demais para ler como passo** (~6 px de altura, 6–7 px de avanço). Pode ler como tique; a variante
  "apoios" é mais limpa. **Diverge da minha recomendação anterior** ("passo"); a decisão fica com a direção.
- A cabeça da marreta passa por cima dos próprios pés em +8..+10 e esconde o apoio na troca de pés.
- Em +13 o cabo fica horizontal, atrás, na altura do peito, com o tronco parado, e lê leve.
- A viseira pisca 0,94 → 0,16 → 0,91 entre N+21 e N+23. É um defeito menor.

**Experimentos mínimos propostos pelo revisor.** Não executei nenhum: a fase foi encerrada pelo pedido; ficam para a direção.
1. **"P04-rebote":**
   - em +1/+2 a face sobe 6–10 px e recua até a borda da frente do alvo, depois cai por fora dele em +3..+7;
   - N+24 e +16 iguais;
   - passa se a marreta nunca entrar no alvo, a face andar ≤ 30 px/quadro e o cotovelo mudar ≤ 45°/quadro.
2. **"I01-alto":**
   - mesma face −17,5° e mesmo ponto de contato, com as mãos 10–15 px abaixo do topo da cabeça;
   - comparar com o I01 em silhueta 1x, sem legendas.
3. **Rampa no arranque:**
   - só N+20 muda, para 6–7 px/quadro;
   - passa se nenhum quadro de N+19 a N+22 andar mais que 2,5× o anterior.

**Veredito do revisor:** o impacto deve ser o I01 e a geometria oficial basta. A P04 **ainda não está pronta para a C3**. A
aprovação é do usuário.
