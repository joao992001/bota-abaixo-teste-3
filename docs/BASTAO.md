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

### MP13 · NOVO MARRETÃO ARTICULADO com a arte APROVADA (pacote MP13 da direção de arte) — EXPERIMENTAL, reversível
- Quem: sessão 018QUPBQj4sLX3w64QQJCiVt · Desde: 2026-12-05
- Pedido: pacote oficial `art/src/mp13/fonte/` (MP11 poses, MP12 peças + 6 rostos; PROMPT_CLAUDE.md). Corpo articulável
  fiel à guarda MP11-01, rig hierárquico próprio, jogável sob flag (estável selecionável), provas, vídeos, relatório.
  NÃO mexer em combate, hitbox, alcance, dano, cooldown, hitstop, física, controller, modos, outros robôs. C3.1/R1/RC05
  preservadas. Originais imutáveis (só derivados). Nada de arte nova/redesenho.
- Arquivos reservados: `art/src/mp13/`, `art/out/mp13/`, `game/assets/robo/mp13/`, `game/player/rig/rig_mp13.gd`,
  `data/rigs/marretao_mp13.json`, `docs/revisoes/mp13*`, `out/videos/mp13_*`; em `main.gd` só o bloco `--mp13`.
- Passos:
  - [x] 1. Pacote no repo (hash conferido) + calibração da guarda (escala/pivô/ordem por peça) (151e160, 8c3f5b2)
  - [x] 2. Derivados para o jogo (alfa tratado sem limiar cego) em `game/assets/robo/mp13/` (8c3f5b2)
  - [x] 3. `rig_mp13.gd` (marreta rígida 2 pegas, IK, pés, lenço/antena, 6 rostos mascarados) + prova de guarda × MP11-01
  - [x] 4. Seis montagens (guarda, corrida, compressão, prep. pesado, impacto, comemoração) 1× e ampliado
    (`--mp13lab=DIR`; provas em `art/out/mp13/mp13_*.png`)
  - [x] 5. Integração `--mp13` / `--mp13=N` (estados do motor, relógio do motor) + teste `--so=mp13` (10/10 ok)
  - [ ] 6. Evidências (vídeos 60 q/s, antigo × novo, luta livre), rubrica, relatório; bateria + desempenho
- Próximo passo exato: passo 6 quase pronto — vídeos 1–5 em `out/videos/mp13_*.mp4` (commit pendente), relatório
  `docs/revisoes/mp13_marretao_articulado.md` escrito; faltam: vídeo 6 (luta ampliada), bateria + `--so=desempenho`
  (anotar no §8 do registro), exportar (`ZIP=Bota-Abaixo-MP13-Marretao.zip tools/exportar.sh`) e `--so=mp13` no binário.

### DV01 · DIREÇÃO VISUAL DO MARRETÃO — ⏸ SUSPENSA (2026-12-04): proposta NÃO aprovada artisticamente
- Quem: sessão 018QUPBQj4sLX3w64QQJCiVt · Desde: 2026-12-04
- Pedido do usuário (dossiê DV01, `docs/revisoes/dv01/`): "um robô divertido, lutando e articulado". A direção NÃO
  aprovou o design nem a movimentação da RC05; integração e produção em série SUSPENSAS até aprovar a direção visual.
  Três direções (silhueta + guarda colorida + corrida/golpe/reação, ampliado e a 1× na arena), comparativo atual ×
  propostas sem VFX, demo animada curta das 2 melhores (guarda → corrida → golpe → esquiva/dano) no rig real ou cópia,
  prova de recorte/pivôs/sobreposição da recomendada, recomendação + fontes + limitações. Sem mexer em motor, hitbox,
  regras, controller; sem nova infraestrutura; A/C/C2/C3/C3.1/R1/RC05 preservadas.
