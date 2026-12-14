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
TORSO = [(-13, 3.5), (-18.5, -5), (-20.4, -16), (-18.6, -27), (-12, -35), (-2, -38.6), (8, -36.6), (14.2, -29.4),
         (17, -18), (16.6, -7), (11.6, 1.4), (1, 4.4)]
# casco: cobre as costas e o lado do corpo, um pouco maior que o tronco (tem espessura); a borda da frente desce da
# nuca até o quadril, por trás do braço
SHELL = [(9.4, -37.4), (1, -41.6), (-9.6, -40), (-18.6, -33.4), (-22.6, -21.6), (-22.4, -9), (-18, 1.6), (-11, 5.6),
         (-5.4, 4.4), (-2.6, -4), (0.6, -14.6), (3.8, -24.6), (7.2, -31.6)]
SH_TOP, SH_BOT = -24.0, -10.6          # entre os 2 escudos: as 3 cintas que dobram (o tatu-bola tem 3)
_H = [(-13, 0), (-12.4, -7.6), (-7, -13.2), (2, -14.8), (10.6, -12.8), (17.6, -9), (24, -4.6), (28.6, -1.2),
      (29.6, 2.0), (27.6, 4.6), (21, 6.6), (12.6, 9.2), (3.4, 11.4), (-5, 10.6), (-11, 6.6)]
