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
4. **Combate** *(feito para capivara, tatu e ariranha, 2026-12-14; tamanduá espera o usuário aprovar o vídeo)* —
   matriz (leve, pesado, aéreos) + kit (▼ ► ▲ ★) de cada bicho, tirados do Python por tick:
   - `python3 art/src/personagens/golpes_arena.py` → poses em `game/assets/arena/bichos/<id>/g*.png`,
     `data/arena_teste/golpes_<id>.json` (linha do tempo: pose, caixas, passo, trilhas do kit) e `data/bichos/<id>.json`
     (números e `regras`); `rotas_arena.py` → `data/arena_teste/rotas_<id>.json` (rotas garantidas e cenas do vídeo
     gravadas pelo Python: entrada por tick + resultado).
   - Godot: `lutador.gd` (matriz), `golpes.gd` (resolvedor: congelada, preso, sem controle, lançamento, choque,
     proteção/armadura, buffer), motor do kit por bicho `bicho_<motor>.gd` (`regras.motor` no json).
   - Prova: o autoteste refaz cada rota e cada cena do vídeo e confere acerto, % e posição com o Python
     (`cena.gd` toca uma cena; a demo usa o mesmo).
5. **Ferramentas de lapidar** *(feito)* — F1 caixas e números · F2 câmera lenta (1/2, 1/4, 1/8) · F3 boneco de treino
   (parado, anda, pula, bate, esquiva, luta; ritmo em `mapa.json` → `boneco`) · F4 zera % e barra · F5 relê os números
   (`data/`) sem reiniciar · START troca de bicho. No executável, uma pasta `data/` ao lado do `.exe` vale por cima da
   de dentro (F5 relê dela).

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
  de cada estado (×4 bichos), empurrão, rotas garantidas e cenas dos vídeos de capivara, tatu e ariranha:
  **0 falhas em 94** (2026-12-14).
- Vídeo das cenas no jogo: `--arena-demo=cenas` (gravar como no topo de `demo.gd`) → `art/out/arena/arena_etapa4.mp4`.
- Executável: `GODOT=godot bash tools/exportar.sh` → `out/build/`. O executável não aceita cena na linha de comando:
  `./Bota-Abaixo.x86_64 --headless --fixed-fps 60 -- --arena-teste` (o `main.gd` abre a arena). Testado numa pasta
  limpa em 2026-12-14: arena 0 falhas em 94, bateria `--autotest` OK. Zip para o usuário: `.exe` + `data/` + `LEIA-ME.txt`.
- Captura: `xvfb-run -a godot --path game res://arena/arena.tscn -- --arena-foto=saida.png [--debug]`.

## Etapa 4, etapa 5 e o executável (FEITOS em 2026-12-14, exceto o tamanduá — guia abaixo segue valendo para ele)
Pedido do usuário (2026-12-14, ao fim da etapa 3): "Implementar os golpes, as mecânicas e depois liberar o executável
para a gente." A etapa 3 foi vista ("Certo") e não precisa de nova aprovação.

**Onde estão os números de cada bicho (o vídeo aprovado é o gabarito):**
| Bicho | Golpes e kit | Linha do tempo por tick (pose, caixas, passo) |
|---|---|---|
| capivara | `data/golpes.json` (C2) + kit em `kit_anim.py` (`docs/revisoes/especial_capivara.md`) | `data/golpes_quadros.json` (golpes da C2) |
| ariranha | só nos dicionários de `ariranha_anim.py` (`golpes_ariranha.md`); fichas ainda não feitas | da cena do vídeo |
| tatu | `data/bichos/tatu.json` (golpes + kit, = vídeo e fichas aprovados) | da cena do vídeo / `fichas_tatu.py` |
| tamanduá | só nos dicionários de `tamandua_anim.py` (`golpes_tamandua.md` §5); vídeo ainda espera aprovação (pergunta A/B da Picaretada) | da cena do vídeo |

`data/bichos/<id>.json` de capivara, ariranha e tamanduá só têm `corpo`: acrescente `golpes`/`kit` sem apagar `corpo`.

**Caminho recomendado (o mesmo da etapa 3: tirar do Python, nunca redesenhar nem reinventar):**
1. **Exportar a linha do tempo de cada golpe** rodando a cena do vídeo com um roteiro de 1 golpe e gravando, por
   tick, a pose desenhada (`f.pose_vis` depois de `AT.atua`), as caixas de acerto (`cena.hitboxes_de(f)`), o passo à
   frente e a fase. Estender `quadros_arena.py` (mesma técnica base + máscara, mesmo contador de giz zerado) →
   imagens em `game/assets/arena/bichos/<id>/` e `data/arena_teste/golpes_<id>.json`. Os números de dano, preso,
   lançamento e recarga vão para `data/bichos/<id>.json`.
2. **Godot:** o `lutador.gd` toca a linha do tempo do golpe; o resolvedor de acertos é portado de
   `animatic.py`/`kit_anim.py` (`colisoes`, `acerta`: congelada, preso, sem controle, lançamento pela %, choque de
   marretas, acerto simultâneo, proteção, buffer de 8 ticks). Já existe um porte da C3 para a capivara em
   `game/modes/combate.gd` (`docs/revisoes/combate_c3.md`): use como referência. O HUD já lê `dano`,
   `recarga`/`recarga_total` e `barra` do lutador. Depois o kit (▼ ► ▲ e o SUPER ★ com leve + pesado).
3. **Prova:** o autoteste roda as rotas garantidas de cada bicho (as do comando `garantias` de cada `*_anim.py`) e
   confere com o Python: a mesma entrada dá o mesmo resultado (acerta, % e posição). Rode a bateria completa 1× no fim.
4. **Entrega:** vídeo do jogo com os golpes (`demo.gd` com um roteiro novo; gravação no topo de `demo.gd`) → usuário.
5. **Etapa 5:** F1 com caixas, câmera lenta, boneco de treino que age, recarregar os números sem reiniciar.
6. **Executável:** `GODOT=<godot 4.7.1> bash tools/exportar.sh` (modelos 4.7.1 em
   `~/.local/share/godot/export_templates/4.7.1.stable`; se faltarem, baixar `Godot_v4.7.1-stable_export_templates.tpz`
   das releases da Godot no GitHub e conferir o SHA512). Testar o build Linux numa pasta limpa
   (`--headless --fixed-fps 60 -- --autotest` e a arena), zipar `out/build/windows/Bota-Abaixo.exe` e enviar ao usuário.
   O `.exe` não roda aqui (Wine quebra neste servidor): diga isso.
