# Manual — COMBATE e ANIMAÇÃO dos bichos (tudo em vídeo, por enquanto)

Porta de entrada única desta frente de trabalho. Uma conversa nova que leia este arquivo, mais o "▶ Retomar aqui" do
`docs/ESTADO.md`, deve conseguir continuar sem perguntar nada que já foi decidido. Os detalhes de cada etapa estão nos
documentos de `docs/revisoes/` apontados aqui.

## 0. Onde estamos (atualizado em 2026-12-14)
- **Fase:**
  - combate e animação são refinados **só em vídeo**, com a capivara desenhada;
  - **nada vai para o jogo** até o usuário liberar ("Nada de combate no jogo por enquanto", reforçado em 2026-12-14:
    "ainda não acho que devemos colocar no jogo");
  - o Laboratório do jogo abre com o combate antigo; a versão greybox C3 está guardada (`docs/revisoes/combate_c3.md`).
- **Aprovado pelo usuário:**

  | Etapa | Documento | Arquivo de saída |
  |---|---|---|
  | C1, bíblia de combate | `biblia_combate.md` | — |
  | C2, números e coreografia | `coreografia_c2.md` | `data/golpes.json` |
  | Capivara como personagem-piloto | `estrategia_personagem_animacao.md` | — |
  | Design C ("adesivo") | `design_capivara.md` | — |
  | Piloto das 7 cenas, um desenho por tick | `piloto_animacao.md` (refinos 1–4) | — |
  | Kit da capivara: definição | `especial_capivara.md` | — |
  | Kit da capivara: vídeo ("FICOU MUITO BOM") | — | `art/out/personagens/kit_capivara.mp4` |

- **Próximo:**
  - **elenco de 4 bichos** com estilos de jogo bem diferentes (proposta: `docs/revisoes/elenco_bichos.md`).
    - O usuário aprova **um bicho por vez**, começando pela ariranha.
    - Prancha de design da ariranha **aprovada** (montadora de andaime, 2 chaves; `design_ariranha.md`,
      `roupas_ariranha.md`).
    - **Golpes da ariranha (8 da matriz + kit) definidos** (`docs/revisoes/golpes_ariranha.md`). O **vídeo
      demonstrativo APROVADO**: `ariranha_demo.mp4` (`ariranha_anim.py`).
    - **Agora: o tatu-bola.** Corpo v2, roupa tuneleiro e prancha de design aprovados (`tatu_prancha.png`). Definição dos
      golpes e vídeo `tatu_demo.mp4` aprovados; fichas aprovadas; números em `data/bichos/tatu.json`. **Agora: o tamanduá** (`design_tamandua.md`: topógrafo, prancha e esquiva aprovadas; golpes `golpes_tamandua.md` aprovados com o cabo 52; vídeo `tamandua_demo.mp4` entregue, esperando aprovação).
  - **fichas dos 4 golpes do kit** (o usuário aprovou em 2026-12-14);
  - continuam fora do jogo e fora do `golpes.json`.
  - A ordem do resto está no §7.

## 1. Regras do usuário (valem sempre; frases dele entre aspas)
1. "Não mude uma linha do plano aprovado sem me perguntar." Tempos, dano, ângulos e nomes aprovados só mudam com a
   pergunta feita antes. Se o vídeo mostrar que um número aprovado está ruim, **pergunte**, mostrando o problema.
2. "Sem IA de imagem." Toda arte sai de código Python que escreve SVG.
3. "Abra e olhe as imagens e os quadros do mp4 antes de entregar." Veja o §6.
4. "Não me mande um vídeo que pareça igual ao anterior." A mudança tem de ser visível. Se for sutil, mostre antes ×
   depois lado a lado ou com zoom.
5. **Antes × depois** quando for refino: mesma luta, mesmo tick. Golpe novo não tem "antes"; diga isso com honestidade.
6. Nada de combate no jogo por enquanto (veja o §0).
7. Privacidade: nunca ponha e-mail ou dados pessoais do usuário em serviço externo.
8. Sem PR, a não ser que ele peça. Não construa ferramenta antes de precisar.
9. Conversa:
   - português simples, curto;
   - relatório de entrega com **até 15 linhas**, terminando com **UMA pergunta**;
   - o usuário fala por voz: interprete a intenção;
   - em dúvida de design, ofereça A/B e recomende uma.
10. **"Todos os modelos básicos dos personagens têm que ter esse contexto visual" (o da obra, 2026-12-14).** Todo bicho é
    um trabalhador da obra, com uma profissão da construção. Em todos: proteção de cabeça, luva e bota de obra, faixa
    refletiva, ferramenta de obra e a cor do jogador grande. Roupa fora da obra (mecânica de carro, mergulhadora,
    corredora…) não serve. Exemplo: `roupas_ariranha.md`.

