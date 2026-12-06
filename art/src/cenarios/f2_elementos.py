"""PRANCHA A63 · ENGENHOCAS E EVENTOS DO TEMA — Cargueiro Perdido (escolhidos pelo usuário em 2026-11-29).
12 quadros de conceito (1 momento de ação cada) sobre as cenas do jogo. Fichas: docs/fases/derruba/f2_cargueiro/{spells,eventos}.md
Rodar: NODE_PATH=$(npm root -g) python3 art/src/cenarios/f2_elementos.py → art/out/fase2/elementos_tema.png
"""
import json
import math
import os
import random
import subprocess
import sys
import tempfile

HERE = os.path.dirname(__file__)
sys.path.insert(0, HERE)
import f2_transicoes as v1  # noqa: E402
import f2_transicoes2 as t2  # noqa: E402
from f2_transicoes2 import tentaculo, curva, faixa, legenda, robo, INK, YEL, ec, OUT, ROOT, img64, bolhas, raio  # noqa: E402

PW, PH = 420, 222
for m in (v1, t2):
    m.PW, m.PH = PW, PH
FOTO = t2.FOTO
AZ, VD, RS, AM = "#4f86d9", "#5cc45c", "#f06aa8", "#f2c84b"
CORDA = "#c9a46a"


def foto(k, **kw):
    return v1.foto(FOTO[k], **kw)


def veu(a=0.18, cor="#14102a"):
    return f'<rect width="{PW}" height="{PH}" fill="{cor}" opacity="{a}"/>'


def seta(x0, y0, x1, y1, cor="#ffffff", w=5):
    return v1.seta(x0, y0, x1, y1, cor, w)


def tracejado(d, cor="#ffffff", w=3):
    return f'<path d="{d}" stroke="{cor}" stroke-width="{w}" fill="none" stroke-dasharray="8 6" stroke-linecap="round"/>'


def estrela(x, y, r=22):
    pts = " ".join(f"{x + math.cos(-math.pi / 2 + k * math.pi / 5) * (r if k % 2 == 0 else r * 0.42):.1f},{y + math.sin(-math.pi / 2 + k * math.pi / 5) * (r if k % 2 == 0 else r * 0.42):.1f}" for k in range(10))
    return f'<polygon points="{pts}" fill="{YEL}" stroke="{INK}" stroke-width="2.5"/>'


def gaivota(x, y, s=1.0, flip=False, com=None):
    sx = -s if flip else s
    o = (f'<g transform="translate({x},{y}) scale({sx},{s})">'
         f'<path d="M-26,-4 Q-12,-22 0,-4 Q12,-22 26,-4 Q12,-12 0,0 Q-12,-12 -26,-4 Z" fill="#f4f1ea" stroke="{INK}" stroke-width="2"/>'
         f'<ellipse cx="0" cy="2" rx="10" ry="6" fill="#f4f1ea" stroke="{INK}" stroke-width="2"/>'
         f'<path d="M9,0 l9,2 l-9,3 Z" fill="#f2a33a" stroke="{INK}" stroke-width="1.5"/><circle cx="5" cy="-1" r="1.6" fill="{INK}"/>')
    if com:
        o += f'<rect x="-8" y="8" width="16" height="12" rx="3" fill="{com}" stroke="{INK}" stroke-width="2"/>'
    return o + "</g>"


# ---------------------------------------------------------------- EVENTOS
def g15():
    return (foto("mar") + veu(0.1) + gaivota(150, 70, 1.1, com="#8a63d2") + gaivota(300, 50, 0.9, True) + gaivota(230, 110, 0.8)
            + robo("picareta", "esquiva", VD, 140, 170, s=0.3) + tracejado("M140,135 Q150,100 150,80")
            + robo("marretao", "pesado_golpe", AZ, 330, 160, s=0.3, flip=True) + estrela(290, 100, 16)
            + faixa("G15 GAIVOTAS LADRAS", cor="#3f9e55") + legenda("roubam a engenhoca e fogem; marretar a gaivota devolve"))


