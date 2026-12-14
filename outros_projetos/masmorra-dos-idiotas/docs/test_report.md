# Relatório de testes realmente executados

Ambiente: Linux (contêiner na nuvem), **Godot 4.7.1 stable** (oficial), Java 21, Chromium (Playwright) e Xvfb. Data: 2026-11-29.

## 1. Bateria headless: `./run_tests.sh`
`godot --headless --path . --script res://tests/run_tests.gd` → **78 testes, 0 falhas, 11.085 verificações, 7,5 s** (exit code 0).

| Arquivo | Testes | Cobertura |
|---|---|---|
| test_rules.gd | 17 | declaração verdadeira/falsa com e sem Contestação; Contestador sem Tesouro; Sabotador sem Complicação; Reserva assumindo papel recusado; todos os Reservas recusando; Reserva com no máximo 1 papel; limites de 1 Truque, 1 Complicação e 1 Contestação; reposição até 5; fim após 4 rodadas (3 a 6 jogadores, Missões sem repetição); distribuição do Destino; atributo não aceito rejeitado; outro jogador não pode decidir; Truque nunca comprova |
| test_economy.gd | 9 | fracasso sem Tesouros (Dívida com origem); com Tesouros suficientes (o dono escolhe); insuficientes (`lose_available` e `debt_instead`); perda aleatória; recompensa reduzida a zero; Dívidas acumuladas e pontuação negativa; monte de Tesouros vazio; reembaralhamento das Ações; nenhum Tesouro negativo |
| test_tricks.gd | 19 | T01 a T12 com casos válidos, inválidos e “sem resultado” |
| test_complications.gd | 13 | C01 a C12 (inclui C11 com 1 Tesouro ou recompensa zero; C12 privado e com mensagem marcada como opinião) |
| test_interactions.gd | 11 | todas as interações do §16, mais a **matriz 12 × 12 × 3 cenários = 432 aventuras** (integridade, mãos com 5 cartas, resultado esperado, T10 anulando, T05 anulando) |
| test_integrity.gd | 5 | quantidades físicas; **100 partidas com decisões aleatórias** (3 a 6 jogadores); 11 variantes de regras; salvar e carregar no meio retoma de forma idêntica (sem duplicar recompensas); determinismo por semente |
| test_bots.gd | 5 | 60 partidas só de bots terminam; frequências plausíveis; **a observação de cada bot nunca contém carta ou Tesouro alheio, nem a ordem dos montes** (verificado a cada decisão); mentiroso blefa mais que honesto; justificativas só no modo dev, sem alterar o jogo |

## 2. Interface: `godot --headless --path . -- --ui-smoke`
Exit 0, **0 falhas**:
- todas as telas abrem (menu, 3 modos de configuração, biblioteca, como jogar, configurações, laboratório);
- laboratório rodou A e B e exportou;
- partida com 1 humano e 3 bots jogada **pela interface** até a tela de resultado (37 decisões humanas), incluindo salvar no meio, voltar ao menu e continuar na mesma aventura;
- hotseat com 3 humanos e 1 bot até o resultado (95 decisões, 57 passagens de aparelho). Em cada passagem, verificou que nenhuma mão e nenhum Tesouro aparecem e que ninguém está “visível”.

## 3. Capturas e revisão visual
`xvfb-run godot --path . --resolution 720x1280 -- --ui-shots=…` e `--resolution 1280x720`: abri e revisei menu, configuração, biblioteca, carta ampliada, partida (declarar, comprometer, intervenção), depuração, passagem do aparelho, resultado e laboratório, em retrato e paisagem. Defeitos encontrados e corrigidos: botões encolhidos por quebra de texto, ícone sobreposto ao texto nas cartas médias, painel de depuração mais largo que a tela, rótulos quebrando em coluna, símbolos ★/◀ ausentes na fonte da Web.

## 4. Simulação: `simulation/cli.gd`
- **10.000 partidas oficiais** (3 a 6 jogadores, dificuldade mista): 296,8 s, **0 partidas com erro de integridade**, todas terminaram.
- Comparações A/B (5 variantes × 2 × 2.000 partidas, mesmas sementes): 0 erros; resultados em `balance_report.md`.

## 5. Exportações
| Alvo | Resultado | Verificação |
|---|---|---|
| Android (APK de depuração, arm64-v8a + armeabi-v7a) | **Gerado**: `export/android/masmorra-dos-idiotas.apk` (58 MB) | `apksigner verify` → assinatura v2 e v3 válidas; `data/*.json` dentro do APK. **Não testado em aparelho real** (sem dispositivo ou emulador aqui) |
| Web (single-thread, sem COOP/COEP) | **Gerado**: `export/web/` | aberto no Chromium headless com viewport de celular (405×720): menu → configuração → partida iniciada por toques, 0 erros no console |
| Linux x86_64 | **Gerado** | executado sob Xvfb por 300 quadros, sem erro de script |
| Windows x86_64 | **Gerado** (`.exe`) | **não executado** (sem Windows aqui) |

Como o APK foi gerado: o SDK oficial (`dl.google.com`) está bloqueado pela rede deste ambiente. Usei o modo **sem Gradle** da Godot (modelo de APK pré-compilado da 4.7.1) com `apksigner`, `zipalign` e `adb` dos pacotes do Ubuntu, e uma keystore de depuração criada com `keytool`. Um APK de release para loja precisa de keystore própria e, idealmente, do SDK oficial.

## Não executado / limitações
- Teste em aparelho Android real e em navegador mobile real: **não executados**.
- Executável Windows: gerado, não executado.
- Playtest com pessoas: não realizado (fora do alcance desta sessão).
