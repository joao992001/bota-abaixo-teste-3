# Ariranha — prancha de design (proposta, 2026-12-14)

O usuário escolheu **aprovar um bicho por vez, começando pela ariranha** ("Prefiro aprovar um por vez, vamos começar
pela ariranha"). Este é o passo 1 do processo de cada bicho: a prancha de design, para aprovar **antes de animar**.

- Prancha: `art/out/personagens/ariranha_prancha.png`
- Gerador: `art/src/personagens/ariranha.py` (`python3 ariranha.py`, a partir de `art/src/personagens/`)
- Papel no elenco: **A RÁPIDA** (`elenco_bichos.md`: Força 2, Rapidez 5, Alcance 1, Peso 2, Mobilidade 5).
- **Nada no jogo**, nem no `golpes.json`.

## 1. O desenho proposto
| Parte | Ariranha | Por quê |
|---|---|---|
| Corpo | comprido e fino, ~85 px (capivara ~92) | a menor e mais leve do elenco; silhueta oposta à do barril da capivara |
| Cabeça | redonda e chata, focinho largo, nariz grande, bigodes | lê "ariranha" e não "capivara" de longe |
| Pelo | chocolate escuro, **mancha creme na garganta** e no queixo | marca da ariranha de verdade (cada uma tem a sua) |
| Rabo | de remo: grosso na base, largo no meio, fino na ponta | parado, ela se apoia nele (de pé como uma "sentinela") |
| Cor do jogador | **bandana** com nó e 2 pontas que voam + colete curto da obra (2 faixas) + capa do cabo das chaves | a bandana mostra a velocidade; o colete é o uniforme da equipe |
| Mãos e pés | luva da obra (igual à capivara); pé descalço de nadadora, com membrana | a luva faz as chaves lerem; o pé diferencia |
| Arma | **2 chaves inglesas pequenas**, uma em cada mão; a boca aberta na ponta faz ler "chave" até no tamanho 1× | golpes curtos e rápidos |
| Olhos e rostos | o mesmo olhão do design C; as mesmas 8 expressões; presinha no canto da boca | mesma família visual da capivara |

**Poses-chave (10, mesmos nomes da capivara):**
- parado em pé, as duas chaves na frente do peito;
- corrida deitada, de corpo comprido, como bicho de rio (as chaves vão e voltam com os braços);
- pulo de braços abertos;
- queda de braços para cima;
- pouso agachado;
- golpe rápido = estocada com uma chave;
- pesado = as duas chaves atrás e depois em **X** na frente;
- **esquiva = deslize de barriga**.

## 2. Para o usuário decidir
1. Bandana (proposta) ou capacete, como a capivara?
2. Pé de nadadora (proposta) ou bota de obra?
3. Duas chaves inglesas: aprova?
4. Nome: a decidir (como o da capivara).

## 3. Como foi feito (para a próxima conversa)
- **Mesmo esqueleto da capivara.** O `ariranha.py` troca só as formas e as cores. O `with vestida():` troca, dentro do
  `capivara.py`, estas partes; fora do `with`, volta a ser a capivara:
  - formas `TORSO`, `HEAD`, `RIG`, `GRIPS`;
  - cores do pelo;
  - funções `head_svg`, `torso_svg`, `tool_svg`;
  - ganchos `ESTILO`: mão, pé e rabo.
- Use `ariranha.draw(pose, cor)`. As poses ficam em `ariranha.POSES`.
- **Dois ganchos novos no `capivara.draw`.** Eles não mudam a capivara: a prancha oficial dela saiu idêntica, pixel
  por pixel.
  - `tool2=(x, y, ângulo)`: a mão de trás segura uma 2ª ferramenta. Ela fica atrás do corpo; com `tool2_front`, fica
    na frente.
  - `ESTILO["rabo"](pose, T, cor)`: desenha o rabo atrás de tudo. A pose diz `rabo=((meio), (ponta))`, em px de jogo.
- **Alcance da mão: 17,5 px a partir do ombro.** Se passar, o desenho avisa "mão não alcança". Calcule o ombro com
  `lean`/`sq`/`dy` antes de escolher a pegada.
- **Armadilha:** se uma pose deixa o pé longe demais do quadril, a perna estica e o pé gira para baixo do chão. No
  deslize, os pés ficam para trás com o ângulo ~170°, sola para cima.

## 4. Próximo passo
Com a prancha aprovada:
1. Definir a ariranha: os 8 golpes da matriz e o kit (ideias: ▼ Escorregão de barriga, ► Zigue-zague, ▲ Cambalhota
   dupla, ★ O Bando), com tempos em ticks.
2. Vídeo tick a tick, contra a capivara.
3. Fichas e depois os números.

Cada passo vai para aprovação, um por vez (`docs/manuais/combate_animacao.md` §7).
