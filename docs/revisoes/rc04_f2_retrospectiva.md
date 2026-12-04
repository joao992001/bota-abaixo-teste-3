# RC04 — Retrospectiva da Fase 1 e proposta da Fase 2 (metodologia de animação)

Data: 2026-12-04 · sessão 018QUPBQj4sLX3w64QQJCiVt.
Documento de diagnóstico e proposta. **Nada foi refatorado, produzido ou integrado ao jogo nesta atividade.**

**Decisão da direção (2026-12-04):**
- A RC04 Fase 1 está encerrada.
- A C3.1 (`data/rigs/marretao_rc04c31.json`) é a referência experimental da marretada pesada do Marretão, com aprovação
  provisória e ressalvas. Essa aprovação não significa que todos os critérios artísticos foram atingidos.
- Não iniciar a C3.2 e não substituir a animação oficial.
- Parecer, rubrica e D1–D10 ficam preservados em `docs/revisoes/rc04_f15_c31.md`.
- Pendências: `docs/pendencias_animacao.md`.

---

## 1. Retrospectiva da RC04 Fase 1

### Linha do tempo
São 7 rodadas em 2 dias (2026-12-03 e 2026-12-04), ~34 commits, uma única ação: a marretada pesada.

| Rodada | O que foi feito | Resultado | Registro |
|---|---|---|---|
| F0 | Auditoria; mediu o relógio real do motor (input, N+24, hitstop); estudou referências e GBot | Descobriu que a animação tinha relógio próprio, fora de sincronia com o golpe | `rc04_marretada.md` |
| F1 | Versão C: pose por quadro no relógio do motor + IK só de contato; A × C lado a lado | A 20/40, C 26/40 | `rc04_marretada.md` |
| F1.1 | C2: só o tempo (sem pausa, descida em 6 quadros) | Aprovada como base de tempo, não de forma | `rc04_marretada.md` |
| F1.2 | 3 propostas (P01–P03) × 10 momentos, estáticas, na réplica Python | P03 escolhida como base | `rc04_f12_poses.md` |
| F1.3 | P04, impactos I01–I03, viseira, pés, microtestes T01–T03 | I01 + geometria oficial; "volta contra alvo parado" vista como problema estrutural | `rc04_f13_sintese.md` |
| F1.4 | C3 no motor; 11 situações C2 × C3 | Do N+0 ao contato, melhor que a C2; volta com tranco em +1, laço de 270°, molinete | `rc04_f14_c3.md` |
| F1.5 | C3.1: rebote, volta R02, saída na tela; 20 interrupções | Selecionada, com D1–D10 | `rc04_f15_c31.md` |

### O que de fato fez a animação evoluir
1. **O relógio do motor como única fonte de tempo (F0/F1).** Foi a mudança de maior efeito. Antes dela, nenhum ajuste
   de pose acertava o contato; depois, o contato ficou idêntico em todas as versões.
2. **Telemetria quadro a quadro com roteiro determinístico.** O mesmo roteiro (11 situações, depois + 20 interrupções)
   roda igual sempre. A prova de que as rodadas são comparáveis é a C3 medida idêntica em duas rodadas diferentes. Isso
   tornou barato testar hipóteses: 4 foram rejeitadas na F1.5 com números, sem discussão.
3. **A × B na mesma rodada, com as versões antigas preservadas em arquivos próprios (`rc04`, `c2`, `c3`, `c31`).**
   Nunca se perdeu uma versão; a comparação é sempre honesta.
4. **Pose escrita por quadro no espaço visível + IK só para contatos.** Resolveu a "face no alvo no quadro do acerto"
   sem deixar o IK inventar movimento.
5. **Revisão independente com rubrica.** O revisor achou o que os números não mostravam: a silhueta de +7 igual à do
   contato (D8) e a marreta erguida à frente na saída (D9).

