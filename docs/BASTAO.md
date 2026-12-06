# BASTÃO — quem está fazendo o quê AGORA (todo chat lê isto antes de qualquer coisa)

Vários chats (contas/sessões) trabalham na MESMA branch (`claude/practical-maxwell-hldv9n`). O contêiner de cada chat
some quando ele para (limite de uso, reinício, conversa encerrada): **o que não está commitado e enviado se perde.**
Este quadro é o que permite outro chat continuar EXATAMENTE de onde o anterior parou. Regras em `docs/COMO_TRABALHAR.md` §6.

## Regras rápidas
1. **Ao começar:** `git pull --rebase origin claude/practical-maxwell-hldv9n` → leia este quadro → leia o bloco da tarefa.
2. **Pegar tarefa:** crie/atualize o seu bloco em EM ANDAMENTO (tarefa, arquivos reservados, passos, próximo passo) e
   faça commit+push **antes** de mexer no resto ("bastão: pega <tarefa>").
3. **Arquivos reservados** por outro bloco EM ANDAMENTO: não mexa sem o usuário mandar (evita conflito entre chats).
4. **Passos pequenos (≤ ~20 min).** Terminou um passo → marque `[x]` com o commit, reescreva **Próximo passo exato**,
   commit+push **junto com o trabalho**. Nunca termine um turno com trabalho só no contêiner.
5. **Continuar o de outro chat:** se o usuário pedir ("continue de onde o outro parou") ou o bloco estiver parado e o
   usuário falar da mesma tarefa, assuma: troque "Quem" e "Desde", siga do **Próximo passo exato**. O que não tinha
   commit está perdido — refaça a partir do último `[x]`.
6. **Esperando o usuário:** mova o bloco para AGUARDANDO USUÁRIO com a pergunta exata (e o que foi enviado a ele).
7. **Terminou:** 1 linha em CONCLUÍDO (o resto vai para o "Retomar aqui" do `docs/ESTADO.md`) e apague o bloco.

## Modelo de bloco (copie)
```
### <tarefa curta>
- Quem: <chat/conta ou id da sessão> · Desde: <data hora> · Última atualização: <data hora>
- Pedido do usuário: "<frase dele>"
- Arquivos reservados: <pastas/arquivos que só este chat mexe>
- Passos:
  - [x] 1. ... (commit abc1234)
  - [ ] 2. ...
- **Próximo passo exato:** <o que fazer, com arquivo e comando>
- Decisões pendentes do usuário: <ou "nenhuma">
```

## EM ANDAMENTO

### LAB02.04 · redesenho anatômico das pernas do MA02 — branch EXPERIMENTAL `claude/dv08-marretao-ma02`
- Quem: sessão 017desNJLabnbh98EwrZ9vQj · Desde: 2026-12-06
- Pedido: pernas finas/esticadas/projetadas → tubo robusto e compacto como a referência 83296.png (arco "( )", gomos largos,
  encaixe no quadril e na bota, perna de trás sustentando, sem ficar horizontal). Só pernas; animações aprovadas intactas.
  1 vídeo anterior × novo (perto e 1×).
- Arquivos reservados: `game/player/rig/rig_ma02.gd`, `art/src/ma02/monta_ma02.py`, `data/rigs/marretao_ma02.json`, `game/tests/lab01.gd`.
- Passos: [ ] 1 gravar "anterior" [ ] 2 perna nova (espessura, gomos, comprimento, arco, encaixes, pelve mínima) [ ] 3 vídeo
- **Próximo passo exato:** passo 1 (anterior perto já existe no scratchpad `depois/`; falta escala real).

## AGUARDANDO USUÁRIO
- **LAB02.03 · pernas do MA02 corrigidas — ENTREGUE (2026-12-06, sessão 017desNJ…), branch EXPERIMENTAL, só laboratório.**
  Comprimento máx. por direção, joelho de trás para a frente, bota gira na ponta/calcanhar, pé travado (também no pesado),
  giro só do corpo de cima, sinais do ângulo da bota corrigidos. `--so=ma02` 13/13 (0,43 ms). Vídeo
  `out/videos/lab02_03_pernas.mp4` (antes × depois, normal + ¼). Registro: seção LAB02.03 de
  `docs/revisoes/lab02_01_ataques.md`. **Aguarda o usuário** avaliar (o vídeo `83278.mp4` citado não estava no contêiner).
