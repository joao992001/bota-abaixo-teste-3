# Regras implementadas (V1.0)

Fonte: documento mestre V1.0. Quantidades, nomes, atributos e valores vêm de `data/*.json`. Itens marcados **HIPÓTESE** estão em `data/rules_config.json` e aparecem como “regras experimentais” quando alterados.

## Componentes
- 24 Missões (1 cópia), 136 Ações (80 Recursos = 10 por atributo, 28 Truques, 28 Complicações), 60 Tesouros (17/17/13/8/5 de +1 a +5, **HIPÓTESE**), Dívidas como registros com origem.
- Destino para N jogadores: entre os N−1 adversários, 1 Sabotador, 1 Contestador, N−3 Reservas; novo sorteio a cada aventura.

## Preparação
Participantes → primeiro aventureiro sorteado → ordem da mesa → embaralhar Missões, Ações e Tesouros → 5 Ações e 1 Tesouro para cada → Dívidas zeradas. 4 rodadas; cada jogador é aventureiro uma vez por rodada (12/16/20/24 aventuras). Missões não se repetem.

## Aventura
1. Revelação da Missão (pública).
2. Declaração de **um** atributo aceito (pública, sem verificação).
3. Comprometimento de uma carta virada para baixo (pode ser blefe).
4. Truque antecipado opcional, virado para baixo (só Truques verdadeiros).
5. Destino (sorteio, **HIPÓTESE** de momento: após o comprometimento).
6. Intervenções em ordem de mesa. Sabotador precisa de Complicação; Contestador precisa de Tesouro. Recusa → próximo Reserva elegível; cada Reserva no máximo 1 papel (**HIPÓTESE**). Limites absolutos: 1 Complicação, 1 Contestação, 1 Truque.
7. Sabotagem: Complicação aberta, efeito só na Resolução.
8. Contestação: Tesouro apostado separado, valor secreto.
9. Truque tardio (se não usou antes), aberto.
10. Resolução: **TRUQUE → COMPLICAÇÃO → CONTESTAÇÃO**, depois resultado, recompensas/penalidades, aposta, Recurso, descartes, reposição até 5, Missão descartada, papéis encerrados.

## Contestação
- **A** sem Contestação: sucesso, carta oculta volta à mão (exceto C10). Blefe não contestado vale.
- **B** verdadeira: sucesso; Contestador perde a aposta (volta ao monte).
- **C** falsa: fracasso, penalidade; Contestador recupera a aposta + 1 Tesouro.
- **D** anulada (T10): aposta volta, sem recompensa de Contestação, carta oculta, resolve como sem Contestação; Dívida da Missão para o aventureiro.
- Recurso após Contestação efetiva: descartado (**HIPÓTESE**). Nunca descartado duas vezes.

## Recompensas e penalidades
- Sucesso: compra os Tesouros da Missão ± modificadores (mínimo 0; sucesso com 0 continua sucesso).
- Fracasso: perde os Tesouros da Missão; sem Tesouros, recebe a Dívida da Missão. Insuficientes: perde só os que tem (**HIPÓTESE**). O dono escolhe quais (**HIPÓTESE**). Devolvidos são reembaralhados (**HIPÓTESE**).
- Dívidas de efeitos (T10, C06) valem mesmo com Tesouros. Dívida individual ≤ 5.
- Monte de Tesouros vazio: distribui só o que existe e registra.

## Interações (implementadas em `core/effect_resolver.gd`)
| Combinação | Resultado |
|---|---|
| T05 × qualquer C | Complicação anulada (ainda descartada) |
| T03 × C03 | T03 troca primeiro; depois C03 troca aleatoriamente (excluindo a carta que estava comprometida) |
| T10 × C06 | Dívida da Missão (T10) + Dívida −1 (C06), separadas |
| T07 × C04 | +1 − 1, nunca negativa |
| T04 × C01 | C01 não recria a penalidade anulada (**HIPÓTESE**) |
| T06 × C01 | base − 1 + 1 (**HIPÓTESE**) |
| T11 × C07 | sem o Tesouro normal; C07 ainda dá o seu (**HIPÓTESE**) |
| T09 × C11 | T09 primeiro; C11 escolhe entre os Tesouros que ficaram |
| C10 sem Contestação | Recurso descartado sem ser revelado |
| T12 × C02 | C02 descarta na hora; T12 acontece na reposição e conta como parte dela |
| T08 | soma +1 à recompensa só com Contestação efetiva e declaração comprovada (**HIPÓTESE**: entra na recompensa, logo sofre C04/T09/C11) |

## Fim
Após 4 rodadas, todos os Tesouros são revelados. Pontuação = soma dos Tesouros − soma das Dívidas (pode ser negativa). Desempate: pontuação, quantidade de Tesouros, vitória compartilhada (**HIPÓTESE**).

## Mecânicas antigas NÃO usadas
Disputa por lances, declaração de múltiplos atributos, dez rodadas, acúmulo de cartas na mão.
