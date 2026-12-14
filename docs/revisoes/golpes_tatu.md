# Tatu-bola — os golpes (definição, vídeo e fichas APROVADOS, 2026-12-14; números em `data/bichos/tatu.json`)

**Pedido do usuário:** "Aprovo, pode seguir com os golpes". A prancha de design do tuneleiro e a esquiva "vira bola e
rola" foram aprovadas. Este é o passo 2 do processo do bicho (manual `combate_animacao.md` §7): os 8 golpes da matriz e
o kit, em ticks.

- Prancha: `art/out/personagens/golpes_tatu.png`. Um quadro por golpe (o momento do acerto, contra uma capivara), a
  linha do tempo e as regras.
- Gerador: `SVG_TIMEOUT=240000 python3 art/src/personagens/golpes_tatu.py` (`quadros` = só os quadros soltos). Reusa a
  linha do tempo, o balão e as reações do `golpes_ariranha.py`.
- **Números de partida.** O vídeo tick a tick confere tudo, inclusive os combos garantidos.
- **Nada no jogo**, nem no `golpes.json`.

## 1. Quem ele é (atributos do `elenco_bichos.md`)
**O PESADO:** aguenta e esmaga; poucos golpes, muito fortes.
- **Atributos:** Força 5 · Rapidez 1 · Alcance 3 · Peso 5 · Mobilidade 1.
- **Corrida:** 7,5 blocos/s (capivara 9). **1 pulo no ar, mais baixo.**
- **Peso:** quando apanha, voa 20% menos.
- **ARMADURA (o que é só dele):** na Trombada (ativo), no preparo da Britadeira tripla e do Terremoto, e no Boliche
  rolando, golpe **leve** não o interrompe nem o empurra; ele leva o dano. Pesado e especial interrompem.
- **Esquiva:** vira bola e rola, com os mesmos tempos de todos.
- Igual a todos: botões, matriz, caixa 48×72, proteções (no máximo 3 acertos garantidos seguidos) e barrinha do SUPER.

## 2. Os 8 golpes da matriz
| Golpe | Entrada | prep | ativo | segura | volta | total | dano | arremesso (ângulo · força + %×por) | papel |
|---|---|---|---|---|---|---|---|---|---|
| **Estocada** (seq. 1) | leve, chão | 7 | 3 | 2 | 10 | **22** | 6% | 10° · 200 + 0,4 (prende, atordoa 20) | a ponteira vai à frente; abre a sequência |
| **Tranco** (seq. 2) | leve de novo | 6 | 3 | 3 | 12 | **24** | 7% | 35° · 750 + 8 | o motor bate de lado; fecha e lança |
| **Fura-teto** | leve ▲ | 6 | 4 | 2 | 10 | **22** | 7% | 85° · 800 + 7 | anti-aéreo |
| **Tremor** | leve ▼, chão | 6 | 3 | 2 | 10 | **21** | 5% | 85° · 450 + 2 (levanta, preso 16) | o tremor pega 1 bloco para cada lado da ponta |
| **Trombada** | leve correndo | 5 | 8 (desliza ~1,5 bloco) | 0 | 15 | **28** | 7% | 20° · 850 + 9 | entra de casco, com armadura no ativo |
| **Rodada** | leve no ar | 4 | 4 | 2 | 8 | **18** | 6% | 55° · 300 + 0,8 | gira a britadeira na frente; a troca no ar |
| **Galochada** | leve ▼ no ar | 5 | 5 | 2 | 9 | **21** | 7% | −70° · 650 + 6 → quica | desce com as 2 galochas em cima |
| **Britadeira tripla** | pesado, chão | 30 (armadura) | 8 (3 batidas) | 4 | 12 / **34 errou** | 54 / 76 | 5 + 5 + 8 = 18% | 45° · 1150 + 13 | o POW dele |
| ↳ **Arrombo** | pesado na segura da Estocada que acertou | **12** | 5 (2 batidas) | 4 | 12 / 34 | 33 | 6 + 8 = 14% | 45° · 1100 + 12 | fecha o combo com o pesado |
| **Bate-estaca** | pesado no ar | 8 | cai até tocar (~30) | 0 | 18 / **26 errou** | — | 16% + onda 4% | −70° · 1050 → quica; a onda levanta (1 bloco) | quebra o caixote em que cair |

