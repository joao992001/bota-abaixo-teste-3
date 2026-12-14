"""Ariranha — 2º bicho do elenco (A RÁPIDA), prancha de design no estilo C "adesivo" (proposta de 2026-12-14).

Mesmo esqueleto, mesmos botões e mesma hitbox 48×72 da capivara (capivara.draw): este módulo só troca o DESENHO —
corpo comprido e fino, cabeça redonda e chata, pelo chocolate com a mancha creme da garganta, rabo de remo, pés de
nadadora, bandana na cor do jogador e DUAS chaves inglesas (uma em cada mão: pose["tool2"]).

  with vestida():  C.draw(pose, cor)    → desenha a ariranha (fora do with, volta a ser a capivara)

Uso: python3 art/src/personagens/ariranha.py  → art/out/personagens/ariranha_prancha.png
Proposta: docs/revisoes/design_ariranha.md · elenco: docs/revisoes/elenco_bichos.md
"""
import math
import os
import sys
from contextlib import contextmanager

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import capivara as C  # noqa: E402
import visual as V  # noqa: E402
from papel import ellipse_d  # noqa: E402
from svg import shade  # noqa: E402

INK = C.INK
# pelo chocolate (ariranha de verdade: marrom bem escuro, molhado) e a mancha creme da garganta (cada uma tem a sua)
FUR, FUR_S, FUR_D = "#7d5036", "#68412b", "#4a2e1f"
FUR_B, FUR_BS = "#6c452f", "#5a3826"
CREME = "#f3e2c2"
FOCINHO = "#946649"
NARIZ = "#2b1a14"
PE, PE_B, MEMBRANA = "#3f281c", "#342117", "#6b4632"
ACO, ACO_D, ACO_L = V.ACO, V.ACO_D, V.ACO_L

# ---------------------------------------------------------------- formas (mesmas convenções da capivara)
TORSO = [(-9, 2), (-11.5, -7), (-11, -18), (-8.5, -29), (-4, -37), (3, -39.5), (8.5, -35), (10, -26), (10.5, -15),
         (9.5, -5), (5, 2), (-2, 3.5)]
_H = [(-15, -2), (-14, -10), (-8, -15.5), (2, -17), (11, -15), (18, -10.5), (22.5, -6), (25, -1.5), (24.6, 3.4),
      (21, 7), (13, 9.6), (3, 10.6), (-7, 9.6), (-13.4, 5)]
HEAD = [(x * 1.08, y * 1.08) for x, y in _H]           # cabeça redonda e chata, focinho largo e rombudo
RIG = {
    "hip_h": 18,
    "sh_f": (5, -31), "sh_b": (-2, -32),
    "hp_f": (3, -3), "hp_b": (-5, -3),
    "arm": (9.0, 8.5, 5.6, 4.6),
    "leg": (9.0, 8.5, 8.4, 6.6),
    "neck": (3, -37),
    "head_c": (7, -10),
    "hand_r": 3.7,
}
GRIPS = [(0, 0), (-7, 0)]
EYE = (5.4, -4.6)
VEST = [(-12.4, -31), (-5, -37.2), (4.6, -37.4), (6.4, -31), (6.2, -24), (7.6, -16.6), (0, -14.6), (-8, -15),
        (-12.2, -17)]


def torso_svg(col, B=None):
    """Tronco comprido e fino; mancha creme no alto do peito; colete curto da obra (2 faixas) na cor do jogador."""
    m = (lambda pts: [B(q) for q in pts]) if B else (lambda pts: pts)
    torso = m(TORSO)
    C._n[0] += 1
    cid = f"at{C._n[0]}"
    tras = ROUPAS[ROUPA[0]].get("tras")
    out = (tras(col, m) if tras else "") + C.vol(torso, FUR, FUR_S, dark=FUR_D, off=(2.2, -2.0))
    out += f'<clipPath id="{cid}"><path d="{C.smooth(torso)}"/></clipPath><g clip-path="url(#{cid})">'
    out += C.S(C.smooth(m([(10.5, -13), (7, -9), (6, -2), (9, 2.5), (13, -6)])), FUR_S, (4, -15, 14, 4), k=0.5)
    garganta = m([(2, -39), (8, -38.4), (11.4, -32), (10.6, -25.4), (7.4, -27.4), (5.6, -23.6), (2.6, -28), (0.4, -33)])
    out += C.S(C.smooth(garganta), CREME, C.bbox(garganta), k=0.45)
    out += ROUPAS[ROUPA[0]]["corpo"](col, m)
    return out + "</g>"


def colete(col, m):
    """Colete curto da obra (2 faixas) na cor do jogador."""
    out = ""
    vest = m(VEST)
    out += C.vol(vest, col, shade(col, -0.2), off=(2.2, -1.8))
    vc = f"av{C._n[0]}"
    C._n[0] += 1
    f1 = C._linha(m(C._qpts((-14, -27.6), (-4, -26.4), (8, -27.2)) + C._qpts((8, -25), (-4, -24.2), (-14, -25.4))), True)
    f2 = C._linha(m(C._qpts((-14, -21.6), (-4, -20.4), (8, -21.2)) + C._qpts((8, -19), (-4, -18.2), (-14, -19.4))), True)
    debrum = C._linha(m(C._qpts((4.8, -37), (6.6, -32), (6.2, -24)) + [(7.4, -16.8)]))
    out += (f'<clipPath id="{vc}"><path d="{C.smooth(vest)}"/></clipPath><g clip-path="url(#{vc})">'
            f'<path d="{f1}" fill="{C.STRIPE}"/><path d="{f2}" fill="{C.STRIPE}"/></g>'
            f'<path d="{debrum}" stroke="{shade(col, -0.42)}" stroke-width="1.3" fill="none" stroke-linecap="round"/>')
    return out


def olho(expr, look):
    V.SOBR, sobr = "#2a1912", V.SOBR       # sobrancelha bem escura (o pelo já é escuro)
    try:
        return V._olho(expr, look, EYE[0], EYE[1], 5.9, 6.9, 3.0, 0.0, 2.6)
    finally:
        V.SOBR = sobr


