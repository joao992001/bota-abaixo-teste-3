# Bota-Abaixo — estado do projeto (2026-11-24)

Leia isto primeiro ao retomar o projeto numa sessão nova. Histórico de decisões: `docs/decisoes.md`.
Repositórios (GitHub privado, ramo `main`): `joao992001/bota-abaixo` = versão estável (não mexer) ·
`joao992001/bota-abaixo-teste-2` = cópia anterior (congelada) · **`joao992001/bota-abaixo-teste-3` = cópia para as mudanças estruturais grandes (trabalhe aqui).**

## ▶ Retomar aqui (sessão nova) — atualizado 2026-12-06 (LAB02.04 — pernas do MA02 em tubo robusto, branch experimental)
**Claude novo? `docs/COMO_TRABALHAR.md` §9 (passo a passo de quem assume) + §8 (kit de ferramentas). Prompt para colar: `docs/PROMPT_UNIVERSAL.md`.**
**▶ (2026-12-06, sessão 017desNJ…) LAB02.04 · PERNAS DO MA02 REDESENHADAS (só laboratório).** Tubo grosso e compacto
com a mesma textura; registro: seção LAB02.04 de `docs/revisoes/lab02_01_ataques.md`; vídeo `out/videos/lab02_04_pernas.mp4`.
**Próximo:** avaliação do usuário.
**▶ (2026-12-06, sessão 017desNJ…) LAB02.03 · PERNAS DO MA02 CORRIGIDAS (só laboratório).** Registro: seção LAB02.03 de
`docs/revisoes/lab02_01_ataques.md`; vídeo `out/videos/lab02_03_pernas.mp4`. **Próximo:** avaliação do usuário.
**▶ (2026-12-06, sessão 017desNJ…) LAB02.02 · AJUSTE FINO DO COMBATE DO MA02 ENTREGUE (só laboratório).** Continuidade
dos leves, AP02 com mais corpo, acerto alvo/chão/vazio, giz de cera, roteiro livre. Registro: seção LAB02.02 de
`docs/revisoes/lab02_01_ataques.md`. **Próximo:** homologação do usuário → encerrar o piloto e consolidar a metodologia.
**▶ (2026-12-06, sessão 017desNJ…) LAB02.01 · ATAQUES DO MA02 COREOGRAFADOS NO LABORATÓRIO, ENTREGUE na branch experimental
(não reintegrado).** 3 leves distintos (AL01–AL03) + 2 pesados (AP01, AP02 escolhido), continuidade e efeitos; só visual
(motor intacto). Lab `-- --lab01` → B (banco LAB02). Registro `docs/revisoes/lab02_01_ataques.md`; vídeos `out/videos/lab02_*.mp4`.
**Próximo:** só com a avaliação do usuário por golpe.
**▶ (2026-12-06, sessão 017desNJ…) DV08.01 · LAB01 — ANIMAÇÕES DO MA02 REFEITAS EM LABORATÓRIO ISOLADO, ENTREGUE na branch
experimental (não reintegrado).** Usuário aprovou identidade e montagem do MA02 e reprovou a animação. Laboratório
`-- --lab01` (`game/tests/lab01.gd`); rig e poses refeitos (registro `docs/revisoes/dv08_01_lab01.md`, vídeos
`out/videos/lab01_*.mp4`). **Próximo:** só com a avaliação do usuário por ação (A01–A09).
**▶ (2026-12-06, sessão 017desNJ…) DV08 · OP01 — MARRETÃO V2.0 (pacote MA02) ARTICULADO E JOGÁVEL, ENTREGUE na branch
EXPERIMENTAL `claude/dv08-marretao-ma02`; aguardando a avaliação do usuário.** Primeiro personagem da nova direção (DV02)
feito a partir do pacote da direção de arte, sem redesenho. Liga com `-- --ma02` (todos os Marretões) ou `-- --ma02=1`
(só P1); **sem a flag o jogo é o estável** (nenhum rig criado). Mecânica, hitbox, física, controle e combate intactos
(A/B `fisica_diferente_em=0`). Peças: arte `art/src/ma02/` → `game/assets/robo/ma02/`; montagem `data/rigs/marretao_ma02.json`;
rig `game/player/rig/rig_ma02.gd`; laboratório `--ma02lab=DIR`; teste `--so=ma02`; captura `--capab=DIR --capab-rig=ma02`;
retrato do HUD em `game/ui/retrato.gd`. Registro, desempenho e pendências: `docs/revisoes/dv08_marretao_ma02.md`
(nº 1: arma de spell na mão devolve o corpo estável). **Próximo:** só com a avaliação do usuário; não ampliar para outros
personagens sem aprovação.
**▶ (2026-12-05, sessão 018QUPBQ…) DV02 — NOVA DIREÇÃO DOS PERSONAGENS; experimentos anteriores ENCERRADOS.**
A direção descontinuou a aparência e a linguagem corporal usadas até agora (RC05, DV01, MP13). Nova referência de
PRINCÍPIOS: Ultimate Chicken Horse, sem copiar — pequenos robôs operários improvisados, desajeitados e engraçados, cabeça
grande, membros elásticos, botas e ferramenta exageradas, cores chapadas, contorno orgânico; movimento cartunesco e vivo
sem perder controle. Regra prática no topo de `docs/estilo_visual.md`; registro e metodologia (conceito → montagem mínima
→ demo curta → escala real → validar → ampliar) em `docs/revisoes/dv02/DV02_redirecionamento.md`. **MP13 removido** do
projeto (último estado `798fff9`); RC03–RC05/DV01 encerradas sem apagar (base técnica). Técnica que fica:
`docs/manuais/rig.md`; captura A/B geral `--capab=DIR --capab-rig=rc05` (`game/tests/cap_ab.gd`). O jogo estável não
mudou. **Próximo:** esperar o conceito simplificado do Marretão da direção de arte; até lá, nenhum visual novo de personagem.
**(antes, encerrado na DV02) MP13 — Marretão articulado com o pacote de arte MP11/MP12**, jogável sob `--mp13`, física
idêntica ao estável, 13/13 testes; não aprovado (quem-é-quem 1, movimento 2). Removido; registro
`docs/revisoes/mp13_marretao_articulado.md`, código em `798fff9`.
**▶ (2026-12-04, sessão 018QUPBQ…) DV01 SUSPENSA — a proposta (A Operário de brinquedo) NÃO foi aprovada artisticamente.**
A direção de arte do projeto assume a concepção visual dos personagens (design, proporções, identidade, peças, expressões,
referências de poses) e enviará o material aprovado; o trabalho seguinte é só a implementação técnica na Godot.
**Não produzir novas versões visuais até receber essa documentação.** Código, infraestrutura, rig e experimentos
preservados (`art/src/dv01/`, `art/out/dv01/`, `docs/revisoes/dv01_direcao_visual.md`, RC05 e anteriores). Nada no jogo mudou.