- Arquivos reservados: `art/src/dv01/`, `art/out/dv01/`, `data/rigs/marretao_dv01_*.json`, `docs/revisoes/dv01*`.
- Passos:
  - [x] 1. Dossiê no repo (385ad22). Referências: 3 páginas lidas (Astro Bot design, 12 princípios, Dead Cells armas); imagens/GIFs/vídeos NÃO vistos (rede/permissão)
  - [x] 2. Três conceitos: `art/src/dv01/dv01.py` (boneco de recorte) + `pranchas.py` → `art/out/dv01/conceito_{A,B,C}.png`
  - [x] 3. Comparativo `art/out/dv01/comparativo_atual_x_propostas.png` (3× e 1× na arena real)
  - [x] 4. Demo de A e B: `art/src/dv01/demo.py` → `art/out/dv01/demo_{A,B}.mp4` (+ `_golpes_lento.mp4`, `_quadros.png`); 3× e 1× real, com e sem efeitos, relógio do motor
  - [x] 5. Prova de rig `art/out/dv01/prova_rig_A.png` (`prova_rig.py`) + rubrica 0–4 + registro `docs/revisoes/dv01_direcao_visual.md`
- **SUSPENSO pelo usuário (2026-12-04):** a DV01-A não foi aprovada artisticamente. A DIREÇÃO DE ARTE do projeto assume a
  concepção visual dos personagens (design, proporções, identidade, peças gráficas, expressões, referências de poses).
  **NÃO produzir novas versões visuais** (nem de A/B/C, nem novas) até receber a documentação aprovada. Depois disso o
  trabalho será só a implementação técnica na Godot a partir desse material.
- Preservado como está (não apagar): código `art/src/dv01/` (boneco de recorte, `demo.py` com relógio do motor e quadros
  em 4 processos, regra `no_piso`, `prova_rig.py`), saídas `art/out/dv01/`, registro `docs/revisoes/dv01_direcao_visual.md`,
  rig e experimentos A/C/C2/C3/C3.1/R1/RC05. Os vídeos/pranchas commitados são anteriores à regra `no_piso` (não regerados).
- **Próximo passo exato:** nenhum na DV01. Ao chegar o material aprovado: ler, mapear peças/proporções para a pele do rig
  (`rig_novo.gd` `_desenha_pele`, JSON em `data/rigs/`), propor o plano técnico e só então implementar.

### RC05 · PRIMEIRO PERSONAGEM COMPLETO E INTEGRADO — Marretão articulado no Derruba (EXPERIMENTAL, reversível)
- Quem: sessão 018QUPBQj4sLX3w64QQJCiVt · Desde: 2026-12-04 · **Direção:** fim do refino isolado da RC04 (R1 e C3.1 =
  referências provisórias). Unidade de progresso = funcionalidade JOGÁVEL. P1 identidade visual (arte oficial no rig),
  P2 personagem funcional (biblioteca + esquiva própria), P3 integração no Derruba. Oficial estável preservado; sem
  mudar combate/hitboxes/controller.
- Arquivos reservados: `game/player/rig/`, `data/rigs/marretao_rc05.json`, `art/src/rc05/`, hook mínimo em
  `game/player/robot_visual.gd` (só com `--rc05`), `--rc05` no `main.gd`/`driver.gd`.
- Passos:
  - [x] 1. Pele oficial no rig (cabeça/capacete/rosto/antena, tronco, membros, mãos, pés, marreta) + proporção
  - [x] 2. Integração no Derruba (`--rc05`), reações a dano, contato com robôs/blocos, fallback em armadura/mecha
  - [x] 3. Esquiva própria (1ª versão)
  - [x] 4. Vídeo de gameplay real + comparação com o oficial + .bat
  - [x] 5. Testes (`--so=rc05`), regressão, bateria (734 ok / 0 falhas), registro `docs/revisoes/rc05_marretao_integrado.md`
- **Próximo passo exato:** RC05 entregue e NÃO aprovada pela direção (design e movimentação, 2026-12-04). Fica como base técnica, atrás da flag `--rc05`. Integração suspensa: ver DV01.

