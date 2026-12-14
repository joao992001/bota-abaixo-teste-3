# Registro de decisões — Masmorra dos Idiotas (protótipo digital)

Formato: **decisão** · motivo · como reverter. “HIPÓTESE” = padrão operacional sujeito à confirmação do criador (configurável em `data/rules_config.json`, sem tocar no código).

## G0 — Auditoria do documento mestre

### Ambiguidades e casos de borda encontrados → padrão adotado

| # | Ponto do documento | Padrão adotado | Configurável |
|---|---|---|---|
| 1 | Tesouros insuficientes no fracasso (§11) | Perde só os disponíveis | `partial_loss_mode`: `lose_available` / `debt_instead` |
| 2 | Quem escolhe os Tesouros perdidos (§11) | O dono escolhe | `loss_choice`: `owner` / `random` |
| 3 | Destino do Recurso após Contestação efetiva (§10) | Descartado em qualquer resultado; sem Contestação volta à mão | `discard_committed_on_contest` |
| 4 | Comprometer Truque/Complicação como blefe (§9 F3) | Permitido; nunca comprova atributo | `allow_any_card_commit` |
| 5 | Reinserção de Tesouros devolvidos (§11) | Reembaralhar o monte | `treasure_return`: `shuffle` / `bottom` |
| 6 | Cartas não mantidas do T01 | Fundo do monte de Ações | `t01_return`: `bottom` / `shuffle` |
| 7 | Reservas (§9 F6) | Cada Reserva assume no máximo 1 papel por aventura | `reserve_max_roles` |
| 8 | “Ordem da mesa determina a sequência” (§9 F5/F6) | As ofertas seguem a ordem da mesa a partir do jogador à esquerda do aventureiro; a oportunidade recusada passa ao próximo Reserva **a partir de quem recusou** | — |
| 9 | Momento do sorteio de Destino (§9 F5) | Depois do Comprometimento e do Truque antecipado | `destiny_timing`: `after_commit` / `start` |
| 10 | Influência temporal da C12 (§15) | Vê a carta na Resolução: a informação só serve para decisões **futuras**. Sem segunda janela de Contestação. O motor conta quantas vezes a informação chegou antes/depois da Contestação | `c12_timing`: `resolution` / `immediate` (experimental) |
| 11 | Desempate (§18) | Pontuação líquida, depois quantidade de Tesouros, depois vitória compartilhada | `tiebreak` |
| 12 | Elegibilidade de Reserva | Humano sem o componente ainda recebe a oferta só com “Recusar” (para a recusa automática não revelar a mão); bots recusam automaticamente | `ask_ineligible_humans` |
| 13 | C02 — a carta descartada é mostrada? | Não (descarte oculto) | `c02_discard_visibility` |
| 14 | T08 + recompensa | O Tesouro do T08 entra na recompensa (sujeito a C04, T09 e C11) | — (HIPÓTESE, ver rules.md) |
| 15 | T09 com recompensa zero (C04) | Compra 1 e devolve 1 dos recém-recebidos → sem ganho líquido (registrado como “sem resultado”) | — |
| 16 | T12 sem espaço na mão | Sem efeito (nunca gera sexta carta) | — |
| 17 | T03/T01 — substituir é obrigatório? | O jogador pode escolher “Manter a carta comprometida” | — |
| 18 | C03 “exclui a carta originalmente comprometida” | Exclui a carta que estava comprometida no momento (que volta à mão) | — |
| 19 | T01 — onde vão as cartas da mão dadas em troca | Voltam ao monte junto com as não mantidas | — |
| 20 | T04 × C01 | C01 não recria penalidade anulada pelo T04 | HIPÓTESE |
| 21 | T06 × C01 | Aritmética: base − 1 + 1 (C01 só é bloqueada por anulação total) | HIPÓTESE |
| 22 | T11 × C07 | T11 tira o Tesouro normal do Contestador; C07 ainda dá o seu | HIPÓTESE |
| 23 | Dívida individual > 5 (§5.4) | Limitada a 5 (`max_debt_value`); o total pode passar de 5 | — |
| 24 | Mais rodadas que Missões (experimental) | Só com `reuse_missions_if_needed`; o evento é registrado nas métricas | — |
| 25 | Reposição (§7, §17) | No fim da aventura, em ordem de mesa a partir do aventureiro; C02 não repõe na hora | — |
| 26 | Monte de Ações vazio | Reembaralha todos os descartes (inclusive os ocultos); se ainda faltar, distribui o que houver e registra | — |
| 27 | Definição de “blefe” nas estatísticas | A carta comprometida **final** (após T01/T03/C03) não comprova o atributo; `bluff_initial` guarda a intenção no Comprometimento | — |

### Contradições
Nenhuma contradição bloqueante. Observações:
- Com 6 jogadores, 4 rodadas usam exatamente as 24 Missões; não há folga para partidas experimentais mais longas.
- §10 Cenário D diz que a Missão resolve “como sem Contestação” e §14 (T10) diz que a Complicação permanece válida: compatíveis — a Complicação continua a valer sobre o sucesso.

### Riscos técnicos
- Exportação Android sem acesso ao SDK oficial (`dl.google.com` bloqueado pela rede do ambiente). Mitigação: APK de depuração assinado com `apksigner` dos pacotes do Ubuntu (ver test_report.md).
- Fontes padrão sem alguns símbolos (★, ◀) na Web: substituídos por texto.

### Riscos de balanceamento (ver balance_report.md)
- Contestar com um Tesouro +1 tem valor esperado positivo quando a chance de blefe passa de ~29%: os bots contestam muito.
- Bots não substituem pessoas: o blefe social (cara de paisagem, conversa) não existe na simulação.

## Decisões de implementação
- **Motor por passos** (fila de operações + decisão pendente), 100% dados → salvar/carregar trivial e sem repetir efeitos.
- **RNG determinístico próprio** (PCG32 da Godot com estado salvo); bots têm RNG separado também salvo.
- **Dívidas como registros numéricos** com origem (§5.4).
- **Bots só recebem `ai/player_observation.gd`** (cópia limitada); teste automático verifica a cada decisão que nenhuma carta/Tesouro alheio aparece.
- **Interface construída em código** (Controls/containers), sem depender de arte; PNGs oficiais entram por ID em `assets/cards/<categoria>/<ID>.png`.
- **Sons e música sintetizados** por `tools/gerar_sons.py` (sem material de terceiros).
- **Godot 4.7.1** (a versão disponível no ambiente e a mesma usada no outro projeto do usuário).