### O que rendeu pouco para o esforço
1. **Estudo estático extenso (F1.2–F1.3).**
   - Foram 3 propostas × 10 momentos, 3 impactos, cópias B+/C−/P+, microtestes: 82 pranchas PNG em `art/out/rc04` e
     `out/estudos/rc04`, ~2.300 linhas de Python.
   - O que sobrou dele: P03 → P04 (preparo) e I01 (impacto), que é praticamente a geometria oficial.
   - O problema que dominou as duas rodadas seguintes, a **volta e a saída para o controle**, não aparece em poses
     estáticas. Ele só surgiu quando a ação inteira rodou no motor, em situações reais.
2. **Scripts copiados por rodada.**
   - `pranchas`/`folhas`/`criterios`/`exporta`/`videos` foram reescritos em f12, f13, f14 e f15: 31 arquivos, ~5.200
     linhas de Python.
   - A maior parte é a mesma ideia com outro nome de arquivo.
3. **Réplica Python do rig.**
   - Valeu na F1.2–F1.5 para busca de poses e pranchas sem a Godot: igualdade de 0,26 px no corpo e na marreta.
   - Custa manter duas implementações do mesmo rig: `trilha.py`, `c3.py`, `c31.py` × `rig_novo.gd`.
   - Já diverge nos joelhos (9 px, D7).
   - Descoberta desta fase: **a telemetria headless da Godot roda o roteiro inteiro em ~11 s**. A vantagem de velocidade
     da réplica ficou pequena.
4. **Busca local com cortes fixos (`busca31.py`).**
   - Achou a R02, mas otimizou contra o alvo "de projeto", numa só distância.
   - No motor, com alvo perto e corrida, a cabeça passa a 3,5 px (D8), e o revisor viu isso como um segundo golpe.
5. **Captura de quadros (xvfb).** Leva dezenas de minutos por rodada e foi refeita mais de uma vez porque começou antes
   do código final.

### Tentativas improdutivas (baratas, porque foram medidas rápido)
| Hipótese | Por que foi rejeitada |
|---|---|
| IK ≤ 12° (F1.5) | a face entra no alvo no acerto |
| Recuo do alvo perto em ease-out | a mordida piora |
| Teto de 15 px/q² no cotovelo | sem ganho |
| Limite de aceleração do cabo na saída | em +7 a cabeça entra no alvo |

Em todas, um problema de **posição** foi atacado com um ajuste de **tempo/curva**.

### O que poderia ter sido detectado antes
| Problema | Rodada em que apareceu | Como detectar mais cedo |
|---|---|---|
| Recuperação e saída para o controle (tranco +1, laço, molinete) | F1.4–F1.5 | rodar a ação inteira + interrupções no motor já na F1, antes do estudo de poses |
| Giro medido no espaço do robô × na tela (E04) | F1.5 | a virada do rig é um espelhamento por escala em x (`fx`); toda medida de giro tem de ser feita na tela desde o início |
| Cabeça rente ao alvo em +7 nas situações perto/corrida (D8) | revisão F1.5 | o critério media só o mínimo da volta inteira; precisa da distância por quadro em todas as situações |
| Regressão das versões experimentais | — (não acontece) | a bateria testa só o `marretao.json` (RC03b); C, C2, C3 e C3.1 ficam protegidos só por scripts rodados à mão |
| Revisor sem vídeo e com imagem reduzida | todas as revisões | o agente lê só PNG, que chega reduzido a ~2000 px; cotovelo e contato de poucos px ficaram "NÃO VERIFICADO" |

---

## 2. Conhecimentos consolidados

### A. Princípios universais (valem para qualquer robô e ação)
1. **O motor manda no tempo.**
   - Contato da animação = quadro lógico do acerto; hitstop, cancelamento e devolução do controle vêm do motor.
   - A animação nunca tem relógio próprio e nunca atrasa o controle: cede no quadro em que o motor libera.
2. **Pose por quadro no espaço visível; IK só para contato** (mãos nas pegas, pés no apoio, face no alvo no quadro do
   acerto).
