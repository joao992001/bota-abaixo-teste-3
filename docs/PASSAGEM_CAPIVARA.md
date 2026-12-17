# Passagem — continuar a CAPIVARA do mesmo jeito (escrita em 2026-12-17)

O usuário gostou do resultado das 7 ações (vídeos) e pediu para **não perder a forma de execução** ao trocar de chat.
Este arquivo é o "como fazemos". Leia inteiro antes de mexer. Depois: o "▶ Retomar aqui" do `docs/ESTADO.md`.

## 0. Objetivo (pedido do usuário, 2026-12-17)
1. **Terminar a capivara** (animação e movimento), um golpe por vez, no processo da §1. Ainda estão em 2 poses (sem
   desenho por tick no jogo), nesta ordem sugerida:
   - ~~Gancho (leve ▲)~~ — **feito (ação 8, 2026-12-17)**: `gancho_capivara.py`;
   - ~~Rasteira (leve ▼)~~ — **feita (ação 9, 2026-12-17)**: `rasteira_capivara.py`, igual ao vídeo aprovado do chat antigo;
   - ~~Aríete (leve correndo)~~ — **feito (ação 10, 2026-12-17)**: `ariete_capivara.py`;
   - ~~Meteoro (leve ▼ no ar)~~ — **no jogo (ação 11, 2026-12-17)**: `meteoro_capivara.py`;
   - ~~Pilão (pesado no ar)~~ — **no jogo (ação 12, 2026-12-17)**: o desenho do piloto (`coreografia.py`), que já
     existia; só foi ligado (`por_tick`) — **antes de desenhar um golpe, confira se ele já existe no piloto
     (`coreografia.py`) ou no vídeo do kit (`kit_anim.py` → `kit_capivara.mp4`)**;
   - ~~o kit: Tchibum (especial ▼), Gêiser (especial ▲), Redemoinho (especial)~~ e ~~o SUPER (Marretão)~~ — **no jogo
     (ação 13, 2026-12-17)**: o desenho do vídeo do kit (`kit_anim.py`), sem prancha nova: `golpes_arena.py rig › kit`
     (um desenho por tick de cada trilha; `sub` = só a cabeça fora d'água; `gig` = marreta gigante, peça `marreta_cab`).
     **Provisório:** o usuário pediu para REDEFINIR os especiais (§0.1) — esse desenho vira o ANTES dos vídeos novos.

   Já prontos e aprovados: parado, corrida, pulo, esquiva, Cutucão → Batida → Revés, Roda, Emenda, apanhar e voar,
   Marretada com finta.
2. **Executável só com a capivara** (§6), depois dos especiais novos (§0.1): o usuário joga com 4 capivaras lutando e valida a jogabilidade.
3. Validado, **o mesmo processo para os outros bichos** (tatu, ariranha…). Nada de outro bicho antes disso.

## 0.1 FEITO: os especiais da capivara refeitos (2026-12-17)
**Estado:** os 4 especiais estão no processo novo, cada um com prancha tick a tick e no jogo. A coreografia foi aprovada com 2 mudanças: (1) um especial sai do ACERTO de um leve (`capivara.json › regras_golpe.janelas.por_botao.leve.especial`); o SUPER só com ela livre; (2) os especiais ficam no ritmo 1×, um desenho por tick.
| Especial | Desenho (prancha) | Vídeo do jogo | Situação |
|---|---|---|---|
| Tchibum ▼ | `tchibum_capivara.py` → `art/out/arena/tchibum_prancha.png` | `tchibum_botoes.mp4` | APROVADO |
| Redemoinho ► | `redemoinho_capivara.py` → `redemoinho_prancha.png` | `redemoinho_botoes.mp4` | APROVADO |
| Gêiser ▲ | `geiser_capivara.py` → `geiser_prancha.png` | `geiser_botoes.mp4` | APROVADO |
| Marretão ★ | `marretao_capivara.py` → `marretao_prancha.png` | `marretao_botoes.mp4` | prancha APROVADA; vídeo enviado, **sem o sim ainda** (pergunte primeiro) |

Cada `<x>_capivara.py` tem `trilhas()` (as trilhas do jogo) e `MARCAS` (poeira, borra = rastro ARCO, corte, espuma por tick); `golpes_arena.py › kit_poses()` usa `trilhas()` (no modo em quadros, F7, continuam os desenhos antigos do kit) e o rig aplica `MARCAS`. Jogabilidade e efeitos: `game/arena/bicho_capivara.gd` (`_tchibum`, `_redemoinho`, `_geiser`, `_marretao`) e `game/arena/efeitos.gd › _agua_papel` (itens com `"papel": true`; `"atras": true` vai para a camada `fx_atras`, atrás dos bichos). Demos: `--arena-demo=tchibum|redemoinho|geiser|marretao --partes`.

### (histórico) o pedido
Depois de ver o kit no jogo, o usuário disse: "Precisamos redefinir também as habilidades especiais" e pediu para
continuar num chat novo, **mudando a arte, a animação e a coreografia dos golpes especiais como fizemos com os golpes
normais**. Vale para o Tchibum (especial ▼), o Redemoinho (especial ► ou sem direção), o Gêiser (especial ▲) e o
SUPER Marretão (leve + pesado, barrinha cheia). Ele não respondeu se vale para os outros bichos: **por enquanto só a
capivara** (o plano é fechar a capivara primeiro).
- **Como os golpes normais foram feitos** (repita a ordem):
  1. prancha de **coreografia** do conjunto (como na dos golpes normais: de onde cada golpe sai, para onde vai, como se
     liga aos outros e às combinações), com **corpo inteiro** (pé, quadril, cabeça, pulinho; estudo Brawl Stars);
  2. o "sim" dele;
  3. **um especial por vez**, no processo da §1: prancha de chaves tick a tick → "sim" → jogo → vídeo com botões,
     ANTES no canto e câmera lenta ×¼.
- **Arte junto:** os efeitos de cada especial (poça, coluna d'água, anéis e lâmina do giro, jato, área listrada,
  KABUM, rachadura) entram na prancha, no estilo papel e giz (design C), com rastro de giz e balão da palavra do golpe
  como nos golpes normais.
- **Onde está hoje:**
  - definição e números: `docs/revisoes/especial_capivara.md`;
  - desenho do vídeo do kit: `art/src/personagens/kit_anim.py` → `art/out/personagens/kit_capivara.mp4`;
  - no jogo: `golpes_arena.py › kit_poses()` e `rig › kit` → `capivara_golpes_rig.json › kit`;
  - jogabilidade: `game/arena/bicho_capivara.gd`;
  - efeitos: `game/arena/efeitos.gd`;
  - desenho no rig: `capivara_rig.gd` (ramo `kit_trilha`, `_peca_corte`, `marreta_cab`);
  - demo: `--arena-demo=kit --partes`; vídeo atual (o ANTES): `art/out/arena/kit_botoes.mp4`.
- **Pergunte antes de mudar:** dano, recarga, alcance, botões e tempos são do plano aprovado. Se o desenho novo pedir
  outro tempo ou alcance, mostre e pergunte.
- **A decidir com ele:** o kit hoje NÃO estica com o ritmo 2× dos golpes (`bicho_capivara.gd` chama `mostra` a cada
  tick). Pergunte se os especiais também vão para o ritmo 2×.

## 1. O processo de cada ação (uma por entrega; nunca pule passo)
1. **Prancha de chaves (PNG).**
   - Script novo em `art/src/personagens/<acao>_capivara.py`. Modelo mais recente: `marretada_capivara.py` (antes
     dele: `apanha_capivara.py`, `corpo_capivara.py`).
   - Cards: ANTES (o que o jogo tem hoje) → a proposta tick a tick, com faixa de tempo e rótulos curtos → nota
     "muda (precisa do seu sim) / não muda".
   - Poses com `CB.K(...)` e `entre`. Confira o alcance dos braços (`CC.confere`) e não enterre a marreta
     (`CC.no_chao`).
   - **Abra o PNG e olhe** antes de mandar. Mande e pergunte se aprova as chaves.
2. **"Sim" → jogo.**
   - Exporte a pose de cada tick para o rig (`golpes_arena.py rig` → `capivara_golpes_rig.json`) e ponha o golpe em
     `capivara_rig.json › por_tick`.
   - Caixas de acerto e passo vêm do desenho novo (`golpes_arena.py capivara --sem-imagens`). Exemplo completo:
     `_marretada_nova` em `golpes_arena.py`.
   - Efeitos novos ficam em `game/arena/capivara_rig.gd`, com os números em `capivara_rig.json`.
   - Cena de demonstração em `game/arena/demo.gd`, ligada em `arena.gd › cenas_demo`.
3. **Vídeo com botões + ANTES no canto** (§2). Olhe a tira de quadros (`tools/tira_quadros.py`) antes de mandar.
   Nunca mande vídeo que pareça igual ao anterior.
4. **Testes:**
   - durante o trabalho: só a arena;
   - no fim: a bateria completa;
   - depois: docs (`decisoes.md`, ESTADO "ONDE PARAMOS", linha no `docs/manuais/combate_animacao.md`), commit e push
     dos 2 ramos.
5. **Relatório:**
   - até 15 linhas, português simples (o usuário fala por voz);
   - diga o que mudou e o que NÃO mudou;
   - conte qualquer efeito na jogabilidade (ex.: alcance);
   - termine com UMA pergunta, sozinha no último parágrafo.

**Ritmo:** todos os golpes da capivara são 2× (`controller.json › ritmo_golpes`). O usuário reclamou quando a
Marretada ficou de fora ("tá muito rápido… trazer o mesmo padrão dos leves"). Desenhe nos tempos da tabela (1×); o jogo
estica 2× e o rig mistura as poses no meio. Tudo o que o rig procura por tick desenhado tem de dividir por
`ArenaGolpes.ritmo_de(...)`.

**Regra do pesado** (aprovada 2026-12-17): prepara e libera.
- Errou: fica vulnerável (esquiva e pulo não tiram ela do golpe).
- Acertou: sai por esquiva ou pulo na segura e na volta, mas leve e pesado não encadeiam.
- A finta (esquiva no preparo) paga metade da recarga.

## 2. Comandos testados (copie)
```bash
# arte → dados do jogo
python3 art/src/personagens/<acao>_capivara.py              # prancha → art/out/arena/<acao>_prancha.png
cd art/src/personagens && python3 golpes_arena.py rig && python3 golpes_arena.py capivara --sem-imagens; cd -
godot --headless --path game --import                       # SEMPRE depois de PNG novo (senão "rp_texture is null")
# testes (a arena demora ~2–4 min: rode em segundo plano)
godot --headless --path game --fixed-fps 60 res://arena/arena.tscn -- --arena-teste   # leia a linha RESULTADO
godot --headless --path game --fixed-fps 60 -- --autotest                             # bateria completa, 1× no fim
# demo: log dos golpes e folha do P1 (pose por tick + onde está na tela)
LOG_GOLPES=1 godot --headless --path game --fixed-fps 60 --quit-after N res://arena/arena.tscn -- --arena-demo=X --partes --folha=F.jsonl
# gravar (sai 1280×720; quadro do vídeo = tick − 1; --partes é obrigatório)
xvfb-run -a godot --path game --resolution 1920x1080 --write-movie agora.avi --fixed-fps 60 --quit-after N res://arena/arena.tscn -- --arena-demo=X --partes
# ANTES = o commit anterior com a MESMA demo nova
git worktree add -f $S/antes HEAD; cp game/arena/demo.gd game/arena/arena.gd $S/antes/game/arena/; cp -r game/.godot $S/antes/game/
(cd $S/antes && godot --headless --path game --import; xvfb-run -a godot --path game --resolution 1920x1080 --write-movie antes.avi ... -- --arena-demo=X --partes)
# ATENÇÃO: o ANTES também leva --partes (sem ele o jogo mostra os "quadros" antigos, não as 2 poses; aconteceu nos
# vídeos da Rasteira e do Gancho de 2026-12-17)
git worktree remove --force $S/antes
# juntar: ANTES no canto de cima à direita (o recorte 390,190 serve com zoom_fixo 2.2; confira no quadro)
F=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf
ffmpeg -i agora.avi -i antes.avi -filter_complex "[1:v]crop=440:336:390:190,scale=316:240,pad=w=316:h=272:x=0:y=32:color=white,drawtext=fontfile=$F:text='ANTES (...)':x=10:y=7:fontsize=19:fontcolor=0x8a7f76[ins];[0:v][ins]overlay=950:64,drawtext=fontfile=$F:text='AGORA':x=935-text_w:y=72:fontsize=26:fontcolor=0x2a1a2e:box=1:boxcolor=white@0.85:boxborderw=6" -c:v libx264 -pix_fmt yuv420p -crf 20 art/out/arena/<acao>_botoes.mp4
# olhar: tira de quadros em volta do P1
python3 tools/tira_quadros.py agora.avi tira.png 167,169,171 F.jsonl
# commit
git checkout -- art/out/.jobs.json art/src/__pycache__/ ; git add -f art/out/arena/*.png art/out/arena/*.mp4
git push origin claude/brave-planck-brqeyk && git push origin claude/brave-planck-brqeyk:claude/dreamy-franklin-lu4is0
```

## 3. Armadilhas que já aconteceram (não repetir)
- **Trabalho perdido (2026-12-17):** um chat paralelo fez Gancho e Rasteira (ações 8 e 9) e a prancha do Aríete e
  NADA chegou ao GitHub. Commit e push nos 2 ramos ao fim de CADA entrega, prancha incluída, antes de mandar ao
  usuário. O Aríete foi refeito a partir da imagem da prancha que o usuário guardou.
- **Caixas de acerto:**
  - `CO.hitboxes` usa os tempos antigos da C2. Calcule as caixas nos ticks do desenho novo (`_marretada_nova`).
  - Golpe que muda alcance pode quebrar a D8 (pesado × pesado choca) e as cenas antigas C2. Conte ao usuário.
  - Cena antiga que mudou por decisão aprovada vai para `data/arena_teste/gabarito_regras.json`:
    - `decisao` + `ordem` = resultado novo;
    - `x` = o alvo começa noutro lugar.
  - Nunca edite `rotas_*.json` (é gerado).
- **Marreta e rig:**
  - O rig põe a marreta atrás da cabeça quando ela passa por cima (`capivara_rig.gd`, regra do `tool_back`).
    Exceção por nome de pose, como na finta.
  - O 1º tick da esquiva depois da finta usa `golpes_rig.json › finta` (`lutador.finta_de`).
  - Rostos novos: `capivara_partes.py › CARAS_FIM` (desenhados por último, para não mudar os outros PNGs). O script
    apaga os `.import`: devolva com `git ls-files -d … | xargs git checkout --`.
- **Testes:**
  - Teste que alinha golpes tem de usar o ritmo de cada um.
  - `grep fail` pega "triangulation failed" (`modes/spells.gd`, antigo, não é nosso). Leia a linha `RESULTADO`.
  - `SCRIPT ERROR 'q46'` (tatu) é antigo.
- **Demo:**
  - `zoom_fixo` prende a câmera no P1;
  - `botoes_de` = de quem são os botões na tela;
  - `ancoras` = combos no ritmo 2×.
- Conhecido, não corrigido: o rótulo "P1" fica sobre o corpo quando ela pula no golpe (só desenho).

### Armadilhas dos especiais (2026-12-17)
- **Poeira por `MARCAS`:** `["poeira", x, y, quantas, para onde]` — `quantas` é inteiro (`int()` no rig); 0.6 vira 0 e não sai nada.
- **Marreta gigante no chão:** use a altura da marreta normal (`chao=` do `K`); a cabeça 2,4× entra no chão (cravada, como aprovado) e sai sozinha quando desincha.
- **Corpo que gira no rig:** o nó `_corpo` está SEM suavização de física; com ela, o giro atrasava 1 tick (capacete solto no Tchibum).
- **Demo do Gêiser:** debaixo dos andaimes (x −640…−320 e 320…640) ela pousa na tábua; use o meio da laje. Depois de um Cutucão que acerta, o rival escorrega para fora do jato (alcance não mexido).
- **ANTES do vídeo:** `git worktree add -f $S/antes HEAD` com o jogo antigo; copie só o `demo.gd` novo e acrescente no `arena.gd` dela só a linha da demo (não o arquivo inteiro: ele leva mudanças de efeito para o ANTES).
- **Envio ao GitHub recusado (403) nesta sessão:** os commits ficaram num pacote (`git bundle`) entregue ao usuário. Se o ramo no GitHub não tiver o commit do "Marretão no jogo", peça o arquivo `especiais_capivara.bundle` e rode `git fetch <arquivo> claude/brave-planck-brqeyk:recuperado && git merge --ff-only recuperado`.

## 4. Regras do usuário (valem sempre)
- Uma coisa por vez: prancha → "sim" → jogo → vídeo.
- "Não mude uma linha do plano aprovado sem me perguntar." Tempo, dano, alcance e regra só mudam com ele sabendo.
- Sem IA de imagem ou de áudio.
- Abra e olhe as imagens e os quadros do vídeo antes de entregar.
- Todo bicho é peão de obra.
- Estilo: adesivo de papel e giz (design C). Copiar o estilo das referências, nunca o conteúdo.
- O que ele já aprovou e gosta: corpo inteiro no golpe (pé, quadril, cabeça, pulinho, "bagunçadinha, organizada";
  referência de estudo: Brawl Stars), ritmo 2×, rastro ARCO de giz branco, balão com a palavra do golpe, estrelinhas e
  "tum" no apanhar.
- Mesma sessão sempre que der; antes de acabar, atualize o "Retomar aqui".

## 5. Mapa dos arquivos da capivara
| Onde | O quê |
|---|---|
| `art/src/personagens/` (especiais) | `tchibum_capivara.py` · `redemoinho_capivara.py` · `geiser_capivara.py` · `marretao_capivara.py` (pranchas, `trilhas()`, `MARCAS`, `confere()`; `--so-confere`) · `especiais_capivara.py` (ES: coreografia, efeitos de papel e giz, `REGRA`) · `kit_anim.py` (o ANTES e as curvas da marreta gigante) |
| `art/src/personagens/` | `combo_capivara.py` (CC: K-base, `confere`, `ombro`, `no_chao`, `ponta`, NUM) · `corpo_capivara.py` (CB: `K`, `entre`, `guarda`, `volta`, caixas, passos) · `esquiva_arena.py` · `apanha_capivara.py` · `marretada_capivara.py` · `ariete_capivara.py` · `gancho_capivara.py` · `golpes_arena.py` (rig e linhas do jogo) · `coreografia.py` (CO) · `capivara_partes.py` (peças PNG) |
| `data/arena_teste/` | `capivara_rig.json` (config do rig: `por_tick`, molas, apanhar, racha, vento, borrão) · gerados: `capivara_golpes_rig.json`, `capivara_esquiva_rig.json`, `capivara_apanha_rig.json`, `capivara_partes.json`, `golpes_capivara.json` · `gabarito_regras.json` |
| `data/` | `bichos/capivara.json` (números, janelas `regras_golpe`) · `controller.json` (`ritmo_golpes`) |
| `game/arena/` | `capivara_rig.gd` (desenho) · `lutador.gd` (estado, física, finta) · `golpes.gd` (acertos, ritmo) · `demo.gd` · `arena.gd` · `botoes.gd` · `autoteste.gd` |

## 6. PRÓXIMO: executável só com a capivara (golpes e especiais prontos)
- Exportar: `GODOT=… tools/exportar.sh` → `out/build/windows/Bota-Abaixo.exe` (Godot 4.7.1).
- Antes de exportar, conferir (a fazer):
  - o build abre direto na arena com 4 capivaras: P1 humano + bonecos que lutam (o teste "boneco luta" já existe), e
    2–4 jogadores podem entrar;
  - o desenho "em partes" (F7) vem ligado por padrão;
  - os outros bichos ficam de fora.
- Jogue 1 minuto em captura antes de mandar.
- Mande o .exe e peça para ele jogar e dizer o que sentiu.

## 7. Prompt para o próximo chat
> Continue o Bota-Abaixo no ramo `claude/brave-planck-brqeyk` (espelho `claude/dreamy-franklin-lu4is0`). Antes de tudo: `git fetch origin && git checkout claude/brave-planck-brqeyk && git pull` e confira se o último commit é "Passagem: especiais da capivara prontos" ou mais novo. Se não for, os commits ficaram presos no chat anterior: me peça o arquivo `especiais_capivara.bundle` (PASSAGEM §3) antes de mexer em qualquer coisa. Leia `docs/PASSAGEM_CAPIVARA.md` inteiro (§0.1, §1, §3 e §6), depois o "▶ Retomar aqui" do `docs/ESTADO.md`. A capivara está pronta: golpes normais e os 4 especiais (Tchibum, Redemoinho, Gêiser e Marretão) refeitos tick a tick, com efeitos em papel e giz. O vídeo do Marretão (`art/out/arena/marretao_botoes.mp4`) ainda espera o meu sim: pergunte primeiro. Depois, monte o executável só com capivaras (PASSAGEM §6): abre direto na arena, 4 capivaras lutando (eu + bonecos que lutam, e 2–4 jogadores podem entrar), desenho em partes ligado, outros bichos de fora; jogue 1 minuto em captura antes de me mandar. Validado o executável, o mesmo processo nos outros bichos (ariranha, tatu, tamanduá). Não mude dano, recarga, alcance, botões ou tempos sem me perguntar. Fale comigo em português simples, relatórios curtos, uma pergunta no fim.

### (histórico) prompt anterior, dos especiais
> Continue o Bota-Abaixo no ramo `claude/brave-planck-brqeyk` (espelho `claude/dreamy-franklin-lu4is0`). Leia
> `docs/PASSAGEM_CAPIVARA.md` inteiro (principalmente a §0.1), depois o "▶ Retomar aqui" do `docs/ESTADO.md` e
> `docs/revisoes/especial_capivara.md`. Os golpes normais da capivara estão prontos e aprovados. Agora quero
> redefinir os ESPECIAIS da capivara — Tchibum, Redemoinho, Gêiser e o SUPER Marretão — mudando a arte, a animação e
> a coreografia do mesmo jeito que fizemos com os golpes normais: corpo inteiro, ritmo, rastro de giz, efeitos em
> papel e giz. Comece por uma prancha de coreografia dos 4 (de onde cada um sai, como o corpo se move, como se liga
> aos outros golpes) e espere meu sim. Depois, um especial por vez: prancha de chaves tick a tick → meu sim → jogo →
> vídeo com botões, ANTES no canto e câmera lenta. O que está no jogo hoje (desenho do vídeo do kit) é o ANTES. Não
> mude dano, recarga, alcance, botões ou tempos sem me perguntar. Só a capivara por enquanto; depois, o executável
> com 4 capivaras lutando. Fale comigo em português simples, relatórios curtos, uma pergunta no fim.
