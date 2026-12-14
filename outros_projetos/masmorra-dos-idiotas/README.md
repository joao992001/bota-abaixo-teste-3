# Masmorra dos Idiotas: protótipo digital (Godot 4)

Versão digital jogável do jogo de cartas de blefe e dedução **Masmorra dos Idiotas**, feita para testar as mecânicas antes da produção física. Tudo roda offline.

- Modos: contra bots (1 humano + 2 a 5 bots), multiplayer local com passagem segura do aparelho (3 a 6 humanos), partida personalizada (qualquer mistura, inclusive só bots), laboratório de simulação (100/1.000/10.000 partidas, CSV/JSON), biblioteca de cartas, como jogar, configurações e depuração.
- Regras: todas as 24 Missões, 80 Recursos, 12 Truques (28 cartas) e 12 Complicações (28 cartas). Fonte de verdade em `data/*.json`.
- Hipóteses ainda não confirmadas ficam em `data/rules_config.json` e aparecem como **regras experimentais** quando alteradas (ver `docs/decisions.md`).

## Rodar no computador
1. Instale a **Godot 4.7** (testado na 4.7.1 stable): https://godotengine.org/download
2. Abra a Godot → *Importar* → selecione `masmorra-dos-idiotas/project.godot` → *Executar* (F5).
   A janela abre em formato de celular (450×800); dá para redimensionar e virar para paisagem.

Também há executáveis prontos, se você os tiver gerado (veja **Exportar**): `export/linux/…x86_64`, `export/windows/…exe`, `export/web/index.html`.

## Jogar no celular (Android)
1. Copie `export/android/masmorra-dos-idiotas.apk` para o celular.
2. Permita “instalar apps de fontes desconhecidas” para o app que vai abrir o arquivo, como o gerenciador de arquivos.
3. Toque no APK e instale. O APK é de **depuração**, assinado com uma chave de teste; serve para playtest, não para a loja.

Sem APK, use a versão Web: hospede a pasta `export/web/` em qualquer servidor estático (ex.: `python3 -m http.server` na pasta e abra `http://IP-do-computador:8000` no navegador do celular, na mesma rede Wi-Fi).

## Como jogar (resumo)
Cada jogador é aventureiro uma vez por rodada. O aventureiro declara um atributo aceito pela Missão e compromete uma carta virada para baixo, que **pode ser blefe**. Um Sabotador pode jogar uma Complicação e um Contestador pode apostar um Tesouro para revelar a carta. A resolução segue a ordem Truque, depois Complicação, depois Contestação. Vence quem tiver mais Tesouros menos Dívidas depois de 4 rodadas. As regras completas ficam em `docs/rules.md` e na tela “Como jogar”.

No celular: toque numa carta para ampliá-la. Se ela for uma opção válida, aparece o botão de escolha; nada é confirmado no primeiro toque. “Histórico” mostra só informações públicas, mais as suas anotações privadas.

## Inserir as artes oficiais
Salve os PNGs (1060 × 1484) com o ID da carta:
```
assets/cards/missions/M01.png … M24.png
assets/cards/resources/R01.png … R80.png
assets/cards/tricks/T01.png … T12.png
assets/cards/complications/C01.png … C12.png
```
Abra o projeto na Godot uma vez, para ela importar as imagens, e exporte de novo. Carta sem PNG continua com o placeholder; o motor não depende da arte. A proporção é preservada (`STRETCH_KEEP_ASPECT_CENTERED`).

## Testes (sem interface)
```
GODOT=/caminho/para/godot ./run_tests.sh            # 78 testes de regras, efeitos, interações, integridade, bots
godot --headless --path . -- --ui-smoke             # percorre as telas e joga partidas pela interface
godot --path . --resolution 720x1280 -- --ui-shots=/pasta   # capturas de tela
```
Relatório da última execução: `docs/test_report.md`.

## Laboratório pela linha de comando
```
godot --headless --path . --script res://simulation/cli.gd -- --games 10000 --players 3-6 --difficulty misto --out relatorios
godot --headless --path . --script res://simulation/cli.gd -- --games 2000 --compare --overrides '{"copies_override":{"T10":2}}'
```
Gera `*_resumo.json`, `*_jogadores.csv`, `*_aventuras.csv`, `*_cartas.csv` e `*_missoes.csv`. No app, a tela Laboratório faz o mesmo e exporta para a pasta de dados do usuário, cujo caminho aparece na tela. Leitura dos resultados: `docs/balance_report.md`.

## Modo de desenvolvimento
Configurações → “Modo de desenvolvimento”. Na partida aparece o botão **Depurar**, que permite:
- escolher a próxima Missão e inserir cartas;
- definir Tesouros e Dívidas e forçar papéis ou uma Contestação;
- avançar uma fase e ver o estado completo;
- voltar ao início de uma aventura.

Partidas manipuladas ficam marcadas como **MANIPULADA** no jogo e no resultado. Com o modo ligado, o Histórico também mostra as justificativas dos bots.

## Exportar
Os presets estão em `export_presets.cfg` (Android, Web, Linux, Windows). Com os modelos de exportação da 4.7.1 instalados:
```
godot --headless --path . --export-release "Web"     export/web/index.html
godot --headless --path . --export-release "Linux"   export/linux/masmorra-dos-idiotas.x86_64
godot --headless --path . --export-release "Windows" export/windows/masmorra-dos-idiotas.exe
godot --headless --path . --export-debug   "Android" export/android/masmorra-dos-idiotas.apk
```
Para o Android, a Godot precisa do caminho do SDK (com `build-tools/<versão>/apksigner` e `platform-tools/adb`), do Java 17 ou mais novo e de uma keystore, configurados em *Editor → Configurações do Editor → Exportar → Android*. Para publicar na loja, crie uma keystore de release própria.

## Estrutura
Veja `docs/architecture.md`. Resumo: `data/` (cartas e regras), `core/` (motor), `effects/`, `ai/`, `simulation/`, `scenes/` e `ui/` (interface), `tests/`, `docs/`.

## Limitações conhecidas
- **Multiplayer em dispositivos separados não está implementado.** A arquitetura está preparada: o motor é autoritativo, serializável e já gera observações por jogador.
- Arte provisória: placeholders desenhados em código.
- Bots não blefam “socialmente” (expressão, conversa); as simulações não medem diversão.
- O APK foi gerado e verificado (assinatura v2/v3), mas **não foi testado num aparelho real** neste ambiente.
- Sons e música são sintéticos e provisórios.