3. **Regra de ouro do contato:** no quadro do acerto a face da ferramenta toca o alvo; a continuação vem depois.
4. **Depois do contato, nenhuma silhueta parecida com a de ataque.** A recuperação não pode passar rente ao alvo nem pela
   pose de antecipação, porque os outros jogadores leem isso como um novo golpe (caos legível).
5. **Giros e velocidades medidos NA TELA.** A virada projeta o rig; um limite no espaço local não vale.
6. **Objeto pesado não para nem inverte num quadro** sem uma colisão que explique a parada.
7. **Validar em situações-padrão + interrupções, no motor, deterministicamente.** Situações: parado, alvo perto, corrida,
   virada, erro, esquiva, controle, alvo reage/quebra. Interrupções: andar, virar, pular, esquivar em vários quadros.
8. **Versões em arquivos próprios, A × B na mesma rodada, base provada idêntica.**
9. **Avaliar a 1× com efeitos antes do lento**; o lento é diagnóstico, não critério.
10. **Números são filtros; a imagem decide.** Um corte que fica bom no número e ruim na imagem está errado (D8 é o
    exemplo).
11. **Resolver problema de posição com posição, não com curva de tempo** (lição das 4 hipóteses rejeitadas).

### B. Soluções específicas do Marretão (não impor aos outros robôs)
- Ferramenta: cabo de 51 px num robô de ~80 px, duas pegas (`pega1`/`pega2`), cabeça 17 × 22.
- Golpe pesado por cima, com impacto I01 (face a −17,5°), preparo P04 (costas arqueadas, mãos no alto) e joelhos fundos
  no contato.
- Volta POR BAIXO (~270°+, R02) e rebote 15/13/12°/q em +1…+3.
- `ik_contato.max_graus` 30; soltura do IK em 3 quadros.
- Saída para o controle na tela a 25°/q, em dois tempos (vira com o corpo, depois sobe pelo caminho curto).
- Linguagem corporal de peso extremo (marreta lidera a queda, corpo desce primeiro).

### C. Hipóteses experimentais ainda NÃO consolidadas
| Hipótese | Por que ainda não é regra |
|---|---|
| Saída em dois tempos (`saida_tela`) | resolve o molinete, mas gera D2/D5/D9 |
| Rebote espalhado como receita de "peso" | só foi visto num golpe e numa ferramenta |
| Busca local com cortes fixos como forma de achar curvas | depende de medir nas situações reais |
| Recuperação contra alvo imóvel × alvo que reage | a decisão de projeto continua aberta |
| `ik_solta` = 3 quadros e o teto de IK de 30° | valores do Marretão |

### Arquitetura que pode ser reaproveitada sem impor a linguagem do Marretão
| Reaproveitável (genérico, em dados) | Específico de personagem (fica no arquivo do robô) |
|---|---|
| Corpo articulado (bacia → lombar → peito → ombros → cabeça), pés ancorados, mãos presas às pegas, limites de junta (`rig_novo.gd`) | proporções, limites, molas/inércia (`corpo`, `corpo2`, `passo`) |
| Executor de ação por **chaves no relógio do motor** + curvas por parte + IK de contato + saída para o controle | as chaves, curvas, IK máx., teto de giro de cada ação |
| Telemetria, roteiros de situação/interrupção, critérios, folhas, vídeos, A × B por arquivo | a ferramenta (comprimento, pegas, massa, cabeça) |
| Rubrica, revisor, registro padrão | o estilo de movimento (peso, ritmo, exagero) |

**Ponto de atenção:**
- `rig_novo.gd` (2.599 linhas) mistura as duas colunas: as funções `_ch_*`/`_trilha_*` estão ligadas ao `golpes.pesado`.
- Há dois formatos de chave: P2, em segundos (golpe rápido, RC03), e RC04, em quadros do motor (pesado).
- Antes de um segundo robô ou de uma segunda ação no formato RC04, é preciso **um formato único de ação em quadros do
  motor**. A decisão de consolidar o esqueleto-mestre continua sendo da direção.