HEAD = [(x * 1.06, y * 1.06) for x, y in _H]      # cabeça em cone: nuca redonda, focinho comprido e fino
RIG = {
    "hip_h": 17,
    "sh_f": (6, -27), "sh_b": (-4, -28),
    "hp_f": (5, -2), "hp_b": (-8, -2),
    "arm": (10.0, 9.4, 7.8, 6.2),
    "leg": (9.0, 8.6, 10.8, 8.8),
    "neck": (8, -33),
    "head_c": (9, -9),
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
    """O casco: escudo do ombro (rosetas) · 3 cintas (fileira de plaquinhas) · escudo do quadril · borda serrilhada."""
    sh = m(SHELL)
    out = C.vol(sh, CASCO, CASCO_S, dark=CASCO_D, off=(2.2, -2.4))
    out += _rosetas(sh, (-24, -44, 12, SH_TOP - 0.5))
    out += _rosetas(sh, (-24, SH_BOT + 1.5, 12, 8), passo=4.2, r=1.4)
    C._n[0] += 1
    cid = f"tc{C._n[0]}"
    out += f'<clipPath id="{cid}"><path d="{C.smooth(sh)}"/></clipPath><g clip-path="url(#{cid})">'
    h = (SH_BOT - SH_TOP) / 3
    for i in range(4):                                         # juntas das cintas (curvas, como o casco é redondo)
        y = SH_TOP + i * h
        d = C._linha(m(C._qpts((-26, y - 2.6), (-10, y + 1.6), (12, y - 0.8))))
        out += f'<path d="{d}" stroke="{CASCO_D}" stroke-width="1.5" fill="none" opacity="0.85"/>'
        if i < 3:
            for x in range(-22, 10, 4):                         # plaquinhas de cada cinta
                yy = y + h * 0.5 + 0.8 * math.cos((x + 10) / 14)
                p0, p1 = m([(x, yy - h * 0.32)])[0], m([(x, yy + h * 0.32)])[0]
                out += (f'<path d="M{p0[0]:.2f},{p0[1]:.2f} L{p1[0]:.2f},{p1[1]:.2f}" stroke="{CASCO_S}" '
                        f'stroke-width="1.1" stroke-linecap="round"/>')
    out += "</g>"
    borda = m(SHELL[8:] + [SHELL[0]])                           # borda da frente: serrilhado escuro
    for i in range(len(borda) - 1):
        a, b = borda[i], borda[i + 1]
        for t in (0.25, 0.75):
            p = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
            out += f'<circle cx="{p[0]:.2f}" cy="{p[1]:.2f}" r="1.0" fill="{CASCO_D}" opacity="0.7"/>'
    out += f'<path d="{C._linha(m(C._qpts((-6, -39.6), (-16, -35), (-20.4, -24))))}" stroke="#ffffff" stroke-width="1.4" fill="none" stroke-linecap="round" opacity="0.45"/>'
    return out


def torso_svg(col, B=None):
    """Tronco redondo: barriga clara na frente, casco nas costas; a roupa da profissão por cima."""
    m = (lambda pts: [B(q) for q in pts]) if B else (lambda pts: pts)
    torso = m(TORSO)
    C._n[0] += 1
    cid = f"tt{C._n[0]}"
    tras = ROUPAS[ROUPA[0]].get("tras")
    out = (tras(col, m) if tras else "") + C.vol(torso, FUR, FUR_S, dark=FUR_D, off=(2.2, -2.0))
    out += f'<clipPath id="{cid}"><path d="{C.smooth(torso)}"/></clipPath><g clip-path="url(#{cid})">'
    bar = m([(2, -33), (9.6, -33.4), (15, -26), (16.4, -15), (14.4, -4), (8, 2.6), (2, 3), (1.6, -12)])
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
    out = C.vol(HEAD, FUR, FUR_S, dark=FUR_D, off=(2.4, -2.2))
    C._n[0] += 1
    cid = f"th{C._n[0]}"
    out += (f'<clipPath id="{cid}"><path d="{C.smooth(HEAD)}"/></clipPath><g clip-path="url(#{cid})">'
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
    out += f'<clipPath id="{cid}o"><path d="{C.smooth([(x, y - 1.5) for x, y in HEAD])}"/></clipPath>'
    out += f'<g clip-path="url(#{cid}o)">{olho(expr, look)}</g>'
    out += "" if roupa.get("sem_orelha") else orelha(ear)      # orelha curta e em pé, aparece por baixo da aba
    out += roupa["cabeca"](col, helmet_dy, expr, ear)
    if expr in ("segura", "preso", "negado"):
        out += (f'<path d="M-11,-1 q-3.2,4.6 0,6.2 q3.2,-1.6 0,-6.2 Z" fill="#bfe9ff"/>'
                f'<ellipse cx="-11.7" cy="3.2" rx="0.7" ry="1.1" fill="#ffffff"/>')
    return out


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
    bucha = [(24.6, -4.8), (30.4, -4.4), (30.4, 4.4), (24.6, 4.8)]
    out += C.vol(bucha, ACO, ACO_D, k=0.4, off=(0, 1.2), closed_d=C.poly_d)
    ponta = [(30.4, -2.5), (41.6, -2.1), (46.6, 0), (41.6, 2.1), (30.4, 2.5)]
    out += C.vol(ponta, ACO_L, ACO, k=0.4, off=(0, 0.9), closed_d=C.poly_d)
    out += f'<path d="M31,-1 H41" stroke="#ffffff" stroke-width="0.8" stroke-linecap="round" opacity="0.6"/>'
    return out


def mao(p, back=False, ang=0.0):
    return V.luva(p, back, ang)


def rabo(pose, T, col):
    """Rabo curto e blindado (anéis), saindo baixo por trás do casco."""
    base = T((-15, -2))
    lean = pose.get("lean", 0)
    if pose.get("rabo"):
        mid, tip = (tuple(q) for q in pose["rabo"])
    else:
        mid = C.add(base, C.rot((-6, 3.4), lean * 0.4))
        tip = C.add(base, C.rot((-12, 6.6), lean * 0.3))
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


# ---------------------------------------------------------------- ROUPAS DA OBRA (proposta de 2026-12-14)
WEB, WEB_L = "#34303a", "#57505e"
BOTINA, BOTINA_B, BOTINA_S = "#c48a45", "#a7733a", "#5a4038"
BORR, BORR_B, BORR_S = "#3a3a40", "#2e2e33", "#1d1d21"          # galocha preta (túnel)
FELTRO = "#2d2b31"


def _bota(p, ang, back, cor, cor_b, sola, alta=False, biqueira=False):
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
    return out


def botina_aco(p, ang, back=False):
    return _bota(p, ang, back, BOTINA, BOTINA_B, BOTINA_S, biqueira=True)


def botina(p, ang, back=False):
    return _bota(p, ang, back, BOTINA, BOTINA_B, BOTINA_S)


def galocha_preta(p, ang, back=False):
    return _bota(p, ang, back, BORR, BORR_B, BORR_S, alta=True)


def joelheira(hp, knee, end, col, side):
    """Joelheira de borracha (quem trabalha de britadeira se ajoelha)."""
    w = RIG["leg"][2]
    c = FELTRO if side == "f" else shade(FELTRO, -0.2)
    u = _dir(hp, knee)
    p = _lerp(hp, knee, 0.86)
    return (f'<ellipse cx="{p[0]:.2f}" cy="{p[1]:.2f}" rx="{w * 0.62:.2f}" ry="{w * 0.5:.2f}" fill="{c}" '
            f'transform="rotate({math.degrees(math.atan2(u[1], u[0])):.1f} {p[0]:.2f} {p[1]:.2f})"/>'
            + _faixa(_lerp(hp, knee, 0.55), u, w + 0.6, c, 1.4))


def _calca(hp, knee, end, col, side, faixa_t, ate=1.0):
    a, b, w0, w1 = RIG["leg"]
    c = col if side == "f" else shade(col, -0.16)
    fim = _lerp(knee, end, ate)
    pts = C.tube_pts(hp, knee, fim, w0 + 1.4, w1 + 1.4)
    out = C.vol(pts, c, shade(c, -0.2), k=0.55, off=(1.1, -1.0), closed_d=C.poly_d)
    if faixa_t is not None:
        t, seg = faixa_t
        p0, p1 = (hp, knee) if seg == "coxa" else (knee, fim)
        out += _faixa(_lerp(p0, p1, t), _dir(p0, p1), w0 + 1.2, C.STRIPE if side == "f" else shade(C.STRIPE, -0.15), 2.4)
    return out


def calca_macacao(hp, knee, end, col, side):
    """Perna do macacão (faixa refletiva na canela)."""
    return _calca(hp, knee, end, col, side, (0.4, "canela"))


def calca_faixa(hp, knee, end, col, side):
    """Calça de brim (faixa refletiva na coxa), cinza-azulada: a cor do jogador fica no capacete e no suspensório."""
    return _calca(hp, knee, end, "#5d6a7a", side, (0.5, "coxa"), ate=0.85)


# --- cabeças
def _capacete(col, hdy, aba=True, rot=-4):
    hcd = shade(col, -0.3)
    out = f'<g transform="translate(-1,{hdy:.2f}) rotate({rot} 0 -12)">'
    dome = [(-14.6, -10.4), (-13.8, -18.6), (-7.6, -25), (1.6, -27.2), (10.4, -24.6), (15.2, -18.4), (15.6, -11.6),
            (0, -11.4)]
    out += C.cast([(-16, -10.6), (8, -11.4), (24, -10.2), (24, -8.6), (8, -9), (-16, -8.6)], HEAD, off=(0, 0.6), op=0.18)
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
    alca = C._linha(m(C._qpts((4, -34), (-3, -41.6), (-12, -37))))
    out += f'<path d="{alca}" stroke="{shade(col, -0.12)}" stroke-width="4" fill="none" stroke-linecap="round"/>'
    out += f'<path d="{alca}" stroke="{C.STRIPE}" stroke-width="1.2" fill="none" stroke-linecap="round" opacity="0.8"/>'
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
    cint = C._linha(m(C._qpts((-23, -7.4), (-6, -4.6), (17, -6.2))))
    out += f'<path d="{cint}" stroke="{C.STRIPE}" stroke-width="2.4" fill="none"/>'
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
    return out


ROUPAS = {
    "demolidor": {"cabeca": capacete_abafador, "corpo": colete_refletivo, "sem_orelha": True,
                  "estilo": {"pe": botina_aco, "perna": joelheira}},
    "tuneleiro": {"cabeca": capacete_mineiro, "corpo": macacao_mascara,
                  "estilo": {"pe": galocha_preta, "perna": calca_macacao}},
    "asfalteiro": {"cabeca": capacete_nuca, "corpo": suspensorio_x, "sem_orelha": True,
                   "estilo": {"pe": botina, "perna": calca_faixa}},
}
ROUPA = ["demolidor"]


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
    "parado": {"lean": -2, "tool": (19, -45, 90), "feet": [(-9, 0, 0), (8, 0, 0)], "ear": 0},
    "corre_contato": {"lean": 16, "dy": 1, "head": -8, "tool": (18, -39, 35), "feet": [(-13, -1, 25), (14, 0, -10)],
                      "ear": 16, "rabo": ((-24, -16), (-30, -12))},
    "pesado_golpe": {"lean": 18, "sq": 0.9, "dy": 3, "head": -10, "tool": (24, -40, 65),
                     "feet": [(-13, 0, 10), (14, 0, 0)], "face": "grito", "ear": 20,
                     "fx_b": [("linhas", 22, -48, 3, 10)],
                     "fx": [("estrela", 46, -3, 13), ("pedras", 48, 0), ("poeira", 46, 0, 1.0), ("racha", 46, 0, 1.0)]},
}


def draw(pose, col, expr=None):
    with vestido():
        return C.draw(pose, col, expr)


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
              "• Colete refletivo pela frente; a alça",
              "  passa por cima do casco.",
              "• Joelheira e botina de bico de aço."]),
          ("tuneleiro", "B · TUNELEIRO", False, [
              "Tatu cava: abre o túnel da obra.",
              "• Capacete de mineiro com a",
              "  lanterna grande.",
              "• Macacão pela frente (zíper, bolso)",
              "  e cinto refletivo; a orelha curta",
              "  aparece por baixo da aba.",
              "• Galocha preta de túnel."]),
          ("asfalteiro", "C · ASFALTEIRO", False, [
              "Enrola e rola como o rolo do asfalto.",
              "• Capacete com o PANO DE NUCA na",
              "  cor do jogador (balança atrás).",
              "• Suspensório refletivo em X, por cima",
              "  da barriga e do casco.",
              "• Calça de brim com faixa e botina.",
              ""])]


