# Plano de ação: jogabilidade da arena (lisa, fluida e gostosa)

2026-12-14. Escrito a partir de:
- `relatorio_jogabilidade_arena.md` (diagnóstico do outro chat; conferi as linhas no código);
- `biblia_combate.md` (regras aprovadas);
- `analise_referencias_combate.md` (nosso estudo quadro a quadro de Brawlhalla e Stick Fight);
- pesquisa de referências (fontes no §8).

**Status: PROPOSTA.** Nada no jogo mudou. As decisões D1–D9 (§3) esperam o usuário, porque mexem em regra aprovada.
Linha de base rodada hoje: `--arena-teste` = **94/94 PASS** (Godot 4.7.1 headless; numa máquina nova, rode antes `godot --headless --path game --import`).

---

## 0. Em uma frase
O desenho está pronto e o controle não. Hoje a regra da arena é "copiar os vídeos tick a tick". O plano troca essa
regra por outra: **a arena é o jogo, e os vídeos mostram como ele deve parecer.** Depois corrige o controle em 11
etapas pequenas. Cada etapa termina com o jogo abrindo, o teste passando, um minuto de jogo para sentir e um commit.

## 1. O que está ruim, o porquê e a etapa que resolve

| O que o jogador sente | Causa no código (conferida) | Etapa |
|---|---|---|
| "Apertei e não saiu" | 1) O aperto guardado conta o tempo durante a congelada (`lutador.gd:205`): um aperto feito no começo de uma congelada longa vence antes de ela acabar. 2) "Recarregando" gasta o aperto (`lutador.gd:535`, `bicho_*.gd`: tatu 47/56, ariranha 52/61, capivara 36). 3) O SUPER só sai se leve e pesado caírem no MESMO tick (`lutador.gd:208`). 4) O controle é lido 1 vez por tick (`player_input.gd:149`): um toque mais curto que 1/60 s se perde. | J3 |
| "Bato para o lado errado" | O bicho só vira quando não está golpeando (`lutador.gd:354`). A direção do aperto não vira o corpo. | J3 |
| "Gruda no outro" | Caixa de empurrão no chão (`arena.gd:286`, soma das larguras 44–60 px). O passo do golpe para no rival (`lutador.gd:568`). | J4 |
| "Não sinto o golpe" | Na arena não toca som (`arena.gd` só toca menu). Não tem tremor de tela (o jogo antigo tem, em `main.gd:489/930`) nem vibração (`PlayerInput.vibrate` existe e não é usado). `rastro_ticks` (`data/golpes.json:24`) não é usado. A congelada é de 2 t no leve. | J1 |
| "Fico preso no golpe" | Preparo do pesado: Marretada 24 t, Britadeira 30 t. Ao errar fica preso 92 t e 114 t. Recarga 54 t. Golpe no chão zera o embalo. O golpe próprio (`esp`) tira todo o controle (`lutador.gd:279`). Todo pouso trava 4 t (`lutador.gd:452`). Aéreo não acaba ao pousar. | J5 |
| "Choque toda hora" | Leve × leve trava os dois 12 t (`golpes.gd:123`, bíblia §6). | J6 |
| "Combo só sai se acertar" | `pode_encadear` exige `acertou` (`lutador.gd:489`, bíblia §4). | J7 |
| "Apanhei sem estar no desenho" | A caixa do corpo é 48×72 em toda pose (`golpes.gd:31`). | J8 |
| (para nós) cada regra nova sai 3 vezes | Há dois sistemas de golpe: a linha do tempo da capivara e os motores `bicho_*.gd` (tatu, ariranha, kit). Cada um tem o seu `tenta`, `resolve` e janela. | J2 |

**O que fica como está:** a proteção de 3 acertos (bíblia §5) é de propósito. O 3º acerto seguido (o Revés que lança)
dá só 4 t de prisão, e "depois de lançar, é leitura". O código faz exatamente isso. Fica, e a gente confere no playtest.

## 2. Referências: o que os melhores fazem

### 2.1 Tabela
| Técnica | O que fazem | Número | O que levamos |
|---|---|---|---|
| **Congelada no acerto** (hitstop) | Sakurai (Smash): a congelada dá peso e mostra quem apanhou. No chão, quem apanha treme de lado; no ar, treme para cima e para baixo. Projétil congela menos. [1] | Smash: cresce com o dano, teto de 30 quadros; 15% ≈ 15 quadros no Ultimate e 8–9 nos anteriores [2]. Rivals: base + escala × % × 0,05 [3]. Street Fighter: mais forte congela mais; o exemplo da Capcom é 8/12/16 (fraco/médio/forte) [4][5]. **Nosso estudo:** Brawlhalla ≤ 2–3 t, Stick Fight 0 [6]. | Fórmula nos dados (base do botão + dano × fator, com teto), quem apanha treme e o valor é escolhido jogando (§2.3). |
| **Aperto guardado** (buffer) | Ação apertada um pouco antes sai no 1º quadro livre. Segurar o botão mantém o aperto guardado. | Smash Ultimate: 9 quadros, e segurar mantém [7][8]. SF6: ~4–5 quadros, 7 no dash e ao levantar [5]. Celeste: o pulo apertado antes de pousar sai no quadro do pouso; coyote de 5 quadros [9]. | Manter 8 t, mas: não contar durante a congelada, nunca gastar com "recarregando" e não perder toque curto. |
| **Ação na congelada** | SF6: a congelada é a hora de confirmar o acerto e cancelar. Na tela parada do super dá para guardar o golpe segurando o botão. [5] | — | O aperto feito na congelada sai no 1º tick depois dela. |
| **Esquiva** | Brawlhalla: depois de acertar, ganha uma esquiva de perseguição; esquiva com direção (frente/trás). | Esquiva de perseguição: recarga 1 s. No chão: 60 quadros. No ar: 2 s. [10][11][12] | A nossa (0,17 s, recarga 0,5 s) já é boa. Falta: cancelar golpe próprio do tatu/ariranha e a finta. |
| **Errar custa pouco** | Rivals: o fim do golpe no erro dura ~1,5× o do acerto [3]. | ≈ 1,5× | Pesado errado ≤ 0,8 s (hoje 1,5–1,9 s). |
| **Tremor de tela e "coice" da câmera** | Vlambeer ("The art of screenshake"): o tiro empurra a câmera 6 px e soma 4 ao tremor, que some rápido. Pequenos ajustes, cada um melhora um pouco. [13][14] | 4–8 px, some em ~0,15 s | Tremor pelo dano; coice só no pesado; desligável nas OPÇÕES. |
| **Defesa perfeita** (parry) | Rivals: ativa no 3º quadro, dura 8 [15]. | — | Não entra agora (fica anotado como ideia). |
| **Corpos** | Jogo de luta 1×1: caixa de empurrão. Plataforma com 4 jogadores: **não achei fonte escrita**. No Brawlhalla e no Rivals os corpos passam um pelo outro (observação de quem joga). | — | Atravessar (D2). |

