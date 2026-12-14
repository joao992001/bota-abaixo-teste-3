# Ariranha — 3 roupas DA OBRA (2026-12-14) · ESCOLHIDA: A, montadora de andaime

**Escolha do usuário:** "fica com a montadora de andaime". Ela é a roupa padrão do `ariranha.py` (`ROUPA = ["andaime"]`)
e está na prancha de design (`ariranha_prancha.png`).

**Pedido do usuário:** ele pediu para mexer um pouco no modelo base dos bichos. Outra conversa propôs 3 roupas
(mecânica, mergulhadora, corredora), mas elas não tinham a ver com a obra. Ele respondeu: **"Todos os modelos básicos
dos personagens eles têm que ter esse contexto visual"** (de construção, de obra). Aquela prancha não foi enviada ao
GitHub; esta a substitui.

- Prancha: `art/out/personagens/ariranha_roupas.png`.
- Gerador: `python3 art/src/personagens/ariranha.py roupas` (sem argumento, sai a prancha de design).
- **Nada no jogo.**

## Regra (vale para todos os bichos)
**Todo bicho é um trabalhador da obra, cada um com uma profissão da construção.**

Igual para todos:
- proteção de cabeça (capacete ou máscara);
- luva e bota de obra;
- faixa refletiva;
- ferramenta de obra;
- a cor do jogador grande.

O que muda de um bicho para outro: a profissão, a silhueta, a arma e o estilo (adesivo, olhão, papel e giz).

## As 3 opções
| | A · Montadora de andaime (recomendo) | B · Encanadora da obra | C · Soldadora |
|---|---|---|---|
| Cabeça | capacete de altura (sem aba, com respiros e jugular) | capacete com aba e lanterna | máscara de solda levantada (o visor fica para cima) |
| Bandana | por baixo; o nó voa | por baixo; o nó voa | por baixo; o nó voa |
| Tronco | colete curto refletivo + cinto de segurança (alça, fivelas e o talabarte com o gancho balançando nas costas) | jardineira com faixa refletiva, bolso e alça | macacão + avental de couro na frente |
| Pernas e pés | fita do cinto na coxa · botina | calça (faixa na coxa) enfiada na galocha branca | macacão (faixa na canela) · botina |
| Por quê | combina com A RÁPIDA: sobe, pendura e balança | bicho de rio cuida da água da obra | faísca = velocidade; a silhueta mais diferente |

Nas 3:
- as **2 chaves inglesas continuam**;
- o **pé de nadadora vira bota de obra**;
- a cor do jogador fica no capacete ou na máscara, na roupa e no cabo das chaves.
- Dá para misturar peças (por exemplo, o capacete de A com a jardineira de B).

**Recomendo A.** O gancho do talabarte balança nas costas, como as orelhas da capivara: é mais uma peça que mostra a
velocidade. E mantém a bandana de que o usuário gostou.

## Como foi feito
- Em `ariranha.py`, `ROUPAS[nome]` tem 4 partes:
  - `cabeca`: a bandana mais o chapéu da profissão;
  - `corpo`: a roupa do tronco, recortada no tronco;
  - `tras`: o que fica atrás do tronco (o talabarte);
  - `estilo`: os ganchos `perna` e `pe` do `capivara.draw`.
- Para escolher a roupa: `ROUPA[0] = "andaime" | "encanadora" | "soldadora"`. Com `None`, sai a 1ª proposta
  (bandana + colete, pé de nadadora).
- O gancho balança com o `ear` da pose: `head_svg` guarda o valor em `_EAR`, e o tronco o lê no mesmo desenho.
- A máscara de solda é desenhada abaixada, cobrindo o rosto, e girada −104° no pino da carneira.

## Próximo
1. ~~Refazer a prancha de design com a roupa escolhida.~~ Feito (`ariranha_prancha.png`).
2. Seguir o manual §7: definição dos 8 golpes e do kit → vídeo → fichas → números.
