# Pendências de animação (registro único)

Abertas a partir da C3.1 (marretada pesada do Marretão, RC04 F1.5). A origem, as medidas e o parecer estão em
`docs/revisoes/rc04_f15_c31.md`. **Não resolver em rodada isolada:** cada pendência entra quando a ação relacionada for
tocada.

Legenda da prioridade: P1 = primeira a resolver quando o pesado for reaberto; P5 = aceita.

| # | Pendência | Gravidade | Jogabilidade | Visual | Depende de outras ações | Depende do combate | Prioridade |
|---|---|---|---|---|---|---|---|
| D8 | Silhueta de +7 parecida com o contato; cabeça a 3,5–6 px da face do alvo em +4…+7 | média-alta | média: os outros jogadores podem ler como 2º ataque (caos legível) | alto a 1× | não (volta própria do pesado); mesma raiz do D2 | não; a distância vem da posição do robô no acerto, que é do motor (só leitura) | **P1** |
| D2 | Inversão seca do cabo (Δω ≈ 30°/q²) ao interromper em +7 e +13 (6 de 21 casos) | média | baixa: o controle não atrasa | médio | sim: locomoção/virada (como o corpo sai); raiz comum com o D8 | não | P2 |
| D9 | Na saída: marreta erguida à frente (vira/esquiva +7) e cabeça à frente das mãos no piso (vira +10, 8 controle) | média | baixa-média: pode ler como novo preparo | médio | sim: virada (espelho por escala em x) e saída para o controle | não | P2 |
| D1 | A cabeça freia no fundo da volta (+10: 7 px/q); "girar bastão" atenuado, não resolvido | média | nula | médio (no lento) | não | não | P3 |
| D5 | Saída visual mais longa em vira/esquiva +1/+4 (10–14 quadros contra 5–6) | baixa | baixa (mais movimento depois do golpe; o controle cede no quadro 0) | baixo | sim: virada e esquiva (a esquiva não tem animação própria) | não | P3 |
| D3 | Cotovelo acelera 21–22 px/q² em +9…+11 | baixa | nula | baixo | não | não | P4 |
| D4 | Mordida em +1 com alvo perto/corrida (−4,4/−4,5 px) | baixa | nula (coberta pelo efeito do acerto) | baixo | não | parcial: a posição de contato vem do motor | P4 |
| D10 | Tronco balança em +9…+12 (herdado da C3) | baixa | nula | baixo | não | não | P4 |
| D6 | Giro de 34,8°/q no fundo da volta (+9) | baixa | nula | baixo | não | não | P5 (aceito como peso) |
| D7 | Joelhos da réplica Python a até 9,2 px do motor | só ferramenta | nula | nula | não | não | P5 (some se a réplica for congelada) |

## Pendências de método (da retrospectiva da Fase 1)
Renomeadas de M1–M4 para **MET01–MET04** (F2.0) para não confundir com o M2 do combate.

| # | Pendência | Prioridade | Estado (F2.0, `docs/revisoes/rc04_f20_infraestrutura.md`) |
|---|---|---|---|
| MET01 | A bateria não testava as versões RC04 (C, C2, C3, C3.1): regressão possível sem aviso | — | **RESOLVIDA**: `anim_regressao_test` na bateria + `tools/anim.py regressao` (telemetria-ouro, invariantes, defeitos conhecidos) |
| MET02 | O revisor não via vídeo e recebia folhas reduzidas: cotovelo e contatos finos ficavam "NÃO VERIFICADO" | P3 | **PARCIAL**: `anim.py revisao` dá quadros integrais paginados e ampliação 2× de mãos/ferramenta/alvo; o revisor continua sem assistir vídeo (limite da ferramenta dele) |
| MET03 | Dois formatos de chave (P2 em segundos, RC04 em quadros do motor) | P2 (no piloto do golpe rápido) | **ESPECIFICADA**: formato único em quadros do motor (§7 do registro F2.0); implementação só no piloto |
| MET04 | Scripts de medição/folhas/vídeos copiados por rodada | — | **RESOLVIDA**: `tools/anim.py` (os scripts da F1 ficam congelados e são importados) |

Os defeitos D1–D10 **não** foram corrigidos na F2.0. D2, D3, D4, D5 e D8 passaram a ter limite "não piorar" na
regressão (`tests/anim_ref/rc04.json → defeitos`); D1, D6, D7, D9 e D10 seguem só visuais. A prioridade não mudou: D8 (P1)
abre a próxima reabertura do pesado.