### 2.2 Regras de ouro (o que todas as referências têm em comum)
1. **O botão sempre responde:** faz a ação ou guarda a ação. Nunca "come" o aperto.
2. **A direção vale no instante do aperto:** virar, cima e baixo.
3. **Todo acerto fala por vários canais ao mesmo tempo:**
   - congelada curta;
   - quem apanha treme;
   - som;
   - estrela e rastro;
   - vibração;
   - o pesado soma tremor de tela.
4. **Errar custa, mas pouco:** até ~1,5× o acerto, nunca uma eternidade.
5. **Sair de um golpe é regra de dados** ("janelas"), a mesma para todos os bichos.
6. **Os corpos não brigam por espaço:** quem empurra é o golpe.
7. **A animação serve ao controle:** se o botão pede, o desenho pula quadros. Nunca o contrário.

### 2.3 Onde as fontes discordam: quanto congelar
- O nosso estudo aprovado (Brawlhalla e Stick Fight) pediu **congelada baixa**: leve 0–2 t e pesado 4–6 t. Nesse estudo,
  o peso vinha de cor, estrela, **tremor**, empurrão e rastro.
- Smash e Street Fighter congelam bem mais.
- A arena fez a congelada baixa, mas **sem tremor, sem som, sem rastro e sem vibração**. Por isso o golpe parece vazio.

Proposta:
1. Primeiro, ligar o que já estava aprovado (J1).
2. Depois, a tecla **F6** troca entre 3 perfis de congelada, ao vivo:
   - **atual:** 2/6;
   - **média:** 4/9;
   - **forte:** 5/12.
3. Você escolhe jogando. Não decidimos no achismo.

## 3. Decisões que são suas (mexem em regra aprovada)

| # | Pergunta | Minha recomendação | Etapa |
|---|---|---|---|
| D1 | Os vídeos são gabarito de física ou só de desenho? | **De desenho e de "como deve parecer".** A física é da arena. O teste de paridade (94 conferências) vale até o fim da J2 e depois vira teste de regras: quem acerta quem, em que ordem, com que %. Não confere mais a posição ao pixel. | J2 (no fim) |
| D2 | Os corpos se atravessam? | **Sim, sempre.** Só no chão, com os dois parados e um em cima do outro, eles se afastam devagar (1 px/tick) para um não esconder o outro. O passo do golpe não para mais no rival. | J4 |
| D3 | SUPER: folga ou botão próprio? | **Folga de 4 ticks, em qualquer ordem, sem botão novo.** O leve sai na hora. Se o pesado chega a tempo (barra cheia, leve ainda no preparo), o leve vira SUPER. Nenhum atraso no leve. | J3 |
| D4 | Virar no aperto? | **Sim.** Segurar para trás + golpe vira o bicho e bate para o novo lado (no chão). É ler ao pé da letra a bíblia §1, "a direção na hora do botão". No ar, não vira (golpe para trás no ar fica para depois). | J3 |
| D5 | Quanto congelar? | **Escolher no F6** (§2.3). Até lá, fica o valor aprovado. Meu palpite: leve 4, pesado 9–10. | J1 |
| D6 | Pesado mais curto? | **Sim:** Marretada com preparo 24→16 e o erro inteiro ≤ 48 t (hoje 92). Britadeira 30→20 e erro ≤ 54 t (hoje 114). Recarga 54→40. Os mesmos desenhos, menos ticks. A **finta** (bíblia §3) já está aprovada e só falta fazer. | J5 |
| D7 | Pouso | **Pulo comum pousa sem trava.** O golpe aéreo acaba ao pousar, com trava curta (4–6 t) só nesse caso. | J5 |
| D8 | Choque leve × leve | **Os dois apanham (troca)** em vez de travar 12 t. O choque fica só no pesado × pesado, e o pesado × leve continua atropelando. | J6 |
| D9 | Encadear no erro | **Leve → leve sim**, como a sequência de socos do Smash: apertar várias vezes faz a rajada. O pesado de fechamento (Emenda) e os especiais continuam só no acerto. | J7 |

## 4. As etapas
Formato de cada etapa: **Objetivo** · **Muda** · **Dados** · **Teste** · **Sentir (1 minuto)** · **Pronto quando**.
Toda etapa termina assim:
1. roda o teste da parte mexida;
2. confere com F1–F3;
3. commit;
4. relatório curto com 1 pergunta.

