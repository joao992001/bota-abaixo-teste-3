# DV08 · OP01 — Marretão V2.0 (pacote MA02) articulado e jogável na Godot

**Data:** 2026-12-06 · **Branch experimental:** `claude/dv08-marretao-ma02` · **Estado:** EXPERIMENTAL e reversível.
**Como ligar:** `Bota-Abaixo.exe -- --ma02` (todos os Marretões) ou `-- --ma02=1` (só o P1; os outros Marretões ficam no
visual estável, para comparar na mesma partida). Lançadores no zip: `MA02-Marretao-V2.bat`, `MA02-Marretao-V2-so-P1.bat`.
**Como voltar ao estável:** abrir sem a flag. Sem `--ma02` nenhum rig é criado (o teste `--so=ma02` confere).

**Executado:** Linux x86_64, Godot 4.7.1 (xvfb + opengl3 por software): laboratório `--ma02lab`, teste `--so=ma02`,
captura A/B `cap_ab.gd`, partidas reais no Canteiro com 4 bots gravadas quadro a quadro, `--perf-derruba` com e sem
rig, bateria completa, exportação Windows/Linux.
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

**Reserva (o corpo ESTÁVEL volta):** pendurado/subindo a borda, congelado, armadura/mecha/forma e arma de spell na mão.
O rig continua calculando por trás e reaparece sem salto.

## 3. Evidências (`art/out/ma02/`)
- `ma02_identidade.jpg` — CH01 / AN01 × rig na Godot (guarda e neutro) × jogo a 1×.
- `ma02_montagem.jpg`, `ma02_escala_claro/escuro.jpg` — sobreposição com os previews do pacote, 1× e 0,727×.
- `ma02_poses_1/2/3.jpg` — as poses do jogo; `ma02_rostos.jpg` — 6 rostos no visor; `ma02_cores_claro/escuro.jpg` — 4 cores.
- `ma02_ab_quadros.jpg` — estável (em cima) × MA02 (embaixo), mesma entrada, quadros-chave.
- `ma02_jogo_quadros.jpg` — quadros da partida real (Canteiro, 4 bots).
- Vídeos (entregues à parte): `ma02_luta.mp4` (partida inteira), `ma02_luta_zoom.mp4` (P1 ampliado), `ma02_ab.mp4`.

## 4. Testes
PREENCHER

## 5. Desempenho (4 Marretões, Canteiro, 40 s, pior caso, `--perf-derruba`)
PREENCHER

## 6. Pendências reais
PREENCHER
