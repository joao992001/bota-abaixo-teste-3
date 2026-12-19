# Bota-Abaixo — estado do projeto (2026-11-24)

Leia isto primeiro ao retomar o projeto numa sessão nova. Histórico de decisões: `docs/decisoes.md`.
Repositórios (GitHub privado, ramo `main`): `joao992001/bota-abaixo` = versão estável (não mexer) ·
`joao992001/bota-abaixo-teste-2` = cópia anterior (congelada) · **`joao992001/bota-abaixo-teste-3` = cópia para as mudanças estruturais grandes (trabalhe aqui).**

## ▶ Retomar aqui (sessão nova) — atualizado 2026-12-17 (ARENA DE TESTE: parado, corrida, pulo, esquiva 2, leves, coreografia e ritmo 2× APROVADOS; corpo inteiro e rastro ARCO APROVADOS; ação 6, apanhar e voar, APROVADA; ação 7, Marretada com finta, APROVADA (ritmo 2×, alcance novo); ação 10, ARÍETE, APROVADO; ação 8, GANCHO, no jogo esperando o sim do vídeo; próxima conversa: docs/PASSAGEM_CAPIVARA.md)
**Ramo de trabalho: `claude/brave-planck-brqeyk`** (espelhado em `claude/dreamy-franklin-lu4is0`). O `main` só recebe com
permissão do usuário, a cada vez. Se este texto não fala de "F5 recarrega", você está no ramo errado:
`git fetch origin && git checkout claude/brave-planck-brqeyk`.

**▶▶▶ ONDE PARAMOS (2026-12-19, DIAGNÓSTICO DE FLUIDEZ): o usuário: "melhorou bastante… já tá mais jogável… mas não tem a fluidez do jogo normal; vocês têm que me dizer o porquê". Medido aqui: a arena e o modo antigo têm a mesma carga (processador ~7 ms/quadro nos dois; desenho 490 vs 700 chamadas) — não achei causa no servidor (sem placa de vídeo). Diferença real encontrada: a congelada por acerto da arena é "média" (4–14 ticks, data/controller.json › hitstop.perfil) e a do jogo antigo é "atual" (2–6). Feito: linha de baixo mostra quadros/s · pior quadro (ms, último segundo) · engasgos (quadros > 25 ms nos últimos 10 s); F9 liga/desliga borda e sombra das capivaras. PRÓXIMO: o usuário ler os números (engasgos > 0 = o computador demora → testar F9 e F7; engasgos 0 = é a congelada → F6 "atual (2/6)" e, se ele aprovar, virar o padrão).**

**▶▶▶ ONDE PARAMOS (2026-12-18, OTIMIZAÇÃO + ESPECIAIS NO AR): o usuário disse "o jogo tá muito mal otimizado… travando demais" (o modo antigo roda liso na máquina dele), "os personagens estão atacando muito rápido" e que o Redemoinho voa para fora da plataforma com a água junto. Feito: (1) a capivara em partes não usa mais CanvasGroup (cada uma copiava a tela inteira para a borda de adesivo — caro em placa de vídeo, invisível no servidor sem placa): agora sombra, borda e corpo são gravados 1× por quadro e repetidos num shader simples (game/arena/peca.gdshader; adesivo.gdshader apagado); visual igual (diferença média < 2/255). Medição no servidor (sem placa): arena 69 ms/quadro mediana, p95 83, sem picos — igual ao modo antigo no mesmo servidor (55–89 ms). (2) Bonecos pensam a cada 0,4 s com chances (data/arena_teste/mapa.json › boneco.luta_pensa_cada / luta_chances), antes decidiam a cada tick. (3) Redemoinho no chão: passou da beirada, o giro acaba e ela cai com o embalo (ArenaMapa.tem_chao); no ar: sem lâmina d'água nem pingos. Gêiser no ar: sem poça. Tchibum no ar: bloqueado (já era). 4 testes novos; arena 0 falhas em 163; bateria OK. PRÓXIMO: o usuário jogar e dizer se ainda trava (ler o "quadros/s" na linha de baixo).**

**▶▶▶ ONDE PARAMOS (2026-12-18, CONTROLE E FLUIDEZ): o usuário já joga a sala ("já tá rolando") e pediu: controle direto (arena.gd › entrada_de/quer_sair: ○ especial, L1/L2 SUPER, R1/R2 esquiva, SELECT sai); tirar o Aríete (regras_golpe.correndo removido; cenas de vídeo com Aríete puladas no autoteste); fluidez (janelas: esquiva prep/segura/volta, pulo segura/volta, "anda" na volta para trás — sem exigir acerto; pesado errado só na volta; especiais seguem travados). Testes: arena 0/159, bateria OK. PRÓXIMO: o que o usuário sentir com isso.**

**▶▶▶ ONDE PARAMOS (2026-12-18, SALA DE TESTE MAIS LEVE): o usuário disse "lento / travando". Medido por função de desenho: a causa era o redesenho a CADA PASSO da física (queue_redraw no passo → a Godot desenha de novo após cada passo; com o jogo lento, vários passos por quadro = cada capivara desenhada 4–5× por quadro, bola de neve). Agora `ArenaDados.redesenha(nó)` + `arena._process` → 1 desenho por quadro mostrado (rig, efeitos, lutador, HUD). Render por software daqui: 13 → 18 quadros/s (o resto é a falta de placa de vídeo). A borda de adesivo NÃO era o peso (testado). Também: anel de giz do Redemoinho em triângulos (500 erros "triangulation failed" sumiram). Depois ("melhorou bastante, mas ainda trava"): membros em 1 comando de triângulos por camada (18 → 21 quadros/s aqui; mesmo desenho). PRÓXIMO: os quadros/s na máquina do usuário e se a trava é lentidão constante ou trancos.**

**▶▶▶ PRÓXIMA CONVERSA (2026-12-17, passagem pedida pelo usuário): leia primeiro `docs/PASSAGEM_CAPIVARA.md` (§0.1 = os 4 especiais refeitos; §3 = armadilhas; §6 = o executável; §7 = o prompt). A capivara está pronta: golpes normais e os 4 especiais (Tchibum, Redemoinho, Gêiser e Marretão) tick a tick no jogo, com efeitos em papel e giz. PENDENTE: o sim do vídeo do Marretão (`art/out/arena/marretao_botoes.mp4`, enviado, sem resposta). PRÓXIMO: o executável só com capivaras (4 lutando). ATENÇÃO: o envio ao GitHub foi recusado (403) a sessão inteira; se o ramo não tiver o commit "Passagem: especiais da capivara prontos", peça ao usuário o arquivo `especiais_capivara.bundle` (PASSAGEM §3).**

**▶▶ ONDE PARAMOS (2026-12-17, ESPECIAL 4 MARRETÃO NO JOGO): prancha aprovada ("Aprovo, leva o Marretão pro jogo e grava o vídeo"). No jogo: `MR.trilhas()` + `MR.MARCAS` no rig (nos quadros F7 continua o Marretão antigo); `bicho_capivara.gd › _marretao` (zona de fita de obra em `fx_atras` que desenrola no tick 2; tremor de giz no 13; KABUM! = racha + lascas + balão em `mar_balao` + tremor de tela; suor na volta 4 e 8; pof no 14; a racha apaga no 20–30); `efeitos.gd › _agua_papel` (zona, tremor, racha, lascas, suor, pof); `arena.gd › fx_acerto` com lascas no acerto do Marretão. Demo `--arena-demo=marretao` (P1 com a barrinha cheia; o P3 bate nela no preparo em 56 e ela não para; KABUM! em 67 pega P2 e P3). Vídeo ENVIADO: `art/out/arena/marretao_botoes.mp4` (5 s, ANTES no canto, câmera lenta ×4 e ×2). Arena 0 falhas em 154. Com isso os 4 especiais da capivara estão refeitos (Tchibum, Redemoinho, Gêiser, Marretão). PUSH BLOQUEADO (403). Próximo: o sim do vídeo → o executável só com capivaras (4 lutando), PASSAGEM §6.**

**▶▶ ONDE PARAMOS (2026-12-17, ESPECIAL 4 MARRETÃO — PRANCHA): Gêiser APROVADO no vídeo ("Aprovo, pode seguir para o Marretão"). Prancha do Marretão ENVIADA: `art/out/arena/marretao_prancha.png` (`art/src/personagens/marretao_capivara.py`; `--so-confere`): preparo 24 (planta, SUPER! com a área listrada, puxa a marreta por cima e ela incha, INCHA arqueada na ponta, treme segurando = NÃO PARA!, agacha, PULA com air −14/−20), ativo 4 (desce com o rastro ARCO, KABUM! com o corpo todo, a cabeça gigante cravada no chão, amassa, crava), volta 40 (presa: trancos para trás e suor; desincha 10–18, pof! no 14 e ela vai para trás; ufa satisfeita; volta para a guarda). A marreta incha/desincha nas curvas de hoje (`kit_anim.escala_marreta`/`desincha`). `trilhas()` = mar_prep/mar_ativo/mar_volta; `MARCAS` (poeira, borra 23 e ativo 0–1). Tempos, área, dano, 45°, força e NÃO PARA iguais. ESPERANDO O SIM. Ao aprovar: `golpes_arena.py › kit_poses` usa `MR.trilhas()` (o rig já tem `gig` e `air`) e aplica `MR.MARCAS`; `bicho_capivara.gd › _marretao` com efeitos em papel e giz (zona de fita de obra, tremor de giz, racha e lascas, balão KABUM!, suor, pof de papel); demo `--arena-demo=marretao` (P1 com a barrinha cheia); vídeo com ANTES e câmera lenta. Depois: o executável com 4 capivaras. PUSH BLOQUEADO (403).**

**▶▶ ONDE PARAMOS (2026-12-17, ESPECIAL 3 GÊISER NO JOGO): prancha aprovada ("Aprovo, leva o Gêiser pro jogo e grava o vídeo"). No jogo: `GS.trilhas()` + `GS.MARCAS` no rig (nos quadros F7 continua o Gêiser antigo); `bicho_capivara.gd › _geiser` (poça de papel com `ferve` no preparo 2 até o sobe 3; `jato` de papel atrás, junto dos pés até `gei_cola`, depois afunda `gei_afunda` e quebra; `espuma` nos pés e `riscos` de subida na frente; balão XUÁ! em `gei_balao`; pingos no acerto em `arena.gd › fx_acerto`); `efeitos.gd › _agua_papel` (jato, espuma, riscos, bolhas da poça, `_respingo`). Demo `--arena-demo=geiser` (P1 −250 acerta P2 em 45 e cai livre; anda até o P3, acerta em 305 e emenda o Meteoro no alto em 330). Vídeo ENVIADO: `art/out/arena/geiser_botoes.mp4` (6 s, ANTES no canto, câmera lenta ×4). Arena 0 falhas em 154. Nota: Cutucão → Gêiser quase não pega (o rival escorrega para fora do jato) — alcance não mexido. PUSH BLOQUEADO (403). Próximo: o sim do vídeo → Marretão (SUPER), prancha tick a tick.**