### RC03 · ESQUELETO-MESTRE no MARRETÃO (P1.1 corpo + P2 golpes + reações) — ISOLADO do jogo
- Quem: sessão 018QUPBQj4sLX3w64QQJCiVt (reassumiu em 2026-12-04 para a F1.5; a F1.4 foi da 017desNJLabnbh98EwrZ9vQj) · Desde: 2026-12-03
- **Direção do usuário (2026-12-03, corrigida):** 100% no MARRETÃO, modelo de referência de um esqueleto-mestre
  profissional, fluido, modular e em DADOS (proporções, juntas, limites, características de movimento), para depois servir
  ao elenco. **Guindaste SUSPENSO** até aprovação específica (nada de animação/arte/alteração nele; `guindaste.json` como no
  P1; fora do laboratório e dos testes). Aprovação depende da QUALIDADE VISUAL, não só das métricas. Metas: tronco/quadril/
  ombros/braços/pernas articulados; peso, equilíbrio e inércia; corrida, frenagem, virada, salto; ferramenta com massa nas
  pegas; transições fluidas; golpes rápido e pesado (preparo, execução, impacto, recuperação); REAÇÕES a golpe e arremesso.
  Não migrar para outros robôs nem mexer no combate do jogo.
- Arquivos reservados: `game/player/rig/` (rig_novo, rig_lab, alvo_treino), `data/rigs/marretao.json`, `levels/rig_lab.lvl`,
  funções `rig_*` no `game/tests/driver.gd`, `--rig-lab` no `game/main.gd`. Só LEITURA: `robot.gd`, `robot_visual.gd`, `controller.json`.
- Passos:
  - [x] 1. Corpo P1.1: bacia gira → lombar → peito (mais lento) → cintura escapular (inércia) → pescoço/cabeça; ferramenta
        com massa (desvio pela aceleração das mãos, contrapeso); mãos sempre nas pegas (limite dos braços); P1 preservado (`refino=false`)
  - [x] 2. Laboratório 2×2 (ATUAL · P1 · P1.1 juntas · P1.1 LIMPO; tecla 7 = tela GRANDE limpa), alvo de treino
  - [x] 3. Golpes em dados (rápido, pesado com carga; contato com hitstop, trava/rebote, alvo reage; corpo lidera e a
        ferramenta chega depois: `curva_corpo` por chave)
  - [x] 4. Refino da locomoção (inércia da marreta na freada/virada mais forte) — 1ª rodada; o resto depende do olhar do usuário
  - [x] 5. Reações em dados (`reacoes`): soco de frente/costas (tranco, cabeça chicoteia, passo de equilíbrio) e ARREMESSO
        (corpo gira no ar, derrapa com a marreta de freio no chão e faíscas, volta à guarda). Lab: teclas 8/9 (socador do alvo)
  - [x] 6. Vídeos `out/videos/rc03_marretao_{2x2,grande}{,_lento}.mp4` + `Bota-Abaixo-RC03-Marretao.zip` (.exe + .bat) ENVIADOS (2026-12-03)