**(antes) RC05 — PRIMEIRO PERSONAGEM COMPLETO E INTEGRADO ENTREGUE (EXPERIMENTAL), não aprovado pela direção.** Marretão articulado com a arte oficial (`data/rigs/marretao_rc05.json`, fonte `art/src/rc05/monta_rc05.py`):
guarda, locomoção, salto, rápido R1, pesado/carregado C3.1, reações/arremesso/recuperação e esquiva própria. Liga com
`-- --rc05` (todos) ou `-- --rc05=1` (só P1, para comparar); **sem a flag o jogo é o oficial estável** (nenhum rig é
criado). Combate, hitboxes e controller sem mudança. Reserva no corpo oficial: armadura/mecha/forma, arma de spell,
pendurado/subindo/congelado. Vídeos `out/videos/rc05_*.mp4`, pranchas `art/out/rc05/`, zip
`out/build/windows/Bota-Abaixo-RC05-Marretao.zip` (fora do git). Teste `--so=rc05` (8/8); bateria 734 ok / 0 falhas.
Registro e pendências (R1 proporção é a principal): `docs/revisoes/rc05_marretao_integrado.md`. Só Linux executado; o
.exe não foi rodado e não houve partida jogada à mão. Não seguir sem avaliação.
**▶ (2026-12-04, sessão 018QUPBQ…) RC04 FASE 2.2 — ATAQUE RÁPIDO (piloto do formato de ação) ENTREGUE, aguardando a
direção.** R1 = `data/rigs/marretao_rc04r1.json` (C3.1 + rápido novo, `modo: "acao"`, caminho isolado no `rig_novo.gd`;
combate intacto). Face no alvo a 0,00 px em N+2 de 40 a 108 px, andando, investida, virada e combo; volta à guarda no
quadro em que o motor devolve o controle. Vídeos `out/videos/rc04_f22_*.mp4`, folhas `art/out/rc04/f22/`, .bat
`RC04-F22-Rapido-Oficial-C31-R1.bat`, regressão `C31xR1`. Limitações e sequência proposta:
`docs/revisoes/rc04_f22_ataque_rapido.md` §7–§8. Não seguir sem avaliação.
**▶ (2026-12-04, sessão 018QUPBQ…) RC04 FASE 2.1 — AUDITORIA VISUAL DO MARRETÃO ENTREGUE, atividade ENCERRADA.** Só
diagnóstico: vídeo 60 fps OFICIAL × LAB C3.1 (`out/videos/rc04_f21_auditoria_60fps.mp4`), inventário A/B/C, A–E,
identidade, ficha do rápido, pendências, parecer do revisor: `docs/revisoes/rc04_f21_auditoria_visual.md`. Maiores
problemas do LAB: contato do rápido (lógico N+2 × visual N+10), esquiva inexistente, cabo "mastro". Próximo (só com
aprovação): golpe rápido como piloto do formato de ação.
**▶ (2026-12-04, sessão 018QUPBQ…) RC04 FASE 2.0 — INFRAESTRUTURA DE ANIMAÇÃO ENTREGUE, atividade ENCERRADA.** Regressão
das versões A/C/C2/C3/C3.1 dentro da bateria (telemetria byte a byte, `tests/anim_ref/`), ferramenta única
`python3 tools/anim.py` (regressao ~31 s, rodar, medir, comparar, folhas, videos, revisao, lancadores, binario), .bat por
lista, formato de ação especificado (não implementado). Nenhuma animação/rig/combate mudou. Registro, comandos, cobertura,
demonstração de falha e limitações: `docs/revisoes/rc04_f20_infraestrutura.md`. Próximo (só com aprovação): avaliação
visual breve das animações do Marretão, depois o golpe rápido como piloto.
**▶ (2026-12-04, sessão 018QUPBQ…) RC04 FASE 1 ENCERRADA; transição para a FASE 2 (metodologia).** A direção selecionou
a C3.1 como referência experimental do pesado (aprovação provisória; sem C3.2; oficial NÃO substituída). Entregue a
retrospectiva com princípios universais × soluções do Marretão × hipóteses, auditoria das ferramentas, fluxo
simplificado, inventário das animações do Marretão, cronograma F2 e recomendação: `docs/revisoes/rc04_f2_retrospectiva.md`.
Pendências D1–D10 + método: `docs/pendencias_animacao.md`. **Não produzir animação nem refatorar antes da avaliação da
direção.**
**▶ (2026-12-04, sessão 018QUPBQ…) RC04 FASE 1.5 — C3.1 ENTREGUE; rodada isolada do pesado ENCERRADA (desenvolvimento
interrompido por pedido do usuário), aguardando a avaliação prática da direção.** C3.1 = C3 com rebote espalhado em +1…+3
(E01), volta R02 (E02/E03) e saída para o controle no espaço da TELA (E04: sem molinete, pico ≤ 25°/q); impacto, tempos e
combate idênticos. `data/rigs/marretao_rc04c31.json` (fonte `art/src/rc04/f15/`), vídeos `out/videos/rc04_f15_*.mp4`,
folhas `art/out/rc04/f15/quadros/`, .exe `RC04-F15-C3xC31.bat` (`tools/exportar.sh`; zip em `out/build/windows/`).
Registro, validação (11 situações + 20 interrupções, bateria, editor × binário), defeitos D1–D10 e parecer do revisor
("precisa de outra rodada; não é regressão"): `docs/revisoes/rc04_f15_c31.md`. Nada no jogo; sem M2; C3.1 não substitui a oficial.
**▶ (2026-12-04, sessão 017desNJ…) RC04 FASE 1.4 — C3 EXPERIMENTAL NO MOTOR ENTREGUE, fase ENCERRADA, aguardando a
avaliação do usuário.** C3 = P04 + I01 + apoios, E01 (volta contra alvo IMÓVEL), E02 (I01-alto), E03 (rampa N+17→N+24),
pés alt/rol/contato na trilha por chaves (isolado do RC04; A/C/C2 iguais), saída quando o motor devolve o controle.
11 situações C2×C3 no relógio do motor, critérios `art/out/rc04/f14/C2xC3_criterios.csv`, folhas `art/out/rc04/f14/quadros/`,
vídeos `out/videos/rc04_f14_*.mp4`, .exe controlável `RC04-F14-C2xC3.bat` (gerar com `tools/exportar.sh`). Registro,
bloqueios restantes e parecer do revisor: `docs/revisoes/rc04_f14_c3.md`. Revisor: NÃO APROVA (N+0→contato da C3 melhor
que a C2; a volta tem tranco em +1 e laço de 270°). O molinete ao ceder o controle com virada foi corrigido. Nada no jogo;
sem M2.
**▶ (2026-12-04, sessão 018QUPBQ…) RC04 FASE 1.3 — P04 + LIMITES DO RIG ENTREGUES, fase ENCERRADA, aguardando a avaliação
da direção.** P04 (P03 + trocas pontuais), impacto I01 (−17,5°) × I02 (−7,5°) × I03 (cópias B+/C−/P+), estudos de viseira,
pés e volta, microtestes T01–T03 (vídeos `out/videos/rc04_f13_*.mp4` + telemetria). Tudo na réplica do rig; nada no jogo.
Registro, números, problema estrutural da volta contra alvo parado e recomendação para a C3: `docs/revisoes/rc04_f13_sintese.md`
(fonte `art/src/rc04/f13/`, pranchas `art/out/rc04/f13/`). Não começar C3 sem a direção.
**▶ (2026-12-04, sessão 018QUPBQ…) RC04 FASE 1.2 — ESTUDO DE POSES-CHAVE ENTREGUE, aguardando a SELEÇÃO do usuário.** Três
propostas (P01 peso, P02 transferência, P03 síntese) × 10 momentos, estáticas, no rig real (réplica = Godot; prova
`art/out/rc04/f12/fidelidade_rig_godot_x_replica.png`). Pranchas `art/out/rc04/f12/`, fonte `art/src/rc04/f12/`
(`python3 art/src/rc04/f12/pranchas.py`), registro + parecer do `revisor-animacao` + recomendação (P03 como base) em
`docs/revisoes/rc04_f12_poses.md`. Nada entrou no jogo; A/C/C2 intactos; sem C3 funcional até a escolha.
**▶ (2026-12-03, sessão 018QUPBQ…) RC04 FASE 1.1 — C2 ENTREGUE, aguardando avaliação.** O parecer do usuário aprovou continuar
(A 20/40, C 26/40) sem consolidar como padrão; C2 = C com outro tempo (sem pausa, descida em 6 quadros, N+24 igual;
`data/rigs/marretao_rc04c2.json`; vídeos `out/videos/rc04_AxCxC2*.mp4`; tecla 3 no .exe). Depois, um por vez: pose de
impacto → clarão → recuperação. **Antes (F1):** marretada PESADA do Marretão, A (RC03b) × C (RC04). C = pose por quadro no relógio do motor + IK só de contato (`data/rigs/marretao_rc04.json`, fonte
`art/src/rc04/poses_pesado.py`); A (`marretao.json`) intocada. Registro, números e como rodar: `docs/revisoes/rc04_marretada.md`.
Vídeos `out/videos/rc04_AxC*.mp4`, quadros/curva/telemetria `out/estudos/rc04/`, .exe `Bota-Abaixo-RC04-Marretao.zip`
(`-- --rig04`). Instaladas a skill `direcao-animacao` e o agente `revisor-animacao` (aprovados na F0). Próximo: nota do usuário
na rubrica; se aprovar, rápido e reações (uma ação por vez). RC03c substituída. Guindaste SUSPENSO; Marretão NÃO é
esqueleto-mestre; combate do jogo NÃO mudou.
**▶ (2026-12-03) RC02 — reformulação do combate (PRIORIDADE do usuário): M0 entregue, aguardando decisões** — ver AGUARDANDO
USUÁRIO no `docs/BASTAO.md` e `docs/revisoes/rc02/M0_auditoria_e_proposta.md`. Diretriz completa enviada pelo usuário (RC02):
não mexer no combate antes da aprovação; M2 só em laboratório isolado.
**▶ (2026-12-03, sessão 017desNJ…) Fundação do Canteiro REFEITA — conceito APROVADO, implementação PAUSADA** a pedido do
usuário (vem uma mudança mais importante). Tudo no item PAUSADO da FILA do `docs/BASTAO.md` (fotografia
`art/out/fase1/fundacao_v2.png`, conteúdo aprovado e próximo passo exato). Também hoje: manômetro recalibrado (0–100%, 3 faixas
da regra) e .exe `Bota-Abaixo-windows-2026-12-03-manometro.zip`.
**▶ A64 (2026-12-02, sessão 017desNJ…):** usuário jogando: combate destrói demais; recusou tirar o dano da luta → **peças com vida ×2** (`canteiro.vida_mult` 2) e **crítico = 4** (era quebra na hora). Bots só lutando, aos 90 s: Canteiro 34→20%, Cargueiro 49→33%. .exe enviado; aguarda ele jogar. Bateria 700 ok + 2 testes ajustados; `renascer` instável com evento G04. A63 segue aguardando aprovação.
**▶ PASSAGEM (2026-12-02, sessão 01HthQDx…):** em andamento **A63 — engenhocas e eventos do tema do Cargueiro**: o usuário escolheu
5 eventos (G15 Gaivotas Ladras, G16 Raios, G17 Cardume, G18 Baú do Tesouro, G19 Neblina do Mar) e 7 engenhocas (A09 Bomba de
Profundidade, A10 Âncora, C06 Arpão, C07 Rede de Pesca, C08 Mangueira de Incêndio, D07 Boia Salva-vidas, T08 Mecha Submarino); fichas em
`docs/fases/derruba/f2_cargueiro/{eventos,spells}.md`; prancha de conceito `art/out/fase2/elementos_tema.png` ENVIADA, falta ele aprovar
e escolher a ordem (sugestão: Baú do Tesouro e Arpão primeiro). Ele também está testando o .exe (Cargueiro no menu + A62).
**▶ FASE 2 (2026-11-29, sessão 01HthQDx…):** plataformas A57 nas 3 cenas (Destroços = A59 mangue com contêineres nos galhos); perigos refeitos no padrão de animação e APROVADOS: M1 contêiner, M2 gancho, M3 onda (A58), M4 maré, M5 boia, M6 rede, M10 tubarão; M7 cúpula virou A60 (a cúpula inteira alaga 13 s e seca; 4 rachas); **transições v2 (A61) aprovadas**: tempestade+raio+clarão → ilha · Kraken afunda o navio → Atlântida (`game/modes/trans_cargueiro.gd`); **M12 Kraken em Atlântida** aprovado (`mec_kraken.gd`). Bateria completa: **702 ok, 0 falhas**. M8 lustre, M9 concha e M11 gêiser também refeitos e aprovados: **todos os perigos M1–M12 aprovados**. **A62 (2026-11-29): combate menos destrutivo no jogo todo** (fontes de dano medidas por `canteiro.estat` + `--estudo-destruicao=N [--estudo-arena=ID]`). **Cargueiro disponível no menu** (eventos G02/G06/G10) e .exe enviado: o usuário vai testar e depois definir engenhocas/eventos novos do mapa. Bateria 703 ok. `tools/captura_etapas.sh`: bot = J (marretada pesada do teclado A); precisa de `xdotool`.
**▶ FASE 2 · CENA 1 (2026-11-28):** M3 onda refeita como animação procedural e APROVADA (`mec_onda.gd`, manual `docs/manuais/animacao.md`);
plataformas no tema do mar APROVADAS — **A57: peças do tema + apoio visível, fases recheadas de plataformas** (prancha
`art/out/fase2/plataformas_cena1_novas.png`, fonte `art/src/cenarios/f2_plataformas.py`). Falta levar ao jogo e refazer M1/M2:
passos exatos no bloco da Fase 2 do `docs/BASTAO.md`.
**Comece por `docs/COMO_TRABALHAR.md` e pelo quadro `docs/BASTAO.md` (tarefas em andamento de cada chat, arquivos
reservados e o próximo passo exato — o gancho de início de sessão já mostra).** Branch de trabalho: `claude/practical-maxwell-hldv9n` (tudo commitado e enviado;
bateria completa 623 ok, 0 falhas no último commit). O usuário APROVOU todos os visuais até aqui (lotes 1 e 2 + mochila + Corredor).

