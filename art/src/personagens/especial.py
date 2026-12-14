"""Prancha do ESPECIAL da capivara (proposta, 2026-12-14): a barrinha que enche na luta + 3 opções de especial.

Design C ("adesivo"). Cada opção em 3 quadros (preparo · ativo · resultado). Só proposta: nada disto vai para o jogo
nem para data/golpes.json antes da escolha do usuário.

    python3 art/src/personagens/especial.py      → art/out/personagens/especial_capivara.png
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import capivara as C  # noqa: E402
import visual as V  # noqa: E402
import combate as K  # noqa: E402

INK, CREME = C.INK, V.CREME
AZUL, VERDE, ROSA, AMARELO = C.PLAYER
AGUA, AGUA_D, AGUA_L = "#86d6e8", "#4aa9c6", "#d6f4fa"
CHAO, CHAO_D = "#d9c7a6", "#b9a27c"
OURO = "#ffd84a"
TITULO = "#2a4a58"


# ---------------------------------------------------------------- peças
def bon(pose, col, x=0, y=0, expr=None, fil="adesivo", flip=False, gira=0):
    corpo = C.draw(pose, col, expr)
    sx = -1 if flip else 1
    return (f'<g transform="translate({x},{y}) rotate({gira}) scale({sx},1)" filter="url(#{fil})">{corpo}</g>')


def marreta_gigante(s):
    """Marretão C com a cabeça inchada s× (o cabo e a pegada não mudam; a cabeça cresce para fora das mãos)."""
    def f(col=None):
        m = V.marreta_C(col)
        return m.replace("translate(37.5,0) rotate(90)", f"translate({27 + 10.4 * s:.1f},0) scale({s}) rotate(90)", 1)
    return f


def chao(x0, x1, y=0):
    return (f'<rect x="{x0}" y="{y}" width="{x1 - x0}" height="16" fill="{CHAO}"/>'
            f'<path d="M{x0},{y + 1} H{x1}" stroke="{CHAO_D}" stroke-width="2.4" stroke-linecap="round"/>')


def balao(x, y, txt, R, cor, seed=1, estrela=True, inclina=-8, linhas=True, k_txt=0.42, larg=1.3, fundo=CREME):
    """Balão de quadrinho do design C (borda irregular, sombra na cor de quem fez, letra de tinta)."""
    rnd = random.Random(seed)
    out = [f'<g transform="translate({x},{y})">']
    if linhas:
        for i in range(14):
            a = math.radians(i * 360 / 14 + rnd.uniform(-8, 8))
            r0, r1 = R * 1.35, R * rnd.uniform(1.85, 2.2)
            out.append(f'<path d="M{math.cos(a) * r0 * larg:.1f},{math.sin(a) * r0:.1f} L{math.cos(a) * r1 * larg:.1f},'
                       f'{math.sin(a) * r1:.1f}" stroke="{INK}" stroke-width="1.5" stroke-linecap="round" opacity="0.7"/>')
    bal = V._estrela_irregular(rnd, 12, R, R * 0.74, giro=rnd.uniform(0, 20))
    g = f'<g transform="rotate({inclina}) scale({larg},1)">'
    if estrela:
        g += f'<path d="{V._pol(V._estrela_irregular(rnd, 10, R * 1.3, R * 0.82))}" fill="{OURO}"/>'
    g += (f'<path d="{V._pol(bal)}" fill="{cor}" transform="translate(1.8,2.2)"/>'
          f'<path d="{V._pol(bal)}" fill="{fundo}"/></g>')
    out.append(g)
    tam = R * k_txt
    for dx, dy, c in ((1.2, 1.4, cor), (0, 0, INK)):
        out.append(f'<text x="{dx}" y="{tam * 0.36 + dy:.1f}" text-anchor="middle" font-family="Fredoka" font-weight="700" '
                   f'font-size="{tam:.1f}" fill="{c}" transform="rotate({inclina})">{txt}</text>')
    return "".join(out) + "</g>"


def seta(x0, y0, x1, y1, cor, w=3.0):
    a = math.atan2(y1 - y0, x1 - x0)
    p1 = (x1 - 8 * math.cos(a - 0.5), y1 - 8 * math.sin(a - 0.5))
    p2 = (x1 - 8 * math.cos(a + 0.5), y1 - 8 * math.sin(a + 0.5))
    return (f'<path d="M{x0},{y0} L{x1},{y1}" stroke="{cor}" stroke-width="{w}" stroke-linecap="round"/>'
            f'<path d="M{x1},{y1} L{p1[0]:.1f},{p1[1]:.1f} L{p2[0]:.1f},{p2[1]:.1f} Z" fill="{cor}"/>')


def txt(x, y, t, size=9, col=INK, anchor="middle", inclina=0):
    return (f'<text x="{x}" y="{y}" font-family="Fredoka" font-weight="700" font-size="{size}" fill="{col}" '
            f'text-anchor="{anchor}" transform="rotate({inclina} {x} {y})">{t}</text>')


def linhas_vel(pts, cor=INK, op=0.5, w=1.6):
    return "".join(f'<path d="M{a},{b} L{c},{d}" stroke="{cor}" stroke-width="{w}" stroke-linecap="round" opacity="{op}"/>'
                   for a, b, c, d in pts)


def gotas(cx, cy, n, r0, r1, a0, a1, seed, cor=AGUA):
    rnd = random.Random(seed)
    out = []
    for i in range(n):
        a = math.radians(a0 + (a1 - a0) * (i + rnd.uniform(0.1, 0.9)) / n)
        r = rnd.uniform(r0, r1)
        x, y = cx + math.cos(a) * r, cy + math.sin(a) * r
        s = rnd.uniform(1.6, 3.2)
        rot = math.degrees(a) + 90
        out.append(f'<path d="M0,{-s * 1.6:.1f} Q{s:.1f},0 0,{s:.1f} Q{-s:.1f},0 0,{-s * 1.6:.1f} Z" fill="{cor}" '
                   f'transform="translate({x:.1f},{y:.1f}) rotate({rot:.0f})"/>')
    return "".join(out)


# ---------------------------------------------------------------- A · TCHIBUM (mergulho)
def poca(cx, rx, col, ry=None, fantasma=False):
    ry = ry or rx * 0.24
    if fantasma:
        return (f'<ellipse cx="{cx}" cy="0.5" rx="{rx}" ry="{ry}" fill="none" stroke="{col}" stroke-width="1.6" '
                f'stroke-dasharray="4 3" opacity="0.7"/>')
    return (f'<ellipse cx="{cx}" cy="1.2" rx="{rx + 2.6}" ry="{ry + 2.2}" fill="{col}"/>'
            f'<ellipse cx="{cx}" cy="0.8" rx="{rx}" ry="{ry}" fill="{AGUA_D}"/>'
            f'<ellipse cx="{cx}" cy="0" rx="{rx * 0.9}" ry="{ry * 0.72}" fill="{AGUA}"/>'
            f'<path d="M{cx - rx * 0.62:.1f},{-ry * 0.15:.1f} Q{cx - rx * 0.3:.1f},{-ry * 0.6:.1f} {cx + rx * 0.05:.1f},'
            f'{-ry * 0.32:.1f}" stroke="{AGUA_L}" stroke-width="1.6" fill="none" stroke-linecap="round"/>')


MERGULHO = {"air": -40, "lean": 4, "sq": 1.16, "tool": (8, -54, -96), "tool_back": True, "feet": [(-6, -2, 30), (5, -1, 20)],
            "face": "esforco", "ear": -30, "spin": 118, "spin_c": (0, -36), "look": (1.6, 1.4)}
ESTOURO = dict(K.UP_HIT, air=-26, face="grito", tool=(8, -64, -75), tool_back=False)
RIVAL_PARADO = dict(C.POSES["parado"])
RIVAL_VOA = dict(C.POSES["queda"], face="apanha", air=0)


def tchibum_1():
    o = chao(-110, 110)
    o += poca(52, 30, AZUL)
    o += gotas(52, -2, 7, 8, 16, -170, -10, 3)
    o += '<path d="M-92,-8 Q-60,-120 30,-20" stroke="#ffffff" stroke-width="2" stroke-dasharray="5 5" fill="none" opacity="0.9"/>'
    o += linhas_vel([(-70, -112, -48, -92), (-82, -96, -58, -80), (-60, -126, -40, -104)])
    o += bon(MERGULHO, AZUL, 0, 0)
    o += txt(52, 30, "a poça aparece", 10, TITULO)
    return o


def tchibum_2():
    o = chao(-110, 110)
    o += poca(-92, 24, AZUL, fantasma=True) + poca(-50, 24, AZUL, fantasma=True)
    o += poca(-6, 32, AZUL)
    o += linhas_vel([(-38, -3, -70, -8), (-38, 2, -74, 5), (-34, -6, -60, -14)], AGUA_D, 0.9, 1.8)
    head = C.head_svg(AZUL, "satisfeito", -14, 0, (1.8, -0.2))
    o += (f'<g clip-path="url(#sob_agua)"><g transform="translate(-6,-3) rotate(-4)" filter="url(#adesivo)">{head}</g></g>')
    o += (f'<path d="M-34,-1 Q-6,-5 24,-1 Q-6,3 -34,-1 Z" fill="{AGUA_L}" opacity="0.9"/>'
          f'<path d="M20,-2 Q28,-8 32,-2" stroke="{AGUA_L}" stroke-width="2" fill="none" stroke-linecap="round"/>')
    o += "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="{AGUA_D}" stroke-width="1.2"/>'
                 for x, y, r in ((-42, -10, 2.2), (-50, -18, 1.6), (-36, -22, 1.2)))
    o += seta(-60, -62, 34, -62, AZUL, 3.4)
    o += txt(-13, -70, "anda escondida", 10, TITULO)
    o += bon(RIVAL_PARADO, ROSA, 92, 0, "normal", flip=True)
    o += txt(-6, 30, "só olho, orelha e capacete de fora", 9, TITULO)
    return o


def tchibum_3():
    o = chao(-110, 110)
    col = (f'<path d="M-18,2 Q-14,-26 -9,-44 Q2,-50 13,-44 Q18,-26 22,2 Z" fill="{AGUA}" opacity="0.92"/>'
           f'<path d="M-6,-40 Q-4,-20 -6,0" stroke="{AGUA_L}" stroke-width="2.4" fill="none" stroke-linecap="round"/>')
    o += poca(2, 34, AZUL) + col
    o += gotas(2, -30, 16, 26, 56, -175, -5, 11)
    o += gotas(2, 0, 8, 30, 44, -170, -120, 5) + gotas(2, 0, 8, 30, 44, -60, -10, 6)
    o += bon(ESTOURO, AZUL, 0, 0)
    o += bon(RIVAL_VOA, ROSA, 34, -116, fil="preso_borda", flip=True, gira=22)
    o += linhas_vel([(6, -160, 12, -182), (22, -170, 30, -192), (60, -150, 72, -168)], INK, 0.55)
    o += balao(62, -98, "TCHIBUM!", 24, AZUL, seed=4, k_txt=0.4)
    return o


# ---------------------------------------------------------------- B · OFURÔ (calmaria)
def tina(cx=0, col=AZUL, frente=True, alt=30, larg=34):
    if not frente:      # borda de trás + água
        return (f'<ellipse cx="{cx}" cy="{-alt}" rx="{larg}" ry="6" fill="{C.WOOD_D}"/>'
                f'<ellipse cx="{cx}" cy="{-alt + 0.6}" rx="{larg - 3}" ry="4.4" fill="{AGUA}"/>')
    corpo = f"M{cx - larg},{-alt} L{cx - larg + 4},0 L{cx + larg - 4},0 L{cx + larg},{-alt} Q{cx},{-alt + 7} {cx - larg},{-alt} Z"
    o = f'<path d="{corpo}" fill="{C.WOOD}"/>'
    o += "".join(f'<path d="M{cx + x},{-alt + 5.5 - abs(x) * 0.05:.1f} L{cx + x * 0.9:.1f},-1" stroke="{C.WOOD_D}" '
                 f'stroke-width="1.4" opacity="0.8"/>' for x in (-22, -11, 0, 11, 22))
    o += f'<path d="M{cx + 6},{-alt + 6} L{cx + larg - 1},{-alt} L{cx + larg - 4},0 L{cx + 6},0 Z" fill="#000000" opacity="0.13"/>'
    for yb in (-alt + 9, -6):
        o += (f'<path d="M{cx - larg + 1.5},{yb} Q{cx},{yb + 4} {cx + larg - 1.5},{yb}" stroke="{col}" stroke-width="3.6" '
              f'fill="none"/>')
    o += f'<path d="M{cx - larg + 4},{-alt + 1.4} Q{cx},{-alt + 6.6} {cx + larg - 4},{-alt + 1.4}" stroke="{AGUA_L}" stroke-width="1.8" fill="none"/>'
    return o


def vapor(cx, cy, seed):
    rnd = random.Random(seed)
    return "".join(f'<path d="M{cx + dx},{cy} q-5,-8 0,-16 q5,-8 0,-16" stroke="#ffffff" stroke-width="2.4" fill="none" '
                   f'stroke-linecap="round" opacity="{rnd.uniform(0.6, 0.9):.2f}"/>' for dx in (-18, 0, 18))


def laranjinha(x, y):
    return (f'<g transform="translate({x},{y})" filter="url(#adesivo)"><circle r="5.2" fill="#ffa62b"/>'
            f'<circle cx="1.6" cy="1.4" r="3.4" fill="#e8861a" opacity="0.5"/><circle cx="-1.8" cy="-1.8" r="1.2" fill="#ffd9a0"/>'
            f'<path d="M0,-5 q4,-4 8,-2 q-4,3 -8,2 Z" fill="#5cb85c"/></g>')


RELAXA = {"lean": -4, "tool": (12, -40, -136), "tool_back": True, "feet": [(-7, 0, 0), (7, 0, 0)], "face": "piscar", "ear": 12}
PULA_TINA = dict(C.POSES["pulo"], air=-44, face="satisfeito")
ATACA = dict(C.POSES["rapido"], fx_b=[], face="esforco")
AFUNDA = 22


def capi_tina(expr="piscar"):
    o = tina(frente=False)
    o += (f'<g clip-path="url(#na_tina)"><g transform="translate(0,{AFUNDA})">'
          f'{bon(RELAXA, AZUL, 0, 0, expr)}</g></g>')
    o += laranjinha(13, -78 + AFUNDA)
    o += f'<path d="M-24,-29 Q0,-24 26,-29" stroke="{AGUA_L}" stroke-width="2.6" fill="none" stroke-linecap="round"/>'
    return o + tina()


def ofuro_1():
    o = chao(-110, 110)
    o += tina(frente=False) + tina()
    o += bon(PULA_TINA, AZUL, -4, -16)
    o += "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{CREME}" opacity="0.95"/>' for x, y, r in
                 ((-40, -4, 6), (-48, -10, 4), (40, -4, 6), (48, -10, 4)))
    o += balao(64, -40, "POF!", 13, AZUL, seed=7, estrela=False, linhas=False, k_txt=0.55)
    return o


def ofuro_2():
    o = chao(-110, 110)
    o += (f'<g transform="translate(-26,0)"><circle cx="0" cy="-42" r="50" fill="{AZUL}" opacity="0.08"/>'
          f'<circle cx="0" cy="-42" r="50" fill="none" stroke="{AZUL}" stroke-width="2" stroke-dasharray="6 4"/>'
          + vapor(0, -86, 2) + capi_tina() + "</g>")
    o += bon(ATACA, ROSA, 96, 0, flip=True)
    o += balao(26, -86, "BOING!", 15, AZUL, seed=9, estrela=False, k_txt=0.46)
    return o


def ofuro_3():
    o = chao(-110, 110)
    o += f'<g transform="translate(-18,0)">' + vapor(0, -86, 5) + capi_tina() + "</g>"
    o += bon(RIVAL_VOA, ROSA, 82, -96, fil="preso_borda", flip=True, gira=-26)
    o += "".join(f'<path d="M{a},{b} q6,-5 0,-10 q-6,-5 0,-10" stroke="{INK}" stroke-width="1.5" fill="none" opacity="0.6" '
                 f'transform="rotate(-40 {a} {b})"/>' for a, b in ((52, -66), (60, -58)))
    o += txt(-56, -104, "−8%", 20, "#2f9e5a")
    o += txt(-56, -88, "desamassa", 10, "#2f9e5a")
    return o


# ---------------------------------------------------------------- C · MARRETÃO (marreta gigante)
INCHA = {"lean": -10, "sq": 1.06, "tool": (-2, -60, -100), "tool_back": True, "feet": [(-13, 0, 0), (12, 0, 0)],
         "face": "brilho", "ear": -16}
CRAVA = {"lean": 24, "sq": 0.82, "dy": 6, "tool": (20, -42, 4), "feet": [(-15, 0, 0), (16, 0, 0)], "face": "grito", "ear": 22,
         "helmet_dy": -3}
CANSA = dict(K.GUARDA, lean=20, sq=0.92, dy=3, tool=(-4, -34, 140), tool_back=True, face="esforco", ear=24, fx=[("gotas", -8, -70)])
PUNE = dict(C.POSES["rapido"], fx_b=[])


def zona(x0, x1, col):
    listras = "".join(f'<path d="M{x},-3 l6,0 l-6,8 l-6,0 Z" fill="{col}"/>' for x in range(int(x0) + 4, int(x1), 12))
    return (f'<rect x="{x0}" y="-3" width="{x1 - x0}" height="8" fill="{CREME}" opacity="0.9"/>{listras}'
            f'<rect x="{x0}" y="-3" width="{x1 - x0}" height="8" fill="none" stroke="{col}" stroke-width="1.6" '
            f'stroke-dasharray="4 3"/>')


def caixote(x, s=30):
    return C.crate(x, 0, s)


def marretao_1():
    o = chao(-110, 110)
    o += zona(-10, 90, AZUL)
    o += seta(40, -60, 40, -16, AZUL, 3.2)
    o += caixote(56)
    C.ESTILO["marreta"] = marreta_gigante(2.4)
    o += bon(INCHA, AZUL, -30, 0)
    C.ESTILO["marreta"] = V.marreta_C
    o += linhas_vel([(-98, -150, -88, -150), (-98, -138, -90, -138), (-30, -176, -24, -184), (-14, -168, -6, -174)],
                    INK, 0.55, 1.8)
    o += txt(46, 28, "o chão avisa onde cai", 10, TITULO)
    return o


def marretao_2():
    o = chao(-110, 110)
    o += zona(-10, 90, AZUL)
    rnd = random.Random(4)
    o += "".join(f'<path d="M{x},2 l{rnd.uniform(-6, 6):.1f},5 l{rnd.uniform(-6, 6):.1f},6" stroke="{INK}" stroke-width="1.6" '
                 f'fill="none" opacity="0.7"/>' for x in range(-4, 90, 11))
    for i in range(7):        # caixote em pedaços
        x, y, a = 66 + rnd.uniform(-6, 30), -30 - rnd.uniform(0, 50), rnd.uniform(0, 180)
        o += (f'<rect x="-5" y="-3" width="10" height="6" fill="#d9a066" transform="translate({x:.0f},{y:.0f}) rotate({a:.0f})"/>'
              f'<rect x="-5" y="1" width="10" height="2" fill="#a8733f" transform="translate({x:.0f},{y:.0f}) rotate({a:.0f})"/>')
    C.ESTILO["marreta"] = marreta_gigante(2.4)
    o += bon(CRAVA, AZUL, -40, 0)
    C.ESTILO["marreta"] = V.marreta_C
    o += "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{CREME}"/>' for x, y, r in
                 ((4, -4, 7), (-4, -12, 5), (64, -4, 7), (72, -12, 5), (80, -4, 6)))
    o += bon(RIVAL_VOA, ROSA, 90, -100, fil="preso_borda", flip=True, gira=-30)
    o += balao(8, -122, "KABUM!", 22, AZUL, seed=12, k_txt=0.42)
    return o


def marretao_3():
    o = chao(-110, 110)
    o += "".join(f'<path d="M{x},2 l{d},5 l{-d},6" stroke="{INK}" stroke-width="1.6" fill="none" opacity="0.6"/>'
                 for x, d in ((4, 4), (20, -5), (36, 5), (52, -4), (68, 5), (84, -5)))
    o += bon(CANSA, AZUL, -62, 0)
    o += txt(-62, -108, "40 t parada", 11, "#b03a48")
    o += bon(PUNE, ROSA, 42, 0, flip=True)
    o += balao(-10, -80, "PÁ!", 12, ROSA, seed=2, estrela=False, k_txt=0.62)
    o += txt(40, 28, "quem desviou, pune", 10, TITULO)
    return o


# ---------------------------------------------------------------- a barrinha
def barra(x, y, frac, col, cheia=False, w=46, h=8):
    o = f'<rect x="{x - w / 2 - 2}" y="{y - h / 2 - 2}" width="{w + 4}" height="{h + 4}" rx="{h / 2 + 2}" fill="{CREME}"/>'
    o += f'<rect x="{x - w / 2}" y="{y - h / 2}" width="{w}" height="{h}" rx="{h / 2}" fill="{INK}" opacity="0.55"/>'
    if frac > 0:
        o += (f'<rect x="{x - w / 2}" y="{y - h / 2}" width="{w * frac:.1f}" height="{h}" rx="{h / 2}" '
              f'fill="{OURO if cheia else col}"/>')
    for i in range(1, 4):
        o += f'<path d="M{x - w / 2 + w * i / 4:.1f},{y - h / 2} v{h}" stroke="{CREME}" stroke-width="1" opacity="0.7"/>'
    if cheia:
        o += "".join(V._quatro(x + dx, y + dy, r, "#ffffff") for dx, dy, r in ((-w / 2 - 6, -6, 3.4), (w / 2 + 6, -7, 4.2),
                                                                                (w / 2 - 4, 8, 2.6)))
    return o


def etiqueta(x, y, col, n, frac, cheia=False):
    seta_p = f'<path d="M{x - 7},{y - 12} h14 l-7,9 Z" fill="{col}"/>'
    return (seta_p + f'<text x="{x}" y="{y - 16}" text-anchor="middle" font-family="Fredoka" font-weight="700" font-size="11" '
            f'fill="{col}">P{n}</text>' + barra(x, y + 6, frac, col, cheia))


# ---------------------------------------------------------------- prancha
def prancha():
    from papel import rough
    from svg import doc
    import piloto as P
    V.usa("C")
    lb, card, tb = C.label, C.card, C.text_block
    W, H = 1920, 2450
    b = [f'<rect width="{W}" height="{H}" fill="#a9e4ec"/>',
         lb(W / 2, 62, "ESPECIAL DA CAPIVARA — 3 propostas (escolha 1)", 44).replace("<text ", '<text letter-spacing="2" ', 1),
         lb(W / 2, 100, "A barrinha enche durante a luta; cheia, solta o golpe que só a capivara tem. Vários por luta, "
            "como o Super do Brawl Stars.", 22, TITULO, weight=500)]

    # --- painel da barrinha
    b.append(card(30, 130, 1860, 400))
    b.append(lb(60, 172, "A BARRINHA (igual para todos os bichos)", 26, TITULO, "start"))
    estados = [(0.0, False, "vazia"), (0.5, False, "metade"), (1.0, True, "CHEIA: brilha + \"plim\"")]
    for i, (fr, ch, nm) in enumerate(estados):
        cx, gy = 150 + i * 250, 470
        b.append(f'<path d="M{cx - 95},{gy} H{cx + 105}" stroke="#7fb8c4" stroke-width="5" stroke-linecap="round"/>')
        cena = bon(C.POSES["parado"], AZUL, 0, 0) + etiqueta(10, -112, AZUL, 1, fr, ch)
        b.append(f'<g transform="translate({cx},{gy}) scale(2.0)">{cena}</g>')
        b.append(lb(cx + 10, gy + 40, nm, 21))
    b.append(tb(860, 220, [
        "• <tspan font-weight=\"700\">Enche</tspan> dando golpe (leve +10%, pesado +20%) e um pouco apanhando (+5%):",
        "   quem está perdendo também chega lá. Não enche sozinha com o tempo.",
        "• <tspan font-weight=\"700\">Meta:</tspan> 2 a 4 especiais por luta para cada jogador (o número exato sai jogando).",
        "• <tspan font-weight=\"700\">Cheia:</tspan> fica amarela, brilha e toca um \"plim\" — todo mundo vê quem tem especial.",
        "• <tspan font-weight=\"700\">Botão:</tspan> leve + pesado juntos (X+Y no controle, F+R no teclado).",
        "   Sem botão novo e sem mexer na ENGENHOCA, que continua no botão de especial.",
        "• Não zera quando o bicho cai; usar o especial esvazia tudo.",
    ], 21))

    # --- as 3 opções
    opcoes = [
        ("A · TCHIBUM! (mergulho)", "surpresa / chegar perto", True,
         ["Pula de cabeça numa poça que aparece no chão", "e nada escondida até 40 t: só olho, orelha",
          "e capacete de fora (como capivara de verdade).", "Nenhum golpe pega nela nesse tempo.",
          "Solta o botão: estoura para cima com a marreta", "e joga quem está em cima para o alto.",
          "<tspan font-weight=\"700\">Escapar:</tspan> a poça tem a cor do jogador;", "pule fora. Depois do estouro, 20 t parada."],
         [(tchibum_1, "1 · pula e mergulha (10 t)"), (tchibum_2, "2 · nada escondida (até 40 t)"),
          (tchibum_3, "3 · estoura: TCHIBUM!")]),
        ("B · OFURÔ (calmaria)", "defesa / contra-ataque", False,
         ["Senta numa tina de água quente, laranjinha", "na cabeça, olho fechado; fica parada até 50 t.",
          "Quem bater na tina quica longe (BOING!)", "e fica preso. Enquanto isso, desamassa −8%.",
          "Se ninguém bater, só desamassa.",
          "<tspan font-weight=\"700\">Escapar:</tspan> não bata; espere. A tina não", "protege de cenário nem de engenhoca."],
         [(ofuro_1, "1 · pula na tina (8 t)"), (ofuro_2, "2 · calmaria: quem bate, quica"),
          (ofuro_3, "3 · BOING! e desamassa")]),
        ("C · MARRETÃO (marreta gigante)", "área / força bruta", False,
         ["A cabeça da marreta incha 2,4× por 24 t e o", "chão mostra onde vai cair (listras na cor).",
          "Uma pancada enorme na frente: lança longe", "e quebra blocos (no Derruba, ajuda a",
          "derrubar o mapa).",
          "<tspan font-weight=\"700\">Escapar:</tspan> sair da área listrada. Errou?", "40 t parada: quem desviou, pune."],
         [(marretao_1, "1 · incha e mira (24 t)"), (marretao_2, "2 · KABUM! (área grande)"),
          (marretao_3, "3 · cansada: hora de punir")]),
    ]
    y0 = 550
    CH = 540
    for i, (nome, tipo, rec, linhas, quadros) in enumerate(opcoes):
        y = y0 + i * (CH + 20)
        b.append(card(30, y, 1860, CH))
        b.append(lb(60, y + 50, nome, 30, INK, "start"))
        b.append(lb(60, y + 84, "tipo: " + tipo, 21, TITULO, "start", 500))
        if rec:
            b.append(f'<rect x="440" y="{y + 62}" width="170" height="34" rx="17" fill="#1d6b52"/>'
                     + lb(525, y + 86, "RECOMENDO", 20, "#ffffff"))
        b.append(tb(60, y + 132, linhas, 20, INK, 1.5))
        for j, (fn, legenda) in enumerate(quadros):
            fx = 650 + j * 412
            b.append(f'<rect x="{fx}" y="{y + 16}" width="396" height="{CH - 32}" rx="16" fill="#ffffff" opacity="0.45"/>')
            gx, gy = fx + 198, y + 418
            cena = fn()
            b.append(f'<g clip-path="url(#q{i}{j})"><g transform="translate({gx},{gy}) scale(1.75)">{cena}</g></g>')
            b.append(f'<clipPath id="q{i}{j}"><rect x="{fx}" y="{y + 16}" width="396" height="{CH - 32}" rx="16"/></clipPath>')
            b.append(lb(fx + 198, y + CH - 34, legenda, 21))

    # --- elenco: cada bicho, um TIPO de especial
    ye = y0 + 3 * (CH + 20)
    b.append(card(30, ye, 1860, 200))
    b.append(lb(60, ye + 44, "CADA BICHO, UM TIPO DIFERENTE (ideias só para mostrar o sistema; decide quando chegar a vez de cada um)",
                23, TITULO, "start"))
    b.append(tb(60, ye + 88, [
        "• <tspan font-weight=\"700\">Capivara</tspan> (marreta): a escolhida aqui em cima.",
        "• <tspan font-weight=\"700\">Tatu</tspan> (britadeira): vira bola e quica pelo mapa atropelando.",
        "• <tspan font-weight=\"700\">Ariranha</tspan> (chave): chama a família — 2 ariranhas pequenas atravessam a tela.",
    ], 21))
    b.append(tb(980, ye + 88, [
        "• <tspan font-weight=\"700\">Tamanduá</tspan> (pá): língua comprida puxa um rival para perto (agarrão).",
        "• <tspan font-weight=\"700\">Lobo-guará</tspan> (picareta): salto gigante de perna longa e cai cravando.",
        "Se a capivara ficar com a A (mergulho), nenhum outro bicho mergulha.",
    ], 21))

    V.usa("atual")
    clips = ('<clipPath id="sob_agua" clipPathUnits="userSpaceOnUse"><rect x="-300" y="-300" width="600" height="299.2"/></clipPath>'
             '<clipPath id="na_tina" clipPathUnits="userSpaceOnUse"><rect x="-300" y="-300" width="600" height="272"/></clipPath>')
    defs = rough(seed=8, scale=0.7, freq=0.08) + V.filtros(C.PLAYER) + clips + (
        f'<style>@font-face{{font-family:"Fredoka";src:url(data:font/woff2;base64,{P.FONTE}) format("woff2");}}</style>')
    return doc(W, H, f'<g filter="url(#rough)">{"".join(b)}</g>', defs), W, H


if __name__ == "__main__":
    from svg import queue, render_all
    svg, W, H = prancha()
    queue(svg, f"{C.SRC}/especial.svg", f"{C.OUT}/especial_capivara.png", W, H, 1)
    print("prancha:", render_all())