def g16():
    return (foto("mar") + veu(0.4) + f'<ellipse cx="130" cy="158" rx="40" ry="9" fill="none" stroke="{YEL}" stroke-width="4"/>'
            + raio(130, 0, 150, 5) + f'<ellipse cx="300" cy="120" rx="36" ry="8" fill="none" stroke="{YEL}" stroke-width="4" stroke-dasharray="6 5"/>'
            + robo("chave", "esquiva", RS, 132, 172, s=0.3) + "".join(f'<circle cx="{120 + k * 12}" cy="128" r="4" fill="{YEL}"/>' for k in range(3))
            + faixa("G16 RAIOS", cor="#4a3f8a") + legenda("círculo amarelo avisa 1 s; racha a peça e deixa tonto"))


def g17():
    peixes = "".join(f'<g transform="translate({60 + k * 34 + (k % 3) * 6},{100 + (k % 4) * 14})"><ellipse rx="12" ry="6" fill="#f2a33a" stroke="{INK}" stroke-width="1.5"/>'
                     f'<path d="M10,0 l9,-6 v12 Z" fill="#f2a33a" stroke="{INK}" stroke-width="1.5"/></g>' for k in range(9))
    return (foto("atl") + peixes + robo("marretao", "esquiva", AZ, 230, 110, s=0.3, rot=-12) + seta(110, 160, 320, 160, "#bfe7ff")
            + faixa("G17 CARDUME", cor="#1f6f9a") + legenda("atravessa empurrando de leve; dá carona de volta ao palco"))


def g18():
    bau = (f'<g transform="translate(210,150)"><rect x="-36" y="-26" width="72" height="44" rx="6" fill="#8a5a3a" stroke="{INK}" stroke-width="3"/>'
           f'<path d="M-36,-26 Q0,-50 36,-26" fill="#a06a42" stroke="{INK}" stroke-width="3"/><rect x="-36" y="-6" width="72" height="8" fill="{YEL}"/>'
           f'<rect x="-6" y="-12" width="12" height="16" fill="{YEL}" stroke="{INK}" stroke-width="2"/></g>'
           + "".join(f'<path d="M{210 + math.cos(a) * 56},{140 + math.sin(a) * 40} l{math.cos(a) * 14},{math.sin(a) * 10}" stroke="{YEL}" stroke-width="4"/>' for a in [i * 0.8 for i in range(8)]))
    return (foto("ilha") + veu(0.12) + bau + robo("picareta", "pesado_golpe", VD, 150, 172, s=0.3) + robo("chave", "esquiva", RS, 300, 150, s=0.3, flip=True)
            + faixa("G18 BAÚ DO TESOURO", cor="#c96a1f") + legenda("3 marretadas abrem: sai uma engenhoca rara"))


def g19():
    nevoa = (f'<defs><radialGradient id="nv"><stop offset="0.45" stop-color="#e8eef2" stop-opacity="0"/><stop offset="1" stop-color="#e8eef2" stop-opacity="0.95"/></radialGradient></defs>'
             f'<rect width="{PW}" height="{PH}" fill="#e8eef2" opacity="0.88"/>'
             f'<circle cx="120" cy="140" r="60" fill="url(#nv)"/><circle cx="300" cy="120" r="60" fill="url(#nv)"/>')
    return (foto("mar") + nevoa + f'<circle cx="120" cy="140" r="56" fill="none" stroke="#ffffff" stroke-width="2" opacity="0.5"/>'
            + robo("marretao", "parado", AZ, 120, 165, s=0.3) + robo("chave", "parado", RS, 300, 145, s=0.3, flip=True)
            + v1.faixa("P1", y=96, cor=AZ).replace(f'x="{PW / 2 - 51 / 2}"', 'x="95"')
            + faixa("G19 NEBLINA DO MAR", cor="#5a6a7a") + legenda("cada um vê só em volta de si; P1–P4 sempre visíveis"))


# ---------------------------------------------------------------- ENGENHOCAS
def a09():
    barril = f'<g transform="translate(270,150)"><rect x="-12" y="-16" width="24" height="32" rx="6" fill="#c8413a" stroke="{INK}" stroke-width="2.5"/><path d="M-12,-6 h24 M-12,6 h24" stroke="{INK}" stroke-width="2"/></g>'
    estouro = f'<path d="M245,190 l10,-26 l8,18 l12,-24 l6,22 l14,-16 l-4,26 Z" fill="#bfe7ff" stroke="{INK}" stroke-width="2"/>'
    return (foto("ilha") + robo("britadeira", "pesado_golpe", AM, 90, 150, s=0.3) + tracejado("M110,110 Q190,40 268,130") + barril + estouro
            + robo("chave", "esquiva", RS, 300, 120, s=0.3, rot=20) + bolhas(10, 3, 230, 330, 150, 210)
            + faixa("A09 BOMBA DE PROFUNDIDADE", cor="#d42035") + legenda("afunda e explode EMBAIXO: joga quem está no bote para cima"))


