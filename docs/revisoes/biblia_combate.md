# Bíblia de combate — C1 (PROPOSTA, 2026-12-13)

**Decidido pelo usuário (2026-12-13):**
- **Matriz estilo Brawlhalla.** Isso substitui a regra do Derruba v2 que proibia golpes direcionais.
- **Choque de marretas: SIM.**

Base: `protocolo_combate.md` (método) e `analise_referencias_combate.md` (números medidos).
Prancha: `biblia_combate/1_matriz_e_tempos.png`.

Tudo em **ticks de 1/60 s** (t). Os números vão para `data/golpes.json` na etapa C3 (nunca para o código), e o Laboratório
mostra cada um ao vivo para calibrar jogando. Os valores são de partida: só ficam "homologados" depois de você jogar.

## 1. Controles (não muda nada no controle de hoje)
Os botões continuam os de hoje:
- **leve** = martelo (X no controle, F no teclado);
- **pesado** = Y / R;
- **esquiva**;
- **pulo**.

A direção segurada **na hora do botão** escolhe o golpe. Sem direção = para a frente.

| | **Leve, chão** | **Leve, ar** | **Pesado, chão** | **Pesado, ar** |
|---|---|---|---|---|
| frente / parado | **Sequência** (Cutucão → Batida → Revés) | **Roda** | **Marretada** | *Tacada (fase 2)* → hoje: Pilão |
| ▲ cima | **Gancho** | *Hélice (fase 2)* → hoje: Gancho | *Erguida (fase 2)* → hoje: Marretada | *Subida (fase 2)* → hoje: Pilão |
| ▼ baixo | **Rasteira** | **Meteoro** | *Terremoto (fase 2)* → hoje: Marretada | **Pilão** |
| correndo | **Aríete** | — | — | — |

- **Fase 1** (entra agora, C2–C4): 6 leves + 2 pesados.
- **Fase 2** (depois da fase 1 aprovada jogando): +1 leve e +4 pesados, total 13.

Na fase 1, cada casa da fase 2 usa o golpe indicado depois da seta.

> **2026-12-14 — kit do bicho (decidido pelo usuário):** além de leve e pesado, o botão **ESPECIAL + direção** solta os golpes que só aquele bicho tem (capivara: ▼ Tchibum, ► Redemoinho / sem direção, ▲ Gêiser), cada um com recarga. **Barrinha cheia + leve e pesado juntos = SUPER** (capivara: Marretão). A ENGENHOCA, que usava o botão de especial, fica em espera. Números e regras: `especial_capivara.md`.

## 2. As 4 fases de todo golpe
- **preparo** (antecipação):
  - O golpe sai no tick do botão.
  - O preparo é a pose de antecipação, curta nos leves.
- **ativo:** o hitbox vale. O desenho mostra a marreta passando, com o traço grosso (smear).
- **segura:**
  - A ferramenta para na pose final e o corpo continua vivo (orelha, braço livre).
  - É a fase que o olho lê como "acertou".
  - **É daqui que se encadeia.**
- **volta:** volta à guarda. Um golpe errado é punido aqui.

## 3. Tabela da fase 1

| Golpe | Entrada | prep | ativo | segura | volta | total | congela | atordoa | dano | arremesso | papel |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **Cutucão** (seq. 1) | leve, chão | 3 | 2 | 3 | 4 | **12** | 2 | 14 | 3% | 10° fraco | abre a sequência |
| **Batida** (seq. 2) | leve de novo | 3 | 2 | 3 | 4 | **12** | 2 | 14 | 3% | 10° fraco | segura o alvo |
| **Revés** (seq. 3) | leve de novo | 4 | 3 | 4 | 8 | **19** | 3 | lança | 5% | 35° médio | fecha e afasta |
| **Gancho** | leve ▲ | 4 | 3 | 3 | 8 | **18** | 3 | lança | 5% | 80° médio, boia | anti-aéreo; abre perseguição |
| **Rasteira** | leve ▼, chão | 3 | 3 | 2 | 7 | **15** | 2 | 16 | 4% | 85° fraco (levanta quase reto) | abre por baixo |
| **Aríete** | leve correndo | 3 | 6 (desliza) | 0 | 12 | **21** | 3 | lança | 5% | 15° médio-forte | chega de longe; pune |
| **Roda** | leve no ar | 3 | 4 (disco) | 2 | 6 | **15** | 2 | 14 | 4% | 70° fraco; quem acerta **paira** 12 t | troca no ar |
| **Meteoro** | leve ▼ no ar | 5 | 4 | 3 | 8 | **20** | 3 | lança | 5% | 75° para baixo → quica | derruba de cima |
| **Marretada** | pesado, chão | 24 | 4 | 6 | 8 acertou / **30 errou** | 42 / 64 | 6 | lança | 14% | 40° forte | o POW |
| ↳ **Emenda** | pesado na segura da Batida que acertou | **8** | 4 | 6 | 8 | 26 | 6 | lança | 14% | 40° forte | fecha o combo com o pesado |
| **Pilão** | pesado no ar | 8 (para no ar) | até pousar (máx 40) + onda 4 | — | 14 acertou / 24 errou | — | 6 | lança | 12% direto / 5% onda | −70° crava / onda 75° | ataca quem está embaixo; quebra o bloco onde cai |