def roupas():
    """Prancha das 3 roupas da OBRA do tatu-bola (proposta): python3 tatu.py roupas."""
    from papel import rough
    from svg import doc
    import piloto as P
    W, H = 1920, 1745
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
    b.append(card(30, 150, 360, 1355))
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
        b.append(card(x0, 150, 480, 1355))
        b.append(lb(cx, 192, nome, 27, "#1d6b52" if rec else az))
        if rec:
            b.append(lb(cx, 222, "★ recomendo", 20, "#1d6b52"))
        b.append(chao(x0 + 30, x0 + 450, 640))
        b.append(boneco(POSES["parado"], C.PLAYER[0], cx - 30, 640, 4.4))
        b.append(chao(x0 + 30, x0 + 450, 880))
        b.append(boneco(POSES["corre_contato"], C.PLAYER[0], x0 + 120, 880, 2.1))
        b.append(boneco(POSES["pesado_golpe"], C.PLAYER[0], x0 + 290, 880, 2.1))
        b.append(lb(cx, 912, "corre · pesado", 20, az, weight=500))
        b.append(chao(x0 + 30, x0 + 450, 1070))
        for j in range(4):
            b.append(boneco(POSES["parado"], C.PLAYER[j], x0 + 70 + j * 110, 1070, 1.5))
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
    b.append(card(30, 1525, 1860, 200))
    b.append(lb(60, 1567, "RECOMENDO A · DEMOLIDOR", 24, "#1d6b52", "start"))
    b.append(tb(60, 1603, [
        "• É o dono da britadeira, que é a arma dele: o abafador de ouvido e os óculos na aba dizem \"britadeira\" mesmo de longe.",
        "  O casco fica todo à mostra (é a marca do tatu); a cor do jogador vai no capacete, no colete e nas manoplas da britadeira.",
        "• Nas 3: casco ocre de verdade (nunca na cor do jogador), escudinho na testa, rabo curto com anéis e a britadeira em T.",
        "• Dá para misturar: por exemplo, o capacete de A com o suspensório de C."], 19))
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
    if "teste" in sys.argv[1:]:
        svg, W, H = teste()
        t = os.environ.get("TATU_TESTE", "/tmp/tatu_teste")
        queue(svg, t + ".svg", t + ".png", W, H, 1)
    else:
        svg, W, H = roupas()
        queue(svg, f"{C.SRC}/tatu_roupas.svg", f"{C.OUT}/tatu_roupas.png", W, H, 1)
    print("prancha:", render_all())