### J0: medir antes de mexer (pequena; não precisa de decisão)
- **Objetivo:** ter números de "hoje" para comparar e um teste que mede sensação, não só igualdade com o vídeo.
- **Muda:**
  - `autoteste.gd` ganha o grupo `sensacao`. As 94 conferências de hoje ficam no grupo `paridade`.
  - `lutador.gd` registra **aperto perdido**: um aperto guardado que venceu sem virar ação. Ele aparece no F1 e no registro.
- **Dados:** nada.
- **Teste:** os casos de `sensacao` medem em ticks:
  1. do botão até a caixa do golpe ligar;
  2. Cutucão → Batida → Revés;
  3. Marretada errada, até poder agir;
  4. congelada do leve e do pesado;
  5. tempo para atravessar um boneco;
  6. SUPER com 0, 2 e 4 t de diferença;
  7. aperto feito durante a congelada;
  8. aperto feito durante a recarga.
  Hoje vários falham. É a linha de base.
- **Pronto quando:** a tabela do §5 tem a coluna "hoje" preenchida pelo jogo, e `paridade` continua 94/94.

### J1: impacto pelos canais aprovados (média; nada muda na regra)
- **Objetivo:** o golpe ser sentido. Tudo aqui só soma: a simulação não muda e a `paridade` continua 94/94.
- **Muda:**
  1. **Som** em cada evento, com os efeitos que já existem em `audio/sfx` e tom por jogador (skill `audio`):
     - acerto leve (`bonk`) e pesado (`martelao`);
     - vento do preparo (`marreta_vento`);
     - choque;
     - esquiva;
     - pulo (`pulo`) e pouso (`aterrissa`);
     - batida na parede (`parede`);
     - o que faltar (ex.: o "clang" do choque) sai do `sfxforge`.
  2. **Quem apanha treme** durante a congelada, só no desenho (`sprite.offset`). A caixa do corpo não mexe. No chão,
     ±3 px de lado; no ar, ±3 px para cima e para baixo; alterna a cada tick.
  3. **Tremor de tela** pelo dano, copiando o jeito do `main.gd` (`shake_amt` que decai). No pesado, um **coice** de
     4–8 px na direção do golpe. Respeita OPÇÕES › tremor.
  4. **Vibração** (`PlayerInput.vibrate`):
     - quem bate: fraca e curta;
     - quem apanha: mais forte;
     - pesado: 0,15 s forte.
  5. **Rastro do golpe** (`rastro_ticks`): lua crescente ou faixa de giz na cor do jogador. Fica 8–12 t esmaecendo
     (estudo §3, aprovado).
  6. **Clarão** de 1–2 t em quem apanha (uniform no `bicho.gdshader`).
  7. **F6 troca a congelada:** perfis atual / média / forte (§2.3). Usa o bloco `hitstop` de `controller.json`, que
     existe e hoje não é usado. Fórmula: `base[leve|pesado] + dano × por_dano`, com teto.
- **Dados:** `controller.json` ganha:
  - `impacto`: px do tremor, coice e vibração;
  - `hitstop.perfis`.
- **Teste:** cada acerto dispara som, vibração e tremor (contadores no autoteste). Com o perfil "atual", a `paridade`
  fica 94/94.
- **Sentir:** F3 "parado", bater 1 minuto; F6 nos 3 perfis; escolher (D5).
- **Pronto quando:** você sente o golpe e escolheu um perfil.

### J2: um só jeito de golpear (grande; só arquitetura, sem mudar a sensação)
- **Objetivo:** as regras de sair de um golpe passam a morar num lugar só, antes de mudarmos as regras (J3–J7).
  Sem isso, cada mudança seria feita 3 vezes.
- **Por que agora:** é a última hora em que a `paridade` (94/94) ainda prova que nada mudou. É uma refatoração com rede
  de segurança.
- **Muda:**
  - `lutador.gd` ganha:
    - `fase_atual()` e `acertou_atual()`, que servem tanto para a linha do tempo quanto para o `esp`;
    - `pode_cancelar(acao)`, com `acao` = esquiva, pulo, leve, pesado ou especial, lendo uma tabela de janelas.
  - Os três `bicho_*.gd` deixam de decidir janela sozinhos (`tenta`, `pulo_cancela`) e perguntam ao `lutador`.
- **Dados:** cada bicho, em `regras_golpe.janelas`, por padrão e com exceção por golpe:
  `{"esquiva": {"fases": [...], "so_acerto": true}, "pulo": …, "leve": …, "pesado": …}`.
  Os valores de hoje são copiados para lá.
- **Teste:** `paridade` 94/94 antes e depois, sem mudar nenhum número. A partir daqui a `paridade` aposenta (D1) e fica
  `sensacao` + `regras` (ordem dos eventos e % de cada rota).
- **Pronto quando:** 94/94 e uma janela nova se cria só com dados.

### J3: entrada que nunca come aperto (média; precisa da D3 e da D4)
- **Muda:**
  1. O aperto guardado **não conta durante a congelada** (`lutador.gd:205`). O que foi apertado na congelada sai no
     1º tick livre.
  2. **"Recarregando" não gasta o aperto:**
     - devolve falso;
     - mostra o aviso uma vez;
     - o aperto continua guardado e sai se a recarga acabar dentro dos 8 t.
     Isso vale nos 4 lugares (J2 junta tudo num só).
  3. **SUPER com folga** (D3): leve e pesado com até 4 t de diferença. O leve sai na hora e vira SUPER se o pesado
     chegar a tempo.
  4. **Virar no aperto** (D4): no chão, a direção segurada no aperto vira o corpo antes do golpe.
  5. **Cima e baixo pelo ângulo** do analógico: só contam a até 45° da vertical. Hoje qualquer y > 0,45 vale
     (`player_input.gd:185`), e por isso correr na diagonal solta Gancho sem querer.
  6. **Toque curto não se perde:** o `PlayerInput` também anota o aperto pelo evento (`_input`), entre um tick e outro.
