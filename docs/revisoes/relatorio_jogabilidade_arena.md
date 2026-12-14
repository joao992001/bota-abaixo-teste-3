# Relatório técnico — por que a ARENA DE TESTE está ruim de jogar (2026-12-14)

**Para quem:** o chat que vai montar o plano de ação. Este documento só diagnostica; não muda nada no jogo.
**Base:** ramo `claude/brave-planck-brqeyk`, commit `f3e25a0`. Código em `game/arena/`, números em `data/`.
**Queixa do usuário (resumo):** "Está bonita, mas ruim de jogar: nada dinâmica. Os bonecos se empurram pela colisão
(não era para acontecer). Os ataques não têm profundidade nem impacto. O combo não sai se o golpe pega no vento, só
quando acerta. Falta moldar movimento, ataques e comandos."

---

## 0. A causa raiz (ler antes de tudo)

1. **A arena é uma cópia tick a tick dos vídeos, não um jogo afinado para mãos.**
   - Pedido da etapa 4: "o vídeo aprovado é o gabarito, não redesenhe nem invente números".
   - Por isso o lutador copia linha a linha a simulação Python dos vídeos (`animatic.py`, `kit_anim.py`, `tatu_anim.py`,
     `ariranha_anim.py`).
   - Essa simulação foi feita para **coreografar vídeos com roteiro de botões perfeito**. Nunca foi testada com uma
     pessoa reagindo.
   - Números que ficam bonitos num vídeo podem ficar ruins na mão: preparo longo, castigo grande no erro, corpos
     afastados para enquadrar, hitstop curto.
2. **O autoteste trava esse comportamento.**
   - `game/arena/autoteste.gd` refaz as rotas e cenas do Python e exige acerto, % e posição iguais (94 verificações).
   - Qualquer mudança de sensação quebra esses testes.
   - **O plano precisa decidir primeiro:** os vídeos continuam gabarito de física, ou viram só gabarito de **desenho**
     (poses, caixas, ordem dos golpes), com a física livre para ser afinada jogando?
   - Sem essa decisão, nenhuma melhoria grande é possível.
3. **Várias queixas batem em regras APROVADAS na bíblia de combate** (`docs/revisoes/biblia_combate.md`).
   - Exemplo: §4, "Golpe no vazio nunca encadeia".
   - Mudar essas regras é decisão do usuário. A seção 9 lista essas decisões.

---

## 1. Os bonecos se empurram (colisão de corpo)

**O que acontece:**
- Dois bichos no chão nunca ficam a menos de ~88–120 px de centro a centro.
- Quem anda contra o outro **arrasta** o rival e acaba **atravessando devagar**.
- O passo dos golpes **para na frente do rival**.

**Onde está:**
- `game/arena/arena.gd:286-302` `_empurra()` é a "caixa de empurrão" da simulação. Ela age quando os dois estão no
  chão, na mesma altura exata (|Δy| ≤ 1), fora da esquiva e fora do congelado.
  - A distância mínima é `largura_empurrao(a) + largura_empurrao(b)`: capivara 44, ariranha 46, tatu 48, tamanduá 60
    (`data/bichos/<id>.json → corpo`). Capivara × capivara = 88 px.
  - O corpo de verdade (hurtbox) tem só 48 px de largura, então sobra um vão invisível de ~40 px.
  - A correção é no máximo `empurra_vel` = 4 px por tick no total, 2 px para cada um (`data/golpes_quadros.json`,
    `dados.gd:29`).
  - Quem corre anda 9,6 px por tick (576 px/s). Então empurra o parado a ~2 px/tick (120 px/s), a sobreposição cresce,
    o sinal de `d` vira e ele passa para o outro lado. Isso é o "arrasta e atravessa" que se sente.
- `game/arena/lutador.gd:568-577` `passo_livre()` corta o avanço (`dx`) de todo golpe da linha do tempo quando chega a
  essa soma de larguras.
  - O golpe parece "bater numa parede" a ~88 px. O alcance real fica menor que o desenho sugere, e o avanço dos golpes
    (Aríete, Torpedo, Trombada) morre no contato.
- `arena.gd:304-315`: o Marretão cria uma "parede" extra que afasta na hora.

**Por que existe:** nos vídeos, o empurrão separava os bonecos para a câmera ler cada um. É um recurso de enquadramento,
não de jogo.

**Referência do gênero:** em plataforma-luta (Smash, Brawlhalla, Rivals of Aether) os corpos **não colidem**. Cada um
passa pelo outro livremente; só hitbox contra hurtbox importa. Alguns têm um empurrão mínimo só quando os dois estão
parados, nunca contra quem anda.

---