Como ler a tabela:
- **congela** = hitstop, a parada no acerto para os dois lutadores.
- **atordoa** = ticks em que o atingido não age.
- **lança** = sem controle = 0,07 s + 0,0018 s × Amassômetro %, até 0,32 s; depois, o controle volta aos poucos.
- **Força do arremesso:** força + % × força_por, **no ângulo do golpe**; lançado cai com gravidade ×0,55 e boia no topo.
- **Ritmo C (aprovado 2026-12-17):** no jogo cada tick desta tabela vale 2 (`controller.json › ritmo_golpes`), ligado junto com a coreografia de corpo inteiro (no jogo desde 2026-12-17; a Marretada fica de fora até a ação 7).
- **Números exatos: `data/golpes.json`** (a C2 ajustou Rasteira, Roda e o passo dos encadeados; ver `coreografia_c2.md`).

**Regras do pesado (continuam como hoje):**
- recarga de 54 t;
- finta: a esquiva cancela o preparo e paga metade da recarga;
- **INTERROMPIDO!** se levar golpe no preparo;
- só o pesado quebra caixote, chão e barril.

O Pilão é a mesma família: divide a recarga com a Marretada e quebra o bloco onde pousa.

## 4. Encadeamentos e cancelamentos
**Só se encadeia a partir da SEGURA de um golpe que ACERTOU.** Golpe no vazio nunca encadeia: espera a volta inteira.

| Da segura de… | pode sair | contato do próximo | o alvo ainda está preso? ("sobram" = folga) |
|---|---|---|---|
| Cutucão | Batida | 5 t depois | **garantido** (sobram 9 t) |
| Batida | Revés **ou** Emenda (pesado) | 6 t / 10 t depois | **garantido** (sobram 8 t / 4 t) |
| Rasteira | Gancho | 7 t depois | **garantido** (sobram 9 t) |
| Gancho, Roda | pulo / pulo duplo | — | é perseguição: **leitura** (o alvo pode esquivar) |
| Roda | Meteoro | 9 t depois | **garantido** (sobram 5 t) |

- **Pulo e esquiva** cancelam a segura e a volta de qualquer leve que acertou. Isso permite acertar, sair e esquivar.
- **Nenhum golpe cancela o próprio preparo**, a não ser a finta do pesado.

**Rotas que o jogador vai descobrir:**
1. Cutucão → Batida → Revés: 11%, lança médio. É o básico.
2. Cutucão → Batida → **Marretada (Emenda)**: 20%, lança forte e gasta o pesado. É o prazer de trocar leve por pesado.
3. Rasteira → Gancho → pulo → Roda → Meteoro → quica. Começa garantido e vira leitura no ar.
4. Aríete de longe, depois perseguição.
5. Pilão em quem está embaixo, mais a onda que levanta quem está perto.

## 5. Proteções: sempre há saída (regra do Derruba v2 mantida)
1. **No máximo 3 acertos garantidos.** Do 3º acerto seguido em diante, o alvo fica só 4 t preso e recupera a esquiva
   aérea. "Seguido" = sem o alvo recuperar o controle (quique e arremesso contam como sem controle).
2. **Ser lançado devolve a esquiva aérea.** Quem voa sempre tem uma saída.
3. **Silhueta de dano = relógio visível.** Quem está preso fica em silhueta creme (papel). Quando a cor volta, pode agir.
   Todo mundo vê, em 1 s, quem está preso e quando escapa.
4. **Combo garantido só começa no chão** (Sequência e Rasteira) ou com a Roda. Depois de lançar, é leitura.

## 6. Choque de marretas (aprovado)
**Quando:** os hitboxes **ativos** de dois jogadores se tocam no mesmo tick. Se no mesmo tick um acerta o corpo do
outro e também a marreta dele, **vale o choque**.

| Choque | congela | recuo (cada um) | travado | o que acontece |
|---|---|---|---|---|
| leve × leve | 6 | 240 px/s | 12 t | faísca grande + "CLANG"; ninguém leva dano; os dois voltam no mesmo tick (**recomeço justo**) |
| pesado × pesado | 10 | 520 px/s | 20 t | tela treme, marretas quicam para cima; os dois pagam a recarga inteira ("empate caro") |
| pesado × leve | 4 | — | — | **o pesado atropela**: acerta com metade do dano e do arremesso |

- Vale no chão e no ar.
- Com 3 ou 4 jogadores, o choque é só entre os dois que se tocaram.