- **LAB02.02 · ajuste fino do combate do MA02 — ENTREGUE (2026-12-06, sessão 017desNJ…), branch EXPERIMENTAL, só laboratório.**
  Cauda segura a pose final (AL01→AL02→AL03 encadeados), AP02 com mais corpo, peso/desequilíbrio no pesado, acerto
  ALVO/CHÃO/VAZIO, giz de cera, alvo no ponto de contato, roteiro livre (banco "livre") e câmera "meio". `--so=ma02` 13/13.
  Registro: seção LAB02.02 de `docs/revisoes/lab02_01_ataques.md`; vídeos `out/videos/lab02_02_*.mp4`. **Aguarda o usuário**
  (homologar e encerrar o piloto; depois consolidar a metodologia para os demais).
- **LAB02.01 · coreografia e impacto dos ataques do Marretão V2.0 (MA02) — ENTREGUE (2026-12-06, sessão 017desNJ…), branch
  EXPERIMENTAL `claude/dv08-marretao-ma02`, só laboratório.** Leves AL01 varredura / AL02 retorno / AL03 ascendente e pesados
  AP01 / AP02 (AP02 escolhido) como trilhas de poses-chave no relógio do motor, continuidade entre golpes, smear no arco real,
  quadro de impacto, choque/cascalho/poeira, tremor só no lab. Lab: `-- --lab01` → **B** banco LAB02, 1–8, **E** efeitos, **P**
  AP01/AP02. `--so=ma02` 13/13; rig 0,41 ms (lab ~0,49). Registro `docs/revisoes/lab02_01_ataques.md`; vídeos
  `out/videos/lab02_*.mp4`; pranchas `art/out/ma02/lab02_*.jpg`. **Aguarda o usuário** avaliar cada golpe.
- **DV08.01 · LAB01 — laboratório e animações do Marretão V2.0 (MA02) — ENTREGUE (2026-12-06, sessão 017desNJ…), branch
  EXPERIMENTAL `claude/dv08-marretao-ma02`, NÃO reintegrado ao jogo.** Laboratório `-- --lab01` (estável × MA02, ações
  1–9, manual, lento, pausa/quadro, câmeras); gravação `-- --lab01cap=DIR`. Blocos A/B/C refeitos em `rig_ma02.gd` +
  `monta_ma02.py` (sobreposição, gelatina, poses BP mais fundas, empurrão do pulo, cambalhota do pulo duplo, efeitos de
  golpe). `--so=ma02` 13/13; rig 0,37–0,41 ms. Registro: `docs/revisoes/dv08_01_lab01.md`; vídeos `out/videos/lab01_*.mp4`;
  pranchas `art/out/ma02/lab01_ab_*.jpg`. **Aguarda o usuário** avaliar as animações (aprovar/reprovar por ação) antes de
  qualquer reintegração.
- **DV08 · OP01 — Marretão V2.0 (pacote MA02) articulado e JOGÁVEL — ENTREGUE (2026-12-06, sessão 017desNJ…), branch
  EXPERIMENTAL `claude/dv08-marretao-ma02`** (não foi para a branch principal). Registro completo:
  `docs/revisoes/dv08_marretao_ma02.md`. Liga com `-- --ma02` (todos os Marretões) ou `-- --ma02=1` (só P1); sem a flag o
  jogo é o estável. Arte do pacote sem redesenho (`art/src/ma02/deriva.py`, `monta_ma02.py` → `data/rigs/marretao_ma02.json`),
  rig `game/player/rig/rig_ma02.gd` (fitas, mãos nas pegas, 6 rostos, antena/lenço, 33 poses no relógio do motor, contato no
  quadro do acerto, efeitos do golpe), retrato do HUD. Testes: `--so=ma02` 13/13, A/B `fisica_diferente_em=0`, bateria (ver
  registro), desempenho ≈ 0,41 ms por Marretão. Enviados: zip `Bota-Abaixo-DV08-MA02.zip`, vídeos `out/videos/ma02_*.mp4`,
  pranchas `art/out/ma02/`. **Aguarda o usuário:** avaliar no jogo e decidir o próximo passo (pendência nº 1: arma de spell
  na mão ainda devolve o corpo estável; depois pendurar/subir, amassados, outros personagens só com aprovação).
- **DV02 · NOVA DIREÇÃO DOS PERSONAGENS (2026-12-05, sessão 018QUPBQ…) — o CONCEITO chegou (MA02 V2.0, 2026-12-06): ver DV08 acima (entregue na branch experimental).** Antes: aguardava o conceito simplificado do Marretão
  que a direção de arte vai mandar. Direção: topo de `docs/estilo_visual.md`; registro e metodologia:
  `docs/revisoes/dv02/DV02_redirecionamento.md`. **Não criar personagem definitivo nem visual novo antes disso.**
  Ao chegar o conceito (passo 2 da metodologia): montagem articulável MÍNIMA com o kit `docs/manuais/rig.md` (nó filho
  que só lê o motor, gancho `vis.rig_ext`, flag própria `--dv02`/`--dv02=1`), demo curta, avaliar a 1× com
  `--capab=DIR --capab-rig=dv02` (estável × novo, mesmos comandos) e mostrar ao usuário antes de ampliar.
