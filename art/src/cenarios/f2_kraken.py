"""PRANCHA M12 · KRAKEN em Atlântida (pedido do usuário 2026-11-29: "ficar sondando no mapa, os tentáculos aparecendo de um
lado e outro, e de vez em quando faz uma ação que prejudica algum personagem"; escolhas: ataque CHICOTADA, revide RECUA E VOLTA).
Rodar: NODE_PATH=$(npm root -g) python3 art/src/cenarios/f2_kraken.py → art/out/fase2/perigo_kraken.png
"""
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(__file__)
sys.path.insert(0, HERE)
import f2_transicoes as v1  # noqa: E402
import f2_transicoes2 as t2  # noqa: E402
from f2_transicoes2 import tentaculo, curva, olho_kraken, faixa, legenda, robo, INK, YEL, ec, OUT, ROOT, img64  # noqa: E402

PW, PH = 440, 248
v1.PW, v1.PH = PW, PH
t2.PW, t2.PH = PW, PH


def foto():
    return v1.foto(t2.FOTO["atl"])


def q1():   # ronda
    ts = (tentaculo(curva((-10, 230), (20, 160), (10, 120), (40, 100)), 26, 7) + tentaculo(curva((PW + 10, 200), (PW - 30, 150), (PW - 10, 110), (PW - 40, 90)), 26, 7)
          + tentaculo(curva((250, PH + 10), (240, 210), (280, 200), (270, 180)), 20, 6))
    return foto() + ts + faixa("RONDANDO", cor="#7a2a4a") + legenda("tentáculos aparecem e somem pelas bordas e pelo vão do fundo")


def q2():   # aviso: sombra comprida na laje
    laje_y = 120
    sombra = f'<rect x="150" y="{laje_y - 6}" width="170" height="10" rx="5" fill="#d42035" opacity="0.75"/>'
    ergue = tentaculo(curva((PW + 10, 210), (PW - 20, 60), (PW - 120, -10), (240, 20)), 30, 8)
    assusta = robo("marretao", "esquiva", "#4f86d9", 210, laje_y - 4, s=0.34) + robo("picareta", "parado", "#5cc45c", 280, laje_y - 4, s=0.34)
    return foto() + sombra + ergue + assusta + faixa("AVISO ~1,5 s", cor="#d42035") + legenda("o tentáculo se ergue alto; SOMBRA VERMELHA na laje que vai apanhar")


def q3():   # chicotada
    laje_y = 120
    bate = tentaculo(curva((PW + 10, 210), (PW - 40, 60), (300, 70), (170, laje_y - 4)), 34, 10)
    estrela = f'<path d="M230,{laje_y - 10} l10,-26 l8,24 l26,-6 l-18,18 l18,18 l-26,-4 l-8,24 l-10,-26 l-24,6 Z" fill="{YEL}" stroke="{INK}" stroke-width="3"/>'
    racha = f'<path d="M200,{laje_y + 2} l10,10 l-6,8 l12,10" stroke="{INK}" stroke-width="3" fill="none"/>'
    voam = (robo("marretao", "esquiva", "#4f86d9", 120, 70, s=0.34, rot=-40) + robo("picareta", "esquiva", "#5cc45c", 340, 60, s=0.34, rot=40)
            + v1.arco(200, 110, 110, 70, 30) + v1.arco(280, 110, 350, 60, 30))
    return foto() + bate + estrela + racha + voam + faixa("CHICOTADA!", cor="#7a2a4a") + legenda("bate na laje inteira: empurra todos dela para os lados e racha a laje")


def q4():   # revide
    recua = tentaculo(curva((PW + 10, 220), (PW - 30, 160), (PW - 90, 150), (PW - 120, 120)), 30, 8)
    marreta = robo("britadeira", "pesado_golpe", "#f2c84b", 300, 140, s=0.36, flip=True)
    vermelho = f'<circle cx="{PW - 115}" cy="120" r="22" fill="#ff5a3c" opacity="0.45"/>'
    return (foto() + recua + vermelho + marreta + olho_kraken(PW - 40, PH - 20, 0.7)
            + faixa("RECUA!", cor="#3f9e55") + legenda("marretada no tentáculo: solta, fica vermelho e some por um tempo"))


def quadro(x, y, corpo, n, titulo, sub):
    return v1.quadro(x, y, corpo, n, titulo, sub)


def prancha():
    W, H = ec.W, ec.H
    b = [f'<rect width="{W}" height="{H}" fill="#f6eedb"/>']
    b.append(ec.chunk(460, 16, 1000, 84, YEL, 16, 6, 8) + ec.T(960, 74, "M12 · KRAKEN EM ATLÂNTIDA", 40))
    qs = [(q1(), "RONDA", "o tempo todo, sem dano"), (q2(), "AVISO", "sombra vermelha na laje"),
          (q3(), "CHICOTADA", "empurra todos + racha"), (q4(), "REVIDE", "marretada: recua e volta depois")]
    y = 160
    for i, (corpo, tt, sub) in enumerate(qs):
        x = 34 + 6 + i * (PW + 30)
        b.append(quadro(x, y, corpo, i + 1, tt, sub))
        if i < 3:
            b.append(v1.seta(x + PW + 4, y + PH / 2, x + PW + 28, y + PH / 2, YEL, 5))
    n = ec.notes("M12 Kraken (último perigo de Atlântida)", [
        ("APROVADO", "Ataque: CHICOTADA. Revide: marretada no tentáculo → recua e volta (como o tubarão)."),
        ("PROPOSTA", "Ataca a cada ~14 s a laje com mais gente em cima; aviso 1,5 s; dano de golpe médio."),
        ("PROPOSTA", "Ronda: 1–2 tentáculos visíveis pelas bordas/vão, sem dano (só leitura e clima)."),
        ("DECIDIR", "Aprovar a prancha (ou ajustar por quadro 1–4)."),
    ])
    return ec.page(f'<g>{"".join(b)}</g>', n)


def main():
    v1.IMG[t2.FOTO["atl"]] = img64(t2.FOTO["atl"])
    tmp = tempfile.mkdtemp(prefix="f2_kraken_")
    p = os.path.join(tmp, "perigo_kraken.svg")
    open(p, "w").write(prancha())
    png = os.path.join(OUT, "perigo_kraken.png")
    jp = os.path.join(tmp, "jobs.json")
    json.dump([{"svg": p, "png": png, "w": ec.W, "h": ec.H + ec.NOTES_H, "scale": 1}], open(jp, "w"))
    subprocess.run(["node", os.path.join(ROOT, "tools/render_svg.js"), jp], check=True)
    print(png)


if __name__ == "__main__":
    main()