- **Pesado:** recarga 66 t (capivara 54, ariranha 42), dividida entre Britadeira, Arrombo e Bate-estaca. Finta,
  INTERROMPIDO! e "só o pesado quebra caixote" como na bíblia.
- **Encadeamentos (da segura de um golpe que acertou):** Estocada → Tranco **ou** Arrombo (garantido, a conferir);
  Tremor → Fura-teto (garantido, a conferir); Fura-teto → pulo (leitura, curta).

### Combos que o jogador vai descobrir
1. Estocada → Tranco: **13%** em 2 acertos, garantido (capivara: 11% em 3).
2. Estocada → Arrombo: **20%**, garantido, gasta o pesado (capivara: 20%, mais rápido).
3. Tremor → Fura-teto → pulo → Rodada / Galochada: começa garantido; no ar é leitura curta (1 pulo baixo).
4. Entrar: Trombada ou Boliche com armadura; ou segurar a Britadeira e trocar golpe com quem vem.

## 3. O kit (tema CASCO)
| Golpe | Entrada | tempo | dano | arremesso | recarga | papel |
|---|---|---|---|---|---|---|
| **▼ Bola de canhão** | especial ▼ | prep 8 (pula curto e enrola) · despenca (~20) · volta 14 | 8% embaixo + onda 4% (1,5 bloco) | −80° quica · a onda levanta 80° | 240 (4 s) | no ar despenca na hora; quebra o caixote em que cair |
| **► Boliche** | especial ► ou sem direção | prep 6 · rola 24 (~5 blocos) · desenrola 14 | 6% cada | 25° · 800 + 7 | 180 (3 s) | atravessa e derruba **todo mundo** na linha; armadura contra leves; não é invencível (≠ esquiva) |
| **▲ Britadeira-foguete** | especial ▲ | prep 4 · 3 quiques de 10 · cai livre | 3 + 3 + 5% | os 2 primeiros prendem; o 3º lança 80° | 180 (3 s) | sobe ~3,5 blocos quicando na britadeira: a volta ao mapa |
| **★ Terremoto** (SUPER) | leve + pesado com a barrinha cheia | prep 24 (armadura) · 3 ondas, uma a cada 12 t · parada 30 | 3 + 3 + 8% | a 3ª lança 80° forte (1000 + 12) | barrinha toda | o chão da tela inteira pula; quem está no ar escapa (tem de pular 3 vezes) |

- Regras do kit iguais às da capivara (`especial_capivara.md` §2): recarga própria e ícone no HUD; no ar, 1 especial
  por pulo; barrinha enche igual.
- **Marretão × Bando × Terremoto:** área curta e forte (18%) · faixa comprida (13%) · a tela toda, mas só no chão e em
  3 ondas (14%): pular na hora certa escapa.
- O Terremoto não quebra blocos (o Marretão quebra).

## 4. O que mudou em relação ao `elenco_bichos.md` (era ideia; aqui vira proposta)
- **Leve ► = Estocada**, como na prancha de design aprovada ("golpe rápido: estocada"). A Trombada do elenco virou o
  golpe correndo, de casco.
- **Sequência de 2, não de 3:** poucos golpes, muito fortes. Os tempos 7/3/2/10 e os 6% do elenco ficaram na Estocada.
- Britadeira tripla 30/8/4/12 · 18% com armadura no preparo: igual ao elenco. O kit segue as ideias do elenco (Bola de
  canhão, Boliche, Britadeira-foguete, Terremoto).

## 5. O vídeo demonstrativo (2026-12-14, APROVADO: "Aprovo")
**Pedido do usuário:** "Aprovo" (a definição acima). Vídeo: `art/out/personagens/tatu_demo.mp4`, 10 cenas contra
capivaras, cada uma em tempo real, em câmera lenta ¼ e em tempo real de novo.