## 2. Combo só sai quando acerta (golpe no vento não encadeia)

**O que acontece:** apertar LEVE, LEVE, LEVE no vazio faz Cutucão, espera a volta inteira, faz Cutucão de novo. Nunca
sai Batida nem Revés. A sequência (o "combo de botão") só existe se o primeiro golpe acertou.

**Onde está:**
- Capivara: `lutador.gd:489-494` `pode_encadear()` exige `acertou == true` e a fase em `regras.janela_encadeia`
  (`["segura","volta"]` na capivara). `resolve()` (`:503-513`) só troca para o golpe encadeado nesse caso.
  - No vazio, `tenta_matriz()` (`:529-531`) recusa o 2º aperto enquanto o golpe roda.
  - O aperto fica 8 ticks no buffer (`BUFFER`, `:15`) e expira; depois começa outro Cutucão.
- Tatu e ariranha (motor próprio): `bicho_tatu.gd:38-44` e `bicho_ariranha.gd:46` exige
  `e["acertou"] and e["fase"] == "segura"`.
  - A janela é **só a segura**: 2 a 4 ticks, 33–66 ms.
- Regra da bíblia, §4: "**Só se encadeia a partir da SEGURA de um golpe que ACERTOU.** Golpe no vazio nunca encadeia:
  espera a volta inteira." É uma regra **aprovada**.

**Efeito na mão:**
- Apertar na hora errada não dá nada: o botão "come" o aperto ou repete o 1º golpe.
- Não dá para praticar o combo no vazio nem ameaçar com a sequência.
- O combo existe no papel e quase não aparece jogando.

**Referência do gênero:**
- Smash e Brawlhalla: o jab 1-2-3 sai **sempre** (acertando ou não). O castigo do erro é ficar exposto no fim do
  combo, não perder o combo.
- Jogos de luta 2D: a "target combo" sai no vazio. Só os **cancelamentos especiais** dependem de acerto
  (hit-confirm).
- Meio-termo comum: a sequência sai no vazio com volta maior no último golpe; os cancelamentos fortes (leve → pesado,
  pulo-cancel) ficam só no acerto.

---

## 3. Ataques sem impacto ("sem peso")

O impacto é a soma de 6 a 8 sinais. A arena tem só 2 (a silhueta de tinta e uma estrela). Item por item:

| Sinal de impacto | Na arena hoje | Onde | Referência comum |
|---|---|---|---|
| **Hitstop** (congela os dois) | leves 2 t (33 ms), finais 3 t, pesados 5–6 t, Marretão 8 t | `golpes.gd:198-200`, número `congela` em `data/bichos/*.json` | leve 4–6 t, pesado 8–14 t, crescendo com o dano/%. O bloco `hitstop` de `data/controller.json` (rapido/pesado/por_dano/max) **existe mas não é usado** pela arena. |
| **Tremida do atingido** durante o hitstop | não tem (só achata 2 t: `lutador.gd:748`) | `_anima()` | sacudir ±3–6 px a cada tick do hitstop; a bíblia §7 pede "encolhe 2 t, **treme**" |
| **Tremida de câmera** | não tem | `arena.gd:_camera()` | só nos pesados e finalizadores; a bíblia §6 pede "tela treme" no choque pesado × pesado |
| **Som** | **nenhum som de combate** na arena (só os sons de menu: `arena.gd:156-166`) | — | golpe no ar (whoosh), acerto leve, acerto pesado, choque, quique; o projeto já tem `tools/sfxforge.py` e `audio/sfx` |
| **Vibração do controle** | não usada | `PlayerInput.vibrate()` existe (`autoload/player_input.gd:142`) | curta no acerto, forte no pesado |
| **Efeito no ponto do acerto** | estrela 9 t (leve) / 14 t (pesado) | `efeitos.gd:27`, `arena.gd:341` | também faíscas e linhas de velocidade; um rastro em quem voa (`rastro_ticks` existe em `data/golpes.json` e não é usado) |
| **Recuo de quem bate / de quem apanha** | leves quase sem recuo: força 120–200 px/s a 10° (Cutucão, Batida, Estocada, Beliscão) | `golpes.gd:210-213` | um empurrãozinho no atingido e um pequeno avanço de quem bate deixam o golpe "pesado" |
| **Número de dano** | sim, texto "%" | `arena.gd:342` | ok |

O pesado também perde impacto porque quase nunca sai: ver §4.

---

## 4. Ritmo travado: castigos longos, recargas, golpes que prendem o corpo

