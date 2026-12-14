# Arena de teste do combate — plano (2026-12-14)

**Pedido do usuário:** pôr os 4 bichos no jogo, num ambiente de teste completo, numa mini fase de plataforma de luta
(3 níveis, aberta, sem destruição, sem spells, sem engenhoca, sem modificação de fase). Tudo **do zero**, na direção de
arte nova (adesivo). O jogo antigo fica como está. Objetivo: **lapidar o combate**; depois decidir o que aproveitar do antigo.

## Regras desta frente
- **Isolado:** modo novo `ARENA DE TESTE` em `game/arena/`. Não usa `robot.gd`, `canteiro`, peças, itens nem `.lvl`.
  Do antigo só entra a camada de entrada (`PlayerInput`, quem é qual controle) e a fonte. Nada do antigo é apagado.
- **Números em `data/`:** mapa em `data/arena_teste/mapa.json`; corpo e golpes de cada bicho em `data/bichos/<id>.json`
  (o tatu já tem; capivara, ariranha e tamanduá ganham o seu, tirados dos números aprovados nos vídeos).
- **Mesma simulação dos vídeos:** o lutador da Godot roda por tick (60/s) com as mesmas regras do `animatic.py`/`kit_anim.py`
  (buffer de 8 ticks, preso, sem controle, lançado, proteção). O vídeo aprovado é o gabarito: a mesma entrada tem de dar
  o mesmo resultado.
- **Desenho:** os quadros vêm dos mesmos desenhos Python dos vídeos (pré-renderizados em PNG por pose). Nada redesenhado.

## Etapas (cada uma: commit + push + o que o usuário vê)
1. **Prancha do mapa** — `art/src/cenarios/arena_teste.py` → `art/out/cenarios/arena_teste_prancha.png`. *Entregue; aguarda aprovação.*
2. **Esqueleto jogável** — modo novo no menu; mapa (laje sólida, 2 andaimes e viga atravessáveis, descer com ▼);
   4 bichos andando, pulando (1 pulo no ar; ariranha 2), caindo, nocaute e volta; câmera que enquadra todos. Formas simples
   até o mapa ser aprovado.
3. **Arte no jogo** — camadas do mapa (`arena_teste.py camadas`) e quadros de movimento dos 4 bichos (parado, corre, pulo, queda, pouso).
4. **Combate** — golpes leves/pesados/aéreos e esquiva de cada bicho, com acerto, empurrão, porcentagem e lançamento; depois o kit (▼ ► ▲ ★).
5. **Ferramentas de lapidar** — mostrar caixas de acerto, câmera lenta, boneco de treino, trocar de bicho na hora, ler números de novo sem reiniciar.

## Mapa (data/arena_teste/mapa.json)
| Nível | O quê | Tipo | Largura | Altura |
|---|---|---|---|---|
| 1 | laje do prédio em obra | sólida | 18 blocos | 0 |
| 2 | 2 andaimes de tábua | atravessável | 4 blocos cada | 3 blocos acima |
| 3 | viga pendurada na grua | atravessável | 6 blocos | 6 blocos acima |

Pulo ≈ 3,9 blocos (tatu ≈ 3,5): todos sobem um nível com 1 pulo. Nocaute: sair do retângulo `ko`.
