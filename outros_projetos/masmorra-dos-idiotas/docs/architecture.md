# Arquitetura

```
data/            fonte única de verdade (cartas, quantidades, valores, regras, bots)
core/            motor de regras (sem interface)
  card_db.gd           lê data/*.json; monta modelos e instâncias; aplica overrides do laboratório
  random_provider.gd   RNG determinístico com estado salvável
  game_engine.gd       máquina de passos, fluxo da partida, utilitários para os efeitos
  destiny_manager.gd   sorteio de papéis e passagem aos Reservas
  effect_resolver.gd   resolução TRUQUE → COMPLICAÇÃO → CONTESTAÇÃO e TODAS as interações
  scoring.gd           pontuação e desempate
  integrity.gd         cada instância em exatamente um lugar, quantidades, limites
effects/         trick_effects.gd (T01–T12), complication_effects.gd (C01–C12)
ai/              player_observation.gd, decision_engine.gd, bot_agent.gd, bot_controller.gd
simulation/      simulation_runner.gd, statistics.gd, report_exporter.gd, cli.gd
scenes/          telas (código): main_menu, setup, match, card_library, results, laboratory, rules, settings
ui/              card_view, attr_icon, player_panel, debug_panel, bar_chart, style, wood_background
tests/           testes headless (run_tests.gd) + ui_smoke.gd + ui_shots.gd
tools/           gerar_sons.py, check_scripts.gd
```

## Motor por passos
- `s` (Dictionary) é **todo** o estado: montes, mãos, Tesouros, Dívidas, aventura atual, fila de operações, decisão pendente, logs, métricas, estados dos RNGs.
- `s.queue` guarda operações `{op, h?, ...}`. `advance()` executa até alguma operação chamar `ask(...)`, que grava `s.pending = {player, type, prompt, options[], resume}`.
- `submit(player, option_id)` valida jogador e opção, empilha `resume` com a resposta e continua. **Nenhuma ação ilegal passa**: a interface só pode escolher entre as opções que o motor ofereceu.
- Salvar = `var_to_str(s)` (preserva tipos). Carregar no meio de uma decisão não repete nada, porque a decisão pendente e a fila estão no estado.
- Fases explícitas em `s.phase`: preparacao, inicio_rodada, revelacao_missao, declaracao, comprometimento, truque_antecipado, destino, intervencoes, truque_tardio, resolucao_truque, resolucao_complicacao, resolucao_contestacao, recompensas, penalidades, reposicao, encerramento_aventura, fim_partida.

## Efeitos e interações
Truques e Complicações com efeito imediato agem na sua fase; efeitos condicionais **só registram modificadores** (`adv.mods`). `effect_resolver.apply_outcome` aplica os modificadores numa ordem documentada — é o único lugar onde interações são decididas (sem condicionais espalhadas pela interface).

## Informação oculta
- Logs públicos (`s.log`) e privados (`players[p].private_log`), memória privada (`players[p].memory`) com o que cada um viu legitimamente.
- Bots recebem apenas `PlayerObservation.build(e, p)`; a requisição vai sem o contexto interno (`sanitize_request`).
- A tela da partida mostra só o que o `viewer` pode ver; no hotseat, `viewer = -1` (tela pública) entre jogadores e a tela de passagem cobre tudo.

## Laboratório
`SimulationRunner` roda partidas só de bots em lotes (a interface roda ~24 ms por quadro). As sementes geram os mesmos jogadores em A e B (comparação justa). `Statistics.compute` agrega; `ReportExporter` grava JSON/CSV. A configuração B é só `overrides` em memória: o oficial nunca é sobrescrito.

## Arte
`ui/card_view.gd` procura `res://assets/cards/<missions|resources|tricks|complications|treasures>/<ID>.png`. Se existir, mostra a imagem com a proporção preservada; se não, o placeholder identificado. Nada no motor depende da arte.

## Multiplayer em rede (futuro)
O motor já é autoritativo e serializável: um servidor pode guardar `s`, enviar a cada cliente só `PlayerObservation.build(e, p)` + a requisição sanitizada, e receber `submit(p, id)`. Não implementado nesta versão.