**▶▶ ONDE PARAMOS (2026-12-17, ESPECIAL 3 GÊISER — PRANCHA): Redemoinho APROVADO no vídeo ("Aprovo, pode seguir para o Gêiser"). Prancha do Gêiser ENVIADA: `art/out/arena/geiser_prancha.png` (`art/src/personagens/geiser_capivara.py`; `--so-confere`): preparo 5 (impulso, CRAVA a marreta, agacha fundo com a poça fervendo, treme, já vai) e sobe 18, um por tick (XUÁ! esticada no jato com a marreta para cima e as orelhas batendo; o jato de papel solta dos pés no 7 e afunda; freia; NO ALTO encolhe; a marreta passa por cima da cabeça e chega na pose de ápice do jogo = sem tranco na saída livre). `trilhas()` = gei_prep/gei_sobe (o corpo não sobe na trilha: quem sobe é o lutador no jogo); `MARCAS` (poeira no CRAVA). Tempos, altura 224, dano, caixas e saída livre iguais. ESPERANDO O SIM. Ao aprovar: `golpes_arena.py › kit_poses` usa `GS.trilhas()` e o rig aplica `GS.MARCAS`; `bicho_capivara.gd › _geiser`: poça de papel que ferve, coluna de papel que solta dos pés depois do 7 e afunda, espuma, gotas, riscos de subida, balão XUÁ!, gotas no acerto; demo `--arena-demo=geiser`; vídeo com ANTES e câmera lenta. PUSH BLOQUEADO (403).**

**▶▶ ONDE PARAMOS (2026-12-17, ESPECIAL 2 REDEMOINHO NO JOGO): prancha aprovada ("Aprovo, leva o Redemoinho pro jogo e grava o vídeo"). No jogo: `RD.trilhas()` + `RD.MARCAS` no rig (red_gira com 24 desenhos; nos quadros F7 continuam os 8 antigos, repetidos); `bicho_capivara.gd › _redemoinho` (`mostra("red_gira", u)`, giro em 2 metades `giro`/`giro_a` com `fi` = 45°·(u % 8), pingos a cada 4 ticks, tontura na volta 3); `efeitos.gd › _agua_papel` (lamina, giro, tontura); `capivara.json` palavra TUM!/PLAFT!. Demo `--arena-demo=redemoinho` (P1 −420 gira em P2: TUM 46, TUM 58, PLAFT! 70; anda, Cutucão em P2 em 300 e Redemoinho emendado 314: 320, 332, 344). Vídeo ENVIADO: `art/out/arena/redemoinho_botoes.mp4` (8 s, ANTES no canto, câmera lenta ×¼). Arena 0 falhas em 154. PUSH BLOQUEADO (403). Próximo: o sim do vídeo → Gêiser (prancha tick a tick).**

**▶▶ ONDE PARAMOS (2026-12-17, ESPECIAL 2 REDEMOINHO — PRANCHA): Tchibum APROVADO no vídeo ("Aprovo, pode seguir para o Redemoinho"). Prancha do Redemoinho ENVIADA: `art/out/arena/redemoinho_prancha.png` (`art/src/personagens/redemoinho_capivara.py`: `preparo()` 6, `gira(u)` + `batida()` 24 — um por tick, `volta()` 14; `trilhas()` nos nomes red_prep/red_gira/red_volta; `MARCAS`; `confere()` = a marreta na caixa nas batidas 0, 8, 16). Ao aprovar: `golpes_arena.py › kit_poses` usa `RD.trilhas()` e o rig aplica `RD.MARCAS` (como o Tchibum); `bicho_capivara.gd › _redemoinho` passa a mostrar `red_gira` no tick u (não u % 8); efeitos em papel e giz: `lamina` (papel), `giro` = redemoinho de giz oval com a metade de trás em `fx_atras`, pingos, balões TUM!/PLAFT!, tontura na volta 3–12; demo `--arena-demo=redemoinho`; vídeo com ANTES e câmera lenta. PUSH BLOQUEADO (403).**