- **Dados:** `controller.json → entrada`:
  `{"buffer": 8, "super_folga": 4, "angulo_vertical": 45, "vira_no_aperto": true}`.
- **Teste:** `sensacao` casos 6, 7 e 8 passam, e mais: "200 apertos de roteiro = 0 perdidos".
- **Sentir:**
  - martelar o leve;
  - pesado logo depois do leve, com a barra cheia;
  - correr para um lado e bater para o outro;
  - correr na diagonal sem soltar Gancho.

### J4: corpos que se atravessam (pequena; precisa da D2)
- **Muda:**
  - `_empurra` (`arena.gd:286`): não empurra no ar, nem em golpe, esquiva ou lançado. Só afasta 1 px/tick quando os
    dois estão parados no mesmo lugar.
  - `passo_livre` (`lutador.gd:568`) deixa de parar o passo do golpe no rival.
  - A "parede" do Marretão continua: é um golpe.
- **Cuidado:** um golpe que passa para trás do alvo ainda tem que acertar. Quem apanha já vira para o atacante
  (`b.face = -a.face`).
- **Dados:** `empurra_vel` sai de `golpes_quadros.json` (gerado) e vai para `controller.json → corpo.separa_parado`.
- **Teste:** "empurrão capivara × tamanduá" vira "anda através em ≤ 20 t".
- **Sentir:**
  - correr através do boneco;
  - Aríete atravessando;
  - 4 bichos no mesmo andaime.

### J5: ritmo (sair mais cedo, errar custa menos) (média; precisa da D6 e da D7)
- **Muda:**
  1. **Pesados mais curtos** (D6), só nos números de `data/bichos/*.json`. As linhas do tempo são refeitas por
     `golpes_arena.py`: os mesmos desenhos, menos ticks.
  2. **Finta** (bíblia §3): a esquiva no preparo do pesado cancela e paga metade da recarga.
  3. **O golpe leve no chão não freia seco:** o embalo cai pelo atrito do chão. O pesado continua parando (`zera_vx`).
  4. **A esquiva cancela o golpe próprio** do tatu e da ariranha nas mesmas janelas da capivara (via J2).
  5. **Pouso** (D7):
     - pulo comum: 0–1 t de trava;
     - `POUSO` (4 t): só para quem pousa de golpe aéreo ou lançado;
     - `termina_ao_pousar` (já existe nas regras, hoje `false`) liga, com trava curta por golpe.
- **Teste:** `sensacao`:
  - Marretada errada ≤ 48 t;
  - pula, pousa e pula sem trava;
  - aéreo + pouso = trava curta.
- **Sentir:**
  - errar a Marretada e já esquivar;
  - fintar;
  - pular e pousar correndo.

### J6: choque mais raro (pequena; precisa da D8)
- **Muda:** a parte 1 de `golpes.gd: resolve`. No leve × leve, cada um leva o golpe do outro, com congelada pequena.
  O choque fica só no pesado × pesado.
- **Teste:** choques por minuto com o boneco "luta" (F3) ≤ 1. A rota do vídeo do CLANG continua com pesado × pesado.

### J7: encadear no erro (pequena; precisa da D9)
- **Muda:** `pode_encadear` (`lutador.gd:489`). Do leve para o leve, não exige acerto, e a janela vai da segura até a
  metade da volta. Para o pesado e o especial, continua exigindo acerto: confirmar o acerto vira habilidade.
- **Dados:** `regras_golpe`:
  `{"encadeia_no_erro": ["leve"], "janela_erro": ["segura", "volta_meia"]}`.
- **Teste:** 3 leves no ar (sem alvo) em ≤ 36 t; Emenda no ar não sai.
- **Sentir:** martelar o leve vira a rajada (no Brawlhalla, um acerto a cada 4–6 t).

### J8: caixa do corpo pela pose (média)
- **Muda:**
  - O Python que já desenha os quadros (`golpes_arena.py`/`quadros_arena.py`) também grava 1–3 caixas por quadro em
    `quadros.json → hurt`.
  - `golpes.gd: corpo()` usa as do quadro atual; quando não tem, 48×72.
  - O F1 mostra as caixas.
- **Teste:**
  - a Rasteira passa por baixo de um golpe alto;
  - a bola do tatu fica menor;
  - o mergulho da ariranha fica mais baixo.
- **Sentir:** ler a pose = ler onde dá para acertar.

### J9: animação a serviço do controle (média)
- **Muda:**
  - virada em 1 quadro (2 t);
  - **squash e stretch** no pulo e no pouso;
  - poeira de passo;
  - rastro na esquiva (estudo §3, aprovado);
  - o golpe que encurtou na J5 pula quadros, sem desenho novo.
- **Teste:** a captura de 4 bichos não muda a regra. `sensacao` igual.

### J10: playtest e ajuste fino (skill `playtest`)
- 2–4 pessoas, 10 minutos depois de J3, J5 e J7.
- 5 perguntas.
- Só se mexe em números de `data/`, com F5 recarregando ao vivo.

### Pedidos do usuário depois de jogar (2026-12-15)
O usuário rejogou o executável da J1: **"do jeito que tá hoje, o jogo é injogável"**. A direção de arte está certa;
falta refinamento. Cada pedido, o que o jogo mostra e a etapa que resolve. **O que é novo (não estava no plano) está
marcado PROPOSTA e espera o "sim" dele na etapa.**