---

## 3. Auditoria das ferramentas e da metodologia
| Recurso | Contribuição | Custo | Veredito |
|---|---|---|---|
| Dossiês de referências (F0/F1.2) | médio: fixaram princípios (corpo lidera, cabeça atrasa) | médio | manter curto, um por **tipo** de ação, não por versão |
| Skill `direcao-animacao` | alto: concentrou regras do RC04 | baixo | atualizar com os princípios A1–A11 |
| Agente `revisor-animacao` | alto (achou D8/D9) | baixo | melhorar a entrada (ver §5) |
| Estudos de poses estáticas | baixo-médio | alto | substituir por *blocking* no motor com 5 chaves |
| Scripts por rodada (f12–f15) | médio | alto (duplicação) | unificar numa ferramenta só |
| Réplica Python | alto na busca/pranchas, até a F1.5 | alto (manter 2 rigs; D7) | **congelar**; ações novas usam a Godot headless |
| Arquitetura do rig | alta | — | separar o núcleo genérico das ações (sem refatorar agora) |
| IK de contato | alto | baixo | manter como regra |
| Telemetria `--rig04` + `telemetria.csv` | **muito alto** | baixo (11 s) | generalizar para qualquer ação |
| Laboratório da Godot (`rig_lab`) | alto: o .exe controlável é o que a direção joga | médio | manter; os .bat gerados de uma lista |
| Rubrica 0–4 | média: língua comum, mas Responsividade e Continuidade sempre "NÃO INSPECIONADO" | baixo | adicionar um passo "a direção joga o .bat" que preenche esses eixos |
| Revisão independente | alta | médio (~7 min) | 1× por rodada, com entrada melhor |
| Testes automatizados | **lacuna**: a bateria não cobre as versões RC04 | — | adicionar regressão barata (§5) |
| Exportação/validação | boa: editor × binário idênticos byte a byte | baixo | manter; zip no script |

---

## 4. Proposta de fluxo de produção simplificado (por ação)
**Meta:** 1–2 rodadas por ação, em vez de 7.

0. **Ficha da ação (½ página).**
   - Intenção.
   - Contrato do motor: quadros de entrada, contato, hitstop, cancelamento, devolução do controle.
   - Contatos (mãos, pés, face).
   - Situações de teste.
   - Princípios A1–A11 marcados como "aplica / não aplica".
1. **Blocking no motor (headless).**
   - 5 chaves (antecipação, carga, aceleração, contato, recuperação) num arquivo de versão novo.
   - Roda o roteiro-padrão + interrupções (~11 s).
   - Gera o relatório de critérios e a **tira 1× com efeitos**.
   - Gate: a direção vê a tira e um vídeo curto **antes** de qualquer refino.
2. **Refino (no máximo 2 rodadas).**
   - Espaçamento, curvas e contatos.
   - A regressão automática compara com a versão anterior.
   - Uma revisão independente.
3. **Entrega.**
   - 3 vídeos-padrão: lado a lado 60 q/s, lento diagnóstico, 1× com efeitos.
   - .bat controlável.
   - Registro curto pelo modelo da rubrica.
   - Pendências no registro único.

Os quadros (xvfb) só se capturam **uma vez**, com o código final da rodada. Durante o trabalho basta telemetria headless.

---