def boca(expr):
    phil = f'<path d="M26.2,-1.6 Q26.5,0.6 25.7,2.2" stroke="{INK}" stroke-width="1.05" fill="none" stroke-linecap="round"/>'
    presa = '<path d="M21.6,3.3 l1.8,0 l-0.9,2.3 Z" fill="#fffaf0"/>'
    if expr in ("grito", "vitoria"):
        return (phil + '<path d="M15.6,2.6 Q21,1.6 27,2.2 Q25.6,11.2 19.4,10.4 Z" fill="#6e2430"/>'
                '<path d="M18.4,8.6 Q21.6,7 24.4,8.8 Q22,10.8 18.4,8.6 Z" fill="#e07580"/>'
                '<path d="M17.4,2.6 l2,0 l-1,2.8 Z M23.6,2.3 l2,0 l-1,2.8 Z" fill="#fffaf0"/>')
    if expr == "susto":
        return phil + '<path d="M20.4,2.6 Q23.6,2.0 26.6,2.4 Q26,8.2 22.6,7.8 Z" fill="#6e2430"/>'
    if expr in ("esforco", "forca", "preso", "brilho"):
        return (phil + '<path d="M16.4,2.6 Q21.6,1.8 26.6,2.2 L26.2,6.4 Q21.4,7.2 17,5.8 Z" fill="#6e2430"/>'
                '<path d="M17.2,2.8 L26.2,2.4 L26,4.6 L24.8,3.6 L23.4,4.8 L22,3.7 L20.6,4.9 L19.2,3.8 L17.8,4.6 Z" fill="#fffaf0"/>')
    if expr == "segura":
        return phil + f'<path d="M19.4,4 Q22.6,5 25.6,3" stroke="{INK}" stroke-width="1.4" fill="none" stroke-linecap="round"/>'
    if expr == "negado":
        return phil + f'<path d="M19,4.2 H25.4" stroke="{INK}" stroke-width="1.25" stroke-linecap="round"/>'
    if expr in ("eliminado", "tonto"):
        return f'<path d="M15.6,4.6 q1.8,-1.8 3.6,0 q1.8,1.8 3.6,0 q1.8,-1.8 3.6,0" stroke="{INK}" stroke-width="1.25" fill="none" stroke-linecap="round"/>'
    if expr == "apanha":
        return phil + f'<path d="M17,5.8 Q21.4,3.2 26.4,4.4" stroke="{INK}" stroke-width="1.35" fill="none" stroke-linecap="round"/>' + presa
    if expr == "esquiva":
        return phil + f'<path d="M18.6,4 Q22.4,4.6 26.2,2.4" stroke="{INK}" stroke-width="1.25" fill="none" stroke-linecap="round"/>'
    # normal / satisfeito / piscar: sorriso de canto com uma presinha
    return (phil + presa + f'<path d="M25.8,2 Q22.4,6.2 16.4,2.8" stroke="{INK}" stroke-width="1.25" fill="none" '
            f'stroke-linecap="round"/>')


def bandana(col, hdy, expr, ear=0.0):
    """Bandana amarrada na cabeça, na cor do jogador: nó atrás com 2 pontas que voam (balançam atrasadas, como as
    orelhas da capivara: pose["ear"]) e bolinhas creme."""
    cd = shade(col, -0.3)
    out = f'<g transform="translate(0,{hdy:.2f})">'
    for a0, ln, w, far in ((-8, 11.5, 4.6, True), (24, 10, 4.2, False)):          # 2 pontas do nó
        a = math.radians(180 + a0 + ear * (0.9 if far else 0.7))
        b0 = (-15.6, -6.2)
        tip = (b0[0] + math.cos(a) * ln, b0[1] + math.sin(a) * ln)
        mid = (b0[0] + math.cos(a) * ln * 0.5 - math.sin(a) * 2.2, b0[1] + math.sin(a) * ln * 0.5 + math.cos(a) * 2.2)
        pts = C.tube_pts(b0, mid, tip, w, w * 0.55, n=10)
        out += C.S(C.poly_d(pts), cd if far else shade(col, -0.12), C.bbox(pts), k=0.45)
    cap = [(-17.4, -3.2), (-16.6, -11.6), (-10, -17.8), (1.6, -19.6), (11.4, -17.4), (16.6, -13.6), (13.2, -12.4),
           (2, -13.8), (-7.4, -11.6), (-13.4, -6.4)]
    out += C.cast([(x, y + 1.2) for x, y in cap], HEAD, off=(0, 1.0), op=0.18)
    out += C.vol(cap, col, shade(col, -0.16), dark=cd, off=(1.8, -2.0))
    _bol = [(-9, -15), (-1, -17), (7.4, -16.2), (-12.6, -9.4), (-4.4, -13.4), (4, -15)]
    out += "".join(f'<circle cx="{x}" cy="{y}" r="0.95" fill="{CREME}" opacity="0.9"/>' for x, y in _bol)
    out += f'<path d="M3,-18.6 Q10,-17 13.6,-14" stroke="#ffffff" stroke-width="1.2" fill="none" stroke-linecap="round" opacity="0.55"/>'
    out += C.S(ellipse_d(-15.8, -6.2, 3.0, 2.6), cd, (-19, -9, -12, -3), k=0.4)            # nó
    return out + "</g>"


def head_svg(col, expr, ear=0.0, helmet_dy=0.0, look=(1.2, 0.3)):
    out = C.vol(HEAD, FUR, FUR_S, dark=FUR_D, off=(2.4, -2.2))
    C._n[0] += 1
    cid = f"ah{C._n[0]}"
    out += (f'<clipPath id="{cid}"><path d="{C.smooth(HEAD)}"/></clipPath><g clip-path="url(#{cid})">'
            + C.S(ellipse_d(10, 13.6, 17, 6.6), CREME, (-8, 6, 28, 21), k=0.45)                # queixo e garganta creme
            + C.S(ellipse_d(22.4, 0.6, 6.8, 5.2), FOCINHO, (15, -5, 30, 6), k=0.45)            # almofada dos bigodes
            + "</g>")
    out += f'<clipPath id="{cid}o"><path d="{C.smooth([(x, y - 1.5) for x, y in HEAD])}"/></clipPath>'
    out += "".join(f'<circle cx="{x}" cy="{y}" r="0.55" fill="{FUR_D}"/>' for x, y in ((20, -0.6), (22.4, 0.8), (19.6, 2)))
    # orelhinha redonda, baixa, atrás do olho
    out += (C.S(ellipse_d(-8.6, -6.4, 4.1, 3.8), shade(FUR, 0.16), (-13, -11, -4, -2), k=0.4, dark=FUR_D)
            + f'<ellipse cx="-8.0" cy="-6.0" rx="2.1" ry="2.0" fill="{FUR_D}"/>')
    out += f'<ellipse cx="9" cy="4.4" rx="4.4" ry="2.6" fill="#e2806e" opacity="0.5"/>'
    nariz = [(21.4, -8.8), (25.6, -9.6), (28.4, -6.6), (27.8, -2.8), (24.6, -2.0), (21.8, -4.6)]
    out += (C.S(C.smooth(nariz), NARIZ, C.bbox(nariz), k=0.4)
            + f'<ellipse cx="23.8" cy="-7.6" rx="1.5" ry="0.8" fill="#7a5a4c" opacity="0.8"/>'
            + f'<path d="M25.4,-4.6 q1.4,-0.6 2.2,0.4" stroke="#140c08" stroke-width="1" fill="none" stroke-linecap="round"/>')
    out += f'<g clip-path="url(#{cid})">{boca(expr)}</g>'
    # bigodes (claros, finos, para fora do focinho)
    out += "".join(f'<path d="M{x0},{y0} q{dx * 0.5},{dy * 0.5 - 1} {dx},{dy}" stroke="#efe2c8" stroke-width="0.6" '
                   f'fill="none" stroke-linecap="round" opacity="0.95"/>'
                   for x0, y0, dx, dy in ((24.6, -0.6, 9, -3.4), (25, 0.8, 10, 0.4), (24.4, 2, 8.4, 3.6)))
    out += f'<g clip-path="url(#{cid}o)">{olho(expr, look)}</g>'
    _EAR[0] = ear
    out += ROUPAS[ROUPA[0]]["cabeca"](col, helmet_dy, expr, ear)
    if expr in ("segura", "preso", "negado"):
        out += (f'<path d="M-13,-1 q-3.2,4.6 0,6.2 q3.2,-1.6 0,-6.2 Z" fill="#bfe9ff"/>'
                f'<ellipse cx="-13.7" cy="3.2" rx="0.7" ry="1.1" fill="#ffffff"/>')
    return out


