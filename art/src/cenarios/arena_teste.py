"""Arena de teste do combate — LAJE DE TESTE (proposta, 2026-12-14).

Mapa puro estilo plataforma de luta, SEM destruição, itens ou engenhocas: só para lapidar o combate dos 4 bichos.
3 níveis: a laje do prédio em obra (sólida), 2 andaimes de tábua (atravessáveis) e a viga pendurada no guindaste
(atravessável). Tudo no estilo C "adesivo" dos bichos: formas chapadas, borda creme, céu pastel, giz no concreto.

A geometria vem de data/arena_teste/mapa.json (a Godot lê o mesmo arquivo); aqui só se desenha.

Uso: python3 art/src/cenarios/arena_teste.py          → art/out/cenarios/arena_teste_prancha.png
     python3 art/src/cenarios/arena_teste.py camadas  → art/out/cenarios/arena_teste/*.png (camadas para a Godot)
"""
import json
import math
import os
import random
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "personagens"))
sys.path.insert(0, os.path.join(AQUI, ".."))
import capivara as C  # noqa: E402
import visual as V  # noqa: E402
from svg import doc, queue, render_all  # noqa: E402

ROOT = os.path.abspath(os.path.join(AQUI, "../../.."))
MAPA = json.load(open(os.path.join(ROOT, "data/arena_teste/mapa.json")))
SRC = os.path.join(ROOT, "art/src/cenarios/svg")
OUT = os.path.join(ROOT, "art/out/cenarios")
B = MAPA["bloco"]

INK, CREME = "#2a1a2e", "#fffaf0"
CEU, CEU_BAIXO, LONGE, LONGE2 = "#a9e4ec", "#cdf0f2", "#8fd2db", "#9fdae2"
LAJE, LAJE_TOPO, LAJE_JUNTA, LAJE_GIZ, LAJE_REB = "#d8c6a2", "#efe4cd", "#bfa982", "#c8b48e", "#a88f68"
PILAR, PILAR_S = "#cbb893", "#b5a07a"
TABUA, TABUA_S, TABUA_L = "#e3a95c", "#bf8440", "#f2c68a"
TUBO, TUBO_S = "#7f97a6", "#5f7684"
VIGA, VIGA_S, VIGA_L = "#f2c84b", "#c99a26", "#fbe08f"
FAIXA_A, FAIXA_P = "#f2c84b", "#3a2a3e"


def r(x):
    return f"{x:.1f}"


# ---------------------------------------------------------------- fundo (fica parado; a Godot põe paralaxe)
def ceu(x0, y0, w, h):
    return (f'<rect x="{r(x0)}" y="{r(y0)}" width="{r(w)}" height="{r(h)}" fill="{CEU}"/>'
            f'<rect x="{r(x0)}" y="140" width="{r(w)}" height="{r(y0 + h - 140)}" fill="url(#neblina)"/>')


def nuvens():
    out = []
    for nx, ny, s in [(-820, -760, 1.2), (-300, -880, 0.9), (330, -800, 1.3), (900, -700, 1.0), (-1100, -420, 0.8),
                      (1180, -380, 0.9)]:
        for ox, oy, rr in ((-46, 5, 32), (0, -8, 42), (50, 5, 30)):
            out.append(f'<ellipse cx="{r(nx + ox * s)}" cy="{r(ny + oy * s)}" rx="{r(rr * s * 1.25)}" ry="{r(rr * s * 0.8)}" '
                       f'fill="#ffffff" opacity="0.85"/>')
    return "".join(out)


