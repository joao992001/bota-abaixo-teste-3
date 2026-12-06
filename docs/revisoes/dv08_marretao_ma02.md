# DV08 · OP01 — Marretão V2.0 (pacote MA02) articulado e jogável na Godot

**Data:** 2026-12-06 · **Branch experimental:** `claude/dv08-marretao-ma02` · **Estado:** EXPERIMENTAL e reversível.
**Como ligar:** `Bota-Abaixo.exe -- --ma02` (todos os Marretões) ou `-- --ma02=1` (só o P1; os outros Marretões ficam no
visual estável, para comparar na mesma partida). Lançadores no zip: `MA02-Marretao-V2.bat`, `MA02-Marretao-V2-so-P1.bat`.
**Como voltar ao estável:** abrir sem a flag. Sem `--ma02` nenhum rig é criado (o teste `--so=ma02` confere).

**Executado:** Linux x86_64, Godot 4.7.1 (xvfb + opengl3 por software): laboratório `--ma02lab`, teste `--so=ma02`,
captura A/B `cap_ab.gd`, partidas reais no Canteiro com 4 bots gravadas quadro a quadro, `--perf-derruba` com e sem
rig, bateria completa, exportação Windows/Linux e o teste `--so=ma02` dentro do binário Linux exportado.
**NÃO executado:** o `.exe` no Windows e nenhum jogo manual com controle (sem nota de resposta sentida).

**Nada mudou** em mecânica, hitbox 48×72, física, `controller.json`, controles, regras de combate ou nos outros robôs.
O rig só LÊ o robô (`process_physics_priority = 100`) e desenha no lugar do corpo oficial (gancho `vis.rig_ext`).

## 1. Caminho da arte (sem redesenhar)
| Etapa | Fonte | Saída |
|---|---|---|
| arte ativa | `MA02/sprites/*.png` + `MA02/faces/EF01-0*_alinhado.png` (do pacote) | `art/src/ma02/deriva.py` → `game/assets/robo/ma02/` (35 texturas, 1,04 Mpx, recorte de alfa, redução 6×, faixas 8×) |
| cor do jogador | vermelho de CA01-01, CA01-06, CA01-06_frente, CA02-06 | recolorido offline (máscara HSV do vermelho) → `_c0.._c3` nas 4 cores de `Data.COLORS` |
| montagem | `MA02/rig_ma02.json` (pivôs uv, ordem de camadas, pegas, pontos de impacto) | `art/src/ma02/monta_ma02.py` → `data/rigs/marretao_ma02.json` (neutro e guarda reproduzem os previews; 33 poses) |
| rig | `game/player/rig/rig_ma02.gd` (1058 linhas) | leitura do motor → pose → molas → juntas → fitas → desenho |

Origem no chão entre os pés; altura 90 com a antena (escala do pacote). Montagem conferida por sobreposição com
`previews/neutro.png` e `previews/guarda.png` a 1× e 0,727× (`art/out/ma02/ma02_montagem.jpg`, `ma02_escala_*.jpg`).

## 2. O que está jogável
| Item | Situação |
|---|---|
| Membros contínuos | braços e pernas = fita curva (Bezier) com a textura da mola esticada ao longo do arco; comprimem sem quebrar |
| Mãos nas pegas | marreta posicionada primeiro, punho calculado pela pega (mão de perto na traseira, de longe na frontal); deslize 0,000 px no teste |
| 6 rostos | normal, piscar, esforço, susto, vitória, eliminado — trocam com a ação e com `vis.expression` |
| Antena e lenço | mola na antena; lenço em malha 6×4 que gira em volta do nó |
| Guarda, corrida, freada, salto (impulso/sobe/cai), aterrissagem | poses do pacote (BP01) + corrida procedural com passada e quique |
| Rápido (3 da sequência, cima, baixo) e pesado (frente, cima, carga) | relógio do MOTOR: pesado acerta em N+24, rápido em N+2; no quadro do acerto a face da marreta está no alvo (erro 0,00 px) |
| Esquivas (chão, ar, para trás), reações (leve, pesada), arremesso, levantar, comemorar | poses + rastro do corpo articulado + anel de proteção |
| Efeitos de leitura do golpe | rastro da marretada, brilho no fim do preparo do pesado, aura e anel da carga (recriados no rig) |
| Canteiro | `--ma02` na partida real com bots, câmera adaptativa, troca de cena e renascimento |
| HUD | retrato redondo do cartão com a cabeça MA02: cor do jogador, rosto conforme o cartão (susto no golpe, esforço em perigo, eliminado), antena balançando (`game/ui/retrato.gd` + `desenha_cabeca` do rig; só com a flag) |

**Reserva (o corpo ESTÁVEL volta):** pendurado/subindo a borda, congelado, armadura/mecha/forma e arma de spell na mão.
O rig continua calculando por trás e reaparece sem salto.

## 3. Evidências (`art/out/ma02/`)
- `ma02_identidade.jpg` — CH01 / AN01 × rig na Godot (guarda e neutro) × partida real (câmera aproximada, MA02 ao lado do estável).
- `ma02_montagem.jpg`, `ma02_escala_claro/escuro.jpg` — sobreposição com os previews do pacote, 1× e 0,727×.
- `ma02_poses_1/2/3.jpg` — as poses do jogo; `ma02_rostos.jpg` — 6 rostos no visor; `ma02_cores_claro/escuro.jpg` — 4 cores.
- `ma02_ab_quadros.jpg` — estável (em cima) × MA02 (embaixo), mesma entrada, quadros-chave.
- `ma02_jogo_quadros.jpg` — quadros da partida real (Canteiro, 4 bots).
- Vídeos (`out/videos/`, fora do git, entregues à parte): `ma02_luta.mp4` (partida, câmera do jogo), `ma02_luta_zoom.mp4`
  (câmera aproximada; P1 = MA02, P2 = estável), `ma02_ab.mp4` e `ma02_zoom_novo.mp4` (A/B com os mesmos comandos).

