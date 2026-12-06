# Manual — corpo ARTICULADO (rig) de um robô: o kit técnico que fica

Vale para qualquer personagem novo (DV02 em diante). A APARÊNCIA e a linguagem corporal das linhas RC03–RC05 e MP13
foram descartadas (`docs/revisoes/dv02/DV02_redirecionamento.md`); a TÉCNICA abaixo continua valendo. Comece pelo
mínimo (DV02 §7): conceito simples → montagem mínima → demo curta → escala real do jogo → validar → só então ampliar.

## 1. Integração no jogo sem mexer no jogo
- O corpo experimental é um **nó filho do robô que só LÊ** o motor (física, combate, controle, hitbox 48×72 intocados).
  Liga por flag: `--<rig>` (todos os robôs daquele modelo) e `--<rig>=N` (só o jogador N, para comparar ao vivo).
  Sem a flag, o jogo é o estável e nenhum rig é criado. Modelo vivo: `--rc05` → `main.gd` `_rc05_anexa` + `rig_novo.gd`.
- **Gancho do visual estável:** `robot_visual.gd` → `vis.rig_ext` (o estável cede o desenho do corpo). O rig recebe
  `reagir(tipo, dir)` (golpe levado), `fantasma(alfa)` (esquiva) e tem `topo_y` (a etiqueta P1 sobe); `vis.rig_cede()`
  devolve o desenho ao estável nos estados que o rig ainda não tem (borda, subida, congelado, armadura/mecha/forma, arma
  de spell) e o rig volta sozinho depois.
- `process_physics_priority = 100`: o rig lê o robô **depois** da física, no mesmo quadro → zero quadro de atraso.

## 2. Relógio do MOTOR (a animação nunca tem relógio próprio)
- Pesado acerta em N+24 (`try_attack`), rápido em N+2; carga presa em N+20 e a soltura acerta 3 quadros depois; hitstop é o
  do motor. Ler `atk`, `atk_t`, `atk_hit`, `hitstop`, `dodge_t`. Cuidado: `atk_hit` continua `true` depois que o golpe
  acaba (com `atk == ""`), e a recarga do pesado começa no FIM do golpe.
- **Regra de ouro:** no quadro do acerto a FACE da ferramenta toca o alvo; a continuação vem depois.
  - *Snap no quadro do acerto* (MP13): no 1º quadro com `atk != ""` e `atk_hit`, todas as molas vão direto para a pose de
    contato (mesmo que o hitstop comece junto); depois o hitstop congela a pose.
  - *Peso de contato* (MP13): a correção de contato entra com peso e sai aos poucos na recuperação (sem "pulo" no fim).
  - *Mira* (MP13): o alvo mais próximo à frente (0 < dx ≤ 110, |dy| ≤ 60) ajusta o ponto de contato para frente.
  - *Custo* (RC05): no jogo, alvo fora do alcance → sem correção; teto de avaliações por busca; uma busca por golpe.

## 3. Corpo: hierarquia, pivôs, IK, empunhadura, secundário
- Camadas (separadas e testáveis): LEITURA do estado → POSE-alvo (poses-chave misturadas pelo estado e pelo relógio do
  motor) → MOLAS (integração implícita, estável com qualquer passo) → JUNTAS (FK bacia→tronco→cabeça; ferramenta RÍGIDA;
  mãos nas 2 pegas; IK de 2 ossos braço→mão e perna→pé; peças rígidas nunca esticam) → DESENHO (ordem perto/longe,
  espelho pelo lado, rosto trocado por estado).
- Pés plantados no mundo no chão (passos e ciclo de corrida sincronizado com a velocidade); no ar seguem a pose.
- Secundário: antena/lenço/acessórios com atraso de mola (nunca no lugar de pose: não "consertar" rigidez com `sin()`).
- **Para a DV02 (membros elásticos):** o IK de 2 ossos aceita comprimento variável; esticar/encolher membro, squash &
  stretch do corpo e perda de equilíbrio entram como camada de POSE/MOLA, sem tocar em física nem hitbox.

## 4. Onde está o código
| O quê | Onde |
|---|---|
| Rig completo (IK, pegas, pele, trilhas por quadro, métricas `relatorio()`) | `game/player/rig/rig_novo.gd` + `data/rigs/marretao_rc05.json` (e versões RC04) |
| Rig compacto em 5 camadas, peças recortadas com pivô por peça, 6 rostos mascarados, snap/peso/mira de contato | **removido na DV02**, recuperável: `git show 798fff9:game/player/rig/rig_mp13.gd` (e `798fff9:data/rigs/marretao_mp13.json`) |
| Derivados de arte (alfa sem limiar cego, pré-multiplicado, mipmaps, recorte com pivô) | **removido**: `git show 798fff9:art/src/mp13/deriva.py` |
| Laboratório do rig (anterior × novo, mesmos comandos, alvo de treino) | `--rig-lab`, `game/player/rig/rig_lab.gd`, `alvo_treino.gd`, `levels/rig_lab.lvl` |

## 5. Ferramentas de teste e captura
- **Captura A/B em jogo** (`game/tests/cap_ab.gd`): `godot --path game --fixed-fps 60 -- --capab=DIR [--capab-rig=rc05]`
  (env `CAPAB_SO=ab,zoom_estavel,zoom_novo,escuro,luta,luta_zoom`). Duas pistas iguais (`rig_lab`), estável em cima,
  experimental embaixo, MESMOS comandos no mesmo quadro, um JPG por passo de física (60 q/s), `telemetria.csv` e
  `fisica_diferente_em` (tem de dar 0: prova que o rig só lê). `luta`: Derruba de verdade com 4 bots. Um rig novo só
  precisa seguir o padrão do §1 (variáveis `<rig>`/`<rig>_so` no `main.gd`, nó `rig_<rig>`, `relatorio()`).
- `tools/anim.py` (regressão byte a byte, medir, comparar, folhas, vídeos, pacote do revisor, lançadores, binário) —
  comandos em `docs/revisoes/rc04_f20_infraestrutura.md` §2. `tools/folha_quadros.py` para folhas de quadros.
- **Teste automático do rig** (modelo: `rc05_test` no `driver.gd`, `--so=rc05`): sem flag = estável; `=1` só o P1;
  hitbox intacta; corrida real → ciclo; contato no quadro do acerto contra um alvo REAL; golpe levado → reação; esquiva
  → rastro; borda → cede ao estável e retoma; custo em ms.
- **Desempenho:** `Perf.add("rig_<nome>", …)` na lógica e `rig_<nome>_desenho` no `_draw`; medir 4 estáveis × 4 novos com
  `--perf-derruba=DIR --perf-dur=45 --modelos=0,0,0,0` (`docs/manuais/desempenho.md`). MP13: ~0,3 ms por robô.

## 6. Armadilhas já pagas
- `robot.rect()` usa a posição LOCAL; a global tem o deslocamento da faixa do HUD (56 px): testes usam `r.position`.
- Medir a caixa do alvo NO quadro do acerto (depois o empurrão já moveu o alvo).
- Capturas longas junto com a bateria estouram o tempo: rodar uma coisa de cada vez.
- Arquivos `.gd.uid` novos são versionados (convenção do projeto).
- Pose fiel à arte não basta: avaliar sempre EM MOVIMENTO, a 1×, no jogo (MP13 teve 3 em pose e 2 em movimento).
- Corpo de cores fixas perde a leitura de quem é quem: a cor do jogador tem de estar no corpo desde o conceito.
