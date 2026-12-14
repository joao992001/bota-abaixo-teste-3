# BOTA-ABAIXO — RETOMADA DO CHAT PARALELO (2026-12-14)

> **Para o Claude que recebe este arquivo (o chat "oficial" do Bota-Abaixo):** em 2026-12-14 um **outro chat**, que
> tinha sido aberto para outro assunto, acabou trabalhando neste repositório no seu lugar. Tudo o que ele fez está
> registrado aqui e já está no GitHub. Faça nesta ordem:
> 1. `git fetch origin && git checkout claude/brave-planck-brqeyk && git pull`. O ramo de trabalho continua o mesmo (espelho
>    em `claude/dreamy-franklin-lu4is0`); o `main` só com permissão do usuário. Confirme que o HEAD tem o commit desta
>    retomada (mensagem "Retomada do chat paralelo…") ou mais novo.
> 2. Leia `CLAUDE.md` → `docs/ESTADO.md` ("Retomar aqui") → **este arquivo inteiro** → `docs/revisoes/arena_teste_combate.md`.
> 3. **Não repita** o que já foi feito (§3). Continue pelas **pendências do §5**; as perguntas ao usuário estão no §6.
> 4. O repositório `joao992001/bota-abaixo` (sem "-teste-3") **não existe mais**. Nunca tente usá-lo.

## 1. O que aconteceu
O usuário usou este chat para outras coisas (um gerador de estúdios de IA e um jogo de cartas) e, quando os outros chats
do Bota-Abaixo ficaram sem uso, pediu para ele continuar o Bota-Abaixo "de onde os outros pararam" (o tamanduá).
Depois o usuário avisou: *"não era para você estar operando esse chat, era para outro chat estar operando"*, e pediu
para guardar tudo, organizado, neste repositório, sem perder nada. Este arquivo é essa guarda.

## 2. Linha do tempo do chat paralelo (o mais velho em cima)
| # | Pedido do usuário | O que foi feito | Onde ficou agora |
|---|---|---|---|
| 1 | Colou o documento "GERADOR MASTER — KIT GAME AI 2D (V5)" (gerador de pacotes de estúdio de IA para jogos 2D; veio cortado no fim). | Só a 1ª rodada de entrevista (6 perguntas). O usuário não respondeu e mudou de assunto. **Nenhum arquivo gerado.** | Nada a guardar além desta linha. |
| 2 | Colou o "MASMORRA DOS IDIOTAS — documento mestre" (jogo de cartas de blefe, 3–6 jogadores, Godot mobile) e pediu "inicie a implementação". | Jogo completo: motor de regras, efeitos, bots, laboratório de simulação, interface mobile, exportações (APK de depuração, Web, Linux, Windows), 78 testes sem tela. | `outros_projetos/masmorra-dos-idiotas/` (**não é o Bota-Abaixo**; ver `outros_projetos/README.md`). Testes conferidos já na pasta nova: 78, 0 falhas. Builds fora do git (APK e zip Web já entregues ao usuário). |
| 3 | "Relatório detalhado de qual foi o processo para adotar uma referência artística e aplicar aos demais elementos do jogo", geral, para outro projeto usar. | Guia geral em 8 passos, com a linha do tempo real do Bota-Abaixo, checklists e modelos. Achado honesto: o estilo final veio das imagens do próprio usuário (ref5/ref6); o Ultimate Chicken Horse foi uma das 4 referências iniciais. | `docs/guia_referencia_visual.md` |
| 4 | Imagem "ARIRANHA 3 roupas": todas as roupas têm de ser profissões **da obra**. | Conferido no repositório: já resolvido pelos outros chats (montadora de andaime escolhida; regra no manual `combate_animacao.md` §1 regra 10). Nada mudado. | — |
| 5 | Continuar de onde os outros chats pararam (tatu terminado, tamanduá começando). | Vídeo demonstrativo do tamanduá: gerador `art/src/personagens/tamandua_anim.py` (11 cenas, garantias 0 falhas, alcance medido) e `art/out/personagens/tamandua_demo.mp4` (114 s). Caixa de empurrão do tamanduá = 60 (focinho). | Commits `f0f02a9`, `c5c5b32`. Doc: `docs/revisoes/golpes_tamandua.md` §5. **Aguarda aprovação** + pergunta A/B (§6). |
| 6 | **Arena de teste** (citações no §4). | Etapa 1: prancha do mapa "Laje de teste". Etapa 2: modo isolado jogável na Godot com os 4 bichos. | Commits `0fdab58`, `2086ac3`. Plano: `docs/revisoes/arena_teste_combate.md`. |
| 7 | Guardar tudo aqui e explicar ao outro chat. | Este arquivo, `outros_projetos/`, `docs/guia_referencia_visual.md`. | Commit "Retomada do chat paralelo…". |

## 3. Já feito no Bota-Abaixo (não refazer)
**Tamanduá (vídeo):**
- `tamandua_anim.py`: `CenaTam(KA.CenaKit)`; comandos `log [n]`, `garantias`, `alcance`, `N`, `N t1,t2`.
- Caixas de acerto pela picareta com a pega (`na_picareta`); passos à frente na Varrida, Fincada e Arco alto; Arco alto
  refeito de trás para a frente, terminando na altura do peito; Bicada em cena própria; viga pendurada só para o
  "Fisga e sobe".
- Garantias 416 / 416 / 304 / 25 casos, 0 falhas.

**Arena de teste — etapa 1, prancha do mapa:**
- Gerador `art/src/cenarios/arena_teste.py` (`camadas` exporta as camadas para a Godot).
- Imagem `art/out/cenarios/arena_teste_prancha.png`.
- Geometria em `data/arena_teste/mapa.json`:
  - laje sólida de 18 blocos;
  - 2 andaimes de tábua de 4 blocos, atravessáveis, 3 blocos acima;
  - viga de 6 blocos na grua, atravessável, 6 blocos acima;
  - zona de nocaute, câmera e pontos de nascer.