| Problema | Números | Onde |
|---|---|---|
| **Pesado com preparo longo** | Marretada 24 t (0,4 s), Britadeira 30 t (0,5 s), Chave dupla 16 t, Tesourada 10 t | linhas do tempo em `data/arena_teste/golpes_<id>.json` |
| **Pesado que erra prende muito** | Marretada errada: 28 + 64 = **92 t (1,5 s)**. Britadeira: 38 + 76 = **114 t (1,9 s)**. Chave dupla: 64 t. Tesourada: 48 t | `erro` na linha do tempo; `lutador.gd:319-322` |
| **Recarga do pesado** | capivara 54 t (0,9 s) depois de começar; aparece "ainda recarregando" | `lutador.gd:534-536`, `regras.recarga_pesado`; tatu/ariranha `cd.pesado` |
| **Finta do pesado não existe na arena** | a bíblia (§3) promete "a esquiva cancela o preparo e paga metade da recarga" | a esquiva só sai com `golpe == ""` ou `pode_encadear()` (`lutador.gd:235-236`) |
| **Golpe no chão para o corpo** | durante qualquer golpe no chão, a direção é ignorada e a velocidade cai a zero (decel 4800 px/s² → ~0,12 s). Correr e bater = parar seco | `lutador.gd:345` `not (golpe != "" and no_chao)`, `:360-363`, `zera_vx` |
| **Golpe próprio (tatu, ariranha e todos os kits) congela o controle** | enquanto `esp` roda, `passo()` só chama o motor e sai: sem andar, sem gravidade comum, sem virar | `lutador.gd:279-292` |
| **Esquiva não cancela golpes do tatu/ariranha** | `regras.nota`: "esquiva não cancela"; a bíblia (§4) diz que pulo e esquiva cancelam a segura/volta de leve que acertou | `bicho_tatu.gd`, `bicho_ariranha.gd`, `pulo_cancela()` |
| **Pouso trava 4 ticks** | todo pouso com vy > 200 px/s trava andar e golpe por 4 t; o buffer de 8 t esconde parte disso, mas a corrida sempre "engasga" ao pousar | `lutador.gd:451-452` (`POUSO`), `:226`, `:346`, `:524` |
| **Aéreo não termina ao pousar** | `termina_ao_pousar: false`; o aéreo segue a linha do tempo no chão, deslizando parado | `regras` da capivara; `:345` |
| **Proteção corta combos no 3º acerto** | do 3º acerto seguido, o alvo fica só 4 t preso | `golpes.gd:214`, `data/golpes.json → protecao.garantidos_max = 3` |
| **Choque leve × leve frequente** | quando dois apertam leve de frente, as caixas se tocam e os dois ficam 6 t congelados + 12 t travados + recuo. Em espelho isso pode virar "CLANG" em quase toda troca | `golpes.gd:45-61`, `:123-145` |

---

## 5. Comandos (entrada)

| Problema | Detalhe | Onde |
|---|---|---|
| **SUPER exige os 2 botões no MESMO tick (1/60 s)** | apertos em ticks diferentes viram golpes separados (o leve sai primeiro). Para uma pessoa isso é quase impossível | `lutador.gd:208-213` |
| **Virar no golpe não funciona** | o golpe começa (`tenta`) antes do movimento do tick, e o lado (`face`) só muda com `golpe == ""` (`:354-355`). Segurar ◄ e apertar LEVE olhando para ► bate para ►. Não há golpe para trás nem virada automática para o rival | `lutador.gd:217-225`, `:354` |
| **Só direção vertical vale nos golpes** | `dir` só tem cima/baixo/nada; sem golpe "para a frente" ou "para trás" | `:200` |
| **Golpe correndo depende de velocidade exata** | o Aríete/Trombada/Torpedo só sai com `|vx| > 0,75 × corrida_max` (432 px/s); logo depois de virar ou pousar, sai o golpe parado | `lutador.gd:505-507`, `bicho_tatu.gd:27` |
| **Buffer de 8 t independente por aperto** | cada aperto tenta sozinho por 8 t; apertar 2× seguido no vazio gera 2 golpes iguais, não a sequência | `lutador.gd:205-225` |
| **Botões lidos 1× por tick** | `PlayerInput._physics_process` lê o estado (`_read`) a cada tick; um toque mais curto que 16 ms pode se perder | `autoload/player_input.gd:149-153` |

---

## 6. Corpo e caixas

- **Hurtbox fixa 48 × 72 em qualquer pose** (`golpes.gd:31-32`). A Rasteira, a bola do tatu, o mergulho do Tchibum (só
  o "intangível" é tratado) e o bicho deitado no ar têm a mesma caixa em pé. Golpe que visualmente passa por cima pega;
  golpe baixo não ganha nada com o corpo baixo.