## 2. Como é uma entrega (checklist, nesta ordem)
1. Gerar a prancha (PNG) ou o vídeo (mp4) com o gerador da pasta `art/src/personagens/`.
2. **Olhar:** quadros soltos dos ticks importantes, folha de contato e quadros tirados do próprio mp4 (§6). Corrigir e
   olhar de novo.
3. Se mudou tempo de golpe em `data/golpes.json` ou a marreta nos ticks ativos, rodar as 3 verificações do §5.
4. Documentação:
   - doc curto em `docs/revisoes/<tema>.md`: o que foi feito, o que a verificação pegou, limites e próximo passo;
   - "▶ Retomar aqui" do `docs/ESTADO.md` reescrito (curto, com o próximo passo exato);
   - linha em `docs/decisoes.md` dizendo quem decidiu (usuário) e o que é proposta (Claude);
   - quando o usuário aprova algo novo, também o manual certo (o kit está em `personagem.md` §5).
5. Commit e push (§9). PNG e mp4 entram com `git add -f`.
6. Mandar o arquivo com `SendUserFile` e o relatório (até 15 linhas e UMA pergunta).

## 3. Mapa dos arquivos (`art/src/personagens/`)
| Arquivo | O que faz | Comando | Saída |
|---|---|---|---|
| `capivara.py` | Boneco de curvas: `draw(pose, cor, expr)`; `ESTILO` = ganchos do design | (não rode sozinho: a prancha oficial sai do `visual.py`) | — |
| `visual.py` | Design C, o oficial (A e B ficaram como propostas): olho, capacete, roupa, marreta, balão de acerto, reação de quem apanha | `python3 visual.py` (prancha oficial C) · `… propostas` (A/B/C) | `capivara_prancha.png`, `design_capivara.png` |
| `anima.py` | `ease`, `lerp_pose`, poses básicas e clipes de movimento | `python3 anima.py` | `capivara_movimentos.mp4` |
| `coreografia.py` | Poses-chave **por tick** de cada golpe (`CU`, `BA`, `RV`, `NOVAS`, `PESADOS`, `ERRO_NOVO`), hitbox da marreta e fichas | `python3 coreografia.py` (fichas) · `… dados` (confere e grava `data/golpes_quadros.json`) | `coreografia/*.png` |
| `animatic.py` | **Simulação** tick a tick: `Cena` e `Lutador`, roteiro de botões, física, acerto, choque, congelada, preso/lançado, proteções | `… log` (eventos) · `… garantias` (prova as rotas) · sem argumento (vídeo palito) | `animatic_combate.mp4` |
| `atuacao.py` | Camada de atuação, só no corpo: pés plantados, molas, exagero, tremor, respiração | usada pelo piloto | — |
| `piloto.py` | Desenha a simulação com a capivara C: câmera, fundo, traços, efeitos, textos, HUD, câmera lenta | `python3 piloto.py` · `… 38,45` (ticks soltos) · `PILOTO_CENA=1..7` · `PILOTO_LOOK=atual` (desenho antigo) | `piloto_sequencia.mp4`, `piloto/*.png` |
| `especial.py` | Pranchas do especial e do kit | `python3 especial.py` · `… propostas` | `kit_capivara.png`, `especial_capivara.png` |
| `kit_anim.py` | **Kit animado:** `CenaKit` estende a `Cena` (especiais, barrinha, SUPER) e reusa o desenho do piloto | `… log` · `… N t1,t2` (ticks soltos) · `… N` (uma cena) · sem argumento (as 4) | `kit_capivara.mp4`, `kit/*.png` |
| `elenco.py` | Prancha do elenco: silhuetas, atributos, alcance e tempos dos 4 bichos | `python3 elenco.py` | `elenco_bichos.png` |
| `golpes_ariranha.py` | **Golpes da ariranha:** 3 quadros por golpe (`pose(base, f=, b=)` põe as mãos pelo ombro, sem "não alcança") + linha do tempo por fase | `SVG_TIMEOUT=240000 python3 golpes_ariranha.py` · `… quadros` | `golpes_ariranha.png` |
| `ariranha_anim.py` | **Vídeo da ariranha:** `CenaAri` estende a `CenaKit` (os 8 golpes, as 2 chaves, os 2 pulos no ar, o kit e o Bando) e veste a ariranha no desenho do piloto | `… log` · `… garantias` · `… N t1,t2` (ticks soltos) · `… N` (uma cena) · sem argumento (as 8) | `ariranha_demo.mp4`, `ariranha_demo/*.png` |
| `ariranha.py` | **Ariranha:** formas, cores, bandana, 2 chaves, rabo e poses, no esqueleto da capivara (`with vestida()`); roupa da obra escolhida: montadora de andaime (`ROUPAS`, `ROUPA[0]`) | `python3 ariranha.py` (prancha) · `… roupas` (3 roupas) | `ariranha_prancha.png`, `ariranha_roupas.png` |
| `tatu.py` | **Tatu-bola (proposta):** casco, escudinho, rabo blindado, britadeira em T e 3 roupas da obra, no esqueleto da capivara (`with vestido()`); `ROUPA[0]` escolhe a profissão | `python3 tatu.py prancha` · `… roupas` · `… corpo` (antes × depois do corpo v2) · `… teste` (folha rápida) | `tatu_prancha.png`, `tatu_roupas.png`, `tatu_corpo.png` |
| `golpes_tatu.py` | **Golpes do tatu:** 1 quadro por golpe (o acerto) + linha do tempo; reusa o `golpes_ariranha.py` | `SVG_TIMEOUT=240000 python3 golpes_tatu.py` · `… quadros` | `golpes_tatu.png` |
| `tatu_anim.py` | **Vídeo do tatu:** `CenaTatu` estende a `CenaKit` (os 8 golpes + Arrombo, armadura contra leves, esquiva em bola, o kit e o Terremoto) e veste o tatu (ou desenha a bola) no desenho do piloto. Renders em paralelo: `SVG_JOBS=<arquivo próprio>` | `… log [1,2]` · `… garantias` · `… N t1,t2` · `… N` · sem argumento (as 10) | `tatu_demo.mp4`, `tatu_demo/*.png` |
| `fichas_tatu.py` | **Fichas do tatu:** grava cada tick da `CenaTatu` (números do vídeo); cada tatu vira PNG (cairosvg, em 4 processos) e a página é montada com PIL (SVG inteiro passava de 100 MB e derrubava o Chromium) | `… 1`…`5` · sem argumento (as 5) · `… tabela` | `fichas_tatu/1_sequencia … 5_kit.png` |
| `tamandua.py` | **Tamanduá-bandeira (proposta):** focinho em tubo, faixa no ombro, garras, rabo-bandeira, picareta de cabo comprido e 3 roupas da obra, no esqueleto da capivara (`with vestido()`); `ROUPA[0]` escolhe a profissão | `python3 tamandua.py prancha` · `… roupas` · `… teste` | `tamandua_prancha.png`, `tamandua_roupas.png` |
| `golpes_tamandua.py` | **Golpes do tamanduá:** 1 quadro por golpe + linha do tempo; reusa o `golpes_ariranha.py` (como o `golpes_tatu.py`) | `SVG_TIMEOUT=300000 python3 golpes_tamandua.py` · `… quadros` | `golpes_tamandua.png` |
| `tamandua_anim.py` | **Vídeo do tamanduá:** `CenaTam` estende a `CenaKit` (os 8 golpes + Fincada, caixas pela picareta com a pega, esquiva com o rabo, Formigueiro, Linguada que puxa, Fisga e sobe com a viga pendurada, Abraço que agarra e arremessa) e veste o tamanduá pelo `tamandua.draw`. Renders em paralelo: `SVG_JOBS=<arquivo próprio>` | `… log [n]` · `… garantias` · `… alcance` · `… N t1,t2` · `… N` · sem argumento (as 11) | `tamandua_demo.mp4`, `tamandua_demo/*.png` |
| `quadros_arena.py` | **Quadros da arena de teste:** pega a `pose_livre` de cada vídeo (parado, corre, ar, pouso, esquivas, cambalhota da ariranha), desenha cada pose 2× (cor preta = base, branca − preta = máscara da cor do jogador) e confere a conta com as cores de verdade | `python3 art/src/personagens/quadros_arena.py [bicho]` | `game/assets/arena/bichos/`, `data/arena_teste/quadros.json` |
| `combo_capivara.py` | **Coreografia encadeada (aprovada em 2026-12-17):** uma pose por tick do leve 1 (de cima para baixo), leve 2 (puxa e bate de lado), leve 3 (vira o braço e desce) e do pesado saindo de onde cada leve parou (`pesado_leve1/2/3`); `no_chao` e `confere` (marreta fora do chão, mãos no cabo); `no_jogo`/`caixas`/`borra` alimentam o `golpes_arena.py` (rig e caixas) | `python3 combo_capivara.py` (prancha) → depois `python3 golpes_arena.py capivara --sem-imagens` e `… rig` | `art/out/arena/combo_prancha.png` |
| `corpo_capivara.py` | **Coreografia de CORPO INTEIRO (aprovada e no jogo 2026-12-17; `JOGO`, `caixas`, `passos` alimentam `golpes_arena.py`):** pés e raiz escritos no mundo (`K(r, …, pé_trás, pé_frente)`, sem patinar; flip −1 = de costas no giro), `volta` sem patinar, `folha` (todos os ticks no mundo) e `prancha` | `python3 corpo_capivara.py` (prancha) · `python3 corpo_capivara.py folha` | `art/out/arena/corpo_prancha.png` |
| `apanha_capivara.py` | **Ação 6, apanhar e voar (APROVADA 2026-12-17; no jogo):** poses de quem apanha (leve, perde o pé, voa, amassa) com giro do corpo inteiro (`spin`) e escala do corpo (`esc`); trajetória do voo pela física de `golpes.json › arremesso`. `rig` exporta para o jogo (quando cada chave entra: `capivara_rig.json › apanhar`; `capivara_rig.gd: _apanha_chave`) | `python3 apanha_capivara.py` · `python3 apanha_capivara.py rig` | `art/out/arena/apanha_prancha.png` · `data/arena_teste/capivara_apanha_rig.json` |
| `marretada_capivara.py` | **Ação 7, Marretada com finta (APROVADA 2026-12-17, no ritmo 2× dos leves e com o alcance novo; no jogo via `golpes_arena.py capivara --sem-imagens` e `golpes_arena.py rig`):** acertou (pula e cai, saindo da guarda), errou (marreta presa nos ticks 18–30, `presa()` prende a marreta no mundo), finta (esquiva aprovada com o 1º desenho misturado: `mistura_finta`, `alcanca` mantém as mãos no cabo); tempos D6 × ritmo 2× (preparo 32 t, erro 94 t); acertou sai por esquiva/pulo | `python3 marretada_capivara.py` | `art/out/arena/marretada_prancha.png` |
| `ariete_capivara.py` | **Ação 10, Aríete (prancha APROVADA 2026-12-17; no jogo via `golpes_arena.py rig`):** 21 desenhos (preparo 3 · ativo 6 · volta 12, ×2 no jogo): encolhe com a marreta na barriga, o quadril mergulha, se lança; CORRE QUICANDO com a marreta firme na frente (`FIRME`, a mesma nos 6 ticks do ativo: as caixas não mudam); FREIA arqueada para trás com os pés na frente; a cabeça passa do ponto; volta. Flags no rig: `vento` (meia-lua de giz na frente da marreta, do tamanho do passo; `capivara_rig.json › vento`), `sombra` (quica: os dois pés no ar), `fx` (poeira nos pés, só no chão). Passo (121 px), tempos, dano e PUF! iguais | `python3 ariete_capivara.py` | `art/out/arena/ariete_confere.png` |
| `gancho_capivara.py` | **Ação 8, Gancho (o do chat antigo, escolhido pelo usuário em 2026-12-17; no jogo via `golpes_arena.py rig`):** 18 desenhos (4 · 3 · 3 · 8, ×2 no jogo): pisa e a marreta vai para trás, agacha com a marreta deitada no chão atrás, ESTOURA e a marreta passa por baixo do corpo, num pulinho (air), a marreta sobe pela frente (TOC!) e passa por cima, o capacete pula, AMASSA no pouso, a marreta volta por cima. `mira_caixa` põe a cabeça da marreta dentro das caixas de hoje (com o air) nos ticks do ativo. Flags: `borra` 4–6, `sombra` 5–9 (só no chão), `fx` (poeira 1, 3 e 11) | `python3 gancho_capivara.py` | `art/out/arena/gancho_prancha.png` |
| `rasteira_capivara.py` | **Ação 9, Rasteira (2026-12-17, igual ao vídeo aprovado do chat antigo; no jogo via `golpes_arena.py rig`):** 15 desenhos (3 · 3 · 2 · 7, ×2 no jogo): marreta para trás, raspa o chão atrás, agacha, DISPARA num bote comprido e baixo, varre rente ao chão (ZÁS!), segura deitada, levanta o peito, o pé volta, guarda. `GA.mira_caixa` põe a cabeça da marreta nas caixas de hoje (ticks 3–5). Flags: `borra` + `cima` 3–5 (arco de giz por cima, subindo por trás), `reto` 3 (chega em linha reta), `fx` (poeira da marreta atrás 1–2, do pé de trás 3, da marreta na frente 4) | `python3 rasteira_capivara.py` | `art/out/arena/rasteira_confere.png` |
| `meteoro_capivara.py` | **Ação 11, Meteoro (APROVADO 2026-12-17; no jogo via `golpes_arena.py rig`):** 20 desenhos (5 · 4 · 3 · 8, ×2 no jogo), no ar: encolhe, ESTICA, passa do ponto, o quadril vira, o peito vira, MERGULHA, BLAM! (marreta embaixo dos pés), CRAVA com as pernas esticadas para trás, ENROLA em bola, desenrola. `KA` = K no ar (os pés andam com a raiz). `GA.mira_caixa` nos ticks 5–8. `BORRA` 5–7. No jogo o rastro só fica preso acima dos pés quando a capivara está no chão (amostra `chao`) | `python3 meteoro_capivara.py` | `art/out/arena/meteoro_prancha.png` |
| `coreografia.py` › pilao | **Ação 12, Pilão (o do piloto, refino 4, aprovado no vídeo das 7 cenas; no jogo via `golpes_arena.py rig`, 2026-12-17):** 34 desenhos (8 parada no ar · queda que segura o último até pousar · onda 4 · volta 14, ×2 no jogo): sobe encolhendo, a marreta atrás da cabeça, arqueia; despenca com a marreta embaixo dos pés, orelhas e capacete no vento; amassa e quica. No jogo: `borra` + `gira_longe` 1 no 8 (a marreta desce pela frente), poeira dos dois lados no 16. O `pousa` da linha estica com o ritmo (`golpes.gd`) | `python3 golpes_arena.py rig` | `art/out/arena/pilao_botoes.mp4` |
| `kit_anim.py` › kit | **Ação 13, kit + SUPER (o do vídeo `kit_capivara.mp4`; no jogo via `golpes_arena.py rig › kit`, 2026-12-17; PROVISÓRIO — a redefinir, `PASSAGEM_CAPIVARA.md` §0.1):** um desenho por tick de cada uma das 12 trilhas (`tch_*`, `red_*`, `gei_*`, `mar_*`; o kit não estica com o ritmo, `bicho_capivara.gd` chama `mostra` a cada tick). Tchibum: no `tch_sub` só a cabeça, o capacete e as orelhas acima da linha d'água (`sub`, `_peca_corte`). Marretão: `gig` = a cabeça da marreta cresce (peça `marreta_cab`, até ×2,5). O desenho vem de `kit_poses()`, o mesmo código das trilhas em quadros | `python3 golpes_arena.py rig` | `art/out/arena/kit_botoes.mp4` |
| `tchibum_capivara.py` | **Especial 1, Tchibum (prancha APROVADA 2026-12-17; no jogo via `golpes_arena.py rig › kit`):** preparo 10 (agacha de mergulhador, empurra, pula de cabeça girando, TCHIBUM na poça), nado `tch_sub` (só a cabeça, que boia; repete enquanto segura), estouro 4 em cima da coluna, volta 20 (sacode, a marreta passa por cima da cabeça, pousa). Flags no rig: `corte` (o corpo some abaixo da linha d'água, `adesivo.gdshader`), `espuma` (debaixo dos pés na coluna), `borra` 5–7, `fx` poeira no empurrão, `subr`. Água em papel e giz em `efeitos.gd › _agua_papel`, atrás dos lutadores (`arena.gd › fx_atras`). Tempos, dano, caixa e passos iguais. O modo em quadros (F7) segue com o desenho antigo | `python3 tchibum_capivara.py` | `art/out/arena/tchibum_botoes.mp4` |
| `redemoinho_capivara.py` | **Especial 2, Redemoinho (prancha APROVADA 2026-12-17; no jogo via `golpes_arena.py rig › kit`):** preparo 6 (pisa, TORCE, enrolada, o quadril vira antes do peito, SOLTA), giro 24 — um desenho por tick (pião num pé só deslizando; uma volta a cada 8 ticks; de costas na meia volta com `flip`; a marreta curta para a câmera com `tool_sx` e atrás do corpo na metade de longe; TUM no 0 e no 8, PLAFT! no 16 com uma mão solta; a última volta tonteia), volta 14 (FREIA arqueada, escorrega, tonta, guarda). Efeitos em `efeitos.gd › _agua_papel`: `lamina` de papel, `giro` = redemoinho de giz oval em duas metades (a de trás em `fx_atras`), `tontura`. Balões TUM!/PLAFT! pela `palavra` do golpe. Tempos, batidas, dano, caixa e arrasto iguais | `python3 redemoinho_capivara.py` | `art/out/arena/redemoinho_botoes.mp4` |
| `geiser_capivara.py` | **Especial 3, Gêiser (prancha APROVADA 2026-12-17; no jogo via `golpes_arena.py rig › kit`):** preparo 5 (impulso, CRAVA a marreta, agacha fundo, a poça ferve, já vai), sobe 18 — um desenho por tick (XUÁ! esticada no jato com a marreta para cima; o jato vai junto dos pés até `gei_cola` = 7 e depois afunda `gei_afunda` px/tick e quebra em gotas por baixo; encolhe no alto; a marreta passa por cima da cabeça até a pose de ápice do jogo). O corpo não sobe na trilha: quem sobe é o lutador. Efeitos em `efeitos.gd › _agua_papel`: poça com `ferve`, `jato` de papel (atrás), `espuma` nos pés e `riscos` de subida (na frente). Balão XUÁ! em `gei_balao`; pingos de papel no acerto. Tempos, altura, dano, caixas e a saída livre (Meteoro) iguais | `python3 geiser_capivara.py` | `art/out/arena/geiser_botoes.mp4` |
| `marretao_capivara.py` | **SUPER, Marretão (prancha APROVADA 2026-12-17; no jogo via `golpes_arena.py rig › kit`):** preparo 24 (planta, SUPER!, puxa por cima e a marreta incha, INCHA arqueada na ponta, treme = NÃO PARA!, agacha, PULA com `air`), ativo 4 (desce com o rastro ARCO, KABUM! com o corpo todo e a cabeça gigante cravada no chão, amassa, crava), volta 40 (presa com trancos e suor, desincha 10–18 com pof! no 14, ufa, guarda). O tamanho da marreta por tick vem das curvas de hoje (`kit_anim.escala_marreta`/`desincha`). Efeitos em `efeitos.gd › _agua_papel`: `zona` de fita de obra que desenrola, `tremor` de giz, `racha` e `lascas` de papel, `suor`, `pof` de papel; balão KABUM! em `mar_balao`; lascas no lugar da estrela no acerto. Tempos, área, dano, lançamento e NÃO PARA iguais | `python3 marretao_capivara.py` | `art/out/arena/marretao_botoes.mp4` |
| `combate.py` | Versão antiga (24 quadros/s, antes da bíblia) | — | só histórico |

Os números ficam em `data/golpes.json` (golpes básicos), `data/controller.json` (física e esquiva) e, **só por enquanto**,
em `ESP`/`GOLPE` dentro do `kit_anim.py` (o kit sobe para o `golpes.json` quando o combate puder mudar).

Todos os comandos rodam a partir de `art/src/personagens/`. As saídas vão para `art/out/personagens/`, que está fora
do git (veja o §9).

## 4. Como a luta vira vídeo
1. `golpes.json` dá os tempos de cada golpe (preparo, ativo, segura, volta), dano, ângulo, força e congelada.
2. `coreografia.py` dá a pose de cada tick e a caixa de acerto (cabeça de ferro da marreta + 4 px).
3. `animatic.py` simula a luta a partir de um **roteiro de botões**:
   - cada entrada é `(tick, "Nome", ação, argumento)` e fica 8 ticks no buffer;
   - ações:
     - `"leve"`/`"pesado"`, com direção `"cima"`, `"baixo"`, `"frente"` ou nenhuma;
     - `"anda"` com -1, 0 ou 1;
     - `"pulo"` com quantos ticks segura;
     - `"esquiva"` com a direção;
     - `"vira"`.
   - O kit acrescenta `"especial"` (`"baixo"`, `"frente"`, `"cima"` ou nada), `"super"` e `"solta"` (sai do Tchibum).
4. Ordem dentro de um tick (`Cena.passo`):
   1. roteiro;
   2. `atualiza` de cada lutador;
   3. `empurra` (caixa de empurrão: ninguém fica a menos de 88 px no chão);
   4. `colisoes` e `acerta`;
   5. câmera;
   6. `t += 1`.
5. `atuacao.atua(cena)` põe vida no corpo e grava a pose final em `f.pose_vis`.
6. `piloto.quadro_svg` desenha o quadro, que é rasterizado pelo Chromium (`tools/render_svg.js`); depois o ffmpeg
   monta o mp4.
7. Sequência de cada cena no vídeo:
   1. cartão de título (100 quadros);
   2. tempo real;
   3. pausa;
   4. câmera lenta ¼ do trecho `lento=(a, b)`;
   5. pausa;
   6. tempo real de novo.

**Chaves da pose (`capivara.draw`):**
- corpo: `lean` (inclinação), `sq` (amassa e estica), `dx`/`dy` (desloca), `air` (altura);
- marreta: `tool=(x, y, ângulo)`, `tool_back` (atrás do corpo), `tool_sx` (marreta em perspectiva no giro);
- pés: `feet=[(x, y, ângulo), (x, y, ângulo)]`;
- cabeça e rosto: `face` (expressão), `ear`, `head`, `look`, `helmet_dy`;
- giro: `spin`, `spin_c`, `flip` (vira de costas sem estreitar);
- articulação: `curva` (dobra na cintura), `ombro`, `pescoco`;
- mão: `hand_free` (mão solta).
- bicho de 2 armas: `tool2=(x, y, ângulo)` = ferramenta da mão de trás (atrás do corpo; `tool2_front` = na frente).
- bicho de rabo: `rabo=((meio), (ponta))`, desenhado pelo gancho `ESTILO["rabo"]`.
- Outro bicho no mesmo esqueleto: veja `ariranha.py` (`with vestida():` troca formas, cores e partes).
- A mão alcança 17,5 px (ariranha) ou 23 px (capivara) a partir do ombro. Se passar, o desenho avisa "não alcança".

Curvas de `ease`: `"io"`, `"in"`, `"out"`, `"lin"`.

**Para estender sem quebrar o que foi aprovado:** faça uma subclasse (como a `CenaKit`) e troque `P.corpo` ou outro
desenho por fora. **Não edite `animatic.py`/`piloto.py`** para coisa nova: os vídeos antigos têm de continuar iguais.

## 5. Verificações (quando mudar tempo ou marreta dos ticks ativos)
```
cd art/src/personagens
python3 animatic.py garantias      # ~2 s; as 4 rotas garantidas, em todas as distâncias e %, têm de dar N/N
python3 coreografia.py dados       # confere chaves × tempos e alcance das mãos; regrava data/golpes_quadros.json
godot --headless --path game --fixed-fps 60 -- --autotest --so=combate2   # rodar a partir da raiz do repositório
```
O que falhar corrige o **número**, não o desenho. Número aprovado só muda com pergunta ao usuário (§1).

## 6. Como olhar antes de entregar
- **Simular primeiro:** `python3 kit_anim.py log` (ou `animatic.py log`). Confira se cada acerto acontece no tick
  esperado. Mexer em posição inicial ou roteiro muda tudo; rode o `log` de novo.
- **Ticks soltos:** `python3 kit_anim.py 2 15,21,31` grava `art/out/personagens/kit/2_0015.png`… Para o piloto:
  `PILOTO_CENA=3 python3 piloto.py 38,45`.
- **Folha de contato:** junta vários PNG numa imagem só (mais barato de olhar):
  ```
  python3 -c "from PIL import Image; import glob
  ims=[Image.open(f).convert('RGB').resize((864,486)) for f in sorted(glob.glob('art/out/personagens/kit/2_*.png'))]
  o=Image.new('RGB',(864*3,486*((len(ims)+2)//3)),'white')
  [o.paste(im,((i%3)*864,(i//3)*486)) for i,im in enumerate(ims)]; o.save('/tmp/folha.png')"
  ```
- **Quadros do mp4 final:** quadro n = 100 (cartão) + tick, no primeiro trecho em tempo real.
  ```
  ffmpeg -i kit_cena1.mp4 -vf "select='eq(n\,150)+eq(n\,160)',scale=640:-1" -vsync 0 /tmp/v_%02d.png
  ```
- **O que procurar:**
  - dois bonecos ocupando o mesmo lugar;
  - texto longe de quem fala ou fora da tela;
  - efeito tapando o golpe (rastro da marreta: o ARCO aprovado em 2026-12-17 fica atrás do corpo, do lado de fora da
    volta, nunca na cara nem em cima do martelo; nada de faixa na cor do jogador — `capivara_rig.gd: _arco`);
  - marreta atravessando o corpo;
  - pé patinando;
  - giro que não parece giro;
  - vítima que cai na cabeça de quem bateu;
  - título errado no cartão.

## 7. Como fazer um golpe novo ou o kit de outro bicho
0. **Design do bicho:** prancha de design no estilo C com uma **profissão da obra** (regra 10 do §1). Modelo:
   `ariranha.py` (`prancha`, `roupas`).
1. **Prancha de proposta** (como o `especial.py`), com preparo · ativo · resultado de cada golpe e as regras.
   O usuário escolhe.
2. **Definição em doc** (`docs/revisoes/especial_<bicho>.md`, modelo: `especial_capivara.md` §2): tempos em ticks,
   dano, ângulo, força, recarga e papel. Registre em `decisoes.md` o que foi decisão dele e o que foi proposta sua.
3. **Animar tick a tick no vídeo:**
   - uma cena de demonstração por golpe, com um rival que reage;
   - poses-chave em listas `(tick, pose, curva)` e a função `chaves()`;
   - efeitos em `fx_atras`/`fx_frente`;
   - HUD com barrinha e ícones de recarga.
   - Olhe e corrija (§6). Entregue.
4. Aprovado → **fichas** (como as de `coreografia.py`: um desenho por tick + linha do tempo + hitbox).
5. Fichas aprovadas → números para o `golpes.json` + as 3 verificações do §5.
6. **Só com o usuário liberando:** levar ao jogo (Laboratório primeiro). Avisos que já se sabe:
   - o `robot.gd` ainda não tem a caixa de empurrão;
   - o desenho na Godot precisa da atuação e da dobra.

Formato do kit (aprovado):
- ESPECIAL + direção = 3 golpes próprios, com recarga;
- leve + pesado com a barrinha cheia = SUPER;
- engenhoca em espera;
- regras da barrinha: `personagem.md` §5.

## 8. Armadilhas já encontradas (não repetir)
- **Memória:** no máximo **2 renders em paralelo**, cada um com seu `SVG_JOBS=<arquivo>.json`. Com 4 estourou a memória.
  Cena longa → rode as cenas separadas (`kit_anim.py N`) e junte com
  `ffmpeg -f concat -safe 0 -i lista.txt -c copy saida.mp4`.
- **Tempo:** uma cena de ~120 ticks com câmera lenta leva alguns minutos. Rode em segundo plano.
- **Fonte:** a Fredoka vai embutida no SVG (`piloto.FONTE`, de `game/assets/fonts/`). Em Fredoka, "IV" vira "N"
  ("CAPNARA"); escreva `CAPI<tspan dx="3">V</tspan>ARA`. O título da prancha fica fora do filtro `rough`.
- **Registro (`log`):** o formato é `f"t{t:4d} …"`. Para tirar o tick de volta, use `int(linha[1:5])`.
- **Sobreposição:**
  - no impacto que sobe, levante a vítima (Tchibum: vítima a -80 px);
  - SUPER com armadura afasta quem encosta;
  - especiais que passam por baixo não empurram.
- **Texto:** coloque perto de quem fala (`y` de -60 a -130 do lutador), nunca no alto da tela.
- **Giro:** só virar o corpo não lê como giro. Precisa de `flip` + `tool_sx` + rastro da ferramenta + anéis.
- **Vítima lançada para cima** cai de volta na cabeça de quem bateu. No roteiro, faça ela se afastar no ar.
- **Ângulo aprovado** (ex.: Tchibum 85°) não se troca para resolver desenho. Resolva no desenho ou pergunte.
- **Conferir contra o doc aprovado** antes de renderizar: o pião chegou a bater 2 ticks depois do combinado. Foi
  pego e corrigido para 0, 8 e 16.

## 9. Git, ramos e arquivos
- Trabalho atual no ramo **`claude/brave-planck-brqeyk`**, espelhado em `claude/dreamy-franklin-lu4is0`:
  ```
  git push origin claude/brave-planck-brqeyk
  git push origin claude/brave-planck-brqeyk:claude/dreamy-franklin-lu4is0
  ```
  O `main` só recebe com permissão do usuário. **Se você abriu numa conversa nova e o `docs/ESTADO.md` não fala do
  kit da capivara, você está no ramo errado:** rode `git fetch origin && git checkout claude/brave-planck-brqeyk`.
- `art/out/` é ignorado pelo git: entregas (png/mp4) entram com `git add -f`. Quadros soltos e vídeos por cena não
  entram.
- Antes de cada commit, descarte o lixo do gerador:
  ```
  git checkout -- art/out/.jobs.json art/src/__pycache__/
  ```
- Fim de commit:
  ```
  Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
  Claude-Session: https://claude.ai/code/session_017desNFWDCfetF2NJmydbgV
  ```
  Numa sessão nova, use a linha que o próprio ambiente indicar.
- Ferramentas:
  - Python 3 com `cairosvg` e `PIL`;
  - Node com Playwright e Chromium;
  - `ffmpeg`;
  - Godot 4.7.1.
  
  Na nuvem: `bash tools/setup_nuvem.sh` (veja o `COMO_TRABALHAR.md` §7).