- **RC02 · M0 ENTREGUE (2026-12-03, HEAD analisado 34ee171)** — documento `docs/revisoes/rc02/M0_auditoria_e_proposta.md`
  (9 achados medidos, o que aproveitar, núcleo comum + estilos + física, mecha/engenhocas, arquiteturas A/B, 5 decisões),
  linha de base `art/out/rc02/base_*` (captura de laboratório `--rc02-base=DIR`, `RC02_ATACANTE=1`), prancha
  `art/out/rc02/m0_pilotos.png` e animatic `m0_animatic.mp4`/`_lento.mp4` (fonte `art/src/rc02/m0_pilotos.py`).
  **Aguarda o usuário decidir:** 1 arquitetura (A recomendada) · 2 pilotos (Marretão × Guindaste) · 3 substituir a regra
  "valores iguais" do `personagem.md` · 4 sequência de 3 do leve (sai) · 5 agarrar/puxar só no Guindaste.
  Aprovado → M1 (registrar contrato e decisões; manual) e M2 (protótipo em laboratório isolado, interruptor baseline × RC02).
  Combate do jogo NÃO foi alterado.
- **A64 vida das peças (2026-12-02)**: vida_mult 2 + dano_critico 4 em `data/modos.json` (bloco canteiro); .exe `Bota-Abaixo-A64.zip` enviado; o usuário vai jogar e dizer se ficou equilibrado. Ajuste fino = só mudar esses 2 números (estudo: `--estudo-destruicao=8 --estudo-arena=ID --estudo-vida=V --estudo-critico=N --estudo-semente=S`, com `--fixed-fps 60`). Se o Cargueiro seguir destrutivo: vida por mapa.
- **A63 engenhocas/eventos do Cargueiro (2026-12-02)**: prancha `art/out/fase2/elementos_tema.png` reenviada; falta aprovar e dar a ordem. O A64 (pedido jogando) passou na frente. Bloco antigo: passos 1 [x], 2 aguarda aprovação, 3 implementar um por vez; reservados `eventos.gd` (G15–G19), `spells.gd` (A09,A10,C06,C07,C08,D07,T08), `f2_elementos.py`.
- **Cargueiro jogável + .exe (2026-11-29)**: o usuário vai TESTAR o mapa no .exe enviado e avaliar o A62 (combate menos destrutivo) jogando.

## FILA (pedido pelo usuário, ninguém pegou ainda)
- **PAUSADO (2026-12-03, usuário: "guarde… vai existir uma mudança mais importante"): Canteiro · cena 2 (Fundação) REFEITA
  do zero — nova assinatura do mapa 1.** Auditoria (`art/out/fase1/auditoria/fundacao_atual.png`, 8 problemas em
  `docs/fases/derruba/f1_canteiro/cenas/fundacao.md`) → direção **A escavação a céu aberto** → fotografia **APROVADA**
  ("Aprovo", 2026-12-03): `art/out/fase1/fundacao_v2.png` (+ `_etiquetas.png`), fonte `art/src/cenarios/fase1_fundacao_v2.py`.
  Conteúdo aprovado: moldura (terra pastel em estratos, estacas-prancha, laje do Térreo que cedeu, plateia de operários,
  escavadeira ao fundo); base fixa = 3 blocos de coroamento sobre estacas (colunas 3–10 topo 14, 16–24 topo 13, 30–37 topo 14;
  vãos e laterais = KO); plataformas que quebram: estronca esq. (parede→pilar H no bloco esq., linha 6), estronca dir. (pilar H
  no bloco dir.→parede, linha 5), viga içada (linha 7,5) e gaiola de ferragem (linha 8) nos cabos da grua, plataforma de
  trabalho sobre fôrma de pilar + escoras (linha 9), passarela de pranchas (linha 13, sobre sacos de cimento), chapa de aço
  (linha 13, sobre dormentes), 2 paletes de tijolo, pranchão sobre cavaletes (linha 11). REGRA PRÓPRIA: CONCRETO FRESCO (bomba
  na rua, lança articulada, mangote: despeja onde marca; pisou = lento; depois ENDURECE = plataforma nova/tampa vão).
  Perigos: concreto fresco, terra desmorona (racha + torrões), gaiola balançando. SAEM: vagonete, gerador, água, bate-estaca.
  **Próximo passo exato ao retomar:** passo 3a — levantar o que depende da Fundação (`levels/canteiro_obras.lvl` etapa2
  0,26,40,18; manifesto `data/mapas/derruba/canteiro_obras.json` cena 2: estruturas estacas/grelhas/entulhos e mecanismos
  bate_estaca/agua/vagonete/gerador; testes etapas/canteiro/eventos_cenas/mecanismos/caixas_subsolo/perf `--perf-cena=2`);
  depois: geometria nova no .lvl, peças como `pranchas`/`conteineres` com arte recortada da foto (generalizar o
  `canteiro._peca_mar` para qualquer cena com `assets/<cena>/pecas.json`, como no Cargueiro), camadas fundo/palco via
  script tipo `f2_jogo.py`, mecanismos `concreto_fresco` e `desmorona`, ajustar testes, captura ao lado da foto.