- Gerador: `python3 art/src/personagens/tatu_anim.py` (`log` = só os eventos · `garantias` · `N` = só a cena N ·
  `N t1,t2` = ticks soltos em PNG). Subclasse da `CenaKit`, como o `ariranha_anim.py`; os números moram em `MOV`,
  `EXTRA` e `KIT` até as fichas.
- Cenas: 1 Estocada → Tranco · 2 Estocada → Arrombo · 3 Tremor → Fura-teto → pula → Rodada → Galochada · 4 Trombada
  com armadura (o Cutucão do rival não o para) · 5 Britadeira tripla com armadura no preparo · 6 esquiva em bola por
  baixo da Marretada → Bate-estaca · 7 ▼ Bola de canhão (a bola em um, a onda no outro) · 8 ► Boliche (derruba os
  dois) · 9 ▲ Britadeira-foguete (2 presos subindo junto, o 3º lança) · 10 ★ Terremoto (quem pula escapa da onda).
- **Garantias** (distância de 92 a 160 px × 0 a 150%, o jogador perfeito): Estocada → Tranco 0 falhas · Estocada →
  Arrombo 0 falhas · Tremor → Fura-teto 0 falhas.

### O que o vídeo mudou nos números (tempos e danos da tabela continuam os mesmos)
| O quê | Antes | Agora | Por quê |
|---|---|---|---|
| Estocada: empurrão | 200 + 0,4 | **120 + 0,25** | empurrava o rival para longe do Tranco e do Arrombo |
| 1ª batida (Britadeira tripla e Arrombo) | 150 + 0,3 | **60 + 0,1** (prende) | a 2ª batida não alcançava |
| Tremor: alcance | "1 bloco de cada lado" | da ponta até **94 px à frente** e 34 atrás | no limite de 1 bloco o Fura-teto não alcançava |
| Fura-teto | sobe reto | **sobe na diagonal para a frente** + passo de 26 px | pega quem o Tremor levantou |
| **Terremoto: ondas** | a cada 12 t | **a cada 20 t** (ativo 42) | com 12 t um pulo só escapava das 3 ondas; com 20 t é preciso pular de novo |
| Bola de canhão / Bate-estaca | — | quem levou a queda **não leva a onda** | 1 acerto por alvo |
| Pulo | "mais baixo" | 92% da velocidade da capivara (~85% da altura) | |

## 6. As fichas (2026-12-14, APROVADAS: "Sim e sigamos para o próximo")
`art/out/personagens/fichas_tatu/`, gerador `art/src/personagens/fichas_tatu.py`:

| Página | Golpes |
|---|---|
| `1_sequencia.png` | Estocada · Tranco · Arrombo |
| `2_chao.png` | Fura-teto · Tremor · Trombada |
| `3_ar.png` | Rodada · Galochada · Bate-estaca (acertou e errou) |
| `4_pesado.png` | Britadeira tripla (acertou e errou) |
| `5_kit.png` | Bola de canhão · Boliche · Britadeira-foguete · Terremoto |

- Cada bloco tem a intenção e um desenho por tick, com a fase na barra.
  - A câmera segue o tatu; o tracejado marca o rival encostado (92 px).
  - Vermelho é a caixa de acerto; o anel dourado é a armadura.
- O painel sobrepõe os ticks no lugar real e mostra o caminho da ponta da britadeira, colorido pela fase.
- Ao lado vão os números e as notas de efeito, som e câmera.
- Tudo é gravado da própria `CenaTatu` do vídeo, então tempos e números são exatamente os do vídeo.
  - Para conferir só os tempos: `python3 fichas_tatu.py tabela`.

## 7. Os números: `data/bichos/tatu.json`
- O formato é o do `golpes.json`, mais o que é do tatu:
  - `corpo`;
  - `passo`, `caixa_ponta` e `caixa`;
  - `armadura`;
  - `batidas` (cada batida com o seu acerto);
  - `onda`.
- No kit, `peso` diz se o acerto conta como leve ou pesado. Isso vale para a armadura e a barrinha; não é o botão.
- Os valores foram tirados dos dicionários do `tatu_anim.py`, os mesmos do vídeo e das fichas.
- Nada no jogo nem no `golpes.json`.
