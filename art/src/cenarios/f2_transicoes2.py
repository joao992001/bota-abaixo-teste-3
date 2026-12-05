"""STORYBOARD v2 DAS TRANSIÇÕES DO CARGUEIRO (A61, 2026-11-29). O usuário reprovou a v1 ("teleporta pro lado"; "racha
na horizontal e depois na vertical") e pediu:
  Moderada → Destroços: TEMPESTADE → o navio PARTE AO MEIO → RELÂMPAGO (muito claro, depois escuro) → eles aparecem na ilha.
  Total → Atlântida: um KRAKEN agarra o navio e os AFUNDA junto → os personagens caindo até o fundo do mar → Atlântida.
Base de cada quadro: as capturas do jogo atual (art/out/fase2/uso/*.png). Mesmo formato da v1 (f2_transicoes.py).
Rodar: NODE_PATH=$(npm root -g) python3 art/src/cenarios/f2_transicoes2.py → art/out/fase2/transicoes_v2.png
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
from f2_transicoes import INK, YEL, robo, faixa, seta, bolhas, img64, OUT, ROOT, ec  # noqa: E402

PW, PH = 340, 192
GAP = 26
X0 = 30
v1.PW, v1.PH = PW, PH   # as funções da v1 (foto, faixa, bolhas) usam o tamanho do quadro
FOTO = {"mar": "uso/f2_1_alto_mar_a57.png", "ilha": "uso/f2_3_destrocos_a59.png", "atl": "uso/f2_2_atlantida_a57.png"}
KR, KR_D, KR_L = "#b0436a", "#7a2a4a", "#f2b6c6"   # Kraken (papel recortado: corpo, sombra, ventosas)


def foto(k, x=0, y=0, s=1.0, rot=0.0, extra=""):
    return v1.foto(FOTO[k], x, y, s, rot, extra)


def escurece(a, cor="#14102a"):
    return f'<rect width="{PW}" height="{PH}" fill="{cor}" opacity="{a}"/>'


def chuva(seed, n=60, a=0.6):
    rnd = random.Random(seed)
    return "".join(f'<path d="M{rnd.uniform(-20, PW):.0f},{rnd.uniform(-10, PH):.0f} l-10,22" stroke="#cfe0ff" stroke-width="2" opacity="{a}"/>' for _ in range(n))


def raio(x, y0, y1, w=5, cor="#fffbe0"):
    rnd = random.Random(int(x))
    pts = [(x, y0)]
    yy = y0
    while yy < y1:
        yy += rnd.uniform(14, 26)
        pts.append((x + rnd.uniform(-18, 18), min(yy, y1)))
    d = "M" + " L".join(f"{a:.0f},{b:.0f}" for a, b in pts)
    return (f'<path d="{d}" stroke="#ffe27a" stroke-width="{w + 8}" fill="none" opacity="0.35"/>'
            f'<path d="{d}" stroke="{cor}" stroke-width="{w}" fill="none" stroke-linejoin="round"/>')


def ondao(y, amp=10, cor="#1e4f72", cor2="#cfe9f4"):
    d = f"M-10,{y} " + "".join(f"q{20},{-amp} 40,0 t40,0 " for _ in range(5)) + f"V{PH + 10} H-10 Z"
    return f'<path d="{d}" fill="{cor}"/><path d="M-10,{y} ' + "".join("q20,-%d 40,0 t40,0 " % amp for _ in range(5)) + f'" stroke="{cor2}" stroke-width="3" fill="none"/>'


def tentaculo(pts, w0=22, w1=5, ventosas=True):
    """Tentáculo afinando (recorte de papel) pelos pontos de controle (Catmull-Rom simplificado em Q)."""
    n = len(pts)
    esq, dir_ = [], []
    for i, (x, y) in enumerate(pts):
        a = pts[max(i - 1, 0)]
        b = pts[min(i + 1, n - 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        L = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / L, dx / L
        w = (w0 + (w1 - w0) * i / (n - 1)) / 2
        esq.append((x + nx * w, y + ny * w))
        dir_.append((x - nx * w, y - ny * w))
    poly = esq + dir_[::-1]
    d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in poly) + " Z"
    o = f'<path d="{d}" fill="{KR_D}"/>'
    poly2 = [(x + 2, y - 2) for x, y in esq] + [(x * 0.6 + ex * 0.4, y * 0.6 + ey * 0.4) for (x, y), (ex, ey) in zip(dir_[::-1], esq[::-1])]
    o += '<path d="M' + " L".join(f"{x:.1f},{y:.1f}" for x, y in poly2) + f' Z" fill="{KR}"/>'
    if ventosas:
        for i in range(1, n - 1):
            x, y = dir_[i]
            r = max(2.0, (w0 + (w1 - w0) * i / (n - 1)) * 0.18)
            o += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{KR_L}" stroke="{KR_D}" stroke-width="1.2"/>'
    return o


def curva(p0, p1, p2, p3, n=12):
    out = []
    for i in range(n + 1):
        t = i / n
        a = (1 - t) ** 3
        b = 3 * (1 - t) ** 2 * t
        c = 3 * (1 - t) * t * t
        d = t ** 3
        out.append((a * p0[0] + b * p1[0] + c * p2[0] + d * p3[0], a * p0[1] + b * p1[1] + c * p2[1] + d * p3[1]))
    return out


def olho_kraken(x, y, s=1.0):
    return (f'<ellipse cx="{x}" cy="{y}" rx="{34 * s}" ry="{24 * s}" fill="{KR_D}"/>'
            f'<ellipse cx="{x}" cy="{y}" rx="{26 * s}" ry="{17 * s}" fill="#f2c84b"/>'
            f'<ellipse cx="{x}" cy="{y}" rx="{5 * s}" ry="{15 * s}" fill="{INK}"/>'
            f'<circle cx="{x - 8 * s}" cy="{y - 7 * s}" r="{3.5 * s}" fill="#ffffff"/>')


def legenda(t, cor="#ffffff"):
    st = f' stroke="{INK}" stroke-width="3" paint-order="stroke"' if cor == "#ffffff" else ""
    return f'<text x="{PW / 2}" y="{PH - 10}" font-family="Fredoka" font-weight="700" font-size="13" fill="{cor}" text-anchor="middle"{st}>{t}</text>'


# ---------------------------------------------------------------- ROTA MODERADA: tempestade → parte → relâmpago → ilha
def m1():
    return (foto("mar", rot=-3) + escurece(0.45) + chuva(1) + ondao(PH - 34, 14)
            + raio(PW - 60, 0, 70, 3) + faixa("TEMPESTADE!", cor="#4a3f8a") + legenda("céu escurece · chuva · ondas grandes · o navio joga"))


def m2():
    esq = f'<clipPath id="m2e"><rect x="0" y="0" width="{PW / 2}" height="{PH}"/></clipPath><g clip-path="url(#m2e)">{foto("mar", x=-16, y=12, rot=-8)}</g>'
    dir_ = f'<clipPath id="m2d"><rect x="{PW / 2}" y="0" width="{PW / 2}" height="{PH}"/></clipPath><g clip-path="url(#m2d)">{foto("mar", x=16, y=16, rot=8)}</g>'
    vao = f'<path d="M{PW / 2 - 8},0 L{PW / 2 + 8},0 L{PW / 2 + 26},{PH} L{PW / 2 - 26},{PH} Z" fill="#0f2238"/>'
    voa = (robo("marretao", "esquiva", "#4f86d9", PW / 2 - 60, 70, s=0.32, rot=-25) + robo("picareta", "esquiva", "#5cc45c", PW / 2 + 60, 60, s=0.32, rot=25))
    return (esq + dir_ + vao + escurece(0.4) + chuva(2) + raio(PW / 2, 0, PH * 0.55, 6) + ondao(PH - 30, 16) + voa
            + faixa("O NAVIO PARTIU!", cor="#d42035") + legenda("um raio parte o navio AO MEIO (vertical)"))


def m3():
    sil = "".join(f'<g opacity="0.85">{robo(c, "esquiva", "#2a1a2e", x, y, s=0.32, rot=r)}</g>' for c, x, y, r in
                  (("marretao", 110, 90, -30), ("picareta", 170, 70, 20), ("chave", 230, 100, 40), ("britadeira", 280, 80, -15)))
    return (f'<rect width="{PW}" height="{PH}" fill="#fffdf2"/>' + f'<circle cx="{PW / 2}" cy="{PH / 2}" r="150" fill="#ffffff"/>' + sil
            + faixa("RELÂMPAGO!", cor="#e0a83a") + legenda("a tela fica BRANCA, só as silhuetas", INK))


def m4():
    olhos = "".join(f'<circle cx="{x}" cy="{y}" r="5" fill="#fffbe0"/><circle cx="{x + 12}" cy="{y}" r="5" fill="#fffbe0"/>' for x, y in ((90, 110), (190, 90), (260, 120)))
    return (f'<rect width="{PW}" height="{PH}" fill="#07060f"/>' + olhos
            + f'<text x="{PW / 2}" y="{PH / 2 + 6}" font-family="Fredoka" font-weight="700" font-size="22" fill="#5a5878" text-anchor="middle">...</text>'
            + legenda("ESCURO (~0,6 s): som de trovão e de ondas"))


def m5():
    acorda = (robo("marretao", "parado", "#4f86d9", 70, 152, s=0.3) + robo("picareta", "parado", "#5cc45c", 182, 108, s=0.3)
              + robo("chave", "parado", "#f06aa8", 252, 70, s=0.3))
    poeira = "".join(f'<circle cx="{x}" cy="{y}" r="8" fill="#e9dcc2" opacity="0.8"/>' for x, y in ((60, 156), (82, 158), (172, 112), (194, 112), (244, 74), (262, 74)))
    return (foto("ilha") + escurece(0.25, "#1a1430") + poeira + acorda + faixa("DESTROÇOS DO CARGUEIRO!", cor="#3f9e55")
            + legenda("a luz volta: já estão na ilha"))


# ---------------------------------------------------------------- ROTA TOTAL: Kraken agarra → afunda → queda → Atlântida
def t1():
    sombra = f'<ellipse cx="{PW / 2}" cy="{PH - 18}" rx="150" ry="26" fill="#0b1e2e" opacity="0.55"/>'
    bolhonas = "".join(f'<circle cx="{x}" cy="{PH - 34 + (i % 2) * 6}" r="{r}" fill="none" stroke="#e6fbff" stroke-width="2.5"/>' for i, (x, r) in enumerate(((70, 10), (130, 14), (200, 9), (260, 12), (300, 8))))
    pontinha = tentaculo(curva((40, PH + 10), (30, PH - 40), (60, PH - 70), (80, PH - 60)), 18, 5)
    return (foto("mar") + escurece(0.2, "#0b1e2e") + sombra + bolhonas + pontinha + faixa("ALGO SE MEXE NO MAR...", cor="#7a2a4a")
            + legenda("bolhas enormes · sombra gigante embaixo do navio"))


def t2():
    tents = (tentaculo(curva((20, PH + 10), (-10, 60), (90, 10), (140, 70)), 30, 7)
             + tentaculo(curva((PW - 20, PH + 10), (PW + 20, 40), (PW - 120, 0), (PW - 150, 80)), 30, 7)
             + tentaculo(curva((PW / 2 - 30, PH + 10), (PW / 2 - 80, 120), (PW / 2 + 40, 110), (PW / 2 + 10, 60)), 24, 6))
    assusta = robo("marretao", "esquiva", "#4f86d9", 200, 60, s=0.3, rot=-10) + robo("picareta", "esquiva", "#5cc45c", 120, 120, s=0.3, rot=12)
    return (foto("mar", rot=2) + escurece(0.25, "#0b1e2e") + tents + olho_kraken(PW - 70, PH - 26, 0.9) + assusta
            + faixa("KRAKEN!", cor="#7a2a4a") + legenda("os tentáculos enrolam o navio inteiro"))


def t3():
    agua = f'<rect x="0" y="40" width="{PW}" height="{PH}" fill="#1f6f9a" opacity="0.7"/>' + f'<path d="M0,40 ' + "q20,-8 40,0 t40,0 " * 5 + '" stroke="#bfe7ff" stroke-width="3" fill="none"/>'
    tents = (tentaculo(curva((40, PH + 10), (20, 90), (110, 60), (130, 120)), 26, 7)
             + tentaculo(curva((PW - 40, PH + 10), (PW, 80), (PW - 110, 60), (PW - 140, 130)), 26, 7))
    voam = (robo("marretao", "esquiva", "#4f86d9", 120, 30, s=0.3, rot=-20) + robo("chave", "esquiva", "#f06aa8", 230, 22, s=0.3, rot=25)
            + v1.seta(PW / 2, 60, PW / 2, 160, "#ffffff", 5))
    return (foto("mar", y=60, rot=-6) + agua + tents + voam + bolhas(18, 3, 0, PW, 60, PH)
            + faixa("PUXOU PARA O FUNDO!", cor="#7a2a4a") + legenda("o navio afunda; o mar fecha por cima deles"))


def t4():
    fundo = (f'<defs><linearGradient id="t4g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2f8fb8"/><stop offset="1" stop-color="#0a2236"/></linearGradient></defs>'
             f'<rect width="{PW}" height="{PH}" fill="url(#t4g)"/>')
    raios = "".join(f'<path d="M{40 + i * 70},0 L{20 + i * 70},{PH} L{50 + i * 70},{PH} Z" fill="#bfe7ff" opacity="0.1"/>' for i in range(5))
    navio = (f'<g transform="translate({PW - 90},{PH - 40}) rotate(-24)"><rect x="-80" y="-24" width="160" height="48" fill="#a5523d"/><rect x="-80" y="-24" width="160" height="10" fill="#6b6f7a"/></g>'
             + tentaculo(curva((PW - 20, PH + 10), (PW - 40, PH - 60), (PW - 140, PH - 50), (PW - 120, PH - 10)), 18, 5))
    caem = (robo("marretao", "esquiva", "#4f86d9", 90, 60, s=0.3, rot=-160) + robo("picareta", "esquiva", "#5cc45c", 160, 110, s=0.3, rot=140)
            + robo("chave", "esquiva", "#f06aa8", 70, 150, s=0.3, rot=-200))
    rastro = "".join(f'<circle cx="{x}" cy="{y - k * 16}" r="{4 - k * 0.8}" fill="none" stroke="#e6fbff" stroke-width="1.6"/>' for x, y in ((90, 50), (160, 100), (70, 140)) for k in range(4))
    return (fundo + raios + navio + caem + rastro + bolhas(26, 4) + faixa("AFUNDANDO...", cor="#1f6f9a")
            + legenda("caem girando, soltando bolhas"))


def t5():
    pouso = (robo("marretao", "parado", "#4f86d9", 150, 112, s=0.3) + robo("picareta", "parado", "#5cc45c", 228, 92, s=0.3)
             + "".join(f'<circle cx="{x}" cy="{y}" r="7" fill="#e6fbff" opacity="0.8"/>' for x, y in ((140, 116), (160, 116), (220, 96), (238, 96))))
    recolhe = tentaculo(curva((PW + 10, 40), (PW - 30, 20), (PW - 50, 60), (PW - 30, 90)), 14, 4)
    return (foto("atl") + bolhas(12, 9) + pouso + recolhe + faixa("ATLÂNTIDA!", cor="#3f9e55")
            + legenda("pousam no templo; o tentáculo some na escuridão"))


def quadro(x, y, corpo, n, titulo, sub):
    cid = f"q{x}_{y}"
    return (f'<g transform="translate({x},{y})"><clipPath id="{cid}"><rect width="{PW}" height="{PH}" rx="12"/></clipPath>'
            f'<g clip-path="url(#{cid})"><rect width="{PW}" height="{PH}" fill="#bfe9ef"/>{corpo}</g>'
            f'<rect width="{PW}" height="{PH}" rx="12" fill="none" stroke="{INK}" stroke-width="5"/>'
            f'<circle cx="0" cy="0" r="20" fill="{YEL}" stroke="{INK}" stroke-width="4"/>'
            f'<text x="0" y="7" font-family="Fredoka" font-weight="700" font-size="20" fill="{INK}" text-anchor="middle">{n}</text>'
            f'<text x="{PW / 2}" y="{PH + 30}" font-family="Fredoka" font-weight="700" font-size="20" fill="{INK}" text-anchor="middle">{titulo}</text>'
            f'<text x="{PW / 2}" y="{PH + 54}" font-family="Fredoka" font-weight="600" font-size="15" fill="#5a4a5e" text-anchor="middle">{sub}</text></g>')


def prancha():
    W, H = ec.W, ec.H
    b = [f'<rect width="{W}" height="{H}" fill="#f6eedb"/>']
    b.append(ec.chunk(360, 16, 1200, 84, YEL, 16, 6, 8) + ec.T(960, 74, "CARGUEIRO PERDIDO · TRANSIÇÕES v2 (A61)", 40))
    linhas = [("ROTA MODERADA → DESTROÇOS: TEMPESTADE · O NAVIO PARTE · RELÂMPAGO · ILHA", "#4a3f8a", [
        (m1(), "TEMPESTADE", "~2 s · aviso"), (m2(), "PARTE AO MEIO", "raio no meio do navio"),
        (m3(), "CLARÃO", "branco ~0,3 s"), (m4(), "ESCURO", "~0,6 s"), (m5(), "NA ILHA", "a luz volta; controle volta")]),
        ("ROTA TOTAL → ATLÂNTIDA: O KRAKEN AGARRA O NAVIO E AFUNDA TODOS", "#7a2a4a", [
        (t1(), "ALGO SE MEXE", "~2 s · aviso"), (t2(), "KRAKEN!", "tentáculos enrolam o navio"),
        (t3(), "PUXA PARA O FUNDO", "o navio afunda com eles"), (t4(), "QUEDA NO MAR", "caem girando, câmera junto"),
        (t5(), "ATLÂNTIDA", "pousam; controle volta")])]
    y = 128
    for titulo, cor, qs in linhas:
        b.append(f'<rect x="{X0}" y="{y}" width="{W - 2 * X0}" height="40" rx="10" fill="{cor}" stroke="{INK}" stroke-width="4"/>'
                 + ec.T(960, y + 29, titulo, 22, "#ffffff"))
        for i, (corpo, tt, sub) in enumerate(qs):
            x = X0 + 14 + i * (PW + GAP + 12)
            b.append(quadro(x, y + 64, corpo, i + 1, tt, sub))
            if i < len(qs) - 1:
                b.append(seta(x + PW + 4, y + 64 + PH / 2, x + PW + GAP + 10, y + 64 + PH / 2, YEL, 5))
        y += 64 + PH + 92
    n = ec.notes("Transições do Cargueiro v2 (pedido do usuário 2026-11-29)", [
        ("PROPOSTA", "Ilha: tempestade → raio parte o navio → clarão → escuro → na ilha."),
        ("PROPOSTA", "Atlântida: o Kraken afunda o navio; todos caem girando até o templo."),
        ("APROVADO", "Gatilhos iguais: 40% no tempo → Destroços · 70% → Atlântida (A56). Ninguém perde vida."),
        ("DECIDIR", "Aprovar os 2 roteiros (ou pedir ajuste por quadro: M1–M5, T1–T5)."),
    ])
    return ec.page(f'<g>{"".join(b)}</g>', n)


def main():
    for k, nome in FOTO.items():
        v1.IMG[nome] = img64(nome)
    tmp = tempfile.mkdtemp(prefix="f2_trans2_")
    p = os.path.join(tmp, "transicoes_v2.svg")
    open(p, "w").write(prancha())
    png = os.path.join(OUT, "transicoes_v2.png")
    jp = os.path.join(tmp, "jobs.json")
    json.dump([{"svg": p, "png": png, "w": ec.W, "h": ec.H + ec.NOTES_H, "scale": 1}], open(jp, "w"))
    subprocess.run(["node", os.path.join(ROOT, "tools/render_svg.js"), jp], check=True)
    print(png)


if __name__ == "__main__":
    main()