| Pedido (palavras dele) | O que o jogo mostra | Etapa |
|---|---|---|
| "As animações estão muito rápidas… parece que está correndo, mas está andando normal" | A corrida troca de desenho a cada **9 px**: a 576 px/s são **~64 desenhos por segundo**, o ciclo de 12 desenhos dura 0,19 s. As pernas giram como num pique e o corpo anda devagar. | J9, PROPOSTA: passada ~2× mais longa (desenho a cada ~2 t, "em 2s", como os robôs) |
| "Animações muito duras, sem articulação; os robôs tinham menos quadros, mas mais assertivos" | Os quadros vêm do vídeo, 1 desenho por tick, sem poses seguradas. | J9, PROPOSTA: segurar as poses-chave 2–3 t e cortar os intermediários; estudar mais articulação no desenho |
| "Ataca no ar e fica parando… não executa o combo sem ter um personagem para bater; se erra, fica travado" | Encadear só no acerto; leve errado espera o golpe inteiro. | J7 (D9: leve → leve no erro) e J5 (D6, D7: errar custa menos, pouso sem trava) |
| "O pulo duplo não é fluido, não existe animação para o pulo duplo, são só 2 pulos para cima" | Capivara e tatu usam no 2º pulo os mesmos quadros do 1º (subir/cair pela velocidade); só a ariranha tem "salto". | J9, PROPOSTA: desenho próprio do pulo duplo (giro/cambalhota) nos 4 bichos |
| "Rolagem e dash muito duros, muito travados" | Esquiva: 10 desenhos em 10 t (0,17 s), velocidade cai de 1080 para 35%. | J9 (rastro na esquiva, já no plano) + PROPOSTA: segurar a pose do meio e suavizar a saída |
| "O personagem se locomove pouco e de maneira não natural" | Esquiva anda 149 px (~2 corpos); gravidade 6000 px/s² (pulo curto e seco). | J5 / J10: números em `data/` com F5, depois de sentir |

## 5. Metas (como saber que ficou "liso")
"Hoje" = medido pelo jogo na J0 (2026-12-14), grupo `sensacao` do autoteste
(`-- --arena-teste --grupo=sensacao`, `game/arena/sensacao.gd`). Números de capivara · tatu · ariranha quando mudam.

| Medida | Hoje (J0 mede) | Meta | De onde vem |
|---|---|---|---|
| Apertos perdidos em 200 apertos de roteiro | **123 · 145 · 106** (contra boneco parado) | **0** | regra 1 |
| Do botão até o golpe começar | 1 t (os 3, leve e pesado) | ≤ 1 t | já é bom |
| Congelada leve / pesado | 2 / 6 · 2 / 3 · 2 / 5 | escolhida no F6 (palpite 4 / 9–10) | §2.3 |
| Cutucão → Batida → Revés (acertando) | **19 t** (martelando a cada 4 t; tatu Estocada → Tranco 20 t, ariranha 3 Beliscões 17 t) | ≤ 36 t (0,6 s) com congelada | relatório §10 |
| 3 leves no vazio | não sai (os 3: repete o 1º golpe) | ≤ 36 t | D9 |
| Marretada errada, até poder agir | **65 t** (Britadeira 77, Chave dupla 46). O relatório dizia 92: somou o começo duas vezes (a linha do erro já conta desde o tick 0) | ≤ 48 t (0,8 s) | relatório §10, Rivals 1,5× |
| Andar através de um boneco parado | 23 t, arrastando o boneco 20 px | ≤ 20 t | D2 |
| SUPER com 4 t de diferença | 0% (só sai com 0 t; com 2 t também não) | 100% | D3 |
| Pulo comum: trava no pouso | 4 t (os 3) | 0–1 t | D7 |
| Choques leve × leve por minuto (boneco "luta") | 0 (os bonecos se acertam ~100× por minuto) | ≤ 1 | D8 |

**Medidas extras da J0 (sem linha na tabela):**
- Leve apertado no 1º tick de uma congelada: com 6 t sai no 1º tick livre; com 9 t e 12 t **se perde** (o aperto
  vence durante a congelada). Isso importa na J1: os perfis "média" e "forte" do F6 vão comer apertos até a J3.
- Pesado apertado 4 t antes de a recarga acabar: **perdido** nos 3 ("recarregando" gasta o aperto).
- Do botão até a caixa ligar: leve 4 · 8 · 3 t; pesado 25 · 31 · 17 t.
- **Achado:** o tatu e a ariranha não têm choque na arena. O choque só olha as caixas da linha do tempo da capivara;
  os golpes deles são "golpe próprio" (`esp`) e passam direto (`golpes.gd: resolve`, parte 1). Entra na J2/J6.

**Depois da J1 (2026-12-14):** paridade 94/94 com o perfil "atual"; grupo novo `regras` (14 conferências: som,
vibração, tremor, rastro, quem apanha treme, clarão, coice só no pesado, F6 nos 3 perfis).
- Congelada leve / pesado por perfil do F6: atual 2/6 · 2/3 · 2/5; **média 4/9 · 5/7 · 4/8**; forte 5/12 · 6/10 · 5/11.
- Cutucão → Batida → Revés acertando: atual 19 t, média 23 t, forte 25 t (todos ≤ 36 t, na meta).
- Leve apertado no 1º tick de uma congelada de 6 / 9 / 12 t: **sai no t7 / t10 / t13** (antes: perdido com 9 e 12).
  A espera do botão agora para durante a congelada: é um item sem regra da J3, trazido para a J1 para o F6 ser justo.