def chave(col=None):
    """Chave inglesa: origem na pegada, +x para a boca. Cabo com capa de borracha na cor do jogador; boca de aço com o
    vão aberto na ponta (é o que faz ler 'chave' de longe) e o parafuso de ajuste."""
    col = col or C.PLAYER[0]
    cabo = [(-9, -2.6), (15, -2.1), (15, 2.1), (-9, 2.6)]
    out = C.S(C.poly_d(cabo), ACO_D, C.bbox(cabo), k=0.4)
    out += f'<rect x="-10" y="-3.4" width="13" height="6.8" rx="3" fill="{col}"/>'
    out += f'<rect x="-10" y="0.8" width="13" height="2.6" rx="1.3" fill="{shade(col, -0.25)}"/>'
    out += f'<circle cx="-7.6" cy="0" r="1.1" fill="{shade(col, -0.45)}"/>'
    boca_ = [(13, -5), (16, -9), (23, -10), (28.4, -7.6), (29.2, -3), (23.6, -3), (23.6, 2.6), (29.2, 2.6), (28.6, 6.4),
             (24, 8.6), (16.6, 8.2), (13, 5)]
    out += C.vol(boca_, ACO, ACO_D, k=0.4, off=(0, 1.6), closed_d=C.poly_d)
    out += (f'<rect x="16.2" y="3.2" width="5" height="3.6" rx="1.2" fill="{ACO_D}"/>'
            + "".join(f'<path d="M{17 + i * 1.1:.1f},3.4 v3.2" stroke="{ACO_L}" stroke-width="0.5"/>' for i in range(4))
            + f'<path d="M17,-7.6 Q22,-9 26.4,-7" stroke="{ACO_L}" stroke-width="1.3" fill="none" stroke-linecap="round"/>')
    return out


def mao(p, back=False, ang=0.0):
    return V.luva(p, back, ang)


def pe(p, ang, back=False):
    """Pé de nadadora: comprido, dedos com membrana (mais clara entre os dedos)."""
    col = PE_B if back else PE
    pts = [(-4, -5.2), (2, -5.6), (7.6, -3.6), (12.4, -1.6), (13, 0.6), (11, 0.4), (9.6, 1.2), (7.6, 0.4), (5.6, 1.2),
           (-4, 0.6)]
    pts = [C.add(C.rot(q, ang), p) for q in pts]
    out = C.S(C.smooth(pts), col, C.bbox(pts), k=0.45)
    mem = [C.add(C.rot(q, ang), p) for q in ((6.6, -1.6), (11.4, -0.8), (11, 0), (9.6, 0.4), (7.6, -0.2))]
    return out + f'<path d="{C.smooth(mem)}" fill="{MEMBRANA}" opacity="0.8"/>'


def _tubo(p0, p1, p2, ws, n=14):
    """Contorno de um tubo em curva com largura variável ws(t) (o rabo de remo: largo no meio, fino na ponta)."""
    c = (2 * p1[0] - (p0[0] + p2[0]) / 2, 2 * p1[1] - (p0[1] + p2[1]) / 2)
    L, R = [], []
    for i in range(n + 1):
        t = i / n
        x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * c[0] + t * t * p2[0]
        y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * c[1] + t * t * p2[1]
        dx = 2 * (1 - t) * (c[0] - p0[0]) + 2 * t * (p2[0] - c[0])
        dy = 2 * (1 - t) * (c[1] - p0[1]) + 2 * t * (p2[1] - c[1])
        ln = math.hypot(dx, dy) or 1e-6
        w = ws(t) / 2
        L.append((x - dy / ln * w, y + dx / ln * w))
        R.append((x + dy / ln * w, y - dx / ln * w))
    return L + R[::-1]


def rabo(pose, T, col):
    """Rabo de remo (Pteronura = 'rabo de asa'): grosso na base, achatado e largo no meio, fino na ponta.
    pose["rabo"] = (meio, ponta) em px de jogo; sem isso, segue a linha das costas."""
    base = T((-8.4, -6))
    lean = pose.get("lean", 0)
    if pose.get("rabo"):
        mid, tip = (tuple(q) for q in pose["rabo"])
    else:
        mid = C.add(base, C.rot((-11, 5), lean * 0.5))
        tip = C.add(base, C.rot((-24, 6), lean * 0.4))
    pts = _tubo(base, mid, tip, lambda t: 8.6 + 3.2 * math.sin(math.pi * min(1, t * 1.5)) - 7.0 * t * t)
    out = C.vol(pts, FUR_B, FUR_BS, k=0.55, off=(1.0, -1.0), closed_d=C.poly_d)
    return out


# ---------------------------------------------------------------- ROUPAS DA OBRA (proposta de 2026-12-14)
# Regra do usuário: todo bicho é um trabalhador DA OBRA. A roupa escolhe chapéu (cabeca), roupa do tronco (corpo) e os
# ganchos de perna/pé (estilo). A bandana fica por baixo em todas (o nó voando é a "orelha" da ariranha).
WEB, WEB_L = "#34303a", "#57505e"                       # fita do cinto de segurança (cadarço)
BOTINA, BOTINA_B, BOTINA_S = "#c48a45", "#a7733a", "#5a4038"
GALOCHA, GALOCHA_B, GALOCHA_S = "#eef1ef", "#d2d8d6", "#6b7278"
RASPA, RASPA_S = "#c99760", "#a8774a"                   # couro do avental de solda
_EAR = [0.0]                                             # balanço da cabeça (head_svg guarda; o tronco usa no gancho)


def capacete_altura(col, hdy):
    """Capacete de trabalho em altura: sem aba, baixo e redondo, com respiros e jugular no queixo."""
    hcd = shade(col, -0.3)
    out = f'<g transform="translate(0,{hdy:.2f})">'
    out += (f'<path d="M-2.8,-11.4 Q-2.6,1.4 2.4,9.6 Q6.6,11.6 11.4,10.8" stroke="{WEB}" stroke-width="1.7" fill="none" '
            f'stroke-linecap="round"/>')
    dome = [(-19, -5.2), (-18.6, -14), (-12.2, -22.8), (-1, -26.4), (9.8, -24.6), (16.4, -18.6), (17.8, -12.8),
            (9, -13.6), (-2, -12), (-12.8, -7.6)]
    out += C.cast([(x, y + 1.4) for x, y in dome], HEAD, off=(0, 1.0), op=0.2)
    out += C.vol(dome, col, shade(col, -0.16), dark=hcd, off=(2.0, -2.2))
    aro = C._linha(C._qpts((-19, -5.4), (-11, -8.6), (-2, -12.2)) + C._qpts((-2, -12.2), (9, -14), (17.8, -12.8)))
    out += f'<path d="{aro}" stroke="{hcd}" stroke-width="2.4" fill="none" stroke-linecap="round"/>'
    for x, y, a in ((-9.4, -20.4, -38), (-1.2, -23.6, -8), (7.4, -22.2, 20)):         # respiros
        out += (f'<rect x="{x - 2.4:.1f}" y="{y - 0.9:.1f}" width="4.8" height="1.8" rx="0.9" fill="{shade(col, -0.45)}" '
                f'transform="rotate({a} {x} {y})"/>')
    out += f'<path d="M3,-24.6 Q10,-22.6 13.8,-17.4" stroke="#ffffff" stroke-width="1.3" fill="none" stroke-linecap="round" opacity="0.55"/>'
    return out + "</g>"


