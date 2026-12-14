# Tamanduá-bandeira — design (roupa C · TOPÓGRAFO escolhida, 2026-12-14; prancha em §3)

**Pedido do usuário:** com o tatu pronto em vídeo ("Sim e sigamos para o próximo"), o próximo é o **tamanduá**, o 4º
bicho (`elenco_bichos.md` §5). Este é o passo 1 do processo de cada bicho (`combate_animacao.md` §7): o desenho, para
aprovar **antes de animar**.

- Prancha: `art/out/personagens/tamandua_roupas.png`.
- Gerador: `python3 art/src/personagens/tamandua.py roupas`. Com `teste`, sai uma folha rápida.
- Papel no elenco: **O LONGO ALCANCE**. Força 3, Rapidez 2, Alcance 5, Peso 3, Mobilidade 2 (8,5 blocos/s).
- **Nada no jogo.**

## 1. O desenho (igual nas 3 roupas)
| Parte | Tamanduá | Por quê |
|---|---|---|
| Cabeça | crânio pequeno + **focinho em tubo** comprido, narizinho preto na ponta, orelha pequena e redonda | o tubo lê "tamanduá" até no 1× |
| Ombro | **faixa preta de borda branca** da garganta até um bico nas costas | é a marca do tamanduá-bandeira |
| Braços | claros, com a **pulseira preta** no punho; luva sem dedo com **2 garras** escuras | "língua e garra" é o tema do kit |
| Rabo | **rabo-bandeira**: pluma grande de pelo comprido, atrás de tudo | o nome do bicho |
| Arma | **picareta de cabo comprido** (bico curvo + pá; fita na cor do jogador nas 2 pegadas) | o alcance dele; fisga e puxa |
| Boca | pequena na ponta do tubo; gritando, sai a **língua comprida** | a "Linguada" do kit |
| Tamanho | 92 px com o capacete, como a ariranha; mais comprido (rabo + focinho) | mesma hitbox 48×72 |

Mesmo esqueleto, botões e hitbox da capivara (`with vestido()`, como o tatu). A cor do jogador vai no capacete, na
roupa da frente e na fita do cabo.

## 2. As 3 roupas
| | A · Valeteiro (recomendo) | B · Sinaleiro | C · Topógrafo |
|---|---|---|---|
| Cabeça | capacete de aba total com faixa refletiva e adesivo; lenço no pescoço | capacete com 2 faixas; apito no pescoço | capacete com faixa; óculos escuros de sol |
| Tronco | camiseta com costuras; cinto de couro com a trena e o cantil | camisa com bolso e caneta; cinto refletivo; raquete PARE/SIGA e 2 bandeirinhas atrás | polo com gola; rádio com antena e trena de fita no cinto |
| Pernas e pés | brim, joelheira de couro, faixa na canela · botina | faixa na coxa e na canela · bota preta de bico de aço | cargo caqui com bolso e faixa · botina de bico de aço |
| Por quê | a picareta é de quem cava vala; o tamanduá cava (▼ Formigueiro) | trocadilho com "bandeira": manda parar e seguir de longe | mede a obra de longe (o longo alcance) |

Nenhuma das 3 usa o colete de 2 faixas da capivara (a decisão do colete continua em aberto, sem mudança).

## 3. Roupa escolhida: C · TOPÓGRAFO ("C") e a prancha de design
- `ROUPA = ["topografo"]` no `tamandua.py`. O corpo não recebeu pedido de mudança.
- Prancha: `art/out/personagens/tamandua_prancha.png`, gerada com `python3 art/src/personagens/tamandua.py prancha`.
  - Parado apoiado na picareta, com a régua de 92 px.
  - 8 rostos; no grito sai a língua.
  - As 10 poses-chave.
  - 4 jogadores, lado a lado com os outros 3 (com a hitbox) e o tamanho de jogo.
- **Esquiva própria (proposta):** ele agacha e se cobre com o rabo-bandeira, como o tamanduá dorme, e escorrega para
  trás. Na pose `esquiva` (`rabo_frente`) o rabo é desenhado por cima do corpo.
- **Golpe rápido = Fisgada:** a picareta vai reta à frente e o bico fisga (`elenco_bichos.md` §2: 6/3/2/9, alcance
  66–146 px).

## 4. Aprovado ("Aprovo, pode seguir com os golpes")
Prancha e esquiva aprovadas. Golpes em `golpes_tamandua.md`.

## 5. Próximo passo (antigo)
Aprovadas a prancha e a esquiva: a definição dos golpes, com os 8 da matriz e o kit ▼ Formigueiro · ► Linguada ·
▲ fisga a beirada · ★ Abraço (`elenco_bichos.md` §4). Modelo: `golpes_tatu.md`.
