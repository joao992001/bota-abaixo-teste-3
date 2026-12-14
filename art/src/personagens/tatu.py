"""Tatu-bola — 3º bicho do elenco (O PESADO), no estilo C "adesivo" (proposta de 2026-12-14).

Mesmo esqueleto, mesmos botões e mesma hitbox 48×72 da capivara (capivara.draw): este módulo só troca o DESENHO —
corpo redondo e baixo, CASCO de verdade nas costas (escudo do ombro com rosetas, 3 cintas que dobram, escudo do
quadril, borda serrilhada), cabeça com o escudinho na testa, focinho comprido, rabo curto blindado e a BRITADEIRA
(ferramenta em T: as 2 mãos na barra de cima, a ponteira para baixo).

  with vestido():  C.draw(pose, cor)    → desenha o tatu (fora do with, volta a ser a capivara)

Regra do usuário: todo bicho é um trabalhador DA OBRA. ROUPA[0] escolhe a profissão (ROUPAS).
Uso: python3 art/src/personagens/tatu.py roupas → art/out/personagens/tatu_roupas.png
Proposta: docs/revisoes/design_tatu.md · elenco: docs/revisoes/elenco_bichos.md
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
# pele cinza-rosada (cara, braços, pernas) e o casco ocre do tatu-bola de verdade (rosetas mais claras, juntas escuras)
FUR, FUR_S, FUR_D = "#b48f78", "#9c7863", "#6e5243"
FUR_B, FUR_BS = "#a07e69", "#896a57"
BARRIGA = "#ecd6bf"
CASCO, CASCO_S, CASCO_D, CASCO_L = "#cf9f5d", "#b4844a", "#7f5a2f", "#e6c487"
NARIZ = "#3a2620"
ACO, ACO_D, ACO_L = V.ACO, V.ACO_D, V.ACO_L
BORRACHA = "#2f2b30"
MOTOR, MOTOR_S = "#6c7680", "#56606a"           # motor da britadeira (aço escuro)

# ---------------------------------------------------------------- formas (mesmas convenções da capivara)
# CORPO v2 (2026-12-14, depois do "tá meio bugado" do usuário): o casco É o corpo. Uma cúpula só, com o contorno
# único (antes o casco era uma peça maior colada nas costas e lia como mochila); a barriga clara aparece na frente.
TORSO = [(-12, 4), (-18.5, -2), (-22.4, -12), (-22.4, -23), (-18, -32.4), (-9.6, -38.8), (0.6, -40.2), (8.6, -37),
         (14.2, -29.6), (16.8, -19), (16.2, -8), (12, 0), (3, 4.6)]
# região do casco (recortada pelo tronco: só a borda da frente é desenhada); a borda desce da nuca até o quadril
SHELL = [(10, -41), (-6, -46), (-28, -32), (-28, 9), (-1, 9), (1.6, -4), (3, -15), (5, -26), (7.6, -34)]
BORDA = [(7.6, -36), (5, -26), (3, -15), (1.6, -4), (-0.6, 5)]
BARRIGA_PTS = [(6, -36), (11, -34.6), (15.6, -26), (17, -15), (15, -4), (9, 2.6), (2, 4), (2.4, -12), (4, -26)]
SH_TOP, SH_BOT = -26.0, -12.0          # entre os 2 escudos: as 3 cintas que dobram (o tatu-bola tem 3)
_H = [(-13, 0), (-12.4, -7.6), (-7, -13.2), (2, -14.8), (10.6, -12.8), (17.6, -9), (24, -4.6), (28.6, -1.2),
      (29.6, 2.0), (27.6, 4.6), (21, 6.6), (12.6, 9.2), (3.4, 11.4), (-5, 10.6), (-11, 6.6)]
HEAD0 = [(x * 1.06, y * 1.06) for x, y in _H]     # cabeça em cone (coordenadas do desenho da cabeça)
HK = 1.2 / 1.06                                   # v2: cabeça maior, como a dos outros (o rosto é a vitrine)
HEAD = [(x * HK, y * HK) for x, y in HEAD0]
RIG = {
    "hip_h": 19,
    "sh_f": (8, -29), "sh_b": (-1, -30),
    "hp_f": (5, -1), "hp_b": (-8, -1),
    "arm": (11.5, 10.5, 7.8, 6.2),
    "leg": (10.0, 9.5, 10.8, 8.8),
    "neck": (9, -35),
    "head_c": (11, -11),
    "hand_r": 4.4,
}
GRIPS = [(0, -5.2), (0, 5.2)]          # britadeira em T: as 2 mãos na barra, uma de cada lado do eixo
EYE = (7.2, -3.6)
ESCUDO = [(-9, -13.2), (0, -16.4), (9.6, -14.8), (17, -11.2), (23.4, -6.8), (26.4, -3.6), (24.4, -2.0), (19, -3.4),
          (13.4, -5.2), (11.4, -8.8), (5, -9.4), (-3, -9.4), (-8.6, -9.6)]


def _rosetas(pts, box, passo=4.6, r=1.55, cor=CASCO_L, op=0.75):
    """Escamas do casco (rosetas claras em fileiras desencontradas), recortadas na forma."""
    C._n[0] += 1
    cid = f"tr{C._n[0]}"
    x0, y0, x1, y1 = box
    out = f'<clipPath id="{cid}"><path d="{C.smooth(pts)}"/></clipPath><g clip-path="url(#{cid})" opacity="{op}">'
    j = 0
    y = y0
    while y < y1:
        x = x0 + (passo / 2 if j % 2 else 0)
        while x < x1:
            out += f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{r * 1.15:.2f}" ry="{r:.2f}" fill="{cor}"/>'
            x += passo
        y += passo * 0.82
        j += 1
    return out + "</g>"


def casco(m):
    """O casco (v2): a parte de trás da cúpula do corpo, recortada pelo próprio tronco (um contorno só).
    Escudo do ombro (rosetas) · 3 cintas (juntas curvas + plaquinhas) · escudo do quadril · borda grossa serrilhada na
    frente, onde o casco encontra a barriga."""
    torso, sh = m(TORSO), m(SHELL)
    C._n[0] += 1
    ct, cs = f"tk{C._n[0]}", f"ts{C._n[0]}"
    out = (f'<clipPath id="{ct}"><path d="{C.smooth(torso)}"/></clipPath>'
           f'<clipPath id="{cs}"><path d="{C.poly_d(sh)}"/></clipPath>'
           f'<g clip-path="url(#{ct})"><g clip-path="url(#{cs})">')
    out += C.vol(sh, CASCO, CASCO_S, dark=CASCO_D, off=(2.2, -2.4), closed_d=C.poly_d)
    out += _rosetas(sh, (-26, -46, 12, SH_TOP - 0.5))
    out += _rosetas(sh, (-26, SH_BOT + 1.5, 12, 8), passo=4.2, r=1.4)
    h = (SH_BOT - SH_TOP) / 3
    for i in range(4):                                         # juntas das cintas (curvas: o casco é redondo)
        y = SH_TOP + i * h
        d = C._linha(m(C._qpts((-26, y - 3.4), (-10, y + 1.8), (8, y - 0.4))))
        out += f'<path d="{d}" stroke="{CASCO_D}" stroke-width="1.5" fill="none" opacity="0.85"/>'
        if i < 3:
            for x in range(-22, 8, 4):                          # plaquinhas de cada cinta
                yy = y + h * 0.5 + 0.9 * math.cos((x + 10) / 14)
                p0, p1 = m([(x, yy - h * 0.32)])[0], m([(x, yy + h * 0.32)])[0]
                out += (f'<path d="M{p0[0]:.2f},{p0[1]:.2f} L{p1[0]:.2f},{p1[1]:.2f}" stroke="{CASCO_S}" '
                        f'stroke-width="1.1" stroke-linecap="round"/>')
    out += f'<path d="{C._linha(m(C._qpts((-6, -38.4), (-16, -34), (-19.4, -23))))}" stroke="#ffffff" stroke-width="1.6" fill="none" stroke-linecap="round" opacity="0.45"/>'
    out += "</g>"
    bd = m(BORDA)                                               # borda da frente: grossa, com o serrilhado
    out += f'<path d="{C._linha(bd)}" stroke="{CASCO_D}" stroke-width="2.6" fill="none" stroke-linecap="round"/>'
    out += f'<path d="{C._linha([(x - 1.3, y) for x, y in bd])}" stroke="{CASCO_L}" stroke-width="0.9" fill="none" stroke-linecap="round" opacity="0.7"/>'
    for i in range(len(bd) - 1):
        a_, b_ = bd[i], bd[i + 1]
        for t in (0.3, 0.8):
            p = (a_[0] + (b_[0] - a_[0]) * t + 1.4, a_[1] + (b_[1] - a_[1]) * t)
            out += f'<circle cx="{p[0]:.2f}" cy="{p[1]:.2f}" r="1.1" fill="{CASCO_D}" opacity="0.8"/>'
    return out + "</g>"


def torso_svg(col, B=None):
    """Tronco redondo: barriga clara na frente, casco nas costas; a roupa da profissão por cima."""
    m = (lambda pts: [B(q) for q in pts]) if B else (lambda pts: pts)
    torso = m(TORSO)
    C._n[0] += 1
    cid = f"tt{C._n[0]}"
    tras = ROUPAS[ROUPA[0]].get("tras")
    out = (tras(col, m) if tras else "") + C.vol(torso, FUR, FUR_S, dark=FUR_D, off=(2.2, -2.0))
    out += f'<clipPath id="{cid}"><path d="{C.smooth(torso)}"/></clipPath><g clip-path="url(#{cid})">'
    bar = m(BARRIGA_PTS)
    out += C.S(C.smooth(bar), BARRIGA, C.bbox(bar), k=0.45)
    for x, y in ((8, -22), (11, -14), (6, -8), (12, -28)):          # pelinhos da barriga
        p = m([(x, y)])[0]
        out += f'<path d="M{p[0]:.2f},{p[1]:.2f} q1.2,1.4 2.6,1.2" stroke="#c9ae93" stroke-width="0.7" fill="none"/>'
    out += "</g>"
    out += casco(m)
    out += ROUPAS[ROUPA[0]]["corpo"](col, m)
    return out


def olho(expr, look):
    V.SOBR, sobr = "#4a3426", V.SOBR
    try:
        return V._olho(expr, look, EYE[0], EYE[1], 5.4, 6.4, 2.8, 0.0, 2.6)
    finally:
        V.SOBR = sobr


def boca(expr):
    if expr in ("grito", "vitoria"):
        return ('<path d="M15.6,4.6 Q21.4,3.4 26.4,3.8 Q24.6,12 18.6,11 Z" fill="#6e2430"/>'
                '<path d="M17.8,9.4 Q21,8 23.6,9.6 Q21.2,11.4 17.8,9.4 Z" fill="#e07580"/>')
    if expr == "susto":
        return '<path d="M20,4.6 Q23,4 25.6,4.4 Q25,9.4 21.8,9 Z" fill="#6e2430"/>'
    if expr in ("esforco", "forca", "preso", "brilho"):
        return ('<path d="M16.2,4.6 Q21.2,3.8 26,4.2 L25.6,8 Q21,8.8 16.8,7.4 Z" fill="#6e2430"/>'
                '<path d="M16.8,4.8 L25.8,4.4 L25.6,6.2 L24.4,5.4 L23,6.4 L21.6,5.5 L20.2,6.5 L18.8,5.6 L17.4,6.2 Z" fill="#fffaf0"/>')
    if expr == "segura":
        return f'<path d="M19,6 Q22,7 25,5" stroke="{INK}" stroke-width="1.4" fill="none" stroke-linecap="round"/>'
    if expr == "negado":
        return f'<path d="M18.6,6.2 H24.8" stroke="{INK}" stroke-width="1.25" stroke-linecap="round"/>'
    if expr in ("eliminado", "tonto"):
        return f'<path d="M15.6,6.6 q1.8,-1.8 3.6,0 q1.8,1.8 3.6,0 q1.8,-1.8 3.6,0" stroke="{INK}" stroke-width="1.25" fill="none" stroke-linecap="round"/>'
    if expr == "apanha":
        return f'<path d="M16.6,7.6 Q21,5.2 25.8,6.2" stroke="{INK}" stroke-width="1.35" fill="none" stroke-linecap="round"/>'
    if expr == "esquiva":
        return f'<path d="M18.2,6 Q22,6.6 25.6,4.4" stroke="{INK}" stroke-width="1.25" fill="none" stroke-linecap="round"/>'
    return f'<path d="M25.4,4 Q22,8 16,5.2" stroke="{INK}" stroke-width="1.25" fill="none" stroke-linecap="round"/>'


def orelha(ear=0.0, cor=None):
    """Orelha pequena e em pé, atrás do olho (o tatu-bola tem orelha curta e larga)."""
    a = -26 + ear * 0.6
    return (f'<g transform="translate(-6.6,-5.4) rotate({a:.1f})">'
            + C.S(C.smooth([(-3.4, 0), (-3.2, -6), (-0.6, -9.6), (2.4, -8.6), (3.6, -3), (3, 0.6)]), cor or FUR_S,
                  (-5, -11, 5, 2), k=0.4, dark=FUR_D)
            + f'<path d="M-1.4,-1 Q-1.2,-6 0.6,-7.6 Q2,-4.4 1.6,-0.6 Z" fill="#8a6050" opacity="0.8"/></g>')


def head_svg(col, expr, ear=0.0, helmet_dy=0.0, look=(1.2, 0.3)):
    roupa = ROUPAS[ROUPA[0]]
    out = C.vol(HEAD0, FUR, FUR_S, dark=FUR_D, off=(2.4, -2.2))
    C._n[0] += 1
    cid = f"th{C._n[0]}"
    out += (f'<clipPath id="{cid}"><path d="{C.smooth(HEAD0)}"/></clipPath><g clip-path="url(#{cid})">'
            + C.S(ellipse_d(8, 13, 16, 5.6), shade(FUR, 0.16), (-9, 6, 25, 19), k=0.45) + "</g>")
    esc = ESCUDO
    out += C.vol(esc, CASCO, CASCO_S, dark=CASCO_D, off=(1.4, -1.4), k=0.45)
    out += _rosetas(esc, (-10, -17, 22, -6), passo=3.6, r=1.1)
    out += f'<path d="M-2,-14.6 Q6,-14.4 12.4,-11.6" stroke="#ffffff" stroke-width="1" fill="none" stroke-linecap="round" opacity="0.45"/>'
    out += f'<ellipse cx="10.4" cy="4.2" rx="4.2" ry="2.4" fill="#e2806e" opacity="0.5"/>'
    out += (C.S(ellipse_d(29.2, 1.0, 2.6, 2.2), NARIZ, (26, -2, 32.4, 4), k=0.4)
            + f'<ellipse cx="29.6" cy="0.2" rx="0.9" ry="0.55" fill="#8a6a5c" opacity="0.8"/>')
    for x0, y0, dx, dy in ((23.6, 5.6, 2.6, 2.8), (21, 6.6, 1.6, 3.0)):          # pelinhos do queixo
        out += f'<path d="M{x0},{y0} q{dx * 0.4},{dy * 0.6} {dx},{dy}" stroke="#e8d6c4" stroke-width="0.6" fill="none" stroke-linecap="round"/>'
    out += f'<g clip-path="url(#{cid})">{boca(expr)}</g>'
    out += f'<clipPath id="{cid}o"><path d="{C.smooth([(x, y - 1.5) for x, y in HEAD0])}"/></clipPath>'
    out += f'<g clip-path="url(#{cid}o)">{olho(expr, look)}</g>'
    out += "" if roupa.get("sem_orelha") else orelha(ear)      # orelha curta e em pé, aparece por baixo da aba
    out += roupa["cabeca"](col, helmet_dy, expr, ear)
    if expr in ("segura", "preso", "negado"):
        out += (f'<path d="M-11,-1 q-3.2,4.6 0,6.2 q3.2,-1.6 0,-6.2 Z" fill="#bfe9ff"/>'
                f'<ellipse cx="-11.7" cy="3.2" rx="0.7" ry="1.1" fill="#ffffff"/>')
    return f'<g transform="scale({HK:.4f})">{out}</g>'


def britadeira(col=None):
    """Britadeira: origem no meio da barra em T (as 2 pegadas, uma de cada lado), +x para a ponteira.
    Barra de aço com manoplas na cor do jogador · motor de aço escuro com a faixa de aviso amarela e preta e o anel
    na cor do jogador · bucha de aço · ponteira comprida e afiada (é o que faz ler 'britadeira' de longe)."""
    col = col or C.PLAYER[0]
    out = f'<path d="M0,-11 V11" stroke="{ACO_D}" stroke-width="3.8" stroke-linecap="round"/>'
    for y0 in (-11.6, 5.0):
        out += (f'<rect x="-2.9" y="{y0}" width="5.8" height="6.6" rx="2.4" fill="{col}"/>'
                f'<rect x="-2.9" y="{y0 + 3.6}" width="5.8" height="3" rx="1.4" fill="{shade(col, -0.25)}"/>')
    out += f'<rect x="-1" y="-2.6" width="5" height="5.2" fill="{ACO_D}"/>'
    corpo = [(3.4, -6.8), (8, -8), (21, -8), (24.6, -6.4), (24.6, 6.4), (21, 8), (8, 8), (3.4, 6.8)]
    out += C.vol(corpo, MOTOR, MOTOR_S, k=0.4, off=(0, 1.6), dark=shade(MOTOR, -0.3), closed_d=C.poly_d)
    C._n[0] += 1
    cid = f"tb{C._n[0]}"
    out += (f'<clipPath id="{cid}"><path d="{C.poly_d(corpo)}"/></clipPath><g clip-path="url(#{cid})">'
            f'<rect x="16" y="-9" width="9" height="18" fill="#f2c230"/>'
            + "".join(f'<path d="M{x},-9 l-4.4,18 h2.6 l4.4,-18 Z" fill="#2c2a2e"/>' for x in (19.4, 24.4))
            + f'<rect x="9.6" y="-9" width="4" height="18" fill="{col}"/>'
            + "</g>")
    out += "".join(f'<path d="M{x},-5.4 V5.4" stroke="{shade(MOTOR, -0.32)}" stroke-width="1.1" stroke-linecap="round"/>'
                   for x in (5.6, 7.6))                                         # respiros do motor
    out += f'<path d="M5,-7 H15" stroke="#ffffff" stroke-width="1.3" stroke-linecap="round" opacity="0.45"/>'
    bucha = [(24.6, -4.8), (29.4, -4.4), (29.4, 4.4), (24.6, 4.8)]
    out += C.vol(bucha, ACO, ACO_D, k=0.4, off=(0, 1.2), closed_d=C.poly_d)
    ponta = [(29.4, -2.5), (37.6, -2.1), (41.6, 0), (37.6, 2.1), (29.4, 2.5)]     # v2: 5 mais curta (pegada no peito)
    out += C.vol(ponta, ACO_L, ACO, k=0.4, off=(0, 0.9), closed_d=C.poly_d)
    out += f'<path d="M30,-1 H37" stroke="#ffffff" stroke-width="0.8" stroke-linecap="round" opacity="0.6"/>'
    return out


def mao(p, back=False, ang=0.0):
    return V.luva(p, back, ang)


def rabo(pose, T, col):
    """Rabo curto e blindado (anéis), saindo baixo por trás do casco."""
    base = T((-16, 1))
    lean = pose.get("lean", 0)
    if pose.get("rabo"):
        mid, tip = (tuple(q) for q in pose["rabo"])
    else:
        mid = C.add(base, C.rot((-5.4, 3.0), lean * 0.4))
        tip = C.add(base, C.rot((-10.4, 6.0), lean * 0.3))
    pts = C.tube_pts(base, mid, tip, 7.6, 3.0, n=10)
    out = C.vol(pts, CASCO, CASCO_S, k=0.5, off=(0.8, -0.8), dark=CASCO_D, closed_d=C.poly_d)
    for t in (0.35, 0.6, 0.82):                                   # anéis
        q = (base[0] + (tip[0] - base[0]) * t, base[1] + (tip[1] - base[1]) * t)
        u = _dir(base, tip)
        w = 7.6 - 4.6 * t
        out += _faixa(q, u, w, CASCO_D, 0.9)
    return out


# ---------------------------------------------------------------- utilidades de roupa (as mesmas da ariranha)
def _faixa(p, u, w, cor, larg=2.3):
    nx, ny = -u[1], u[0]
    return (f'<path d="M{p[0] + nx * w / 2:.2f},{p[1] + ny * w / 2:.2f} L{p[0] - nx * w / 2:.2f},{p[1] - ny * w / 2:.2f}" '
            f'stroke="{cor}" stroke-width="{larg}"/>')


def _dir(a, b):
    L = math.hypot(b[0] - a[0], b[1] - a[1]) or 1.0
    return ((b[0] - a[0]) / L, (b[1] - a[1]) / L)


def _lerp(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def _fivela(p, s=1.6):
    return (f'<rect x="{p[0] - s:.2f}" y="{p[1] - s:.2f}" width="{2 * s:.2f}" height="{2 * s:.2f}" rx="0.5" fill="none" '
            f'stroke="{ACO}" stroke-width="0.9"/>')


def _costura(pts, cor="#ffffff", op=0.55):
    return (f'<path d="{C._linha(pts)}" stroke="{cor}" stroke-width="0.55" fill="none" stroke-dasharray="1.1 0.9" '
            f'opacity="{op}"/>')


def _cinto(m, cor, larg=3.0, y=-6.4):
    d = C._linha(m(C._qpts((-23, y - 1.4), (-4, y + 2.4), (17, y))))
    return f'<path d="{d}" stroke="{cor}" stroke-width="{larg}" fill="none"/>'


# ---------------------------------------------------------------- ROUPAS DA OBRA (proposta de 2026-12-14)
WEB, WEB_L = "#34303a", "#57505e"
BOTINA, BOTINA_B, BOTINA_S = "#c48a45", "#a7733a", "#5a4038"
BORR, BORR_B, BORR_S = "#3a3a40", "#2e2e33", "#1d1d21"          # galocha preta (túnel)
FELTRO = "#2d2b31"


def _bota(p, ang, back, cor, cor_b, sola, alta=False, biqueira=False, faixa=False, piche=False):
    col = cor_b if back else cor
    k = 1.06
    cano = [(-5.6, -11.2), (1.6, -11.6)] if alta else [(-5.6, -8.4), (1.8, -9.0)]
    pts = [(x * k, y * k) for x, y in cano + [(6.6, -6.4), (11.4, -3.8), (13.2, -0.4), (12.6, 1.6), (-5.8, 1.6)]]
    pts = [C.add(C.rot(q, ang), p) for q in pts]
    out = C.S(C.smooth(pts), col, C.bbox(pts), k=0.45)
    so = [C.add(C.rot((x * k, y * k), ang), p) for x, y in ((-6, -0.4), (13, -0.4), (12.8, 2.0), (-6, 2.0))]
    out += f'<path d="{C.poly_d(so)}" fill="{shade(sola, -0.12) if back else sola}"/>'
    bico = [C.add(C.rot((x * k, y * k), ang), p) for x, y in ((6.6, -6), (11.4, -3.6), (12.8, -0.6), (6.4, -0.6))]
    out += f'<path d="{C.smooth(bico)}" fill="{(shade(ACO, -0.1) if back else ACO) if biqueira else shade(col, 0.16)}"/>'
    P = lambda x, y: C.add(C.rot((x * k, y * k), ang), p)  # noqa: E731
    if not alta:                                                 # cadarço cruzado e a língua da botina
        lng = [P(-0.4, -9.6), P(2.6, -10.4), P(3.4, -8.2), P(0.6, -7.6)]
        out += f'<path d="{C.smooth(lng)}" fill="{shade(col, -0.12)}"/>'
        for x, y in ((2.2, -7.4), (3.8, -6.2), (5.4, -5.0)):
            a, b = P(x - 1.1, y - 0.9), P(x + 1.1, y + 0.9)
            c, d = P(x - 1.1, y + 0.9), P(x + 1.1, y - 0.9)
            out += (f'<path d="M{a[0]:.2f},{a[1]:.2f} L{b[0]:.2f},{b[1]:.2f} M{c[0]:.2f},{c[1]:.2f} L{d[0]:.2f},{d[1]:.2f}" '
                    f'stroke="#f2e6cf" stroke-width="0.6" stroke-linecap="round" opacity="0.9"/>')
    sc = [P(-5.2, -1.6), P(12.2, -1.6)]                          # costura da sola
    out += (f'<path d="M{sc[0][0]:.2f},{sc[0][1]:.2f} L{sc[1][0]:.2f},{sc[1][1]:.2f}" stroke="#f2e6cf" stroke-width="0.5" '
            f'stroke-dasharray="1 0.8" opacity="0.6"/>')
    if faixa:                                                    # galocha: faixa refletiva no cano
        f0, f1 = P(-5.6, -8.4), P(2.4, -8.8)
        out += (f'<path d="M{f0[0]:.2f},{f0[1]:.2f} L{f1[0]:.2f},{f1[1]:.2f}" stroke="{C.STRIPE if not back else shade(C.STRIPE, -0.15)}" '
                f'stroke-width="2"/>')
    if piche:                                                    # respingos de piche (asfalto)
        for x, y, r in ((3, -4, 1.1), (8.6, -2.4, 0.8), (-2.4, -5.6, 0.7), (10.6, -0.8, 0.6)):
            q = P(x, y)
            out += f'<ellipse cx="{q[0]:.2f}" cy="{q[1]:.2f}" rx="{r * 1.2:.2f}" ry="{r:.2f}" fill="#1f1d22" opacity="0.85"/>'
    return out


def botina_aco(p, ang, back=False):
    return _bota(p, ang, back, BOTINA, BOTINA_B, BOTINA_S, biqueira=True)


def botina(p, ang, back=False):
    return _bota(p, ang, back, BOTINA, BOTINA_B, BOTINA_S, piche=True)


def galocha_preta(p, ang, back=False):
    return _bota(p, ang, back, BORR, BORR_B, BORR_S, alta=True, faixa=True)


def joelheira(hp, knee, end, col, side):
    """Joelheira de borracha (quem trabalha de britadeira se ajoelha)."""
    w = RIG["leg"][2]
    c = "#55505a" if side == "f" else "#433f48"
    u = _dir(hp, knee)
    p = _lerp(hp, knee, 0.9)
    return (f'<ellipse cx="{p[0]:.2f}" cy="{p[1]:.2f}" rx="{w * 0.42:.2f}" ry="{w * 0.36:.2f}" fill="{c}" '
            f'transform="rotate({math.degrees(math.atan2(u[1], u[0])):.1f} {p[0]:.2f} {p[1]:.2f})"/>'
            + _faixa(_lerp(hp, knee, 0.55), u, w + 0.6, c, 1.4)
            + _fivela(_lerp(hp, knee, 0.55), 1.4))


def _calca(hp, knee, end, col, side, faixa_t, ate=1.0, remendo=False, piche=False):
    a, b, w0, w1 = RIG["leg"]
    c = col if side == "f" else shade(col, -0.16)
    fim = _lerp(knee, end, ate)
    pts = C.tube_pts(hp, knee, fim, w0 + 1.4, w1 + 1.4)
    out = C.vol(pts, c, shade(c, -0.2), k=0.55, off=(1.1, -1.0), closed_d=C.poly_d)
    if faixa_t is not None:
        t, seg = faixa_t
        p0, p1 = (hp, knee) if seg == "coxa" else (knee, fim)
        out += _faixa(_lerp(p0, p1, t), _dir(p0, p1), w0 + 1.2, C.STRIPE if side == "f" else shade(C.STRIPE, -0.15), 2.4)
    if remendo:                                                   # joelho reforçado, costurado
        q = _lerp(hp, knee, 0.86)
        ang = math.degrees(math.atan2(knee[1] - hp[1], knee[0] - hp[0]))
        out += (f'<g transform="translate({q[0]:.2f},{q[1]:.2f}) rotate({ang:.1f})">'
                f'<rect x="-3" y="-3.4" width="6" height="6.8" rx="1.6" fill="{shade(c, -0.22)}"/>'
                f'<rect x="-2.2" y="-2.6" width="4.4" height="5.2" rx="1.1" fill="none" stroke="{shade(c, 0.3)}" '
                f'stroke-width="0.5" stroke-dasharray="0.9 0.7"/></g>')
    if piche:
        for t, dx, r in ((0.3, 1.2, 0.9), (0.7, -1.4, 0.7)):
            q = _lerp(knee, fim, t)
            out += f'<ellipse cx="{q[0] + dx:.2f}" cy="{q[1]:.2f}" rx="{r * 1.3:.2f}" ry="{r:.2f}" fill="#1f1d22" opacity="0.8"/>'
    return out


def calca_macacao(hp, knee, end, col, side):
    """Perna do macacão (faixa refletiva na canela)."""
    return _calca(hp, knee, end, col, side, (0.4, "canela"), remendo=True)


def calca_faixa(hp, knee, end, col, side):
    """Calça de brim (faixa refletiva na coxa), cinza-azulada: a cor do jogador fica no capacete e no suspensório."""
    return _calca(hp, knee, end, "#5d6a7a", side, (0.5, "coxa"), ate=0.85, remendo=True, piche=True)


# --- cabeças
def _capacete(col, hdy, aba=True, rot=-4):
    hcd = shade(col, -0.3)
    out = f'<g transform="translate(-1,{hdy:.2f}) rotate({rot} 0 -12)">'
    dome = [(-14.6, -10.4), (-13.8, -18.6), (-7.6, -25), (1.6, -27.2), (10.4, -24.6), (15.2, -18.4), (15.6, -11.6),
            (0, -11.4)]
    out += C.cast([(-16, -10.6), (8, -11.4), (24, -10.2), (24, -8.6), (8, -9), (-16, -8.6)], HEAD0, off=(0, 0.6), op=0.18)
    out += C.vol(dome, col, shade(col, -0.16), dark=hcd, off=(2.2, -2.4))
    out += f'<path d="M-5.6,-24 Q3,-28.4 11,-22.6" stroke="{shade(col, 0.28)}" stroke-width="2.6" fill="none" stroke-linecap="round"/>'
    if aba:
        aba_ = [(-17.4, -12.8), (0, -13.6), (15, -13.4), (24, -11.8), (24.4, -9.4), (15, -9.8), (0, -9.8), (-17.4, -9.6)]
        out += C.S(C.smooth(aba_), hcd, (-18, -15, 25, -8), k=0.45)
    out += f'<path d="M5,-26 Q12,-23.4 14,-17.4" stroke="#ffffff" stroke-width="1.4" fill="none" stroke-linecap="round" opacity="0.55"/>'
    return out, hcd


def capacete_abafador(col, hdy, expr, ear=0.0):
    """Demolidor: capacete com aba + abafador de ouvido (concha grande sobre a orelha) + óculos de proteção
    levantados na aba."""
    out, hcd = _capacete(col, hdy)
    out += (f'<path d="M-7.6,-11.6 Q-8.4,-4 -5.6,-1.6" stroke="{WEB}" stroke-width="2.4" fill="none" stroke-linecap="round"/>'
            + C.S(ellipse_d(-5.4, -2.4, 4.6, 5.4), FELTRO, (-10.6, -8.4, -0.4, 3.6), k=0.4)
            + C.S(ellipse_d(-5.0, -2.4, 3.0, 3.8), "#f2c230", (-8.4, -6.6, -1.6, 1.8), k=0.4)
            + f'<ellipse cx="-4.6" cy="-3.6" rx="1.2" ry="1.6" fill="#ffffff" opacity="0.45"/>')
    out += (f'<circle cx="-7" cy="-20.4" r="2.9" fill="#ffffff"/>'                       # adesivo de segurança
            f'<path d="M-7,-22.2 V-18.6 M-8.8,-20.4 H-5.2" stroke="#2e9e55" stroke-width="1.3"/>')
    # óculos de proteção levantados, presos no capacete (elástico na cor escura)
    out += (f'<path d="M-12.6,-15.6 Q0,-19 12.4,-15.2" stroke="{WEB}" stroke-width="2.2" fill="none"/>'
            f'<rect x="4.6" y="-19.8" width="10.4" height="6" rx="2.8" fill="{WEB}"/>'
            f'<rect x="5.8" y="-18.8" width="8" height="4" rx="2" fill="#9fd8ee"/>'
            f'<path d="M7,-18 L9.4,-15.6" stroke="#ffffff" stroke-width="0.9" opacity="0.8"/>')
    return out + "</g>"


def capacete_mineiro(col, hdy, expr, ear=0.0):
    """Tuneleiro: capacete de mineiro com a lanterna grande na frente (o tatu cava)."""
    out, hcd = _capacete(col, hdy, aba=True, rot=-2)
    out += (f'<g transform="translate(13.2,-19.2) rotate(-8)">'
            f'<rect x="-4.6" y="-4.6" width="9.4" height="9.2" rx="2.4" fill="{WEB}"/>'
            f'<ellipse cx="4.8" cy="0" rx="2.4" ry="4.0" fill="#ffe27a"/>'
            f'<ellipse cx="5.4" cy="-1.2" rx="0.8" ry="1.4" fill="#ffffff"/>'
            f'<path d="M7.6,-3 l7,-3 M7.8,0 l8,0 M7.6,3 l7,3" stroke="#ffe27a" stroke-width="1.2" stroke-linecap="round" opacity="0.7"/></g>')
    out += f'<path d="M-13.4,-17 Q0,-21.4 11,-20" stroke="{WEB}" stroke-width="1.8" fill="none"/>'
    out += (f'<rect x="-9.6" y="-23.4" width="5.6" height="3.6" rx="0.8" fill="#f2c230" transform="rotate(-14 -6.8 -21.6)"/>'
            f'<path d="M-8.6,-22.6 l3.4,0.4" stroke="#2c2a2e" stroke-width="0.7" transform="rotate(-14 -6.8 -21.6)"/>')
    return out + "</g>"


def capacete_nuca(col, hdy, expr, ear=0.0):
    """Asfalteiro: capacete com o pano de nuca (protege do sol do asfalto), na cor do jogador: balança atrasado
    como as orelhas da capivara (pose["ear"])."""
    hcd = shade(col, -0.3)
    a = ear * 0.5
    pano = [(-13.6, -12.6), (-1, -13.2), (-2.2, -4), (-6, 5.6), (-11, 7.4), (-16.2, 6.2), (-18.6, -2), (-17.2, -9.4)]
    piv = (-6, -12)
    pano = [C.add(C.rot((q[0] - piv[0], q[1] - piv[1]), a), piv) for q in pano]
    sombra = f'<g transform="translate(-1,{hdy:.2f})">'
    sombra += C.vol(pano, shade(col, 0.1), shade(col, -0.12), off=(1.6, -1.4))
    for t in (0.35, 0.65):
        p0, p1 = _lerp(pano[0], pano[7], t), _lerp(pano[1], pano[3], t)
        sombra += f'<path d="M{p0[0]:.2f},{p0[1] + 6:.2f} L{p1[0]:.2f},{p1[1] + 5:.2f}" stroke="{shade(col, -0.25)}" stroke-width="0.8" opacity="0.6"/>'
    sombra += "</g>"
    out, _ = _capacete(col, hdy, aba=True, rot=-3)
    return sombra + out + "</g>"


# --- corpos
def colete_refletivo(col, m):
    """Demolidor: colete na cor do jogador pela frente (2 faixas refletivas) e alça por cima do casco."""
    vest = m([(3, -34.6), (10.4, -34.6), (15.6, -26), (17.2, -15), (16, -6), (11, -2.4), (4, -3), (1.6, -14), (1.4, -26)])
    out = C.vol(vest, col, shade(col, -0.2), off=(2.2, -1.8))
    vc = f"tv{C._n[0]}"
    C._n[0] += 1
    f1 = C._linha(m(C._qpts((0, -24.6), (9, -23.6), (18, -24.2)) + C._qpts((18, -21.8), (9, -21.2), (0, -22.2))), True)
    f2 = C._linha(m(C._qpts((0, -15.4), (9, -14.4), (18, -15)) + C._qpts((18, -12.6), (9, -12), (0, -13))), True)
    out += (f'<clipPath id="{vc}"><path d="{C.smooth(vest)}"/></clipPath><g clip-path="url(#{vc})">'
            f'<path d="{f1}" fill="{C.STRIPE}"/><path d="{f2}" fill="{C.STRIPE}"/></g>')
    alca = C._linha(m(C._qpts((5, -35.4), (-3, -40.6), (-13, -35.4))))
    out += f'<path d="{alca}" stroke="{shade(col, -0.12)}" stroke-width="4" fill="none" stroke-linecap="round"/>'
    out += f'<path d="{alca}" stroke="{C.STRIPE}" stroke-width="1.2" fill="none" stroke-linecap="round" opacity="0.8"/>'
    out += _costura(m([(14.4, -28), (15.8, -18), (15, -8), (11, -4.4), (5, -4.8)]))
    out += _costura(m([(3, -32.6), (9.6, -32.8)]))
    bol = m([(3.4, -20.6), (9.2, -20.6), (9, -15.6), (3.6, -15.6)])           # bolso com o lápis de carpinteiro
    lap = m([(6.4, -20.4), (7.2, -25.2), (8.6, -25), (8, -20.2)])
    out += f'<path d="{C.poly_d(lap)}" fill="#e8892e"/>'
    pt = m([(7.2, -25.2), (7.9, -26.8), (8.6, -25)])
    out += f'<path d="{C.poly_d(pt)}" fill="#f0d9b0"/>'
    out += f'<path d="{C.poly_d(bol)}" fill="{shade(col, -0.14)}"/>'
    out += f'<path d="{C.poly_d(m([(3.2, -20.8), (9.4, -20.8), (9.4, -19), (3.2, -19)]))}" fill="{shade(col, -0.26)}"/>'
    out += _costura(m([(4.2, -16.4), (8.4, -16.4)]), op=0.5)
    cx, cy = m([(4.6, -29.6)])[0]                                                   # crachá preso na alça
    out += (f'<path d="M{cx:.2f},{cy - 4.4:.2f} v1.6" stroke="{ACO}" stroke-width="0.8"/>'
            f'<rect x="{cx - 1.8:.2f}" y="{cy - 2.8:.2f}" width="3.6" height="4.6" rx="0.5" fill="#fbf8ee"/>'
            f'<rect x="{cx - 1.8:.2f}" y="{cy - 2.8:.2f}" width="3.6" height="1.2" fill="{shade(col, -0.3)}"/>'
            f'<rect x="{cx - 1.2:.2f}" y="{cy - 1.2:.2f}" width="1.5" height="1.7" fill="#b48f78"/>')
    out += _cinto(m, "#6b4a2e", 3.2)                                                # cinto de ferramentas de couro
    out += _fivela(m([(14, -6.6)])[0], 1.7)
    tal = m([(-7.4, -7), (-8.8, -13.6), (-7.6, -13.8), (-6.4, -7)])               # talhadeira e martelinho na bolsa
    out += f'<path d="{C.poly_d(tal)}" fill="{ACO}"/>'
    cab = m([(-3.6, -7), (-3.2, -13), (-2, -13), (-2.4, -7)])
    out += f'<path d="{C.poly_d(cab)}" fill="#c48a45"/>'
    cab2 = m([(-4.6, -13), (-0.6, -13.4), (-0.6, -15), (-4.6, -14.8)])
    out += f'<path d="{C.poly_d(cab2)}" fill="{ACO_D}"/>'
    bolsa = m([(-10, -7.4), (-0.6, -7.4), (-1, 1.6), (-5, 2.8), (-9.4, 1.6)])
    out += C.vol(bolsa, "#8a5f37", "#6b4a2e", k=0.5, off=(1, -1), closed_d=C.poly_d)
    out += f'<path d="{C.poly_d(m([(-10.2, -7.6), (-0.4, -7.6), (-0.8, -4.2), (-9.8, -4.2)]))}" fill="#6b4a2e"/>'
    out += _costura(m([(-9, -3.2), (-5, -2.4), (-1.6, -3.2)]), "#e8cfa6", 0.7)
    return out


def macacao_mascara(col, m):
    """Tuneleiro: macacão na cor do jogador pela frente (bolso, zíper) + máscara de pó branca pendurada no pescoço."""
    mac = m([(2.6, -33), (10.4, -33.6), (15.6, -26), (17.2, -14), (16.4, -4), (11.6, 2), (4, 4.2), (1.4, -8), (1.2, -22)])
    out = C.vol(mac, col, shade(col, -0.2), off=(2.2, -1.8))
    z = C._linha(m(C._qpts((6, -30), (8.4, -16), (7.4, 2))))
    out += f'<path d="{z}" stroke="{shade(col, -0.38)}" stroke-width="1.1" fill="none" stroke-dasharray="1.4 1"/>'
    bx, by = m([(12.2, -20)])[0]
    out += (f'<rect x="{bx - 3:.2f}" y="{by - 2:.2f}" width="6" height="5.4" rx="1.1" fill="{shade(col, -0.22)}"/>'
            f'<path d="M{bx - 2.6:.2f},{by - 0.8:.2f} h5.2" stroke="{shade(col, 0.25)}" stroke-width="0.8"/>')
    out += _costura(m([(14.2, -28), (15.6, -16), (14.8, -4), (10.6, 0.6)]))
    out += _costura(m([(3.4, -31.6), (9.6, -32)]))
    cint = C._linha(m(C._qpts((-23, -7.4), (-6, -4.6), (17, -6.2))))
    out += f'<path d="{cint}" stroke="{C.STRIPE}" stroke-width="2.4" fill="none"/>'
    out += _fivela(m([(13.6, -6.2)])[0], 1.5)
    cabo = C._linha(m(C._qpts((-9, -11.4), (-21, -26), (1, -39))))               # cabo da lanterna até o capacete
    out += f'<path d="{cabo}" stroke="{WEB}" stroke-width="1.3" fill="none" stroke-linecap="round"/>'
    bat = m([(-12.6, -12.4), (-5, -12.4), (-5, -4.4), (-12.6, -4.4)])            # bateria da lanterna no cinto
    out += C.vol(bat, WEB, "#25222a", k=0.4, off=(0.8, -0.8), closed_d=C.poly_d)
    lx, ly = m([(-7, -10.2)])[0]
    out += f'<circle cx="{lx:.2f}" cy="{ly:.2f}" r="0.9" fill="#7fe07a"/>'
    out += _costura(m([(-11.6, -6.6), (-6, -6.6)]), "#8a8494", 0.8)
    mx, my = m([(10.4, -33.4)])[0]                                   # máscara de pó pendurada
    out += (f'<path d="M{mx - 6:.2f},{my - 3:.2f} Q{mx - 1:.2f},{my + 2:.2f} {mx + 3:.2f},{my - 4:.2f}" stroke="{WEB}" stroke-width="0.9" fill="none"/>'
            + C.S(C.smooth([(mx - 1.4, my - 1.6), (mx + 4.6, my - 2.6), (mx + 6.4, my + 1.6), (mx + 3.6, my + 5),
                            (mx - 0.6, my + 3.6)]), "#f4f2ec", (mx - 3, my - 4, mx + 8, my + 6), k=0.4)
            + f'<circle cx="{mx + 3.4:.2f}" cy="{my + 1.2:.2f}" r="1.5" fill="#c8c6c0"/>')
    return out


def suspensorio_x(col, m):
    """Asfalteiro: suspensório refletivo em X na cor do jogador (com as faixas prateadas) sobre a barriga e o casco,
    e o cinto."""
    out = ""
    for p0, c, p1 in (((4, -35), (8, -20), (14.6, -6.4)), ((14.6, -33), (8, -20), (2, -6)),
                      ((-2, -39.6), (-14, -30), (-21, -14))):
        d = C._linha(m(C._qpts(p0, c, p1)))
        out += f'<path d="{d}" stroke="{col}" stroke-width="5.2" fill="none" stroke-linecap="round"/>'
        out += f'<path d="{d}" stroke="{C.STRIPE}" stroke-width="1.8" fill="none" stroke-linecap="round"/>'
    cx, cy = m([(8.4, -20.4)])[0]
    out += f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="2.6" fill="{shade(col, -0.2)}"/>'
    cint = C._linha(m(C._qpts((-23, -7.4), (-4, -4.2), (17, -6.4))))
    out += f'<path d="{cint}" stroke="{WEB}" stroke-width="3.2" fill="none"/>'
    bx, by = m([(14.6, -6.2)])[0]
    out += f'<rect x="{bx - 2.4:.2f}" y="{by - 2:.2f}" width="4.8" height="4" rx="0.7" fill="{ACO}" stroke="{ACO_D}" stroke-width="0.6"/>'
    for p0 in ((4, -35), (14.6, -33)):                                            # presilhas do suspensório
        q = m([p0])[0]
        out += f'<rect x="{q[0] - 1.6:.2f}" y="{q[1] - 1:.2f}" width="3.2" height="2.4" rx="0.5" fill="{ACO}"/>'
    sq = m([(-19.4, -15.6), (-14.6, -15.6), (-14.2, -6), (-19.8, -6)])           # squeeze de água (sol do asfalto)
    out += C.vol(sq, "#e9eef2", "#c5cdd4", k=0.4, off=(0.8, -0.8), closed_d=C.poly_d)
    out += f'<path d="{C.poly_d(m([(-19.6, -12.4), (-14.4, -12.4), (-14.4, -10), (-19.6, -10)]))}" fill="{col}"/>'
    out += f'<path d="{C.poly_d(m([(-18.2, -15.4), (-15.8, -15.4), (-16.2, -17.6), (-17.8, -17.6)]))}" fill="{WEB}"/>'
    toa = m([(-9.6, -6.6), (-2.6, -6.6), (-2.2, 5), (-6, 3.8), (-10, 5.2)])     # toalhinha pendurada no cinto
    out += C.vol(toa, "#f6f3ea", "#d9d4c6", k=0.5, off=(0.8, -0.8), closed_d=C.poly_d)
    for y in (-1.6, 0.6):
        out += f'<path d="{C._linha(m([(-9.8, y), (-2.4, y)]))}" stroke="{col}" stroke-width="1" fill="none"/>'
    return out


ROUPAS = {
    "demolidor": {"cabeca": capacete_abafador, "corpo": colete_refletivo, "sem_orelha": True,
                  "estilo": {"pe": botina_aco, "perna": joelheira}},
    "tuneleiro": {"cabeca": capacete_mineiro, "corpo": macacao_mascara,
                  "estilo": {"pe": galocha_preta, "perna": calca_macacao}},
    "asfalteiro": {"cabeca": capacete_nuca, "corpo": suspensorio_x, "sem_orelha": True,
                   "estilo": {"pe": botina, "perna": calca_faixa}},
}
ROUPA = ["tuneleiro"]          # escolhida pelo usuário em 2026-12-14 ("B")


TROCA = {"TORSO": TORSO, "HEAD": HEAD, "RIG": RIG, "GRIPS": GRIPS, "FUR": FUR, "FUR_S": FUR_S, "FUR_D": FUR_D,
         "FUR_B": FUR_B, "FUR_BS": FUR_BS, "head_svg": head_svg, "torso_svg": torso_svg, "tool_svg": britadeira}
ESTILO = {"mao": mao, "pe": botina, "rabo": rabo}


@contextmanager
def vestido():
    """Dentro do with, capivara.draw desenha o tatu (troca as formas e as cores; o esqueleto é o mesmo)."""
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


# ---------------------------------------------------------------- poses (mesmos nomes da capivara)
POSES = {
    "parado": {"lean": -2, "tool": (23, -41.6, 90), "feet": [(-9, 0, 0), (9, 0, 0)], "ear": 0},
    "corre_contato": {"lean": 16, "dy": 1, "head": -8, "tool": (18, -39, 35), "feet": [(-13, -1, 25), (14, 0, -10)],
                      "ear": 16, "rabo": ((-24, -16), (-30, -12))},
    "corre_passagem": {"lean": 13, "dy": -3, "head": -6, "tool": (19, -43, 42), "feet": [(-3, -9, 45), (3, 0, 0)],
                       "ear": 10, "rabo": ((-23, -19), (-30, -17))},
    "pulo": {"air": -24, "sq": 1.08, "lean": 4, "tool": (21, -50, 70), "feet": [(-7, -2, 35), (6, 0, 20)],
             "face": "esforco", "ear": -10, "rabo": ((-21, -7), (-25, 1))},
    "queda": {"air": -34, "lean": -4, "sq": 1.02, "head": 4, "tool": (22, -47, 105),
              "feet": [(-10, -5, -15), (10, -7, 20)], "look": (0.9, 2.1), "ear": 30, "rabo": ((-20, -22), (-25, -31))},
    "pouso": {"sq": 0.76, "dy": 6, "lean": 12, "tool": (25, -36, 88), "feet": [(-13, 0, 0), (14, 0, 0)],
              "face": "esforco", "ear": 22, "rabo": ((-24, -4), (-31, 0)),
              "fx": [("poeira", -15, 0, 1.1), ("poeira", 17, 0, 1.1), ("racha", 2, 0, 0.8)]},
    "rapido": {"lean": 14, "tool": (22, -43, 0), "feet": [(-12, 0, 10), (14, 0, 0)], "face": "esforco",
               "ear": 10, "rabo": ((-24, -12), (-31, -8)), "fx_b": [("linhas", 20, -50, 3, 12)],
               "fx": [("estrela", 66, -43, 8)]},
    "pesado_prep": {"lean": -12, "sq": 1.05, "head": 4, "tool": (-2, -57, -138), "feet": [(-13, 0, 0), (12, 0, 0)],
                    "face": "forca", "ear": -12, "rabo": ((-23, -5), (-31, 0))},
    "pesado_golpe": {"lean": 18, "sq": 0.9, "dy": 3, "head": -10, "tool": (24, -40, 65),
                     "feet": [(-13, 0, 10), (14, 0, 0)], "face": "grito", "ear": 20,
                     "fx_b": [("linhas", 22, -48, 3, 10)],
                     "fx": [("estrela", 46, -3, 13), ("pedras", 48, 0), ("poeira", 46, 0, 1.0), ("racha", 46, 0, 1.0)]},
    "esquiva": {"bola": True, "giro": 35, "fx_b": [("linhas", -30, -34, 4, 16)],
                "fx": [("poeira", -22, 0, 0.8)]},
}
NOMES_POSE = {"rapido": "golpe rápido: estocada", "esquiva": "esquiva: vira bola e rola"}


def bola_svg(pose, col):
    """Esquiva do tatu-bola: enrola no casco (a bola) e rola. Só o capacete, a lanterna, a ponta do focinho, o rabo e a
    sola da galocha aparecem; o casco gira (pose["giro"]). Raio 21, apoiada no chão (0, 0)."""
    r, cy = 21.0, -21.0
    g = pose.get("giro", 0)
    pts = [(r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))) for a in range(0, 360, 20)]
    out = f'<ellipse cx="0" cy="0.6" rx="19" ry="3" fill="{INK}" opacity="0.16"/>'
    out += C.fx_draw(pose.get("fx_b", []))
    out += C.vol(pts, CASCO, CASCO_S, dark=CASCO_D, off=(2.4, -2.6))
    C._n[0] += 1
    cid = f"tbo{C._n[0]}"
    out += f'<clipPath id="{cid}"><path d="{C.smooth(pts)}"/></clipPath><g clip-path="url(#{cid})">'
    out += f'<g transform="rotate({g} 0 {cy})">'
    out += _rosetas(pts, (-24, -46, 24, 4), passo=4.4, r=1.4).replace('opacity="0.75"', 'opacity="0.6"')
    for i in range(-2, 3):                                     # as cintas: faixas que dão a volta na bola
        x = i * 6.2
        d = f"M{x - 2.4:.1f},{cy - r - 2} Q{x + 3.4:.1f},{cy} {x - 2.4:.1f},{cy + r + 2}"
        out += f'<path d="{d}" stroke="{CASCO_D}" stroke-width="1.6" fill="none" opacity="0.85"/>'
    out += "</g>"
    out += (f'<path d="M-8,{cy - 15} Q-15,{cy - 10} -16,{cy - 1}" stroke="#ffffff" stroke-width="1.8" fill="none" '
            f'stroke-linecap="round" opacity="0.5"/></g>')
    # rabo (dobrado junto à cabeça, como o tatu-bola de verdade) e sola da galocha
    out += C.vol([(12, -9), (18.6, -12.6), (20.4, -9.4), (14.6, -5.4)], CASCO_S, CASCO_D, k=0.5, closed_d=C.poly_d)
    out += f'<path d="{C.poly_d([(4, -1.6), (12, -3.6), (13, -1.2), (5, 0.6)])}" fill="{BORR}"/>'
    # o capacete fecha a bola na frente: ponta do focinho e a lanterna aparecem
    out += f'<g transform="translate(13,-26) rotate(58)">'
    hcd = shade(col, -0.3)
    dome = [(-13, -2), (-12, -10), (-6, -15), (2, -16.4), (9.6, -14), (13.4, -8), (13.6, -1), (0, 0)]
    out += C.vol(dome, col, shade(col, -0.16), dark=hcd, off=(2, -2.2))
    out += C.S(C.smooth([(-15, -2.6), (0, -3.4), (16, -2.4), (16.4, 0.6), (0, 0.4), (-15, 0.6)]), hcd,
               (-16, -4, 17, 1), k=0.45)
    out += (f'<g transform="translate(11.6,-8.6) rotate(-8)"><rect x="-4" y="-4" width="8.2" height="8" rx="2" '
            f'fill="{WEB}"/><ellipse cx="4.2" cy="0" rx="2.1" ry="3.4" fill="#ffe27a"/></g>')
    out += f'<path d="M-3,-13.4 Q4,-15.6 10,-11.6" stroke="#ffffff" stroke-width="1.3" fill="none" stroke-linecap="round" opacity="0.55"/>'
    out += "</g>"
    out += (C.S(ellipse_d(19.4, -16.4, 2.4, 2.0), NARIZ, (16.6, -18.8, 22.2, -14), k=0.4)
            + C.vol([(10.6, -17.4), (17.6, -19.6), (19.8, -15), (12.6, -13.2)], FUR, FUR_S, k=0.5, closed_d=C.poly_d))
    out += C.S(ellipse_d(20.4, -17.2, 2.4, 2.0), NARIZ, (17.6, -19.6, 23.2, -14.8), k=0.4)
    out += (f'<ellipse cx="12.6" cy="-20.6" rx="2.6" ry="2.9" fill="#ffffff"/>'        # o olho espiando
            f'<ellipse cx="13.4" cy="-20.4" rx="1.4" ry="1.7" fill="{INK}"/>')
    out += C.fx_draw(pose.get("fx", []))
    return out


def draw(pose, col, expr=None):
    if pose.get("bola"):
        return bola_svg(pose, col)
    with vestido():
        return C.draw(pose, col, expr)


def cabeca(col, expr, x, y, k):
    with vestido():
        h = C.head_svg(col, expr)
    return f'<g transform="translate({x},{y}) scale({k})" filter="url(#adesivo)">{h}</g>'


def boneco(pose, col, x, y, k, expr=None):
    return f'<g transform="translate({x},{y}) scale({k})" filter="url(#adesivo)">{draw(pose, col, expr)}</g>'


def capi(pose, col, x, y, k):
    V.usa("C")
    out = f'<g transform="translate({x},{y}) scale({k})" filter="url(#adesivo)">{C.draw(pose, col)}</g>'
    V.usa("atual")
    return out


def ari(pose, col, x, y, k):
    import ariranha as AR
    return AR.boneco(pose, col, x, y, k)


OPCOES = [("demolidor", "A · DEMOLIDOR", True, [
              "O dono da britadeira: o mais pesado",
              "  da obra.",
              "• Capacete com aba, ABAFADOR de",
              "  ouvido e óculos de proteção na aba.",
              "• Colete refletivo com bolso, lápis de",
              "  carpinteiro e crachá; alça sobre o casco.",
              "• Cinto de couro com bolsa: talhadeira",
              "  e martelinho. Adesivo de segurança.",
              "• Joelheira com fivela; botina de bico",
              "  de aço, com cadarço."]),
          ("tuneleiro", "B · TUNELEIRO", False, [
              "Tatu cava: abre o túnel da obra.",
              "• Capacete de mineiro com a",
              "  lanterna grande.",
              "• Macacão (zíper, bolso, costuras),",
              "  joelho reforçado, máscara de pó.",
              "• Bateria da lanterna no cinto, com o",
              "  cabo subindo pelo casco até o capacete.",
              "• Galocha preta com faixa refletiva."]),
          ("asfalteiro", "C · ASFALTEIRO", False, [
              "Enrola e rola como o rolo do asfalto.",
              "• Capacete com o PANO DE NUCA na",
              "  cor do jogador (balança atrás).",
              "• Suspensório refletivo em X (presilhas",
              "  de metal), squeeze de água nas costas",
              "  e toalhinha de suor no cinto.",
              "• Calça de brim com faixa e joelho",
              "  reforçado; botina, tudo com piche."])]


def roupas():
    """Prancha das 3 roupas da OBRA do tatu-bola (proposta): python3 tatu.py roupas."""
    from papel import rough
    from svg import doc
    import piloto as P
    W, H = 1920, 1830
    salvo = ROUPA[0]
    lb, card, tb = C.label, C.card, C.text_block
    az = "#2a4a58"
    chao = lambda x0, x1, y, w=5: f'<path d="M{x0},{y} H{x1}" stroke="#7fb8c4" stroke-width="{w}" stroke-linecap="round"/>'  # noqa: E731
    b = [f'<rect width="{W}" height="{H}" fill="#a9e4ec"/>',
         lb(W / 2, 62, "TATU-BOLA — 3 roupas DA OBRA (a escolher)", 44),
         lb(W / 2, 100, "O PESADO do elenco: redondo e baixo, casco de verdade nas costas, britadeira nas 2 mãos.", 22,
            az, weight=500),
         lb(W / 2, 128, "Igual para todos: proteção de cabeça, luva e bota de obra, faixa refletiva e a cor do jogador grande.",
            22, az, weight=500)]
    b.append(card(30, 150, 360, 1440))
    b.append(lb(210, 192, "JÁ APROVADOS", 28, az))
    b.append(lb(210, 222, "capivara · ariranha", 20, az, weight=500))
    b.append(chao(50, 370, 640))
    b.append(capi(C.POSES["parado"], C.PLAYER[0], 105, 640, 2.5))
    import ariranha as AR
    b.append(ari(AR.POSES["parado"], C.PLAYER[2], 285, 640, 2.5))
    b.append(chao(50, 370, 880))
    b.append(capi(C.POSES["corre_contato"], C.PLAYER[0], 110, 880, 1.7))
    b.append(ari(AR.POSES["corre_contato"], C.PLAYER[2], 290, 880, 1.7))
    b.append(lb(210, 912, "correndo", 20, az, weight=500))
    b.append(lb(210, 1000, "O QUE FAZ LER \"TATU\"", 22, az))
    b.append(tb(56, 1040, ["• o casco de verdade: escudo", "  do ombro, 3 cintas, escudo", "  do quadril, borda serrilhada",
                           "• o escudinho na testa", "• o focinho comprido e fino", "• o rabo curto com anéis",
                           "• redondo e baixo (o pesado)"], 19))
    for i, (r, nome, rec, notas) in enumerate(OPCOES):
        x0 = 410 + i * 500
        cx = x0 + 240
        ROUPA[0] = r
        b.append(card(x0, 150, 480, 1440))
        b.append(lb(cx, 192, nome, 27, "#1d6b52" if rec else az))
        if rec:
            b.append(lb(cx, 222, "★ recomendo", 20, "#1d6b52"))
        b.append(chao(x0 + 30, x0 + 450, 640))
        b.append(boneco(POSES["parado"], C.PLAYER[0], cx - 45, 640, 3.9))
        b.append(chao(x0 + 30, x0 + 450, 880))
        b.append(boneco(POSES["corre_contato"], C.PLAYER[0], x0 + 120, 880, 2.1))
        b.append(boneco(POSES["pesado_golpe"], C.PLAYER[0], x0 + 290, 880, 2.1))
        b.append(lb(cx, 912, "corre · pesado", 20, az, weight=500))
        b.append(chao(x0 + 30, x0 + 450, 1070))
        for j in range(4):
            b.append(boneco(POSES["parado"], C.PLAYER[j], x0 + 62 + j * 106, 1070, 1.35))
        b.append(lb(cx, 1100, "4 jogadores", 20, az, weight=500))
        b.append(f'<rect x="{x0 + 30}" y="1235" width="420" height="34" fill="#d9c7a6"/>')
        b.append(C.crate(x0 + 40, 1235))
        b.append(capi(C.POSES["parado"], C.PLAYER[0], x0 + 170, 1235, 1.0))
        b.append(ari(AR.POSES["parado"], C.PLAYER[2], x0 + 245, 1235, 1.0))
        b.append(boneco(POSES["parado"], C.PLAYER[1], x0 + 320, 1235, 1.0))
        b.append(boneco(POSES["corre_contato"], C.PLAYER[3], x0 + 400, 1235, 1.0))
        b.append(lb(cx, 1295, "tamanho de jogo (1×): capivara, ariranha, tatu", 18, az, weight=500))
        b.append(tb(x0 + 26, 1335, [n for n in notas if n], 18))
    ROUPA[0] = salvo
    b.append(card(30, 1610, 1860, 200))
    b.append(lb(60, 1652, "RECOMENDO A · DEMOLIDOR", 24, "#1d6b52", "start"))
    b.append(tb(60, 1688, [
        "• É o dono da britadeira, que é a arma dele: o abafador de ouvido e os óculos na aba dizem \"britadeira\" mesmo de longe.",
        "  O casco fica todo à mostra (é a marca do tatu); a cor do jogador vai no capacete, no colete e nas manoplas da britadeira.",
        "• Nas 3: casco ocre de verdade (nunca na cor do jogador), escudinho na testa, rabo curto com anéis e a britadeira em T.",
        "• Dá para misturar: por exemplo, o capacete de A com o suspensório de C."], 19))
    defs = rough(seed=8, scale=0.7, freq=0.08) + V.filtros(C.PLAYER) + (
        f'<style>@font-face{{font-family:"Fredoka";src:url(data:font/woff2;base64,{P.FONTE}) format("woff2");}}</style>')
    return doc(W, H, f'<g filter="url(#rough)">{"".join(b)}</g>', defs), W, H


def corpo():
    """Prancha do CORPO refeito, antes × depois (python3 tatu.py corpo). O "antes" é a imagem guardada da v1
    (art/out/personagens/tatu_v1_ref.png, parado, 4,4×, origem em (230, 520))."""
    import base64
    from papel import rough
    from svg import doc
    import piloto as P
    import ariranha as AR
    W, H = 1920, 1550
    lb, card, tb = C.label, C.card, C.text_block
    az, vm, vd = "#2a4a58", "#c8423a", "#1d6b52"
    salvo = ROUPA[0]
    ROUPA[0] = "demolidor"
    chao = lambda x0, x1, y, w=5: f'<path d="M{x0},{y} H{x1}" stroke="#7fb8c4" stroke-width="{w}" stroke-linecap="round"/>'  # noqa: E731

    def bola(x, y, n, cor):
        return (f'<circle cx="{x:.0f}" cy="{y:.0f}" r="17" fill="{cor}" stroke="#ffffff" stroke-width="3"/>'
                + lb(x, y + 8, str(n), 22, "#ffffff"))

    b = [f'<rect width="{W}" height="{H}" fill="#a9e4ec"/>',
         lb(W / 2, 62, "TATU-BOLA — o CORPO refeito (antes × depois)", 44),
         lb(W / 2, 100, "Só a composição do corpo mudou. Mesma roupa (A, só para comparar), mesmas cores, mesma hitbox 48×72.",
            22, az, weight=500),
         lb(W / 2, 128, "A roupa e o colete ficam para depois de o corpo estar aprovado.", 22, az, weight=500)]
    # ANTES
    b.append(card(30, 150, 600, 820))
    b.append(lb(330, 192, "ANTES", 30, vm))
    b.append(chao(60, 600, 740))
    png = os.path.join(C.OUT, "tatu_v1_ref.png")
    if os.path.exists(png):
        b64 = base64.b64encode(open(png, "rb").read()).decode()
        b.append(f'<image x="70" y="220" width="520" height="560" href="data:image/png;base64,{b64}"/>')
    gx, gy, k = 300, 740, 4.4
    for n, (mx, my) in enumerate(((-30, -52), (-2, -60), (20, -44), (4, -12), (-30, -8)), 1):
        b.append(bola(gx + mx * k, gy + my * k, n, vm))
    b.append(tb(56, 790, ["1 · O casco era uma peça MAIOR que o corpo, colada nas costas:",
                          "     lia como mochila (ou tartaruga).",
                          "2 · Cabeça pequena e afundada no casco.",
                          "3 · Mãos na altura da boca; britadeira grudada na barriga.",
                          "4 · Parte de baixo embolada: coxa escondida, joelheira",
                          "     preta enorme e a ponta da britadeira no meio.",
                          "5 · Rabo saindo do casco como um espinho."], 18))
    # DEPOIS
    b.append(card(650, 150, 600, 820))
    b.append(lb(950, 192, "DEPOIS (proposta)", 30, vd))
    b.append(chao(680, 1220, 740))
    gx, gy = 920, 740
    b.append(boneco(POSES["parado"], C.PLAYER[0], gx, gy, k))
    for n, (mx, my) in enumerate(((-30, -40), (-2, -64), (24, -38), (4, -13), (-29, -5)), 1):
        b.append(bola(gx + mx * k, gy + my * k, n, vd))
    b.append(tb(676, 790, ["1 · O casco É o corpo: uma cúpula só, um contorno só;",
                           "     a barriga clara aparece na frente.",
                           "2 · Cabeça 13% maior, na frente da cúpula (como os outros).",
                           "3 · Braços mais compridos: mãos no peito e a britadeira à",
                           "     frente, com ar entre ela e a barriga (5 px mais curta).",
                           "4 · Pernas um pouco mais altas; joelheira menor e cinza.",
                           "5 · Rabo curto, saindo de baixo da cúpula."], 18))
    # LADO A LADO
    b.append(card(1270, 150, 620, 820))
    b.append(lb(1580, 192, "COM OS OUTROS", 30, az))
    b.append(lb(1580, 222, "mesma escala · e só a silhueta", 20, az, weight=500))
    b.append(chao(1290, 1870, 500))
    b.append(capi(C.POSES["parado"], C.PLAYER[0], 1345, 500, 2.5))
    b.append(ari(AR.POSES["parado"], C.PLAYER[2], 1535, 500, 2.5))
    b.append(boneco(POSES["parado"], C.PLAYER[1], 1725, 500, 2.5))
    sil = '<g filter="url(#silh)">{}</g>'
    b.append(chao(1290, 1870, 800))
    b.append(sil.format(capi(C.POSES["parado"], C.PLAYER[0], 1345, 800, 2.5)))
    b.append(sil.format(ari(AR.POSES["parado"], C.PLAYER[2], 1535, 800, 2.5)))
    b.append(sil.format(boneco(POSES["parado"], C.PLAYER[1], 1725, 800, 2.5)))
    b.append(tb(1296, 850, ["pera · comprida e fina · cúpula: cada um com", "a sua silhueta, a mesma família."], 18))
    # MOVIMENTO E TAMANHO DE JOGO
    b.append(card(30, 990, 1860, 530))
    b.append(lb(60, 1032, "O CORPO NOVO EM MOVIMENTO E NO TAMANHO DO JOGO", 24, az, "start"))
    b.append(chao(60, 700, 1330))
    b.append(boneco(POSES["corre_contato"], C.PLAYER[0], 200, 1330, 2.8))
    b.append(boneco(POSES["pesado_golpe"], C.PLAYER[0], 480, 1330, 2.8))
    b.append(lb(380, 1370, "corre · pesado", 20, az, weight=500))
    b.append(chao(740, 1240, 1330))
    for j in range(4):
        b.append(boneco(POSES["parado"], C.PLAYER[j], 800 + j * 120, 1330, 1.6))
    b.append(lb(990, 1370, "4 jogadores", 20, az, weight=500))
    b.append(f'<rect x="1290" y="1290" width="570" height="34" fill="#d9c7a6"/>')
    b.append(C.crate(1310, 1290))
    b.append(capi(C.POSES["parado"], C.PLAYER[0], 1450, 1290, 1.0))
    b.append(ari(AR.POSES["parado"], C.PLAYER[2], 1540, 1290, 1.0))
    b.append(boneco(POSES["parado"], C.PLAYER[1], 1630, 1290, 1.0))
    b.append(boneco(POSES["corre_contato"], C.PLAYER[3], 1730, 1290, 1.0))
    b.append(lb(1575, 1370, "tamanho de jogo (1×)", 20, az, weight=500))
    b.append(tb(60, 1430, ["• Continua: mesmo esqueleto, mesmos botões, hitbox 48×72, casco ocre (nunca na cor do jogador), escudinho, britadeira em T.",
                           "• Por enquanto só 3 poses (parado, corre, pesado). As outras 7 entram na prancha de design, depois de o corpo ser aprovado."], 19))
    ROUPA[0] = salvo
    defs = rough(seed=8, scale=0.7, freq=0.08) + V.filtros(C.PLAYER) + (
        '<filter id="silh"><feColorMatrix type="matrix" values="0 0 0 0 0.17 0 0 0 0 0.2 0 0 0 0 0.25 0 0 0 1 0"/></filter>'
        f'<style>@font-face{{font-family:"Fredoka";src:url(data:font/woff2;base64,{P.FONTE}) format("woff2");}}</style>')
    return doc(W, H, f'<g filter="url(#rough)">{"".join(b)}</g>', defs), W, H


def prancha():
    """Prancha de design do tatu-bola tuneleiro (roupa escolhida): python3 tatu.py prancha → tatu_prancha.png."""
    from papel import rough
    from svg import doc
    import piloto as P
    import ariranha as AR
    W, H = 1920, 2085
    lb, card, tb = C.label, C.card, C.text_block
    az = "#2a4a58"
    hb = lambda x, y, k: (f'<rect x="{x - 24 * k:.1f}" y="{y - 72 * k:.1f}" width="{48 * k:.1f}" height="{72 * k:.1f}" '  # noqa: E731
                          f'fill="none" stroke="{INK}" stroke-width="2" stroke-dasharray="6 5"/>')
    b = [f'<rect width="{W}" height="{H}" fill="#a9e4ec"/>',
         lb(W / 2, 62, "TATU-BOLA — tuneleiro (estilo C \"adesivo\")", 44),
         lb(W / 2, 100, "O PESADO do elenco: cúpula de casco, britadeira nas 2 mãos. Mesmo esqueleto, mesmos botões e "
            "mesma hitbox 48×72 da capivara.", 22, az, weight=500)]
    # A. herói
    b.append(card(30, 130, 700, 620))
    b.append(lb(320, 172, "PARADO (britadeira no chão)", 26, az))
    gx, gy, k = 350, 700, 5.0
    b.append(f'<path d="M60,{gy} H700" stroke="#7fb8c4" stroke-width="6" stroke-linecap="round"/>')
    b.append(boneco(POSES["parado"], C.PLAYER[0], gx, gy, k))
    top = gy - 97 * k
    b.append(f'<path d="M660,{gy} V{top}" stroke="{INK}" stroke-width="3"/><path d="M648,{gy} h24 M648,{top} h24" '
             f'stroke="{INK}" stroke-width="3"/>')
    b.append(lb(652, top - 10, "≈ 97 px", 22, INK, "middle"))
    b.append(lb(652, top - 36, "sem capacete 84", 16, az, "middle", 500))
    # B. rostos
    b.append(card(750, 130, 1140, 620))
    b.append(lb(1320, 172, "ROSTOS (mesmo olhão da capivara; trocam com a ação)", 26, az))
    exprs = [("normal", "normal"), ("piscar", "piscar"), ("esforco", "esforço"), ("susto", "susto"),
             ("vitoria", "vitória"), ("apanha", "apanhou"), ("tonto", "tonto"), ("eliminado", "eliminado")]
    for i, (e, nm) in enumerate(exprs):
        x, y = 855 + (i % 4) * 270, 350 + (i // 4) * 265
        b.append(cabeca(C.PLAYER[0], e, x, y, 3.4))
        b.append(lb(x + 40, y + 88, nm, 24))
    # C. poses
    b.append(card(30, 770, 1860, 745))
    b.append(lb(W / 2, 812, "POSES-CHAVE (base das animações)", 26, az))
    for i, (key, nm) in enumerate(C.POSE_NAMES):
        cx, gy = 165 + (i % 5) * 375, 1150 + (i // 5) * 310
        b.append(f'<path d="M{cx - 125},{gy} H{cx + 175}" stroke="#7fb8c4" stroke-width="5" stroke-linecap="round"/>')
        b.append(boneco(POSES[key], C.PLAYER[0], cx, gy, 2.6))
        b.append(lb(cx + 25, gy + 36, NOMES_POSE.get(key, nm), 23))
    # D. 4 jogadores · lado a lado · tamanho de jogo
    b.append(card(30, 1535, 640, 310))
    b.append(lb(350, 1577, "4 JOGADORES (capacete, macacão e manoplas)", 24, az))
    for i in range(4):
        cx = 105 + i * 152
        b.append(f'<path d="M{cx - 70},1805 H{cx + 80}" stroke="#7fb8c4" stroke-width="5" stroke-linecap="round"/>')
        b.append(boneco(POSES["parado"], C.PLAYER[i], cx, 1805, 1.85))
    b.append(card(690, 1535, 520, 310))
    b.append(lb(950, 1577, "LADO A LADO (1,6×) · tracejado = hitbox", 24, az))
    b.append('<path d="M710,1805 H1190" stroke="#7fb8c4" stroke-width="5" stroke-linecap="round"/>')
    for x, d, nm in ((790, "capi", "capivara"), (950, "ari", "ariranha"), (1110, "tatu", "tatu")):
        if d == "capi":
            b.append(capi(C.POSES["parado"], C.PLAYER[0], x, 1805, 1.6))
        elif d == "ari":
            b.append(ari(AR.POSES["parado"], C.PLAYER[2], x, 1805, 1.6))
        else:
            b.append(boneco(POSES["parado"], C.PLAYER[1], x, 1805, 1.6))
        b.append(hb(x, 1805, 1.6))
        b.append(lb(x, 1835, nm, 20, az))
    b.append(card(1230, 1535, 660, 310))
    b.append(lb(1560, 1577, "TAMANHO DE JOGO (1×): caixote 64 px", 24, az))
    b.append('<rect x="1250" y="1755" width="620" height="60" fill="#d9c7a6"/>')
    b.append(C.crate(1270, 1755))
    b.append(capi(C.POSES["parado"], C.PLAYER[0], 1395, 1755, 1.0))
    b.append(ari(AR.POSES["parado"], C.PLAYER[2], 1465, 1755, 1.0))
    b.append(boneco(POSES["parado"], C.PLAYER[1], 1545, 1755, 1.0))
    b.append(hb(1545, 1755, 1.0))
    b.append(boneco(POSES["corre_contato"], C.PLAYER[3], 1640, 1755, 1.0))
    b.append(boneco(POSES["pesado_golpe"], C.PLAYER[1], 1735, 1755, 1.0))
    b.append(boneco(POSES["esquiva"], C.PLAYER[2], 1830, 1755, 1.0))
    # E. notas
    b.append(card(30, 1865, 1860, 200))
    b.append(lb(60, 1907, "TUNELEIRO (roupa escolhida)", 24, "#1d6b52", "start"))
    b.append(tb(60, 1941, [
        "• Cúpula de casco (escudos, 3 cintas, borda serrilhada), escudinho na testa, rabo curto: lê \"tatu\" de longe.",
        "• Capacete de mineiro com lanterna; a bateria fica no cinto e o cabo sobe pelo casco. Macacão, máscara de pó, galocha.",
        "• Britadeira em T (manoplas na cor): golpes lentos e fortes; a estocada é o golpe rápido, de longe.",
        "• Esquiva própria: enrola no casco, vira bola e rola (como o tatu-bola de verdade)."], 19))
    b.append(lb(1250, 1907, "AINDA EM ABERTO", 24, az, "start"))
    b.append(tb(1250, 1941, [
        "1. Esquiva \"vira bola e rola\": aprova?",
        "2. Colete da ariranha igual ao da capivara:",
        "    trocar a faixa para o arnês dela?",
        "3. Nome: a decidir."], 19))
    defs = rough(seed=8, scale=0.7, freq=0.08) + V.filtros(C.PLAYER) + (
        f'<style>@font-face{{font-family:"Fredoka";src:url(data:font/woff2;base64,{P.FONTE}) format("woff2");}}</style>')
    return doc(W, H, f'<g filter="url(#rough)">{"".join(b)}</g>', defs), W, H


def teste():
    """Prancha rápida para conferir o desenho: as 3 roupas paradas, grandes (python3 tatu.py teste)."""
    from papel import rough
    from svg import doc
    import piloto as P
    W, H = 1500, 620
    salvo = ROUPA[0]
    b = [f'<rect width="{W}" height="{H}" fill="#a9e4ec"/>']
    for i, (r, *_x) in enumerate(OPCOES):
        ROUPA[0] = r
        b.append(boneco(POSES["parado"], C.PLAYER[0], 180 + i * 300, 560, 5.0))
    ROUPA[0] = salvo
    b.append(boneco(POSES["corre_contato"], C.PLAYER[1], 1080, 560, 3.2))
    b.append(boneco(POSES["pesado_golpe"], C.PLAYER[2], 1320, 560, 3.2))
    defs = rough(seed=8, scale=0.7, freq=0.08) + V.filtros(C.PLAYER) + (
        f'<style>@font-face{{font-family:"Fredoka";src:url(data:font/woff2;base64,{P.FONTE}) format("woff2");}}</style>')
    return doc(W, H, f'<g filter="url(#rough)">{"".join(b)}</g>', defs), W, H


if __name__ == "__main__":
    from svg import queue, render_all
    if "prancha" in sys.argv[1:]:
        svg, W, H = prancha()
        queue(svg, f"{C.SRC}/tatu_prancha.svg", f"{C.OUT}/tatu_prancha.png", W, H, 1)
    elif "corpo" in sys.argv[1:]:
        svg, W, H = corpo()
        queue(svg, f"{C.SRC}/tatu_corpo.svg", f"{C.OUT}/tatu_corpo.png", W, H, 1)
    elif "teste" in sys.argv[1:]:
        svg, W, H = teste()
        t = os.environ.get("TATU_TESTE", "/tmp/tatu_teste")
        queue(svg, t + ".svg", t + ".png", W, H, 1)
    else:
        svg, W, H = roupas()
        queue(svg, f"{C.SRC}/tatu_roupas.svg", f"{C.OUT}/tatu_roupas.png", W, H, 1)
    print("prancha:", render_all())
