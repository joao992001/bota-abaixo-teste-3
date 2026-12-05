# MP13 · Marretão articulado com a arte aprovada — registro (EXPERIMENTAL)

Sessão 018QUPBQ… · 2026-12-05 · branch `claude/practical-maxwell-hldv9n`. Pedido: pacote oficial MP13 (`art/src/mp13/fonte/`,
README + PROMPT_CLAUDE.md) → corpo articulável fiel à guarda MP11-01, jogável sob flag, com provas e vídeos.
**Não é aprovação:** a direção avalia. Sem a flag o jogo é o estável (nenhum nó MP13 é criado).

## 1. Como reproduzir
| O quê | Comando (pasta do repo; Linux com Godot 4.7.1) |
|---|---|
| Jogar com o MP13 (todos os Marretões) | `godot --path game -- --mp13` · Windows: `MP13-Marretao-Novo.bat` |
| Só o P1 com MP13 (comparar ao vivo) | `godot --path game -- --mp13=1` · Windows: `MP13-Comparar-P1-novo.bat` |
| Teste automático | `godot --path game -- --autotest --so=mp13` |
| Pranchas (guarda × MP11-01 + 6 montagens) | `godot --path game -- --mp13lab=DIR` |
| Vídeos/telemetria (60 q/s, um quadro por passo de física) | `godot --path game --fixed-fps 60 -- --mp13cap=DIR` (env `MP13CAP_SO=ab,zoom_estavel,zoom_mp13,escuro,luta,luta_zoom`) |
| Derivados da arte | `python3 art/src/mp13/deriva.py` (depois `godot --path game --import`) |

## 2. Arquivos
- Fonte imutável: `art/src/mp13/fonte/` (hash conferido com `SHA256SUMS.txt`; nada editado).
- Derivados: `art/src/mp13/deriva.py` → `game/assets/robo/mp13/*.png` + `manifesto.json` (16 peças + 6 cabeças).
- Rig: `game/player/rig/rig_mp13.gd` (um nó, 5 camadas) + dados `data/rigs/marretao_mp13.json` (pivôs, poses, molas).
- Integração: `game/main.gd` (bloco `--mp13`, `_mp13_anexa`), gancho existente `robot_visual.rig_ext` (o mesmo do RC05).
- Provas: `game/tests/mp13_lab.gd` → `art/out/mp13/mp13_*.png`; `game/tests/mp13_cap.gd` → `out/videos/mp13_*.mp4`.
- Teste: `mp13_test()` em `game/tests/driver.gd` (`--so=mp13`, também na bateria completa).

## 3. Derivados (arte original intacta)
- Alfa NÃO destrutivo: só sai o que está FORA da silhueta (componentes soltos < 2% da peça e pó de alfa ≤ 12 longe dela);
  o miolo sólido (≥ 3 px da borda, alfa ≥ 200, chega com 250–254) vai a 255. Borda, furos e granulação ficam.
- Recorte com 6 px de margem; redução com alfa pré-multiplicado (sem halo); RGB sob alfa 0 = cor da borda (o filtro
  linear/mipmap não puxa cor escondida). Fatores 0,12–0,25 (marreta 0,55): textura ≈ 4,5–6× o tamanho no jogo.
- Total 0,88 Mpx (≈ 4,7 MB de VRAM com mipmaps), 2,1 MB em disco. Filtro linear com mipmaps no nó do rig.
- **Rostos:** os 6 (MP12-18…23) entram na tela da cabeça MP12-01 com UMA transformação comum (caixa da união dos seis
  → caixa útil da tela, ×1,3) e máscara da tela (matiz 55–115, valor < 75, maior região, preenchida, recuo de 13 px).
  Nenhum rosto sai da tela; troca por evento (golpe, esforço, dano, pânico, vitória) com 0,05 s de histerese.

## 4. Rig: hierarquia, pivôs, escala, camadas
- Unidades: px de jogo, origem nos pés, olhando para a direita, y para baixo; espelho só na transformação base.
  `g = 0,09` px de jogo por px da guarda; `esc` de cada peça = escala dela na guarda MP11-01 (medida por sobreposição).
- Hierarquia: bacia → quadril (coxas perto/longe) → abdômen → tronco (pescoço → cabeça → antena; ombros perto/longe →
  braço → antebraço → mão; ombreiras amarela/vermelha; lenço base + ponta). Pernas: quadril → coxa → canela → bota.
- Pivôs e pontos (px da peça MP12 original) em `pecas` do JSON: p.ex. tronco pivô (659,880), ombros (360,390)/(960,415);
  braço pivô (500,330) → cotovelo (605,1237); bota tornozelo (490,130); marreta pivô no cabo (75,554), fim do cabo
  (1068,554), faces frente/baixo/cima. Comprimentos vêm das texturas × escala: **peça rígida nunca estica**.
- Marreta rígida, 2 pegas (frações do cabo), mãos resolvidas no cabo (punho do lado do ombro, histerese anti-salto) e
  braços resolvidos nas mãos (IK 2 ossos); fora de alcance, a marreta vem até o ombro (nunca o braço estica).
  Contato: no quadro do acerto a FACE (frente/baixo/cima) vai a um ponto da pose — ou ao corpo do robô atingido, à frente.
- Pés plantados no mundo (passo quando o alvo foge > 7 px); corrida por distância (apoio preso ao chão, balanço em arco);
  perna sem alcance → o pé sobe (não estica).
- Ordem de desenho (perto/longe, longe 12% mais escuro) em `ordem` do JSON: lenço ponta, marreta atrás, braço longe,
  pernas longe, pernas perto, quadril, tronco, ombreira vermelha, lenço, antena, cabeça, marreta, braço perto, ombreira
  amarela, mão perto.
- Camadas do código: LEITURA (estado do motor, só leitura) → POSE (poses-chave + relógio do MOTOR) → MOLAS (implícitas,
  estáveis) → JUNTAS (FK/IK/marreta) → DESENHO. Secundário: lenço deformável (5 segmentos), antena e peso da marreta.

## 5. Integração (sem mexer no jogo)
- `--mp13` / `--mp13=N` anexa o nó ao Marretão (filho do robô; some com ele). O rig LÊ `velocity`, chão, `facing`,
  `atk/atk_t/atk_hit/atk_dir/heavy_charge/hitstop/dodge_t/stun_t/combo_i`, tombo e expressão do visual. Nada é escrito.
- Prioridade de física 100: lê o estado DEPOIS do robô no mesmo passo → zero quadro de atraso de controle.
- Quadro do acerto do motor = pose de contato inteira nesse quadro (mesmo com congelamento começando junto).
- Estados com pose MP13: guarda, corrida/freada/virada, agachado, subida/queda/aterrissagem, rápido ×3 (combo), rápido
  cima/baixo, pesado (antecipação, carga presa, descida, impacto, volta, erro), pesado para cima, esquiva (+ rastro na cor),
  dano leve, arremesso/tombo (giro do motor), levantar, pânico (perigo), comemoração (vitória).
- **Ainda no visual estável (fallback automático):** pendurado na borda, subindo, congelado, armadura, mecha, forma de
  spell, arma de spell. Pesado para baixo no ar usa a pose do pesado frontal. Outros modos (itens carregados) não vistos.