def capacete_lanterna(col, hdy):
    """Capacete de obra com aba e lanterna presa no elástico."""
    hcd = shade(col, -0.3)
    out = f'<g transform="translate(0,{hdy:.2f})">'
    dome = [(-15.8, -11.8), (-15, -19.6), (-8.6, -26.4), (1.6, -28.8), (11, -26.2), (16.2, -19.6), (16.8, -13.2), (0, -12.6)]
    aba = [(-20.4, -14.4), (0, -15.6), (16, -15.4), (25.8, -13.6), (26.2, -11.2), (16, -11.6), (0, -11.6), (-20.4, -11.4)]
    out += C.cast([(x, y + 1.6) for x, y in aba], HEAD, off=(0, 0.8), op=0.2)
    out += C.vol(dome, col, shade(col, -0.16), dark=hcd, off=(2.2, -2.4))
    out += f'<path d="M-6,-25.6 Q4,-30.4 12.6,-23.6" stroke="{shade(col, 0.28)}" stroke-width="2.6" fill="none" stroke-linecap="round"/>'
    out += f'<path d="M-15.2,-17.4 Q1,-22.6 16.2,-18.2" stroke="{WEB}" stroke-width="2.3" fill="none"/>'
    out += C.S(C.smooth(aba), hcd, (-21, -17, 27, -10), k=0.45)
    out += (f'<g transform="translate(16.4,-20.6) rotate(-14)">'
            f'<rect x="-3.4" y="-3.4" width="7.4" height="6.8" rx="1.8" fill="{WEB}"/>'
            f'<ellipse cx="4" cy="0" rx="1.7" ry="2.9" fill="#ffe27a"/>'
            f'<ellipse cx="4.4" cy="-1" rx="0.6" ry="1" fill="#ffffff"/></g>')
    return out + "</g>"


def mascara_solda(col, hdy):
    """Máscara de solda levantada, na cor do jogador: desenhada abaixada (cobrindo o rosto, visor na altura do olho) e
    girada para cima no pino da carneira. O visor escuro fica virado para cima e para a frente."""
    hcd = shade(col, -0.3)
    piv, giro = (-3.2, -12.6), -104
    R = lambda pts: [C.add(C.rot(q, giro), piv) for q in pts]  # noqa: E731
    out = f'<g transform="translate(0,{hdy:.2f})">'
    out += f'<path d="M-17,-6.4 Q-3,-14.6 15.4,-13" stroke="{WEB}" stroke-width="2.6" fill="none"/>'
    casco = R([(-3, -13.6), (6, -15.4), (15.4, -13.4), (21.4, -6), (23, 4), (21.6, 13), (16, 19.6), (7, 21.4),
               (0.6, 17.6), (-2.4, 6), (-3.6, -4)])
    out += C.cast([(x, y + 1.6) for x, y in casco], HEAD, off=(0, 1.0), op=0.22)
    out += C.vol(casco, col, shade(col, -0.16), dark=hcd, off=(2.2, -2.4))
    queixo = R(C._qpts((21.6, 13), (19, 18.6), (12, 20.8)))
    out += f'<path d="{C._linha(queixo)}" stroke="{hcd}" stroke-width="1.8" fill="none" stroke-linecap="round"/>'
    moldura = R([(14.6, -8.8), (21.4, -6.6), (22.8, 3.2), (15.6, 2.4)])
    visor = R([(16, -7), (20.6, -5.4), (21.6, 1.8), (16.8, 1)])
    out += f'<path d="{C.poly_d(moldura)}" fill="{WEB}" stroke="{WEB}" stroke-width="1.6" stroke-linejoin="round"/>'
    out += f'<path d="{C.poly_d(visor)}" fill="#2f5a4c"/>'
    brilho = R([(17.4, -4.6), (17.8, -1.4)])
    out += f'<path d="{C._linha(brilho)}" stroke="#9fe0c2" stroke-width="1.1" stroke-linecap="round"/>'
    out += f'<path d="{C._linha(R(C._qpts((2, -12.4), (12, -12.6), (18.6, -7.4))))}" stroke="#ffffff" stroke-width="1.3" fill="none" stroke-linecap="round" opacity="0.5"/>'
    out += (f'<circle cx="{piv[0]}" cy="{piv[1]}" r="3.0" fill="{WEB}"/><circle cx="{piv[0]}" cy="{piv[1]}" r="1.3" fill="{ACO}"/>')
    return out + "</g>"


def _faixa(p, u, w, cor, larg=2.3):
    """Faixa atravessada num membro: no ponto p, perpendicular à direção u, com a largura w do membro."""
    nx, ny = -u[1], u[0]
    return (f'<path d="M{p[0] + nx * w / 2:.2f},{p[1] + ny * w / 2:.2f} L{p[0] - nx * w / 2:.2f},{p[1] - ny * w / 2:.2f}" '
            f'stroke="{cor}" stroke-width="{larg}"/>')


def _dir(a, b):
    L = math.hypot(b[0] - a[0], b[1] - a[1]) or 1.0
    return ((b[0] - a[0]) / L, (b[1] - a[1]) / L)


