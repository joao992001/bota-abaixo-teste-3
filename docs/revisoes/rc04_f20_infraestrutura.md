# RC04 · Fase 2.0 — Infraestrutura de produção de animação (2026-12-04)

Escopo: só ferramentas, testes, método e documentação. Nenhuma animação foi criada ou mudada: A, C, C2, C3 e C3.1 estão
com o sha256 congelado em `tests/anim_ref/rc04.json`, conferido pela bateria. Sem mudanças em `rig_novo.gd`, no combate,
nas hitboxes ou no controller. A C3.1 continua como referência experimental com aprovação provisória.

## 1. O que foi construído
| Peça | Arquivo | Para quê |
|---|---|---|
| Regressão na bateria | `game/tests/driver.gd` → `anim_regressao_test` (roda dentro de `--autotest`; sozinha com `--so=anim_regressao`) | integridade dos 5 arquivos de versão + telemetria byte a byte de 3 rodadas (A×C, C2×C3, C3×C3.1) no roteiro f15 (11 situações + 20 interrupções, 4191 quadros cada) |
| Referências | `tests/anim_ref/rc04.json` (sha256 das versões e das rodadas, regras dos defeitos) + `tests/anim_ref/rc04/*.csv.gz` (telemetria-ouro) | base de comparação e de diagnóstico |
| Ferramenta única | `tools/anim.py` (personagem, ação, versão, roteiro) | rodar · medir · comparar · regressao · folhas · videos · revisao · lancadores · binario |
| Lançadores | `tools/anim_lancadores.json` (lista) → `anim.py lancadores`, chamado pelo `tools/exportar.sh` (`ZIP=nome.zip` gera o pacote) | fim dos `.bat` escritos à mão com printf |
| Captura curta | `RIG04_SO="1 parado,4 corrida"` no driver (`anim.py rodar --quadros --so …`) | grava quadros só das situações pedidas (238 de 1420 no f14) |

A réplica Python (`art/src/rc04/trilha.py`, `curva_face.py`) e os scripts da F1 (`art/src/rc04/f14`, `f15`) estão
**congelados**: nada foi apagado nem reescrito. `anim.py` **importa** as medidas deles (`criterios.mede`, `e04.saidas`),
então os números são os mesmos da F1.4/F1.5. A fonte de verdade é a Godot headless.

## 2. Comandos
```
python3 tools/anim.py regressao                       # ~31 s: bateria só da animação + diagnóstico A/B/C/D (sai 1 se regrediu)
python3 tools/anim.py regressao --atualizar          # SÓ depois de mudança aprovada (regrava sha e .csv.gz; registrar o motivo)
python3 tools/anim.py rodar --a C3 --c C3.1 --roteiro f15 --saida DIR          # telemetria headless, ~11 s
python3 tools/anim.py rodar --a C3 --c C3.1 --roteiro f14 --quadros --so "1 parado" --saida DIR   # captura curta (xvfb)
python3 tools/anim.py medir DIR --pista C
python3 tools/anim.py comparar DIR:A:C3 DIR:C:C3.1 [--csv ARQ]                # DIR pode ser um .csv ou .csv.gz
python3 tools/anim.py folhas DIR:A:C3 DIR:C:C3.1 --sit "1 parado" --saida P [--escala 1 | --zoom]
python3 tools/anim.py videos DIR:A:C3 DIR:C:C3.1 --saida v.mp4 [--lento]      # --jogo DIR: escala do jogo, sem reescalar
python3 tools/anim.py revisao DIR:A:C3 DIR:C:C3.1 --sit "1 parado,4 corrida" --saida P   # pacote do revisor
ZIP=Bota-Abaixo-<marco>.zip tools/exportar.sh ; python3 tools/anim.py binario --a C3 --c C3.1
```

## 3. Cobertura dos testes de regressão
| Pedido | Como é coberto | Classe |
|---|---|---|
| Integridade dos arquivos | sha256 de `marretao*.json` (5 versões) na bateria e no `anim.py` | A |
| Sincronia com o motor, quadro do contato | `acerto_N+` (N+24; carga N+47), `solta` iguais à referência, por situação | A |
| Hitstop | nº de quadros `congelado` igual | A |
| Devolução do controle, fim da animação | `motor_livre`, `anim_fim`, `cede_q`, `livre_q`, `saida_q` iguais | A |
| Cancelamentos (erro, esquiva) | as mesmas medidas + "sem acerto" (`acerto_N+ = —`) igual | A |
| Contato das mãos | `mao_px` ≤ 1,0 px onde a referência já cumpria (C3.1: 0,12) | A |
| Apoio dos pés | `pe_desl_px` ≤ 0,5 px (todas: 0,01) | A |
| Face no alvo (regra de ouro) | `face_px` ≤ ±1,0 px onde a referência já cumpria (a A, RC03b, não cumpre: é dela, cai em B) | A |
| Rotações medidas na tela | `pico_tela`, `percurso`, `corrido`, `inversao` (E04) | B / C |
| Penetração e distância ferramenta × alvo | `marreta_cong`, `marreta_volta`, `cabeca_alvo_4a7`, `saida_alvo` | B / C |
| Interrupções da recuperação | 20 casos (vira/anda/pula/esquiva × +1/+4/+7/+10/+13) dentro do f15 | A + B |
| Qualquer outra mudança | sha da telemetria inteira (38 colunas × 4191 quadros); o relatório diz quais quadros e colunas mudaram | D |

