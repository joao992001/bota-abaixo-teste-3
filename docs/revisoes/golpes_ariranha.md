# Ariranha — os golpes (definição + vídeo demonstrativo, PROPOSTA, 2026-12-14)

**Pedido do usuário:** "aprovo, pode começar a definir os golpes da ariranha" (a prancha de design, com as 2 chaves
inglesas, foi aprovada). Este é o passo 2 do processo do bicho (manual `combate_animacao.md` §7): os 8 golpes da matriz
e o kit, em ticks.

- Prancha: `art/out/personagens/golpes_ariranha.png`. Cada golpe aparece em 3 quadros (preparo · ativo · resultado),
  contra uma capivara, com a linha do tempo.
- Gerador: `python3 art/src/personagens/golpes_ariranha.py`. Use `quadros` para ver só os quadros soltos.
  - A prancha é grande: renderize com `SVG_TIMEOUT=240000`.
- **Números de partida.** O vídeo tick a tick confere tudo, inclusive os combos garantidos, e só depois eles viram
  número fixo.
- **Nada no jogo**, nem no `golpes.json`.

## 1. Quem ela é (atributos do `elenco_bichos.md`)
**A RÁPIDA:** entra e sai, faz combos de golpes fracos e persegue no ar.
- **Atributos:** Força 2 · Rapidez 5 · Alcance 1 · Peso 2 · Mobilidade 5 (a capivara tem 3 em tudo).
- **Corrida:** 11 blocos/s (capivara 9).
- **Pulos no ar:** 2 (capivara 1).
- **Peso:** leve; quando apanha, voa 15% mais longe.
- **Alcance dos golpes:** curto, 24–60 px do centro do corpo (capivara 42–91).
- **Esquiva:** deslize de barriga, com os mesmos tempos de todos.
- **Igual a todos os bichos:**
  - os botões, a matriz da bíblia e a caixa 48×72;
  - as proteções: no máximo 3 acertos garantidos seguidos, e ser lançado devolve a esquiva aérea;
  - a barrinha do SUPER.

## 2. Os 8 golpes da matriz
| Golpe | Entrada | prep | ativo | segura | volta | total | congela | atordoa | dano | arremesso (ângulo · força + %×por) | papel |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **Beliscão** (seq. 1) | leve, chão | 2 | 1 | 2 | 3 | **8** | 2 | 12 | 2% | 10° · 120 + 0,25 | abre a sequência (chave da frente) |
| **Beliscão** (seq. 2) | leve de novo | 2 | 1 | 2 | 3 | **8** | 2 | 12 | 2% | 10° · 120 + 0,25 | segura o alvo (chave de trás) |
| **Catraca** (seq. 3) | leve de novo | 3 | 2 | 3 | 6 | **14** | 3 | lança | 4% | 35° · 600 + 7,5 | as duas chaves giram juntas; fecha e afasta |
| **Alavanca** | leve ▲ | 3 | 2 | 2 | 6 | **13** | 3 | lança | 4% | 85° · 700 + 6,5 | anti-aéreo; abre a perseguição (2 pulos no ar) |
| **Rabada** | leve ▼, chão | 2 | 2 | 2 | 5 | **11** | 2 | 14 | 3% | 85° · 400 + 1,6 (levanta) | o rabo varre baixo e pega **dos dois lados** |
| **Torpedo** | leve correndo | 2 | 8 (desliza ~2 blocos) | 0 | 10 | **20** | 3 | lança | 4% | 20° · 800 + 8 | mergulha de cabeça com as 2 chaves; chega de longe |
| **Moinho** | leve no ar | 2 | 4 | 2 | 5 | **13** | 2 | 12 | 3% | 65° · 180 + 0,4; ela **paira 10 t** | cambalhota com as chaves abertas; troca no ar |
| **Prego** | leve ▼ no ar | 4 | 4 | 2 | 7 | **17** | 3 | lança | 4% | −75° · 600 + 5 → quica | as 2 chaves descem juntas; derruba de cima |
| **Chave dupla** | pesado, chão | 16 | 3 | 4 | 7 acertou / **22 errou** | 30 / 45 | 5 | lança | 10% | 40° · 950 + 11,5 | as chaves atrás e depois em X; o POW dela |
| ↳ **Arremate** | pesado na segura do 2º Beliscão que acertou | **6** | 3 | 4 | 7 / 22 | 20 | 5 | lança | 10% | 40° · 950 + 11,5 | fecha o combo com o pesado |
| **Tesourada** | pesado no ar | 10 (freia no ar) | 3 | 4 | 10 / 18 | 27 | 5 | lança | 9% | 45° · 900 + 10 | abre as chaves e fecha como tesoura na frente |