- Atalhos de revisão: `RIG_SO=golpes RIG_MODELO=marretao godot --path game -- --rig-lab=DIR` (só golpes, ~1 min);
  `RIG_LAYOUT=grande` (tela grande limpa); `--so=rig` (metas).
  - [~] 7. DIREÇÃO DE ANIMAÇÃO (usuário 2026-12-03: "visual não aprovado — rígido, pouco expressivo"): diagnóstico
        `art/out/rc03/diagnostico_marretao.png` + plano por canal `docs/revisoes/rc03_marretao_plano_animacao.md` ENVIADOS.
  - [x] 7a. Plano APROVADO pelo usuário (2026-12-03, 8 diretrizes: articulação ≠ oscilação; tronco participa de verdade;
        braços+marreta como conjunto; virada fluida sem atraso fixo; PESADO = referência de qualidade, corpo participa NO
        contato; preservar o conquistado; validação visual ANTERIOR × NOVO normal+lenta, limpo+juntas; só Marretão).
  - [x] 7b. Lab ANTERIOR × NOVO (`marretao_rc03a.json` = versão avaliada; layouts 2x2/lado/grande) + locomoção (coluna,
        peso na freada, marreta quica no passo, virada da cabeça, encolhe no ar). Testes `--so=rig` OK.
  - [x] 7c. Golpes novos (pesado: mergulho → ARCO → corpo desce com a marreta atrasada → contato com tronco dobrado →
        cabeça no chão → assenta → recupera; rápido: carga do quadril → passo, quadril e tronco → contato em 7 quadros).
        Alvo do lab flutuava 56 px (corrigido; roteiro reajustado, igual nas duas versões). Transições conferidas.
  - [x] 7d. ENTREGUE (2026-12-03): `out/videos/rc03b_marretao_{lado,2x2}{,_lento}.mp4`, prancha
        `art/out/rc03/rc03b_pesado_anterior_x_novo.png`, `Bota-Abaixo-RC03b-Marretao.zip`. Bateria completa OK (0 falhas).
        Ponto fraco conhecido: no salto as pernas quase não encolhem (pouso melhorou).
  - [x] 7e. Avaliação do usuário (2026-12-03): RC03b NÃO aprovada como esqueleto-mestre ("ainda rígido no tronco, ombros
        e no jeito de carregar a marreta"). Nova abordagem: POSES-CHAVE, silhueta, transferência de peso, trajetória da
        ferramenta e espaçamento — o rig executa, não cria. 3 sequências: corrida/freada/virada · PESADO (referência; conferir
        sincronia cabeça da marreta × alvo × hitbox × efeito) · rápido. RC03b guardada em `data/rigs/marretao_rc03b.json`.
  - [x] 8. PRANCHA de direção ENTREGUE (2026-12-03): `art/out/rc03/direcao_{pesado,rapido,loco}.png` (fonte
        `art/src/rc03/{boneco_rig,poses_marretao,prancha_direcao}.py`) + animatic `out/videos/rc03c_animatic{,_lento}.mp4`
        (`animatic.py`). Resumo e regras: `docs/revisoes/rc03c_direcao_poses.md`. Nada mudou em dados/código.
  - [-] 9. RC03c SUBSTITUÍDA pela RC04 (usuário 2026-12-03: "não implemente a RC03c").
  - [x] 10. RC04 FASE 0 ENTREGUE e APROVADA ("Aprovo", 2026-12-03): auditoria, A/B/C, storyboard de 1 marretada pesada,
        experimento A×C. Relatório fora do git: `out/estudos/rc04/RC04_F0_relatorio.md`. Decisões tomadas pelas
        recomendações: trajetória (a) por cima; peças com volume (H4) depois; skill `direcao-animacao` + `revisor-animacao`.
  - [x] 11. RC04 FASE 1 (só a marretada PESADA, laboratório): passo 0 relógio do golpe do MOTOR no lab (robô executa o golpe
        de verdade; rig só lê atk/atk_t/atk_hit/hitstop/carga) · passo 1 referência real → poses por quadro no espaço visível
        (`art/src/rc04/`) · passo 2 modo "trilha" no `rig_novo.gd` + IK só de contato (`data/rigs/marretao_rc04.json`, NOVO)
        · telemetria CSV · vídeos A (RC03b intocada) × C, 60 q/s e ¼, sem legendas + depuração.
        Reservados a mais: `data/rigs/marretao_rc04.json`, `art/src/rc04/`, `.claude/skills/direcao-animacao/`,
        `.claude/agents/revisor-animacao.md`. NÃO tocar: robot.gd, robot_visual.gd, demolicao.gd, controller.json, modos.json.
        Feito: passo 0 (2098d39) · passos 1–2 (trilha + IK de contato giro+deslocamento+passo de avanço; face no alvo
        ≤0,01 px nos 5 acertos; réplica Python × motor ≤0,013 px; `--so=rig` OK).
  - [x] 12. RC04 F1 ENTREGUE: vídeos A×C (60/15 q/s, sem legendas) + depuração, 9 quadros, curva da face, telemetria,
        .exe `-- --rig04`; skill `direcao-animacao` + agente `revisor-animacao` instalados. Registro: `docs/revisoes/rc04_marretada.md`.
  - [x] 13. RC04 F1.1 C2 (parecer do usuário: aprova continuar, NÃO consolidar como padrão): só o tempo — sem a pausa na
        armada, descida em 6 quadros N+19…N+24, acerto em N+24 e todos os critérios de contato iguais. Reservado a mais:
        `data/rigs/marretao_rc04c2.json`. Vídeos A×C×C2, quadros, curva, .exe (tecla 3 = C/C2). Registro: `rc04_marretada.md` §1.1.
  - [x] 14. RC04 F1.2 (pedido do usuário 2026-12-04: C2 aprovada como BASE experimental, refino de tempo SUSPENSO) —
        ESTUDO DE POSES-CHAVE: P01 peso/sustentação · P02 transferência/potência · P03 síntese, 10 momentos cada, no rig
        real (réplica fiel do rig, mesmos dados), pranchas artísticas × técnicas, silhuetas, recortes, revisão
        `revisor-animacao`. SÓ estudo: nada entra no jogo, A/C/C2 intocadas, sem C3 funcional antes da aprovação.
        Reservados a mais: `art/src/rc04/f12/`, `art/out/rc04/f12/`, `docs/revisoes/rc04_f12_poses.md`.
        ENTREGUE (369e4dd + registro): pranchas em `art/out/rc04/f12/`, parecer do revisor, divergências e recomendação
        (P03 como base + trocas) em `docs/revisoes/rc04_f12_poses.md`.
  - [x] 15. RC04 F1.3 (pedido do usuário 2026-12-04: F1.2 aprovada como estudo; P03 = base) — P04 síntese revisada
        (1–3, 6 da P03; 4 viseira; 5 apoios; 7 refeito pelo impacto; 8 P01+P03; 9 continuidade P02; 10 baixa perto da
        guarda); IMPACTO I01 geometria atual · I02 contato mais frontal · I03 cópias experimentais (braço, cabo, pegas — um
        parâmetro por vez, controle = original, alvo no mesmo lugar); viseira (mãos × ordem de desenho); pés (apoios × passo
        real); microtestes T01 6–8 · T02 transferência · T03 dissipação→guarda (vídeos 60 q/s + lentos + telemetria);
        revisor-animacao. Tudo em LABORATÓRIO (réplica do rig); estrutura oficial, combate, N+24, A/C/C2/P01–P03 intactos;
        sem C3 funcional. Reservados a mais: `art/src/rc04/f13/`, `art/out/rc04/f13/`, `out/videos/rc04_f13_*`,
        `docs/revisoes/rc04_f13_sintese.md`.
        ENTREGUE (d8ca0b6, db274c7, 1007671, 0d4187b + parecer): registro, recomendação para a C3 e parecer do revisor em
        `docs/revisoes/rc04_f13_sintese.md`; pranchas `art/out/rc04/f13/`; vídeos `out/videos/rc04_f13_T0{1,2,3}*.mp4`.
  - [x] 16. RC04 F1.4 (pedido do usuário 2026-12-04): decisões — P04 = base da C3; geometria oficial; I01 (face −17,5°)
        = impacto; pesado PARADO = variante "apoios" (dois pés); "P04 desliza" rejeitada; braço/cabo/pegas NÃO mudam; mãos
        reposicionadas pela viseira aprovadas; a volta tem de funcionar contra alvo IMÓVEL. Fazer: E01 rebote · E02 I01-alto ·
        E03 rampa N+20→N+21 (laboratório Python) → se bons, C3 EXPERIMENTAL no laboratório Godot (trilha por chaves com
        alt/rol/contato dos pés, compatível com A/C/C2), 9 situações C2×C3, controle devolvido pelo motor interrompe a volta,
        vídeos (C2×C3 60 q/s limpo, C3 escala do jogo, sem/com efeitos, lento), .exe controlável, telemetria, revisor-animacao,
        registro `docs/revisoes/rc04_f14_c3.md`. NÃO: M2, outro golpe/robô, combate/hitbox/controller/tempos, esqueleto-mestre.
        Reservados a mais: `art/src/rc04/f14/`, `art/out/rc04/f14/`, `data/rigs/marretao_rc04c3.json`, `out/videos/rc04_f14_*`,
        `docs/revisoes/rc04_f14_c3.md`.
        Passo 1 feito (E01–E03 na réplica Python, `art/src/rc04/f14/c3.py`; tiras/telemetria em `art/out/rc04/f14/`):
        E02 I01-alto (mãos 11,5 px abaixo do topo da cabeça) · E01 rebote+volta k0 sem entrar no alvo imóvel (1 quadro de
        cabo horizontal à frente em +6, limite geométrico) · E03 rampa 0,8·2,7·4,8·7,4·11,8·18,5·27,1·38,9 px/quadro.
        Passos 2–4 feitos (271c652, 9bb5a5f, 4b5ac85): C3 no motor (modo "chaves", pés alt/rol/contato, recuo do alvo
        perto, passo de acerto dos pés, saída quando o motor devolve o controle), roteiro f14 (11 situações), critérios
        `art/out/rc04/f14/C2xC3_criterios.csv`, folhas `art/out/rc04/f14/quadros/`, vídeos `out/videos/rc04_f14_*.mp4`,
        .exe controlável (`RC04-F14-C2xC3.bat`, não versionado). Registro `docs/revisoes/rc04_f14_c3.md`.
        Passo 5 feito (92c27d8 + entrega): parecer do `revisor-animacao` (NÃO APROVA; N+0→contato da C3 melhor que a C2,
        volta com defeitos) e correção do molinete ao ceder o controle com virada (só C3). Bateria OK. ENTREGUE.
  - [x] 17. RC04 F1.5 · C3.1 (pedido do usuário 2026-12-04; F1.4 aprovada como etapa experimental; C3 = base, NÃO
        substitui a oficial). Última rodada isolada do pesado. E01 saída do congelamento (tranco +1, rebote +1…+3, soltura
        do IK, hipótese IK ≤ 12° + corpo; prioridade alvo perto e corrida) · E02 volta R01 (mesmo caminho, velocidade de
        peso) × R02 (caminho econômico, menos giro, sem atravessar nem repetir a antecipação) · E03 cotovelo de trás +8…+10
        (caminho das mãos, pose "baixa") · E04 saída com virada (25°/quadro × 29/28 registrados; local × tela; molinete em
        vários quadros de interrupção). Validação C2×C3×C3.1 nas 11 situações + interrupções (andar, virar, pular,
        esquivar); bateria completa; editor × binário; vídeos (60 fps sem VFX, escala real com VFX, recuperação ampliada
        R01/R02, lento), .exe, revisor-animacao, rubrica 0–4, registro `docs/revisoes/rc04_f15_c31.md`. NÃO: M2, outro
        golpe/robô, combate/hitbox/controller/tempos, geometria, esqueleto-mestre, substituir a oficial; A/C/C2/C3/P01–P04
        preservados (C3.1 em arquivo próprio). Reservados a mais: `art/src/rc04/f15/`, `art/out/rc04/f15/`,
        `data/rigs/marretao_rc04c31.json`, `out/videos/rc04_f15_*`, `docs/revisoes/rc04_f15_c31.md`.
  - [x] 18. RC04 FASE 1 ENCERRADA pela direção (2026-12-04): C3.1 SELECIONADA como referência experimental do pesado
        (aprovação provisória, ressalvas D1–D10; sem C3.2; oficial NÃO substituída). Transição para a FASE 2: retrospectiva
        técnica/artística/metodológica ENTREGUE (`docs/revisoes/rc04_f2_retrospectiva.md`) + registro de pendências
        (`docs/pendencias_animacao.md`). Só documentos: nada de código, animação, combate ou outros robôs.
  - [x] 19. RC04 F2.0 INFRAESTRUTURA ENTREGUE (2026-12-04, sessão 018QUPBQ…): regressão das versões A/C/C2/C3/C3.1 na
        bateria (`anim_regressao_test`, telemetria-ouro `tests/anim_ref/`), ferramenta única `tools/anim.py` (rodar, medir,
        comparar, regressao, folhas, videos, revisao, lancadores, binario), .bat por lista (`tools/anim_lancadores.json`),
        formato de ação especificado (§7), skill/revisor atualizados, MET01–MET04. Nenhuma animação mudou (sha congelado).
        Registro: `docs/revisoes/rc04_f20_infraestrutura.md`. Atividade ENCERRADA.
  - [x] 20. RC04 F2.1 AUDITORIA VISUAL ENTREGUE (2026-12-04, sessão 018QUPBQ…): vídeo geral 60 fps OFICIAL × LAB C3.1
        (`out/videos/rc04_f21_auditoria_60fps.mp4`, blocos A/B/C), folhas `art/out/rc04/f21/`, layout `oficial` no lab
        (tecla 7) + `RC04-F21-Oficial-x-C31.bat`, `anim.py auditoria`, roteiro `f21`. Inventário, A–E, ficha do rápido,
        parecer do revisor: `docs/revisoes/rc04_f21_auditoria_visual.md`. Nada de animação mudou; regressão OK.
  - [x] 21. RC04 F2.2 ATAQUE RÁPIDO — piloto do formato de ação ENTREGUE (2026-12-04, sessão 018QUPBQ…), aguardando a direção.
        R1 = `data/rigs/marretao_rc04r1.json` (C3.1 + rápido `modo: "acao"`); contato da face 0,00 px em N+2 de 40 a 108 px,
        investida, virada e combo; abaixo de ~38 px não alcança. Caso de regressão `C31xR1`. Registro, critérios, parecer e
        limitações: `docs/revisoes/rc04_f22_ataque_rapido.md`. Vídeos `out/videos/rc04_f22_*.mp4`; .bat `RC04-F22-Rapido-Oficial-C31-R1.bat`.
- **Próximo passo exato:** nada até a avaliação da direção. Proposta (uma de cada vez): investida/golpe colado → alternância do combo → cima/baixo → esquiva própria.
- Decisões pendentes do usuário: avaliar o R1 (F2.2) — contato colado "por cima" (§7), erro ~300°, saída para a esquiva; julgar a locomoção RC03b no .bat (nunca avaliada formalmente). Anteriores: P04 / impacto I01 × I02 (revisor: I01 + geometria oficial; P04 ainda NÃO pronta para C3);
  volta contra alvo PARADO × alvo que reage (§8 do registro); passo × apoios; experimentos mínimos do revisor (P04-rebote,
  I01-alto, rampa em N+20) só se a direção pedir;
  extensão de pés da trilha (§6); M2 (área de acerto × alcance visível) é proposta separada de combate.

## AGUARDANDO USUÁRIO
- **RC02 · M0b — CONCEITO NOVO DE ARTE (2026-12-03):** o usuário REPROVOU o M0 ("não houve mudança significativa… a mudança
  é mais radical: conceito de arte do personagem → movimentação e combate mais fluido e articulado"). Entregue: robôs
  BLINDADOS ARTICULADOS (direção ref7, papel e giz), boneco novo `art/src/rc02/rig_v2.py` (segmentos + 8 juntas por lado,
  pernas/braços por cinemática inversa, pé planta, 2 mãos na ferramenta, proporção heroica ~1/5), prancha
  `art/out/rc02/m0b_conceito.png` (atual × proposto na mesma altura, juntas, 6 poses Marretão e Guindaste, 4 cores) e teste
  de movimento `m0b_movimento.mp4`/`_lento.mp4` (fonte `art/src/rc02/m0b_conceito.py`). **Aguarda:** aprovar a direção de
  arte (ou ajustes) antes de estender aos 5 robôs e de levar o boneco para o jogo (M2 em laboratório).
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