- **As caixas de acerto saem do desenho** (bom), mas o alcance real é cortado pelo `passo_livre` (§1).
- Tamanduá: `largura_empurrao` 60, sem golpes ainda.

---

## 7. Arquitetura (o que dificulta mudar a sensação)

1. **Dois sistemas de golpe diferentes:**
   - capivara = linha do tempo genérica em `lutador.gd` + motor só para o kit;
   - tatu e ariranha = TODOS os golpes no motor próprio (`bicho_tatu.gd`, `bicho_ariranha.gd`, "esp").
   - Regras de cancelamento, encadeamento, esquiva e movimento ficam espalhadas e diferentes entre os bichos.
   - Uma regra nova ("sequência sai no vazio", "esquiva cancela") tem de ser escrita 3–4 vezes.
   - Recomendação: um único estado de golpe, com janelas de cancelamento lidas de `data/` (por golpe: `cancela_em`,
     `encadeia_no_vazio`, `move_mult`, `vira_no_inicio`...).
2. **Números espalhados:** `data/controller.json` (movimento, esquiva, um `hitstop` que não é usado, `ataque_rapido`/
   `ataque_pesado` do jogo antigo que a arena não lê), `data/golpes.json` (arremesso, proteção, choque),
   `data/golpes_quadros.json` (empurrão), `data/bichos/<id>.json` (golpes, regras, kit),
   `data/arena_teste/golpes_<id>.json` (linhas do tempo geradas pelo Python). Para afinar jogando, convém um lugar só
   por assunto.
3. **Linhas do tempo geradas pelo Python:** duração das fases, passo e caixas vêm de `art/src/personagens/golpes_arena.py`.
   Encurtar um preparo hoje = mudar o Python e regenerar as imagens. Para afinar rápido, os tempos de fase deviam
   poder ser esticados ou encolhidos em `data/` (pular ou repetir quadros) sem regenerar arte.
4. **Autoteste de paridade** (§0): muda junto com a decisão do gabarito. O que vale manter: corrida, altura do pulo,
   plataformas, nocaute, esquiva, quadros de cada estado.

---

## 8. O que já está bom (não perder)

- Movimento básico firme: acelera em ~0,09 s, pulo sustentado de ~3,9 blocos, queda rápida, coyote, buffer de pulo e
  esquiva, pulo no ar.
- Leitura visual: silhueta de tinta no impacto, desbotado enquanto preso, rótulos P1–P4.
- Ferramentas de lapidar (prontas e úteis para o plano): **F1** caixas e números, **F2** câmera lenta, **F3** boneco
  de treino que age, **F4** zera, **F5** relê `data/` sem reiniciar. No executável, a pasta `data/` ao lado do `.exe`
  vale por cima: dá para afinar números jogando.
- Arremesso pela % com ângulo do golpe, quique no cravado, proteção contra combo infinito.

---

## 9. Decisões que o USUÁRIO precisa tomar antes do plano

1. **Gabarito:** os vídeos continuam valendo para física e tempos, ou só para desenho? (Recomendado: só desenho; tempos
   e física afinados jogando, com o boneco F3 e a câmera lenta F2.)
2. **Encadear no vazio:** a sequência de leves (Cutucão → Batida → Revés; Beliscão → Beliscão → Catraca; Estocada →
   Tranco) sai sempre, mesmo no vento? Isso muda a bíblia §4. (Recomendado: sim para a sequência básica; leve → pesado
   e pulo-cancel continuam só no acerto.)
3. **Corpos:** os bichos passam um pelo outro sem empurrar? (Recomendado: sim; no máximo um afastamento suave quando os
   dois estão parados.)
4. **Pesado:** encurtar preparo, castigo do erro e recarga? Ativar a finta prometida na bíblia?
5. **Proteção de 3 acertos:** fica, ou sobe para deixar combos mais longos?
6. **SUPER:** aceitar leve + pesado com uma folga de ~4–6 ticks, ou um botão próprio?

---

## 10. Como medir se melhorou (sugestão para o plano)

- **Teste com pessoas:** a skill `playtest` traz roteiro de 5 perguntas. Medir: quantos golpes por minuto cada um solta,
  quantas sequências completas saem, quantos "não saiu o golpe" a pessoa reclama.
- **Números-alvo de partida** (para afinar, não regras):
  - hitstop leve 4–5 t, pesado 9–12 t;
  - pesado errado prende ≤ 0,8 s;
  - nenhum aperto "comido" sem resposta visível;
  - corpos sem colisão;
  - sequência de 3 leves no vazio em ~0,6 s.
- **Gravar antes/depois** com a mesma entrada (`--arena-demo`) e comparar lado a lado.