def _lerp(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def perneira(hp, knee, end, col, side):
    """Fita do cinto de segurança em volta da coxa."""
    w0 = RIG["leg"][2]
    return _faixa(_lerp(hp, knee, 0.42), _dir(hp, knee), w0 + 1.2, WEB if side == "f" else shade(WEB, -0.2), 2.6)


def _calca(hp, knee, end, col, side, faixa_t):
    a, b, w0, w1 = RIG["leg"]
    c = col if side == "f" else shade(col, -0.16)
    pts = C.tube_pts(hp, knee, end, w0 + 1.2, w1 + 1.0)
    out = C.vol(pts, c, shade(c, -0.2), k=0.55, off=(1.1, -1.0), closed_d=C.poly_d)
    if faixa_t is not None:
        t, seg = faixa_t
        p0, p1 = (hp, knee) if seg == "coxa" else (knee, end)
        out += _faixa(_lerp(p0, p1, t), _dir(p0, p1), w0 + 1.0, C.STRIPE if side == "f" else shade(C.STRIPE, -0.15), 2.2)
    return out


def calca_galocha(hp, knee, end, col, side):
    """Calça da jardineira (faixa refletiva na coxa) enfiada na galocha branca, que sobe até o meio da canela."""
    out = _calca(hp, knee, end, col, side, (0.55, "coxa"))
    w1 = RIG["leg"][3]
    s0 = _lerp(knee, end, 0.25)
    g = GALOCHA if side == "f" else GALOCHA_B
    pts = C.tube_pts(s0, _lerp(s0, end, 0.5), end, w1 + 2.6, w1 + 2.0)
    out += C.vol(pts, g, shade(g, -0.12), k=0.5, off=(1.0, -0.8), closed_d=C.poly_d)
    return out + _faixa(s0, _dir(knee, end), w1 + 2.8, shade(g, -0.2), 1.6)


def calca_macacao(hp, knee, end, col, side):
    """Perna do macacão, com a faixa refletiva na canela."""
    return _calca(hp, knee, end, col, side, (0.45, "canela"))


def _bota(p, ang, back, cor, cor_b, sola, alta=False):
    col = cor_b if back else cor
    k = 0.92
    cano = [(-5.4, -10.4), (1.4, -10.8)] if alta else [(-5.4, -7.8), (1.6, -8.4)]
    pts = [(x * k, y * k) for x, y in cano + [(6.4, -6.0), (11.0, -3.4), (12.6, -0.4), (12.0, 1.4), (-5.6, 1.4)]]
    pts = [C.add(C.rot(q, ang), p) for q in pts]
    out = C.S(C.smooth(pts), col, C.bbox(pts), k=0.45)
    so = [C.add(C.rot((x * k, y * k), ang), p) for x, y in ((-5.8, -0.4), (12.4, -0.4), (12.2, 1.8), (-5.8, 1.8))]
    out += f'<path d="{C.poly_d(so)}" fill="{shade(sola, -0.12) if back else sola}"/>'
    bico = [C.add(C.rot((x * k, y * k), ang), p) for x, y in ((6.4, -5.6), (11, -3.2), (12.2, -0.6), (6.2, -0.6))]
    return out + f'<path d="{C.smooth(bico)}" fill="{shade(col, 0.16)}"/>'


def botina(p, ang, back=False):
    return _bota(p, ang, back, BOTINA, BOTINA_B, BOTINA_S)


def galocha(p, ang, back=False):
    return _bota(p, ang, back, GALOCHA, GALOCHA_B, GALOCHA_S, alta=True)


def cinto_seguranca(col, m):
    """Montadora de andaime: colete curto + cinto paraquedista (alça no peito, fivela, cinto) e o talabarte
    pendurado da argola das costas, com o mosquetão balançando (segue o balanço da cabeça)."""
    sw = _EAR[0] * 0.5
    d = (-8.6, -31.4)
    gancho = C.add(d, C.rot((-8.4, 17.4), sw))
    meio = C.add(d, C.rot((-10.4, 6.4), sw * 0.6))
    out = f'<path d="{C._linha(m(C._qpts(d, meio, gancho)))}" stroke="{WEB}" stroke-width="2.4" fill="none" stroke-linecap="round"/>'
    gx, gy = m([gancho])[0]
    ang = math.degrees(math.atan2(gancho[1] - meio[1], gancho[0] - meio[0]))
    out += (f'<g transform="translate({gx:.2f},{gy:.2f}) rotate({ang:.1f})">'
            f'<rect x="-0.6" y="-2.4" width="7.6" height="4.8" rx="2.3" fill="none" stroke="{ACO_D}" stroke-width="1.9"/>'
            f'<rect x="-0.6" y="-2.4" width="7.6" height="4.8" rx="2.3" fill="none" stroke="{ACO_L}" stroke-width="0.7"/>'
            f'<path d="M1.6,2.3 L5.4,1.0" stroke="{ACO_D}" stroke-width="1.1"/></g>')
    frente = colete(col, m)
    alca = C._linha(m(C._qpts((-0.4, -39), (7.2, -35), (7.6, -27)) + C._qpts((7.6, -27), (7, -19), (8, -12))))
    frente += f'<path d="{alca}" stroke="{WEB}" stroke-width="2.6" fill="none" stroke-linecap="round"/>'
    cinto = C._linha(m(C._qpts((-13, -13.6), (-2, -11.4), (11.6, -12.6))))
    frente += f'<path d="{cinto}" stroke="{WEB}" stroke-width="3.2" fill="none"/>'
    frente += f'<path d="{cinto}" stroke="{WEB_L}" stroke-width="0.6" fill="none" stroke-dasharray="1.4 1.2"/>'
    for (x, y) in ((7.6, -26), (8.6, -12.4)):
        bx, by = m([(x, y)])[0]
        frente += (f'<rect x="{bx - 2:.2f}" y="{by - 1.6:.2f}" width="4" height="3.2" rx="0.6" fill="{ACO}" '
                   f'stroke="{ACO_D}" stroke-width="0.6"/>')
    ax, ay = m([d])[0]
    frente += f'<circle cx="{ax:.2f}" cy="{ay:.2f}" r="2.1" fill="none" stroke="{ACO}" stroke-width="1.3"/>'
    return out, frente


def jardineira(col, m):
    """Encanadora: jardineira na cor do jogador, peitilho com bolso, alça pelo ombro e faixa refletiva na cintura."""
    low = m([(-12.6, -17.4), (-4, -18.8), (6, -18.6), (11.2, -16.6), (10.8, -5), (5.6, 2.6), (-2, 4.2), (-9.6, 2.6),
             (-12.2, -7)])
    bib = m([(0.6, -31), (9.6, -31.2), (11, -17.4), (0.2, -17.4)])
    out = C.vol(low, col, shade(col, -0.2), off=(2.2, -1.8))
    vc = f"aj{C._n[0]}"
    C._n[0] += 1
    fx = C._linha(m(C._qpts((-14, -11.6), (-2, -10.2), (13, -11.2)) + C._qpts((13, -8.6), (-2, -7.6), (-14, -9))), True)
    out += (f'<clipPath id="{vc}"><path d="{C.smooth(low)}"/></clipPath>'
            f'<path d="{fx}" fill="{C.STRIPE}" clip-path="url(#{vc})"/>')
    out += C.vol(bib, col, shade(col, -0.2), off=(1.6, -1.6))
    al = C._linha(m(C._qpts((2.4, -30.4), (-3, -38.6), (-10.2, -31)) + C._qpts((-10.2, -31), (-12.6, -24), (-12, -17))))
    out += f'<path d="{al}" stroke="{shade(col, -0.12)}" stroke-width="3.2" fill="none" stroke-linecap="round"/>'
    bx, by = m([(5.4, -25.6)])[0]
    out += (f'<rect x="{bx - 3.2:.2f}" y="{by - 1.6:.2f}" width="6.4" height="5" rx="1.1" fill="{shade(col, -0.22)}"/>'
            f'<path d="M{bx - 2.8:.2f},{by - 0.5:.2f} h5.6" stroke="{shade(col, 0.25)}" stroke-width="0.8"/>')
    for q in m([(2.2, -29.6), (8.6, -29.8)]):
        out += f'<circle cx="{q[0]:.2f}" cy="{q[1]:.2f}" r="1.15" fill="{C.STRIPE}"/>'
    return out


def macacao_avental(col, m):
    """Soldadora: macacão na cor do jogador (gola baixa: a mancha creme aparece) e avental de raspa na frente."""
    corpo = m([(-20, -33.6), (-6, -31.4), (4, -31.6), (20, -31.6), (20, 10), (-20, 10)])
    out = C.vol(corpo, col, shade(col, -0.2), off=(2.2, -1.8), closed_d=C.poly_d)
    gola = C._linha(m(C._qpts((-12, -33.4), (-2, -29.6), (11, -31))))
    out += f'<path d="{gola}" stroke="{shade(col, -0.35)}" stroke-width="1.4" fill="none"/>'
    av = m([(1.6, -31.6), (8.8, -32), (11.4, -25), (11.8, -14), (11.4, -3), (9.6, 3.6), (2.4, 4.6), (-1.4, 2),
            (-2, -10), (-0.8, -24)])
    out += C.vol(av, RASPA, RASPA_S, off=(1.4, -1.4))
    pesp = C._linha(m(C._qpts((1.4, -29.4), (-0.6, -14), (0.6, 1.4))))
    out += f'<path d="{pesp}" stroke="{shade(RASPA, 0.3)}" stroke-width="0.7" fill="none" stroke-dasharray="1.6 1.2"/>'
    out += f'<path d="{C._linha(m([(2.6, -31.4), (-4, -38.6)]))}" stroke="{RASPA_S}" stroke-width="1.6" stroke-linecap="round"/>'
    out += f'<path d="{C._linha(m(C._qpts((-1.4, -14), (-6, -13.6), (-12, -14.6))))}" stroke="{RASPA_S}" stroke-width="1.4" fill="none"/>'
    bx, by = m([(5.2, -10)])[0]
    out += f'<rect x="{bx - 3.4:.2f}" y="{by - 2:.2f}" width="6.8" height="5.4" rx="1.2" fill="{RASPA_S}"/>'
    return out


def _cab(chapeu):
    return lambda col, hdy, expr, ear: bandana(col, hdy, expr, ear) + (chapeu(col, hdy) if chapeu else "")


ROUPAS = {
    None: {"cabeca": _cab(None), "corpo": colete},
    "andaime": {"cabeca": _cab(capacete_altura), "corpo": lambda col, m: cinto_seguranca(col, m)[1],
                "tras": lambda col, m: cinto_seguranca(col, m)[0],
                "estilo": {"pe": botina, "perna": perneira}},
    "encanadora": {"cabeca": _cab(capacete_lanterna), "corpo": jardineira,
                   "estilo": {"pe": galocha, "perna": calca_galocha}},
    "soldadora": {"cabeca": _cab(mascara_solda), "corpo": macacao_avental,
                  "estilo": {"pe": botina, "perna": calca_macacao}},
}
ROUPA = [None]                                       # None = a prancha de design (bandana + colete, pé de nadadora)


TROCA = {"TORSO": TORSO, "HEAD": HEAD, "RIG": RIG, "GRIPS": GRIPS, "FUR": FUR, "FUR_S": FUR_S, "FUR_D": FUR_D,
         "FUR_B": FUR_B, "FUR_BS": FUR_BS, "head_svg": head_svg, "torso_svg": torso_svg, "tool_svg": chave}
ESTILO = {"mao": mao, "pe": pe, "rabo": rabo}


@contextmanager
def vestida():
    """Dentro do with, capivara.draw desenha a ariranha (troca as formas e as cores; o esqueleto é o mesmo)."""
    salvo = {k: getattr(C, k) for k in TROCA}
    est = dict(C.ESTILO)
    for k, v in TROCA.items():
        setattr(C, k, v)
    C.ESTILO.clear()
    C.ESTILO.update(ESTILO)
    C.ESTILO.update(ROUPAS[ROUPA[0]].get("estilo", {}))
    try:
        yield
    finally:
        for k, v in salvo.items():
            setattr(C, k, v)
        C.ESTILO.clear()
        C.ESTILO.update(est)


# ---------------------------------------------------------------- poses da prancha (mesmos nomes da capivara)
POSES = {
    "parado": {"lean": -3, "tool": (16, -42, -28), "tool2": (4, -36, 12), "feet": [(-6, 0, 0), (7, 0, 0)],
               "rabo": ((-20, -5), (-31, -1)), "ear": 0},
    "corre_contato": {"lean": 38, "dy": 2, "head": -30, "tool": (34, -26, 40), "tool2": (4, -48, -160),
                      "feet": [(-17, -1, 32), (17, 0, -12)], "rabo": ((-25, -14), (-41, -15)), "ear": 14},
    "corre_passagem": {"lean": 34, "dy": -3, "head": -28, "tool": (24, -29, 60), "tool2": (8, -40, -140),
                       "feet": [(-6, -12, 60), (3, 0, 0)], "rabo": ((-24, -18), (-40, -20)), "ear": 18},
    "pulo": {"air": -30, "sq": 1.12, "lean": 4, "tool": (20, -46, 10), "tool2": (-12, -44, -160),
             "feet": [(-6, -2, 40), (5, 0, 25)], "face": "esforco", "rabo": ((-14, -4), (-20, 8)), "ear": -14},
    "queda": {"air": -40, "lean": -6, "sq": 1.03, "head": 6, "tool": (6, -65, -80), "tool2": (-12, -63, -110),
              "feet": [(-10, -6, -20), (11, -9, 25)], "look": (0.9, 2.1), "rabo": ((-16, -22), (-24, -34)), "ear": 40},
    "pouso": {"sq": 0.78, "dy": 6, "lean": 10, "tool": (24, -30, 10), "tool2": (-10, -32, 170),
              "feet": [(-12, 0, 0), (13, 0, 0)], "face": "esforco", "ear": 20, "rabo": ((-22, -3), (-34, 0)),
              "fx": [("poeira", -12, 0, 0.8), ("poeira", 14, 0, 0.8)]},
    "rapido": {"lean": 22, "tool": (32, -42, -4), "tool2": (-4, -40, 165), "feet": [(-12, 0, 10), (15, 0, 0)],
               "face": "esforco", "rabo": ((-22, -10), (-36, -6)), "ear": 10,
               "fx_b": [("linhas", 46, -40, 3, 12)]},
    "pesado_prep": {"lean": -12, "sq": 1.05, "tool": (-8, -64, -125), "tool2": (-22, -42, 175),
                    "feet": [(-13, 0, 0), (12, 0, 0)], "face": "forca", "rabo": ((-22, -6), (-34, -2)), "ear": -10},
    "pesado_golpe": {"lean": 26, "sq": 0.86, "dy": 5, "head": -14, "tool": (31, -26, 45), "tool2": (26, -32, 2),
                     "tool2_front": True,
                     "feet": [(-14, 0, 15), (16, 0, 0)], "face": "grito", "rabo": ((-24, -12), (-38, -18)), "ear": 18,
                     "fx_b": [("arco", 8, -38, 38, -140, 40, 7)],
                     "fx": [("estrela", 52, -10, 13), ("poeira", 50, 0, 0.8)]},
    "esquiva": {"lean": 74, "dy": 11, "sq": 1.08, "head": -58, "tool": (46, -9, 0), "tool2": (44, -15, -10),
                "tool2_front": True, "feet": [(-15, -9, 170), (-11, -6, 175)], "face": "esquiva", "ear": 30,
                "rabo": ((-36, -12), (-50, -8)), "fx_b": [("linhas", -44, -24, 4, 18)]},
}


def draw(pose, col, expr=None):
    with vestida():
        return C.draw(pose, col, expr)


def boneco(pose, col, x, y, k, expr=None):
    return f'<g transform="translate({x},{y}) scale({k})" filter="url(#adesivo)">{draw(pose, col, expr)}</g>'


def cabeca(col, expr, x, y, k):
    with vestida():
        h = C.head_svg(col, expr)
    return f'<g transform="translate({x},{y}) scale({k})" filter="url(#adesivo)">{h}</g>'


def capi(pose, col, x, y, k):
    V.usa("C")
    out = f'<g transform="translate({x},{y}) scale({k})" filter="url(#adesivo)">{C.draw(pose, col)}</g>'
    V.usa("atual")
    return out


def prancha():
    from papel import rough
    from svg import doc
    import piloto as P
    W, H = 1920, 2085
    lb, card, tb = C.label, C.card, C.text_block
    az = "#2a4a58"
    hb = lambda x, y, k: (f'<rect x="{x - 24 * k:.1f}" y="{y - 72 * k:.1f}" width="{48 * k:.1f}" height="{72 * k:.1f}" '  # noqa: E731
                          f'fill="none" stroke="{INK}" stroke-width="2" stroke-dasharray="6 5"/>')
    b = [f'<rect width="{W}" height="{H}" fill="#a9e4ec"/>',
         lb(W / 2, 62, "ARIRANHA — prancha de design (proposta · estilo C \"adesivo\")", 44),
         lb(W / 2, 100, "A RÁPIDA do elenco: pequena e comprida, duas chaves inglesas. Mesmo esqueleto, mesmos botões e "
            "mesma hitbox 48×72 da capivara.", 22, az, weight=500)]
    # A. herói
    b.append(card(30, 130, 700, 620))
    b.append(lb(380, 172, "PARADO (em pé, apoiada no rabo)", 26, az))
    gx, gy, k = 380, 700, 5.6
    b.append(f'<path d="M60,{gy} H700" stroke="#7fb8c4" stroke-width="6" stroke-linecap="round"/>')
    b.append(boneco(POSES["parado"], C.PLAYER[0], gx, gy, k))
    top = gy - 85 * k
    b.append(f'<path d="M660,{gy} V{top}" stroke="{INK}" stroke-width="3"/><path d="M648,{gy} h24 M648,{top} h24" '
             f'stroke="{INK}" stroke-width="3"/>')
    b.append(lb(652, top - 14, "≈ 85 px", 22, INK, "middle"))
    b.append(lb(652, top - 40, "capivara ≈ 92", 17, az, "middle", 500))
    # B. rostos
    b.append(card(750, 130, 1140, 620))
    b.append(lb(1320, 172, "ROSTOS (mesmo olhão da capivara; trocam com a ação)", 26, az))
    exprs = [("normal", "normal"), ("piscar", "piscar"), ("esforco", "esforço"), ("susto", "susto"),
             ("vitoria", "vitória"), ("apanha", "apanhou"), ("tonto", "tonto"), ("eliminado", "eliminado")]
    for i, (e, nm) in enumerate(exprs):
        x, y = 865 + (i % 4) * 270, 345 + (i // 4) * 265
        b.append(cabeca(C.PLAYER[0], e, x, y, 3.9))
        b.append(lb(x + 30, y + 88, nm, 24))
    # C. poses
    b.append(card(30, 770, 1860, 745))
    b.append(lb(W / 2, 812, "POSES-CHAVE (base das animações)", 26, az))
    for i, (key, nm) in enumerate(C.POSE_NAMES):
        cx, gy = 165 + (i % 5) * 375, 1150 + (i // 5) * 310
        b.append(f'<path d="M{cx - 125},{gy} H{cx + 175}" stroke="#7fb8c4" stroke-width="5" stroke-linecap="round"/>')
        b.append(boneco(POSES[key], C.PLAYER[0], cx, gy, 2.7))
        b.append(lb(cx + 25, gy + 36, NOMES_POSE.get(key, nm), 23))
    # D. 4 jogadores · lado a lado · tamanho de jogo
    b.append(card(30, 1535, 640, 310))
    b.append(lb(350, 1577, "4 JOGADORES (bandana, colete e cabo na cor)", 24, az))
    for i in range(4):
        cx = 115 + i * 152
        b.append(f'<path d="M{cx - 70},1805 H{cx + 80}" stroke="#7fb8c4" stroke-width="5" stroke-linecap="round"/>')
        b.append(boneco(POSES["parado"], C.PLAYER[i], cx, 1805, 2.05))
    b.append(card(690, 1535, 520, 310))
    b.append(lb(950, 1577, "LADO A LADO (2×) · tracejado = hitbox", 24, az))
    b.append('<path d="M720,1805 H1180" stroke="#7fb8c4" stroke-width="5" stroke-linecap="round"/>')
    b.append(capi(C.POSES["parado"], C.PLAYER[0], 840, 1805, 2.0))
    b.append(hb(840, 1805, 2.0))
    b.append(boneco(POSES["parado"], C.PLAYER[2], 1060, 1805, 2.0))
    b.append(hb(1060, 1805, 2.0))
    b.append(lb(840, 1835, "capivara", 20, az))
    b.append(lb(1060, 1835, "ariranha", 20, az))
    b.append(card(1230, 1535, 660, 310))
    b.append(lb(1560, 1577, "TAMANHO DE JOGO (1×): caixote 64 px", 24, az))
    b.append('<rect x="1250" y="1755" width="620" height="60" fill="#d9c7a6"/>')
    b.append(C.crate(1270, 1755))
    b.append(capi(C.POSES["parado"], C.PLAYER[0], 1400, 1755, 1.0))
    b.append(boneco(POSES["parado"], C.PLAYER[2], 1480, 1755, 1.0))
    b.append(hb(1480, 1755, 1.0))
    b.append(boneco(POSES["corre_contato"], C.PLAYER[1], 1590, 1755, 1.0))
    b.append(boneco(POSES["rapido"], C.PLAYER[3], 1700, 1755, 1.0))
    b.append(boneco(POSES["esquiva"], C.PLAYER[2], 1790, 1755, 1.0))
    # E. notas
    b.append(card(30, 1865, 1860, 200))
    b.append(lb(60, 1907, "PROPOSTA", 24, "#1d6b52", "start"))
    b.append(tb(60, 1941, [
        "• Corpo comprido e fino, cabeça redonda e chata, rabo de remo: lê \"ariranha\" de longe e não confunde com a capivara.",
        "• Pelo chocolate com a mancha creme na garganta (cada ariranha de verdade tem a sua). Olhão, luva e colete da obra iguais.",
        "• Bandana na cor do jogador com o nó voando (mostra a velocidade). Corre deitada, como bicho de rio.",
        "• Duas chaves inglesas pequenas (cabo na cor): golpes curtos e rápidos. Esquiva = deslize de barriga."], 19))
    b.append(lb(1290, 1907, "PARA VOCÊ DECIDIR", 24, az, "start"))
    b.append(tb(1290, 1941, [
        "1. Bandana (proposta) ou capacete?",
        "2. Pé de nadadora (proposta) ou bota de obra?",
        "3. Duas chaves inglesas: aprova?",
        "4. Nome: a decidir."], 19))
    defs = rough(seed=8, scale=0.7, freq=0.08) + V.filtros(C.PLAYER) + (
        f'<style>@font-face{{font-family:"Fredoka";src:url(data:font/woff2;base64,{P.FONTE}) format("woff2");}}</style>')
    return doc(W, H, f'<g filter="url(#rough)">{"".join(b)}</g>', defs), W, H


OPCOES = [("andaime", "A · MONTADORA DE ANDAIME", True, [
              "Sobe no andaime antes de todo mundo:",
              "  combina com a rápida do elenco.",
              "• Capacete de altura (sem aba, com jugular);",
              "  a bandana fica por baixo, com o nó voando.",
              "• Cinto de segurança: alça, fivela e o gancho",
              "  do talabarte balançando nas costas.",
              "• Colete curto refletivo e botina."]),
          ("encanadora", "B · ENCANADORA DA OBRA", False, [
              "Bicho de rio cuida da água da obra.",
              "• Capacete com aba e lanterna;",
              "  bandana por baixo.",
              "• Jardineira com faixa refletiva e bolso.",
              "• Calça enfiada na galocha branca.",
              "• As chaves podem virar chaves de cano.",
              ""]),
          ("soldadora", "C · SOLDADORA", False, [
              "Faísca de solda = velocidade.",
              "• Máscara de solda levantada, na cor do",
              "  jogador, por cima da bandana.",
              "• Macacão na cor do jogador (faixa na",
              "  canela) e avental de couro na frente.",
              "• Botina. A silhueta mais diferente das 3.",
              ""])]


def roupas():
    """Prancha das 3 roupas da OBRA da ariranha (proposta): python3 ariranha.py roupas."""
    from papel import rough
    from svg import doc
    import piloto as P
    W, H = 1920, 1745
    lb, card, tb = C.label, C.card, C.text_block
    az = "#2a4a58"
    chao = lambda x0, x1, y, w=5: f'<path d="M{x0},{y} H{x1}" stroke="#7fb8c4" stroke-width="{w}" stroke-linecap="round"/>'  # noqa: E731
    b = [f'<rect width="{W}" height="{H}" fill="#a9e4ec"/>',
         lb(W / 2, 62, "ARIRANHA — 3 roupas DA OBRA (a escolher)", 44),
         lb(W / 2, 100, "Regra nova (sua): todo bicho é um trabalhador da obra, cada um com uma profissão da construção.", 22,
            az, weight=500),
         lb(W / 2, 128, "Igual para todos: proteção de cabeça, luva e bota de obra, faixa refletiva e a cor do jogador grande.",
            22, az, weight=500)]
    # capivara (referência)
    b.append(card(30, 150, 360, 1355))
    b.append(lb(210, 192, "CAPIVARA", 28, az))
    b.append(lb(210, 222, "peão de obra (aprovada)", 20, az, weight=500))
    b.append(chao(50, 370, 640))
    b.append(capi(C.POSES["parado"], C.PLAYER[0], 200, 640, 3.6))
    b.append(chao(50, 370, 880))
    b.append(capi(C.POSES["corre_contato"], C.PLAYER[0], 120, 880, 1.9))
    b.append(capi(C.POSES["pesado_golpe"], C.PLAYER[0], 275, 880, 1.9))
    b.append(lb(210, 912, "corre · pesado", 20, az, weight=500))
    b.append(lb(210, 1000, "O QUE FAZ LER \"OBRA\"", 22, az))
    b.append(tb(56, 1040, ["• proteção de cabeça", "  (capacete, máscara)", "• luva de obra", "• bota de obra",
                           "• faixa refletiva", "• ferramenta de obra", "• cor do jogador grande"], 19))
    for i, (r, nome, rec, notas) in enumerate(OPCOES):
        x0 = 410 + i * 500
        cx = x0 + 240
        ROUPA[0] = r
        b.append(card(x0, 150, 480, 1355))
        b.append(lb(cx, 192, nome, 27, "#1d6b52" if rec else az))
        if rec:
            b.append(lb(cx, 222, "★ recomendo", 20, "#1d6b52"))
        b.append(chao(x0 + 30, x0 + 450, 640))
        b.append(boneco(POSES["parado"], C.PLAYER[0], cx - 10, 640, 4.2))
        b.append(chao(x0 + 30, x0 + 450, 880))
        b.append(boneco(POSES["corre_contato"], C.PLAYER[0], x0 + 140, 880, 2.1))
        b.append(boneco(POSES["pesado_golpe"], C.PLAYER[0], x0 + 320, 880, 2.1))
        b.append(lb(cx, 912, "corre · pesado", 20, az, weight=500))
        b.append(chao(x0 + 30, x0 + 450, 1070))
        for j in range(4):
            b.append(boneco(POSES["parado"], C.PLAYER[j], x0 + 75 + j * 112, 1070, 1.5))
        b.append(lb(cx, 1100, "4 jogadores", 20, az, weight=500))
        b.append(f'<rect x="{x0 + 30}" y="1235" width="420" height="34" fill="#d9c7a6"/>')
        b.append(C.crate(x0 + 50, 1235))
        b.append(capi(C.POSES["parado"], C.PLAYER[0], x0 + 200, 1235, 1.0))
        b.append(boneco(POSES["parado"], C.PLAYER[2], x0 + 280, 1235, 1.0))
        b.append(boneco(POSES["corre_contato"], C.PLAYER[1], x0 + 380, 1235, 1.0))
        b.append(lb(cx, 1295, "tamanho de jogo (1×), ao lado da capivara", 18, az, weight=500))
        b.append(tb(x0 + 26, 1335, [n for n in notas if n], 18))
    ROUPA[0] = None
    b.append(card(30, 1525, 1860, 200))
    b.append(lb(60, 1567, "RECOMENDO A · MONTADORA DE ANDAIME", 24, "#1d6b52", "start"))
    b.append(tb(60, 1603, [
        "• É a que mais combina com A RÁPIDA: sobe, pendura e balança. O gancho do talabarte balança nas costas como as orelhas da",
        "  capivara: mais uma peça que mostra a velocidade. A bandana que você gostou fica, por baixo do capacete.",
        "• Nas 3: o pé de nadadora vira bota de obra (botina ou galocha), e as 2 chaves inglesas continuam.",
        "• Dá para misturar: por exemplo, o capacete de A com a jardineira de B."], 19))
    defs = rough(seed=8, scale=0.7, freq=0.08) + V.filtros(C.PLAYER) + (
        f'<style>@font-face{{font-family:"Fredoka";src:url(data:font/woff2;base64,{P.FONTE}) format("woff2");}}</style>')
    return doc(W, H, f'<g filter="url(#rough)">{"".join(b)}</g>', defs), W, H


NOMES_POSE = {"esquiva": "esquiva: deslize de barriga"}


if __name__ == "__main__":
    from svg import queue, render_all
    if "roupas" in sys.argv[1:]:
        svg, W, H = roupas()
        queue(svg, f"{C.SRC}/ariranha_roupas.svg", f"{C.OUT}/ariranha_roupas.png", W, H, 1)
    else:
        svg, W, H = prancha()
        queue(svg, f"{C.SRC}/ariranha_prancha.svg", f"{C.OUT}/ariranha_prancha.png", W, H, 1)
    print("prancha:", render_all())
