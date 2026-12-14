# Tamanduá-bandeira — os golpes (APROVADA, 2026-12-14)

**Pedido do usuário:** "Aprovo, pode seguir com os golpes". A prancha de design do topógrafo e a esquiva "se cobre com o
rabo" foram aprovadas. Este é o passo 2 do processo do bicho (manual `combate_animacao.md` §7): os 8 golpes da matriz e
o kit, em ticks.

- Prancha: `art/out/personagens/golpes_tamandua.png`. Um quadro por golpe (o acerto, contra uma capivara), a linha do
  tempo e as regras.
- Gerador: `SVG_TIMEOUT=300000 python3 art/src/personagens/golpes_tamandua.py` (`quadros` = só os quadros soltos).
  Reusa a linha do tempo, o balão e as reações do `golpes_ariranha.py`.
- **Números de partida.** O vídeo tick a tick confere tudo, inclusive os combos garantidos e os alcances.
- **Nada no jogo**, nem no `golpes.json`.

## 1. Quem ele é (atributos do `elenco_bichos.md`)
**O LONGO ALCANCE:** bate de longe e puxa quem foge; colado nele, perde.
- **Atributos:** Força 3 · Rapidez 2 · Alcance 5 · Peso 3 · Mobilidade 2.
- **Corrida:** 8,5 blocos/s (a capivara corre 9). 1 pulo no ar. Peso normal.
- **ALCANCE (o que é só dele):** os golpes pegam de 66 a 190 px. Colado (menos de 60 px), quase nada pega; só o Moinho
  e o Arco alto.
- **A "pega":** nas estocadas, as mãos escorregam para o fim do cabo e a picareta vai mais longe. É o campo
  `pose["pega"]` do `tamandua.py`, até 17 px.
- **Esquiva:** se cobre com o rabo-bandeira e escorrega para trás. Usa os mesmos tempos de todos.
- Igual a todos:
  - botões e matriz;
  - caixa 48×72;
  - proteções (no máximo 3 acertos garantidos seguidos);
  - barrinha do SUPER.

## 2. Os 8 golpes da matriz
| Golpe | Entrada | prep | ativo | segura | volta | total | dano | arremesso (ângulo · força + %×por) | papel |
|---|---|---|---|---|---|---|---|---|---|
| **Fisgada** (seq. 1) | leve, chão | 6 | 3 | 2 | 9 | **20** | 4% | 10° · 150 + 0,3 (prende, atordoa 18) | o bico fisga lá na frente (66–146 px); colado passa por cima |
| **Varrida** (seq. 2) | leve de novo | 6 | 4 | 3 | 11 | **24** | 6% | 30° · 700 + 7 | o cabo varre; fecha e lança |
| **Arco alto** | leve ▲ | 7 | 4 | 2 | 10 | **23** | 6% | 80° · 750 + 7 | anti-aéreo: a picareta passa por cima, de trás para a frente |
| **Varre-pé** | leve ▼, chão | 6 | 3 | 2 | 10 | **21** | 5% | 70° · 450 + 2 (levanta, preso 14) | rente ao chão, de 30 a 150 px |
| **Investida** | leve correndo | 5 | 6 (desliza ~1 bloco) | 0 | 14 | **25** | 6% | 20° · 800 + 8 | a picareta deitada como lança, até 150 px |
| **Moinho** | leve no ar | 4 | 6 | 2 | 8 | **20** | 5% | 50° · 350 + 1 (prende) | gira em volta dele: pega na frente e atrás |
| **Bicada** | leve ▼ no ar | 5 | 4 | 2 | 10 | **21** | 6% | −60° · 650 + 6 → quica | o bico desce na diagonal, à frente e embaixo |
| **Picaretada** | pesado, chão | 28 | 4 | 4 | 12 / **30 errou** | 48 / 66 | 13% | 45° · 1100 + 13 | o POW dele: crava a 3 blocos (60–190 px); quebra caixote |
| ↳ **Fincada** | pesado na segura da Fisgada que acertou | **10** | 4 | 4 | 12 / 30 | 30 | 11% | 45° · 1050 + 12 | fecha o combo com o pesado |
| **Âncora** | pesado no ar | 10 | 5 | 4 | 16 / **24 errou** | 35 | 12% | −75° · 1000 + 10 → quica | crava até 2 blocos abaixo; ele não despenca, desce devagar |

