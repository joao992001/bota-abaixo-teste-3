#!/bin/bash
# Gera o jogo para quem não tem Godot: out/build/windows/Bota-Abaixo.exe (um arquivo só, com ícone),
# out/build/linux/Bota-Abaixo.x86_64 e o instalador out/Instalar-Bota-Abaixo.exe (NSIS).
# Use a MESMA versão da Godot do editor (4.5+: controles via SDL3; DualShock/DualSense funcionam):
#   GODOT=/caminho/do/godot-4.7.1 tools/exportar.sh
# Exporta numa cópia temporária do projeto (a Godot não reescreve os arquivos do repositório).
set -e
GODOT="${GODOT:-godot}"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
cd "$ROOT"
tar --exclude=./game/.godot --exclude=./out --exclude=./.git --exclude='*.zip' --exclude=./art/out -cf - . | tar -xf - -C "$TMP"
# mapas e regras ficam fora do projeto Godot: vão para dentro só na cópia
cp -r data "$TMP/game/data"
cp -r levels "$TMP/game/levels"
mkdir -p out/build/windows out/build/linux
"$GODOT" --headless --path "$TMP/game" --import > /dev/null 2>&1 || true
"$GODOT" --headless --path "$TMP/game" --import > /dev/null 2>&1 || true
"$GODOT" --headless --path "$TMP/game" --export-release "Windows" "$ROOT/out/build/windows/Bota-Abaixo.exe"
"$GODOT" --headless --path "$TMP/game" --export-release "Linux" "$ROOT/out/build/linux/Bota-Abaixo.x86_64"
# RC03: demonstração CONTROLÁVEL do rig experimental (laboratório isolado; teclado ou controle comanda as 2 pistas)
printf '@echo off\r\nrem Laboratorio do rig (RC03b): Marretao ANTERIOR x NOVO, mesmos comandos.\r\nrem controle do jogador 1 (segure o pesado = carga); 8 leva soco, 9 arremesso; 1 juntas, 2 lento, 4 recomeca, 5 pausa, 6 quadro a quadro, 7 troca a tela, ESC sai\r\nstart "" "%%~dp0Bota-Abaixo.exe" -- --rig-lab\r\n' > out/build/windows/Laboratorio-do-Rig.bat
# RC04: experimento A×C da marretada pesada CONTROLÁVEL (o robô golpeia de verdade; A = RC03b, C = RC04)
printf '@echo off\r\nrem RC04: Marretao A (RC03b) x C (RC04) ou C2 (RC04 so tempo), marretada pesada no relogio do motor.\r\nrem controle do jogador 1 (segure o pesado = carga); 0 troca o alvo (62 px, 44 px, sem acerto); 2 lento, 3 troca C/C2, 4 recomeca, 5 pausa, 6 quadro a quadro, 7 depuracao, ESC sai\r\nstart "" "%%~dp0Bota-Abaixo.exe" -- --rig04\r\n' > out/build/windows/RC04-Marretada-AxC.bat
# RC04 F1.4: C2 (esquerda) × C3 (direita), experimental e CONTROLÁVEL (a versão de cada pista vem do ambiente)
printf '@echo off\r\nrem RC04 F1.4: Marretao C2 (esquerda) x C3 (direita), marretada pesada no relogio do motor.\r\nrem controle do jogador 1 (segure o pesado = carga); 0 troca o alvo (62 imovel, 44 imovel, 62 recua, 62 quebra, sem acerto); V efeitos do jogo\r\nrem 2 lento, 3 troca a versao da direita (C/C2/C3), 4 recomeca, 5 pausa, 6 quadro a quadro, 7 tela (limpa, depuracao, so C3 na escala do jogo), ESC sai\r\nset RIG04_A=marretao_rc04c2\r\nset RIG04_C=marretao_rc04c3\r\nstart "" "%%~dp0Bota-Abaixo.exe" -- --rig04\r\n' > out/build/windows/RC04-F14-C2xC3.bat
# RC04 F1.5: C3 (esquerda) × C3.1 (direita), experimental e CONTROLÁVEL (a C3.1 NÃO substitui a oficial)
printf '@echo off\r\nrem RC04 F1.5: Marretao C3 (esquerda) x C3.1 (direita), marretada pesada no relogio do motor.\r\nrem controle do jogador 1 (segure o pesado = carga); 0 troca o alvo (62 imovel, 44 imovel, 62 recua, 62 quebra, sem acerto); V efeitos do jogo\r\nrem 2 lento, 3 troca a versao da direita (C/C2/C3/C3.1), 4 recomeca, 5 pausa, 6 quadro a quadro, 7 tela (limpa, depuracao, so a direita na escala do jogo), ESC sai\r\nset RIG04_A=marretao_rc04c3\r\nset RIG04_C=marretao_rc04c31\r\nstart "" "%%~dp0Bota-Abaixo.exe" -- --rig04\r\n' > out/build/windows/RC04-F15-C3xC31.bat
printf '@echo off\r\nrem RC04 F1.5: Marretao C2 (esquerda) x C3.1 (direita); mesmos comandos do RC04-F15-C3xC31.bat\r\nset RIG04_A=marretao_rc04c2\r\nset RIG04_C=marretao_rc04c31\r\nstart "" "%%~dp0Bota-Abaixo.exe" -- --rig04\r\n' > out/build/windows/RC04-F15-C2xC31.bat
if command -v makensis > /dev/null; then
	makensis -V2 tools/instalador.nsi
fi
ls -la out/build/windows out/build/linux out/*.exe 2>/dev/null || true
