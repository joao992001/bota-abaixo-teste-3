#!/usr/bin/env bash
# Roda a bateria headless. Uso: ./run_tests.sh [filtro]   (GODOT=caminho/do/binario)
cd "$(dirname "$0")"
GODOT="${GODOT:-godot}"
"$GODOT" --headless --path . --import >/dev/null 2>&1
out=$("$GODOT" --headless --path . --script res://tests/run_tests.gd -- "$@" 2>&1)
code=$?
echo "$out" | grep -v "^\s*$" | grep -v "GDScript backtrace\|^\s*\[[0-9]\]" 
if echo "$out" | grep -q "SCRIPT ERROR\|Parse Error"; then
  echo "!! Houve erros de script (ver acima)"; exit 2
fi
exit $code