## 7. Reações do atingido
Metade da graça da troca está aqui.

> **Design C (aprovado em 2026-12-14):** no acerto, quem apanha vira **silhueta de tinta escura por 3 ticks** (quadro de
> impacto); depois aparece o próprio desenho, **desbotado e com borda creme**, enquanto estiver preso/sem controle.
> Substitui "silhueta creme" na tabela abaixo. Os tempos não mudam.

| Reação | Quando | O que se vê | Ticks |
|---|---|---|---|
| **Encolhe** | Cutucão, Batida, Roda | silhueta creme, encolhe 2 t, treme, desliza 20–40 px, olho apertado | 14 |
| **Levantado** | Rasteira | pés saem do chão, sobe ~1 tile, silhueta | 16 |
| **Lançado** | Revés, Gancho, Aríete, Marretada | silhueta enquanto sem controle, depois cor + rastro na cor do jogador; gira se rápido; **boia no topo** (gravidade ×0,5 por 8–12 t perto do ápice) | fórmula atual |
| **Cravado → quica** | Meteoro, Pilão | desce rápido, bate, achata 3 t, quica ~1,5 tile, poeira | até o topo do quique |
| **Parede** | lançado contra parede | achata de lado 4 t e escorrega | 4 |
| **Choque** | §6 | recua com a marreta para cima, olhos girando | 12 / 20 |
| **Interrompido** | pesado cortado no preparo | já existe | — |

## 8. Efeito de cada golpe (para C2/C4)
O traço do golpe é uma forma grossa de papel e giz na trajetória da marreta, com borda na cor do jogador. Fica 8–12 t sumindo.

> **Design C (aprovado em 2026-12-14):** o traço vira um borrão de desenho animado (3 tiras na cor do jogador + miolo
> creme); a "estrela" do impacto vira **balão de quadrinho** com a palavra do golpe (Cutucão PÁ!, Batida TUM!, Revés PLAFT!,
> Emenda/Marretada CRÁS!, Pilão BUUM!, Gancho TOC!, Rasteira ZÁS!, Aríete PUF!, Roda TÓIN!, Meteoro BLAM!) + linhas de
> impacto; o pesado tem estrela amarela atrás e é maior. Choque de marretas = balão de metal "CLANG!" com faíscas.

| Golpe | Forma do traço | Impacto |
|---|---|---|
| Cutucão | faixa reta curta | estrela pequena, 4 t |
| Batida | arco curto de cima para baixo | estrela pequena |
| Revés | meia-lua horizontal grande | estrela média e lascas |
| Gancho | lua crescente de baixo para cima | estrela média e linhas para cima |
| Rasteira | faixa rente ao chão | poeira e estrela pequena |
| Aríete | rastro de corrida e linhas de velocidade | estrela média |
| Roda | disco inteiro | estrela pequena |
| Meteoro | arco para baixo e linhas verticais | estrela e poeira no quique |
| Marretada | arco enorme de trás por cima até o chão | estrela grande, rachadura, onda, tremor |
| Pilão | linhas verticais na queda | onda dos 2 lados, poeira, bloco quebrando |

**Sons:** o "pá" toca só no acerto (como hoje), e o choque tem "CLANG" próprio.

## 9. O que muda no jogo (C3, depois das fichas C2)
**Código e dados:**
- `robot.gd`:
  - golpes por tabela, com a nova fase **segura**;
  - cancelamentos e Emenda;
  - choque;
  - proteções da §5;
  - boia e quique.
- `data/golpes.json` (novo).
- O `_pick_quick` ganha **Rasteira** (▼ no chão) e **Roda** (no ar); o pesado no ar vira **Pilão**.

**Visual:** `robot_visual.gd` ganha a silhueta de dano e o traço por golpe.

**Bots e Laboratório:**
- Os bots aprendem a escolher o golpe pela posição do rival.
- O Laboratório ganha avanço tick a tick, hitbox visível, contador de combo e a frame data na tela.
- Na fase C3, a capivara entra **só com poses-chave**, para calibrarmos a sensação jogando antes do desenho final.

**Testes automáticos:**
- as 3 rotas garantidas entram;
- o 4º acerto nunca é garantido;
- choque leve × leve devolve os dois no mesmo tick;
- pesado errado fica exposto 30 t.

## 10. Próximo passo (C2)
**Fichas de coreografia dos 8 golpes** (poses-chave por tick, trajetória e hitbox, reação, efeito) **+ animatic em
bonecos-palito** das cenas de troca:
1. troca de leves com esquiva;
2. pesado errado punido com Cutucão → Batida → Emenda;
3. Rasteira → Gancho → perseguição;
4. Pilão × Gancho;
5. choque leve × leve e pesado × pesado;
6. lançado que escapa com a esquiva devolvida;
7. festa a 3, em que o terceiro interrompe a Marretada.