## 4. Testes
| Teste | Resultado |
|---|---|
| `--autotest --so=ma02` (13 verificações) | **13/13 ok**: sem flag nenhum rig; `--ma02=1` só no P1; 6 rostos + 4 cores; topo da antena −91; solas no chão 0,00 px; deslize das mãos 0,000 px; vira no mesmo quadro do motor; rostos trocam; **face no alvo no quadro do acerto (erro 0,00 px)**; reação + susto; rastro da esquiva; reserva pendurado; custo 0,37 ms |
| A/B física `cap_ab.gd` (`ab` e `zoom_novo`, 1139 quadros, mesmos comandos) | **`fisica_diferente_em=0`** nos dois |
| Partida real Canteiro, 4 bots (`luta` 1440 q · `luta_zoom` 1440 q) | rodou inteira; 14 e 11 reações a golpes reais; troca de cena e renascimento sem erro do rig |
| Bateria completa `--autotest` (sem flag) | **746 ok / 1 falha** — a falha é a JÁ CONHECIDA `renascer` cena 2 (perde 1 vida em 2 de 30 quando roda depois de outras cenas; registrada na DV02, a versão `798fff9` falha igual). Rodado isolado: `--so=renascer` 3/3 ok |
| Depois do retrato do HUD | `--so=menus,ma02` **33/33 ok** (o teste `ma02` agora fixa 4 vidas: depois do teste de menus a partida ficava com 1 vida e o P1 arremessado não renascia — o teste parava no meio sem acusar; corrigido para acusar) |
| Binário EXPORTADO (Linux, mesmo pacote do .exe) | `Bota-Abaixo.x86_64 -- --autotest --so=ma02` **13/13 ok** (arte e rig empacotados; custo 0,32 ms) |
| Caminho oficial sem flag | coberto pelo 1º item do `--so=ma02` e pela bateria (que roda sem `--ma02`) |

Observado na partida e **fora do rig** (pré-existente, código de spells): `spells.gd:3061` acessa `main.robots[pid]` com a
lista vazia (âncora D01 no fim da partida) e `spells.gd:2963` manda um polígono degenerado (1 erro de triangulação).

## 5. Desempenho (4 Marretões, Canteiro, 40 s, pior caso, `--perf-derruba`, mesma máquina, uma execução por vez)
| Medida (ms/quadro) | Estável (sem flag) | MA02 (`--ma02`) |
|---|---|---|
| CPU do jogo média / p99 | 7,02 / 12,89 | 7,63 / 13,24 |
| desenho dos robôs (`draw_robos`) | 1,326 | 0,563 (só etiqueta, sombra e o que não é corpo) |
| rig MA02 lógica / desenho | — | 1,186 / 0,466 → **≈ 0,41 ms por Marretão** |
| chamadas de desenho (média) | 725 | 665 |
| quadros acima do pico tolerado (12 ms) | 37 | 50 |

- Custo líquido: **+0,6 ms/quadro com 4 Marretões** (+~0,15 ms por robô). Média por elemento dentro do protocolo (≤ 0,5 ms).
- Picos do rig > 2 ms (soma dos 4) em 2,3% dos quadros; entre duas execuções **só o quadro 0 (nascimento) se repete**
  (5,6 ms: primeira montagem); os outros mudam de lugar = ruído da máquina (GL por software, 4 núcleos). Medir no hardware real.
- A 1ª medição (`perf_com2`) foi descartada: um quadrilátero em laço no rastro gerava 1356 erros de triangulação; corrigido
  (`draw_primitive`) antes da medição final.

## 6. Pendências reais (objetivas)
1. **Arma de spell na mão → volta o visual ESTÁVEL.** Na partida gravada o P1 pegou o Turboventilador e ficou ~12 s de 24 s
   com o corpo antigo. Cada uma das 10 armas tem mira própria (feixe, canal, coice) e o "bico" de onde saem os tiros vem do
   desenho; levar para o MA02 = desenhar a arma na mão do rig com a MESMA conta do bico. Também voltam ao estável:
   pendurado/subindo a borda, congelado, armadura/mecha/forma.
2. **Fora da partida o corpo ainda é o estável:** menus/entrada (`menus.gd`), tela final (`fim.gd`) e robôs desenhados
   pelo HUD/spells. (O retrato redondo do cartão já é o MA02.)
3. **Dano visível (Amassômetro):** o pacote MA02 não tem arte de amassados; faísca, fumaça e parafusos do jogo continuam.
4. **Virada** é espelho instantâneo no quadro do motor (correto para o controle; sem pose de transição).
5. **Braços esticam até 2,5×** o comprimento da mola em golpes de alcance (a textura da mola estica junto).
6. **Poses BP02/BP03** foram tomadas como intenção (prancha), não decalcadas; arremesso usa rotação do corpo inteiro.
7. **Jogador amarelo:** a cabeça recolorida em amarelo se confunde com os detalhes amarelos do corpo.
8. **Estilo:** o MA02 (adesivo com contorno grosso e textura) contrasta com a arena chapada e com os outros 4 robôs antigos.
9. Corrida: possível deslize leve do pé de apoio em velocidade máxima (não medido por quadro).
10. Não executado: o `.exe` no Windows e jogo à mão com controle.
