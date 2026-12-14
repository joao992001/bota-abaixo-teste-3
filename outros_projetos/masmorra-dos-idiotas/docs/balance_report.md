# Relatório de balanceamento (simulação com bots)

> **Atenção:** resultados de bots, não de pessoas. Associação estatística não prova causalidade, e equilíbrio entre bots não quer dizer que o jogo é divertido. Use estes números para escolher **o que testar** nos playtests humanos. Nenhuma regra oficial foi alterada.

Comando: `simulation/cli.gd -- --games 10000 --players 3-6 --difficulty misto --seed 100000`. 10.000 partidas (179.904 aventuras), **0 erros de integridade**, todas terminaram. Tempo: 297 s.

## Visão geral (configuração oficial)
| Métrica | Valor |
|---|---|
| Sucesso das Missões | 73,9% |
| Blefe (carta final não comprova) | 34,6% |
| Blefes que deram certo | 24,8% |
| Aventuras contestadas | 76,3% |
| Acerto das Contestações | 34,7% |
| Complicação jogada | 51,9% |
| Truque usado | 30,4% (13,9% antecipados) |
| Pontuação final média | 13,1 (desvio 9,0) |
| Pontuações negativas | 6,7% |
| Tesouros por jogador no fim | 5,0 (valor médio 2,75) |
| Monte de Tesouros esgotado | 0% das partidas |
| Reembaralhamento do monte de Ações | 0 por partida |
| Recuperação (último após a 1ª rodada que vence) | 8,7% |

Pontuação média por número de jogadores: 3 → 15,5 · 4 → 13,7 · 5 → 12,7 · 6 → 11,9. A distância entre o 1º e o último cresce com a mesa (16,7 → 24,1).

## Achados para levar ao playtest
1. **Contestar é barato.** Apostar um Tesouro de +1 contra o ganho esperado de ~2,45 vale a pena sempre que a chance de blefe passa de ~29%. Os bots (que apostam o menor Tesouro) contestam 76% das aventuras. A dúvida para pessoas: as Contestações vão ser tão frequentes a ponto de tirar a graça do blefe? Ideias para testar no laboratório: aposta mínima ou aposta pública do valor.
2. **Missões de 2 atributos são bem mais difíceis.** Sucesso de 63–68% com 2 atributos contra 79–86% com 3. A recompensa não compensa em M02, M04, M10, M11, M15 e M22 (ganho 1). Vale revisar ganho ou perda dessas Missões.
3. **O blefe “por estilo” perde.** O perfil Mentiroso, que blefa mesmo tendo a carta, vence 13,7% das vezes contra ~23–25% dos demais. Com tantas Contestações, blefar sem necessidade é punido. Nos bots, o blefe só compensa por necessidade.
4. **C12 na Resolução nunca influencia a Contestação atual.** Em 7.076 usos, a informação chegou 0 vezes antes da decisão de contestar. Ela serve só para decisões futuras (como o documento previa). Se a intenção for influenciar a mesa agora, teste `c12_timing = immediate`.
5. **Truques condicionais ao sucesso dominam.** T07, T08 e T09 aparecem associados a ganhos altos (+4,5 a +6,9 de saldo). T06, T11 e T12 aparecem associados a saldos negativos. Isso é viés de seleção (são jogados quando a aventura já vai fracassar), não necessariamente fraqueza.
6. **A posição na mesa parece justa.** Com 3 jogadores: 31,6% / 34,9% / 33,5%. Com 4: 23,8% / 24,8% / 27,5% / 23,8%. Não há vantagem clara para o primeiro aventureiro.
7. **Os montes sobram.** 60 Tesouros e 136 Ações nunca se esgotaram, mesmo com 6 jogadores.
8. **O líder raramente é alcançado.** Só 8,7% dos últimos colocados após a 1ª rodada vencem; com mesas de 3 a 6, o esperado por sorte seria ~20%. Vale observar nos playtests humanos se o jogo “decide cedo”.

## Comparações A/B (2.000 partidas cada, mesmas sementes)
| Variante B | Principais diferenças (B − A) |
|---|---|
| Recurso contestado **volta à mão** | Complicações jogadas 52% → 37%, Truques 30% → 24% (menos cartas circulam); sucesso +1,4 p.p. Descartar acelera o ciclo de cartas. |
| Insuficiente vira **Dívida da Missão** | Dívida por aventura 0,17 → 0,29; Dívida média por jogador −0,70 → −1,17; pontuação média −0,14. |
| **2 cópias de T10** | Contestações anuladas 1,6% → 3,1%; blefes que deram certo 24,6% → 27,5%; efeito pequeno na pontuação. |
| Destino **logo após a Missão** | Nenhuma diferença mensurável (os bots não usam essa informação na declaração; com pessoas pode mudar). |
| C12 **imediata** | Diferenças desprezíveis com os bots atuais. |

Arquivos completos (CSV/JSON por jogador, aventura, carta e Missão) são gerados pelo comando acima ou pelo botão “Exportar” do Laboratório.