- **Pesado:**
  - recarga de 42 t (a capivara tem 54), dividida entre a Chave dupla, o Arremate e a Tesourada;
  - mesmas regras da bíblia: finta, INTERROMPIDO! e só o pesado quebra caixote;
  - a Tesourada quebra o caixote que acertar. Ela **não cai** como o Pilão da capivara: é o golpe forte da perseguição
    no ar.
- **Nos encadeados há passo à frente,** como na capivara. Com alcance curto, o passo é necessário. O tamanho de cada
  passo sai do vídeo.

### Encadeamentos (só da SEGURA de um golpe que acertou)
| Da segura de… | pode sair | situação |
|---|---|---|
| Beliscão 1 | Beliscão 2 | garantido (a conferir no vídeo) |
| Beliscão 2 | Catraca **ou** Arremate | garantido (a conferir) |
| Rabada | Alavanca | garantido (a conferir) |
| Moinho | Prego | garantido (a conferir) |
| Alavanca, Moinho | pulo / os 2 pulos no ar | perseguição: **leitura** |

### Combos que o jogador vai descobrir
1. Beliscão → Beliscão → Catraca: **8%**, garantido.
   - Encadeado, leva 24 t; o da capivara leva 35 t e dá 11%.
2. Beliscão → Beliscão → Arremate: **14%**, garantido, e gasta o pesado. O da capivara, com a Emenda, dá 20%.
3. Rabada → Alavanca → pulo → Moinho → pulo → Moinho → Prego.
   - Começa garantido e vira leitura no ar.
   - É a assinatura dela: com 2 pulos no ar, persegue mais longe que qualquer um.
4. Zigue-zague: entra, bate duas vezes e sai. Torpedo de longe e corre atrás.

**Comparação com a capivara:**
- os combos da ariranha dão menos dano por combo e lançam menos;
- em troca, ela começa mais vezes: é mais rápida, corre mais e pune de longe com o Torpedo;
- a fraqueza dela é ser leve: quando apanha, voa longe.

## 3. O kit (tema: RIO e BANDO)
| Golpe | Entrada | prep | ativo | volta | dano | arremesso | recarga | papel |
|---|---|---|---|---|---|---|---|---|
| **▼ Berro** | especial ▼ | 6 (enche o peito) | 4: onda em volta, raio ~88 px, **dos dois lados** | 12 | 3% | 30° fraco · 550 + 3 (empurra) | 240 (4 s) | o "sai de perto" de quem é leve |
| **► Zigue-zague** | especial ► ou sem direção | 4 | ida 8 (18 px/t, atravessa o rival) + vira 2 + volta 8 | 10 | 2 + 4% | a ida prende (atordoa 14); a volta lança 65° médio | 150 (2,5 s) | ENTRA E SAI: termina onde começou |
| **▲ Cambalhota dupla** | especial ▲ | 3 | 2 cambalhotas de 9 t, sobe ~3 blocos | cai livre (pode atacar e esquivar) | 2 + 4% | a 1ª prende; a 2ª lança 80° | 180 (3 s) | subir; voltar ao mapa |
| **★ O Bando** (SUPER) | leve + pesado juntos, com a barrinha cheia | 20 (berra; a faixa à frente pisca) | 24: 3 ariranhas da família atravessam a faixa a 24 px/t, uma a cada 8 t | 30 (parada) | 3 + 3 + 7% | as 2 primeiras prendem e arrastam; a mãe lança 35° forte (1000 + 12) | gasta a barrinha toda | faixa comprida no chão dela; quem pula escapa |

**Regras do kit** (as mesmas da capivara, `especial_capivara.md` §2):
- Os especiais não usam a barrinha: cada um tem recarga própria e um ícone no HUD.
- **No ar, 1 especial por pulo,** de volta ao pousar.
  - O Zigue-zague no ar vai e volta reto, sem cair.
  - O Berro no ar para a queda durante a onda.
- **O Bando:**
  - a família toda usa capacete, na cor do jogador;
  - no preparo, ela não para se levar golpe; leva o dano;
  - não quebra blocos (o Marretão quebra);
  - por enquanto, só no chão.
  - **Marretão × Bando:**
    - o Marretão é área curta e forte: 3 blocos, 18%;
    - o Bando é uma faixa longa e mais fraca (13%), e dá para escapar pulando.
- A barrinha enche igual à da capivara: leve +10, pesado +20, especial que acerta +10, apanhar +5.