- Apertos perdidos em 200: 122 · 144 · 105 (quase igual: o grosso é "recarregando" e golpe fora de hora, J3).
- Desvios do texto da J1 (sem mudar regra): os sons são do pack aprovado (`ba_*`, `docs/manuais/audio.md`), não os
  nomes do sfxforge; o vento do preparo fica mudo (o manual manda "golpe no vazio = mudo"); a arena não tem
  evento de parede, então não há som de parede. O pouso comum é mudo; só o pouso de quem foi lançado faz barulho.

**Depois da J2 (2026-12-14):** paridade 94/94 e o grupo `sensacao` idêntico ao da J1 (rodado sozinho, linha a linha).
- Quando dá para sair de um golpe mora em `data/bichos/<id>.json → regras_golpe.janelas` (camadas padrao ← por_botao
  ← por_tipo ← golpes). O `lutador.gd` responde (`golpe_atual`, `fase_atual`, `acertou_atual`, `pode_cancelar(acao)`,
  `pode_agir(acao)`, `cancela_golpe`); os três `bicho_*.gd` perguntam a ele. Saíram `janela_encadeia`,
  `encadeia_so_leve`, `pulo_cancela_qualquer` e o `pulo_cancela` de cada golpe.
- O gerador (`art/src/personagens/golpes_arena.py`) escreve as janelas de hoje só se o arquivo ainda não tem: daqui
  em diante elas são regra da arena e não voltam ao valor do vídeo ao gerar de novo.
- Grupo `regras` +3: uma janela nova só nos dados (esquiva do tatu na Estocada que acertou) cancela o golpe; errando,
  não cancela; sem a janela, não cancela.
- **D1 aprovada** (usuário: "Sim, pode seguir com a recomendação"): o grupo `paridade` saiu. As 94 conferências
  continuam no grupo `regras` (111 no total), mas rotas e cenas cobram só os acertos (quem em quem, golpe, %) e os
  choques, na ordem; "igual ao vídeo ao pixel" aparece no detalhe, sem cobrar. Comando: `-- --arena-teste
  [--grupo=regras|sensacao]`.

**J3, itens sem regra (2026-12-15):** regras 116/116; sensação 14 de 30 na meta (era 11).
- "Recarregando" não gasta o aperto (pesado e especial dos 3 bichos): apertado 4 t antes de a recarga acabar, **sai
  no t5** (antes: perdido). O aviso aparece uma vez. `controller.json → entrada.buffer` (8) substitui o `BUFFER` fixo.
- Analógico: cima/baixo só até 45° da vertical (`entrada.angulo_vertical`; só na arena, o `PlayerInput` lê igual).
- Toque curto (aperta e solta entre dois ticks) não se perde: o `PlayerInput` anota o aperto pelo evento.
- Apertos perdidos em 200, agora com o porquê: capivara 122 (ocupado 112 · recarga 8 · regra 2) · tatu 144 (138 ·
  3 · 3) · ariranha 104 (93 · 9 · 2). **Quase tudo é "ocupado":** o aperto chega no meio de um golpe que ainda não
  deixa sair e vence nos 8 t. Isso não é a entrada comendo aperto; cai com a J5 (golpes mais curtos, D6) e a J7
  (encadear no erro, D9). A meta "0" do §5 fica como está até o usuário decidir.
- **D4 aprovada e feita (2026-12-15):** no chão e livre, o lado segurado no aperto vira o bicho antes do golpe
  (`entrada.vira_no_aperto`); no ar e ao encadear não vira. O golpe de corrida só sai correndo para a frente.
  Regras 122/122. **A J3 está completa.**
- **D3 aprovada e feita (2026-12-15):** SUPER com 0 / 2 / 4 t de diferença **sai nos três bichos** (antes: só 0 t),
  em qualquer ordem; `entrada.super_folga` = 4. Regras 119/119; sensação 17 de 30 na meta. Detalhe: vale "o 1º golpe
  ainda não acertou" no lugar de "ainda no preparo" (o leve da capivara e o da ariranha passam do preparo antes de 4 t).

**Pacote de combate: J4 + J5 + J6 + J7 juntas (2026-12-16; usuário: "Sim, pode fazer as duas coisas juntas" =
todas as recomendações D2, D5–D9 de uma vez + o teste da capivara em partes).** Regras 144/144; sensação 27 de 30
na meta (era 17).
- **D2:** os corpos se atravessam (`controller.json → corpo`); parados um em cima do outro se afastam 1 px/tick; o
  passo do golpe não para no rival. Anda através do boneco em 18 t, sem arrastar. Cuidado do plano resolvido: com os
  corpos se atravessando, a caixa do golpe vale também do meio do atacante até ela (`golpes.gd: ate_o_corpo`); quem
  ficou atrás do meio não leva. A parede do Marretão continua.
- **D5:** `hitstop.perfil` = "media" (4/9 na capivara; F6 ainda troca). Rotas e cenas dos vídeos são conferidas com
  a congelada do vídeo ("atual"): as cenas apertam nos ticks do vídeo.
- **D6:** Marretada preparo 16, erro inteiro **48 t** (era 65); Britadeira preparo 20, **54 t** (era 77); recarga da
  capivara 40. Os mesmos desenhos, menos ticks: `data/bichos/<id>.json → ritmo_arena`, que o `golpes_arena.py`
  respeita ao gerar (reamostra a fase e soma os passos).
- **D7:** pulo comum pousa com **0 t** (era 4) e pula de novo no tick do pouso; golpe começado no ar acaba ao pousar
  com 4 t (`controller.json → pouso`; `termina_ao_pousar` ligado na capivara; tatu e ariranha já acabavam).