**Ideia em espera (2026-11-28):** online via **Steam Remote Play Together** (sem netcode; anfitrião no PC, convidados em
PC/Steam Deck/celular/TV pelo Steam Link; consoles não). Só quando o jogo for para a Steam. Netcode próprio: não agora.
**▶ CORREÇÕES URGENTES DO CANTEIRO (2026-11-28) — A56:** (1) **regra dos 90 s**: só a verificação de tempo decide a rota
(90 s com 4 vidas, ±15 s por vida; < 35% fica · 35–70% Fachada · ≥ 70% subterrâneo; o A53b virava em ~20 s) — estudo
`--estudo-destruicao=N [--estudo-nivel=2 --estudo-eventos=3 --estudo-regra]`; (2) **caixas de engenhoca no subterrâneo**
(`spells.spawn_points` usa o chão firme quando faltam peças); (3) **FPS da G03** (porcas em atlas + teto 24; `--perf-cena=2
--perf-evento=G03`); (4) **controle principal**: só o 1º controle conectado (e o teclado) mexe nos menus, quem pausou mexe na
pausa, em MAPEAR/TESTAR o controle escolhido assume até voltar (`PlayerInput.principal`, `menus.dono`, etiqueta PRINCIPAL no hub).
Testes `--so=caixas_subsolo,principal,verificacao,etapas`. Falta o usuário jogar para confirmar os números.
**▶ BOTS EDITÁVEIS NA ENTRADA FEITO — A52** (prancha `art/out/ui/jogadores_bots.png`): R1/RB edita o próximo bot (borda e
etiqueta "P1 EDITANDO"), ▲▼ linha, ◄► ROBÔ/VISUAL/COR/DIFICULDADE (capacetes), TIRAR BOT tira só ele, VOLTAR volta ao próprio
cartão; Y com a mesa cheia não tira mais todos. `main.gd` (`_proximo_bot`, `_editar_bot`), `hud.gd` (`_bot_card`).
**▶ FASE 2 · BLOCO C FEITO (2026-11-28):** água + perigos M1–M11 do Cargueiro no jogo (M7 racha, M8 lustre, M9 concha, M11 gêiser
nesta passada); testes `--so=agua,m1..m11,cargueiro,mapa` verdes; capturas `art/out/fase2/uso/`. Usuário: "faltam muitos ajustes
visuais, depois a gente lapida" → FILA. **Antes de capturar num contêiner novo: `godot --headless --path game --import`.**
**▶ BASTÃO CONTÍNUO (2026-11-28):** quadro `docs/BASTAO.md` + gancho `.claude/hooks/session-start.sh` (mostra o quadro em todo
chat novo) + regras em `docs/COMO_TRABALHAR.md` §6. Até 3 chats na mesma branch: pegue a tarefa no quadro, envie a cada passo.
**▶ FASE 2 · DOSSIÊ APROVADO (A55) + BLOCO A FEITO** (`levels/cargueiro_perdido.lvl`, manifesto, `--so=cargueiro` verde com as 2 rotas,
vitrine `--cargueiro=DIR`; fase escondida do menu até ficar jogável). Próximo: bloco B (arte) — ver FILA do `docs/BASTAO.md`.
**▶ (anterior) FASE 2 · DOSSIÊ COMPLETO** (`docs/fases/derruba/f2_cargueiro/DOSSIE.md`: situação, 5 perguntas,
plano A–F). Novo nesta passada: fichas das 3 cenas iguais às fotos, fundo vivo, regra da água com números, eventos G15–G19,
engenhocas na água + A09/D07, skins K16–K20, storyboard das 2 transições `art/out/fase2/transicoes.png`.
**▶ FASE 2 · CARGUEIRO PERDIDO — biblioteca + esquema (aguardando aprovação)**: tema fundo do mar descendo (APROVADO); 3 cenas
Cargueiro no Alto-Mar → Destroços do Cargueiro (40%) / Atlântida (65%) (APROVADO); regra-assinatura ÁGUA; estruturas/perigos/eventos
PROPOSTOS em `docs/fases/derruba/f2_cargueiro/`. Fotografias `art/out/fase2/cena*.png` (fonte `f2_prancha.py`): cena 1 APROVADA (v3, navio = moldura,
luta em plataformas); 2a/2b refeitas no mesmo princípio, aguardando aprovação. Depois: manifesto + .lvl + arte (blocos A–F).
**▶ EQUILÍBRIO DA DESTRUIÇÃO — A53b (substituído pelo A56)** (meta 65% a qualquer momento → subterrâneo; 40% no tempo → Fachada; luta quebra mais;
reação em cadeia). Falta o usuário jogar para confirmar. Também: menus com segurar-repete e o fluxo configurar/selecionar mapa termina
na escolha dos personagens.
**▶ PROJETOS DE DEMOLIÇÃO v2 FEITO — A53** (prancha `art/out/ui/projetos_v2.png`, vídeo `out/videos/projetos_v2.mp4`, vitrine
`--projetos=DIR`): cena única em papel e giz (tickets dos ganhos, prédio do projeto, bola da grua derruba 1 andar por ponto,
contador de casas; completo = poeira + cartaz LIBERADO!/EM BREVE; sem mapa a liberar = "+N GUARDADOS"). Mapas a liberar em
`progressao.mapas_a_liberar` (vazio hoje). Arte `art/src/ui/projetos_export.py` → `game/assets/ui/projetos/`. Próximo: perguntar.
**▶ SESSÃO 7 (cont. 5): CONTROLES PROFISSIONAIS FEITO — A51** (prancha `art/out/ui/controles_v2.png`, aprovada 2026-11-28).
Modelo pelo fabricante/produto (DualSense, DualShock 4, Xbox Series/One/360, Switch Pro, genérico); OPÇÕES ▸ CONTROLES =
central com um cartão por aparelho (pisca "é este!" ao apertar) → MAPEAR só aquele aparelho (principal + alternativo, troca
automática, direções aceitam qualquer analógico/botão, Esc/Shift/Ctrl proibidos, salvar/restaurar) → TESTAR ao vivo (teclado:
os dois lados + teste de fantasma). Teclado novo: A = WASD + G/Espaço H J Y U; B = setas + numérico 1–5 (notebook K L Ç O P).
Arte em papel e giz `art/src/ui/controles_arte.py` + `controles_export.py` → `game/assets/ui/controles/`; ícones também nas dicas
(`Kit.pad_btn`). Bateria 573/573. Falta testar com controles REAIS (só simulados aqui). Próximo: perguntar ao usuário.
**▶ SESSÃO 7 (cont. 4): HUD DE CIMA VIVO FEITO — A50** (retrato animado, número que pula, maleta da engenhoca com/usando,
perigo e fora; vídeo `out/videos/hud_vivo.mp4`, vitrine `--hud=DIR`). Próximo: perguntar ao usuário.
**▶ SESSÃO 7 (cont. 4): DESEMPENHO — 2ª passada FEITA** (protocolo completo em `docs/manuais/desempenho.md`: orçamento,
sonda `Perf` com marcadores por subsistema, cenário `--perf-derruba` (+ `--perf-partidas=N` sessão longa, `--perf-vaza`),
regras de ouro, teste `--so=desempenho` na bateria). Corrigido: busca dos bots fatiada, sorteio de eventos espalhado,
`modos.json` relido a cada chamada (picos de 10 ms em caixa/eliminação), `is_solid` com lista por chamada, renascimento no
mapa todo, e 2 VAZAMENTOS entre partidas (cache de estilos e formas de colisão órfãs). Quadros acima do pico: 2,2% → 0,3%.
Próximo alvo de desempenho: cartões do HUD (~1,2 ms/quadro, constante).
**▶ SESSÃO 7 (cont. 3): DESEMPENHO — 1ª passada FEITA** (protocolo `docs/manuais/desempenho.md`, sonda `Perf` +
`--perf-derruba=DIR`). Corrigido: corações do placar (triangulação falhando a cada quadro, ~7 ms), chave do cache de estilos
(`Kit._sb`) e rota dos bots (1 cache para 4 bots → picos de 16–30 ms; agora rota por alvo). Pior caso: CPU 41,8 → 28 ms em
média, p99 88 → 56 ms (contêiner com GL por software; num PC é 3–5× menos). Próximos alvos listados no manual.
Obs.: uma sessão paralela tinha refeito o combate (r2) sem ver o A47 — esse trabalho duplicado ficou só no `git stash`
local ("combate r2 desta sessão"), NÃO entrou na branch.
**▶ SESSÃO 7 (cont. 2): SKINS v2 FEITAS** — 15 skins (3 por robô) aprovadas e no jogo (`art/src/robos/skins_lote.py --jogo`,
biblioteca `docs/fases/derruba/f1_canteiro/skins.md`, vídeo `art/out/skins_v2/skins_no_jogo.mp4`). Corrigido: Defesa sumia (config
salva antes dela → agora engenhoca nova entra acesa) e a tela de engenhocas cabe inteira (grade se ajusta). .exe entregue.
Próximo: perguntar ao usuário. Pendência menor: joelheiras das skins do Marretão não aparecem no jogo (membros são do código).
**▶ SESSÃO 7 (cont.): RECOMPENSAS + MAPAS FEITO — A49** (pranchas `art/out/recompensas/g1–g3, m1`, aprovadas 2026-11-27):
gangorra = A · Balança da grua (`game/ui/fim.gd`, arte `art/src/ui/premio_export.py` → `game/assets/premio/`); caixas sem texto
que dizem o prêmio (skin = figurino com cabide; engenhoca = maleta de aço; evento = caixote com sirene); presente em 5 tempos
(decide → sai de cena → voa ao centro → treme e abre → prêmio grande no pedestal com nome e NOVO; vídeo
`art/out/recompensas/v_gangorra_presente.mp4`). Mapas em grade 3 × 3 com páginas (◄► na borda desliza; `game/ui/menus.gd`).
Skin revelada aparece com o visual padrão até as skins K1–K5 serem refeitas.
**▶ SESSÃO 7: D (combate) FEITO — A47; A (animação dos robôs no jogo) FEITO — A48 (poses das animações aprovadas, cabeça com mola, jeito de andar)** (prancha `combate_r3.png`, vídeo `out/videos/combate_r3.mp4`). Pendências que sobram: C) skins K1–K5. (Os 7 pontos da avaliação de interface JÁ estavam feitos desde a sessão 2 — A22–A26; conferido em 2026-11-27, captura `out/videos/interface_atual.png`.) Perguntar ao usuário qual segue.
**▶ PRÓXIMO PASSO:** Auditoria das engenhocas — ATAQUE CONCLUÍDO (lotes 1–4, A38–A41) e a subida da coluna do A06 REFEITA
(sessão 6, A42: sai de um buraco em 0,35 s, passa do ponto e assenta com tranco, rachaduras escuras, poeira dos dois lados,
o rival sobe COLADO no topo e é lançado aos 60% da subida; colisão cresce junto; faixa zebrada grossa; ícone = cravadeira;
vídeos `out/videos/a06_coluna*.mp4`). **Controle FEITO** (A43: só o C03 Gancho muda — agarrou embaixo/na quina de estrutura alta → sobe por cima; o resto fica).
**Defesa lote D1 FEITO** (A44: classe nova verde/cúpula/capacete; D01 Âncora de Contrapeso, D02 Airbag de Obra passivo;
vídeos `out/videos/defesa_lote1*.mp4`) e **lote D2 FEITO** (A45: D03 Para-choque de Mola; D04 Cortina de Poeira — o
Remendo Rápido foi reprovado; vídeos `out/videos/defesa_lote2*.mp4`) e **lote D3 FEITO** (A46: D05 Capacete de Aço,
D06 Boneco de Teste; vídeos `out/videos/defesa_lote3*.mp4`). Defesa = 6 engenhocas (D01–D06), APROVADAS pelo usuário. **A auditoria das engenhocas (Ataque, Controle,
Defesa) está CONCLUÍDA e APROVADA pelo usuário (2026-11-27).** Próximo: o usuário escolher entre as pendências; pendências antigas abaixo (skins K1–K5, prancha de
combate r2, números provisórios, 7 pontos da avaliação de interface).
**Lição da sessão 5:** arte copiada para `game/assets` só aparece depois de `godot --headless --path game --import`; conferir
SEMPRE de perto (recorte) antes de entregar — o usuário reprovou o lote 3 na 1ª entrega por isso.
APROVADAS em `docs/revisoes/auditoria_engenhocas.md`, seção "Propostas APROVADAS"). Depois lote 4 = A06 Bate-Estaca (vira
lançador: coluna de concreto que lança para cima e fica de plataforma) + A07 (cada robô arremessa a SUA arma). Depois: pedir
ao usuário as notas do CONTROLE (C01–C05; proposta: C04 Teleporte → Defesa) e criar a classe nova DEFESA (ideias levadas:
Âncora de Contrapeso, Airbag de Obra, Para-choque de Mola, Remendo Rápido, Botas Magnéticas; PROIBIDO escudo na mão — S28).
**Fluxo que o usuário aprovou (repetir igual por lote de 2):**
1. Prancha 4 tempos (preparo → ação → impacto → resultado) + arte nova da arma em `art/src/robos/eng_ataques.py`
   (`prancha()` = lote 1, `prancha2()`/`--l2` = lote 2; criar `prancha3()`/`--l3`). Render: `NODE_PATH=$(npm root -g) python3
   art/src/robos/eng_ataques.py --l3` → `art/out/robos_v2/eng_ataques_l3.png`. Mandar ao usuário e ESPERAR aprovação.