## 4. O que mudou em relação ao `elenco_bichos.md` (era ideia; aqui vira proposta)
- **▼ Berro no lugar do "Escorregão de barriga".** A esquiva aprovada dela já é um deslize de barriga, e os dois
  ficariam iguais. O berro alto é marca da ariranha de verdade e chama o Bando.
- **Beliscão encadeia 3×, não 4×.** A bíblia (§5) garante no máximo 3 acertos seguidos. O "combo longo" dela vem dos
  2 pulos no ar (rota 3), sem quebrar a proteção.
- Os tempos do Beliscão (2/1/2/3, 2%) e da Chave dupla (16/3/4/7, 10%) são os do elenco.

## 5. Vídeo demonstrativo (2026-12-14)
**Pedido do usuário:** "É melhor um vídeo demonstrativo dele usando as habilidades." A ariranha (Azul) usa os 8 golpes
e o kit contra capivaras, em 8 cenas. Cada cena passa em tempo real, depois em câmera lenta ×¼, depois em tempo real
de novo.

- Vídeo: `art/out/personagens/ariranha_demo.mp4`.
- Gerador: `python3 art/src/personagens/ariranha_anim.py`. Ele estende a `CenaKit`, sem mexer em `animatic.py`, `piloto.py`
  nem `kit_anim.py`. Comandos:
  - `… log`: quem acerta o quê, em que tick;
  - `… garantias`: a prova dos combos;
  - `… N`: uma cena só;
  - `… N t1,t2`: ticks soltos.
- **As cenas:**
  1. Beliscão → Beliscão → Catraca;
  2. Beliscão → Beliscão → Arremate;
  3. Rabada → Alavanca → 2 pulos no ar → Moinho → Prego;
  4. Torpedo de longe → Tesourada no ar;
  5. ▼ Berro contra 2 capivaras, uma de cada lado;
  6. ► Zigue-zague;
  7. ▲ Cambalhota dupla;
  8. ★ O Bando. A capivara bate no preparo, e ela leva o dano sem parar ("NÃO PARA!").
- **Tempos, dano e arremesso: todos iguais aos das tabelas §2 e §3.** O vídeo não mudou nenhum.

**Garantias** (`garantias`: o 1º golpe acerta em todas as distâncias e de 0 a 150%, e o resto tem que entrar):

| Rota | casos em que o 1º acerta | falhas |
|---|---|---|
| Beliscão → Beliscão → Catraca | 128 | 0 |
| Beliscão → Beliscão → Arremate | 128 | 0 |
| Rabada → Alavanca | 96 | 0 |
| Moinho → Prego (rival no chão / no ar) | 352 / 352 | 0 / 0 |

**O que o vídeo precisou acrescentar** (a definição deixava para o vídeo, ou o combo falhava sem isso):
- **Passo à frente nos encadeados**, em px por tick. Ele para quando encosta no rival.
  - Beliscão 1: 3 + 3.
  - Beliscão 2: 4 + 5 + 4.
  - Catraca: 4 + 5 + 4.
  - Alavanca: 4 + 5 + 5. Com menos, a Rabada → Alavanca errava a 90 px.
  - Chave dupla: 5 + 5 + 3, no fim do preparo.
  - Arremate: 4 + 5 + 5 + 3.
- **Prego avança 240 px/s** no preparo e no mergulho. Sem isso, o Moinho → Prego errava sempre: o rival voa para a
  frente e o Prego descia atrás dele.
- **Cambalhota dupla avança 150 px/s** e leva junto o rival preso na 1ª cambalhota. Sem isso, a 2ª errava.
- **Torpedo:** desliza a 1000 px/s e freia 45 a cada tick; percorre cerca de 2 blocos.
- **Rabada e Berro lançam para longe dela, dos dois lados.** Antes, quem estava atrás voava para cima dela.
- **Distância mínima entre os corpos:** 90 px entre a ariranha e a capivara. Com menos, os rostos se sobrepunham.

**Limites:**
- As capivaras só apanham, não reagem.
- Não há paredes, plataformas nem som.
- A perseguição no ar depois da Alavanca é leitura, não combo garantido: a proteção (3 acertos) solta o rival, e a
  cena mostra o jogador acertando a leitura.

## 6. Próximo passo (manual §7)
Aprovado o vídeo:
1. Fichas dos golpes dela, uma por golpe, com um desenho por tick, como as do `coreografia.py`.
2. Números em `data/bichos/ariranha.json`.
3. Só então o jogo, quando o usuário liberar.
