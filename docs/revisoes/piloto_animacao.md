# Piloto da animação de combate · sequência (2026-12-14)

Pedido do usuário: não colocar nada no jogo agora; refinar o combate e principalmente as ANIMAÇÕES no vídeo, com o
visual de verdade. **Proposta para aprovação.**

## O que é
| Peça | Arquivo | Como refazer |
|---|---|---|
| Vídeo (12 s, 1920×1080, 60 quadros/s) | `art/out/personagens/piloto_sequencia.mp4` | `python3 art/src/personagens/piloto.py` (~2 min) |
| Quadros soltos para conferir | `art/out/personagens/piloto/` | `python3 art/src/personagens/piloto.py 38,45,53` |

- **A cena é a 1 do animatic da C2:**
  - Azul cutuca;
  - Rosa esquiva atravessando e pune pelas costas: Cutucão → Batida → Revés.
- **A ordem do vídeo:** tempo real, depois a troca em câmera lenta ¼, depois o tempo real de novo.
- **A luta é a mesma simulação aprovada na C2,** com as regras de `golpes.json`, tick a tick. Só o desenho mudou.

## O que mudou em relação ao vídeo da C2
1. **Personagem:** a capivara aprovada (papel e giz, refino 1), com 1 desenho por tick, no lugar do boneco-palito.
2. **Expressões:**
   - esforço e grito em quem bate;
   - susto e "apanha" em quem leva;
   - esquiva com o rosto de mergulho.
3. **Efeitos da bíblia (§7 e §8):**
   - o traço do golpe é uma fita de papel, fina no rabo e grossa na ponta, com borda na cor do jogador. O Revés vira uma meia-lua;
   - estrela e raios no acerto; o Revés ganha estrela maior e lascas;
   - clarão branco na congelada, depois silhueta creme enquanto preso;
   - encolhe 2 ticks; tremor de tela;
   - o lançado gira com o rastro na cor do jogador;
   - "+3%" sobe do acerto, e só o último fica na tela.
4. **Câmera:** mais perto (a capivara com ~420 px), sobe quando alguém voa.
5. **Cenário do canteiro:** céu, fábricas ao fundo com paralaxe, laje com juntas.

## O que eu vi e ainda quero refinar (honesto)
- **Os dois se sobrepõem demais na sequência.**
  - O passo do golpe para a 40 px do rival, distância medida no corpo de teste (48 px de largura).
  - A capivara desenhada é mais larga que isso, então a Rosa cobre metade do Azul nos acertos.
  - Proposta: o passo parar mais longe, ou quem apanha deslizar mais. É um número em `golpes.json`; a prova dos combos roda de novo.
- **O começo do traço da Batida e do Revés** aparece como um risco atrás da cabeça, no último tick do preparo.
- **A estrela do Revés** nasce baixa, perto do pé, porque fica no ponto de contato da caixa.
- **O cenário ainda é simples:** fábricas chapadas, sem as máquinas do canteiro.
- **Sem som.**

## Próximo passo
O usuário aprova a direção ou aponta o que mudar. Depois:
1. refinar esta cena até ficar perfeita;
2. os outros golpes e as 7 cenas, no mesmo padrão;
3. só então, o jogo.
