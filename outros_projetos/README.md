# Outros projetos (NÃO são o Bota-Abaixo)

Pasta de guarda. O que está aqui **não faz parte do jogo Bota-Abaixo**: o projeto Godot do Bota-Abaixo continua só em
`game/`, e nada daqui é lido por ele. Os projetos ficam aqui só para não se perderem. A origem de cada um está em
`docs/RETOMADA_2026-12-14_chat_paralelo.md`.

| Pasta | O que é | Estado |
|---|---|---|
| `masmorra-dos-idiotas/` | Versão digital (Godot 4.7.1, mobile) do jogo de cartas **Masmorra dos Idiotas**: motor de regras, 24 missões, 80 recursos, 12 truques, 12 complicações, bots (6 personalidades × 3 dificuldades), multijogador local com passagem segura, laboratório de simulação com exportação CSV/JSON, interface mobile. | Jogável. `./run_tests.sh` → 78 testes, 0 falhas (conferido em 2026-12-14, já nesta pasta). |

## Masmorra dos Idiotas — o essencial
- Abrir: Godot 4.7.1 → `outros_projetos/masmorra-dos-idiotas/project.godot`.
- Testes: `GODOT=/caminho/godot ./run_tests.sh` (dentro da pasta).
- Instruções completas (celular, exportação, inserir as artes oficiais): `masmorra-dos-idiotas/README.md`.
- Regras implementadas, hipóteses a confirmar com o criador e relatório de balanceamento: `masmorra-dos-idiotas/docs/`
  (`rules.md`, `decisions.md`, `balance_report.md`, `test_report.md`, `architecture.md`).
- **Builds não estão no git:** APK de depuração, Web, Linux e Windows saem dos presets em `export_presets.cfg`
  (passo a passo no README). O APK e o zip da Web já foram entregues ao usuário em 2026-11-29.
