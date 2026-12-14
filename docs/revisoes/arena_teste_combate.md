# Arena de teste do combate — plano (2026-12-14)

**Pedido do usuário:** pôr os 4 bichos no jogo, num ambiente de teste completo, numa mini fase de plataforma de luta
(3 níveis, aberta, sem destruição, sem spells, sem engenhoca, sem modificação de fase). Tudo **do zero**, na direção de
arte nova (adesivo). O jogo antigo fica como está. Objetivo: **lapidar o combate**; depois decidir o que aproveitar do antigo.

## Regras desta frente
- **Isolado:** modo novo `ARENA DE TESTE` em `game/arena/` (menu principal → ARENA DE TESTE). Não usa `robot.gd`,
  `canteiro`, peças, itens nem `.lvl`. Nada do antigo é apagado.
- **Pode reaproveitar do antigo (usuário, 2026-12-14):** o HUD (adaptado, com as barras de habilidade), os mesmos
  botões do controle com funções novas e o resto que servir, no jeito de laboratório. **Fica de fora por enquanto:**
  spells, modificação de mapa, destruição de mapa e os mapas antigos.
- **Botões:** PULAR = pulo · LEVE (hammer) · PESADO (heavy) · ESQUIVA (dodge) · ESPECIAL (item, era a engenhoca) +
  direção · START = trocar de bicho (só na arena) · VOLTAR = sai · F1 = caixas e números.
- **Números em `data/`:** mapa em `data/arena_teste/mapa.json`; corpo e golpes de cada bicho em `data/bichos/<id>.json`
  (o tatu já tem; capivara, ariranha e tamanduá ganham o seu, tirados dos números aprovados nos vídeos).
- **Mesma simulação dos vídeos:** o lutador da Godot roda por tick (60/s) com as mesmas regras do `animatic.py`/`kit_anim.py`
  (buffer de 8 ticks, preso, sem controle, lançado, proteção). O vídeo aprovado é o gabarito: a mesma entrada tem de dar
  o mesmo resultado.
- **Desenho:** os quadros vêm dos mesmos desenhos Python dos vídeos (pré-renderizados em PNG por pose). Nada redesenhado.

## Etapas (cada uma: commit + push + o que o usuário vê)
1. **Prancha do mapa** — `art/src/cenarios/arena_teste.py` → `art/out/cenarios/arena_teste_prancha.png`. *Proposta 1 entregue; o usuário pediu "Queria mais espaço" → proposta 2 (mapa maior, abaixo), aguarda aprovação.*
2. **Esqueleto jogável** *(feito, 0 falhas em 37 verificações do autoteste)* — modo novo no menu; mapa (laje sólida, 2 andaimes e viga atravessáveis, descer com ▼);
   4 bichos andando, pulando (1 pulo no ar; ariranha 2), caindo, nocaute e volta; câmera que enquadra todos. Formas simples
   até o mapa ser aprovado.
3. **Arte no jogo** *(feita; prancha 2 aprovada: "Sim aprovo prossiga")* — camadas do mapa e quadros de movimento dos 4 bichos.
   - Mapa: `python3 art/src/cenarios/arena_teste.py camadas` → `art/out/cenarios/arena_teste/{fundo,mapa}.png`, copiadas
     para `game/assets/arena/`; `mapa.gd` desenha as 2 camadas no canto do retângulo de nocaute (colisões do `mapa.json`).
   - Bichos: `python3 art/src/personagens/quadros_arena.py` (≈1 min) → `game/assets/arena/bichos/<bicho>/` e
     `data/arena_teste/quadros.json`. As poses saem da `pose_livre` dos vídeos aprovados (nada redesenhado): parado
     (respiração da atuação, 6 quadros em 46 ticks), corre (ciclo e passo do vídeo), no ar (10 amostras de velocidade),
     pouso, esquiva (chão ►, chão ◄, ar; tatu = bola que rola), ariranha: cambalhota dos pulos no ar.
   - **Cor do jogador na hora:** cada pose é desenhada com a cor preta (base) e branca; máscara = branca − preta;
     `bicho.gdshader` pinta base + máscara × cor. O gerador confere com as cores de verdade (erro médio < 0,4/255).
     O giz é sorteado por contador: `quadros_arena.py` zera o contador por pose para as 2 cores saírem iguais.
   - `lutador.gd` escolhe o quadro como a `pose_livre` (esquiva → pouso → ar → corre → parado); rótulo P1–P4 em cima.
   - Vídeo do jogo de verdade: `art/out/arena/arena_etapa3.mp4` (roteiro de botões em `game/arena/demo.gd`; gravar com
     `game/override.cfg` temporário de 1920×1080 e `--write-movie`, ver o topo de `demo.gd`).
4. **Combate** — golpes leves/pesados/aéreos e esquiva de cada bicho, com acerto, empurrão, porcentagem e lançamento; depois o kit (▼ ► ▲ ★).
5. **Ferramentas de lapidar** — mostrar caixas de acerto, câmera lenta, boneco de treino, trocar de bicho na hora, ler números de novo sem reiniciar.

## Mapa (data/arena_teste/mapa.json)
| Nível | O quê | Tipo | Largura | Altura |
|---|---|---|---|---|
| 1 | laje do prédio em obra | sólida | 26 blocos (era 18) | 0 |
| 2 | 2 andaimes de tábua | atravessável | 5 blocos cada (era 4) | 3 blocos acima |
| 3 | viga pendurada na grua | atravessável | 8 blocos (era 6) | 6 blocos acima |

Proposta 2 ("Queria mais espaço"): nocaute a 13 blocos da beirada (como antes), vão de 1 bloco entre andaime e viga
(como antes). A câmera abre até zoom ~0,91 com o mapa inteiro: os bichos ficam com ~80 px na tela (o número do projeto).
O autoteste agora tira as posições do `mapa.json`, então segue o mapa se ele mudar de tamanho de novo.

Pulo ≈ 3,9 blocos (tatu ≈ 3,5): todos sobem um nível com 1 pulo. Nocaute: sair do retângulo `ko`.

## Como testar
- Jogar: menu principal → ARENA DE TESTE. Quem aperta PULAR entra num boneco; START troca de bicho.
- Autoteste (sem tela): `godot --headless --path game --fixed-fps 60 res://arena/arena.tscn -- --arena-teste`
  → corrida, altura do pulo, sobe no andaime, ▼ desce, andaime → viga, pulos no ar, nocaute e volta, esquiva, quadro
  de cada estado (×4 bichos) e empurrão: **0 falhas em 53**.
- Captura: `xvfb-run -a godot --path game res://arena/arena.tscn -- --arena-foto=saida.png [--debug]`.
