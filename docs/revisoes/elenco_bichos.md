# Elenco — 4 bichos, 4 jeitos de jogar (PROPOSTA, 2026-12-14)

Prancha: `art/out/personagens/elenco_bichos.png` (gerador `art/src/personagens/elenco.py`).

**Pedido do usuário (2026-12-14):**
- "pelo menos 4" personagens;
- "o processo é o mesmo [da capivara], só que a gente tem que variar significativamente, como é no Brawlhalla";
- "4 estilos de gameplay diferentes": um mais rápido, com armas mais rápidas; um de longo alcance; e assim por diante.

## 1. A ideia
- **Igual para todos:**
  - os botões e a matriz da bíblia (leve/pesado + direção, especial + direção, SUPER);
  - a caixa de corpo 48×72;
  - as proteções (no máximo 3 acertos garantidos, a esquiva volta).
- **O que muda:**
  - os NÚMEROS (atributos);
  - os golpes: cada bicho tem a sua versão dos 8 golpes da matriz e o seu kit (3 especiais + SUPER).
- **Mesmo orçamento:** 15 pontos em 5 atributos, de 1 a 5. A capivara tem 3 em tudo e serve de **régua**: os outros
  são medidos contra ela.
- **Brawlhalla é a referência de variedade**, não de conteúdo: lá cada personagem tem atributos e armas diferentes.
  Aqui os atributos, os bichos e as ferramentas são nossos. As ferramentas vêm do elenco antigo de robôs: marreta,
  chave, picareta, britadeira e pá.

## 2. Os 4
| | Capivara | Ariranha | Tamanduá | Tatu-bola |
|---|---|---|---|---|
| Papel | **equilibrada** | **rápida** | **longo alcance** | **pesado** |
| Ferramenta | marreta | 2 chaves inglesas | picareta de cabo comprido (fisga e puxa) | britadeira |
| Força · Rapidez · Alcance · Peso · Mobilidade | 3·3·3·3·3 | 2·5·1·2·5 | 3·2·5·3·2 | 5·1·3·5·1 |
| Corrida (blocos/s) | 9 | 11 | 8,5 | 7,5 |
| Pulos no ar | 1 | 2 | 1 | 1 (pulo mais baixo) |
| Peso (quanto voa ao apanhar) | normal | leve: voa +15% | normal | pesado: voa −20% |
| Leve ► (preparo/ativo/segura/volta) | Cutucão 3/2/3/4 = 12 t · 3% | Beliscão 2/1/2/3 = 8 t · 2%, encadeia 4× | Fisgada 6/3/2/9 = 20 t · 4% | Trombada 7/3/2/10 = 22 t · 6% |
| Alcance do leve ► (px do centro do corpo) | 42–91 | 24–60 | **66–146** (colado não pega) | 30–84 |
| Pesado ► | Marretada 24/4/6/8 · 14% | Chave dupla 16/3/4/7 · 10% | Picaretada 28/4/4/12 · 13%, 3 blocos | Britadeira ×3 30/8/4/12 · 18%, **armadura no preparo** |
| Como ganha | boa em tudo, combos garantidos, controla o chão com água | entra e sai, combos longos de golpes fracos, persegue no ar | bate de longe, puxa quem foge | aguenta e esmaga: poucos golpes, muito fortes |
| Fraqueza | não é a melhor em nada | é leve: apanhou, voa longe | colado nele não tem golpe bom | lento e previsível |

A capivara não muda: os números dela são os do `data/golpes.json` e do kit já aprovados. Os números dos 3 novos são
**ponto de partida**. Cada golpe é desenhado e medido um a um no vídeo, como foi com a capivara, e só vira número
fixo depois de aprovado.

**O que cada atributo mexe:**
- **Força:** dano e força do arremesso.
- **Rapidez:** preparo e volta dos golpes.
- **Alcance:** distância da caixa de acerto.
- **Peso:** quanto voa ao apanhar (5 = voa −20%; 2 = voa +15%).
- **Mobilidade:** corrida, pulo e pulos no ar. Tabela de corrida: 1 = 7,5 · 2 = 8,5 · 3 = 9 · 4 = 10 · 5 = 11 blocos/s; com 5, ganha 2 pulos no ar.

## 3. Quem ganha de quem
- Um ciclo: **Ariranha → Tamanduá → Tatu → Ariranha**.
  - A ariranha entra por dentro do alcance do tamanduá.
  - O tamanduá bate antes de o tatu chegar.
  - A armadura e o peso do tatu aguentam os golpes fracos da ariranha, e um acerto dele basta.
- A capivara empata com todos.
- O ciclo é tendência, não sentença: jogador bom vence com qualquer um.

## 4. Ideias de kit (cada bicho com tema próprio; ninguém repete a água da capivara)
| Bicho | ▼ | ► | ▲ | ★ SUPER |
|---|---|---|---|---|
| Capivara (ÁGUA, aprovado) | Tchibum | Redemoinho | Gêiser | Marretão |
| Ariranha (RIO, bando) | Escorregão de barriga (passa por baixo) | Zigue-zague (2 toques rápidos) | Cambalhota dupla (volta ao mapa) | O Bando: a família atravessa a tela |
| Tamanduá (LÍNGUA E GARRA) | Formigueiro: armadilha no chão | Linguada: puxa de longe | Fisga a beirada e se puxa para cima | Abraço: agarra e arremessa |
| Tatu (CASCO) | Bola de canhão: cai e quebra o bloco | Boliche: rola com armadura | Britadeira-foguete | Terremoto: o chão todo pula |

**5º bicho, depois (opcional):** lobo-guará com pá. É o "longo alcance de verdade": arremessa terra e pedras de longe,
um projétil, em vez de bater de longe como o tamanduá.

## 5. Processo de cada bicho (o mesmo da capivara; manual `docs/manuais/combate_animacao.md` §7)
1. Desenho do bicho: prancha de design no estilo C, adesivo. Hoje os 3 novos são só silhuetas.
2. Definição: os 8 golpes da matriz + o kit, em ticks.
3. Vídeo tick a tick lutando contra a capivara.
4. Fichas.
5. Números (`data/`) + garantias.
6. Jogo: só quando o usuário liberar.

**Ordem sugerida:** ariranha → tatu → tamanduá. A ariranha vem primeiro porque é a mais diferente da capivara no jeito
de jogar (a velocidade), então testa o sistema logo de cara.

**Quando chegar a hora do código** (não agora):
- um arquivo por bicho, `data/bichos/<bicho>.json`, com atributos, golpes e kit; o `golpes.json` continua sendo o
  da capivara;
- o `Lutador` do animatic ganha o campo `bicho`;
- o desenho (`capivara.py`) vira um boneco por bicho, com os mesmos ganchos `ESTILO`.

## 6. Decisões que esperam o usuário
1. Os 4 papéis: equilibrada, rápida, longo alcance e pesado.
2. Os bichos e as ferramentas de cada papel.
3. Longo alcance: **bater de longe** (tamanduá, recomendado para os 4 primeiros) ou **arremessar** (lobo-guará com pá).
4. A ordem de trabalho. → **Usuário (2026-12-14): aprovar um bicho por vez, começando pela ariranha.** Prancha de
   design dela: `design_ariranha.md`.