**Classes.** A = invariante exata (falhou, é regressão). B = métrica com tolerância (px ±0,5; ângulo ±1°; aceleração
±1; giro acumulado ±5°), só olhada quando a telemetria não é idêntica, porque com sha igual tudo é igual. C = defeito
conhecido com limite "não piorar" (não é meta). D = qualquer diferença de telemetria sem atualização aprovada.

**Defeitos conhecidos da C3.1 (C):** D8 cabeça–alvo ≥ 3,45 px (medido 3,50) · D2 Δω de inversão ≤ 33,5 °/q² (32,9) ·
D4 mordida ≥ −4,6 px (−4,5) · D5 saída ≤ 14 quadros (14) · D3 aceleração do corpo ≤ 22,8 (22,7). D1, D6, D7, D9 e D10
são visuais ou dependem da réplica: não têm regra numérica (continuam em `docs/pendencias_animacao.md`).

**Determinismo (provado, não suposto).** A telemetria do driver é idêntica em `--so=anim_regressao` e na bateria
completa (mesmos sha). Para isso: 120 quadros de aquecimento parado antes de gravar (sem eles os primeiros ~66 quadros
mudavam com o contexto do processo) e máximos acumulados `m_mao`/`m_desl_max` zerados depois do aquecimento. Uma rodada
avulsa (`anim.py rodar`) começa sem aquecimento: ela **não** é comparável byte a byte com o ouro da bateria (ex.: C3×C3.1
avulsa sha cea7…, na bateria 2f62…). Comparações de medida entre rodadas avulsas continuam valendo (mesmo início).

## 4. Demonstração de falha (cópia descartável)
Cópia de `game data levels audio tests tools art/src/rc04` em pasta temporária; **uma** mudança na C3.1 da cópia:
`golpes.pesado.alvo_borda` 49 → 51. `python3 tools/anim.py regressao --raiz <cópia>` → saída 1:
- bateria: FALHA "versão C3.1: arquivo intacto" e FALHA "C3xC31: telemetria idêntica" (sha 95f6… ≠ 2f62…);
- A: arquivo da versão C3.1 mudou; D: 677 quadros diferem (1º q86 "1 parado"), colunas C_juntas, C_px, C_pen_ferr…;
- B: 38 medidas fora da tolerância (ex.: alvo perto `cabeca_alvo_4a7` 3,53 → 4,31; vira +10 `saida_alvo` 16,4 → 21,4);
- C: **D8 PIOROU** (3,36 < 3,45 na corrida) e **D4 PIOROU** (−5,0 < −4,6);
- AxC e C2xC3 seguiram idênticas (a falha ficou localizada). O repositório não foi tocado.

## 5. Reprodução da F1.5 pela ferramenta
`anim.py comparar rc04/C2xC3.csv.gz:A:C2 …:C:C3 rc04/C3xC31.csv.gz:A:C3 …:C:C3.1` reproduz a tabela de interrupções
do `rc04_f15_c31.md` (ex.: vira +7: C3 63,3 °/q · 324° · cabeça–alvo 0,0 · 11 q; C3.1 25,0 · 245 · contínuo 125 ·
Δω 30 · 0,8 · 13 q; vira +13 C3.1 Δω 33 → 32,9) e confirma que a C3 medida nas duas rodadas é idêntica. Binário Linux
exportado × editor: telemetria f15 **idêntica** (2 561 169 bytes).

## 6. Comparação com o processo antigo
| Etapa | F1.x | F2.0 |
|---|---|---|
| Saber se algo quebrou | olhar vídeos/medir à mão; versões RC04 fora da bateria (MET01) | bateria + `anim.py regressao` (31 s), diagnóstico por classe |
| Medir/comparar versões | `criterios.py`, `criterios31.py`, `e04.py` chamados um a um | `medir` / `comparar` (as mesmas medidas, importadas) |
| Folhas e vídeos | script copiado por rodada (MET04) | `folhas`, `videos`, `revisao` |
| Material do revisor | folhas reduzidas, sem ampliação (MET02) | quadros integrais paginados ≤ 1600 px, ampliação 2× em mãos/ferramenta/alvo, índice de quadros, critérios, pedido pronto |
| Captura | sempre o roteiro inteiro (~1400 quadros) | captura curta só das situações pedidas |
| Pacote Windows | `.bat` com printf no `exportar.sh`, zip à mão | lista JSON + `ZIP=` (os 5 `.bat` gerados são idênticos byte a byte aos antigos) |