- Fase 2 · bloco D (o que resta de obra no palco).
- Desempenho: cartões do HUD (~1,2 ms/quadro constante) — ver `docs/manuais/desempenho.md` §7.

## CONCLUÍDO (últimos; detalhes no "Retomar aqui" do ESTADO)
- 2026-12-05 · **DV02 — linhas antigas dos personagens ENCERRADAS** (direção descontinuada): MP13 removido do projeto
  (último estado `798fff9`); DV01 (suspensa), RC05, RC03/RC04 e RC02-M0b encerradas SEM apagar — código, rigs, pranchas e
  vídeos ficam como base técnica/histórico (`docs/revisoes/rc0*`, `dv01_direcao_visual.md`, `mp13_marretao_articulado.md`);
  reservas de arquivos liberadas. Técnica reaproveitável: `docs/manuais/rig.md`; captura A/B geral `game/tests/cap_ab.gd`.
- 2026-12-05 · (encerrado e removido na DV02) MP13 Marretão articulado (arte aprovada) jogável sob `--mp13`: rig, 6 montagens, 6 vídeos 60 q/s, `--so=mp13` 13/13 (editor e binário Linux), bateria 747 ok, desempenho medido — sessão 018QUPBQ…
- 2026-12-03 · Manômetro recalibrado (usuário: "descalibrado"): 0–100% linear + 3 faixas da regra (verde fica · amarelo moderada · vermelho total), traço em 35% e 70% (`hud.draw_gauge`, `modos.json mostrador/zonas`); captura `--manometro=DIR` — sessão 017desNJ…
- 2026-11-29 · A62 combate menos destrutivo no jogo todo (arremesso 1 de dano, só batida forte, sem dobro da luta; Canteiro 64→22% aos 60 s); Cargueiro no menu (eventos G02/G06/G10); bateria 703 ok; .exe testado (build Linux de ponta a ponta) — sessão 01HthQDx…
- 2026-11-29 · Fase 2: TODOS os perigos M1–M12 no padrão de animação e APROVADOS (M7 = A60 cúpula inteira alaga; M12 Kraken novo); transições v2 A61 (tempestade → ilha · Kraken → Atlântida) aprovadas; plataformas A57 nas 3 cenas (Destroços = A59 mangue); bateria 702 ok — sessão 01HthQDx…
- 2026-11-28 · M3 onda procedural aprovada; manual de animação; plataformas da cena 1 no tema aprovadas (A57, prancha); kit de passagem de bastão (`COMO_TRABALHAR.md` §8–§9, `PROMPT_UNIVERSAL.md`, `tools/folha_quadros.py`) — sessão 018QUPBQ…
- 2026-11-28 · Fase 2 bloco C: água + perigos M1–M11 no jogo (`--so=agua,m1..m11` verdes; capturas `art/out/fase2/uso/`); visual a lapidar (FILA) — sessões 017desNJ… e 018QUPBQ…
- 2026-11-28 · Fase 2 bloco B: cena viva do Cargueiro (`cena_cargueiro.gd`, `f2_jogo.py`); usuário aprovou a composição — sessão 017desNJ…
- 2026-11-28 · Correções urgentes do Canteiro (A56 regra dos 90 s, caixas no subterrâneo, FPS da G03, controle principal); bateria 623 ok, .exe — sessão 017desNJ…
- 2026-11-28 · Fase 2 bloco A: `.lvl` + manifesto + teste `--so=cargueiro` (2 rotas de verdade) + vitrine `--cargueiro=DIR` — sessão 017desNJ…
- 2026-11-28 · Dossiê da Fase 2 completo e APROVADO pelo usuário (A55) — sessão 017desNJ…
- 2026-11-28 · Protocolo de desempenho (2ª passada) + 2 vazamentos — sessão 017desNJ…
- 2026-11-28 · Projetos de Demolição v2 (A53), Controles (A51), Bots editáveis (A52), HUD vivo (A50) — outro chat