def a10():
    anc = (f'<g transform="translate(290,120)"><path d="M0,-50 v66 M-20,-36 h40" stroke="#5a5f6a" stroke-width="8" stroke-linecap="round"/>'
           f'<path d="M-26,6 Q0,36 26,6" stroke="#5a5f6a" stroke-width="8" fill="none" stroke-linecap="round"/><circle cx="0" cy="-54" r="7" fill="none" stroke="#5a5f6a" stroke-width="4"/></g>')
    return (foto("mar") + f'<ellipse cx="290" cy="178" rx="34" ry="8" fill="#d42035" opacity="0.7"/>' + tracejado("M290,0 V60", "#5a5f6a", 4) + anc
            + robo("chave", "esquiva", RS, 290, 182, s=0.3) + robo("marretao", "rapido", AZ, 110, 170, s=0.3)
            + faixa("A10 ÂNCORA", cor="#d42035") + legenda("marca vermelha avisa; prende 1,5 s e racha a peça"))


def c06():
    return (foto("mar") + robo("marretao", "rapido", AZ, 90, 165, s=0.3) + f'<path d="M115,140 L310,135" stroke="{CORDA}" stroke-width="4"/>'
            + f'<path d="M300,128 l18,7 l-18,7 Z" fill="#8a909c" stroke="{INK}" stroke-width="2"/>' + robo("chave", "esquiva", RS, 330, 165, s=0.3, rot=-15)
            + seta(320, 190, 220, 190, "#ffffff") + faixa("C06 ARPÃO", cor="#3f7fd0") + legenda("acertou: PUXA o rival até você (traz para a beira)"))


def c07():
    rede = "".join(f'<path d="M{250 + k * 14},110 Q{258 + k * 14},150 {250 + k * 14},180" stroke="{CORDA}" stroke-width="2" fill="none"/>' for k in range(6))
    rede += "".join(f'<path d="M244,{118 + k * 14} Q290,{124 + k * 14} 330,{118 + k * 14}" stroke="{CORDA}" stroke-width="2" fill="none"/>' for k in range(5))
    return (foto("atl") + robo("picareta", "pesado_golpe", VD, 100, 160, s=0.3) + tracejado("M120,120 Q190,50 270,110") + robo("chave", "esquiva", RS, 288, 172, s=0.3)
            + rede + faixa("C07 REDE DE PESCA", cor="#3f7fd0") + legenda("preso 2 s se debatendo; marretada rápida solta antes"))


def c08():
    jato = "".join(f'<path d="M{130 + k * 30},{142 + math.sin(k) * 4} q14,-6 28,0" stroke="#bfe7ff" stroke-width="{12 - k}" fill="none" stroke-linecap="round" opacity="0.9"/>' for k in range(7))
    return (foto("ilha") + robo("britadeira", "rapido", AM, 100, 168, s=0.3) + f'<rect x="112" y="136" width="22" height="10" rx="3" fill="#d42035" stroke="{INK}" stroke-width="2"/>' + jato
            + robo("marretao", "esquiva", AZ, 340, 165, s=0.3, rot=18) + "".join(f'<circle cx="{332 + k * 8}" cy="{178 + k * 4}" r="3" fill="#bfe7ff"/>' for k in range(3))
            + faixa("C08 MANGUEIRA DE INCÊNDIO", cor="#3f7fd0") + legenda("jato contínuo: empurra e deixa MOLHADO (lento)"))


def d07():
    boia = f'<g transform="translate(220,90)"><circle r="26" fill="none" stroke="#e8433a" stroke-width="14"/><circle r="26" fill="none" stroke="#ffffff" stroke-width="14" stroke-dasharray="20 20"/></g>'
    return (foto("mar") + v1.seta(220, 200, 220, 130, "#ffffff", 5) + boia + robo("marretao", "esquiva", AZ, 220, 104, s=0.3)
            + f'<path d="M20,{PH - 30} q30,-10 60,0 t60,0 t60,0 t60,0 t60,0 t60,0 t60,0" stroke="#bfe7ff" stroke-width="3" fill="none"/>'
            + faixa("D07 BOIA SALVA-VIDAS", cor="#3f9e55") + legenda("caiu no mar: a boia te devolve ao palco UMA vez"))


