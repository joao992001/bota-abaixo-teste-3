# Design da capivara, da marreta e do acerto — 3 propostas (2026-12-14)

> **DECIDIDO (2026-12-14): o usuário escolheu a C (Adesivo)** — "com certeza o C, amei a ideia". Aplicada como padrão do
> piloto (`PILOTO_LOOK` padrão = C; `atual` = o desenho de antes) e na prancha oficial `capivara_prancha.png`. Ver
> "Aplicação da C" no fim. A e B ficam guardadas em `visual.py`.

Pedido do usuário: a animação e os movimentos estão aprovados ("não tenho como contestar"). Falta **estilo** no desenho
da capivara, da marreta e do efeito do acerto. **Só o desenho muda.** Poses, tempos, caixas e combos continuam iguais.

## Entregas
- Prancha: `art/out/personagens/design_capivara.png`. Tem o ATUAL e as propostas A, B e C, cada uma com:
  - corpo;
  - 4 rostos;
  - marreta;
  - acerto leve e acerto pesado, tick a tick;
  - todas em tamanho de jogo (1×).
- Mesma luta, mesmos ticks:
  - `art/out/personagens/design_em_cena.png`: cena 2, Rosa acerta Batida e Emenda no Azul;
  - `art/out/personagens/design_4looks.mp4`: a cena 2 inteira nas 4 versões, lado a lado (2×2), com câmera lenta.
- Código:
  - `art/src/personagens/visual.py`: as 3 propostas, os efeitos e a prancha;
  - ganchos `capivara.ESTILO`, que vazios mantêm o desenho aprovado igualzinho (SVG conferido byte a byte);
  - `PILOTO_LOOK=A|B|C` no `piloto.py`.

## Diagnóstico do atual
1. **O capacete grande esconde a cabeça chata.** A cabeça chata é a marca da capivara. Com o capacete, ela lê como
   urso ou hamster.
2. **Tudo no mesmo marrom.** Pelo, braço, pata e cabo da marreta têm o mesmo tom. Quando o braço passa na frente do
   corpo, ele some.
3. **O olho é genérico.** É redondo e arregalado. A capivara "de boa", de olho caído, não aparece. Também não há
   sobrancelha, que é o que mais faz um rosto atuar.
4. **A marreta é pequena e cinza.** Não tem identidade nem a cor do jogador.
5. **O acerto é fraco.** É uma estrela amarela fina com riscos brancos, e o leve e o pesado quase não se diferenciam.
   Quem apanha vira um fantasma branco ou creme durante toda a congelada, e o desenho dele some.

## As 3 propostas (dá para misturar)
| | Capivara | Marreta | Acerto | Quem apanha |
|---|---|---|---|---|
| **A · Peão** (papel e giz, evolução) | capacete pequeno no alto (aparece a cabeça chata e a orelha), olho calmo com pálpebra e sobrancelha, luva e bota de obra, colete com 2 faixas | aço chanfrado maior, faixa pintada e fita na cor do jogador | estouro de papel recortado em 3 camadas (cor de quem bateu, amarelo, creme), confete, riscos de giz; o pesado tem anel de choque | clarão branco só nos 3 primeiros ticks; depois aparece o desenho dele, desbotado e com borda de papel |
| **B · Beira-rio** (mais bicho, ref6 + ref1/ref2) | óculos de proteção na testa (elástico na cor), olho de bolinha, jardineira na cor do jogador | pedra amarrada com corda na cor (como a dos robôs do usuário) | nuvem de poeira redonda marrom, lascas, brilhos de 4 pontas; o pesado tem clarão em camadas com fumaça escura | pisca NA COR DE QUEM BATEU (dá para ver na hora quem acertou quem) |
| **C · Adesivo** (mais perto do UCH) | borda creme de adesivo em volta do boneco, olhão, capacete com as orelhas saindo por furos | marretão de listras de obra na cor do jogador | balão de quadrinho com a palavra do golpe (PÁ!, TUM!, CRÁS!…) e linhas de impacto | silhueta de tinta escura por 3 ticks (quadro de impacto) |

## O que precisa de OK porque mexe no plano aprovado
- **"Quem apanha"** muda a bíblia §7, que hoje diz: clarão branco na congelada e silhueta creme enquanto está preso.
- **O rastro do golpe** muda a bíblia §8 nas propostas B e C:
  - B: fita creme com borda na cor do jogador e poeira;
  - C: borrão em 3 tiras.
- **A marreta nova é cerca de 20–30% maior que a caixa de acerto atual.** Se for escolhida, a caixa deve crescer
  junto, para o desenho não mentir. Isso mexe em `golpes.json` e exige rodar as garantias. (Conferido depois, para a
  C: o marretão cabe na caixa de sempre, com a folga de 4 px; nada mudou nos dados.)
- **A borda de adesivo (C)** muda o estilo "sem contorno". A borda não é preta: é um recorte creme.

## Limites
- Os rostos de expressão rara foram feitos rápido: tonto, eliminado e vitória.
- O efeito do choque de marretas (CLANG) e o da onda do Pilão ainda não têm versão nova.
- O jogo (Godot) não foi tocado.

## Aplicação da C (2026-12-14)
- A C virou o padrão do piloto. As 7 cenas foram refeitas em C, com o atual em cima e a C embaixo, na mesma luta e no
  mesmo tick: `art/out/personagens/design_c_7cenas_antes_depois.mp4`.
- A prancha oficial da capivara foi refeita em C: `art/out/personagens/capivara_prancha.png`
  (`python3 art/src/personagens/visual.py`).
- Completado nesta etapa:
  - as orelhas que saem do capacete balançam atrasadas (valor `ear` da pose);
  - o choque de marretas tem um balão de metal "CLANG!" com faíscas, no lugar do texto vermelho;
  - a poeira virou nuvem de desenho, creme com sombra.
- **A marreta não mexeu nos dados.** A cabeça do marretão foi centrada na caixa de acerto (x 37). O desenho cabe dentro
  da caixa de sempre, que é a cabeça de ferro mais 4 px de folga. `golpes.json` e `golpes_quadros.json` não mudaram.
- A bíblia foi atualizada nas §7 e §8, com uma nota do design C. O `estilo_visual.md` ganhou uma linha no topo: o
  personagem é recortado como adesivo.
- **Ainda sem versão em C:** a onda do Pilão, que não aparece em nenhuma das 7 cenas. **Ainda não foi para o jogo
  (Godot):** o usuário pediu nada de combate no jogo por enquanto.
