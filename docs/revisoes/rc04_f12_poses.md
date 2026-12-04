# RC04 · FASE 1.2 — estudo de poses-chave da marretada PESADA do Marretão (C3 em estudo)

Estudo **estático** (não é animação, não entra no jogo). A, C e C2 intactos; combate, hitbox, controle e relógio do motor
intocados; nada de M2, outros robôs, outros golpes ou esqueleto-mestre. Momento 8 = quadro do acerto (N+24): a face
encosta no alvo. **Próximo passo: o usuário escolhe as poses; a C3 funcional só depois disso.**

## Entrega

| O quê | Onde |
|---|---|
| Pranchas artísticas (sem setas/legendas): P01, P02, P03 | `art/out/rc04/f12/p01_peso.png`, `p02_transferencia.png`, `p03_sintese.png` |
| Comparativa C2 × P01 × P02 × P03 (mesma escala, enquadramento, alvo, fundo) | `art/out/rc04/f12/comparativa_C2_P01_P02_P03.png` |
| Recortes ampliados: antecipação máx. (4) e impacto (8) | `art/out/rc04/f12/recortes_antecipacao_impacto.png` |
| Silhuetas sem VFX, tamanho de estudo **e tamanho real do jogo (1:1)** | `art/out/rc04/f12/silhuetas.png` |
| Técnicas: juntas, apoio, centro de massa + prumo, linha de ação, trajetória da cabeça da marreta, cadeia de força | `art/out/rc04/f12/tecnica_{C2,P01,P02,P03}.png` |
| Prova de que o boneco é o rig real (quadro da Godot × réplica, sobreposição 50 %) | `art/out/rc04/f12/fidelidade_rig_godot_x_replica.png` |
| Poses (fonte comentada) · biblioteca · pranchas | `art/src/rc04/f12/poses_f12.py` · `estudo.py` · `pranchas.py` |
| Poses resolvidas + medidas por pose (JSON no formato do rig) | `art/src/rc04/f12/poses_f12.json` |

Reproduzir: `python3 art/src/rc04/f12/pranchas.py` (confere, desenha e grava o JSON; para se alguma pose não for
reproduzível). Prova de fidelidade: `python3 art/src/rc04/f12/pranchas.py --fidelidade DIR` (DIR = quadros de `--rig04`).

## Método

- **Rig real:** réplica Python do `rig_novo.gd` (`art/src/rc04/trilha.py`, igual ao motor ≤ 0,013 px) com as peças, cores
  e ordem de desenho do jogo. A sobreposição com o quadro gravado da Godot (N+18, N+22 da C2) coincide.
- **Sem correção escondida:** `estudo.resolve()` faz o que o rig faria (bacia desce se a perna não alcança o pé; pivô da
  marreta corrigido se a mão não alcança a pega) e grava o resultado; a pose desenhada é a pose que o rig mostraria.
- **Impacto = primeiro toque:** a cabeça da marreta recua no sentido do golpe até nenhum ponto da face ficar dentro do
  alvo; conferido |borda→alvo| ≤ 0,5 px. No impacto o programa procura o ângulo do cabo (±40°) e o recuo/avanço da bacia
  em que as duas mãos alcançam as pegas **sem mover a face do ponto de contato**.
- **Extensões só de dados do estudo:** `pes {t,f: [x, rol, alt]}` (calcanhar/ponta sobe, pé no ar), `maos` (posar pelas
  mãos), `golpe` (posar pelo contato). A trilha do jogo não lê `rol`/`alt` (ver limitações).

## Referências usadas de fato (e o que mudaram nas poses)