## 5. Ferramentas e automação: diagnóstico e propostas (nada implementado)
| # | Proposta | Substitui | Esforço |
|---|---|---|---|
| T1 | `tools/anim.py` único: `medir`, `comparar`, `folhas`, `videos`, `interrupcoes`, parametrizado por arquivo de rig, ação e roteiro | `criterios*`, `folhas*`, `videos31`, `e04` de f14/f15 | 1 sessão |
| T2 | Roteiro-padrão genérico por ação no driver (situações + interrupções em +k quadros), não só o pesado | `rig04_frames` específico | parte da T1 |
| T3 | **Teste de regressão na bateria:** cada arquivo de rig experimental roda o roteiro headless e verifica invariantes (veja abaixo) | nada (lacuna) | ½ sessão |
| T4 | **Telemetria de referência** (gold) da versão aprovada, comparada byte a byte, com um relatório do que mudou | conferência à mão | junto da T3 |
| T5 | Pranchas para o revisor: quadros do motor em resolução cheia + recortes ampliados (mãos/cotovelo, face × alvo) + quadros extraídos do vídeo | folhas reduzidas | parte da T1 |
| T6 | Modelo fixo de pedido ao revisor e de registro (rubrica, D-numerados) | texto montado a cada vez | baixo |
| T7 | Lista de experimentos em dados → `exportar.sh` gera os .bat e o zip | editar o script a cada fase | baixo |
| T8 | Blocking por chaves direto no JSON da versão, com a Godot headless como avaliador | réplica Python para ações novas | sem custo extra |

Invariantes da T3: contato no quadro do motor, face ≤ x px, mãos nas pegas, pés sem deslizar, giro na tela ≤ teto,
cabeça–alvo depois do contato ≥ margem e base idêntica.

**O que não automatizar:** a decisão artística. O revisor e a direção continuam no fim de cada rodada.

---

## 6. Inventário das animações do Marretão

### Onde as animações existem hoje
- **Jogo oficial:** `game/player/robot_visual.gd` (2.077 linhas). Animação procedural por recorte, **a mesma para os 5
  robôs**. Não foi mexida em toda a RC03/RC04.
- **Laboratório:** `game/player/rig/rig_novo.gd` com `data/rigs/marretao*.json`.
  - Base de locomoção: `marretao.json` (RC03b).
  - Pesado: arquivos `rc04*`.
- **Nada do laboratório está no jogo.**

| Movimento | Jogo (oficial) | Laboratório | Estado / lacuna |
|---|---|---|---|
| Guarda | sim (comum) | sim (RC03b; a "guarda viva" é a pose de chegada da C3.1) | nunca avaliada isoladamente; é a base de todas as transições |
| Locomoção / corrida | sim | sim (RC03b: passos com pé ancorado, sem deslizar, marreta quica) | RC03b **sem avaliação formal da direção** (a RC04 passou na frente) |
| Frenagem | sim | sim (`agacha_freio`, peito à frente) | idem |
| Mudança de direção | sim (espelho) | sim, em camadas; mas é espelhamento por escala em x | **limitação estrutural**: "cartão achatado" + projeção (raiz do E04/D9) |
| Salto | sim | sim (`ar_encolhe`, pernas no ar) | RC03b, sem avaliação |
| Queda | sim | sim | idem |
| Aterrissagem | sim | sim (`pouso_*`) | idem |
| Esquiva | sim (comum) | **não tem animação própria**: só cancela/mistura para a locomoção | ausente no laboratório |
| Ataque rápido | sim | sim (formato P2, chaves em segundos, RC03) | não passou pelo método RC04 (relógio do motor, contato N+2) |
| Ataque pesado | sim | **C3.1** (referência experimental, aprovação provisória) | D1–D10 |
| Ataque carregado | sim | sim (pose presa em N+20, solta 3 q depois; C3/C3.1) | só verificado na "3 carregado"; carga longa e cancelamento não testados |
| Erro de ataque | sim | sim (ramo `erro` da C3) | igual à C3; não revisado na F1.5 |
| Reação a dano / arremesso | sim | sim (`reacoes.leve`, `arremesso`, RC03) | anterior ao relógio do motor; não revisado |
| Transições | — | golpe cancelado → mistura; saída para o controle (C3.1) | não há matriz de transições testada (só saídas do pesado) |