- **D8:** leve × leve troca (cada um leva o do outro; `golpes.json → choque.leve.troca`); pesado × pesado choca;
  pesado × leve atropela. Choques leve × leve por minuto: 0.
- **D9:** leve → leve mesmo errando, da segura até a metade da volta (janela `no_erro` com a fase `volta_meia`),
  para qualquer leve da matriz (`rajada`). 3 leves no ar sem alvo: 3º no t15 · t19 · t15 (meta ≤ 36). Emenda no vazio
  não sai. **As rotas e cenas dos vídeos** mudam onde a regra mudou: a conferência (`autoteste.gd: _confere`) cobra
  a ordem do vídeo enquanto os golpes acertam; depois do 1º golpe no vazio vale a rajada. A cena "Choque de marretas"
  tem gabarito próprio (D8) em `data/arena_teste/gabarito_regras.json`.
- **J5:** finta (esquiva no preparo do pesado cancela e paga metade da recarga: `janelas.por_botao.pesado.esquiva`);
  leve no chão não zera o embalo (atrito); a esquiva do tatu e da ariranha sai do golpe nas janelas da capivara.
- Apertos perdidos em 200: 96 · 109 · 89 (eram 122 · 144 · 104), quase todos "ocupado" (aperto no meio de golpe que
  ainda não deixa sair). Fica para o playtest (J10).
- **Animação simples (J9 adiantada, só o desenho; `controller.json → animacao`):** passo da corrida 2× mais longo
  (mesmos 12 desenhos), golpe e esquiva "em 2s" (cada desenho fica 2 ticks; o 1º de cada fase sai na hora, a caixa
  não muda), pose de pouso visível 5 t (2 t correndo; o controle já está livre) e cambalhota de 360° em 20 t no pulo
  no ar com o desenho encolhido (`roda`). Demo: `--arena-demo=anim`. Regras 144/144.
- **Teste da capivara em partes (pedido junto do pacote):** F7 / `-- --partes` troca os quadros pela capivara
  montada em peças do desenho aprovado e animada por código (`game/arena/capivara_rig.gd`, `data/arena_teste/
  capivara_rig.json`): cada número da pose anda por mola até a pose-alvo; corrida com fase de voo e braço solto
  balançando, pés sem escorregar; cambalhota encolhida no pulo no ar; pancada que segura 40% da volta; rastro da
  marreta; borda de adesivo num contorno só (CanvasGroup). Vídeo: antes · hoje · em partes. **Decisão do usuário
  depois de jogar:** se for o caminho, a J9 vira "poses próprias de cada golpe em partes" e os outros bichos seguem.

## 6. Ordem e dependências
```
J0 medir ─ J1 impacto ─ J2 um só sistema ─ J3 entrada ─ J4 corpos ─ J5 ritmo ─ J6 choque ─ J7 encadear ─ J8 caixa ─ J9 animação ─ J10 playtest
—           (D5 no F6)   (D1 no fim)        (D3, D4)    (D2)        (D6, D7)   (D8)        (D9)
```
- **J0 e J1 não mexem em regra:** começam já, sem decisão. A D1 só é perguntada no fim da J2.
- **O tamanduá** espera a J2, para nascer já no sistema único (senão é o 4º motor a refazer).
- **O jogo principal (Derruba)** não muda neste plano. A arena é o laboratório: o que for aprovado aqui vira outro plano
  para `robot.gd`.

## 7. Fora deste plano
- Parry e agarrão.
- Online, bots novos e desenho novo dos bichos.
- O jogo antigo.