2. Código em `game/modes/spells.gd` (+ pose em `game/player/robot_visual.gd`), números em `data/modos.json` (edição
   PONTUAL; nunca regravar o JSON inteiro), arte exportada por `exportar_jogo()` (`--jogo`) no espaço de design 128x64 com
   a pega/bico de `RobotVis.SPELL_TOOLS` → copiar para `game/assets/spells/`.
3. Testes em `game/tests/driver.gd` (`spells_test`), rodar `--so=spells,combate,bots`; captura `--spells=DIR
   --so-spells=ID+...` (há segmentos extras: A01cheio, A02corte) → vídeo com ffmpeg (30 fps = tempo real; 10–12 = lento).
4. Commit + push, registrar decisão (A40…) em `docs/revisoes/reformulacao_derruba.md`, marcar o lote na auditoria.
**Lições desta sessão:** impacto tem que parecer do cenário (poeira cor de concreto, lascas com borda escura — o usuário
reprovou rachadura amarela em zigue-zague e a textura `laje_2` com fita zebrada: peça destruída por engenhoca desaba direto
com `ct._collapse(p)`); tiros saem do bico DESENHADO (`muzzle()` lê o meta "bico" gravado em `draw_robot`); testes que
dependem de sorteio precisam de `seed()` (bots e renascer já têm). A laje cai por TRECHO de 4 tiles; o núcleo nunca cai.

**Feito nesta sessão (decisões A28–A35 em `docs/revisoes/reformulacao_derruba.md`):**
- Elenco A27 no jogo; Guindaste (G2 Lança) e Escavadeira (E2 Trator) refeitos (A28). Ids internos antigos mantidos:
  picareta=Guindaste, chave=Solda, britadeira=Brita, pa=Escavadeira.
- Engenhocas em 3 classes (A31): sai Andaime Relâmpago e Controle Remoto; Carga Remota → Ataque; Propulsor → MECHA JATO.
- ARMADURAS = MECHAS pilotados ameaçadores (A29) com silhueta própria; Bola sem corrente, fica em pé e fecha em bola
  SEGURANDO o especial. Habilidades (A30): Broca dash furando (segurar), Para-Raios (ex-Soldador) raio em cadeia 3 alvos
  + metal, Fornalha fogo de partículas 8 direções, Empilhadeira agarra/arremessa, Jato voa. Tamanho ≈ 2 blocos (A32).
  Modo mecha (A33): atributos recebe/empurrão/causa por mecha (`demolicao.modo_mecha`), golpe LEVE/PESADO próprios.
- Animação ARTICULADA (A34): `RobotVis._draw_mecha` = esqueleto com IK (coxa/canela/pé, braço/antebraço), pé plantado
  (`walk_d`), estilos `MECHA_ESTILO` e golpes `MECHA_GOLPES`. Peças: `art/src/robos/armaduras_export.py` → `game/assets/mecha`.
- Cartucho de Mecha na mão + holograma, ativação cravando no peito, ícones = cartucho, duração +50% (A35).
- Vitrines: `--mechas=DIR` (grava pos.json para recortar; `MECHAS_SO=T07` filtra), `--equipa=DIR` (inclui kits T01–T06). Vídeos em `out/videos/`.
- **Sessão 4 (A36):** T07 Minirrobô Veloz virou **MECHA CORREDOR** (variante A Velocista: pernas-lâmina, aerofólio, escapes).
  Velocidade ×1,7, pulo ×1,15; SEGURAR especial = ARRANCADA (3 s de combustível, sobe parede, atropela). Golpes:
  joelhada-relâmpago (leve) e voadora deslizante (pesado). Arte `art/src/robos/mecha_corredor.py` (prancha) → export `--so=T07`.
  `selecao_test` agora calcula as contagens pelos dados (estava desatualizado desde a A31). Vídeo `out/videos/mecha_corredor.mp4`.
