"""Tira de quadros de um vídeo gravado da arena, recortada em volta do P1, para OLHAR antes de entregar.

Uso: python3 tools/tira_quadros.py VIDEO.avi SAIDA.png TICKS FOLHA.jsonl
  TICKS = "167,169,171" (ticks do jogo; o quadro do vídeo é tick − 1)
  FOLHA = a folha do P1 gravada com -- --folha=FOLHA.jsonl na MESMA demo (dá a pose e onde o quadril está na tela)
O vídeo tem de ser o de --write-movie com --resolution 1920x1080 (sai 1280×720). Corta 300×260 em volta do quadril,
escreve "tick pose" no canto e junta 4 por linha. Criado na ação 7 (2026-12-17), usado em todas as entregas de vídeo.
"""
import json
import os
import subprocess
import sys
import tempfile

avi, saida, ticks, folha = sys.argv[1], sys.argv[2], [int(t) for t in sys.argv[3].split(",")], sys.argv[4]
FONTE = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
rows = {}
for linha in open(folha):
    d = json.loads(linha)
    rows[d["t"]] = d
tmp = tempfile.mkdtemp()
outs = []
for t in ticks:
    q = rows[t]["tela"]["quadril"]
    x, y = q[0] * 2 / 3, q[1] * 2 / 3
    cx, cy = int(max(0, min(1280 - 300, x - 150))), int(max(0, min(720 - 260, y - 170)))
    o = os.path.join(tmp, f"c_{t}.png")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", avi, "-vf",
                    f"select=eq(n\\,{t - 1}),crop=300:260:{cx}:{cy},drawtext=fontfile={FONTE}:"
                    f"text='{t} {rows[t]['pose']}':x=4:y=4:fontsize=14:box=1:boxcolor=white",
                    "-vframes", "1", o], check=True)
    outs.append(o)
n, cols = len(outs), 4
args = []
for o in outs:
    args += ["-i", o]
fc = "".join(f"[{i}:v]" for i in range(n)) + f"xstack=inputs={n}:layout=" + "|".join(
    f"{(i % cols) * 300}_{(i // cols) * 260}" for i in range(n)) + ":fill=white"
subprocess.run(["ffmpeg", "-loglevel", "error", "-y"] + args + ["-filter_complex", fc, saida], check=True)
for o in outs:
    os.remove(o)
print("ok:", saida)