- **Pesado:** a recarga é de 60 t, dividida entre Picaretada, Fincada e Âncora. Para comparar: capivara 54, ariranha
  42, tatu 66. Finta, INTERROMPIDO! e "só o pesado quebra caixote" funcionam como na bíblia.
- **Encadeamentos (da segura de um golpe que acertou):**
  - Fisgada → Varrida **ou** Fincada (garantido, a conferir);
  - Varre-pé → Arco alto (garantido, a conferir).

### Combos que o jogador vai descobrir
1. Fisgada → Varrida: **10%** em 2 acertos, garantido e de longe. A capivara dá 11% em 3, de perto.
2. Fisgada → Fincada: **15%**, garantido; gasta o pesado.
3. Linguada → Fisgada → Varrida: puxa quem foge e emenda. São 3 acertos garantidos, o limite.
4. Varre-pé → Arco alto → pulo → Moinho: começa garantido; no ar é leitura.

## 3. O kit (tema LÍNGUA E GARRA)
| Golpe | Entrada | tempo | dano | efeito | recarga | papel |
|---|---|---|---|---|---|---|
| **▼ Formigueiro** | especial ▼ | prep 12 (cava) · volta 12 | 4% | quem pisa fica preso 40 t | 300 (5 s) | armadilha 1 bloco à frente; só 1 de cada vez, dura 6 s; todo mundo vê |
| **► Linguada** | especial ► ou sem direção | prep 8 · a língua sai 10 (até 4 blocos) · volta 16 | 3% | PUXA o 1º para ~100 px dele | 180 (3 s) | traz quem foge para o ponto da Fisgada |
| **▲ Fisga e sobe** | especial ▲ | prep 6 · sobe 14 · solta | 5% no caminho | fisgou beirada/bloco: se puxa até lá (até 3 blocos); senão sobe 1,5 | 180 (3 s) | a volta ao mapa |
| **★ Abraço** (SUPER) | leve + pesado com a barrinha cheia | prep 10 · corre ~2 blocos 20 · 2 apertos 30 · arremesso 10 · volta 20 | 3 + 3 + 12% | arremessa 135°, para trás, 1100 + 13 | barrinha toda | pega só 1, mas agarrado não escapa |

- Regras do kit iguais às da capivara (`especial_capivara.md` §2):
  - recarga própria e ícone no HUD;
  - no ar, 1 especial por pulo;
  - a barrinha enche igual.
- **Comparação dos SUPER:**
  - Marretão: área curta e forte, 18%.
  - Bando: faixa comprida, 13%.
  - Terremoto: a tela toda, só no chão, 14%.
  - Abraço: 1 alvo garantido, 18%, e o joga para trás.

## 4. O que mudou em relação ao `elenco_bichos.md` (era ideia; aqui vira proposta)
- Ficaram iguais ao elenco:
  - Fisgada 6/3/2/9 · 4%, alcance 66–146 px;
  - Picaretada 28/4/4/12 · 13%, 3 blocos;
  - o kit (Formigueiro, Linguada, fisga a beirada, Abraço).
- **Sequência de 2:** Fisgada → Varrida. Golpes de longe, mais fracos que os da capivara de perto.
- **Cabo mais comprido** (52 da pegada ao olho da picareta, era 46) e a **pega**: com isso a ponta chega a ~100 px do
  corpo.
- **Fora da proposta, sem mexer no aprovado:**
  - a pega e o cabo são só do desenho do tamanduá;
  - a pose `rapido` ganhou `pega: 17`;
  - o `parado` subiu as mãos 6 px, para a picareta não entrar no chão.

