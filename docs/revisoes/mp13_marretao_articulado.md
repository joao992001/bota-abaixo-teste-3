# MP13 · Marretão articulado com a arte aprovada — registro (EXPERIMENTAL)

> **ENCERRADO (DV02, 2026-12-05):** a direção descontinuou esta linha. Arquivos do MP13 removidos do projeto; o último
> estado completo está no commit `798fff9` (`git show 798fff9:<caminho>`). A técnica que fica está em `docs/manuais/rig.md`;
> a captura A/B virou `game/tests/cap_ab.gd`. Registro: `docs/revisoes/dv02/DV02_redirecionamento.md`.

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
| Desempenho (protocolo) | `godot --path game --rendering-driver opengl3 --fixed-fps 60 -- --perf-derruba=DIR --perf-dur=45 --modelos=0,0,0,0 --mp13` |
| Build + pacote Windows | `ZIP=Bota-Abaixo-MP13-Marretao.zip tools/exportar.sh` → `out/build/windows/` |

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

## 6. Evidências (todas da execução do rig no jogo; Linux, Godot 4.7.1, xvfb + llvmpipe, 60 q/s fixos)
| Arquivo | O que mostra |
|---|---|
| `art/out/mp13/mp13_guarda_x_mp11.png` | guarda × MP11-01 na mesma escala (lado a lado e sobreposta) |
| `art/out/mp13/mp13_{1..6}_*.png` | as 6 montagens (guarda, corrida, compressão, preparação e impacto do pesado, comemoração), ×4,6, ×2 e 1×, fundo claro e escuro |
| `out/videos/mp13_1_estavel_x_novo_mesmos_comandos_1x_60fps.mp4` | arena de duas pistas: estável (cima) × MP13 (baixo), MESMOS comandos no mesmo quadro, escala do jogo |
| `out/videos/mp13_2_estavel_x_novo_ampliado_60fps.mp4` | o mesmo roteiro ampliado ×2,5, lado a lado (câmera seguindo cada um) |
| `out/videos/mp13_3_novo_ampliado_60fps.mp4` | só o MP13 ampliado, roteiro inteiro |
| `out/videos/mp13_4_fundo_escuro_estavel_x_novo_1x_60fps.mp4` | o roteiro sobre fundo escuro (transparência/contorno) |
| `out/videos/mp13_5_luta_livre_derruba_1x_60fps.mp4` · `mp13_6_luta_livre_ampliada_60fps.mp4` | Derruba de verdade, 4 bots (P1 = MP13, P2 = Marretão estável), 24 s, câmera do jogo e câmera ampliada seguindo o P1 |

Roteiro (19 trechos, 1139 quadros): guarda, corrida → freada, virada, pulo alto/curto, rápido em sequência, pesado,
pesado carregado, rápido e pesado para cima, golpe para baixo no ar, esquiva para trás e para frente, corrida → pesado no
degrau, subir o degrau. Telemetria por quadro em cada pasta de captura (`telemetria.csv`).

**Medido:**
- Física idêntica: estável × MP13 com os mesmos comandos → 0 quadros com diferença de posição/estado de golpe em
  4 × 1139 quadros (o rig só lê).
- Resposta: nos 9 comandos de golpe do roteiro o motor começa o golpe no quadro do botão e o rig mostra a pose de
  preparação no MESMO quadro (prioridade de física 100: lê depois do robô). Nenhum atraso acrescentado.
- Contato (`--so=mp13`, 13/13): no quadro em que o motor marca o acerto, a cabeça da marreta está sobre o corpo do alvo
  real (P2 parado a 62 px: rápido e pesado; a 40 px: pesado) e, sem alvo, dentro da área de acerto do motor.
- Custo: 0,30 ms/quadro em média no jogo (máx. 3–4 ms isolados no renderizador por software); 4,7 MB de textura.
- Protocolo de desempenho (`--perf-derruba`, Canteiro, 4 bots, pior caso, 45 s): 4 Marretões estáveis × 4 MP13, duas
  rodadas do MP13. CPU do jogo 5,70 → 6,44 / 6,82 ms por quadro (orçamento 8); p99 10,1 → 10,7 / 11,9 ms; quadros
  acima de 12 ms 0,3 → 0,4 %. Os 4 rigs juntos: lógica 0,82–0,86 ms, desenho 0,36–0,41 ms, e o desenho do estável sai
  (1,05 → 0,50 ms) — por Marretão ~0,3 ms, abaixo do limite de 0,5 ms do protocolo. Picos dos 4 rigs somados de 7–11 ms
  em 8–13 quadros por rodada, mas em quadros DIFERENTES nas duas rodadas (mesma semente) = engasgo da máquina, não do
  rig; o 1º quadro da partida custa ~5 ms (preparação, uma vez). Registrado em `docs/manuais/desempenho.md` §5.