- **Auditoria das engenhocas** (`docs/revisoes/auditoria_engenhocas.md`): Ataque decidido; **lote 1 FEITO (A38: A04 cratera +
  A01 carregado), lote 2 FEITO (A39: A02 feixe que corta, A05 rajada que prega)**; próximos lotes A08+E02 → A06+A07; depois notas do Controle e a classe nova DEFESA.
- **A37:** o mecha vai como MOCHILA nas costas antes de ativar (sai o cartucho na mão + holograma). Vitrine:
  `MECHAS_SO=T07 MECHAS_SEGURA=120 MECHAS_MODELO=0..4 ... --mechas=DIR` (anda carregando, card da seleção, ativação).

**PRÓXIMO passo (esperando o usuário jogar o último .exe):** ajustar o que ele apontar na animação dos mechas
(estilos/golpes em `robot_visual.gd`), depois os 7 pontos da avaliação de interface (`docs/avaliacoes/2026-11-26_interface/AVALIACAO.md`).
**Decisões pendentes:** atributos do Corredor (A36) PROVISÓRIOS até o usuário jogar; skins K1–K5 a refazer no
estilo novo; prancha de combate `r2_combate.png` (A/B) sem resposta; números PROVISÓRIOS (atributos dos mechas, 100/60/35%
do raio, limiares 30/70%). Animações do elenco (robôs a pé) no jogo ainda usam as poses antigas, não as dos vídeos.