## 8. Fontes
1. Sakurai sobre congelada: [Source Gaming, Famitsu vol. 490](https://sourcegaming.info/2015/11/11/thoughts-on-hitstop-sakurais-famitsu-column-vol-490-1/) · [GoNintendo, "8 hit stop techniques"](https://www.gonintendo.com/contents/13581-sakurai-s-latest-game-dev-video-features-8-hit-stop-techniques)
2. Smash, hitlag: [SmashWiki Hitlag](https://ssbwiki.com/Hitlag) · [SmashWiki sandbox (comparação 15%)](https://www.ssbwiki.com/User:CanvasK/Sandbox)
3. Rivals, hitpause, knockback e fim de golpe no erro: [Rivals Academy, glossário](https://rivals-academy.pages.dev/library/glossary)
4. Capcom, exemplo 8/12/16: [SF Seminar (CFN)](https://game.capcom.com/cfn/sfv/column/131545?lang=en)
5. SF6, congelada e aperto guardado: [SRK wiki, SF6 Game Data](https://srk.shib.live/w/Street_Fighter_6/Game_Data)
6. Nosso estudo quadro a quadro: `docs/revisoes/analise_referencias_combate.md`
7. Smash, aperto guardado: [SmashWiki Buffer](https://www.ssbwiki.com/Buffer)
8. [Smashboards, "Ultimate buffering system"](https://smashboards.com/threads/ultimate-buffering-system.465269/)
9. Celeste: [Maddy Thorson, "Celeste & Forgiveness"](https://maddymakesgames.com/articles/celeste_and_forgiveness/)
10. Brawlhalla, esquiva de perseguição: [patch 2.63](https://www.brawlhalla.com/news/patch-2-63-jumps-dodges-balance)
11. [Brawlhalla patch 2.71](https://www.brawlhalla.com/news/brawlhalla-patch-2-71)
12. [Brawlhalla patch notes 2.62](https://www.brawlhalla.com/news/brawlhalla-patch-notes-2-62)
13. Vlambeer, "The art of screenshake": [Game Developer](https://gamedeveloper.com/design/vlambeer-co-founder-shares-advice-on-building-better-action-games)
14. [infovore, "Making Game Feel"](https://infovore.org/?p=5275)
15. Rivals, parry: [Rivals of Aether/System (GBL wiki)](https://wiki.gbl.gg/w/Rivals_of_Aether/System)

**Limites honestos:**
- As páginas das wikis não abriram daqui (a rede bloqueia esses endereços). Os números vieram dos trechos que a busca
  mostra e estão marcados com a fonte.
- Não achei fonte escrita para "corpos que se atravessam" no Brawlhalla e no Rivals.
- A busca não confirmou a fórmula exata do Smash Ultimate. Usei só o exemplo de 15% e o teto.

## 9. Prompt para o chat que executa (copiar e colar)
```
Você vai EXECUTAR o plano de jogabilidade da arena de teste do Bota-Abaixo, etapa por etapa.

PREPARO (antes de tudo)
1. Ramo de trabalho: claude/brave-planck-brqeyk (espelho: claude/dreamy-franklin-lu4is0).
   git fetch origin && git checkout claude/brave-planck-brqeyk && git pull --ff-only.
   Outros chats usam o mesmo ramo: dê fetch antes de começar e antes de cada push.
2. Leia, nesta ordem: CLAUDE.md; docs/COMO_TRABALHAR.md; o "▶ Retomar aqui" de docs/ESTADO.md;
   docs/revisoes/plano_jogabilidade.md INTEIRO (é o seu roteiro); docs/revisoes/relatorio_jogabilidade_arena.md;
   docs/revisoes/biblia_combate.md §1–§7. Carregue a skill controle-do-robo (e audio na J1).
3. Godot 4.7.1 está em /usr/local/bin/godot. Numa máquina nova, rode antes:
   godot --headless --path game --import   (sem isso dá "Could not find type ArenaLutador").
   Linha de base: godot --headless --path game --fixed-fps 60 res://arena/arena.tscn -- --arena-teste
   → tem que dar 94/94 PASS. Se não der, pare e me conte antes de mexer.

REGRAS DO USUÁRIO (valem o tempo todo)
- "Não mude uma linha do plano aprovado sem me perguntar." O plano só está aprovado nas partes que não mudam regra
  (J0, J1 e a refatoração J2). As decisões D1–D9 (§3 do plano) mudam regra: pergunte CADA UMA na etapa dela,
  uma pergunta por relatório, com a recomendação do plano. Sem "sim", não implemente aquela regra.
- Só a arena de teste (game/arena/, data/ e o que o plano cita). Não mexa no jogo antigo nem no Derruba.
  O tamanduá espera a J2 terminar.
- Números ficam em data/ (controller.json, golpes.json, bichos/*.json), nunca fixos no código.
- Controle responsivo vem antes de animação. Nada de IA de imagem/áudio. Sons novos só com tools/sfxforge.py.
- Não diga que funciona sem rodar. Se gravar vídeo ou captura, abra e olhe os quadros antes de mandar, e não mande
  vídeo que pareça igual ao anterior.
- Relatório ao usuário: português simples, até 15 linhas, terminando com UMA pergunta. Ele fala por voz.
- Sem PR. Não crie ferramenta antes de precisar.

ORDEM DE EXECUÇÃO (detalhes de cada etapa no §4 do plano)
- J0 medir: grupo "sensacao" no autoteste (os 8 casos do §4), grupo "paridade" com os 94 de hoje, registro de
  "aperto perdido" no F1. Preencha a coluna "hoje" da tabela do §5 com números medidos pelo jogo. Commit.
- J1 impacto (só soma, a paridade fica 94/94): som, quem apanha treme, tremor de tela + coice no pesado (desligável),
  vibração, rastro do golpe, clarão, F6 troca 3 perfis de congelada (atual 2/6 · média 4/9 · forte 5/12, em
  controller.json). Exporte o executável (tools/exportar.sh) para o usuário jogar.
  → PERGUNTA ao usuário: qual perfil de congelada ficou melhor (D5)?
- J2 sistema único de golpe: fase_atual/acertou_atual/pode_cancelar(acao) no lutador.gd + janelas em
  regras_golpe.janelas; os 3 bicho_*.gd perguntam ao lutador. PROVA: paridade 94/94 antes e depois.
  → PERGUNTA: D1 (aposentar a paridade e ficar com testes de regras).
- J3 entrada → pergunte D3 (SUPER com folga) e depois D4 (virar no aperto), uma de cada vez. Os itens que não mudam
  regra (buffer parado na congelada, "recarregando" não gasta aperto, ângulo do analógico, toque curto) já podem ir.
- J4 corpos (D2) · J5 ritmo (D6, D7; a finta já está aprovada) · J6 choque (D8) · J7 encadear no erro (D9) ·
  J8 caixa por pose · J9 animação · J10 playtest (skill playtest).

FIM DE CADA ETAPA
1. teste só da parte mexida (a bateria completa da arena 1x no fim da etapa);
2. confira com F1 (caixas), F2 (câmera lenta) e F3 (boneco);
3. atualize a tabela do §5 com o número novo e o "▶ Retomar aqui" de docs/ESTADO.md (onde parou e o próximo passo);
4. uma linha em docs/decisoes.md para cada decisão que o usuário tomar;
5. antes do commit: git checkout -- art/out/.jobs.json art/src/__pycache__/  (png/mp4 em art/out: git add -f);
6. commit terminando com:
   Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
   Claude-Session: <o link da SUA sessão>
7. git push origin claude/brave-planck-brqeyk
   git push origin claude/brave-planck-brqeyk:claude/dreamy-franklin-lu4is0
8. relatório curto + 1 pergunta.

COMECE AGORA pela J0 e siga para a J1 sem esperar. A primeira pergunta ao usuário só vem no fim da J1 (perfil de
congelada).
```