## 7. Rubrica 0–4 (só o que foi observado; 0 ruim · 1 fraco · 2 experimental · 3 bom · 4 referência)
| Eixo | Nota | Base |
|---|---|---|
| Fidelidade à guarda MP11-01 / giz e papel | 3 | sobreposição na mesma escala: cabeça, rosto, ombreiras, lenço, marreta, botas e mãos coincidem; tronco um pouco mais alto e estreito; ombreira amarela mais arqueada (forma da própria peça) |
| Articulações e empunhadura | 3 | nada solto nem esticado nos quadros revistos; mãos no cabo nas duas pegas; marreta rígida |
| Contato | 3 | medido no quadro do acerto (alvo real 62/40 px, sem alvo); NÃO testado: alvo em movimento, ponta crítica, cima/baixo com alvo |
| Responsividade | 3 | medida (0 quadro de atraso, física idêntica); **não sentida**: ninguém jogou com as mãos |
| Legibilidade (o personagem, 1×) | 3 | cabeça-monitor, marreta e ombreira amarela leem a 1× no fundo claro, escuro e no canteiro |
| Legibilidade (quem é quem) | 1 | o corpo não tem a cor do jogador: dois Marretões MP13 só se distinguem pela etiqueta P1/P2 |
| Peso, humor, intenção | 2 | carga inclinando para trás, impacto baixo com rosto de esforço, rostos por evento; corrida e secundário ainda modestos |
| Transições | 2 | sem saltos nos quadros revistos depois da correção do contato; virada é troca instantânea de lado (como o estável) |
| Qualidade visual | 3 em pose · 2 em movimento | a arte aprovada inteira, nítida a 1× e ampliada; em movimento a corrida e a virada ainda são simples |
| Desempenho | 3 | ~0,3 ms por Marretão; 4 MP13 no pior caso: +0,7–1,1 ms de CPU, dentro do orçamento; picos não repetem no mesmo quadro |

Contato, Responsividade e Legibilidade-personagem chegam a 3, mas Legibilidade-quem-é-quem (1) e Qualidade visual em
movimento (2) **não** chegam: **não proponho aprovação final**. Falta também a avaliação humana jogando.

## 8. Plataformas e testes efetivamente executados
- **Executado (Linux, contêiner, xvfb, renderizador por software llvmpipe, Godot 4.7.1):**
  - projeto no editor: `--mp13lab`, `--mp13cap` (todos os vídeos), `--autotest --so=mp13` 13/13;
  - bateria completa: 747 ok / 0 falhas (rodada em duas partes: a 1ª estourou o tempo porque as capturas rodavam
    junto, e o resto foi rodado com `--so=…`); `--so=desempenho` OK (0 falhas);
  - `--perf-derruba` 4 estáveis × 4 MP13 (§6);
  - **binário Linux exportado** (`out/build/linux/Bota-Abaixo.x86_64`): `--autotest --so=mp13` 13/13.
- **Exportado, NÃO executado:** `out/build/windows/Bota-Abaixo.exe` e o pacote
  `out/build/windows/Bota-Abaixo-MP13-Marretao.zip` (72 MB: .exe + `MP13-Marretao-Novo.bat` + `MP13-Comparar-P1-novo.bat`
  + lançadores anteriores). Builds e zip ficam fora do git.
- **Não executado:** Windows, placa de vídeo real, controle físico. **Ninguém jogou com as mãos.**

## 9. Incompatibilidades e problemas (nenhum mexe na jogabilidade; propostas separadas)
1. **Cor do jogador** (principal): a arte aprovada tem cores fixas; o estável pinta o corpo na cor do jogador. Hoje só a
   etiqueta P1–P4 e o rastro da esquiva levam a cor. Proposta para a direção: lenço (ou faixa da ombreira) na cor do
   jogador — é mudança de arte/identidade, então só com aprovação.
2. **Tamanho:** o MP13 desenhado mede ~84–89 px de altura e a marreta é maior que a do estável; hitbox (48×72), alcance
   e áreas de acerto continuam os do motor. A etiqueta sobe para o topo do MP13.
3. **Alvo muito perto (< ~40 px):** a face vai ao corpo do alvo, mas com o pesado o cabo passa sobre ele (a pose é de
   pancada no chão); sem mudar alcance.
4. **Estados sem pose MP13** (voltam ao estável automaticamente): borda/subida/congelado e formas de spell. Pesado para
   baixo no ar usa o pesado frontal. Deslizando na parede (visto na luta ampliada) usa a pose de queda, virado para o
   lado do motor (o estável vira de costas para a parede). Comemoração só aparece com o estado de vitória do jogo (pose
   provada no laboratório).
5. Virada é troca de lado no quadro (igual ao estável); corrida e freada simples; ombreira amarela mais arqueada que na
   MP11-01 (é a forma da peça MP12-05 — se a direção quiser igual à guarda, precisa de peça ajustada).

## 10. Próximos passos propostos (curtos, na ordem)
1. Direção joga com `MP13-Marretao-Novo.bat` / `--mp13=1` e decide o item 1 (cor do jogador).
2. Uma rodada de movimento: virada com pivô de 3–4 quadros, partida/freada com peso, corrida com mais quadril.
3. Poses MP13 para borda/subida e pesado para baixo; alvo em movimento e ponta crítica no teste de contato.