---
### Histórico (sessões anteriores)
**REFORMULAÇÃO DO DERRUBA v2 (APROVADA 2026-11-25, etapa B = documentação FEITA):** `docs/revisoes/reformulacao_derruba.md`
(aprovado × provisório × pendente + plano C/D) e regras em `docs/manuais/derruba/README.md` (coluna "no jogo hoje").
**Etapa C ENTREGUE (2026-11-26), aguardando aprovação do usuário:** pranchas `art/out/etapa_c/c1–c7` (gerador
`art/src/ui/etapa_c.py`; quadros reais da Rota Total em `quadros_total/`), contrato `docs/manuais/derruba/perfil_salvo.md`,
ficha da Rota Moderada `docs/fases/derruba/f1_canteiro/cenas/fachada.md` (**FACHADA aprovada** 2026-11-26; Andaime Cede = perigo M13).
**Regra nova A14 (2026-11-26): evento = do mapa, vale em TODAS as cenas; o que é de uma cena só é PERIGO da cena (V1–V3 viram
perigos).** Também aprovados: spells mín. 4 sem máx. (A15), manômetro 10–90% (A16), gangorra pela cor final + partida válida ≥ 1 min (A17). Cada prancha lista o que falta DECIDIR. Fotografia da Fachada e storyboard APROVADOS (2026-11-26). **ETAPA C FECHADA (2026-11-26).** **D1 FEITA (2026-11-26):** verificação por tempo × vidas, rotas no manifesto v2 (Fachada pendente → 50–90% fica), diretor removido, G01 de volta, manômetro no HUD; testes `--so=mapa,etapas,verificacao`. **D2 FEITA (2026-11-26):** partida única (vidas 3–6, padrão 4) no Canteiro; resultados com ranking, estrela da sessão, resumo e 4 opções (`--so=resultados`). **D3 FEITA (2026-11-26):** telas de seleção de spells e eventos em mosaico (`ui/selecao.gd`, `--so=selecao`); caixas só sorteiam as acesas; V1–V3 sempre ligados (perigos). **Pendente da A14:** cada evento G# funcionar nas 3 cenas. **D4 FEITA (2026-11-26):** perfil local (`modes/perfil.gd`), gangorra e Projetos nos resultados, cenas descobertas na seleção de mapas (`--so=perfil`). **A14 FEITA (2026-11-26):** os 11 eventos do mapa valem no Térreo e na Fundação (`--so=eventos_cenas`). **D5 FEITA (2026-11-26): FACHADA no jogo** (cena 3, rota moderada por deslize; perigos M10–M13; 11 eventos; `--so=fachada,moderada`; GIF `art/out/fase1_rota_moderada.gif`). **Reformulação do Derruba v2 (C + D1–D5) CONCLUÍDA.** Próximo: o usuário jogar (playtest) e calibrar os números PROVISÓRIOS (P1 tempos, P3 gangorra, P4/P6 pontos).
**Avaliação do usuário no .exe (2026-11-26):** (1) escolher o mapa direto fechava o jogo → CORRIGIDO (`3b40986`: tela de
spells dependia da partida). (2) Pelo SORTEIO as telas de spells/eventos eram puladas → FEITO: o "?" sorteia o mapa e segue para as mesmas telas. (3) Transição para a FACHADA "parece teletransporte" → REFEITA (a laje vira rampa até a Fachada e todos deslizam por ela). (4) Com 3 vidas a verificação chega cedo / 90% é
exagero → proposta do usuário 30%/70% (fica <30, moderada 30–70, total ≥70) A VALIDAR com mais testes (não mudar ainda).
(5) Layout das telas e a abertura não agradam → direção **A "Canteiro vivo"** escolhida (2026-11-26); pranchas `art/out/menus_v2/` (gerador `art/src/ui/menus_v2.py`): menu, mapas, AJUSTES EM ETAPAS OBRIGATÓRIAS (1 Engenhocas → 2 Eventos → 3 Vidas → 4 Detonar) e abertura — APROVADA (A21: trilha 1 Engenhocas → 2 Eventos → 3 Vidas → 4 Jogadores → 5 Detonar; placas em coluna; abertura com robô sorteado). **CÓDIGO FEITO (2026-11-26):** `ui/obra.gd` (kit), menu com placas, mapas no tapume, 5 etapas (`ui/selecao.gd`), abertura nova (`menus._draw_intro`).
**Spells agora se chamam ENGENHOCAS** para o jogador (A20, 2026-11-26); nome interno no código segue `spell`.
**Entregues ao usuário (2026-11-26):** vídeos `out/videos/canteiro_rota_total.mp4` e `canteiro_rota_moderada.mp4` (captura `--video=DIR --arena=canteiro_obras --virada=16 --rota=… --dur=42` **com `--fixed-fps 60`** + `tools/mixar_video.py`) e o `.exe` (`tools/exportar.sh`; modelos 4.7.1 instalados com checksum). `out/` não vai para o git.
**PAUSA DE 2026-11-25 → leia primeiro `docs/RETOMADA_2026-11-25.md`** (o que foi feito, estado no commit `7556692`, decisões pendentes e verificação).
**LIMPA DE SPELLS/EVENTOS (anotações, NÃO executar sem pedido):** `docs/revisoes/limpa_spells_eventos.md`.
**REORGANIZAÇÃO MODULAR (2026-11-25, branch `reorg-modular` → `main`):** comece por `docs/manuais/README.md`. Conteúdo de
cada mapa no manifesto `data/mapas/<modo>/<mapa>.json` (lido por `game/modes/mapa.gd` = MapaReg); classes de spell no
modo; transição de cena aos 90% de destruição com diretor adaptativo (sem cronômetro); biblioteca da Fase 1 em
`docs/fases/derruba/f1_canteiro/`, modelo em `_modelo/`. Pendente (usuário segurou): mapa de teste com 3 cenas para provar
N cenas (o código já lê etapaN/buracoN/koN; só 2 cenas testadas).
**MANUAIS DE CRIAÇÃO (2026-11-24):** `docs/manuais/` — `personagem.md` (universal), `derruba/spell.md`,
`derruba/evento.md`. Seguir SEMPRE ao criar robô/spell/evento e atualizar quando algo novo for aprovado. Mapa: ainda sem manual
(o usuário acha que o mapa do Derruba não está fechado).
**CARTILHA DO MAPA (PROPOSTA, 2026-11-24):** `docs/manuais/derruba/mapa_cartilha.md` + esquema `art/out/cartilha_mapa_derruba.png`.
Fase = cena viva em 2 atos com virada cinematográfica; camadas C0–C4; palco Z1–Z8; mecanismos por fase; composições.
Conceito APROVADO; virada escolhida = A (a obra cede, todos caem e a luta segue na Fundação). Eventos passam a ser DA FASE.
**CATÁLOGO DA FASE 1 (PROPOSTA):** `docs/fases/derruba/f1_canteiro.md` + `art/out/fase1_canteiro_catalogo.png` —
estruturas E1–E18, demolições D1–D12, mecanismos M1–M9, eventos por etapa (+ V1 Concretagem, V2 Desmoronamento, V3 Enchente),
fundo vivo por camada e storyboard da queda. Regras do usuário: demolições e eventos ALEATÓRIOS + dependentes da batalha;
virada CRONOMETRADA (roteiro fixo). **Prancha de arte das 2 etapas feita** (`art/out/fase1_etapa1.png`, `fase1_etapa2.png`) —
**FASE 1 IMPLEMENTADA (2026-11-24, blocos A–E):** virada cronometrada (`modes/etapas.gd`, `level.area`), cena viva
(`modes/cena.gd` + camadas de `art/src/cenarios/fase1_jogo.py`), 9 mecanismos (`modes/mecanismos.gd`), demolições novas
(escoras, passarela, estacas, grelha/poço, entulho da laje), eventos por etapa + V1–V3. Manual oficial: `docs/manuais/derruba/mapa.md`;
skill `criar-fase`. Vitrine `--fase=DIR`. Aguardando o usuário jogar.
**Ajustes pós-playtest (2026-11-25):** drone G09 fora da Fase 1 (travava e era inútil; só volta redesenhado); spells
encaixadas nos 5 corpos (`RobotVis.shoulder_of`, vitrine `--equipa=DIR`); na virada jetpack/armaduras desligam e caixas
caem pelo buraco; caixas nascem abaixo do teto da Fundação (`spells.sky_y`). Pendente: resposta do usuário sobre a S12
(Carga Remota "acerta em tudo").
**Revisão da Fundação (2026-11-25):** transição com câmera em roteiro e queda lenta; poço na terra; bate-estaca com torre;
água transbordando em cachoeiras + jorros do teto; placas/lâmpadas/cordas presas ao cenário. **FASE 1 FECHADA pelo usuário.**
**Método de fases VALIDADO (2026-11-25):** `docs/manuais/derruba/mapa.md` (ordem com aprovações, checklist §5, registro de
erros §7). Próxima fase: seguir a skill `criar-fase` desde o catálogo.
**SOM — pack aprovado VB integrado (2026-11-25):** movimento (passo, pulo, pulo duplo, pouso, dash), golpes (impacto no robô ×
clang na estrutura, nada no vazio), KO fora da arena (1 explosão + música abaixa) e tema Rock Cartoon em loop. Manual
`docs/manuais/audio.md`; teste `--so=som`; prévia com som `tools/mixar_video.py`. Próximo: packs de spells/eventos/cenário
(o usuário vai mandar); até lá não mexer nesses sons.
G05/G09 ganharam função (caixa na carga + gancho que solta; drone conserta e recolhe) — FEITO.
**ÚLTIMO (2026-11-24): ELENCO NOVO DE 5 ROBÔS** (pedido do usuário: os 8 modelos "olhavam para a câmera e batiam com
uma mão"). Marretão (marreta de 2 mãos), Picareta (pernas de pássaro), Chave (mecânico, chave inglesa), Britadeira
(baixinho, monta na britadeira), Pá (cabeça de cabine; a Garra-veículo foi vetada: SEMPRE humanoides). Fonte única:
`art/src/robos/elenco.py` → prancha `art/out/prancha_elenco5.png` (aprovada) + texturas `robo/*_<robô>` e `modelos.json`
com geometria, pegadas (`tool_grip`, `grip2` = mão de trás no cabo), `especial` e 13 QUADROS-CHAVE por robô (parado, corre,
ar, rapido_prep/rapido, rapido2_prep/rapido2, cima, baixo, pesado_prep/pesado_golpe, esquiva, esquiva_ar). O motor
(`robot_visual.current_pose`) mistura esses quadros no ritmo de `controller.json`; o golpe ACERTA no fim do preparo, então a
descida começa dentro do preparo (no impacto a ferramenta já está a 60–65% do golpe). Especiais: Chave gira 360° na pesada,
Britadeira sobe na britadeira, Picareta dá mortal para trás na esquiva, Pá salta apoiada na pá, Marretão dispara agachado
com a marreta de escudo. Regras do golpe iguais para todos. Vitrine: `-- --elenco=DIR [--so-elenco=0+3]`; prancha do motor:
`--robos=DIR`. `robos.py` agora só gera luva/bota/parafuso/marreta (a da spell S19). Aguardando o usuário jogar.
Pendente de resposta: Carga Remota (S12) "acerta em tudo".

Reforma grande em andamento no `teste-2`, pedida pelo usuário em 2026-11-23, nesta ordem:
1. **Robôs: 8 modelos só de aparência** no lugar da Garagem — FEITO (commit 6b089e1); TROCADOS pelo elenco de 5 (acima).
2. **Movimento, combate e animação** — FEITO (2026-11-24), relatório em `docs/relatorio_personagem_combate.md`.
   Golpe rápido (X/□) × marretada pesada (Y/△, preparo/impacto/recuperação, só ela quebra caixote/chão/barril);
   esquiva (RB/RT) no chão e 1× no ar (volta só ao pousar; protege só de golpe/pisão de robô); arremesso com perda de controle
   curta e retorno gradual; hitstop. Animação por molas em tudo (idle com tique, corrida, derrapagem, pivô na virada, pulo,
   mortal no pulo duplo, esquiva com rastro, golpes com arco, atingido com clarão, giro no arremesso, pouso amortecido) e dano
   no corpo em 3 estágios (`dano1..3_<modelo>.png`, faísca, fumaça, plaquinha solta, parafuso voando). Números: `data/controller.json`
   (`ataque_rapido`, `ataque_pesado`, `esquiva`, `arremesso`, `hitstop`) e `modos.json` (`amassometro.rapido/pesado`) —
   VALORES INICIAIS, a calibrar jogando. Vitrine: `-- --combate=DIR` (quadros → GIF). Testes: `--autotest --so=combate`.
2a. **Ajustes do usuário (2026-11-24):** marretada pesada mais custosa (preparo 0,40 s, lentidão no preparo, recarga própria
   de 0,9 s com marreta acinzentada e "plim" ao ficar pronta) e **cancelável**: golpe do rival no preparo INTERROMPE; a
   esquiva cancela o próprio preparo (finta, paga `recarga_cancelada` × recarga). Pulo duplo refeito: chute com jato →
   cambalhota encolhida no eixo do corpo → abre os braços; pousar no meio termina o giro para a frente (antes desgirava no chão).
   Captura quadro a quadro: `-- --pulo=DIR`.
2b. **LABORATÓRIO** (menu principal) — FEITO (2026-11-24): `game/ui/laboratorio.gd` + `levels/laboratorio.lvl`. Medidores,
   bonecos com comportamento, 32 números ajustáveis ao vivo; o usuário calibra jogando e manda os valores (COPIAR) para virar
   o padrão nos JSON. Ajustes salvos ficam em `user://laboratorio.json` e valem no jogo todo (PADRÃO apaga). Testes: `--so=lab`.
3. **Fases e câmera — Relatório 02** (`docs/relatorio_02_cameras_arenas.md`) — FEITO o núcleo (2026-11-24): `levels/canteiro_obras.lvl`
   + `game/modes/canteiro.gd` (laje/andaimes/viga, estados, colisão, pedaços, ciclo), KO no mundo (`level.ko_rect`, `main.ko_blast`,
   explosão `_draw_ko`), câmera adaptativa (`camera: adaptativa`, números em `demolicao.camera`), fases antigas apagadas,
   Batata/Rei/Fuga EM BREVE. Testes `--so=canteiro` (13). Vitrine `--canteiro=DIR`. PENDENTE: IA dos bots em arena aberta
   (caem sozinhos ~40-70% das mortes: freiam tarde na beira, ficam em trecho que cai, recuperação fora do palco); indicador de
   robô fora da tela (só se o teste pedir); calibrar números jogando. Fases só de teste: demolicao, canteiro, mare, piramide.
   Decisões do usuário (2026-11-24):
   - Apagar TODAS as fases do Derruba no teste-2 (e `tools/mapas/`, prévias `ui/arena_*.png`); Batata, Rei e Fuga ficam
     "EM BREVE" no menu (bloqueados). LABORATÓRIO continua (a OFICINA foi incorporada nele em 2026-11-24). Fazer a remoção JUNTO com a entrada do Canteiro.
   - Arena-piloto **Canteiro de Obras** (Derruba), **opção A**: mundo 40x22 tiles (~1,3x a tela), câmera ADAPTATIVA
     (enquadra todos os vivos, antecipa arremesso forte pela velocidade, zoom limitado, nunca decide o KO).
   - **KO no mundo** nos 4 lados (inclusive em cima), declarado no .lvl (`ko:`), sem paredes invisíveis no Derruba;
     espinhos opcionais. Animação de KO: voa girando com rastro → explosão cartoon na linha de KO → peças/parafusos.
   - **Laje central em 6 trechos de 4x2 tiles** (cols 8..31, topo na linha 13): os 2 do meio (núcleo, sobre pilares)
     NUNCA caem; os 4 de fora (sobre escoras) caem DE VEZ. Andaimes (cols 3-7 e 32-36, topo linha 10 = 3 tiles acima)
     e viga pendurada (cols 16-23, linha 8 = 5 tiles acima) também caem de vez. Destruição permanente até o fim da
     rodada; no fim sobra só o núcleo.
   - Estados do trecho: íntegro → rachado → crítico (fita zebrada, treme, range, solta pedrinha) → desaba (pedaços com
     física); a colisão some no quadro em que começa a cair. Gatilhos: SÓ golpes fortes (marretada pesada) + robô
     arremessado batendo forte; ciclo da obra (sirene + luzes + fita zebrada marcando o trecho que vai ceder),
     alternando calma e atividade. Números iniciais no modos.json e no LABORATÓRIO.
   - Arte aprovada: `art/src/cenarios/canteiro_derruba.py` (laje em 3 estados, pedaços, pilares, escoras, andaimes, viga,
     fundo) e pranchas `art/out/prancha_canteiro_derruba_*.png`; robôs por cima: `-- --prancha=DIR`.
   - Ordem: KO + câmera + animação de KO → laje em trechos → gatilhos/ciclo → andaimes/viga → remover fases/EM BREVE →
     testes 2–4 jogadores + bots → GIF + .exe. Priorizar animação/visual da destruição (é a referência dos mapas).
   - Entrega final no formato da seção 11 do relatório (estado anterior, mudanças, parâmetros, testes, pendências, como testar).
4. **Spells + eventos — Relatório 04** (arquivo do usuário; decisões abaixo). Itens e eventos antigos APAGADOS (código, arte,
   testes; sobraram só `itens/dinamite.png` da Batata e `itens/capacete.png` do Rei). **Etapa 1 FEITA (2026-11-24):**
   `game/modes/spells.gd` (caixa mostra a FAMÍLIA, sorteio família→spell com raridade, slot único, encostar pega com slot
   vazio, SEGURAR especial ~0,3 s sobre outra caixa troca e a antiga cai com as cargas e anti-recaptura, toque = usa, eliminação
   limpa) + S01 Punho Pneumático, S03 Canhão Criogênico, S06 Superímã, S10 Andaime Relâmpago, S11 Teleporte, S13 Armadura
   Fornalha (o robô veste a fornalha, rosto na vigia). **Revisão 1 do usuário (2026-11-24) aplicada:** punho com braço de
   tesoura + luva (sai com mola, achata no impacto); canhão volta a CONGELAR (bloco de gelo facetado, agitar ◄► quebra mais
   rápido, golpe no congelado estilhaça com empurrão extra; gelo no chão removido); ímã = 1 carga, SEGURAR puxa todos à frente
   (redemoinho) enquanto a barra dura; andaime arremessado como trouxa que desdobra (tábua em 3 partes + pernas tubulares);
   teleporte = SEGURAR mira (holograma do robô) e SOLTAR vai (vira fio de luz e se remonta); armadura: toque veste, SEGURAR
   solta um jato contínuo com barra de combustível e, acabou, EXPLODE. `game/modes/eventos.gd` novo: aviso→ativo→término, intensidade
   DESLIGADOS/BAIXA/NORMAL/ALTA; G01 Sirene de Demolição (= ciclo do Canteiro, agora disparado pelo evento) e G10 Carga
   Especial (holofotes + 2 cápsulas de paraquedas). Números: `modos.json → demolicao.spells`, `demolicao.eventos`,
   `amassometro.spell_*`. Arte: `art/src/efeitos/spells.py`. Testes `--so=spells` (26). Vitrine `-- --spells=DIR`.
   LABORATÓRIO absorveu a Oficina (removida): DAR SPELL, CAIXA DO CÉU, CAIXAS AUTOMÁTICAS, EVENTO AGORA, ARENA, BOT e os
   números das spells ao vivo; medidores escondem com VOLTAR (B/○, Backspace) ou H.
   **Etapa 1 APROVADA pelo usuário (2026-11-24, "todos muito aprovados").**
   **Etapa 2 FEITA (2026-11-24), aguardando aprovação:** S02 Laser de Corte (mira tracejada → feixe que atravessa robôs, solda
   na parede), S04 Marreta Sísmica (só no chão; marreta gigante dourada; onda pela superfície contínua, para em buraco/parede;
   pular escapa), S05 Rebiteira (rebite reto, ▲/▼ 45°, até 2 ricochetes), S17 Bate-Estaca (faixa zebrada → estaca desce e
   lança para cima, danifica peça do Canteiro), S18 Disco de Corte (rola no chão, bate e volta para a mão), S19
   Marreta-Bumerangue (sem pesada enquanto voa, volta garantido), S20 Canhão de Molas (mola saltitante, BOING forte).
   **Revisão 2 do usuário (2026-11-24) aplicada:** armas carregadas com as duas mãos (marreta vai para as costas; ao
   golpear, a arma vai para as costas), objetos de spell nas costas/mão (marreta sísmica, trouxa do andaime, fornalha,
   disco, controle remoto do bate-estaca); tiros saem do bico de cada arma (`muzzle`); feixe do laser refeito; marreta
   sísmica com arte própria e tremor rico (placas do piso levantando, rachadura incandescente, pedras, anel de choque);
   rebiteira e rebite novos; bate-estaca com mira segurando (como o teleporte); disco e marreta-bumerangue com mais alcance.
   **Etapa 2 APROVADA pelo usuário (2026-11-24, "todos muito bom").**
   **PADRÃO DAS SPELLS (lições das revisões — seguir desde a 1ª versão, para evitar retrabalho):**
   1. Arma = arte própria (SVG em `art/src/efeitos/spells.py`) em `RobotVis.SPELL_TOOLS` + `WEAPONS`: carregada com as 2 mãos,
      marreta nas costas; ao golpear, arma nas costas. Sem arma: objeto em `BACK_PROPS`/`HAND_PROPS`. Nunca ícone balançando.
   2. Tiro/feixe sai de `muzzle(r, id)` (bico real da arte). Projétil grande, com contorno escuro e rastro: fácil de ler.
   3. Segurar = barra de energia sobre a cabeça (`channel` + `energy` + `_draw_bars`) + `bot_hold` para bots.
   4. Precisa de lugar? Segurar mira com o direcional (prévia/holograma), soltar executa; toque = padrão à frente.
   5. Animação: preparo visível (carga, tremor, vapor) → ação com mola (passa do ponto) → impacto (achata, estrela,
      faíscas, tremor de tela) → recuperação. Efeito no chão rico (placas, pedras, poeira, anel), nunca só uma linha.
   6. Alcances generosos (o usuário pediu mais alcance em disco e bumerangue). Sem ajuda a quem perde.
   7. Conferir 1 prancha de quadros-chave antes de entregar; GIF + .exe no fim.
   8. **Mira em 8 direções** (2026-11-24): `aim_vec`/`aim_dir`/`aim_local` — ▲/▼ (▼ só no ar) somam com ◄►; sem nada =
      frente. Braço e arma giram em volta do ombro (`RobotVis.SHOULDER/ARM`), bico idem. Segurar = a mira gira aos poucos.
      Aplicado: punho, laser, gelo, rebiteira, ímã, ventilador, gancho, laço, bumerangue, jato da fornalha; mola 3 ângulos;
      carga com ▲/▼ é arremessada e gruda; escudo com ▲ vira teto; ponte com ▲ vira rampa; controle remoto ▲ troca a viga;
      teleporte 7 tiles. Ficam fixas: marreta sísmica, disco, bate-estaca, andaime relâmpago.
   9. **Plataformas:** `_hard_at` (paredes, chão, blocos, laje) para tiros e feixes; plataformas vazadas (andaimes, vigas,
      tábuas, ponte, andaime relâmpago) são atravessadas por tiros; `_grab_at` (gancho/carga) agarra em tudo; o que rola
      usa a plataforma como chão vindo de cima; só o escudo de solda segura tiro além do sólido.
   **Etapa 3 FEITA (2026-11-24), aguardando aprovação:** S07 Turboventilador (segurar, cone de vento com rajadas, empurra
   sem tirar o controle), S08 Gancho (▲ 45°; parede puxa o dono, rival leva tranco), S21 Laço Elástico (liga os dois; esticado
   puxa ambos), S12 Carga Remota (instala, arma em 0,5 s, 2º toque detona; danifica o Canteiro), S25 Ponte Dobrável (painéis
   desdobrando sobre o vão, prévia), S27 Controle Remoto (derruba a viga pendurada mais perto; acerta quem está embaixo),
   S28 Escudo de Solda (placa soldada que bloqueia tiros, 3 acertos). Empurrões suaves via `ext_v` → `push_vx`.
   **Revisão 3 (2026-11-24) aplicada:** gancho puxa QUASE TUDO (robô vem arrastado até você, caixa de spell e bomba vêm
   voando para a mão, estrutura puxa você), corrente de elos e garra que abre/fecha; laço virou LAÇO DE ENERGIA (esfera elétrica, algemas
   de energia e raio entre os robôs; emissor com bobinas — o usuário recusou o visual de borracha); muro de solda em 3 painéis que encaixam um por um
   (cordão de solda esfriando, maçarico com faíscas, racha e cai em pedaços; teto abre do meio para os lados); ventilador com
   anéis de pressão, sucata voando, hélice girando, dono escorregando e rival tremulando; ponte encosta na altura exata do
   chão (dá para andar sem pular); controle remoto mostra receptor piscando em cada viga + dica; no Laboratório avisa para
   trocar a arena para CANTEIRO.
   **Etapa 3 APROVADA (2026-11-24).** **Etapa 4 REFEITA (2026-11-24) após crítica dura do usuário** ("pior entrega"): transformação = o robô VESTE a
   máquina (molde da Fornalha). `RobotVis.ARMOR_SETS` (frente/costas/membros/janela: vigia, cabine ou visor) +
   `FORM_TOOLS` (a ferramenta vira o braço e mira em 8 direções). Antes de usar: miniatura da máquina na mão
   (HAND_PROPS). S14 armadura-cabine com santo-antônio, rodas nos pés, mastro e garfo na frente; S15 bola (aprovada) agora
   com cascas fechando; S31 armadura laranja com vigia e BROCA-BRAÇO girando (▼ no chão fura para baixo); S33 armadura de
   soldador com VISOR verde que acende e maçarico-braço; S34 raio encolhedor (anel escaneando de cima a baixo) + vultos de
   velocidade; S16 virou JETPACK DE VOO (segurar = voar com combustível, ◄► pilota inclinando, ▲ sobe mais, ▼ desce
   devagar; `robot.spell_fly` desliga a gravidade). Aguardando aprovação.
   **Laboratório simplificado (2026-11-24, pedido do usuário):** fase de teste pequena e DESTRUTÍVEL
   (`levels/laboratorio.lvl`, Canteiro no layout "lab": laje em 6 trechos com núcleo fixo, 2 andaimes, 2 vigas penduradas,
   vão + plataforma firme + parede à direita). Menu curto: SPELL, EVENTO, BOTS, BONECOS, BONECO FAZ, REINICIAR FASE,
   INVENCÍVEL, CÂMERA LENTA, MEDIDORES, SAIR. Saíram: números ao vivo/SALVAR/COPIAR/PADRÃO, hitbox, régua, troca de arena.
   **Kits nas costas (2026-11-24, pedido do usuário):** antes de usar, toda transformação fica como a Fornalha — peça de
   costas no meio das costas, placa da frente dobrada espiando no ombro (reconhece a máquina) e alça com fivela pelo
   peito (`RobotVis.KITS`); bola presa nas costas; raio encolhedor de pé com o prato sobre o ombro.
   **Etapa 5 — eventos globais (2026-11-24):** os 12 eventos em `modes/eventos.gd` (aviso com o LUGAR marcado → ativo →
   fim/restauração). Agendador com até `max_simultaneos` (baixa 1, normal/alta 2) eventos COMPATÍVEIS (matriz `conflitos`
   em `demolicao.eventos`) e `intensidade` [0, .7, 1, 1.35] que escala força/quantidade. Estrutura (Canteiro): G05 carga do
   guindaste desce e vira plataforma (trava solta antes de subir); G12 deques dos andaimes sobem/descem com correntes
   (`canteiro.move_part`, corpo AnimatableBody2D); G13 viga cai na faixa vermelha, vira plataforma no chão e o guindaste
   pendura de volta; G09 drone vistoriador carimba ✓, estrutura reforçada (`canteiro.damage` ignora) e máquinas da arena
   param. Universais: G06 entulho cai nas sombras e vira cobertura (marreta quebra, some em 14 s); G11 tapume sobe na faixa
   zebrada (empurra quem está dentro, bloqueia tiros via `events.hard_at`); G02 3 exaustores na borda da CÂMERA + setas
   (vento com teto; no chão pesa 0,55); G03 medidor G + porcas flutuando; G04 bobina com campo e pulsos (teto com o ímã);
   G14 faixas vermelhas por onda (≤45% da tela, 1 acerto por robô por onda). Golpes do ambiente: `evento_*` no Amassômetro,
   sempre `by = -1`. HUD mostra até 2 avisos lado a lado. Teste: `--so=eventos`; vitrine: `--eventos=DIR --so-eventos=G02+G05`.
   Arte: g02_exaustor/helice/grade, g04_bobina, g05_carga/moitao, g06_caixa/sucata, g11_tapume, g14_rebite, g09_drone.
   Aguardando aprovação. REJEITADOS (nunca reintroduzir): S09,S22,S23,S24,S26,S29,S30,S32; G07,G08,G15,G16,G17,G18.
**Economia (pedido do usuário):** mesma sessão sempre, salvo motivo plausível (2026-11-26); sessão principal faz tudo (agentes só para lotes grandes
de arte em paralelo); rodar só a parte dos testes que mudou (`--so=`) e a bateria completa 1× no fim; poucas capturas.
**Ambiente na nuvem:** Godot 4.7.1 + modelos de exportação não vêm instalados; baixe de github.com/godotengine/godot/releases
(`Godot_v4.7.1-stable_linux.x86_64.zip` e `..._export_templates.tpz`, extrair só `windows_release_x86_64.exe`,
`linux_release.x86_64` e `version.txt` para `~/.local/share/godot/export_templates/4.7.1.stable/`). Arte: `pip install cairosvg`.

## O que é hoje
Party game de briga e plataforma, **2–4 jogadores locais** (teclado e controles), com bots. Tudo roda no modo interno
`demolicao` (código em `game/modes/demolicao.gd`); o antigo modo de peças com dono foi removido em 2026-11-20.
- **4 modos (sem submodos; o Clássico de peças foi removido):** fluxo Modo → Arena do modo → Ajustes do modo → Entrada.
  - **Derruba** (vidas 1–5, dano %): Canteiro, Guindastes, Gangorras (serraria), Esteiras, Prensa (ferro-velho), Fornalha (fundição).
  - **Batata-Dinamite** (pavio curto/normal/longo; encostar ou marretar passa; 44×24, sem espinho): Obra de Concreto (portas que trocam), Galerias da Mina (túneis e tubos), Prédio Velho (alçapões), Sob o Viaduto (plataformas e ventilador), Palafitas (gangorras), Telhados (trampolins).
  - **Rei da Obra** (capacete de ouro no `K`; 20/30/45 s; golpe derruba; 1,2 s de proteção; 44×24): Trono do Canteiro, Linha de Montagem, Rei do Cais, Mina de Ouro, Serraria Real, Prédio em Demolição.
  - **Fuga** (tela/lama persegue; cair só atrasa; pego pela tela sai; elevador `E` vence): Torre, Obra Subindo, Descida da Fundição (tela desce), Viaduto em Obras, Ferro-Velho, Pântano Subindo.
  - Regras e listas em `data/modos.json` (`demolicao.modos`); bots sabem cada modo (`modes/bots.gd`: `_climb` + busca de caminho `_nav_step`).
  - Fases geradas por `tools/mapas/` (gerar.py, variedade.py, fuga2.py). Antigas (Paiol, Galpão, Andaime, Bola, Laje, Pirâmide, Ponte, Maré) ficam em levels/ mas fora das listas.
- **Spells (Relatório 04, Etapa 1):** caixas por família (ataque/controle/engenharia/transformação), 1 slot, botão ESPECIAL;
  6 spells (S01, S03, S06, S10, S11, S13). **Eventos:** G01 Sirene de Demolição e G10 Carga Especial, intensidade nos AJUSTES.
  Amassômetro (dano % aumenta o empurrão); aderência limitada na parede/borda com medidor.
- **Temas de arena:** Canteiro, Fábrica, Porto e Cidade à noite (blocos, tábuas e fundo animado por tema; `tema:` no .lvl).
- **Robôs: 8 modelos só de aparência** (Lata, TV, Baixinho, Pescoção, Brutamontes, Varapau, Barril, Bolha), na cor do jogador; ▲▼ na entrada.
  Garagem, chapéus, padrões, itens de rosto e ferramentas foram removidos (2026-11-23). Prancha: `-- --robos=DIR`.
  A cor do jogador só identifica (setinha "P1" acima da cabeça, placar). Bots sorteiam um robô.
- **Interface (estilo cartoon, escolhido entre 3 propostas):** kit em `game/ui/kit.gd` (cartões com contorno grosso e
  sombra dura, títulos contornados, estrelas desenhadas). Cartões dos jogadores EMBAIXO na partida (retrato redondo
  `ui/retrato.gd`, estrelas, % grande, item no selo; ficam translúcidos quando um robô passa por trás). Placar em ranking,
  vitória com o nome do robô. Captura de apoio para novas propostas: `-- --maquete=DIR`.
- **Menus:** intro animada, cenário próprio do menu, LABORATÓRIO (painel de testes: medidores que somem com VOLTAR/H, spells, caixas, eventos, arena Laboratório/Canteiro, bots, bonecos, números ao vivo), opções (vibração, testar/configurar controle).
- **Arte:** personagens e cenário em **papel e giz** (recorte sem contorno preto, textura de giz, bordas tremidas; definido no chat
  de 2026-11-20 com versoes.png). Só a **interface** usa contorno grosso e sombra dura (`ui/kit.gd`). Tudo gerado por código em
  `art/src` (SVG → PNG pelo Chromium, `tools/render_svg.js`), cópias em `game/assets`. **Som:** `tools/sfxforge.py` (efeitos, com acabamento) e `tools/musica.py` (compositor de músicas longas).

## Como rodar e testar
- Jogar: `godot --path game` · bateria de testes: `godot --headless --path game --fixed-fps 60 -- --autotest` (199 verificações, 0 falhas).
- Só uma parte: `-- --autotest --so=spells,canteiro,parede` · ritmo com bots: `-- --stats=4`.
- Capturas: `-- --espiar=DIR,arena,modo,segundos` (bots, foto a cada 10 s), `-- --menus=DIR`, `--spells=DIR`, `--lab=DIR`, `--intro=DIR` (com xvfb-run e `--rendering-driver opengl3`).

## Como gerar o executável (IMPORTANTE)
- Exportar com a **mesma versão da Godot do editor do usuário: 4.7.1**. Exportado na 4.3, o controle DualShock/DualSense
  não funcionava (a partir da 4.5 os controles usam SDL3). A 4.7 também grava o ícone no `.exe`.
- Linux/cloud: `GODOT=/caminho/godot-4.7.1 tools/exportar.sh` (exporta numa cópia temporária, leva `data/` e `levels/`,
  gera `out/build/windows/Bota-Abaixo.exe`, `out/build/linux/...` e o instalador `out/Instalar-Bota-Abaixo.exe` via makensis).
- Windows: `exportar_windows.bat` (ajustar o caminho da Godot dentro dele).
- Depois de exportar: rodar a bateria no executável Linux numa pasta vazia (`./Bota-Abaixo.x86_64 --headless --fixed-fps 60 -- --autotest`).

## Pendências e próximos passos
1. Reforma do `teste-2` (ver "Retomar aqui").
2. Rodada de teste com amigos → lista de ajustes; fechar o escopo do beta.
3. Atualizar o `docs/plano.md` (ainda descreve os 4 marcos do jogo antigo de peças) e o `docs/estilo_visual.md` (seções de robôs e
   contorno são da v2; a verdade atual está no topo dele e nas skills).
4. Depois do beta: inglês, Steam, demo/Next Fest, online por convite (Steamworks/GodotSteam). Online ainda proibido no `CLAUDE.md`
   até o usuário liberar.
