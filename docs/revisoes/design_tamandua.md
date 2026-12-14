# Tamanduá-bandeira — 3 roupas DA OBRA (PROPOSTA, 2026-12-14)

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

## 3. Próximo passo
O usuário escolhe a roupa → prancha de design com as 10 poses e os rostos (modelo `tatu.py prancha`) e a esquiva
própria → definição dos golpes.
