"""Golpes da ARIRANHA (proposta, 2026-12-14): os 8 golpes da matriz da bíblia + o kit (3 especiais + SUPER).

Cada golpe em 3 quadros (preparo · ativo · resultado) contra uma capivara rival, com a linha do tempo em ticks.
Números de partida: docs/revisoes/golpes_ariranha.md. Nada disto vai para o jogo nem para data/golpes.json.

    python3 art/src/personagens/golpes_ariranha.py          → art/out/personagens/golpes_ariranha.png
    python3 art/src/personagens/golpes_ariranha.py quadros  → só os quadros soltos (conferir poses)
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import capivara as C  # noqa: E402
import visual as V  # noqa: E402
import ariranha as A  # noqa: E402
import especial as E  # noqa: E402

INK = C.INK
AZUL, VERDE, ROSA, AMARELO = C.PLAYER
TITULO, VERDE_T = "#2a4a58", "#1d6b52"
PREP_C, VERM, CINZA, AZUL_T = E.PREP_C, E.VERM, E.CINZA, "#4aa9c6"
ELA, RIVAL = AZUL, ROSA


# ---------------------------------------------------------------- mãos pelo ombro (nunca "não alcança")
def ombro(pose, side):
    sq = pose.get("sq", 1.0)
    sx, sy = 1 / sq ** 0.5, sq ** 0.5
    lean = pose.get("lean", 0)
    hip = (pose.get("dx", 0), -A.RIG["hip_h"] + pose.get("dy", 0))
    Bp = C.curva_fn(pose.get("curva", 0)) or (lambda p: p)
    om = pose.get("ombro") or (0, 0)
    k = 1.0 if side == "f" else 0.6
    p = Bp(C.add(A.RIG["sh_" + side], (om[0] * k, om[1] * k)))
    return C.add(C.rot((p[0] * sx, p[1] * sy), lean), hip)


def pose(base=None, f=None, b=None, **kw):
    """f / b = (direção do braço em graus: 0 frente, -90 cima, 90 baixo; distância da mão ao ombro ≤ 17; ângulo da
    chave). f = mão da frente (tool), b = mão de trás (tool2)."""
    p = dict(A.POSES[base]) if isinstance(base, str) else dict(base or {})
    p.pop("fx", None)
    p.pop("fx_b", None)
    p.update(kw)
    for lado, chave in (("f", "tool"), ("b", "tool2")):
        m = f if lado == "f" else b
        if m:
            a, d, ta = m
            s = ombro(p, lado)
            p[chave] = (s[0] + math.cos(math.radians(a)) * min(d, 17), s[1] + math.sin(math.radians(a)) * min(d, 17), ta)
    p.setdefault("feet", [(-6, 0, 0), (7, 0, 0)])
    return p


def ari(p, col=ELA, x=0, y=0, k=1.0, flip=False, gira=0, op=1.0):
    with A.vestida():
        corpo = C.draw(p, col)
    sx = -k if flip else k
    o = f' opacity="{op}"' if op < 1 else ""
    return f'<g transform="translate({x},{y}) rotate({gira}) scale({sx},{k})" filter="url(#adesivo)"{o}>{corpo}</g>'


ESPACO = 14                                             # afasta o rival (rostos encostam, não se fundem)


def capi(p, col=RIVAL, x=0, y=0, flip=True, gira=0):
    sx = -1 if flip else 1
    x += ESPACO if x > 0 else -ESPACO if x < 0 else 0
    return f'<g transform="translate({x},{y}) rotate({gira}) scale({sx},1)" filter="url(#adesivo)">{C.draw(p, col)}</g>'


R_PARADO = dict(C.POSES["parado"], face="normal")
R_APANHA = dict(C.POSES["parado"], lean=-16, face="apanha", ear=26)
R_VOA = dict(C.POSES["queda"], face="apanha", air=0)
R_CRAVA = dict(C.POSES["pouso"], face="tonto", sq=0.72, dy=8, fx=[])


def bal(x, y, t, R=17, seed=1, cor=ELA):
    return E.balao(x, y, t, R * 1.3, cor, seed=seed, k_txt=0.46)


def fx(items):
    return C.fx_draw(items)


def onda_som(cx, cy, lados=(1, -1), n=3, r0=16, dr=10):
    out = ""
    for s in lados:
        for i in range(n):
            r = r0 + i * dr
            a0, a1 = -40, 40
            p0 = (cx + s * r * math.cos(math.radians(a0)), cy + r * math.sin(math.radians(a0)))
            p1 = (cx + s * r * math.cos(math.radians(a1)), cy + r * math.sin(math.radians(a1)))
            out += (f'<path d="M{p0[0]:.1f},{p0[1]:.1f} A{r},{r} 0 0 {1 if s > 0 else 0} {p1[0]:.1f},{p1[1]:.1f}" '
                    f'stroke="#ffffff" stroke-width="{3.4 - i * 0.7:.1f}" fill="none" stroke-linecap="round" '
                    f'opacity="{0.95 - i * 0.2:.2f}"/>')
    return out


def tracejado(pts, cor=INK, op=0.55):
    d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    return f'<path d="{d}" stroke="{cor}" stroke-width="1.6" fill="none" stroke-dasharray="4 3" opacity="{op}"/>'


def faixa_aviso(x0, x1, y=0, op=1.0):
    out = f'<g opacity="{op}"><rect x="{x0}" y="{y - 2}" width="{x1 - x0}" height="5" fill="{AMARELO}"/>'
    for x in range(int(x0) + 4, int(x1) - 4, 14):
        out += f'<path d="M{x},{y - 2} l5,2.5 l-5,2.5" stroke="{INK}" stroke-width="1.4" fill="none"/>'
    return out + "</g>"


# ---------------------------------------------------------------- os quadros (mundo: chão em y=0, ela em x=0)
GUARDA = pose("parado")
GUARDA_TUCK = (100, 11, 160)                           # mão de trás recolhida no peito, chave para trás


def seq_1():
    p = pose("parado", lean=14, feet=[(-11, 0, 0), (13, 0, 0)], f=(-4, 17, -4), b=GUARDA_TUCK, face="esforco",
             ear=10, curva=6)
    return (capi(R_APANHA, x=78) + ari(p) + fx([("arco", 8, -46, 36, -40, 2, 5)]) + bal(60, -78, "TIC!", 13, 2))


def seq_2():
    p = pose("parado", lean=16, feet=[(-12, 0, 0), (14, 0, 0)], f=(115, 10, 150), b=(-6, 17, -2), tool2_front=True,
             face="esforco", ear=14, curva=8)
    return (capi(dict(R_APANHA, lean=-20), x=82) + ari(p) + fx([("arco", 4, -46, 38, -30, 4, 5)])
            + bal(62, -78, "TIC!", 13, 3))


def seq_3():
    p = pose("parado", lean=20, sq=0.94, dy=2, feet=[(-13, 0, 0), (15, 0, 0)], f=(-28, 17, -55), b=(18, 17, 50),
             tool2_front=True, face="grito", ear=18, curva=8)
    return (capi(dict(R_VOA, air=-34), x=104, gira=-20)
            + fx([("elipse", 40, -44, 20, 20, 0, 330, 5)]) + ari(p) + bal(56, -100, "TRRAC!", 16, 4))


def alav_1():
    p = pose("parado", lean=18, sq=0.84, dy=6, feet=[(-12, 0, 0), (12, 0, 0)], f=(95, 15, 120), b=GUARDA_TUCK,
             face="forca", ear=-12, curva=10, head=-6)
    return capi(R_PARADO, x=74) + ari(p)


def alav_2():
    p = pose("parado", lean=-10, sq=1.14, dy=-1, air=-6, feet=[(-5, 0, 20), (6, 0, 10)], f=(-82, 17, -84),
             b=(150, 8, 160), face="grito", ear=-20, head=-16, curva=-8)
    return (capi(dict(R_VOA, air=-52), x=62, gira=-10) + fx([("arco", 6, -52, 36, 50, -70, 7)]) + ari(p)
            + bal(40, -118, "TÓC!", 15, 5))


def alav_3():
    p = pose("pulo", air=-56, lean=6, f=(-60, 16, -70), b=(170, 10, 190), face="esforco", ear=-18)
    return (capi(dict(R_VOA, air=-130), x=52, gira=-30) + fx([("linhas_v", -6, -4, 3, 20)]) + ari(p)
            + tracejado([(10, -70), (20, -110), (28, -140)]))


def rab_1():
    p = pose("parado", lean=36, sq=0.86, dy=7, head=-28, feet=[(-13, 0, 0), (12, 0, 0)], f=(70, 12, 130),
             b=(80, 10, 140), face="forca", ear=16, rabo=((-22, -18), (-36, -28)), curva=10)
    return capi(R_PARADO, x=76) + ari(p)


def rab_2():
    # meia volta: ela gira de costas e o rabo varre baixo pela frente (pega dos dois lados)
    p = pose("parado", lean=40, sq=0.84, dy=9, head=-30, feet=[(-12, 0, 0), (11, 0, 0)], f=(80, 12, 130),
             b=(90, 10, 140), face="esforco", ear=24, rabo=((-24, -4), (-44, -3)), curva=12)
    return (capi(dict(R_APANHA, air=-12, lean=-24), x=72)
            + fx([("elipse", 0, -8, 46, 9, 200, 520, 6)]) + ari(p, flip=True) + bal(46, -40, "VAP!", 13, 6))


def rab_3():
    p = pose("parado", lean=20, sq=0.9, dy=4, feet=[(-12, 0, 0), (12, 0, 0)], f=(-10, 15, -30), b=GUARDA_TUCK,
             face="satisfeito", ear=10, rabo=((-22, -6), (-34, -2)))
    return (capi(dict(R_APANHA, air=-40, lean=-30), x=70) + ari(p) + E.seta(28, -60, 40, -92, VERDE_T, 2.4)
            + E.txt(16, -98, "→ Alavanca", 11, VERDE_T))


def torp_1():
    p = pose("corre_contato", f=(10, 16, 0), b=(30, 14, -10), tool2_front=True)
    return capi(R_PARADO, x=112) + ari(p) + fx([("linhas", -30, -44, 4, 22)])


def torp_2():
    p = pose("esquiva", air=-10, lean=80, dy=10, head=-62, f=(-6, 17, -4), b=(4, 17, 6), tool2_front=True,
             feet=[(-17, -10, 165), (-13, -7, 170)], face="grito", ear=34, rabo=((-38, -14), (-54, -12)))
    return (capi(R_APANHA, x=100) + fx([("linhas", -50, -26, 5, 26)]) + ari(p, x=10) + bal(72, -58, "FIUM!", 15, 7))


def torp_3():
    p = pose("esquiva", f=(-4, 15, -4), b=(6, 15, 6), tool2_front=True, face="satisfeito", fx=[])
    return (capi(dict(R_VOA, air=-40), x=140, gira=-14) + fx([("poeira", 46, 0, 0.7)]) + ari(p, x=16)
            + tracejado([(92, -24), (118, -44)]))


def moi_1():
    p = pose("pulo", air=-48, lean=-6, f=(-150, 15, -170), b=(-170, 13, -190), face="esforco", ear=-10)
    return capi(dict(R_PARADO, air=0), x=70) + ari(p)


def moi_2():
    p = pose("pulo", air=-46, lean=10, f=(-10, 17, -10), b=(170, 14, 180), spin=70, spin_c=(0, -34), face="grito",
             ear=20)
    return (capi(dict(R_APANHA, air=-34), x=66) + fx([("elipse", 2, -82, 36, 36, -150, 150, 6)]) + ari(p)
            + bal(54, -112, "VUP!", 14, 8))


def moi_3():
    p = pose("pulo", air=-54, lean=4, sq=1.04, f=(-20, 15, -20), b=(150, 12, 170), face="satisfeito", ear=-6)
    return (capi(dict(R_VOA, air=-110), x=78, gira=-24) + ari(p) + E.txt(-4, -2, "paira 10 t", 10, VERDE_T)
            + tracejado([(40, -86), (56, -112)]))


def pre_1():
    p = pose("pulo", air=-74, sq=1.1, lean=0, f=(-96, 16, -96), b=(-84, 16, -80), face="forca", ear=-16,
             feet=[(-7, -6, 30), (6, -4, 20)])
    return capi(R_PARADO, x=36) + ari(p, x=-6)


def pre_2():
    p = pose("queda", air=-50, lean=26, sq=1.06, head=-10, f=(64, 16, 88), b=(76, 15, 94), tool2_front=True,
             face="grito", ear=36, feet=[(-12, -4, -10), (8, -6, 20)])
    return (capi(dict(R_APANHA, lean=-6), x=40) + fx([("linhas_v", 0, -88, 3, 22)]) + ari(p, x=4)
            + bal(56, -82, "PLÉC!", 14, 9))


def pre_3():
    p = pose("pouso", f=(40, 15, 60), b=GUARDA_TUCK, face="satisfeito")
    return (capi(dict(R_CRAVA, air=-26), x=50) + fx([("poeira", 50, 0, 0.8), ("racha", 50, 0, 1.0)]) + ari(p)
            + tracejado([(50, -80), (50, -50)]))


def dup_1():
    p = pose("pesado_prep", face="forca")
    return capi(R_PARADO, x=80) + ari(p) + fx([("brilho", -10, -76, 7)])


def dup_2():
    p = dict(A.POSES["pesado_golpe"])
    p.pop("fx", None)
    return (capi(R_APANHA, x=82) + ari(p) + fx([("estrela", 54, -28, 12), ("poeira", 54, 0, 0.8)])
            + bal(60, -70, "CRÉC!", 17, 10))


def dup_3():
    p = pose("pesado_golpe", face="satisfeito", sq=0.92, dy=3, f=(30, 16, 40), b=(15, 16, 8))
    return capi(dict(R_VOA, air=-62), x=136, gira=-26) + ari(p) + tracejado([(84, -30), (112, -58)])


def tes_1():
    p = pose("pulo", air=-56, lean=-10, sq=1.08, f=(-70, 17, -75), b=(80, 16, 85), face="forca", ear=-20,
             feet=[(-8, -3, 30), (6, -1, 20)])
    return capi(dict(R_PARADO, air=-60), x=78) + ari(p) + E.txt(-2, -2, "freia no ar", 10, VERDE_T)


def tes_2():
    p = pose("pulo", air=-54, lean=18, sq=0.96, f=(8, 17, -30), b=(-4, 17, 34), tool2_front=True, face="grito",
             ear=20, feet=[(-12, -2, 20), (6, -3, 10)])
    return (capi(dict(R_APANHA, air=-56), x=80) + fx([("estrela", 54, -98, 12)]) + ari(p)
            + bal(56, -134, "TCHAC!", 16, 11))


def tes_3():
    p = pose("queda", air=-40, f=(-30, 15, -40), b=(20, 15, 30), face="satisfeito")
    return capi(dict(R_VOA, air=-116), x=134, gira=-34) + ari(p) + tracejado([(86, -100), (112, -128)])


def ber_1():
    p = pose("parado", lean=-16, sq=1.13, f=(150, 12, 170), b=(160, 10, 180), face="forca", head=-12, ear=-18,
             curva=-10)
    return capi(R_PARADO, x=80) + capi(dict(R_PARADO), col=VERDE, x=-80, flip=False) + ari(p)


def ber_2():
    p = pose("parado", lean=4, sq=0.94, dy=2, f=(40, 15, 60), b=(140, 13, 160), face="grito", head=-10, ear=-30,
             feet=[(-12, 0, 0), (12, 0, 0)])
    return (capi(dict(R_APANHA, air=-6), x=82) + capi(dict(R_APANHA, air=-6), col=VERDE, x=-82, flip=False)
            + onda_som(12, -66, r0=18, dr=11) + fx([("onda", 0, 0, 64, 0.8)]) + ari(p) + bal(10, -112, "ÔÔNK!", 17, 12))


def ber_3():
    p = pose("parado", face="satisfeito", f=(-10, 14, -20), b=GUARDA_TUCK)
    return (capi(dict(R_VOA, air=-26), x=120, gira=-16) + capi(dict(R_VOA, air=-26), col=VERDE, x=-120, flip=False, gira=16)
            + ari(p) + E.seta(40, -40, 72, -52, INK, 2.4) + E.seta(-34, -40, -66, -52, INK, 2.4))


def zig_1():
    p = pose("parado", lean=34, sq=0.86, dy=6, head=-24, feet=[(-14, 0, 0), (12, 0, 0)], f=(10, 14, 0),
             b=(20, 13, -10), tool2_front=True, face="brilho", ear=10)
    return (capi(R_PARADO, x=70) + tracejado([(10, -24), (170, -24), (170, -32), (10, -40), (-14, -40)])
            + E.txt(170, -46, "vai e volta", 12, VERDE_T, "end") + ari(p, x=-30))


def zig_2():
    p = pose("esquiva", air=-14, lean=62, dy=6, head=-44, f=(-4, 17, 0), b=(6, 17, 10), tool2_front=True,
             feet=[(-16, -12, 150), (-10, -10, 160)], face="grito", ear=30, rabo=((-34, -16), (-50, -14)))
    return (ari(p, x=-30, op=0.3) + capi(dict(R_APANHA), x=46) + ari(p, x=112) + bal(64, -76, "ZIP!", 13, 13))


def zig_3():
    p = pose("esquiva", air=-14, lean=62, dy=6, head=-44, f=(-4, 17, 0), b=(6, 17, 10), tool2_front=True,
             feet=[(-16, -12, 150), (-10, -10, 160)], face="satisfeito", ear=30, rabo=((-34, -16), (-50, -14)))
    return (capi(dict(R_VOA, air=-70), x=64, gira=-24) + ari(p, x=100, flip=True, op=0.3) + ari(p, x=0, flip=True)
            + bal(70, -112, "ZAP!", 13, 14))


def cam_1():
    p = pose("pouso", f=(30, 14, 20), b=(40, 13, 30), tool2_front=True, face="forca")
    return capi(dict(R_PARADO, air=-50), x=52) + ari(p)


def cam_2():
    p = pose("pulo", air=-40, lean=0, sq=0.94, f=(-20, 17, -20), b=(160, 16, 170), spin=150, spin_c=(0, -36),
             face="grito", ear=30, feet=[(-6, -10, 60), (6, -12, 80)])
    return (capi(dict(R_APANHA, air=-54), x=56) + fx([("elipse", 0, -76, 34, 34, -60, 260, 6)]) + ari(p)
            + bal(46, -128, "VUPT!", 14, 15))


def cam_3():
    p = pose("pulo", air=-92, lean=0, sq=0.94, f=(-30, 17, -30), b=(150, 16, 160), spin=320, spin_c=(0, -36),
             face="grito", ear=-10, feet=[(-6, -10, 60), (6, -12, 80)])
    return (capi(dict(R_VOA, air=-150), x=58, gira=-30) + fx([("elipse", 0, -128, 34, 34, -100, 220, 6)])
            + ari(p) + tracejado([(0, -20), (0, -80)]))


def familia(x, k, col=ELA, face="grito", passo=0):
    p = pose("corre_contato" if passo == 0 else "corre_passagem", face=face)
    return ari(p, col=col, x=x, k=k)


def ban_1():
    p = pose("parado", lean=-14, sq=1.1, f=(-100, 17, -95), b=(150, 10, 170), face="grito", head=-14, ear=-24,
             curva=-8)
    return (faixa_aviso(24, 250) + capi(R_PARADO, x=180) + ari(p) + onda_som(12, -70, lados=(-1,), n=2)
            + bal(40, -112, "ÔÔNK!", 16, 16) + E.seta(60, -20, 140, -20, VERDE_T, 2.4))


def ban_2():
    return (faixa_aviso(24, 250, op=0.5) + ari(pose("parado", face="satisfeito", f=(-90, 16, -90)), x=-10)
            + familia(56, 0.62, passo=1) + familia(110, 0.66) + capi(dict(R_APANHA), x=182) + familia(160, 0.7)
            + fx([("poeira", 40, 0, 0.6), ("poeira", 96, 0, 0.6)]) + bal(180, -62, "TUM!", 12, 17))


def ban_3():
    return (capi(dict(R_VOA, air=-66), x=236, gira=-26) + familia(250, 0.62, passo=1) + familia(176, 0.86)
            + ari(pose("parado", face="vitoria", f=(-95, 17, -95), b=GUARDA_TUCK), x=-10)
            + bal(206, -124, "ÔÔNK!", 14, 18))


# ---------------------------------------------------------------- os golpes
# (nome, entrada, número curto, linhas, tempo [(fase, ticks, cor)], quadros [(fn, legenda)], escala, chão)
MATRIZ = [
    ("SEQUÊNCIA: Beliscão → Beliscão → Catraca", "leve, leve, leve (chão)", "8 + 8 + 14 t · 2 + 2 + 4% · lança 35°",
     ["Duas beliscadas rápidas, uma com cada chave, e a Catraca: as duas giram juntas e lançam.",
      "Encadeada, leva 24 t (a da capivara, 35 t): mais rápida, mais fraca (8% contra 11%) e de perto."],
     [("Beliscão", [("prep", 2), ("ativo", 1), ("segura", 2)]), ("Beliscão", [("prep", 2), ("ativo", 1), ("segura", 2)]),
      ("Catraca", [("prep", 3), ("ativo", 2), ("segura", 3), ("volta", 6)])],
     [(seq_1, "1 · Beliscão (frente)"), (seq_2, "2 · Beliscão (trás)"), (seq_3, "3 · TRRAC! lança")], 1.55),
    ("ALAVANCA", "leve + ▲ (chão)", "13 t · 4% · lança 85°",
     ["A chave entra por baixo e sobe como alavanca: lança quase reto para cima.",
      "Ela pula atrás: com 2 pulos no ar, persegue mais longe que qualquer um."],
     [("", [("prep", 3), ("ativo", 2), ("segura", 2), ("volta", 6)])],
     [(alav_1, "1 · agacha"), (alav_2, "2 · TÓC! para cima"), (alav_3, "3 · pula atrás")], 1.25),
    ("RABADA", "leve + ▼ (chão)", "11 t · 3% · levanta",
     ["Meia volta baixa: o rabo de remo varre o chão e pega dos DOIS lados (quem passou por trás também).",
      "Levanta o alvo, que fica preso 14 t: dá tempo de emendar a Alavanca."],
     [("", [("prep", 2), ("ativo", 2), ("segura", 2), ("volta", 5)])],
     [(rab_1, "1 · abaixa"), (rab_2, "2 · VAP! rabo varre"), (rab_3, "3 · → Alavanca")], 1.55),
    ("TORPEDO", "leve correndo", "20 t · 4% · lança 20°",
     ["Mergulha de cabeça com as duas chaves na frente e desliza ~2 blocos.",
      "Chega de longe e pune: correndo a 11 blocos/s, ninguém foge dela no chão."],
     [("", [("prep", 2), ("ativo", 8, "ativo: desliza"), ("volta", 10)])],
     [(torp_1, "1 · corre"), (torp_2, "2 · FIUM! mergulha"), (torp_3, "3 · desliza e lança")], 1.3),
    ("MOINHO", "leve no ar", "13 t · 3% · 65°, paira 10 t",
     ["Cambalhota para a frente com as chaves abertas: acerta em volta e ela paira 10 t.",
      "Daí sai o Prego (garantido) ou um dos 2 pulos no ar (leitura)."],
     [("", [("prep", 2), ("ativo", 4), ("segura", 2), ("volta", 5)])],
     [(moi_1, "1 · chaves atrás"), (moi_2, "2 · VUP! gira"), (moi_3, "3 · paira")], 1.25),
    ("PREGO", "leve + ▼ no ar", "17 t · 4% · −75° → quica",
     ["As duas chaves descem juntas, como quem prega: crava quem está embaixo, que quica.",
      "Fecha a perseguição no ar perto do chão."],
     [("", [("prep", 4), ("ativo", 4), ("segura", 2), ("volta", 7)])],
     [(pre_1, "1 · chaves no alto"), (pre_2, "2 · PLÉC! crava"), (pre_3, "3 · quica")], 1.2),
    ("CHAVE DUPLA (e o Arremate)", "pesado (chão) · Arremate: pesado na segura do 2º Beliscão", "30 t · 10% · lança 40°",
     ["As duas chaves vão atrás e fecham em X na frente: o POW dela. Recarga 42 t (capivara 54).",
      "Arremate: o mesmo golpe com preparo 6, saindo do 2º Beliscão que acertou = 14% garantido."],
     [("", [("prep", 16, "preparo"), ("ativo", 3), ("segura", 4), ("volta", 7, "volta (errou: 22)")])],
     [(dup_1, "1 · chaves atrás"), (dup_2, "2 · CRÉC! em X"), (dup_3, "3 · lança")], 1.3),
    ("TESOURADA", "pesado no ar", "27 t · 9% · lança 45°",
     ["Freia no ar, abre as chaves (uma em cima, outra embaixo) e fecha como tesoura na frente.",
      "Não cai como o Pilão da capivara: é o golpe forte da perseguição no ar. Quebra o caixote que acertar."],
     [("", [("prep", 10, "preparo (freia)"), ("ativo", 3), ("segura", 4), ("volta", 10)])],
     [(tes_1, "1 · abre no ar"), (tes_2, "2 · TCHAC! fecha"), (tes_3, "3 · lança")], 1.15),
]
KIT = [
    ("▼ BERRO", "especial + ▼", "22 t · 3% · empurra 30° · recarga 4 s",
     ["Enche o peito e solta o berro da ariranha: a onda empurra quem está perto, dos DOIS lados.",
      "É o \"sai de perto\" de quem é leve. No ar também (para de cair no berro)."],
     [("", [("prep", 6, "enche o peito"), ("ativo", 4, "onda"), ("volta", 12)])],
     [(ber_1, "1 · enche o peito"), (ber_2, "2 · ÔÔNK!"), (ber_3, "3 · empurra os dois")], 1.15),
    ("► ZIGUE-ZAGUE", "especial + ► (ou sem direção)", "32 t · 2 + 4% · lança 65° · recarga 2,5 s",
     ["Dispara ~2 blocos atravessando o rival (ZIP! prende), vira e volta (ZAP! lança).",
      "ENTRA E SAI: termina onde começou. No ar vai e volta reto, sem cair, 1 vez por pulo."],
     [("", [("prep", 4), ("ativo", 8, "ida"), ("segura", 2, "vira"), ("ativo", 8, "volta"), ("volta", 10, "parada")])],
     [(zig_1, "1 · prepara"), (zig_2, "2 · ZIP! atravessa"), (zig_3, "3 · ZAP! e volta")], 1.25),
    ("▲ CAMBALHOTA DUPLA", "especial + ▲", "3 + 18 t · 2 + 4% · lança 80° · recarga 3 s",
     ["Duas cambalhotas para cima com as chaves abertas (~3 blocos): a 1ª prende, a 2ª lança.",
      "Serve para subir e voltar ao mapa. Depois cai livre (pode atacar e esquivar)."],
     [("", [("prep", 3), ("ativo", 9, "1ª"), ("ativo", 9, "2ª"), ("livre", 16, "cai livre")])],
     [(cam_1, "1 · agacha"), (cam_2, "2 · VUPT! 1ª"), (cam_3, "3 · 2ª lança")], 1.0),
    ("★ O BANDO (SUPER)", "barrinha cheia · leve + pesado juntos", "3 + 3 + 7% · lança 35° forte",
     ["Ela berra e a família (todas de capacete) atravessa correndo a faixa à frente dela.",
      "As 2 primeiras prendem e arrastam; a mãe lança. Não para se levar golpe. Escapar: pular a faixa."],
     [("", [("prep", 20, "berra (não para)"), ("ativo", 24, "o bando passa"), ("volta", 30, "parada")])],
     [(ban_1, "1 · chama o bando"), (ban_2, "2 · a família passa"), (ban_3, "3 · a mãe lança")], 1.0),
]

FASE_COR = {"prep": PREP_C, "ativo": VERM, "segura": AZUL_T, "volta": CINZA, "livre": "#c9d3da"}
FASE_NOME = {"prep": "prep", "ativo": "ativo", "segura": "segura", "volta": "volta", "livre": "cai livre"}


def linha(x, y, grupos, k):
    """Linha do tempo: grupos = [(nome do golpe, [(fase, ticks[, nome])])]. Número dentro da fase; nome da fase embaixo
    (só se couber); nome do golpe em cima (quando a linha tem mais de um golpe)."""
    o, cx = "", x
    for gnome, fases in grupos:
        g0 = cx
        for f in fases:
            fase, t = f[0], f[1]
            nm = f[2] if len(f) > 2 else FASE_NOME[fase]
            w = t * k
            o += f'<rect x="{cx:.0f}" y="{y}" width="{w:.0f}" height="26" fill="{FASE_COR[fase]}"/>'
            o += f'<path d="M{cx:.0f},{y} v26" stroke="#ffffff" stroke-width="2"/>'
            if w >= 18:
                o += C.label(cx + w / 2, y + 19, f"{t}", 16, "#ffffff" if fase in ("ativo", "volta") else INK)
            if w >= 7.6 * len(nm) + 6:
                o += C.label(cx + w / 2, y + 46, nm, 15, TITULO, weight=500)
            cx += w
        if gnome:
            o += C.label((g0 + cx) / 2, y - 8, gnome, 16, INK)
            o += f'<path d="M{g0 + 2:.0f},{y - 3} H{cx - 2:.0f}" stroke="{INK}" stroke-width="1.4" opacity="0.5"/>'
    return o + C.label(cx + 10, y + 19, f"= {round((cx - x) / k)} t", 16, TITULO, "start")


# quadro de cada cartão: (escala, x do chão dela no quadro, px)
QUADRO = {"SEQUÊNCIA": (1.4, 66), "ALAVANCA": (1.05, 90), "RABADA": (1.4, 96), "TORPEDO": (1.25, 60),
          "MOINHO": (1.05, 84), "PREGO": (1.2, 96), "CHAVE DUPLA": (1.3, 64), "TESOURADA": (1.0, 76),
          "▼ BERRO": (1.0, 142), "► ZIGUE-ZAGUE": (1.1, 70), "▲ CAMBALHOTA DUPLA": (0.92, 120),
          "★ O BANDO (SUPER)": (0.92, 50)}
FH = 270
ATRIB = [("Força", 2), ("Rapidez", 5), ("Alcance", 1), ("Peso", 2), ("Mobilidade", 5)]
MAPA = [("leve", ["Sequência", "Alavanca", "Rabada", "Torpedo", "Moinho", "Prego"]),
        ("pesado", ["Chave dupla", "Chave dupla", "Chave dupla", "—", "Tesourada", "Tesourada"]),
        ("especial", ["Zigue-zague", "Cambalhota", "Berro", "—", "os mesmos", "—"])]
COLS = ["frente", "▲", "▼", "correndo", "no ar", "▼ no ar"]


def cartao(x, y, w, h, g, i):
    import textwrap
    nome, entrada, num, linhas, grupos, quadros_, _ = g
    lb = C.label
    chave = next((k for k in QUADRO if nome.startswith(k)), None)
    k, ox = QUADRO.get(chave, (1.3, 70))
    b = [C.card(x, y, w, h)]
    if nome.startswith("★"):
        b.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="22" fill="none" stroke="{E.OURO}" stroke-width="6"/>')
    b.append(lb(x + 26, y + 46, nome, 29, INK, "start"))
    b.append(lb(x + 26, y + 76, entrada, 18, VERDE_T, "start"))
    b.append(lb(x + w - 26, y + 46, num, 19, TITULO, "end"))
    fw, fh, fy = (w - 52 - 2 * 12) / 3, FH, y + 92
    for j, (fn, leg) in enumerate(quadros_):
        fx_ = x + 26 + j * (fw + 12)
        cid = f"q{i}{j}"
        b.append(f'<rect x="{fx_:.0f}" y="{fy}" width="{fw:.0f}" height="{fh}" rx="14" fill="#ffffff" opacity="0.45"/>')
        b.append(f'<clipPath id="{cid}"><rect x="{fx_:.0f}" y="{fy}" width="{fw:.0f}" height="{fh}" rx="14"/></clipPath>')
        gy = fy + fh - 34
        b.append(f'<g clip-path="url(#{cid})"><path d="M{fx_:.0f},{gy} h{fw:.0f}" stroke="#7fb8c4" stroke-width="4"/>'
                 f'<g transform="translate({fx_ + ox:.0f},{gy}) scale({k})">{fn()}</g></g>')
        b.append(lb(fx_ + fw / 2, fy + fh - 9, leg, 18))
    tot = sum(f[1] for _, fs in grupos for f in fs)
    yl = fy + fh + 38
    b.append(linha(x + 26, yl, grupos, min(30.0, (w - 150) / tot)))
    txt = textwrap.wrap(" ".join(linhas), 96)
    b.append(C.text_block(x + 26, yl + 86, txt, 17, INK, 1.42))
    return "".join(b)


def prancha():
    from papel import rough
    from svg import doc
    import piloto as P
    V.usa("C")
    lb, card, tb = C.label, C.card, C.text_block
    W, cw, ch, gap = 1920, 920, 560, 20
    y_m = 590
    y_k = y_m + 4 * (ch + gap) + 70
    y_f = y_k + 2 * (ch + gap)
    H = y_f + 290
    b = [f'<rect width="{W}" height="{H}" fill="#a9e4ec"/>',
         lb(W / 2, 62, "ARIRANHA — os golpes (proposta)", 44),
         lb(W / 2, 100, "A RÁPIDA: entra e sai, combos de golpes fracos, persegue no ar. Mesmos botões, mesma matriz e "
            "mesma caixa 48×72 da capivara.", 22, TITULO, weight=500)]
    # como ela joga
    b.append(card(30, 130, 900, 400))
    b.append(lb(60, 174, "COMO ELA JOGA", 26, TITULO, "start"))
    for r, (nm, v) in enumerate(ATRIB):
        yy = 222 + r * 46
        b.append(lb(60, yy + 8, nm, 21, INK, "start"))
        for q in range(5):
            cx = 230 + q * 40
            b.append(f'<rect x="{cx}" y="{yy - 12}" width="32" height="24" rx="7" fill="{ELA if q < v else "#ffffff"}" '
                     f'opacity="{1 if q < v else 0.7}"/>')
        b.append(f'<rect x="{230 + 2 * 40 - 3}" y="{yy - 15}" width="38" height="30" rx="9" fill="none" stroke="{ROSA}" '
                 f'stroke-width="3" stroke-dasharray="5 3"/>')
    b.append(lb(60, 470, "rosa tracejado = capivara (3 em tudo)", 16, TITULO, "start", 500))
    b.append(tb(470, 222, ["• Corre 11 blocos/s (capivara 9).", "• 2 pulos no ar (capivara 1).",
                           "• Leve: apanhou, voa 15% mais longe.", "• Golpes curtos: alcance 24–60 px",
                           "  (capivara 42–91).", "• Esquiva = deslize de barriga,",
                           "  mesmos tempos de todos."], 19, INK, 1.5))
    b.append(card(950, 130, 940, 400))
    b.append(lb(980, 174, "QUAL BOTÃO SOLTA O QUÊ", 26, TITULO, "start"))
    for c, nm in enumerate(COLS):
        b.append(lb(1110 + c * 128 + 60, 222, nm, 19, TITULO))
    for r, (bt, nomes) in enumerate(MAPA):
        yy = 262 + r * 74
        b.append(lb(980, yy + 30, bt, 21, INK, "start"))
        for c, nm in enumerate(nomes):
            cx = 1110 + c * 128
            esp = bt == "especial"
            b.append(f'<rect x="{cx}" y="{yy}" width="120" height="46" rx="12" fill="{"#fff3c4" if esp else "#ffffff"}" '
                     f'opacity="{0.5 if nm in ("—",) else 0.95}"/>')
            b.append(lb(cx + 60, yy + 29, nm, 15 if len(nm) > 9 else 17))
    b.append(tb(980, 492, ["★ SUPER O Bando: barrinha cheia + leve e pesado juntos (regras da barrinha iguais às da capivara)."],
                17, VERDE_T))
    # os 8 golpes
    b.append(lb(W / 2, y_m - 22, "OS 8 GOLPES DA MATRIZ (a versão dela de cada golpe da capivara)", 30, TITULO))
    for i, g in enumerate(MATRIZ):
        b.append(cartao(30 + (i % 2) * (cw + gap), y_m + (i // 2) * (ch + gap), cw, ch, g, i))
    b.append(lb(W / 2, y_k - 22, "O KIT: botão ESPECIAL + direção (com recarga) e o SUPER", 30, TITULO))
    for i, g in enumerate(KIT):
        b.append(cartao(30 + (i % 2) * (cw + gap), y_k + (i // 2) * (ch + gap), cw, ch, g, 10 + i))
    # rotas e decisões
    b.append(card(30, y_f, 1200, 260))
    b.append(lb(60, y_f + 44, "COMBOS QUE O JOGADOR VAI DESCOBRIR", 24, VERDE_T, "start"))
    b.append(tb(60, y_f + 82, [
        "1. Beliscão → Beliscão → Catraca: 8%, garantido (a da capivara dá 11%, mais lenta).",
        "2. Beliscão → Beliscão → Arremate: 14%, garantido, gasta o pesado (capivara: 20%).",
        "3. Rabada → Alavanca → pulo → Moinho → pulo → Moinho → Prego: começa garantido e vira leitura no ar.",
        "4. Zigue-zague: entra, bate duas vezes e sai. Torpedo de longe e corre atrás.",
        "Proteções da bíblia valem igual: no máximo 3 acertos garantidos seguidos."], 19, INK, 1.48))
    b.append(card(1250, y_f, 640, 260))
    b.append(lb(1280, y_f + 44, "MUDEI DO ELENCO", 24, TITULO, "start"))
    b.append(tb(1280, y_f + 82, [
        "• ▼ Berro no lugar do \"Escorregão de barriga\":",
        "  a esquiva dela já é deslize de barriga.",
        "• Beliscão encadeia 3×, não 4×: a bíblia",
        "  garante no máximo 3 acertos seguidos.",
        "• Números de partida: o vídeo confere tudo."], 19, INK, 1.48))
    V.usa("atual")
    defs = rough(seed=8, scale=0.7, freq=0.08) + V.filtros(C.PLAYER) + (
        f'<style>@font-face{{font-family:"Fredoka";src:url(data:font/woff2;base64,{P.FONTE}) format("woff2");}}</style>')
    return doc(W, H, f'<g filter="url(#rough)">{"".join(b)}</g>', defs), W, H


def quadros():
    from papel import rough
    from svg import doc
    import piloto as P
    V.usa("C")
    todos = [q for g in MATRIZ + KIT for q in g[5]]
    cols, cw, ch = 6, 300, 300
    W, H = cols * cw, ((len(todos) + cols - 1) // cols) * ch
    b = [f'<rect width="{W}" height="{H}" fill="#a9e4ec"/>']
    for i, (fn, leg) in enumerate(todos):
        x, y = (i % cols) * cw, (i // cols) * ch
        b.append(f'<path d="M{x + 10},{y + 250} H{x + cw - 10}" stroke="#7fb8c4" stroke-width="3"/>')
        b.append(f'<g transform="translate({x + 110},{y + 250}) scale(1.3)">{fn()}</g>')
        b.append(C.label(x + cw / 2, y + 285, leg, 16))
    V.usa("atual")
    defs = rough(seed=8, scale=0.7, freq=0.08) + V.filtros(C.PLAYER) + (
        f'<style>@font-face{{font-family:"Fredoka";src:url(data:font/woff2;base64,{P.FONTE}) format("woff2");}}</style>')
    return doc(W, H, "".join(b), defs), W, H


if __name__ == "__main__":
    from svg import queue, render_all
    if "quadros" in sys.argv[1:]:
        svg, W, H = quadros()
        queue(svg, f"{C.SRC}/golpes_ariranha_quadros.svg", f"{C.OUT}/golpes_ariranha_quadros.png", W, H, 1)
    else:
        svg, W, H = prancha()
        queue(svg, f"{C.SRC}/golpes_ariranha.svg", f"{C.OUT}/golpes_ariranha.png", W, H, 1)
    print("prancha:", render_all())
