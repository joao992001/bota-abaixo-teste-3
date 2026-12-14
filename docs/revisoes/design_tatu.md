# Tatu-bola — 3 roupas DA OBRA (PROPOSTA, 2026-12-14)

**Pedido do usuário:** com a ariranha aprovada ("Eu gostei bastante. Acho que a gente já pode prosseguir pro
próximo"), o próximo bicho é o **tatu-bola**, pela ordem do `elenco_bichos.md` §5 (ariranha → tatu → tamanduá).
Este é o passo 1 do processo de cada bicho (`combate_animacao.md` §7): o desenho, para aprovar **antes de animar**.

- Prancha: `art/out/personagens/tatu_roupas.png`.
- Gerador: `python3 art/src/personagens/tatu.py roupas`. Com `teste`, sai uma folha rápida, sem textos.
- Papel no elenco: **O PESADO**. Força 5, Rapidez 1, Alcance 3, Peso 5 (voa −20%), Mobilidade 1 (7,5 blocos/s, pulo
  mais baixo).
- **Nada no jogo.**

## 0. Corpo refeito (v2, 2026-12-14) — APROVADO ("Ficou bom, pode seguir com as roupas")
**O usuário reprovou a composição do corpo, não a roupa:** "o visual dele tá tipo meio bugado… não tô falando de roupa…
não tá muito coerente com o que a gente tá apresentando dos outros personagens".
- Prancha antes × depois: `art/out/personagens/tatu_corpo.png` (`python3 tatu.py corpo`; o "antes" é a imagem guardada
  `tatu_v1_ref.png`).
- **Causas achadas (v1):**
  1. o casco era uma forma MAIOR que o tronco, desenhada por cima: lia como mochila/tartaruga;
  2. cabeça pequena e afundada no casco;
  3. braços curtos: as mãos ficavam na altura da boca e a britadeira grudada na barriga;
  4. parte de baixo embolada: coxa escondida, joelheira preta enorme, ponta da britadeira no meio;
  5. rabo saindo do casco como espinho.
- **v2:**
  1. `TORSO` virou uma cúpula redonda e o casco (`SHELL`) é recortado por ela: um contorno só, a borda grossa
     serrilhada (`BORDA`) separa casco e barriga;
  2. cabeça ×1,2 (era ×1,06; `HK`), pescoço mais à frente;
  3. braço 11,5 + 10,5 (era 10 + 9,4), ombros à frente; britadeira 41,6 da barra à ponta (era 46,6); parado com a
     barra a 41,6 do chão;
  4. `hip_h` 19 (era 17), perna 10 + 9,5; joelheira menor e cinza;
  5. rabo mais curto, saindo de baixo da cúpula.
- Testada e descartada: corpo de pelo em pera com o casco só nas costas (voltava a parecer mochila).
- Hitbox, botões e esqueleto não mudaram. `tatu_roupas.png` foi refeita com o corpo v2.

## 1. O desenho (igual nas 3 roupas)
| Parte | Tatu-bola | Por quê |
|---|---|---|
| Corpo | redondo e baixo: ~86 px com o capacete (capivara e ariranha ~92), o mais largo até agora | a silhueta de cúpula é o oposto da ariranha comprida |
| Casco | ocre de verdade, nunca na cor do jogador: escudo do ombro com rosetas, **3 cintas** que dobram, escudo do quadril, borda serrilhada | o tatu-bola tem 3 cintas; o casco é o que faz ler "tatu" de longe |
| Cabeça | cone, de focinho comprido e fino; **escudinho ocre** na testa, descendo pelo focinho; orelha curta em pé | o escudinho repete o casco na cabeça |
| Rabo | curto e blindado, com anéis | marca do tatu-bola |
| Arma | **britadeira em T**: as 2 mãos na barra, motor de aço com faixa de aviso amarela e preta, ponteira comprida | a ponteira e a faixa leem "britadeira" até no 1× |
| Cor do jogador | capacete, roupa da frente e **manoplas** (e um anel) da britadeira | o casco e o motor ficam neutros, para o tatu e a britadeira lerem |
| Mãos e pés | luva da obra (a mesma dos outros), bota de obra grande | é da obra; a bota grande dá peso |
| Olhos e rostos | o mesmo olhão do design C e as mesmas expressões | mesma família visual |

## 2. As 3 roupas
| | A · Demolidor (recomendo) | B · Tuneleiro | C · Asfalteiro |
|---|---|---|---|
| Cabeça | capacete com aba, **abafador de ouvido** amarelo e óculos de proteção levantados na aba | capacete de mineiro com a lanterna grande; a orelha aparece por baixo da aba | capacete com o **pano de nuca** na cor do jogador (balança atrás, como as orelhas da capivara) |
| Tronco | colete refletivo pela frente (2 faixas); a alça passa por cima do casco | macacão pela frente (zíper, bolso), cinto refletivo | suspensório refletivo em X por cima da barriga e do casco, cinto com fivela |
| Pernas e pés | joelheira · botina de bico de aço | perna do macacão (faixa na canela) · galocha preta | calça de brim com faixa · botina |
| Por quê | é o dono da britadeira: abafador e óculos dizem "britadeira" | tatu cava: abre o túnel da obra | enrola e rola como o rolo do asfalto (combina com o kit de casco) |

**Detalhes a mais (pedido do usuário em 2026-12-14: "quero mais detalhes na composição" = roupas mais ricas):**
- A: bolso com lápis de carpinteiro, crachá na alça, costuras, cinto de couro com bolsa (talhadeira e martelinho),
  adesivo de segurança no capacete, joelheira com fivela, botina com cadarço.
- B: costuras, fivela no cinto refletivo, bateria da lanterna no cinto com o cabo subindo pelo casco, adesivo no
  capacete, joelho reforçado, galocha com faixa refletiva no cano.
- C: presilhas de metal no suspensório, squeeze de água nas costas, toalhinha de suor no cinto, joelho reforçado,
  respingos de piche na calça e na botina.
- Para todas: botinas com cadarço e costura na sola.

**Recomendo A.**
- É a profissão da arma dele.
- O abafador é uma peça nova no elenco: nem a capivara nem a ariranha usam.
- O casco fica todo à mostra.

Dá para misturar peças entre as opções, por exemplo o capacete de A com o suspensório de C.

## 3. Como foi feito
- **Mesmo esqueleto da capivara, como a ariranha.** O `with vestido():` troca, dentro do `capivara.py`:
  - as formas (`TORSO`, `HEAD`, `RIG`, `GRIPS`) e as cores;
  - as funções `head_svg`, `torso_svg` e `tool_svg`;
  - os ganchos `ESTILO`: mão, pé, perna e rabo.

  Fora do `with`, volta a ser a capivara. Use `tatu.draw(pose, cor)`.
- **Pernas curtas** (`hip_h` 17; a capivara tem 22) e corpo mais largo. Hitbox e botões iguais aos dos outros.
- **Britadeira em T:** `GRIPS = [(0, −5,2), (0, 5,2)]`. As 2 pegadas ficam na barra, uma de cada lado do eixo. A
  origem é o meio da barra, e +x aponta para a ponteira. Parado, ela fica em pé na frente dele (ângulo 90°).
- **Roupas:** `ROUPAS[nome]` traz `cabeca`, `corpo`, `estilo` e `sem_orelha`. Para escolher: `ROUPA[0] = "demolidor" |
  "tuneleiro" | "asfalteiro"`.
- Por enquanto só há 3 poses: parado, corre e pesado. As outras 7 entram na prancha de design, depois da escolha.

## 3a. Roupa escolhida: B · TUNELEIRO (usuário, 2026-12-14: "B") e a prancha de design (PROPOSTA)
- `ROUPA[0] = "tuneleiro"`. Prancha: `art/out/personagens/tatu_prancha.png` (`python3 tatu.py prancha`), no modelo da
  ariranha: parado grande com a altura, 8 rostos, as 10 poses-chave, 4 jogadores, lado a lado com hitbox e 1×.
- Altura medida: **≈ 97 px com o capacete** (84 sem); a ariranha tem 92 e a capivara chega a 102 com as orelhas. O
  corpo v2 aprovado ficou mais alto que o "baixo" da proposta do elenco; a hitbox continua 48×72.
- Poses novas: corre (passagem), pulo (mais baixo, −24), queda, pouso (poeira e racha), **golpe rápido = estocada**
  (britadeira na horizontal, ponta à frente), **pesado: preparo** (britadeira por cima do ombro, ponta para trás).
- **Esquiva própria (proposta): vira bola e rola** (`bola_svg`): só aparecem o casco, o capacete com a lanterna, o
  olho, o focinho, o rabo e a sola; a britadeira fica escondida.
- O tuneleiro não usa colete: o refletivo está no cinto e no cano da galocha (resolve a repetição do colete no tatu).

## 4. Próximo
1. Aprovar a prancha de design (`tatu_prancha.png`) e a esquiva "vira bola".
2. Depois, a ordem do manual §7: definição dos 8 golpes e do kit (ideias: ▼ Bola de canhão, ► Boliche,
   ▲ Britadeira-foguete, ★ Terremoto) → vídeo → fichas → números.
3. Nome: a decidir, como o dos outros.