**Aprovação (2026-12-14):** o usuário respondeu "Prossiga" à pergunta "Você aprova a definição dos golpes e o cabo
mais comprido, para eu fazer o vídeo demonstrativo do tamanduá?". A definição e o cabo 52 estão aprovados.

## 5. Vídeo demonstrativo (proposta, 2026-12-14)
- Vídeo: `art/out/personagens/tamandua_demo.mp4`, com 11 cenas contra capivaras (tempo real, câmera lenta ¼ e tempo real
  de novo).
- Gerador: `python3 art/src/personagens/tamandua_anim.py`. Ele estende a `CenaKit`, como o `tatu_anim.py`, e não mexe
  no animatic, no piloto, no kit nem no tatu. Comandos: `log [n]` · `garantias` · `alcance` · `N` · `N t1,t2`.
- Cenas:
  1. Fisgada → Varrida de longe;
  2. Fincada;
  3. Varre-pé → Arco alto → Moinho;
  4. Investida;
  5. Picaretada;
  6. esquiva com o rabo → Âncora;
  7. Bicada;
  8. ▼ Formigueiro → Fisgada → Varrida;
  9. ► Linguada → Fisgada → Varrida;
  10. ▲ Fisga e sobe (viga pendurada no guindaste) → Fisgada → Varrida lá em cima;
  11. ★ Abraço.
- **Tempos, dano, ângulos e recargas são os da definição** (§2 e §3), sem mudança.

**Garantias (`… garantias`): 0 falhas.**
- Fisgada → Varrida: 416 casos em que o 1º acerta.
- Fisgada → Fincada: 416 casos.
- Varre-pé → Arco alto: 304 casos.
- Linguada → Fisgada → Varrida: 25 casos (de 120 a 320 px).

**O que o vídeo acrescentou (desenho e passo; os números aprovados não mudaram):**
- **As caixas de acerto seguem o DESENHO da picareta:** cabeça, bico, pá e, na Varrida e no Varre-pé, o cabo, todos
  contando a "pega".
- **Passo à frente** no preparo da Varrida, da Fincada e do Arco alto, como a capivara faz. A Fisgada empurra a vítima
  ~20 px, e sem o passo a rota garantida falhava de longe: 80 falhas na Varrida, 197 na Fincada e 432 no Arco alto.
  Com o passo, todas dão 0.
- O Arco alto virou um arco de trás para a frente, que termina na altura do peito: é onde quem levou o Varre-pé está.
- **A Bicada ganhou uma cena própria.** Depois do Moinho, o tamanduá passa a vítima no ar e a bicada não tem onde pegar.
- A Âncora desce a 300 px/s (5 px por tick) enquanto crava: ele não despenca.
- **Caixa de empurrão dele = 60** (a da capivara é 44): o focinho vai ~66 px à frente e, com 44, colado ele entrava no
  desenho da rival. Por isso o "colado" com ele é 104 px.
- A viga pendurada só existe neste vídeo, para mostrar o "Fisga e sobe" com beirada. Sem beirada, ele sobe 1,5 bloco;
  está no código, mas não aparece em cena.

**Alcance medido (`… alcance`, centro a centro, capivara parada; colado = 104 px):**

| Golpe | Medido | Definição |
|---|---|---|
| Fisgada | 104–154 | 66–146 |
| Varre-pé | 104–140 | 30–150 |
| Arco alto | 104–176 (pega na altura do peito e por cima) | por cima |
| **Picaretada** | **104–146** | **60–190** |

**PERGUNTA PENDENTE (regra 1):** a Picaretada pega até ~146 px (2,3 blocos), não até 190 (3 blocos). Com o cabo 52 e
a pega de 17, a cabeça não chega mais longe. Opções:
- **A.** Aceitar ~2,3 blocos (recomendado: continua sendo o golpe mais longo do elenco no chão);
- **B.** Uma pega maior, só na Picaretada (as mãos escorregam até o fim do cabo), chegando a ~170 px.

## 6. Próximo passo (manual §7)
Vídeo aprovado → fichas (modelo `fichas_tatu.py`) → números (`data/bichos/tamandua.json`).