def t08():
    sub = (f'<g transform="translate(220,140)"><ellipse rx="70" ry="30" fill="{AM}" stroke="{INK}" stroke-width="3"/>'
           f'<rect x="-14" y="-48" width="28" height="22" rx="6" fill="{AM}" stroke="{INK}" stroke-width="3"/><circle cx="30" cy="0" r="12" fill="#bfe7ff" stroke="{INK}" stroke-width="3"/>'
           f'<circle cx="-10" cy="0" r="10" fill="#bfe7ff" stroke="{INK}" stroke-width="3"/><path d="M-70,0 l-16,-14 v28 Z" fill="#8a909c" stroke="{INK}" stroke-width="2.5"/>'
           f'<g transform="translate(30,-2) scale(0.35)">{robo("marretao", "parado", AZ, 0, 20, s=1.0)}</g></g>')
    return (foto("atl") + sub + bolhas(14, 8, 300, 400, 100, 180) + seta(300, 140, 380, 140, "#ffffff") + robo("chave", "esquiva", RS, 380, 120, s=0.28, rot=25)
            + faixa("T08 MECHA SUBMARINO", cor="#8a63d2") + legenda("nada rápido, investida e bolhas que empurram (10 s)"))


def quadro(x, y, corpo, n, titulo, sub):
    return v1.quadro(x, y, corpo, n, titulo, sub)


def prancha():
    W, H = ec.W, ec.H
    b = [f'<rect width="{W}" height="{H}" fill="#f6eedb"/>']
    b.append(ec.chunk(360, 10, 1200, 70, YEL, 16, 6, 8) + ec.T(960, 60, "CARGUEIRO PERDIDO · ENGENHOCAS E EVENTOS DO TEMA (A63)", 32))
    itens = [(g15(), "GAIVOTAS LADRAS", "evento · todas as cenas"), (g16(), "RAIOS", "evento · todas"), (g17(), "CARDUME", "evento · todas"),
             (g18(), "BAÚ DO TESOURO", "evento · todas"), (g19(), "NEBLINA DO MAR", "evento · todas"), (a09(), "BOMBA DE PROFUNDIDADE", "ataque"),
             (a10(), "ÂNCORA", "ataque"), (c06(), "ARPÃO", "controle"), (c07(), "REDE DE PESCA", "controle"),
             (c08(), "MANGUEIRA DE INCÊNDIO", "controle"), (d07(), "BOIA SALVA-VIDAS", "defesa"), (t08(), "MECHA SUBMARINO", "transformação")]
    for i, (corpo, tt, sub) in enumerate(itens):
        col, lin = i % 4, i // 4
        x = 40 + col * (PW + 40)
        y = 100 + lin * (PH + 96)
        b.append(quadro(x, y, corpo, i + 1, tt, sub))
    n = ec.notes("A63 · conceito de cada elemento (números ajustam jogando)", [
        ("APROVADO", "Escolhidos pelo usuário: 5 eventos (1–5) e 7 engenhocas (6–12)."),
        ("PROPOSTA", "Cada quadro = o momento principal; o aviso (círculo, marca, X) sempre 1 s antes."),
        ("PROPOSTA", "Ícones das engenhocas e animação de cada uma vêm na hora de implementar."),
        ("DECIDIR", "Aprovar (ou ajustar por número 1–12) e escolher a ordem de implementação."),
    ])
    return ec.page(f'<g>{"".join(b)}</g>', n)


def main():
    for k, nome in FOTO.items():
        v1.IMG[nome] = img64(nome)
    tmp = tempfile.mkdtemp(prefix="f2_elem_")
    p = os.path.join(tmp, "elementos_tema.svg")
    open(p, "w").write(prancha())
    png = os.path.join(OUT, "elementos_tema.png")
    jp = os.path.join(tmp, "jobs.json")
    json.dump([{"svg": p, "png": png, "w": ec.W, "h": ec.H + ec.NOTES_H, "scale": 1}], open(jp, "w"))
    subprocess.run(["node", os.path.join(ROOT, "tools/render_svg.js"), jp], check=True)
    print(png)


if __name__ == "__main__":
    main()