## 7. Formato de ação (especificação preliminar — nada implementado)
Baseado no que o motor e o pesado RC04 já fazem; a implementação será avaliada no piloto do golpe rápido.

**Executor genérico × dados.** O executor (hoje no `rig_novo.gd`, modo "chaves") lê o estado do motor por quadro
(`atk`, `atk_t`, `atk_hit`, `congelado`, `carga`, cancelamentos) e só interpola o que a ação declara. Os dados são da
ação do personagem (`data/rigs/<robo>.json → golpes.<acao>`). O executor nunca decide tempo de jogo.

```
"<acao>": {
  "modo": "chaves", "versao": "rc04",                     // compatibilidade: ações sem "modo" seguem o formato P2 (segundos)
  "relogio": "motor",                                     // quadros contados a partir de N (comando) ou do evento (+0 = acerto)
  "trechos": {                                            // 1+ trechos; cada um ancorado num estado/evento do motor
    "preparo": {"ancora": "N", "chaves": [[q, "rotulo", POSE], …], "curvas": ["suave"|"h:a:b"|"" …]},
    "acerto":  {"ancora": "acerto", "chaves": …, "curvas": …},
    "erro":    {"ancora": "fim_ativo_sem_acerto", …}      // opcional
  },
  "pose": {"pel":[x,y], "bac":…, "lomb":…, "peito":…, "cab":…, "sf":[x,y], "st":[x,y], "piv":[x,y], "ang":…},
  "curvas_por_componente": {"piv": "h:1.25:0.87", …},    // opcional; padrão = curva do trecho
  "pes": {"<trecho>": [[q, dx, dy, giro, apoiado], …]},   // opcional (ação sem passo: omitir)
  "eventos": {"contato": {"quadro": "acerto", "ik": {"max_graus":30, "soltura_q":3}, "face_no_alvo": true},
              "vfx": […], "som": […]},                    // contato opcional: ação sem ferramenta/sem contato não declara
  "carga": {"pose": POSE, "trava_q": 20, …},              // opcional: só ações com carga
  "interrupcoes": {"cancelaveis": ["esquiva","erro"], "saida": {"modo":"tela", "giro_max":25, "quadros_min":5}},
  "ciclo": false                                          // true: ação cíclica (ex.: girar), repete o trecho sem fim
}
```
Regras: número de chaves livre (não precisa de 5); IK só onde há contato declarado; parâmetros do pesado (rebote,
volta por baixo, `saida_tela`) são **opcionais** e não viram padrão; a saída para o controle sempre cede no quadro em que o
motor libera. Telemetria e roteiros servem a qualquer ação que siga o formato (`ACOES` em `anim.py`).
Compatibilidade: as versões A/C…C3.1 continuam lidas como estão (formato atual = caso particular com trechos
`preparo`/`acerto`/`erro`, `pes_chaves`, `ik_contato`, `saida_*`); conversão só quando uma ação nova precisar.

## 8. Limitações e pendências
- Só o **pesado** do **Marretão** tem referência; o golpe rápido e a locomoção ainda não (entram no piloto).
- Executado: Linux x86_64, Godot 4.7.1 (editor headless, editor com xvfb/opengl3, binário Linux exportado).
  **Não executado:** o `.exe` do Windows (sem Windows/Wine aqui); a equivalência é inferida (mesmo .pck).
- A bateria completa tem uma instabilidade **anterior** a esta fase: "Renascimento seguro cena 2" falhou em 3 rodadas
  completas com o driver novo e passou na rodada do HEAD, e passou 3/3 rodando sozinho (`--so=renascer`). Os logs
  divergem já nas partidas de bots do início (aleatoriedade sem semente), antes de qualquer código desta fase. A bateria
  final, no código entregue, passou: **724 ok, 0 falhas** (renascimento incluído).
- O ouro ocupa 1,4 MB (3 × .csv.gz). Referências visuais (imagens) não são guardadas: a imagem continua no julgamento.
- Headless não é validação visual: a ferramenta mede; a aprovação artística é da direção.

## 9. Recomendação
Próximo passo (não agora): avaliação visual breve das animações existentes do Marretão com `anim.py revisao`
(locomoção, rápido, pesado, reações), e depois o golpe rápido como piloto do formato de ação (§7), adicionando a sua
referência em `tests/anim_ref/`.