def cidade():
    """Silhuetas longe: fábricas de telhado serrilhado e prédios em obra, numa linha bem abaixo da laje."""
    out, base = [], 330
    rnd = random.Random(7)
    x = -2000
    while x < 2000:
        w, h = rnd.uniform(150, 260), rnd.uniform(160, 330)
        if rnd.random() < 0.55:                           # fábrica
            n = 3
            pts = [(x, base), (x, base - h)]
            for i in range(n):
                xa = x + w * i / n
                pts += [(xa + w / n, base - h - w / n * 0.45), (xa + w / n, base - h)]
            pts += [(x + w, base)]
            out.append('<polygon points="' + " ".join(f"{px:.1f},{py:.1f}" for px, py in pts) + f'" fill="{LONGE}"/>')
            out.append(f'<rect x="{r(x + w * 0.7)}" y="{r(base - h - w * 0.5)}" width="{r(w * 0.09)}" height="{r(w * 0.4)}" '
                       f'fill="{LONGE}"/>')
        else:                                              # prédio em obra: andares + pilares soltos no topo
            out.append(f'<rect x="{r(x)}" y="{r(base - h)}" width="{r(w * 0.8)}" height="{r(h)}" fill="{LONGE}"/>')
            for i in range(4):
                px = x + w * 0.8 * (0.08 + 0.28 * i)
                out.append(f'<rect x="{r(px)}" y="{r(base - h - 40)}" width="9" height="42" fill="{LONGE}"/>')
            for j in range(1, int(h // 46)):
                out.append(f'<rect x="{r(x + 8)}" y="{r(base - h + j * 46)}" width="{r(w * 0.8 - 16)}" height="5" '
                           f'fill="{LONGE2}"/>')
        x += w + rnd.uniform(20, 90)
    out.append(f'<rect x="-2100" y="{base}" width="4200" height="900" fill="{LONGE}"/>')
    return "".join(out)


def guindaste_longe():
    """Grua de torre ao fundo, à esquerda: o cabo dela é o que segura a viga do 3º nível."""
    tx, base, topo = -940, 330, -770
    out = [f'<rect x="{tx - 22}" y="{topo}" width="44" height="{base - topo}" fill="{LONGE2}"/>']
    y = topo
    while y < base - 40:                                   # treliça da torre
        out.append(f'<path d="M{tx - 22},{y} L{tx + 22},{y + 44} M{tx + 22},{y} L{tx - 22},{y + 44}" stroke="{CEU}" '
                   f'stroke-width="5"/>')
        y += 44
    lanca_y = topo + 10                                    # lança horizontal até passar do meio do mapa
    out.append(f'<rect x="{tx - 300}" y="{lanca_y}" width="1500" height="30" fill="{LONGE2}"/>')
    x = tx - 300
    while x < tx + 1180:
        out.append(f'<path d="M{x},{lanca_y + 30} L{x + 30},{lanca_y} L{x + 60},{lanca_y + 30}" stroke="{CEU}" '
                   f'stroke-width="4" fill="none"/>')
        x += 60
    out.append(f'<path d="M{tx},{topo} L{tx},{topo - 110} L{tx - 300},{lanca_y} M{tx},{topo - 110} L{tx + 900},{lanca_y}" '
               f'stroke="{LONGE2}" stroke-width="6" fill="none"/>')
    out.append(f'<rect x="{tx - 290}" y="{lanca_y + 30}" width="90" height="60" rx="6" fill="{LONGE2}"/>')   # contrapeso
    return "".join(out)


def fundo():
    return ceu(-2100, -1400, 4200, 2600) + nuvens() + guindaste_longe() + cidade()   # cobre o retângulo de nocaute


# ---------------------------------------------------------------- nível 1: a laje do prédio (sólida)
def laje(s):
    x0, x1, y, esp = s["x0"], s["x1"], s["y"], s["esp"]
    out = []
    # pilares e a laje de baixo, sumindo na neblina: o prédio continua para baixo (o vazio é a queda)
    for k in range(5):
        px = x0 + 64 + k * (x1 - x0 - 168) / 4
        out.append(f'<rect x="{px}" y="{y + esp}" width="40" height="420" fill="url(#pilar)"/>')
    out.append(f'<rect x="{x0 + 30}" y="{y + 230}" width="{x1 - x0 - 60}" height="26" rx="4" fill="url(#pilar_h)"/>')
    # a laje: corpo, banda clara no topo, juntas a cada bloco, giz e rebites
    corpo = (f'<rect x="{x0}" y="{y}" width="{x1 - x0}" height="{esp}" rx="6" fill="{LAJE}"/>'
             f'<rect x="{x0}" y="{y - 3}" width="{x1 - x0}" height="12" rx="5" fill="{LAJE_TOPO}"/>')
    det = []
    rnd = random.Random(3)
    for bx in range(x0 + B, x1, B):
        det.append(f'<rect x="{bx - 1.5}" y="{y + 12}" width="3" height="{esp - 18}" fill="{LAJE_JUNTA}"/>')
    for bx in range(x0, x1, B):
        for _ in range(2):
            hx, hy = bx + rnd.uniform(8, 50), y + rnd.uniform(16, esp - 10)
            det.append(f'<rect x="{r(hx)}" y="{r(hy)}" width="{r(rnd.uniform(6, 13))}" height="2" rx="1" fill="{LAJE_GIZ}"/>')
        det.append(f'<circle cx="{bx + 32}" cy="{y + 20}" r="2.4" fill="{LAJE_REB}"/>')
    # fita zebrada nas 2 pontas (avisa a beirada) e vergalhões saindo da laje
    for lado, xa in ((-1, x0), (1, x1 - 2 * B)):
        det.append(f'<g clip-path="url(#clip_faixa{lado})"><rect x="{xa}" y="{y + esp - 14}" width="{2 * B}" height="14" '
                   f'fill="{FAIXA_A}"/>')
        for k in range(-2, 2 * B // 28 + 3):
            xs = xa + k * 28
            det.append(f'<path d="M{xs},{y + esp - 14} l14,0 l-8,14 l-14,0 z" fill="{FAIXA_P}"/>')
        det.append('</g>')
        bx = x0 if lado < 0 else x1
        for k, dy in enumerate((14, 26, 38)):
            det.append(f'<path d="M{bx},{y + dy} l{lado * (18 + 6 * (k % 2))},{-4 + 4 * k}" stroke="#8a6f55" '
                       f'stroke-width="4" stroke-linecap="round"/>')
    out.append(f'<g filter="url(#adesivo)">{corpo}{"".join(det)}</g>')
    return "".join(out)


def clip_faixas(s):
    x0, x1, y, esp = s["x0"], s["x1"], s["y"], s["esp"]
    out = ""
    for lado, xa in ((-1, x0), (1, x1 - 2 * B)):
        out += (f'<clipPath id="clip_faixa{lado}"><rect x="{xa + 4}" y="{y + esp - 14}" width="{2 * B - 8}" height="14"/>'
                f'</clipPath>')
    return out


# ---------------------------------------------------------------- nível 2: andaimes de tábua (atravessáveis)
def andaime(p, chao_y=0):
    x0, x1, y = p["x0"], p["x1"], p["y"]
    out = []
    # tubos do andaime: 2 montantes até a laje, travessa e diagonal (atrás da tábua)
    for tx in (x0 + 22, x1 - 22):
        out.append(f'<rect x="{tx - 5}" y="{y}" width="10" height="{chao_y - y}" rx="4" fill="{TUBO}"/>')
        out.append(f'<rect x="{tx - 9}" y="{chao_y - 8}" width="18" height="8" rx="2" fill="{TUBO_S}"/>')
    out.append(f'<rect x="{x0 + 18}" y="{(y + chao_y) / 2 - 4}" width="{x1 - x0 - 36}" height="8" rx="4" fill="{TUBO}"/>')
    out.append(f'<path d="M{x0 + 22},{chao_y - 10} L{x1 - 22},{y + 22}" stroke="{TUBO_S}" stroke-width="7" '
               f'stroke-linecap="round"/>')
    for tx in (x0 + 22, x1 - 22):
        out.append(f'<circle cx="{tx}" cy="{(y + chao_y) / 2}" r="7" fill="{TUBO_S}"/>')   # braçadeira
    tubos = f'<g filter="url(#adesivo)">{"".join(out)}</g>'
    # a tábua: fina (lê "dá para atravessar"), 2 pranchas com pregos, ponta de cada uma passando do tubo
    t = [f'<rect x="{x0}" y="{y}" width="{x1 - x0}" height="18" rx="5" fill="{TABUA}"/>',
         f'<rect x="{x0}" y="{y + 12}" width="{x1 - x0}" height="6" rx="3" fill="{TABUA_S}"/>',
         f'<rect x="{x0 + 4}" y="{y + 2}" width="{x1 - x0 - 8}" height="3" rx="1.5" fill="{TABUA_L}"/>',
         f'<rect x="{(x0 + x1) / 2 - 1.5}" y="{y + 2}" width="3" height="12" fill="{TABUA_S}"/>']
    rnd = random.Random(int(x0))
    for k in range(5):
        vx = x0 + 20 + k * (x1 - x0 - 40) / 4 + rnd.uniform(-6, 6)
        t.append(f'<path d="M{r(vx)},{y + 7} q10,-2 18,1" stroke="{TABUA_S}" stroke-width="2" fill="none" '
                 f'stroke-linecap="round"/>')
    for px in (x0 + 10, (x0 + x1) / 2 - 10, (x0 + x1) / 2 + 10, x1 - 10):
        t.append(f'<circle cx="{px}" cy="{y + 8}" r="2" fill="#8a5a2a"/>')
    return tubos + f'<g filter="url(#adesivo)">{"".join(t)}</g>'


# ---------------------------------------------------------------- nível 3: viga pendurada (atravessável)
def viga(p):
    x0, x1, y = p["x0"], p["x1"], p["y"]
    cx = (x0 + x1) / 2
    gy = y - 190                                              # moitão (bloco do gancho)
    cabos = (f'<path d="M{cx},-1400 L{cx},{gy - 20}" stroke="#4a5660" stroke-width="5"/>'
             f'<path d="M{cx - 8},{gy + 34} L{x0 + 40},{y} M{cx + 8},{gy + 34} L{x1 - 40},{y}" stroke="#4a5660" '
             f'stroke-width="5" stroke-linecap="round"/>')
    moitao = (f'<rect x="{cx - 26}" y="{gy - 26}" width="52" height="48" rx="10" fill="{VIGA}"/>'
              f'<rect x="{cx - 26}" y="{gy + 4}" width="52" height="8" fill="{FAIXA_P}"/>'
              f'<circle cx="{cx}" cy="{gy - 6}" r="9" fill="{VIGA_S}"/>'
              f'<path d="M{cx},{gy + 22} v10 a12,12 0 1 1 -12,12" stroke="#4a5660" stroke-width="7" fill="none" '
              f'stroke-linecap="round"/>')
    # viga I: mesa de cima (onde se pisa), alma, mesa de baixo; furos de parafuso; plaquinha "3t"
    v = [f'<rect x="{x0}" y="{y}" width="{x1 - x0}" height="12" rx="3" fill="{VIGA}"/>',
         f'<rect x="{x0 + 3}" y="{y + 2}" width="{x1 - x0 - 6}" height="3" rx="1.5" fill="{VIGA_L}"/>',
         f'<rect x="{x0 + 10}" y="{y + 12}" width="{x1 - x0 - 20}" height="16" fill="{VIGA_S}"/>',
         f'<rect x="{x0}" y="{y + 28}" width="{x1 - x0}" height="10" rx="3" fill="{VIGA}"/>']
    for k in range(1, (x1 - x0) // 48):
        v.append(f'<circle cx="{x0 + k * 48}" cy="{y + 20}" r="3.2" fill="#a77d18"/>')
    v.append(f'<rect x="{cx - 20}" y="{y + 13}" width="40" height="14" rx="3" fill="{CREME}"/>'
             f'<text x="{cx}" y="{y + 24.5}" font-family="Fredoka" font-weight="700" font-size="12" fill="{INK}" '
             f'text-anchor="middle">3 t</text>')
    return f'<g filter="url(#adesivo)">{cabos}{moitao}{"".join(v)}</g>'


def mapa():
    s = MAPA["solidos"][0]
    out = [laje(s)]
    for p in MAPA["atravessaveis"]:
        out.append(viga(p) if p["tipo"] == "viga" else andaime(p, s["y"]))
    return "".join(out)


def defs():
    return (V.filtros(C.PLAYER) + clip_faixas(MAPA["solidos"][0])
            + f'<linearGradient id="neblina" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{CEU}" stop-opacity="0"/>'
              f'<stop offset="0.5" stop-color="{CEU_BAIXO}"/><stop offset="1" stop-color="{CEU_BAIXO}"/></linearGradient>'
            + f'<linearGradient id="pilar" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{PILAR}"/>'
              f'<stop offset="0.75" stop-color="{CEU_BAIXO}" stop-opacity="0.6"/><stop offset="1" stop-color="{CEU_BAIXO}" '
              f'stop-opacity="0"/></linearGradient>'
            + f'<linearGradient id="pilar_h" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{PILAR_S}" '
              f'stop-opacity="0.7"/><stop offset="1" stop-color="{CEU_BAIXO}" stop-opacity="0.3"/></linearGradient>'
            + '<style>@font-face{font-family:"Fredoka";src:url(data:font/woff2;base64,' + FONTE + ') format("woff2");}</style>')


FONTE = __import__("base64").b64encode(open(os.path.join(ROOT, "game/assets/fonts/fredoka-700.woff2"), "rb").read()).decode()


# ---------------------------------------------------------------- os 4 bichos em escala de jogo
def bichos():
    import ariranha as AR
    import tamandua as TM
    import tatu as TT
    V.usa("C")
    pl = {p["id"]: p for p in MAPA["atravessaveis"]}
    ae, v = pl["andaime_esq"], pl["viga"]
    cap = f'<g transform="translate(-380,0) scale(1)" filter="url(#adesivo)">{C.draw(C.POSES["parado"], C.PLAYER[0])}</g>'
    ari = AR.boneco(AR.POSES["parado"], C.PLAYER[2], (ae["x0"] + ae["x1"]) / 2 + 10, ae["y"], 1)
    tat = f'<g transform="translate(420,0) scale(-1,1)" filter="url(#adesivo)">{TT.draw(TT.POSES["parado"], C.PLAYER[1])}</g>'
    tam = (f'<g transform="translate({(v["x0"] + v["x1"]) / 2 + 60},{v["y"]}) scale(-1,1)" filter="url(#adesivo)">'
           f'{TM.draw(TM.POSES["parado"], C.PLAYER[3])}</g>')
    return cap + ari + tat + tam


# ---------------------------------------------------------------- prancha
def lb(x, y, t, size=22, col=INK, anchor="middle", weight=700):
    return (f'<text x="{r(x)}" y="{r(y)}" font-family="Fredoka" font-weight="{weight}" font-size="{size}" fill="{col}" '
            f'text-anchor="{anchor}" stroke="{CREME}" stroke-width="{size * 0.22:.1f}" paint-order="stroke">{t}</text>')


def camera():
    """A mesma conta da câmera do jogo (game/arena/arena.gd _camera) com todos os bichos dentro de sempre_ve."""
    cam = MAPA["camera"]
    x0, y0, x1, y1 = cam["sempre_ve"]
    m = cam["margem"]
    x0, y0, x1, y1 = x0 - m, y0 - m - 110, x1 + m, y1 + m        # +110 em cima: faixa do HUD
    z = min(max(min(1920 / (x1 - x0), 1080 / (y1 - y0)), cam["zoom_min"]), cam["zoom_max"])
    return z, ((x0 + x1) / 2, (y0 + y1) / 2)


def tela():
    """Como fica na tela do jogo (1920×1080), com o zoom e o centro que a câmera do jogo usa."""
    z, (cx, cy) = camera()
    tx, ty = 960 - cx * z, 540 - cy * z
    return f'<g transform="translate({r(tx)},{r(ty)}) scale({z:.4f})">{fundo()}{mapa()}{bichos()}</g>'


def esquema(y0):
    """Planta de corte com medidas em blocos, as zonas de nocaute e o alcance do pulo."""
    z = 0.2
    ko = MAPA["ko"]
    ox, oy = 600, y0 + 40 - ko["cima"] * z
    P = lambda x, y: (ox + x * z, oy + y * z)  # noqa: E731
    out = [f'<rect x="0" y="{y0}" width="1920" height="460" fill="#eaf7f8"/>',
           f'<rect x="{r(P(ko["esq"], 0)[0])}" y="{r(P(0, ko["cima"])[1])}" width="{r((ko["dir"] - ko["esq"]) * z)}" '
           f'height="{r((ko["baixo"] - ko["cima"]) * z)}" fill="#ffffff" stroke="#d42035" stroke-width="3" '
           f'stroke-dasharray="10 7" rx="6"/>']
    s = MAPA["solidos"][0]
    a, b = P(s["x0"], s["y"]), P(s["x1"], s["y"] + s["esp"])
    out.append(f'<rect x="{r(a[0])}" y="{r(a[1])}" width="{r(b[0] - a[0])}" height="{r(b[1] - a[1])}" fill="{LAJE}" '
               f'stroke="{INK}" stroke-width="2"/>')
    for p in MAPA["atravessaveis"]:
        a, b = P(p["x0"], p["y"]), P(p["x1"], p["y"])
        cor = VIGA if p["tipo"] == "viga" else TABUA
        out.append(f'<path d="M{r(a[0])},{r(a[1])} H{r(b[0])}" stroke="{cor}" stroke-width="7" stroke-linecap="round"/>'
                   f'<path d="M{r(a[0])},{r(a[1])} H{r(b[0])}" stroke="{INK}" stroke-width="2" stroke-dasharray="6 5"/>')
    for i, (sx, sy) in enumerate(MAPA["spawns"]):
        q = P(sx, sy)
        out.append(f'<circle cx="{r(q[0])}" cy="{r(q[1] - 6)}" r="6" fill="{C.PLAYER[i]}" stroke="{INK}" stroke-width="1.5"/>')
    # cotas: altura de cada nível e alcance do pulo
    xc = P(s["x1"] + 70, 0)[0]
    for ya, yb, t in ((0, -192, "3 blocos"), (-192, -384, "3 blocos")):
        a, b = P(0, ya)[1], P(0, yb)[1]
        out.append(f'<path d="M{r(xc)},{r(a)} V{r(b)}" stroke="{INK}" stroke-width="2" marker-end="url(#seta)"/>'
                   + lb(xc + 10, (a + b) / 2 + 6, t, 16, anchor="start"))
    out.append(lb(P(0, s["y"] + s["esp"])[0], P(0, s["y"] + s["esp"])[1] + 22,
                  f'laje {(s["x1"] - s["x0"]) // B} blocos (sólida)', 16))
    for p in MAPA["atravessaveis"]:
        nome = "viga" if p["tipo"] == "viga" else "andaime"
        out.append(lb(P((p["x0"] + p["x1"]) / 2, 0)[0], P(0, p["y"])[1] - 10, f'{nome} {(p["x1"] - p["x0"]) // B}', 15))
    out.append(lb(P(0, ko["cima"])[0], P(0, ko["cima"])[1] + 22, "NOCAUTE (sair da linha vermelha)", 16, "#d42035"))
    # texto ao lado
    tx = 1240
    s0 = MAPA["solidos"][0]
    pl = {p["id"]: p for p in MAPA["atravessaveis"]}
    nl, na, nv = (s0["x1"] - s0["x0"]) // B, (pl["andaime_esq"]["x1"] - pl["andaime_esq"]["x0"]) // B, \
        (pl["viga"]["x1"] - pl["viga"]["x0"]) // B
    txt = [("COMO É", 26, INK),
           (f"MAIS ESPAÇO: laje 18 → {nl} blocos, andaimes 4 → {na}, viga 6 → {nv}.", 20, "#1f7a3a"),
           ("A câmera abre mais: os bichos ficam no tamanho de jogo (~80 px).", 20, "#2a4a58"),
           ("1 laje sólida + 2 andaimes + 1 viga: 3 níveis.", 20, "#2a4a58"),
           ("Andaime e viga são atravessáveis: sobe por baixo,", 20, "#2a4a58"),
           ("desce segurando ▼ (como nos jogos de luta de plataforma).", 20, "#2a4a58"),
           ("Cada nível fica 3 blocos acima do outro; o pulo alcança", 20, "#2a4a58"),
           ("~3,9 (tatu ~3,5): todos sobem com 1 pulo.", 20, "#2a4a58"),
           ("Vão de 1 bloco entre andaime e viga: pula sem descer.", 20, "#2a4a58"),
           ("Sai da linha vermelha = nocaute; volta no ar, na sua cor.", 20, "#2a4a58"),
           ("NÃO TEM: destruição, peças, itens, engenhoca.", 20, "#d42035")]
    yy = y0 + 56
    for t, sz, col in txt:
        out.append(lb(tx, yy, t, sz, col, anchor="start", weight=700 if sz > 20 else 500))
        yy += 36 if sz > 20 else 33
    return "".join(out)


def prancha():
    W, H = 1920, 1640
    seta = ('<marker id="seta" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="7" markerHeight="7" orient="auto">'
            f'<path d="M0,0 L10,5 L0,10 z" fill="{INK}"/></marker>')
    corpo = [f'<rect width="{W}" height="{H}" fill="{CREME}"/>',
             lb(W / 2, 58, "ARENA DE TESTE — LAJE DE TESTE (proposta 2: mais espaço)", 42),
             lb(W / 2, 96, "Mapa puro para lapidar o combate dos 4 bichos: 3 níveis, aberto, sem destruição. "
                "Estilo adesivo dos bichos, bichos no tamanho do jogo.", 21, "#2a4a58", weight=500),
             f'<g transform="translate(0,120)"><clipPath id="quadro"><rect width="1920" height="1080" rx="18"/></clipPath>'
             f'<g clip-path="url(#quadro)">{tela()}</g>'
             f'<rect width="1920" height="1080" rx="18" fill="none" stroke="{INK}" stroke-width="4"/></g>',
             lb(24, 160, f"NA TELA (1920×1080, câmera do jogo: zoom {camera()[0]:.2f})", 22, INK, anchor="start"),
             esquema(1190)]
    return doc(W, H, "".join(corpo), defs() + seta), W, H


def camadas():
    """Camadas para a Godot: fundo (paralaxe) e o mapa sem fundo, em px de jogo ×1 a partir da origem do mapa."""
    ko = MAPA["ko"]
    w, h = ko["dir"] - ko["esq"], ko["baixo"] - ko["cima"]
    tr = f'translate({-ko["esq"]},{-ko["cima"]})'
    yield "fundo", doc(w, h, f'<g transform="{tr}">{fundo()}</g>', defs()), w, h
    yield "mapa", doc(w, h, f'<g transform="{tr}">{mapa()}</g>', defs()), w, h


if __name__ == "__main__":
    if "camadas" in sys.argv[1:]:
        for nome, svg, w, h in camadas():
            queue(svg, f"{SRC}/arena_teste_{nome}.svg", f"{OUT}/arena_teste/{nome}.png", w, h, 1)
    else:
        svg, W, H = prancha()
        queue(svg, f"{SRC}/arena_teste_prancha.svg", f"{OUT}/arena_teste_prancha.png", W, H, 1)
    print("arena:", render_all())
