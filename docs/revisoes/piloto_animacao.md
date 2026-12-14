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

## Refino 1 (2026-12-14): sobreposição e traço
O usuário aprovou a direção e pediu para corrigir a sobreposição e o traço.

**Sobreposição.** Tinha três causas:
1. **Nada separava os corpos.** Depois da esquiva, a Rosa terminava a 44 px do Azul e atacava dali.
   - Agora há uma **caixa de empurrão**, como nos jogos de luta: no chão, quem fica mais perto que a distância de corpo é afastado até 4 px por tick, metade para cada um.
   - Ela não age na esquiva, que continua atravessando, nem na congelada.
2. **O passo do golpe parava a 40 px.** Agora para a **88 px**, a largura da capivara desenhada.
   - É o mesmo número da caixa de empurrão: `G_ENCOSTA`, exportado como `encosta_px` e `empurra_vel`.
3. **Quem apanhava ficava a congelada inteira na pose de antes,** já virada para o atacante, com a marreta por cima da Rosa. Agora ele já entra na pose de "apanhando" no tick do acerto.

**Traço.**
- Começa no 1º tick ativo, e não no preparo.
- Aparece já no impacto e fica parado durante a congelada.
- Virou um "swoosh" da altura da cabeça da marreta: grosso na marreta, afinando até uma ponta. Antes era uma fita fina que parecia um risco solto.
- Não passa por baixo do chão.

**Conferido:**
- a prova estrita das 4 rotas passa no animatic, com limite em 92 px;
- `--so=combate2` passou na Godot, com 0 falhas;
- as 7 cenas têm os mesmos golpes e acertos de antes; só a esquiva da cena da Roda mudou 1 tick;
- os quadros foram vistos no mp4.

**Falta no jogo (quando o combate entrar):** o `robot.gd` já lê `encosta_px`, mas ainda não tem a caixa de empurrão.

## O que ainda quero refinar (honesto)
- **No impacto, o focinho de quem bate ainda encosta em quem apanha.** É contato, não fusão.
- **A estrela do Revés** nasce baixa, perto do pé, porque fica no ponto de contato da caixa.
- **O cenário ainda é simples:** fábricas chapadas, sem as máquinas do canteiro.
- **Sem som.**

## Próximo passo
O usuário aprova a direção ou aponta o que mudar. Depois:
1. refinar esta cena até ficar perfeita;
2. os outros golpes e as 7 cenas, no mesmo padrão;
3. só então, o jogo.