**▶▶ ONDE PARAMOS (2026-12-17, ESPECIAL 1 TCHIBUM NO JOGO): prancha aprovada ("Aprovo, leva o Tchibum pro jogo e grava o vídeo"). No jogo: `tchibum_capivara.py › trilhas()/MARCAS` → `golpes_arena.py rig › kit` (tch_prep 10, tch_sub 40, tch_est 4, tch_volta 20; `borra`, `corte`, `espuma`, `fx`, `subr`); `capivara_rig.gd` (corte na linha d'água pelo `adesivo.gdshader › corte`, espuma, giro do Tchibum no centro já subido, capacete preso na cabeça nadando, nó do corpo SEM suavização de física = o giro não atrasa 1 tick); `efeitos.gd › _agua_papel` (poça, anel, coroa, coluna, gotas em papel e giz); `arena.gd › fx_atras` (água atrás dos lutadores; gotas no acerto do Tchibum); `bicho_capivara.gd › _tchibum` (coroa, balão TCHIBUM!, esteira). Regra nova ATIVA: especial logo depois de um leve que acertou (`capivara.json › regras_golpe.janelas.por_botao.leve.especial`). Demo `--arena-demo=tchibum` (P1 −450 mergulha em 40 e acerta P2 em 79; Cutucão em P3 em 300 e Tchibum emendado acerta em 331). Vídeo ENVIADO: `art/out/arena/tchibum_botoes.mp4` (14 s; ANTES no canto; câmera lenta ×¼ dos dois). Arena 0 falhas em 154. O modo em quadros (F7) continua com o Tchibum antigo. O erro 'q46' no teste da arena já existia. PUSH BLOQUEADO (403): commits só locais. Próximo: o sim do vídeo → Redemoinho (prancha tick a tick).**

**▶▶ ONDE PARAMOS (2026-12-17, ESPECIAL 1 TCHIBUM — PRANCHA): coreografia dos 4 especiais APROVADA, com as 2 mudanças ("Sim, aprovo, pode começar pelo Tchibum"): (1) um especial pode sair logo depois de um leve que ACERTOU (segura/volta do leve, só se acertou; o SUPER continua só parado) — entra no jogo junto com o Tchibum, em `regras_golpe.janelas`; (2) os especiais ficam no ritmo 1× (um desenho por tick). Prancha tick a tick do Tchibum ENVIADA: `art/out/arena/tchibum_prancha.png` (`art/src/personagens/tchibum_capivara.py`; `--so-confere`): preparo 10 (agacha de mergulhador, a poça abre, EMPURRA, voa de cabeça com o rastro ARCO, TCHIBUM! com as pernas para cima), nado (8 desenhos que repetem: só capacete e olhos; `_suby/_ear/_rot` em `kit_anim.corpo_kit`), estouro 4 (sobe em cima da coluna d'água de papel, a marreta para cima, dentro da caixa nos 4 ticks), volta 20 (sacode no alto, a marreta volta por cima da cabeça, pousa amassando na poça). `trilhas()` dá as 4 trilhas do jogo (tch_prep, tch_sub, tch_est, tch_volta). Tempos, dano, caixa e números iguais. ESPERANDO O SIM. Depois: trocar as 4 trilhas em `golpes_arena.kit_poses` por `tchibum_capivara.trilhas()`, cortar o corpo na água no jogo (preparo 8–9, estouro 0), efeitos em papel (poça, coroa, coluna, esteira) em `efeitos.gd`, a regra da emenda, demo + vídeo com ANTES (`kit_botoes.mp4`) e câmera lenta. **O envio ao GitHub está bloqueado (403): os commits estão só no container.**

**▶▶ ONDE PARAMOS (2026-12-17, ESPECIAIS DA CAPIVARA · PRANCHA DE COREOGRAFIA): pedido do usuário (PASSAGEM §0.1). Prancha ENVIADA: `art/out/arena/especiais_prancha.png` (`art/src/personagens/especiais_capivara.py`): os 4 com corpo inteiro em 6–7 chaves cada (Tchibum: agacha de mergulhador → pula de cabeça → TCHIBUM na poça → nada escondida → ESTOURA em cima da coluna → sacode → pousa; Redemoinho: torce → pião na lâmina d'água → de costas → TUM! TUM! → PLAFT! → escorrega → tonta; Gêiser: crava e agacha (a poça ferve) → XUÁ! → sobe → encolhe → Meteoro ou cai livre; Marretão: SUPER! (área listrada) → puxa → INCHA (NÃO PARA!) → pula → KABUM! (racha, lascas) → presa, sua → pof), efeitos em papel e giz, rastro ARCO, balões; ANTES = desenho do kit. Números iguais. PROPOSTA (precisa do sim): o especial também sai do acerto de um leve (segura/volta, só no acerto), como o pesado de fechamento; o SUPER só com ela livre. Ritmo: proposto ficar 1×. ESPERANDO O SIM. Depois: Tchibum → Redemoinho → Gêiser → Marretão (prancha tick a tick → sim → jogo → vídeo). Nota: um chat paralelo tinha feito outra versão de Gancho, Rasteira e Aríete que não subiu (push 403); está só no ramo local `guarda/chat-paralelo-gancho-rasteira-ariete` desta máquina, superada pela versão deste ramo.**

**▶▶ ONDE PARAMOS (2026-12-17, AÇÃO 13 KIT + SUPER NO JOGO): Pilão APROVADO ("Aprovo, leva o kit direto para o jogo"). O kit (Tchibum, Redemoinho, Gêiser) e o SUPER (Marretão) no jogo com o desenho do vídeo do kit, sem prancha nova: `golpes_arena.py › kit_poses()` + `rig › kit` (um desenho por tick das 12 trilhas; `sub` = só a cabeça fora d'água; `gig` = marreta gigante, peça nova `marreta_cab`); `capivara_rig.gd` usa `kit[f.kit_trilha][f.kit_i]` quando há especial (`lutador.mostra` guarda os dois). Teste "Ação 13" (arena 0 falhas em 154; bateria OK). Demo `--arena-demo=kit` (os 4 acertam; P1 com barra cheia); vídeo ENVIADO `art/out/arena/kit_botoes.mp4`. Com isso TODOS os golpes da capivara estão desenhados por tick no modo partes (`--partes`; `capivara_rig.json › ligado` ainda é false). Vídeo visto; o usuário NÃO aprovou: "Precisamos redefinir também as habilidades especiais" e pediu registro + prompt para um chat novo, **mudando a arte, a animação e a coreografia dos especiais como fizemos com os golpes normais**. PRÓXIMO (chat novo): `docs/PASSAGEM_CAPIVARA.md` §0.1 (o plano) e §7 (o prompt) — prancha de coreografia dos 4 especiais → sim → um por vez (prancha de chaves → sim → jogo → vídeo). Só a capivara (suposição: ele não respondeu sobre os outros bichos). Depois, o executável com 4 capivaras.**

**▶▶ ONDE PARAMOS (2026-12-17, AÇÃO 12 PILÃO NO JOGO): Meteoro APROVADO ("Aprovo, segue para o Pilão"). Comecei uma prancha nova do Pilão e o usuário parou: ele já tinha sido desenhado no piloto (refino 4) — prancha descartada. No jogo, o desenho do piloto sem mudar: `capivara_rig.json › por_tick` + `pilao`; `golpes_arena.py rig › pilao` ganha `borra` + `gira_longe` 1 no 8 (a marreta desce pela frente; `capivara_rig.gd _pose_tick` lê `gira_longe`) e poeira dos dois lados no 16. Defeito corrigido: `golpes.gd _estica` estica o `pousa` do Pilão com o ritmo 2× (antes o pouso ia para o tick errado e a onda na tela não saía). Teste "Ação 12" em `autoteste.gd` (marreta na caixa na queda; pouso → 1º tick da onda). Demo `--arena-demo=pilao`; vídeo ENVIADO `art/out/arena/pilao_botoes.mp4`. PRÓXIMO: o sim do vídeo; depois o kit (Tchibum, Gêiser, Redemoinho) e o SUPER — já animados no vídeo `kit_capivara.mp4` (`kit_anim.py`): perguntar ao usuário se leva direto para o jogo.**

**▶▶ ONDE PARAMOS (2026-12-17, AÇÃO 11 METEORO NO JOGO): prancha aprovada ("Aprovo, leva pro jogo e grava o vídeo"). No jogo: `golpes_arena.py rig › meteoro` (20 desenhos, `borra` 5–7), `por_tick` + `meteoro`, teste da marreta na caixa (`autoteste.gd`, "Ação 11"); `capivara_rig.gd`: o rastro no ar desce abaixo dos pés. Demo `--arena-demo=meteoro` (P1 −150 pula e cai no P2 em 20: BLAM!; no vazio) — no meio da laje (nos andaimes ela pousa na tábua). Vídeo ENVIADO `art/out/arena/meteoro_botoes.mp4` (ANTES com `--partes` = 2 poses; câmera lenta ×¼). PRÓXIMO: o sim do vídeo; depois o Pilão (prancha → sim → jogo → vídeo), kit, SUPER.**

**▶▶ ONDE PARAMOS (2026-12-17, AÇÃO 11 METEORO — PRANCHA): Rasteira APROVADA; o usuário escolheu o Gancho do chat antigo ("Aprovo, fica o Gancho do chat antigo, segue para o Meteoro") — feito: só o preparo mudou em `gancho_capivara.py` (marreta atrás no chão, depois por baixo do corpo), vídeo `art/out/arena/gancho_botoes.mp4`. Prancha do Meteoro ENVIADA: `art/out/arena/meteoro_prancha.png` (`art/src/personagens/meteoro_capivara.py`, 20 desenhos, caixas conferidas). PRÓXIMO: o sim; depois no jogo como a Rasteira (`golpes_arena.py rig › meteoro` com `borra`, `por_tick` + `meteoro`, teste da marreta na caixa; ATENÇÃO: `capivara_rig.gd _cabeca` prende o rastro 10 px acima dos pés e a marreta do Meteoro passa embaixo dos pés no ar), demo no ar acertando o P2 embaixo, vídeo com botões, ANTES e câmera lenta.**

**▶▶ ONDE PARAMOS (2026-12-17, AÇÃO 9 RASTEIRA NO JOGO): o usuário disse que o chat antigo já tinha feito Gancho e Rasteira e mandou o vídeo da Rasteira aprovada (`/root/.claude/uploads/…/efab4a37-89117.mp4`, só nesta sessão). Rasteira refeita igual ao vídeo: `art/src/personagens/rasteira_capivara.py` (15 desenhos; conferência `art/out/arena/rasteira_confere.png`), `golpes_arena.py rig › rasteira` (`borra`+`cima` 3–5, `reto` 3, `fx`), `por_tick` + `rasteira`; `capivara_rig.gd`: flag `cima` = arco de giz por cima (varrida rente ao chão). Teste da marreta dentro da caixa vale para Aríete, Gancho e Rasteira. Demo `--arena-demo=rasteira` (acerta, no vazio, Rasteira → Gancho); vídeo ENVIADO `art/out/arena/rasteira_botoes.mp4` (com câmera lenta ×¼). No vídeo antigo o Gancho do chat antigo leva a marreta para trás-embaixo e sobe por baixo; o nosso arrasta na frente — perguntado ao usuário qual fica. PRÓXIMO: o sim da Rasteira e a escolha do Gancho; depois o Meteoro (prancha → sim → jogo → vídeo).**

**▶▶ ONDE PARAMOS (2026-12-17, AÇÃO 8 GANCHO NO JOGO): prancha aprovada ("Aprovo, leva pro jogo e grava o vídeo"). No jogo: `golpes_arena.py rig › gancho` (18 desenhos, `borra` 4–6, `sombra` 5–9, `fx` poeira 3 e 11), `capivara_rig.json › por_tick` + `gancho`; `capivara_rig.gd`: a sombra só aparece no chão. Teste da marreta dentro da caixa vale para Aríete e Gancho (`autoteste.gd`). Demo `--arena-demo=gancho` (acerta o P2, no vazio, no ar); vídeo ENVIADO `art/out/arena/gancho_botoes.mp4`. PRÓXIMO: o sim do vídeo; depois a prancha da Rasteira (ação 9).**

**▶▶ ONDE PARAMOS (2026-12-17, AÇÃO 8 GANCHO — PRANCHA): o Aríete foi APROVADO no vídeo ("Aprovo, segue para o Gancho"). Prancha do Gancho refeita e ENVIADA: `art/out/arena/gancho_prancha.png` (`art/src/personagens/gancho_capivara.py`: 18 desenhos; `mira_caixa` põe a cabeça da marreta dentro das caixas de hoje nos ticks 4–6; `NO_AR` 5–9 = pulinho com sombra; poeira no 3 e no pouso 11). PRÓXIMO: o sim; depois no jogo como o Aríete (`golpes_arena.py rig` + `por_tick` + flags `sombra`/`fx`, demo `--arena-demo=gancho` chão e ar, vídeo com botões e ANTES, teste da marreta dentro da caixa).**

**▶▶ ONDE PARAMOS (2026-12-17, AÇÃO 10 ARÍETE NO JOGO): um chat paralelo fez Gancho e Rasteira (ações 8 e 9) e a prancha do Aríete, aprovada pelo usuário, mas NADA daquele chat chegou ao GitHub (perdido). O usuário mandou a imagem da prancha aprovada; o Aríete foi refeito por ela: `art/src/personagens/ariete_capivara.py` (21 desenhos, conferência `art/out/arena/ariete_confere.png`), `golpes_arena.py rig` (`ariete` por tick com `vento`, `sombra`, `fx`), `capivara_rig.json` (`por_tick` + `ariete`, bloco `vento`), `capivara_rig.gd` (`_desenha_vento`: meia-lua de giz + sombra; poeira dos pés quando o desenho troca, só no chão). Linha do golpe (tempos, passo, caixas) igual. Demo `--arena-demo=ariete`; vídeo ENVIADO `art/out/arena/ariete_botoes.mp4` (ANTES = 2 poses). PRÓXIMO: o sim do vídeo; depois refazer o Gancho (prancha → sim → jogo → vídeo), depois a Rasteira, Meteoro, Pilão, kit, SUPER.**

**▶▶ ONDE PARAMOS (2026-12-17, AS 7 AÇÕES DA CAPIVARA PRONTAS): o usuário aprovou a Marretada no ritmo 2× com o
alcance novo ("Isso aí, muito bom, gostei"). As 2 cenas antigas (C2) em que a Marretada errava agora começam com o
alvo mais longe (`data/arena_teste/gabarito_regras.json › x`; `autoteste.gd › _cenas`), e continuam iguais ao vídeo
(erra e é punida). Arena: 0 falhas em 147. Fatia da capivara (processo_movimento §7) COMPLETA: parado, corrida, pulo,
esquiva, 3 leves, apanhar e voar, Marretada com finta. Ainda em 2 poses (sem desenho por tick): Gancho, Rasteira,
Aríete, Meteoro, Pilão, o kit (Tchibum, Gêiser, Redemoinho) e o SUPER. PRÓXIMO: o usuário escolhe — seguir a capivara
(os golpes que faltam, um por vez, no mesmo processo) ou levar o esqueleto e as camadas para outro bicho.**

**▶▶ ONDE PARAMOS (2026-12-17, Marretada no RITMO dos leves): o usuário achou a Marretada rápida demais ("trazer
esse mesmo padrão pro ataque pesado"; prepara e libera; errou = mais vulnerável; acertou = não fica vulnerável, mas o
próximo golpe prepara de novo). Feito: `controller.json › ritmo_golpes.fora` vazio (a Marretada também 2×: preparo
32 t, acerto 68 t, erro 94 t, marreta presa ~26 t); `data/bichos/capivara.json › regras_golpe.janelas.por_botao.pesado`:
acertou, sai por esquiva ou pulo na segura e na volta (leve/pesado não encadeiam); a finta (paga metade da recarga)
só no preparo (`lutador.finta_paga`); `capivara_rig.gd` acha o desenho da finta pelo ritmo. Testes da ação 7 em
`autoteste.gd › _pacote`. Demo `--arena-demo=marretada` com os tempos 2×. Vídeo ENVIADO:
`art/out/arena/marretada_ritmo_botoes.mp4` (ANTES = a versão 1×). Continua PENDENTE o alcance (2 cenas antigas C2
falham, ver abaixo): proposta = manter o alcance novo e afastar o alvo nessas 2 cenas de teste.**

**▶▶ ONDE PARAMOS (2026-12-17, ação 7 NO JOGO): o usuário aprovou a prancha ("Aprovo, leva pro jogo e grava o
vídeo"). No jogo: `golpes_arena.py capivara --sem-imagens` (linha da Marretada: `_marretada_nova`, caixas e passo do
desenho novo nos ticks da D6; o 1º tick do ativo também tem a caixa de onde a marreta estava no alto, para duas
Marretadas de frente chocarem, D8) e `golpes_arena.py rig` (`marretada`/`marretada_erro` por tick, `presa` 18–30,
`estrelas` 35–41, `borra` 15–17, e a tabela `finta` = 1º desenho da esquiva por tipo e tick do preparo).
`capivara_rig.gd`: sem acertar usa `marretada_erro`; `_racha_tick/_desenha_racha` (racha no chão, `capivara_rig.json
› racha`); finta: `lutador.finta_de` → `_esquiva_tick` devolve a pose misturada e a marreta vem pela frente. Demo
`--arena-demo=marretada`. Vídeo ENVIADO: `art/out/arena/marretada_botoes.mp4` (botões + ANTES). PENDENTE: a marreta
nova cai mais longe (alcance da Marretada 37–75 px → 66–116 px, igual à Emenda); 2 cenas antigas dos vídeos C2
(capivara "Festa a 3" e tatu "Esquiva em bola → Bate-estaca") falham porque lá a Marretada errava e agora acerta.
Perguntei ao usuário: manter o alcance novo (e afastar o alvo nessas 2 cenas de teste) ou voltar ao antigo.**

**▶▶ ONDE PARAMOS (2026-12-17, ação 7 PRANCHA): o usuário aprovou a ação 6 no vídeo ("Aprovo, segue para a
Marretada com finta"). Prancha da ação 7 ENVIADA: `art/out/arena/marretada_prancha.png`
(`art/src/personagens/marretada_capivara.py`): ACERTOU = família do pesado aprovado (PULA E CAI) saindo da guarda,
16 de preparo, CRÁS! no 16, 34 ticks; ERROU = a marreta CRAVA e fica PRESA nos ticks 18–30 (puxa, respira, PUXA, SAI!,
passa do ponto, tonta), 47 ticks ≤ 0,8 s; FINTA = esquiva no preparo sai a esquiva aprovada e só o 1º desenho é
mistura (u 0,55: a marreta desce pela frente, cara "meio"). Tempos, dano e regra da finta NÃO mudam (D6, fora do
ritmo 2×). ESPERANDO O SIM. Depois do sim: exportar `marretada`/`marretada_erro` por tick para o rig (pôr em
`capivara_rig.json › por_tick`, caixas da marreta nova como na Emenda via `CB.caixas`, passos ~24 px); mistura da
finta em `capivara_rig.gd` (1º tick da esquiva após `cancela_golpe`); racha/terra enquanto presa; demo + vídeo com
botões e ANTES.**

**▶▶ ONDE PARAMOS (2026-12-17, ação 6 NO JOGO): o usuário aprovou a prancha `apanha_prancha.png` ("Aprovo, leva pro
jogo e grava o vídeo"). No jogo: `apanha_capivara.py rig` → `data/arena_teste/capivara_apanha_rig.json` (as chaves +
`esc` + efeitos); `golpes.gd: tipo_apanha` guarda em `lutador.apanha` leve / rasteira (preso, ângulo ≥ 60) / voa /
amassa (ângulo < −30); `capivara_rig.gd: _apanha_comeca/_apanhando/_apanha_chave` escolhem a chave pelo estado
(congelada = IMPACTO; preso, voo, quique, pouso; tempos em `capivara_rig.json › apanhar`); `_topo` desenha estrelinhas
e o "tum" fora da tinta. Rosto novo "tonto" (`capivara_partes.py`, desenhado depois das outras peças: nada mais
mudou; o fim da Marretada errada, que era "tonto" na coreografia aprovada, agora usa ele). Voo: o desenho segue com
o controle de volta enquanto sobe/está no alto (cambalhota |vy| ≥ 320, estrela no alto), pirueta ao cair, pousa
sempre em pé. Demo `--arena-demo=apanha` com "ancoras" (P2 em x 505; os 7 golpes acertam). Vídeo ENVIADO:
`art/out/arena/apanha_botoes.mp4` (botões + ANTES). ESPERANDO O SIM; depois, ação 7: Marretada com finta.**

**▶▶ ONDE PARAMOS (2026-12-17, rastro ARCO aprovado → ação 6): o usuário escolheu o ARCO ("Gostei do arco, grava o
vídeo e segue para apanhar"). Só o arco ficou no código (`capivara_rig.gd: _desenha_rastro_golpe`, `_arco`,
`_redemoinho`; `capivara_rig.json › borrao.arco`); a faixa azul e os riscos saíram. Vídeo ENVIADO:
`art/out/arena/rastro_botoes.mp4` (botões + "ANTES (faixa azul)" no canto). AÇÃO 6, APANHAR E VOAR: prancha das
chaves ENVIADA, `art/out/arena/apanha_prancha.png` (`art/src/personagens/apanha_capivara.py`): 1 apanha de leve
(tranco, capacete pula, recua, TUM, cambaleia, sacode), 2 perde o pé (Rasteira/Roda: senta tonta, levanta na marreta),
3 voa (dobra, estica, cambalhota rápida, estrela devagar no alto, pirueta quando volta o controle, pousa de mau jeito),
4 amassa e quica (Meteoro/Pilão: panqueca, quica esticada). Só desenho: tempos e caixas não mudam. ESPERANDO O SIM.
Com o sim: exportar as poses por tick (como `esquiva_arena.py` → json), escolher a reação no rig pelo estado
(preso/semctrl/quica/pouso, ângulo do golpe e velocidade), escala do corpo (`esc`) no nó, demo `--arena-demo=apanha`
(pôr "ancoras": os golpes do P2 estão em 2×) e vídeo com botões + ANTES.**

**▶▶ ONDE PARAMOS (2026-12-17, rastro do golpe): o usuário APROVOU o corpo inteiro ("as movimentações estão muito
boas, a coreografia está muito boa, o ritmo está muito bom"), mas não gostou dos EFEITOS: "esse traço azul meio
disforme não está bonito" e "toda vez que ataca fica um quadrado azul em cima do martelo" — "ou tira ou muda, mais
cartoon". Feitas 3 propostas no jogo (`capivara_rig.json › borrao.estilo`; `capivara_rig.gd: _desenha_rastro_golpe`,
`_arco`, `_riscos_golpe`, `_redemoinho`): A "arco" (meia-lua de giz branco), B "riscos" (3 riscos de giz, os da
esquiva), C "nada" (só o balão); "faixa" = a antiga. Os novos ficam ATRÁS do corpo e do lado de fora da volta da
marreta (nunca na cara nem em cima do martelo), param antes da cabeça da marreta, só aparecem se ela andou de verdade;
no Giro viram um redemoinho oval em volta do bicho. Prancha ENVIADA: `art/out/arena/rastro_prancha.png` (quadros do
jogo, mesmo tick nas 4 linhas). No jogo está "arco" (o recomendado) até a escolha. Com a escolha: deixar só o estilo
escolhido (tirar os outros e a faixa do código), vídeo com botões + ANTES e depois a ação 6, apanhar e voar.**

**▶▶ ONDE PARAMOS (2026-12-17, corpo inteiro NO JOGO): o usuário aprovou a prancha `art/out/arena/corpo_prancha.png`
("Aprovo, leva pro jogo e grava o vídeo"). FEITO: Cutucão/Batida/Revés/Emenda da capivara em partes usam o corpo inteiro
(`corpo_capivara.py` → `golpes_arena.py capivara --sem-imagens` e `… rig`; `JOGO`, `caixas` e `passos` = dx da raiz por
tick, o golpe anda 19–22 px; `air` = altura só no desenho; `flip` −1 = de costas no giro, o rig não mistura poses na
troca de lado e a cabeça do rastro nunca passa do chão). RITMO C LIGADO: `controller.json › ritmo_golpes.por_bicho.capivara
= 2.0`, com a Marretada de fora (`fora`), porque o erro dela continua ≤ 0,8 s (D6) até a ação 7; as rotas/cenas antigas
da arena rodam em ritmo 1 (os vídeos delas foram gravados em 1×). Duas verificações novas (2× e "anda ≥ 15 px").
Demo `--arena-demo=combo` reencenada (P4 em −560; o 3º combo vira para a esquerda). Vídeos ENVIADOS:
`art/out/arena/corpo_botoes.mp4` (botões + "ANTES (só braço e marreta)") e `corpo_lento.mp4` (½, só os 3 combos).
PRÓXIMO, com o sim: ação 6, apanhar e voar (`--arena-demo=apanha` já existe; tarefa parada). Os outros bichos seguem em
ritmo 1 até passarem pelo mesmo processo.**

**▶▶ ONDE PARAMOS (2026-12-17, coreografia no jogo): o usuário aprovou a prancha `art/out/arena/combo_prancha.png` e a
regra nova ("Aprovo, leva pro jogo e grava o vídeo"). FEITO: Cutucão/Batida/Revés/Emenda da capivara em partes usam a
coreografia encadeada (`combo_capivara.py` → `golpes_arena.py capivara --sem-imagens` e `… rig`); a Emenda escolhe a
tabela pelo golpe anterior (`lutador.golpe_vem` → `emenda_<golpe>`); pesado emenda depois de qualquer leve que acertou
(`golpes.json › encadeia`); caixas de acerto novas (mesmo alcance); borrão da cabeça da marreta (`capivara_rig.gd:
_borra/_desenha_borrao`, `capivara_rig.json › borrao`) e balão com a palavra (`golpes.json › palavra`, `efeitos.gd:
balao`). Vídeo `art/out/arena/combo_botoes.mp4` (`--arena-demo=combo`: 1→P, 1→2→P, 1→2→3→P) ENVIADO; o usuário pediu
câmera lenta: `art/out/arena/combo_lento.mp4` (só os 3 combos, ¼, cortado do vídeo acima) ENVIADO. O usuário: "no vídeo original
parece que está muito acelerado, não dá para ver nada; em câmera lenta deu para ver, ficou ótimo; esse é o problema".
Feito um botão de TESTE, `--ritmo=K` (`controller.json › ritmo_golpes`, valor 1 = como está): estica a linha do tempo de
cada golpe K vezes (`golpes.gd: _estica`; passo dividido; atordoar ×K para os combos seguirem; o rig mistura as poses
desenhadas no meio, exatas no tick que bate; borrão vive ×K; a demo combo afasta os botões pelas `ancoras`). Vídeo
`art/out/arena/ritmo_comparacao.mp4`, em velocidade real: A atual 1× · B 1,5× · C 2× (botão→golpe 0,05/0,08/0,10 s;
combo 1→2→3 0,37/0,50/0,60 s) ENVIADO; esperando a escolha. Com a escolha: valor em `ritmo_golpes` (ou redesenhar os
tempos na bíblia/golpes.json, a decidir), conferir as cenas do autoteste (rodam no ritmo 1) e registrar em decisoes. Testes: arena 0 falhas em 144; bateria `--autotest` OK. Próximo (se aprovar): voltar à ação 6, apanhar
(pausada; cena `--arena-demo=apanha` pronta) e depois a ação 7, Marretada com finta (o pesado parado ainda usa as 2
poses antigas no rig).**

**▶▶ ANTES (2026-12-17, depois do vídeo dos leves): o usuário achou o combate ilegível (marreta indo e voltando, efeito
azul estranho) e pediu COREOGRAFIA encadeada; a prancha `combo_prancha.png` foi feita e aprovada (ver acima). A ação 6
(apanhar) está PAUSADA: só a cena `--arena-demo=apanha` foi salva (Cutucão→Batida→Revés, Rasteira, Gancho, Meteoro com
quique, Marretada até o andaime; `LOG_GOLPES=1` e `LOG_CADA=N` com `--arena-demo-log` imprimem acertos e posições).**

**▶▶ ONDE PARAMOS (2026-12-17): a ESQUIVA 2 "SALTO NA MARRETA" foi APROVADA (usuário: "Aprovo, grava o vídeo da
esquiva com os botões"); vídeo `art/out/arena/esquiva_botoes.mp4` (botões na tela + "ANTES (esquiva 1)" no canto) feito
e enviado. AGORA: esperando o "sim" das chaves dos 3 leves (`art/out/arena/leves_conferencia.png`, abaixo); com o "sim",
vídeo dos leves com os botões (`--arena-demo=leves`) e depois a ação 6, apanhar. (A esquiva 1 foi rejeitada depois do
vídeo: "confusa e curta, pouco animada, só botou um efeito azul".)**
- Esquiva 2: `art/src/personagens/esquiva_arena.py` → `data/arena_teste/capivara_esquiva_rig.json` (uma pose por tick;
  frente = crava a marreta à frente e passa por cima, a cabeça da marreta fica parada no chão; tras = empurra e salta de
  costas; lugar = sobe na marreta; ar_frente/ar_tras = cambalhota abraçada na marreta). No chão dura 0,27 s e anda ~4
  blocos (`data/bichos/capivara.json › corpo.esquiva_chao`; no ar fica a comum de `controller.json`; o jogo principal
  não muda). `lutador.gd`: `esq_dur`/`esq_num` (a esquiva de cada um); `golpes.gd`: protegido = primeiros
  `protecao` ticks da esquiva (só com `esq_t > 0`). `capivara_rig.gd: _esquiva_tick, _solta_fx` (poeira em
  `efeitos.gd: poeira`; riscos de velocidade atrás do corpo no `_fundo`), pose exata (sem mola) menos cabeça/orelhas/
  capacete; eco fraco (2 ecos, 30%) e corpo a 85% só enquanto protegido. Demo: `--arena-demo=esquiva`.
- Corrigido: a folha (`_grava`) girava a ponta da marreta duas vezes quando o corpo girava.
- **Próximo:** o "sim" dos 3 leves e o vídeo deles; depois ação 6 (apanhar) e ação 7 (Marretada com finta).

**Antes (2026-12-16): AÇÃO 5 "3 LEVES" NO JOGO, prancha `art/out/arena/leves_conferencia.png`, esperando o "sim".**
- 3 leves (Cutucão → Batida → Revés; no ar, a Roda): cada tick do golpe usa a pose da coreografia aprovada
  (`coreografia.py` → `python3 art/src/personagens/golpes_arena.py rig` → `data/arena_teste/capivara_golpes_rig.json`;
  só os golpes em `capivara_rig.json › por_tick`). `capivara_rig.gd`: `_pose_tick`, mola `tick`, canais novos orelha
  (`ear`), ombro (`om`), pescoço (`pe`), capacete (`hdy`), marreta encurtada (`tsx`), virada (`flip`) e centro do giro
  (`spin_c`); no tick com área de golpe (e no anterior) a marreta pula exata para a pose (fica onde a área está).
  Peças do tronco agora dobram até −40 (`capivara_partes.py: CURVAS`). Demo: `--arena-demo=leves` (combo no boneco,
  Cutucão no vazio, combo no vazio, 2 Rodas). Só o P1 grava a folha (`_grava`).

**Antes (2026-12-16, madrugada): AÇÃO 4 "ESQUIVA" 1 (aprovada nas chaves, REJEITADA depois do vídeo em 2026-12-17).**
- Esquiva (`capivara_rig.gd: _esquiva, _ecos_tick, _pinta, _desenha_eco` + `capivara_rig.json › esquiva` e poses
  `esq_*`): 3 tempos (arranca no tick do botão, desliza, freia nos 2 últimos ticks, já sem proteção). No chão: frente,
  trás, no lugar (abaixa atrás da marreta); correndo, a marreta fica no ombro (`atras_<tipo>`). No ar: pose pela direção
  (mistura cima/frente/baixo/trás). Proteção visível: corpo a 72% e ecos na cor do jogador (`adesivo.gdshader`: `eco`,
  `opac`) só enquanto protegido. Logo depois da esquiva (`depois_ticks`) não entra virada nem freada de corrida
  (corrige o boneco preso na pose "vira" depois da esquiva para trás). Demo: `--arena-demo=esquiva`.
- Erro antigo (já existia, só sem `--partes`): `lutador.gd:1030` procura o quadro 'q46' que não existe; testes passam.

**Antes (2026-12-16, madrugada): AÇÃO 3 "PULO" FEITA (aprovada depois com vídeo).**
- Pulo (`capivara_rig.gd`, ramo "no ar" + `_no_ar` + `_vy_hist` + `_decola_t`; `capivara_rig.json › salto` e poses
  decola, sobe, apice, cai, queda, chute): a pose no ar sai da velocidade vertical (`salto.chaves_ar`, misturadas);
  cabeça e marreta seguem o vy de 3 ticks antes; 3 ticks de "decola" ao sair do chão. A marreta pesada pendura embaixo
  na subida, balança para trás no alto, fica erguida atrás na queda e desce na frente no pouso (`pouso.gira_longe`).
  Pulo no ar: 2 ticks de "chute" e depois a cambalhota. Demo: `--arena-demo=pulo` (pulo alto, curto, no ar, correndo).
  Antes eram 2 poses no ar; a marreta sumia atrás da cabeça em 11 ticks (agora 2, no começo da cambalhota).
- `tools/folha_movimento.py`: barras contam os pés no ar; piscada = cara "meio"; texto do "antes" quebra a linha.

**Antes (2026-12-16, fim da noite): AÇÃO 2 "CORRIDA" FEITA (aprovada depois com vídeo dos botões).**
- Corrida (`capivara_rig.gd: _corre, _chave` + `capivara_rig.json › corrida, virada, poses freia/vira, molas
  corrida/vira/freia/marreta`): 4 chaves por passo (contato, recebe, empurra, voo; curva Catmull-Rom), cabeça 2 t e
  marreta 3 t atrasadas, mão solta em arco em volta do ombro, arranque pela aceleração (inclina e abaixa), freada
  (corpo para trás, marreta sobe), virada (vira no tick do botão, "papel girando" 0,55→0,8→0,95 de largura, ainda
  escorrega; segue em "vira" até arrancar). Marreta fora do golpe numa mola lenta (pesada) e, trocando de lado, passa
  por cima do ombro e atrás da cabeça (`gira_longe`). Demo: `--arena-demo=corrida`. Sem clipes de referência do
  usuário: estudo pelos princípios clássicos do ciclo de corrida (contato, recebe, passa, empurra).
- Botões na tela: `game/arena/botoes.gd` (F8; ligam sozinhos nas demonstrações).

**Antes (2026-12-16, noite, mais tarde): PROCESSO APROVADO ("Aprovo"); AÇÃO 1 "PARADO" FEITA.**
- Esqueleto mais rico (`art/src/personagens/capivara_partes.py`): cabeça sem capacete (uma por cara, + `meio`/`fecha`
  para piscar), capacete, 2 orelhas, tronco dobrado em 9 passos (`tronco_<i>`, −12° a +20°). `visual.py`: `chapeu_C(...,
  orelhas=False)`, `orelha_C`, `ORELHAS_C`.
- Jogo (`game/arena/capivara_rig.gd` + `data/arena_teste/capivara_rig.json › camadas`): canal `bend`; capacete e orelhas
  com mola pela aceleração da cabeça (orelha = pêndulo duro; treme sozinha); piscada; parado respira (84 t, cabeça e
  marreta atrasam 5/9 t) e passa o peso (220 t); "pé no chão manda" (o quadril desce para o pé apoiado não sair do chão).
- Conferência (passo 5): `--arena-demo=parado` + `--folha=ARQ` (partes por tick) → `tools/folha_movimento.py` →
  `art/out/arena/parado_conferencia.png` (chaves, folha de ticks, caminhos, partes que mexem por tick: 0 ticks com
  nada mexendo; antes eram 8). Vídeo: frame do vídeo = tick − 1 (`--desloca -1`).
- **Próximo:** com o "sim", vídeo do parado no jogo e ação 2 (corrida: começa, corre, freia, vira) — aí precisa dos
  clipes de referência do usuário (§9 do processo). Ainda é só com `--partes`/F7 (os quadros continuam o padrão).

**Antes (2026-12-16, noite): PROCESSO DO MOVIMENTO EM REVISÃO.** O usuário viu os quadros do vídeo da animação e disse que não houve grande melhora: pouca movimentação, pouca fluidez, controle pouco integrado, nada orgânico como Brawlhalla/SF; "antes de sair mudando tudo, entender qual é o processo". Diagnóstico tick a tick: `art/out/arena/diagnostico_movimento.png`. Proposta: `docs/revisoes/processo_movimento.md` (personagem em PARTES + "ciclo do movimento": referência do corpo → esqueleto mais rico → chaves feitas para o tempo do golpe, aprovadas em prancha → camadas automáticas → conferência automática → vídeo lado a lado com os botões na tela). Fatia: só a capivara, 7 ações. **Esperando:** "sim" ao caminho + 3 a 6 clipes de referência do usuário. Até lá não mexer no jogo nem passar para outro bicho.

**Antes (2026-12-14 a 16): executando o PLANO DE JOGABILIDADE** (`docs/revisoes/plano_jogabilidade.md`;
o prompt de execução está no §9 dele). O usuário jogou a arena e achou "bonita, mas ruim de jogar"; diagnóstico em
`docs/revisoes/relatorio_jogabilidade_arena.md`. Regra: J0, J1 e a refatoração J2 estão aprovadas; cada decisão D1–D9
é perguntada na etapa dela, uma por relatório, e só entra com "sim".
- **J0 FEITA:** autoteste da arena em 2 grupos: `paridade` (os 94 de antes, 0 falhas) e `sensacao`
  (`game/arena/sensacao.gd`, 30 metas + 12 medidas; não derruba o teste). Números "hoje" no §5 do plano.
  Só a sensação: `godot --headless --path game --fixed-fps 60 res://arena/arena.tscn -- --arena-teste --grupo=sensacao` (5 s).
  (Depois da D1 o grupo `paridade` virou parte do `regras`.)
  O lutador conta "aperto perdido" (F1 mostra "perdidos N de M" e o motivo).
- **J1 FEITA (falta a resposta da D5):** `game/arena/impacto.gd` (som do pack `ba_*` com tom por jogador, vibração,
  tremor de tela + coice no pesado, desligável em OPÇÕES › tremor); quem apanha treme ±3 px na congelada; rastro do
  golpe (`efeitos.gd`); clarão de 1 t (`bicho.gdshader`); **F6 troca a congelada** (atual 2/6 · média 4/9 · forte 5/12,
  `controller.json › hitstop.perfis`; `-- --perfil=media` liga desde o começo). A espera do botão para durante a
  congelada. Autoteste: grupo novo `regras` (14, 0 falhas), paridade 94/94. Executável mandado ao usuário.
- **J2 FEITA (falta a resposta da D1):** um só jeito de sair de um golpe: `regras_golpe.janelas` em cada bicho
  (padrao ← por_botao ← por_tipo ← golpes) e `lutador.gd: pode_cancelar(acao) / pode_agir(acao) / cancela_golpe()`;
  os `bicho_*.gd` perguntam ao lutador. Paridade 94/94, sensação idêntica à da J1, regras 17/17.
- **D1 APROVADA:** a paridade ao pixel aposentou; autoteste = grupos `regras` (111, derruba; rotas e cenas cobram
  quem acerta quem, ordem e %) e `sensacao` (medidas). `-- --arena-teste [--grupo=regras|sensacao]`.
- **Esperando o usuário:** D5 (perfil de congelada no F6; ele está jogando o executável da J1). Com o "sim": uma
  linha em `docs/decisoes.md` e o perfil em `hitstop.perfil`.
- **J3, itens sem regra FEITOS:** "recarregando" não gasta o aperto (`lutador.recarregando()`), analógico só até
  45° da vertical (`arena.eixo_y`), toque curto no `PlayerInput` (`_toque`), `controller.json → entrada`. O F1/a
  sensação dizem por que cada aperto se perdeu (ocupado · recarga · regra). Regras 116/116.
- **D3 APROVADA e feita:** SUPER com folga de 4 t em qualquer ordem (`lutador._super_folga`, `entrada.super_folga`).
- **D4 APROVADA e feita** (`entrada.vira_no_aperto`; golpe de corrida só para a frente). **J3 completa.** Regras 122.
- **O usuário rejogou a J1 e achou "injogável"** (animação dura e rápida, sem pulo duplo próprio, dash duro, combo
  no ar só acertando). Pedidos anotados no plano, §4 "Pedidos do usuário depois de jogar", cada um na sua etapa; o
  que é novo na J9 é PROPOSTA e espera o "sim" dele lá. Ele disse para seguir o plano.
- **2026-12-16: PACOTE DE COMBATE FEITO** (usuário: "Sim, pode fazer as duas coisas juntas"): D2, D5, D6, D7, D8, D9
  e os itens da J5 de uma vez (resumo no plano §5, "Pacote de combate"; uma linha em `docs/decisoes.md`). Regras
  144/144, sensação 27 de 30. Em seguida, no mesmo pedido: animação simples (corrida mais lenta, poses seguradas,
  giro no pulo duplo) e o **teste da capivara em partes** (cut-out, animada por código) com vídeo lado a lado.
- **2026-12-16: animação simples + TESTE DA CAPIVARA EM PARTES FEITOS.** Animação simples (`controller.json →
  animacao`): passo 2× mais longo, golpe/esquiva "em 2s", pouso visível, cambalhota no pulo no ar. Teste em partes:
  **F7 na arena** (ou `-- --partes`) troca a capivara de quadros pela capivara montada em peças
  (`game/arena/capivara_rig.gd`; peças de `art/src/personagens/capivara_partes.py` → `game/assets/arena/bichos/
  capivara_partes/`; poses e molas em `data/arena_teste/capivara_rig.json`; borda de adesivo em `adesivo.gdshader`).
  Só o desenho: caixas e tempos iguais. Demo de câmera presa: `--arena-demo=anim [--partes]`. Vídeo de 3 lados
  (antes · hoje · em partes) mandado ao usuário. **Esperando:** ele jogar e dizer se a capivara em partes é o
  caminho (se sim: golpes com poses próprias, os outros bichos em partes, e o J9 vira isso).
- (Linha antiga "Perguntado ao usuário: D2" removida em 2026-12-16: a D2 foi feita no pacote de combate.) Faltam do plano J8, J9 e J10; a J9 agora segue `processo_movimento.md`.

**⚠ LEIA PRIMEIRO (2026-12-14): um CHAT PARALELO trabalhou aqui** (vídeo do tamanduá e arena de teste, etapas 1 e 2) e guardou outros trabalhos do usuário. Tudo está em `docs/RETOMADA_2026-12-14_chat_paralelo.md`: o que foi feito, o que não refazer, pendências e perguntas. O repositório `joao992001/bota-abaixo` não existe mais.

**NOVO (2026-12-14): ARENA DE TESTE no jogo.** O usuário pediu os 4 bichos NO JOGO, num modo de teste isolado, feito do zero (mapa puro de 3 níveis, sem destruição/spells/engenhoca), para lapidar o combate. Plano e etapas: `docs/revisoes/arena_teste_combate.md`. Etapa 1 (prancha do mapa `art/out/cenarios/arena_teste_prancha.png`): "Queria mais espaço" → proposta 2, mapa maior (laje 26, andaimes 5, viga 8; câmera ~0,91), APROVADA ("Sim aprovo prossiga"). **Etapa 3 FEITA (2026-12-14):** mapa desenhado no jogo + os 4 bichos com os quadros dos vídeos (parado, corre, ar, pouso, esquivas; cor do jogador por shader), vídeo do jogo `art/out/arena/arena_etapa3.mp4`, detalhes no plano §Etapas 3. Aguarda o usuário ver o vídeo/jogar; **próxima: etapa 4 (golpes na arena)**; etapa 2 (esqueleto jogável em `game/arena/`, menu → ARENA DE TESTE) FEITA: 4 bichos andando, pulando, esquivando, andaime/viga atravessáveis, nocaute, HUD do jogo adaptado (especiais ▼►▲ + barrinha do SUPER). Autoteste 0 falhas. Próxima: etapa 4 (golpes: leve, pesado e aéreos de cada bicho, % e lançamento; gabarito = vídeos aprovados). O "Nada no jogo" abaixo vale para o jogo antigo.

**Frente atual: COMBATE e ANIMAÇÃO dos bichos, só em VÍDEO** (capivara pronta; ariranha em design). O manual único dessa frente é
`docs/manuais/combate_animacao.md`. Ele traz as regras do usuário, o checklist de entrega, o mapa de arquivos, os
comandos, como conferir e as armadilhas. Leia-o inteiro antes de mexer.
- **Nada no jogo:** o usuário reforçou em 2026-12-14 ("ainda não acho que devemos colocar no jogo").
- **Aprovado:**
  - C1, bíblia de combate;
  - C2, `data/golpes.json` + coreografia;
  - design C da capivara;
  - piloto das 7 cenas, um desenho por tick;
  - kit da capivara: definição e vídeo `art/out/personagens/kit_capivara.mp4` ("FICOU MUITO BOM").
- **Kit da capivara:** ▼ Tchibum · ► Redemoinho · ▲ Gêiser · ★ Marretão (SUPER).
  - Definição: `docs/revisoes/especial_capivara.md`.
  - Gerador: `art/src/personagens/kit_anim.py`.
  - Formato do kit para todos os bichos: `docs/manuais/personagem.md` §5.
- **Elenco (proposta):** capivara equilibrada (a régua) · ariranha rápida · tamanduá de longo alcance · tatu-bola
  pesado. Mesmos botões, mesma caixa de corpo, 15 pontos em 5 atributos. Doc `docs/revisoes/elenco_bichos.md`; prancha
  `art/out/personagens/elenco_bichos.png` (`elenco.py`).
- **AGORA (2026-12-14): o usuário aprova UM bicho por vez, começando pela ARIRANHA.**
  - Passo 1: a prancha de design no estilo C (`design_ariranha.md`, `ariranha_prancha.png`).
  - **Regra nova do usuário:** todo bicho é um trabalhador DA OBRA ("Todos os modelos básicos dos personagens eles têm
    que ter esse contexto visual"). Manual §1, regra 10.
  - **Roupa escolhida: montadora de andaime** (opções em `docs/revisoes/roupas_ariranha.md`, prancha
    `ariranha_roupas.png`, gerador `ariranha.py roupas`).
  - **Prancha de design APROVADA** (`ariranha_prancha.png`, com as 2 chaves). Só o nome continua em aberto.
  - **Definição dos golpes:** 8 da matriz + kit ▼ Berro · ► Zigue-zague · ▲ Cambalhota dupla · ★ O Bando.
    - Doc: `docs/revisoes/golpes_ariranha.md`.
    - Prancha: `art/out/personagens/golpes_ariranha.png`, gerada com
      `SVG_TIMEOUT=240000 python3 art/src/personagens/golpes_ariranha.py`.
    - O usuário pediu um vídeo no lugar da prancha: "É melhor um vídeo demonstrativo dele usando as habilidades."
  - **VÍDEO DEMONSTRATIVO APROVADO** ("Eu gostei bastante. Acho que a gente já pode prosseguir pro próximo"):
    `art/out/personagens/ariranha_demo.mp4`, 8 cenas contra capivaras, em tempo real e em câmera lenta.
    - Gerador: `python3 art/src/personagens/ariranha_anim.py` (`log` · `garantias` · `N` · `N t1,t2`).
    - Doc: `golpes_ariranha.md` §5. As 4 rotas garantidas dão 0 falhas.
    - Os tempos são os da definição. O vídeo acrescentou passos à frente, o avanço do Prego e da Cambalhota, e o
      lançamento dos dois lados.
  - **Na fila da ariranha (sem pressa):** fichas dos golpes dela → números (`data/bichos/ariranha.json`).
- **AGORA: o 3º bicho, o TATU-BOLA (o pesado, com britadeira).** Ordem do `elenco_bichos.md` §5: ariranha → tatu →
  tamanduá. Gerador `art/src/personagens/tatu.py`, doc `docs/revisoes/design_tatu.md`.
  - **O usuário reprovou o CORPO (não a roupa)**: "o visual dele tá tipo meio bugado… não tá muito coerente com o que a
    gente tá apresentando dos outros personagens".
  - **Corpo v2 APROVADO** ("Ficou bom, pode seguir com as roupas"): `tatu_corpo.png` (`python3 tatu.py corpo`),
    `design_tatu.md` §0.
  - Roupas mais detalhadas a pedido dele; **roupa escolhida: B · TUNELEIRO** ("B"). O tuneleiro não usa colete.
  - **Prancha de design APROVADA** com a esquiva "vira bola e rola" ("Aprovo, pode seguir com os golpes"):
    `tatu_prancha.png` (`python3 tatu.py prancha`; `design_tatu.md` §3a).
  - **Definição dos golpes APROVADA** ("Aprovo"): `docs/revisoes/golpes_tatu.md` + prancha
    `art/out/personagens/golpes_tatu.png` (`SVG_TIMEOUT=240000 python3 art/src/personagens/golpes_tatu.py`).
    Estocada → Tranco · Fura-teto · Tremor · Trombada · Rodada · Galochada · Britadeira tripla (+ Arrombo) ·
    Bate-estaca; kit ▼ Bola de canhão · ► Boliche · ▲ Britadeira-foguete · ★ Terremoto. Armadura contra leves.
  - **VÍDEO DEMONSTRATIVO APROVADO** ("Aprovo", com o Terremoto a cada 20 t): `art/out/personagens/tatu_demo.mp4`, 10 cenas contra
    capivaras (tempo real + câmera lenta ¼). Gerador `python3 art/src/personagens/tatu_anim.py` (`log` · `garantias` ·
    `N` · `N t1,t2`), subclasse da `CenaKit` como o da ariranha. As 3 rotas garantidas dão 0 falhas. O que o vídeo
    mudou nos números: `golpes_tatu.md` §5 (Terremoto com ondas a cada 20 t, não 12).
  - **FICHAS APROVADAS** ("Sim e sigamos para o próximo"): `art/out/personagens/fichas_tatu/1_sequencia … 5_kit.png`
    (16 blocos, um desenho por tick, caixas, rival encostado, armadura e painel com a ponta da britadeira).
    Gerador `python3 art/src/personagens/fichas_tatu.py [1-5]` (`tabela` = só os tempos). Ele grava cada tick da
    própria `CenaTatu` (os números são os do vídeo), desenha cada tatu com cairosvg e monta a página com PIL. Uma página
    em SVG inteiro passava de 100 MB e derrubava o Chromium. Doc: `golpes_tatu.md` §6.
  - **Números: `data/bichos/tatu.json`** (corpo, 10 golpes, kit), tirados dos dicionários do `tatu_anim.py` = vídeo
    e fichas. Nada no jogo; o jogo só lê quando o usuário liberar. **O tatu está pronto em vídeo.**
- **AGORA: o 4º bicho, o TAMANDUÁ-BANDEIRA (longo alcance, picareta de cabo comprido).**
  - 3 roupas DA OBRA (`tamandua_roupas.png`, `python3 art/src/personagens/tamandua.py roupas`). **O usuário escolheu
    a C · TOPÓGRAFO** ("C"). Corpo: focinho em tubo, faixa preta no ombro, braço claro com pulseira e 2 garras,
    rabo-bandeira, língua comprida no grito.
  - **Prancha de design e esquiva "se cobre com o rabo" APROVADAS** ("Aprovo, pode seguir com os golpes"):
    `tamandua_prancha.png` (`… tamandua.py prancha`), `design_tamandua.md` §3.
  - **Definição dos golpes APROVADA, com o cabo 52** ("Prossiga"): `docs/revisoes/golpes_tamandua.md` + prancha
    `art/out/personagens/golpes_tamandua.png` (`SVG_TIMEOUT=300000 python3 art/src/personagens/golpes_tamandua.py`).
    Fisgada → Varrida · Arco alto · Varre-pé · Investida · Moinho · Bicada · Picaretada (+ Fincada) · Âncora; kit
    ▼ Formigueiro · ► Linguada · ▲ Fisga e sobe · ★ Abraço. Alcance 66–190 px; colado, perde.
  - **VÍDEO DEMONSTRATIVO ENTREGUE, esperando aprovação:** `art/out/personagens/tamandua_demo.mp4`, 11 cenas contra
    capivaras.
    - Gerador `python3 art/src/personagens/tamandua_anim.py` (`log` · `garantias` · `alcance` · `N` · `N t1,t2`).
    - As 4 rotas garantidas dão 0 falhas. Tempos, dano e ângulos são os da definição; o vídeo só acrescentou passos à
      frente e caixas pela picareta (`golpes_tamandua.md` §5).
    - **Pergunta pendente:** a Picaretada pega até ~146 px, não até 190 (3 blocos). As opções A/B estão no §5;
      recomendei A.
  - Vídeo aprovado → fichas (modelo `fichas_tatu.py`) → números `data/bichos/tamandua.json`.
  - Ainda em aberto: colete da ariranha (faixa para o arnês?) e os nomes da ariranha e do tatu.
- **Também na fila:** fichas dos 4 golpes do kit (o usuário aprovou em 2026-12-14). Seguem o modelo das fichas do
  `coreografia.py`: um desenho por tick, linha do tempo e hitbox. Os números vêm de `ESP`/`GOLPE` do `kit_anim.py`
  (iguais ao `especial_capivara.md` §2). Entregue a prancha seguindo o checklist do manual, §2.
- **Depois, sem pressa e sempre perguntando:**
  - números do kit para o `golpes.json` + garantias;
  - kit dos outros bichos (ideias: tatu, ariranha, tamanduá, lobo-guará);
  - engenhoca (em espera);
  - só no fim, o jogo.
- **Decisões que esperam o usuário:**
  - **o colete (pergunte junto com a roupa do tatu).** O usuário não quer um bicho com "literalmente o mesmo visual"
    do outro, e citou o colete da capivara. Mesmo assim, a ariranha ficou com o colete de 2 faixas igual ao da capivara,
    e o demolidor do tatu também tem colete listrado. Mostre isso e pergunte se ele quer trocar o colete por outra peça
    refletiva própria de cada bicho (faixa no cinto, no capacete, na calça ou no suspensório). Não mude nada sem a
    resposta dele;
  - o nome da ariranha. Histórico completo em `docs/decisoes.md`.

## Histórico do "Retomar aqui" (o mais novo em cima; o resumo atual é o de cima)
**ÚLTIMO (2026-12-14): retomada do chat paralelo** — `docs/RETOMADA_2026-12-14_chat_paralelo.md`; guia `docs/guia_referencia_visual.md`; jogo de cartas em `outros_projetos/` (não é o Bota-Abaixo).

**Antes (2026-12-14): ARENA DE TESTE etapa 2 feita** (esqueleto jogável, autoteste 0 falhas). **Antes: ARENA DE TESTE começou** — prancha do mapa "Laje de teste" (3 níveis) e plano em `arena_teste_combate.md`.

**ÚLTIMO (2026-12-14): golpes do tamanduá APROVADOS ("Prossiga")**, com o cabo 52; prancha de design refeita com o cabo novo. Começa o vídeo.

**Antes (2026-12-14): golpes do tamanduá definidos (proposta)** depois de o usuário aprovar a prancha e a esquiva. `golpes_tamandua.md` + `golpes_tamandua.png`. Nada no jogo.

**Antes (2026-12-14): tamanduá topógrafo ("C")**, prancha de design entregue (`tamandua_prancha.png`).

**Antes (2026-12-14): tamanduá, 3 roupas da obra** (`tamandua_roupas.png`).

**Antes (2026-12-14): fichas do tatu APROVADAS e números em `data/bichos/tatu.json`**; começa o tamanduá.

**Antes (2026-12-14): fichas dos golpes do tatu** depois de o usuário aprovar o vídeo `tatu_demo.mp4` ("Aprovo"). `fichas_tatu.py` → 5 páginas. Nada no jogo.

**Antes (2026-12-14): vídeo demonstrativo da ariranha** ("É melhor um vídeo demonstrativo dele usando as habilidades"). `ariranha_anim.py` → `ariranha_demo.mp4`, 8 cenas; garantias com 0 falhas. Nada no jogo.

**Antes (2026-12-14): golpes da ariranha definidos (proposta)** depois de o usuário aprovar a prancha de design ("aprovo, pode começar a definir os golpes da ariranha"). `golpes_ariranha.md` + `golpes_ariranha.png`. Nada no jogo.

**Antes (2026-12-14): o usuário escolheu a MONTADORA DE ANDAIME** ("fica com a montadora de andaime"). Prancha de design refeita com ela; espera aprovação.

**Antes (2026-12-14): 3 roupas DA OBRA para a ariranha** (`roupas_ariranha.md`, `ariranha_roupas.png`). Uma prancha anterior, de outra conversa, tinha roupas fora da obra (mecânica, mergulhadora, corredora) e nunca foi enviada ao GitHub. O usuário pediu contexto de obra em todos os bichos.

**Antes (2026-12-14): proposta do ELENCO de 4 bichos entregue** (`elenco_bichos.md`, `elenco_bichos.png`). O usuário respondeu: aprovar um por vez, começando pela ariranha.

**Antes (2026-12-14): os 4 golpes do kit animados tick a tick no vídeo** ("Perfeito podemos animar"). Vídeo `art/out/personagens/kit_capivara.mp4` (4 cenas: tempo real → lenta ¼ → tempo real); gerador `art/src/personagens/kit_anim.py` (estende a cena do animatic e o desenho do piloto sem mexer neles; `log` = só simula; `N t1,t2` = quadros soltos em `art/out/personagens/kit/`; cenas em paralelo no máximo 2, depois `ffmpeg concat`). Números em `ESP`/`GOLPE` dentro dele, iguais ao `especial_capivara.md` §2. Nada no jogo nem em `golpes.json`. **O usuário aprovou o vídeo ("FICOU MUITO BOM").** Formato do kit registrado em `docs/manuais/personagem.md` §5. **Próximo:** fichas dos 4 golpes; depois `golpes.json` + garantias (o jogo continua sem combate novo até o usuário liberar).

**Antes (2026-12-14): o usuário definiu o formato do kit.** Botão ESPECIAL + direção = golpes próprios do bicho; barrinha cheia (leve+pesado juntos) = SUPER; engenhoca EM ESPERA. Capivara: ▼ TCHIBUM (mergulho), ► REDEMOINHO (gira deslizando na água; também sem direção), ▲ GÊISER (jato que a leva para cima), ★ MARRETÃO (SUPER). Ofurô saiu. Definição com tempos, dano e recarga: `docs/revisoes/especial_capivara.md`; prancha `art/out/personagens/kit_capivara.png` (`art/src/personagens/especial.py`; `propostas` = prancha antiga). Nada no jogo nem em `golpes.json`.

**Antes (2026-12-14): DESIGN C "adesivo" aprovado e aplicado no piloto.**
**Design C (2026-12-14): o usuário escolheu o design C ("com certeza o C, amei").** É o desenho oficial da capivara: recorte de adesivo (borda creme), olhão, capacete com orelhas para fora, luva/bota, marretão de listras na cor do jogador; acerto = balão de quadrinho com a palavra do golpe; quem apanha = tinta 3 t e depois desbotado; choque = balão CLANG!. Código: `art/src/personagens/visual.py` (ganchos `capivara.ESTILO`; `PILOTO_LOOK` padrão C, `atual` = antes). Prancha oficial `art/out/personagens/capivara_prancha.png`; 7 cenas antes × depois `art/out/personagens/design_c_7cenas_antes_depois.mp4`; doc `docs/revisoes/design_capivara.md`. Dados de golpe NÃO mudaram (a marreta C cabe na caixa). **Próximo:** o usuário julga as 7 cenas em C; ajustar o que apontar. Ainda sem C: onda do Pilão (não aparece nas cenas). Renders em paralelo: `SVG_JOBS=<arquivo>` (no máximo 2 cenas por vez: 4 estoura a memória).

**AGORA (2026-12-14, mudou): nada de combate no jogo por enquanto.** O usuário quer refinar o combate e as ANIMAÇÕES
no vídeo, com a capivara desenhada, antes de qualquer coisa no jogo. Em andamento: **piloto da sequência** (Cutucão →
Batida → Revés) com a capivara aprovada → `art/src/personagens/piloto.py`. O Laboratório voltou a abrir com o combate
antigo; a C3 abaixo fica guardada (linha COMBATE do painel liga). **Piloto ENTREGUE (proposta):**
`docs/revisoes/piloto_animacao.md` + `art/out/personagens/piloto_sequencia.mp4` (gerador `piloto.py`, ~2 min).
**Refino 1 feito** (usuário aprovou a direção): sobreposição (caixa de empurrão + passo para a 88 px + pose de
"apanhando" no tick do acerto) e traço (só a fase ativa, aparece no impacto, "swoosh"). Detalhes no `piloto_animacao.md`.
**Refino 2 feito** (usuário: "os bonecos parecem muito duros"): tronco dobra na cintura (`curva`) + camada de
atuação `art/src/personagens/atuacao.py` (pés plantados com passo, molas, exagero por golpe, tremor, respiração),
só no corpo, combos intactos. Comparação: `art/out/personagens/piloto_antes_depois.mp4`.
**Veredito do usuário (2026-12-14): "já melhorou, mas ainda tem muito a andar"** — ainda duro; quer mais
articulação, ação fluida e natural, mais quadros de animação. Pediu troca de chat (prompt de passagem no chat).
**Refino 3 ENTREGUE (proposta, ramo `claude/brave-planck-brqeyk`):** um desenho por tick nos 3 golpes (listas `CU`, `BA`,
`RV` em `coreografia.py`), antecipação e arcos, quadril → peito → cabeça em sequência, quadro esticado no acerto,
congelada viva, `ombro`/`pescoco`/mão solta no `capivara.py`, Revés com giro de verdade (`flip`). Tempos e marreta dos
ticks ativos iguais (garantias + `--so=combate2` OK). Doc: seção "Refino 3" do `piloto_animacao.md`; diagnóstico
antes/depois em `docs/revisoes/piloto_animacao/`; vídeo `piloto_antes_depois.mp4` (refino 2 em cima, 3 embaixo).
Usuário (2026-12-14): "pode seguir, gire sem ficar estreita" → **giro sem estreitar FEITO**: corpo sempre largo, vira
de costas de uma vez, a marreta em perspectiva mostra a volta (`tool_sx`), pés dão passos girando. Comparação
(giro de papel × giro novo): `piloto_antes_depois.mp4`.
Usuário: "pode seguir para os outros golpes" → **refino 4 ENTREGUE (proposta):** os outros 8 golpes e o erro da
Marretada também desenhados tick a tick (`NOVAS`, `PESADOS`, `ERRO_NOVO` em `coreografia.py`; a marreta dos ticks de
acerto e a presa no chão vêm sempre da C2). `piloto.py` faz qualquer cena (`PILOTO_CENA=1..7`). Comparação das cenas
2–7 (antes em cima, depois embaixo, 72 s): `art/out/personagens/piloto_7cenas_antes_depois.mp4`. Câmera do piloto agora
sobe junto quando todos voam (antes eles viravam pontinhos no ar). Doc: seção "Refino 4".
**Próximo:** o usuário julga o refino 4; ajustar o que apontar nas cenas; só depois levar para o jogo.
Regra: não mexer em tempos nem na marreta dos ticks ativos sem rodar `animatic.py garantias` + `--so=combate2`.
Na lista do Claude: estrela do Revés baixa, cenário simples, som. Depois: os outros golpes e as 7 cenas. Ao pôr no jogo: o `robot.gd` ainda não tem a caixa de empurrão, e o visual da Godot precisa da atuação e da dobra.

**C3 (guardada):** C2 aprovada → combate novo no jogo, em greybox, só no
Laboratório: `docs/revisoes/combate_c3.md` (como jogar, o que foi feito, limites) + vídeo `art/out/personagens/combate_c3.mp4`.
- Regras: `player/robot.gd` (estado `golpe`/`gt`, funções `_g_*`) + `modes/combate.gd` (acertos no fim do tick).
- Dados: `data/golpes.json` + `data/golpes_quadros.json` (← `coreografia.py dados`).
- Boneco: `player/boneco.gd`.
- Testes: `--so=combate2` (4 rotas em todas as distâncias e %).

**Próximo:** calibrar o que o usuário apontar. A regra é mudar o NÚMERO em `golpes.json` e rodar de novo
`animatic.py garantias` + `--so=combate2`. Com a sensação aprovada → **C4** (capivara desenhada, 1 desenho por tick) e
depois ligar o combate novo nas partidas.
Método obrigatório: `docs/COMO_TRABALHAR.md` §2a. Histórico abaixo.

**PRIORIDADE NOVA: personagem e animação.** O usuário voltou da pausa incomodado com a movimentação dos bonecos e quer
algo o mais perto possível do Ultimate Chicken Horse. Diagnóstico + estratégia (PROPOSTA): `docs/revisoes/estrategia_personagem_animacao.md` (prancha `docs/revisoes/estrategia_personagem/1_diagnostico.png`).
Resumo: o problema é a construção do boneco e o método (13 poses misturadas por código), não o tema nem o estilo; o UCH
é desenhado quadro a quadro. Recomendado: boneco de curvas desenhado por código e gerado quadro a quadro (caminho D).
**Decidido (2026-12-13):** um personagem perfeito antes dos outros → **capivara** (bichos). **E1 ENTREGUE:** prancha
`art/out/personagens/capivara_prancha.png` + prévia `capivara_previa.mp4` + **vídeo dos 9 movimentos
`capivara_movimentos.mp4`** (geradores `art/src/personagens/capivara.py`
e `anima.py`; §9 do arquivo da estratégia). **APROVADA pelo usuário** (direção certa) → fase de REFINO até ficar
perfeita; refino 1 feito (arte + movimento, `capivara_refino_arte.png`). Próximo: o que o usuário apontar no refino 1;
nome a decidir. **COMBATE (2026-12-13, prioridade):** o usuário quer luta fluida tipo Brawlhalla/Stick Fight e pediu
para PARAR de só desenhar e ter um protocolo → `docs/revisoes/protocolo_combate.md` (PROPOSTA: sistema em ticks de 60 →
coreografia com fichas + vídeo de bonecos-palito → teste no jogo/Laboratório → desenho final). **Vídeos de referência
(Stick Fight + Brawlhalla) analisados quadro a quadro** → `docs/revisoes/analise_referencias_combate.md` + pranchas
`docs/revisoes/analise_referencias/` (números em ticks e 10 regras para a bíblia C1). **Decidido 2026-12-13: matriz estilo
Brawlhalla + choque de marretas.** **C1 ENTREGUE (proposta):** `docs/revisoes/biblia_combate.md` + prancha
`docs/revisoes/biblia_combate/1_matriz_e_tempos.png` (8 golpes da fase 1 em ticks, encadeamento pela "segura", Emenda
leve→pesado, proteções de saída, choque, reações, efeitos). C1 APROVADA. **C2 ENTREGUE (proposta):**
`docs/revisoes/coreografia_c2.md`, com 3 peças:
- `data/golpes.json` (fonte única dos números);
- fichas `art/out/personagens/coreografia/*.png` (gerador `coreografia.py`);
- animatic `art/out/personagens/animatic_combate.mp4` (gerador `animatic.py`).

O animatic SIMULA as 7 cenas tick a tick. A simulação corrigiu Rasteira, Roda, passo dos encadeados e arremesso por
ângulo. `animatic.py garantias` prova as 4 rotas garantidas.

**Próximo: o usuário aprovar/ajustar a C2 → C3** (implementar no jogo em greybox no Laboratório, `robot.gd` lendo
`golpes.json`). Estudo de golpes (rascunho) em `art/src/personagens/combate.py`. **Depois: E2** = a capivara DENTRO do jogo (sprite sheets + visual novo com a
mesma interface do `robot_visual.gd`, chave no Laboratório antigo × novo), animações base, vídeo para ele jogar.
Os 7 pontos da interface abaixo ficam EM ESPERA até a E2.

### Antes da pausa (2026-11-26, fim da sessão 1 da conta A)
**Comece por `docs/COMO_TRABALHAR.md`** (como conversar, ordem de trabalho, testes, entregas, passagem de bastão).

**Onde paramos:** reformulação do Derruba v2 IMPLEMENTADA (D1–D5, Fachada, eventos nas 3 cenas, perfil, gangorra,
Projetos) e a **interface nova "Canteiro vivo" (A21) no jogo** — abertura (robô sorteado marreta, letras caem), menu
com placas em coluna, mapas no tapume, **ajustes em 5 etapas obrigatórias** (1 Engenhocas → 2 Eventos → 3 Vidas →
4 Jogadores → 5 Detonar; `game/ui/selecao.gd`, kit `game/ui/obra.gd`). Spells = "Engenhocas" (A20). Último `.exe`
entregue com isso. Bateria: 443 ok (1 falha da abertura corrigida depois, teste `--so=controles` ok).

**PRÓXIMO PASSO (o usuário acabou de avaliar — fazer nesta ordem):** `docs/avaliacoes/2026-11-26_interface/AVALIACAO.md`
(7 pontos, prints na mesma pasta):
1. Menu: logo por cima da placa JOGAR (e cabo cruzando o logo) → separar.
2. Modos: tirar Batata/Rei/Fuga, só DERRUBA, no visual novo (ou pular a tela de modos — perguntar).
3. Mapas: fazer IGUAL à prancha aprovada `6_referencia_mapas_preferida.png` (Sorteio, Canteiro com capacetes das
   cenas, 2 cartazes bloqueados de exemplo com lona/cadeado, régua dos Projetos).
4. Fim da partida: REMOVER a tela antiga de placar ("P1 1 de 5 estrelas") que ainda aparece antes dos resultados.
5. Recompensas em TELAS PRÓPRIAS animadas antes dos resultados: Gangorra (grande, prêmios nas pontas, agulha vai e
   volta e termina num lado) e Projetos de Demolição (repensar a evolução; conferir a lógica +1/+2 vs quadrados).
   → fazer PRANCHA primeiro.
6. Resultados: estatísticas por jogador + CRONÔMETRO para escolher a opção. Tirar o círculo com estrela (feio).
7. Pausa: visual novo; propor (A/B) se ganha Configurar mapa / Selecionar mapa.
Pendentes antigos: limiares 30%/70% (usuário quer testar antes), números PROVISÓRIOS (P1, P3, P4/P6).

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