**Arena de teste — etapa 2, esqueleto jogável** (menu principal → ARENA DE TESTE):
- `game/arena/`:
  - `arena.gd`: entrada de jogadores, empurrão, nocaute, câmera que sempre mostra o mapa inteiro;
  - `lutador.gd`: movimento portado de `animatic.py` com os números de `data/`;
  - `mapa.gd`: formas provisórias até a prancha ser aprovada;
  - `hud.gd`: o MESMO cartão do HUD do jogo via `ui/kit.gd`, com % de dano, especiais ▼►▲ e a barrinha do SUPER;
  - `dados.gd`, `autoteste.gd`, `arena.tscn`.
- Botões: PULAR · LEVE (hammer) · PESADO (heavy) · ESQUIVA (dodge) · ESPECIAL (item, era a engenhoca) + direção ·
  START troca de bicho · VOLTAR sai · F1 caixas e números.
- Autoteste: `godot --headless --path game --fixed-fps 60 res://arena/arena.tscn -- --arena-teste` → **0 falhas em 37**
  (corrida, altura do pulo, sobe no andaime, ▼ desce, andaime → viga, pulos no ar, nocaute e volta, esquiva, ×4 bichos,
  e empurrão).
- Testes antigos `--so=menus` e `--so=lab` continuam com 0 falhas.
- Captura `art/out/arena/arena_etapa2.png`.
- **Não testado com controle de verdade** (só autoteste e captura).

## 4. As palavras do usuário sobre a arena (guardar)
- Pedido: "colocar todos eles no jogo… ambiente de teste completo… uma mini fase sem destruição… no contexto de
  Brawlhalla… 3 níveis de plataforma para subir e descer… aberta… para testar o movimento desses 4 bonecos".
- 1º esclarecimento: "não vamos utilizar quase nada do que é antigo… o antigo permanece lá… fazer tudo como se fosse do
  zero. Não vai ter spells, não vai ter poder de engenhoca, não vai ter modificação de fase. É um mapa puro… com base
  na nova direção artística (essa mais figurinha)… apenas o combate… porque a gente precisa lapidar o combate".
- 2º esclarecimento: "pode utilizar o mesmo HUD… modificando… colocando as barras de habilidade. Pode utilizar os
  mesmos comandos do controle… os mesmos botões, mas modificando as funcionalidades. O que eu não quero por enquanto:
  as spells, as modificações de mapa e as destruições de mapa… e os mapas anteriores. O resto tudo você pode
  reutilizar… adaptando a essa maneira de laboratório."

## 5. Pendências (próximos passos, em ordem)
1. **Aprovação da prancha do mapa.** Aprovada → etapa 3: `python3 art/src/cenarios/arena_teste.py camadas` → camadas em
   `art/out/cenarios/arena_teste/` → `mapa.gd` passa a desenhar as camadas (as colisões continuam do `mapa.json`).
   Depois, os quadros de movimento dos 4 bichos (parado, corre, pulo, queda, pouso) pré-renderizados dos mesmos desenhos
   Python dos vídeos (`capivara.draw`, `ariranha.draw`, `tatu.draw`, `tamandua.draw`). Nada redesenhado.
2. **Etapa 4, golpes na arena:**
   - leve, pesado e aéreos de cada bicho, com congelada, preso, % de dano e lançamento;
   - números de `data/golpes.json` (capivara) e de `data/bichos/<id>.json`;
   - mesmas regras de `animatic.py`/`kit_anim.py`; o vídeo aprovado é o gabarito.
   - O HUD já lê `dano`, `recarga`/`recarga_total` e `barra` do lutador.
3. **Etapa 5:** ferramentas de lapidar (caixas de acerto, câmera lenta, boneco de treino que age, recarregar números sem reiniciar).
4. **Tamanduá:**
   - depois da aprovação do vídeo, fichas (como `fichas_tatu.py`) → golpes em `data/bichos/tamandua.json`;
   - **atenção:** esse arquivo já existe, criado pela arena, só com `corpo`; acrescente `golpes`/`kit` sem apagar o `corpo`.

## 6. Perguntas em aberto para o usuário (uma de cada vez, no fim do relatório)
- Prancha do mapa "Laje de teste": aprova?
- Vídeo do tamanduá: aprova? A Picaretada alcança ~146 px, não 190 (A = aceitar ~2,3 blocos · B = pega maior só nela).
- Ainda de antes (ver `docs/ESTADO.md`): colete da ariranha e nomes da ariranha e do tatu.

## 7. Arquivos compartilhados que o chat paralelo mexeu (conferir antes de editar)
- `game/ui/menus.gd`: item novo `ARENA DE TESTE` no índice 4; SAIR passou para o índice 5. Os testes `menus`/`lab` passam.
- `data/bichos/tatu.json`: só acrescentou `corpo.nome` e `corpo.voa_mult` (= `voa_menos`); o resto igual.
- Novos: `data/bichos/capivara.json`, `ariranha.json`, `tamandua.json` (só `corpo`); `data/arena_teste/mapa.json`.
- `docs/ESTADO.md`, `docs/decisoes.md`, `docs/manuais/combate_animacao.md` (linha do `tamandua_anim.py`),
  `docs/revisoes/golpes_tamandua.md` (§5–§6).
- **Não commitados de propósito:** `game/modes/combate.gd.uid` e `game/player/boneco.gd.uid`. A importação da Godot gera
  esses arquivos para scripts antigos; decida você se entram.