| Fonte | Estado | Decisão visível |
|---|---|---|
| Muybridge, *Animal Locomotion* pl. 376b (1887, domínio público), ferreiro de perfil, marreta com as duas mãos — quadros ~1–7 e ~11 ([Commons, prancha](https://commons.wikimedia.org/wiki/File:Nude_blacksmith_hammering_on_anvil_with_two_hands_(rbm-QP301M8-1887-376).jpg); quadros `…376b~N`) | aberta, quadro a quadro | ~2: no alto o corpo inteiro estende e arqueia (P03 4). ~3–4: o tronco desce enquanto a marreta fica em cima (P03 5–6, atraso). ~6–7: impacto com dobradiça do quadril, bacia ATRÁS, costas retas, olhar no contato (P03 8; contrapeso do P01 8). ~11: recupera com a marreta pendurada na frente, olhando o alvo (P03 10). Mãos juntas na ponta do cabo = pegas fixas do rig |
| Muybridge pl. 377, dois ferreiros ([Commons, GIF](https://commons.wikimedia.org/wiki/File:Nude_blacksmiths_hammering,_animated_from_Animal_locomotion,_Vol._II,_Plate_377_by_Eadweard_Muybridge.gif)) | aberta | Balanço redondo do batedor: marreta baixa e atrás (~7–9) antes de subir (P02 2–4) |
| Suplemento RC04: `01_MAPA_ESTUDO_MOVIMENTO.md` (Estudo 3), `02_DOSSIE_BONECOS_REAIS.md` | lidos | Peso = sola/pés, bacia, tronco, escápulas, braços e ferramenta (ombros `ombro`/`giro` e pés com `rol` em todas as propostas); "IK não escolhe a pose" → poses autorais, IK só no contato; Skullgirls/Dead Cells: escolher silhueta antes de curva |
| Princípios (dossiê F0): antecipação, arcos, sobreposição, peso, silhueta | F0 | Rubrica e checklist da skill `direcao-animacao` |
| Sequência proximal→distal (golfe/beisebol, ex. PMC9008721, PMC9816382) e "marreta com mão deslizante" (hunker.com, toolsweek.com) | **só resumo do buscador; páginas não abertas** | Ordem bacia → peito → braços → marreta (P02, P03); a mão deslizante virou limitação do rig |
| NGA (pl. 376, página do acervo) | bloqueada pelo proxy (403), não usada | — |
| Vídeos do pacote (YouTube Skullgirls/Spine, Pexels, GDC) | **não inspecionados** (host inacessível) | — |

## As três propostas

| | P01 Peso e sustentação | P02 Transferência e potência | P03 Síntese expressiva |
|---|---|---|---|
| Tese | a marreta é uma CARGA; o corpo sustenta e absorve | a força nasce no chão e sobe em cadeia | "o operário": decide, sobe reto, cai com o corpo, segura no chão |
| A · antecipação/contrapeso (4) | marreta **deitada atrás** da cabeça, peito à frente como contrapeso, base larga e baixa | **mola**: baixo sobre o joelho de trás, peito enrolado para trás, ponta do pé da frente leve | **alto e vertical**: corpo estendido em arco invertido, marreta em pé |
| B · transferência (4→8) | a marreta lidera (move 38–42° por passagem desde o início) e o corpo segue; a bacia afunda por último (absorve) | bacia dispara primeiro (13 px em 4→5), peito depois (5→6), braços por último (7→8); passo do pé da frente | bacia + peito caem (4→5) com a marreta parada (3°); a marreta chicoteia depois (5→6) |
| C · linha de ação | C invertido → curva longa por cima | diagonal longa do pé de trás (calcanhar no ar) à marreta | vertical no alto → triângulo no impacto |
| D · impacto (8) | **agachamento**: peso desce reto pelas pernas, tronco mais em pé | **estocada**: perna de trás esticada, corpo longo na diagonal | **dobradiça**: costas retas, bacia atrás do meio dos pés, viseira no contato |
| Dissipação (9) | assenta: afunda 1,5 px, ombros caem | a marreta **quica**, corpo segue além | marreta fica, **viseira sobe** para conferir |
| E · recuperação (10) ≠ antecipação | apoia a marreta no chão e se debruça sobre o cabo | puxa a marreta para o quadril, cabeça baixa à frente | endireita com a marreta **pendurada** (nunca por cima da cabeça) |
| F · identidade mecânica | ombros "caem" sob a carga; sem dobra elástica | pés trabalham (calcanhar, passo) | viseira trava no alvo de 2 a 10; ombros sobem no alto e travam embaixo |

**Medidas** (réplica do rig; `_medidas` no JSON; braços = distância ombro→pega / alcance, 1 = esticado; equilíbrio = margem
do centro de massa até a borda da base):

| | antecipação (4): braços · equilíbrio | impacto (8): braços · equilíbrio · borda→alvo |
|---|---|---|
| C2 (base) | 0,94/0,53 · +12 px | 0,55/0,87 · **+1,4 px** · **−3,0 px** |
| P01 | 0,92/0,83 · +17 px | 1,00/0,66 · +17 px · −0,2 px |
| P02 | 0,96/0,70 · +9 px | 0,46/0,92 · +19 px · 0,0 px |
| P03 | 1,00/0,60 · +21 px | 0,76/0,85 · +23 px · 0,0 px |

A C2 no contato está com o centro de massa a 1,4 px da borda da frente (caindo para a frente, não segurando) e com o
canto da face 3 px dentro do alvo (IK pelo centro da face). As três propostas impactam com 17–23 px de margem.

## Diagnóstico do rig (limitações; propostas estruturais **não implementadas**)

1. **Braço curto × cabo longo:** braço + antebraço = 26 (alcance 25,2) e cabo 60 ≈ distância do alvo 62. No impacto as
   mãos ficam sempre perto do peito e um braço dobra (melhor caso 1,00/0,66); um impacto de braços estendidos é
   impossível nesta geometria. *Proposta:* braços 15 + 15, ou cabo ~52, ou alvo do laboratório a ~70 (cada um muda A/C/C2).
2. **Pegas fixas** (4 e 14 px do fim do cabo): sem a mão da frente deslizando no cabo. *Proposta:* `pega1` por pose, com IK.
3. **Braço da frente desenhado por cima da cabeça:** com as mãos no alto a viseira some ou fica parcial (P03 4; C2 N+18
   e P01 4 em parte) — a personalidade desaparece na pose mais importante. *Proposta:* ordem de desenho por pose ou viseira numa camada acima.
4. **Mão = círculo, sem punho:** o ângulo cabo × antebraço (o "estalo" do punho no chicote) não aparece.
   *Proposta:* peça de mão com forma de pegada, orientada pelo cabo.
5. **Peito retangular rígido, sem 3/4:** o giro da bacia (`bgiro`) só desloca os quadris; a separação bacia × peito
   não lê na silhueta. *Proposta:* largura do peito/bacia escalada pelo giro (falso 3/4).
6. **A trilha não move o rolamento do pé:** calcanhar que sobe, ponta que sobe e pé no ar (usados em P02/P03) existem só
   nos dados do estudo. *Proposta:* `pes` da trilha com `[x, rol, alt]` por chave.
7. **IK de contato pelo centro da face** (C/C2): o canto entra ~3 px no alvo. *Proposta:* contato pelo primeiro toque da
   borda (como neste estudo).

## Revisão independente (`revisor-animacao`, só leitura das pranchas)

(preencher com o parecer)

## Recomendação

(preencher após a revisão)

## Arquivos e commits

- `369e4dd` — dados, scripts e pranchas (`art/src/rc04/f12/`, `art/out/rc04/f12/`).