### Dependências
- A **guarda** é a origem e o destino de tudo.
- A **locomoção e a virada** definem como as ações são interrompidas. A limitação da virada afeta todas as saídas.
- **Rápido, carregado e erro** reusam o executor de chaves.
- **Esquiva e reações** dependem do formato único de ação.
- As **transições** dependem de todas as anteriores.

### Sequência racional
1. Guarda.
2. Golpe rápido, como piloto do fluxo novo: é a ação mais usada em combate, curta e com contato em N+2.
3. Erro e carregado, que reaproveitam a C3.1.
4. Locomoção, frenagem e virada (avaliar a RC03b antes de reconstruir).
5. Salto, queda e pouso (idem).
6. Esquiva, que é nova.
7. Reações.
8. Matriz de transições.

**Não é preciso reconstruir tudo:** locomoção, salto e pouso da RC03b podem estar suficientes. A direção julga com o .bat
antes de qualquer trabalho.

---

## 7. Débitos técnicos e artísticos
Os D1–D10 foram classificados em `docs/pendencias_animacao.md`, sem tentativa de resolução. Resumo das prioridades:
- **P1:** D8 (silhueta de +7 = contato; legibilidade).
- **P2:** D2 e D9 (saídas: inversão seca, marreta à frente).
- **P3:** D1 e D5.
- **P4:** D3, D4 e D10.
- **P5:** D6 e D7 (aceitos).

D8 e D2 têm a mesma raiz (a passagem rente ao alvo em +5…+9). Uma intervenção resolve as duas.

---

## 8. Cronograma proposto da RC04 Fase 2 (em sessões; cada etapa termina com avaliação da direção)
| Etapa | Conteúdo | Sessões | Saída |
|---|---|---|---|
| F2.0 | Ferramentas mínimas: T1 + T2 + T3/T4 + T6 + T7, sem mexer em animação | 1 | regressão das versões RC04 na bateria; uma ferramenta de medição |
| F2.1 | Piloto do fluxo: golpe rápido do Marretão (ficha → blocking → ≤ 2 refinos) | 1–2 | rápido no relógio do motor + medida do esforço real do fluxo |
| F2.2 | Guarda + avaliação da RC03b (locomoção, frenagem, virada, salto, pouso) com a direção jogando o .bat | 1 | lista do que fica e do que refazer |
| F2.3 | Erro + carregado (reuso da C3.1) e esquiva (nova) | 1–2 | ações no formato único |
| F2.4 | Reações + matriz de transições | 1–2 | transições testadas por roteiro |
| F2.5 | Decisão da direção: integrar o Marretão do laboratório no jogo? Generalizar o núcleo para um 2º robô? | — | decisão |

As pendências D1–D10 entram onde a ação relacionada for tocada (D8/D2 se o pesado for reaberto), nunca em rodada
isolada.

---

## 9. Recomendação da próxima atividade
**Fazer a F2.0 (ferramentas mínimas) e, em seguida, o piloto F2.1 com o golpe rápido.**

Por quê:
- **Hoje nada impede uma regressão silenciosa das versões RC04.** A bateria não as cobre, e um teste headless custa
  segundos.
- **Antes de produzir outra ação, convém ter UMA ferramenta de medição/folhas/vídeos.** Sem ela, a rodada seguinte
  copiaria pela quinta vez os scripts por fase.
- **O golpe rápido é o melhor piloto:**
  - é curto (contato em N+2);
  - é o mais frequente no jogo;
  - já existe no laboratório;
  - mede de verdade se o fluxo simplificado entrega em 1–2 rodadas.
- **Locomoção e reações não começam reconstruídas.** Primeiro a direção joga a RC03b no .bat e diz o que basta; isso
  evita repetir o percurso do pesado em ações que talvez já sirvam.

Fica para a direção: confirmar a F2.0 como refatoração **pequena e só de ferramentas**, sem mexer em `rig_novo.gd` nem
em animação.
