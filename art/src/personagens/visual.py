"""Design da capivara, da marreta e do efeito de acerto — 3 propostas (2026-12-14, a escolher pelo usuário).

Não mexe na animação: troca só o DESENHO das partes (olho, sobrancelha, chapéu, roupa, mão, pé, marreta) pelos
ganchos de capivara.ESTILO, e o efeito de acerto / rastro / reação de quem apanha usados pelo piloto.

  A · PEÃO     papel e giz: capacete pequeno no alto (mostra a cabeça chata), olho calmo de capivara, luva e bota de obra,
               colete de 2 faixas; marreta de aço com faixa na cor do jogador; acerto = estouro de papel recortado.
  B · BEIRA-RIO  óculos de proteção na testa, olho de bolinha, jardineira na cor do jogador; marreta de PEDRA amarrada
               (ref6); acerto = poeira redonda, lascas e brilhos (ref1) com clarão em camadas no pesado (ref2).
  C · ADESIVO  recorte de adesivo (borda creme em volta do boneco), olhão, capacete com as orelhas para fora; marretão
               de listras de obra; acerto = balão de quadrinho com a onomatopeia do golpe.

O USUÁRIO ESCOLHEU A C (2026-12-14): é o padrão do piloto. A e B ficam guardadas (dá para misturar peças).

Uso: python3 art/src/personagens/visual.py            → art/out/personagens/capivara_prancha.png (prancha oficial, C)
     python3 art/src/personagens/visual.py propostas  → art/out/personagens/design_capivara.png (as 3 propostas)
     PILOTO_LOOK=atual python3 art/src/personagens/piloto.py 65,77  → a mesma luta com o desenho de antes
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import capivara as C  # noqa: E402
from papel import ellipse_d  # noqa: E402
from svg import shade  # noqa: E402

INK = C.INK
CREME = "#fffaf0"
SOBR = "#5e3c25"                                       # sobrancelha (pelo bem escuro)
LUVA, LUVA_B, LUVA_P = "#f3e7cc", "#d8c8a6", "#cdb07a"  # luva de obra (frente, trás, punho)
BOTA, BOTA_B, SOLA = "#5f4c47", "#4b3c38", "#eadcbe"
ACO, ACO_D, ACO_L, ACO_F = "#8e9aa7", "#5d6875", "#e2e8ee", "#46505b"
PEDRA, PEDRA_D, PEDRA_L = "#a8a69e", "#78766f", "#cfcdc4"
GALHO, GALHO_D = "#9a6438", "#6e4325"


# ---------------------------------------------------------------- olho + sobrancelha (todas as expressões do piloto)
def _sobrancelha(x, y, L, expr, w):
    """y = altura da sobrancelha. Frente (+x) é o lado do focinho: na raiva desce, na preocupação sobe."""
    a, b, arco = {   # (desvio de trás, desvio da frente, arco)
        "normal": (-0.2, 0.5, -0.4), "meio": (-0.2, 0.5, -0.4), "fecha": (-0.2, 0.7, -0.4), "esforco": (-1.8, 1.9, 0.0), "forca": (-1.8, 1.9, 0.0), "grito": (-2.2, 2.1, 0.0),
        "brilho": (-1.9, 2.0, 0.0), "preso": (-1.4, 1.6, 0.0), "susto": (-2.6, -3.0, -1.6), "apanha": (1.2, -2.2, 0.0),
        "segura": (1.0, -1.6, 0.0), "negado": (1.0, -1.8, 0.0), "esquiva": (0.4, -1.4, 0.0), "tonto": (0.6, -1.0, 0.0),
        "satisfeito": (-0.8, -0.6, -1.0), "vitoria": (-1.6, -1.6, -1.4), "piscar": (-0.6, -0.6, -0.8),
        "eliminado": (1.0, -1.0, 0.0)}.get(expr, (0.0, 0.0, -0.4))
    return (f'<path d="M{x - L:.2f},{y + a:.2f} Q{x:.2f},{y + (a + b) / 2 + arco:.2f} {x + L:.2f},{y + b:.2f}" stroke="{SOBR}" '
            f'stroke-width="{w}" fill="none" stroke-linecap="round"/>')


def _olho(expr, look, x, y, rx, ry, pr, calmo, w_sobr, tipo="branco"):
    out = ""
    L = rx + 1.0
    yb = y - ry - 2.4
    if expr == "satisfeito":
        expr_o = "vitoria"
    else:
        expr_o = expr
    if expr_o == "segura":
        out += (f'<path d="M{x - rx},{y + 1} Q{x},{y - ry * 0.6} {x + rx},{y + 1}" stroke="{INK}" stroke-width="2.1" '
                f'fill="none" stroke-linecap="round"/>')
    elif expr_o == "tonto":
        s = rx / 5.6
        out += (f'<g transform="translate({x},{y}) scale({s:.2f})"><path d="M0,0 m-0.6,0 a0.8,0.8 0 1 1 1.6,0 a2,2 0 1 1 -3.4,0 '
                f'a3.4,3.4 0 1 1 6.4,0 a4.4,4.4 0 1 1 -8.6,0" stroke="{INK}" stroke-width="1.4" fill="none" stroke-linecap="round"/></g>')
    elif expr_o in ("piscar", "vitoria", "fecha"):          # fecha = a piscada do parado (sobrancelha não muda)
        q = {"piscar": 2.2, "fecha": 1.4}.get(expr_o, -ry * 0.9)
        out += (f'<path d="M{x - rx * 0.85},{y + 1} q{rx * 0.85},{q} {rx * 1.7},0" stroke="{INK}" stroke-width="1.8" '
                f'fill="none" stroke-linecap="round"/>')
    elif expr_o == "eliminado":
        r = rx * 0.65
        out += (f'<path d="M{x - r},{y - r} l{2 * r},{2 * r} M{x + r},{y - r} l{-2 * r},{2 * r}" stroke="{INK}" '
                f'stroke-width="1.9" stroke-linecap="round"/>')
    elif expr_o == "apanha":
        r = rx * 0.75
        out += (f'<path d="M{x - r},{y - r * 0.8} l{r * 1.7},{r * 0.8} l{-r * 1.7},{r * 0.8}" stroke="{INK}" stroke-width="1.9" '
                f'fill="none" stroke-linecap="round" stroke-linejoin="round"/>')
    else:
        big = expr_o == "susto"
        k = 1.12 if big else 1.0
        if tipo == "ponto":                    # olho de bolinha (com brilho); arregala no susto
            px, py = x + look[0] * 0.4, y + look[1] * 0.4
            out += (f'<ellipse cx="{px:.2f}" cy="{py:.2f}" rx="{rx * k:.2f}" ry="{ry * k:.2f}" fill="{INK}"/>'
                    f'<circle cx="{px - rx * 0.3:.2f}" cy="{py - ry * 0.38:.2f}" r="{rx * 0.36:.2f}" fill="#ffffff"/>')
            if big:
                out += f'<ellipse cx="{px:.2f}" cy="{py:.2f}" rx="{rx * 1.9:.2f}" ry="{ry * 1.7:.2f}" fill="none" stroke="#ffffff" stroke-width="1.1"/>'
            top = y - ry * k
        else:
            out += f'<ellipse cx="{x}" cy="{y}" rx="{rx * k:.2f}" ry="{ry * k:.2f}" fill="#ffffff"/>'
            p = pr * (0.7 if big else 1.0)
            px, py = x + look[0] * rx / 5.6, y + look[1] * ry / 6.6
            out += (f'<ellipse cx="{px:.2f}" cy="{py:.2f}" rx="{p:.2f}" ry="{p * 1.18:.2f}" fill="{INK}"/>'
                    f'<circle cx="{px - p * 0.35:.2f}" cy="{py - p * 0.55:.2f}" r="{p * 0.36:.2f}" fill="#ffffff"/>')
            if expr_o == "brilho":
                out += C.fx_draw([("brilho", px + 0.6, py - 0.6, rx * 0.65)])
            lid = {"normal": calmo, "meio": 0.62, "esquiva": 0.55, "negado": 0.5, "esforco": 0.42, "forca": 0.42, "preso": 0.42,
                   "brilho": 0.36}.get(expr_o, 0.0)
            if lid:
                ly = y - ry + 2 * ry * lid
                if expr_o in ("esforco", "forca", "brilho", "preso"):    # pálpebra inclinada (determinação)
                    a0, a1 = ly - ry * 0.5, ly + ry * 0.18
                    out += (f'<path d="M{x - rx - 1.2},{y - ry - 1.5} H{x + rx + 1.2} V{a1:.2f} L{x - rx - 1.2},{a0:.2f} Z" '
                            f'fill="{C.FUR}"/><path d="M{x - rx - 0.8},{a0 - 0.3:.2f} L{x + rx + 0.8},{a1 + 0.2:.2f}" '
                            f'stroke="{INK}" stroke-width="1.6" stroke-linecap="round"/>')
                else:                                                  # pálpebra caída (calma de capivara)
                    out += (f'<path d="M{x - rx - 1.2},{y - ry - 1.5} H{x + rx + 1.2} V{ly - 0.6:.2f} '
                            f'Q{x:.2f},{ly + 0.9:.2f} {x - rx - 1.2},{ly - 0.6:.2f} Z" fill="{C.FUR}"/>'
                            f'<path d="M{x - rx + 0.2},{ly:.2f} Q{x:.2f},{ly + 1.5:.2f} {x + rx - 0.2},{ly:.2f}" '
                            f'stroke="{INK}" stroke-width="1.3" fill="none" stroke-linecap="round"/>')
            top = y - ry * k
        yb = top - 2.4 - (1.6 if big else 0)
    out += _sobrancelha(x, yb, L, expr, w_sobr)
    return out


def olho_A(expr, look):
    return _olho(expr, look, 6.0, -8.4, 4.6, 5.4, 2.3, 0.36, 2.4)


def olho_B(expr, look):
    return _olho(expr, look, 6.4, -8.0, 3.0, 3.8, 0, 0, 2.4, tipo="ponto")


def olho_C(expr, look):
    return _olho(expr, look, 4.8, -6.6, 6.6, 7.6, 3.2, 0.0, 2.9)


# ---------------------------------------------------------------- chapéus
def chapeu_A(col, hdy, expr, ear=0.0):
    """Capacete pequeno, no alto e jogado para trás: mostra a testa chata e a orelha."""
    hcd = shade(col, -0.3)
    dome = [(-13, -16.6), (-12.4, -23.6), (-7, -29.2), (2, -30.6), (9.4, -26.6), (12.4, -17.6), (0, -16.4)]
    out = f'<g transform="translate(-1.5,{hdy - 1.0:.2f}) rotate(-12 0 -17)">'
    out += C.vol(dome, col, shade(col, -0.16), dark=hcd, off=(2.0, -2.2))
    out += C.S(C.smooth([(-15, -18.4), (4, -18.8), (18, -17.4), (18.4, -15.6), (4, -15.8), (-15, -15.6)]), hcd,
               (-16, -20, 19, -14), k=0.45)
    out += f'<path d="M-2,-30 Q3,-24 2.6,-18.4" stroke="{shade(col, 0.3)}" stroke-width="2.4" fill="none" stroke-linecap="round"/>'
    out += f'<path d="M5.5,-27.6 Q9.4,-24.6 10.6,-20" stroke="#ffffff" stroke-width="1.2" fill="none" stroke-linecap="round" opacity="0.6"/>'
    return out + "</g>"


def oculos_B(col, hdy, expr, ear=0.0):
    """Sem capacete: óculos de proteção na testa, elástico na cor do jogador."""
    cid = f"ob{C._n[0]}"
    C._n[0] += 1
    out = (f'<clipPath id="{cid}"><path d="{C.smooth(C.HEAD)}"/></clipPath>'
           f'<path d="M-21,-4 Q-13,-17.5 4,-19.4" stroke="{col}" stroke-width="4.6" fill="none" clip-path="url(#{cid})"/>'
           f'<path d="M-21,-2 Q-13,-15.6 4,-17.4" stroke="{shade(col, -0.3)}" stroke-width="1" fill="none" clip-path="url(#{cid})"/>')
    out += f'<g transform="translate(0,{hdy * 0.6:.2f})">'
    # lente de trás (o outro olho), mais escura
    out += f'<circle cx="2.6" cy="-21.4" r="4.6" fill="#3d3742"/><circle cx="2.6" cy="-21.4" r="3.1" fill="#6c95a6"/>'
    out += f'<path d="M4,-19.4 L8,-19.6" stroke="#3d3742" stroke-width="2.4"/>'
    out += f'<circle cx="10.4" cy="-20.2" r="5.6" fill="#4a4450"/><circle cx="10.4" cy="-20.2" r="4.0" fill="#a9dbea"/>'
    out += (f'<path d="M8.2,-22.4 Q9.6,-23.8 11.6,-23.4" stroke="#ffffff" stroke-width="1.3" fill="none" stroke-linecap="round"/>'
            f'<circle cx="12.2" cy="-18.4" r="0.8" fill="#ffffff" opacity="0.8"/>')
    out += f'<path d="M-4,-19.6 L5.8,-20.4" stroke="{col}" stroke-width="3" stroke-linecap="round"/>'
    return out + "</g>"


ORELHAS_C = ((-10.5, -27.6, -24, True), (-3.4, -30.6, 6, False))   # furo (x, y), ângulo e se é a de trás
GIRO_CHAPEU_C = (-5, 0, -14)                                         # o capacete gira -5° sobre (0, -14) da cabeça


def orelha_C(far):
    """Uma orelha do design C, com a origem no furo do capacete (a parte em partes gira a orelha no jogo)."""
    return (C.S(ellipse_d(0, -3.6, 4.0, 5.0), C.FUR_BS if far else C.FUR, (-5, -10, 5, 2), k=0.45, dark=C.FUR_D)
            + f'<ellipse cx="0.6" cy="-3.4" rx="1.9" ry="3.0" fill="{shade(C.FUR_D, -0.3)}"/>')


def chapeu_C(col, hdy, expr, ear=0.0, orelhas=True):
    """Capacete redondo com as duas orelhas saindo por furos em cima (orelhas=False: só o capacete com os furos)."""
    hcd = shade(col, -0.3)
    out = f'<g transform="translate(0,{hdy:.2f}) rotate(-5 0 -14)">'
    dome = [(-18.5, -12.4), (-17.6, -22), (-10, -30.4), (3, -32.2), (14, -27.4), (19.4, -16.4), (19, -12.4), (0, -11.4)]
    out += C.cast([(-20, -12.5), (8, -13.2), (26, -11.8), (26, -10.4), (8, -10.6), (-20, -10.4)], C.HEAD, off=(0, 0.6), op=0.16)
    out += C.vol(dome, col, shade(col, -0.16), dark=hcd, off=(2.2, -2.4))
    out += C.S(C.smooth([(-21, -14.4), (8, -15.4), (26, -13.6), (26.4, -11.0), (8, -11.2), (-21, -11.0)]), hcd,
               (-22, -17, 28, -9), k=0.45)
    out += f'<path d="M7,-30 Q14,-25.6 15.6,-18" stroke="#ffffff" stroke-width="1.6" fill="none" stroke-linecap="round" opacity="0.6"/>'
    for ex, ey, a, far in ORELHAS_C:               # furo + orelha (a de trás mais escura)
        out += f'<ellipse cx="{ex}" cy="{ey + 0.6}" rx="4.2" ry="1.5" fill="{shade(col, -0.5)}"/>'
        if not orelhas:
            continue
        a += ear * (0.55 if far else 0.7)          # as orelhas balançam atrasadas (corrida, pulo, pancada)
        out += f'<g transform="translate({ex},{ey}) rotate({a:.1f})">' + orelha_C(far) + '</g>'
    return out + "</g>"


# ---------------------------------------------------------------- roupa
def _colete_2faixas(col, m, B):
    vest = m(C.VEST)
    out = C.vol(vest, col, shade(col, -0.2), off=(2.4, -2.0))
    cid = f"v2{C._n[0]}"
    C._n[0] += 1
    f1 = C._linha(m(C._qpts((-22, -22.4), (-6, -20.8), (12, -21.6)) + C._qpts((12, -19.2), (-6, -18.2), (-22, -19.8))), True)
    f2 = C._linha(m(C._qpts((-22, -14.6), (-6, -13.0), (12, -13.8)) + C._qpts((12, -11.2), (-6, -10.2), (-22, -11.8))), True)
    debrum = C._linha(m(C._qpts((6.7, -28.4), (8.9, -24), (8.4, -16)) + [(9.6, -8.8)]))
    out += (f'<clipPath id="{cid}"><path d="{C.smooth(vest)}"/></clipPath><g clip-path="url(#{cid})">'
            f'<path d="{f1}" fill="{C.STRIPE}"/><path d="{f2}" fill="{C.STRIPE}"/></g>'
            f'<path d="{debrum}" stroke="{shade(col, -0.42)}" stroke-width="1.5" fill="none" stroke-linecap="round"/>')
    return out


def jardineira_B(col, m, B):
    """Jardineira (macacão de short) na cor do jogador: cobre a barriga de baixo, peitilho, alça pelo ombro."""
    low = m([(-17, -14), (-6, -15.6), (6, -15.4), (16, -14), (17, -4), (10, 4), (-4, 5), (-14, 3)])
    bib = m([(1.5, -24.6), (12.8, -24.6), (14.6, -14), (0.6, -14)])
    out = C.vol(low, col, shade(col, -0.2), off=(2.4, -2.0))
    out += C.vol(bib, col, shade(col, -0.2), off=(1.6, -1.6))
    out += f'<path d="{C._linha(m(C._qpts((-17, -13.6), (0, -15.6), (17, -13.6))))}" stroke="{shade(col, -0.38)}" stroke-width="1.3" fill="none"/>'
    al = C._linha(m(C._qpts((3, -24), (-4, -31.6), (-12, -27)) + C._qpts((-12, -27), (-16, -22), (-15.4, -14))))
    out += f'<path d="{al}" stroke="{shade(col, -0.12)}" stroke-width="3.6" fill="none" stroke-linecap="round"/>'
    bx, by = m([(7.4, -20.6)])[0]
    out += (f'<rect x="{bx - 3.6:.2f}" y="{by - 1.8:.2f}" width="7.2" height="5.4" rx="1.2" fill="{shade(col, -0.22)}"/>'
            f'<path d="M{bx - 3.2:.2f},{by - 0.6:.2f} h6.4" stroke="{shade(col, 0.25)}" stroke-width="0.8"/>')
    for q in m([(3.4, -23.4), (11.4, -23.4)]):
        out += f'<circle cx="{q[0]:.2f}" cy="{q[1]:.2f}" r="1.25" fill="{C.STRIPE}"/>'
    return out


def perna_B(hp, knee, end, col, side):
    """Perna do short da jardineira: a coxa na cor do jogador até um corte reto (barra) antes do joelho."""
    a, b, w0, w1 = C.RIG["leg"]
    pts = C.tube_pts(hp, knee, end, w0 + 0.8, w1 + 0.8)
    cid = f"pb{C._n[0]}"
    C._n[0] += 1
    c = col if side == "f" else shade(col, -0.14)
    dx, dy = knee[0] - hp[0], knee[1] - hp[1]
    L = math.hypot(dx, dy) or 1.0
    ux, uy = dx / L, dy / L
    d = 6.2                                    # comprimento do short a partir do quadril
    cx, cy = hp[0] + ux * d, hp[1] + uy * d
    nx, ny = -uy, ux
    corte = [(cx + nx * 12, cy + ny * 12), (cx - nx * 12, cy - ny * 12),
             (cx - nx * 12 - ux * 20, cy - ny * 12 - uy * 20), (cx + nx * 12 - ux * 20, cy + ny * 12 - uy * 20)]
    barra = f"M{cx + nx * 6:.2f},{cy + ny * 6:.2f} L{cx - nx * 6:.2f},{cy - ny * 6:.2f}"
    return (f'<clipPath id="{cid}"><path d="{C.poly_d(corte)}"/></clipPath><g clip-path="url(#{cid})">'
            + C.vol(pts, c, shade(c, -0.2), k=0.55, off=(1.1, -1.0), closed_d=C.poly_d)
            + f'<path d="{barra}" stroke="{shade(c, -0.35)}" stroke-width="2.2"/></g>')


# ---------------------------------------------------------------- mão e pé
def luva(p, back=False, ang=0.0):
    r = C.RIG["hand_r"] * 1.2
    col = LUVA_B if back else LUVA
    a = math.radians(ang)
    c, s_ = math.cos(a), math.sin(a)
    q = lambda u, v: (p[0] + u * c - v * s_, p[1] + u * s_ + v * c)  # noqa: E731
    k0, k1 = q(-r * 1.25, 0), q(-r * 0.55, 0)
    out = (f'<path d="M{k0[0]:.2f},{k0[1]:.2f} L{k1[0]:.2f},{k1[1]:.2f}" stroke="{shade(LUVA_P, -0.15) if back else LUVA_P}" '
           f'stroke-width="{r * 1.55:.2f}" stroke-linecap="round"/>')
    out += C.S(ellipse_d(p[0], p[1], r, r * 0.95), col, (p[0] - r - 1, p[1] - r - 1, p[0] + r + 1, p[1] + r + 1), k=0.4)
    f0, f1, f2 = q(1.0, -3.0), q(2.8, 0), q(1.0, 3.0)
    out += (f'<path d="M{f0[0]:.2f},{f0[1]:.2f} Q{f1[0]:.2f},{f1[1]:.2f} {f2[0]:.2f},{f2[1]:.2f}" '
            f'stroke="{shade(col, -0.3)}" stroke-width="0.9" fill="none" stroke-linecap="round"/>')
    out += f'<ellipse cx="{p[0] - 1:.2f}" cy="{p[1] - 2:.2f}" rx="1.8" ry="1.0" fill="#ffffff" opacity="0.5"/>'
    return out


def bota(p, ang, back=False):
    col = BOTA_B if back else BOTA
    pts = [(-5.4, -7.8), (1.6, -8.4), (6.4, -6.0), (11.0, -3.4), (12.6, -0.4), (12.0, 1.4), (-5.6, 1.4)]
    pts = [C.add(C.rot(q, ang), p) for q in pts]
    out = C.S(C.smooth(pts), col, C.bbox(pts), k=0.45)
    sola = [C.add(C.rot(q, ang), p) for q in ((-5.8, -0.4), (12.4, -0.4), (12.2, 1.8), (-5.8, 1.8))]
    out += f'<path d="{C.poly_d(sola)}" fill="{shade(SOLA, -0.12) if back else SOLA}"/>'
    bico = [C.add(C.rot(q, ang), p) for q in ((6.4, -5.6), (11, -3.2), (12.2, -0.6), (6.2, -0.6))]
    out += f'<path d="{C.smooth(bico)}" fill="{shade(col, 0.18)}"/>'
    return out


# ---------------------------------------------------------------- marretas (origem na pegada, +x para a cabeça)
def _cabo(cor_madeira, cor_d, x0=-18, x1=31, w=2.7, fita=C.TAPE, fita_col=None):
    out = C.S(f"M{x0},{-w} H{x1} V{w} H{x0} Z", cor_madeira, (x0 - 1, -w - 1, x1 + 1, w + 1), k=0.4, dark=cor_d)
    out += f'<path d="M{x0},{w * 0.35:.2f} H{x1 - 1}" stroke="{cor_d}" stroke-width="1.1" opacity="0.55"/>'
    out += f'<ellipse cx="{x0}" cy="0" rx="1.8" ry="{w + 0.6:.2f}" fill="{cor_d}"/>'
    out += f'<rect x="{x0 + 2.5}" y="{-w - 0.3:.2f}" width="18" height="{2 * w + 0.6:.2f}" rx="1.2" fill="{fita}"/>'
    out += "".join(f'<path d="M{x0 + 3.5 + i * 3.3:.1f},{w:.1f} l2.2,{-2 * w:.1f}" stroke="{shade(fita, 0.18)}" stroke-width="0.9"/>'
                   for i in range(5))
    if fita_col:
        out += (f'<rect x="{x0 + 2}" y="{-w - 0.5:.2f}" width="2.4" height="{2 * w + 1:.2f}" rx="0.6" fill="{fita_col}"/>'
                f'<rect x="{x0 + 18.6}" y="{-w - 0.5:.2f}" width="2.4" height="{2 * w + 1:.2f}" rx="0.6" fill="{fita_col}"/>')
    return out


def marreta_A(col=None):
    """Marreta de aço: cabeça maior e chanfrada, faces de bater escuras com aro claro, faixa pintada na cor do jogador."""
    col = col or C.PLAYER[0]
    out = _cabo(C.WOOD, C.WOOD_D, fita_col=col)
    out += f'<rect x="25.6" y="-3.6" width="4.6" height="7.2" rx="0.9" fill="{ACO_D}"/>'
    blk = [(-14.2, -9.6), (14.2, -9.6), (15.2, -7.2), (15.2, 7.2), (14.2, 9.6), (-14.2, 9.6), (-15.2, 7.2), (-15.2, -7.2)]
    out += '<g transform="translate(38,0) rotate(90)">'
    out += C.vol(blk, ACO, ACO_D, k=0.42, off=(0, 2.6), closed_d=C.poly_d)
    out += (f'<rect x="-4.2" y="-9.8" width="8.4" height="19.6" fill="{col}"/>'
            f'<rect x="-4.2" y="4.2" width="8.4" height="5.6" fill="{shade(col, -0.25)}"/>'
            f'<rect x="-16.4" y="-9.9" width="4.4" height="19.8" rx="1.2" fill="{ACO_F}"/>'
            f'<rect x="12.0" y="-9.9" width="4.4" height="19.8" rx="1.2" fill="{ACO_F}"/>'
            f'<path d="M-15.6,-8.6 V8.6 M15.6,-8.6 V8.6" stroke="{ACO_L}" stroke-width="0.9" opacity="0.7"/>'
            f'<path d="M-11,-6.8 H-5.4 M5.4,-6.8 H11" stroke="{ACO_L}" stroke-width="1.8" stroke-linecap="round"/>')
    return out + "</g>"


_PEDRA = [(-16.6, -8.4), (-9, -11.4), (2, -10.6), (10, -11.8), (16.8, -7.6), (17.4, 1.6), (15.4, 9.6), (5, 11.4),
          (-6, 10.6), (-15, 11.0), (-17.8, 3.0)]


def marreta_B(col=None):
    """Marreta de PEDRA (como a dos robôs do usuário, ref6): bloco irregular de giz amarrado com corda na cor do jogador."""
    col = col or C.PLAYER[0]
    out = C.S("M-18,-2.9 L33,-2.3 L33,2.3 L-18,2.6 Z", GALHO, (-19, -4, 34, 4), k=0.45, dark=GALHO_D)
    out += (f'<path d="M-14,-1 L-6,-0.4 M2,0.8 L12,0.2 M18,-1 L26,-0.6" stroke="{GALHO_D}" stroke-width="0.9" opacity="0.7"/>'
            f'<path d="M4,-2.4 l-2.2,-3.4" stroke="{GALHO}" stroke-width="2.4" stroke-linecap="round"/>'
            f'<ellipse cx="-18" cy="0" rx="1.6" ry="2.8" fill="{GALHO_D}"/>')
    out += "".join(f'<path d="M{-15 + i * 3.4:.1f},2.8 l1.8,-5.6" stroke="{shade(col, -0.2)}" stroke-width="2.4" stroke-linecap="round"/>'
                   for i in range(5))
    out += '<g transform="translate(38.5,0) rotate(90)">'
    out += C.vol(_PEDRA, PEDRA, PEDRA_D, k=0.5, off=(0.6, 2.8), closed_d=C.smooth)
    out += (f'<path d="M-9,-4 L-4,1 L-6,7 M6,-8 L9,-3" stroke="{PEDRA_D}" stroke-width="1.1" fill="none" stroke-linecap="round"/>'
            f'<path d="M-12,-7.4 Q-2,-9.6 9,-8.6" stroke="{PEDRA_L}" stroke-width="2" fill="none" stroke-linecap="round"/>'
            f'<ellipse cx="11" cy="5" rx="2.4" ry="1.6" fill="{PEDRA_D}" opacity="0.5"/>')
    # amarração em X na cor do jogador (passa pelo meio da pedra, onde entra o cabo)
    out += (f'<path d="M-6.4,-11.4 L6.4,11.2 M6.4,-11.4 L-6.4,11.2" stroke="{shade(col, -0.22)}" stroke-width="3.6" stroke-linecap="round"/>'
            f'<path d="M-6.4,-11.4 L6.4,11.2 M6.4,-11.4 L-6.4,11.2" stroke="{col}" stroke-width="2.4" stroke-linecap="round"/>'
            f'<rect x="-3" y="-12.6" width="6" height="3.4" rx="1" fill="{col}"/>')
    return out + "</g>"


def marreta_C(col=None):
    """Marretão de obra: cabeça de barril com faces abauladas e listras de perigo na cor do jogador."""
    col = col or C.PLAYER[0]
    out = _cabo(C.WOOD, C.WOOD_D, w=3.0, fita=col)
    out += f'<rect x="25" y="-4" width="5.6" height="8" rx="1.2" fill="{ACO_D}"/>'
    corpo = [(-12, -10.4), (12, -10.4), (13.2, -8), (13.2, 8), (12, 10.4), (-12, 10.4), (-13.2, 8), (-13.2, -8)]
    cid = f"mc{C._n[0]}"
    C._n[0] += 1
    out += '<g transform="translate(37.5,0) rotate(90)">'
    out += (f'<path d="M-13,-9 Q-19.6,0 -13,9 Z" fill="{ACO_F}"/><path d="M13,-9 Q19.6,0 13,9 Z" fill="{ACO_F}"/>'
            f'<path d="M-15.6,-5 Q-17.4,0 -15.6,5" stroke="{ACO_L}" stroke-width="1" fill="none" opacity="0.7"/>')
    out += C.vol(corpo, "#eceae4", "#bdb9b0", k=0.42, off=(0, 2.6), closed_d=C.poly_d)
    listras = "".join(f'<path d="M{x},-12 l7,0 l-12,24 l-7,0 Z" fill="{col}"/>' for x in (-14, -2, 10))
    out += (f'<clipPath id="{cid}"><path d="{C.poly_d(corpo)}"/></clipPath><g clip-path="url(#{cid})">{listras}'
            f'<rect x="-14" y="5.6" width="28" height="6" fill="#000000" opacity="0.14"/></g>')
    out += (f'<rect x="-13.6" y="-10.8" width="3.2" height="21.6" rx="1" fill="{ACO_D}"/>'
            f'<rect x="10.4" y="-10.8" width="3.2" height="21.6" rx="1" fill="{ACO_D}"/>'
            + "".join(f'<circle cx="{x}" cy="{y}" r="0.9" fill="{ACO_L}"/>' for x in (-12, 12) for y in (-7, 0, 7))
            + f'<path d="M-8,-7.6 H8" stroke="#ffffff" stroke-width="1.6" stroke-linecap="round" opacity="0.8"/>')
    return out + "</g>"


LOOKS = {
    "A": {"olho": olho_A, "chapeu": chapeu_A, "colete": _colete_2faixas, "mao": luva, "pe": bota, "marreta": marreta_A},
    "B": {"olho": olho_B, "chapeu": oculos_B, "colete": jardineira_B, "perna": perna_B, "marreta": marreta_B},
    "C": {"olho": olho_C, "chapeu": chapeu_C, "sem_orelha": True, "colete": _colete_2faixas, "mao": luva, "pe": bota,
          "marreta": marreta_C},
}
NOMES = {"atual": "ATUAL", "A": "A · PEÃO", "B": "B · BEIRA-RIO", "C": "C · ADESIVO"}


def usa(look):
    C.ESTILO.clear()
    C.ESTILO.update(LOOKS.get(look, {}))


# ---------------------------------------------------------------- efeito de acerto (unidades do mundo, centro no ponto do acerto)
ONO = {"Cutucão": "PÁ!", "Batida": "TUM!", "Revés": "PLAFT!", "Emenda": "CRÁS!", "Marretada": "CRÁS!", "Pilão": "BUUM!",
       "Gancho": "TOC!", "Rasteira": "ZÁS!", "Aríete": "PUF!", "Roda": "TÓIN!", "Meteoro": "BLAM!"}


def _estrela_irregular(rnd, n, r_out, r_in, giro=0.0):
    pts = []
    for i in range(2 * n):
        rr = r_out * rnd.uniform(0.78, 1.18) if i % 2 == 0 else r_in * rnd.uniform(0.85, 1.1)
        a = math.radians(i * 180 / n + giro + rnd.uniform(-6, 6))
        pts.append((math.cos(a) * rr, math.sin(a) * rr))
    return pts


def _pol(pts, s=1.0):
    return "M" + " L".join(f"{x * s:.2f},{y * s:.2f}" for x, y in pts) + "Z"


def _quatro(x, y, r, cor="#ffffff"):
    pts = []
    for i in range(8):
        rr = r if i % 2 == 0 else r * 0.3
        a = math.radians(i * 45 - 90)
        pts.append((x + math.cos(a) * rr, y + math.sin(a) * rr))
    return f'<path d="{_pol(pts)}" fill="{cor}"/>'


def efeito(look, pesado, idade, d, cor, seed, golpe=""):
    """Desenho do acerto `idade` ticks depois do impacto. d = lado para onde o golpe empurra (+1/-1)."""
    if look == "A":
        return _efeito_A(pesado, idade, d, cor, seed)
    if look == "B":
        return _efeito_B(pesado, idade, d, cor, seed)
    if look == "C":
        return _efeito_C(pesado, idade, d, cor, seed, golpe)
    return ""


def vida_efeito(look, pesado):
    return {"A": (8, 12), "B": (10, 16), "C": (9, 14)}.get(look, (12, 12))[1 if pesado else 0]


def _escala_pop(idade, vida):
    """Entra grande (0 → 1.15 → 1) e sai encolhendo nos últimos 3 ticks."""
    s = (0.7, 1.18, 1.05, 1.0)[idade] if idade < 4 else 1.0
    if idade > vida - 4:
        s *= max(0.0, (vida - idade) / 4)
    return s


def _efeito_A(pesado, idade, d, cor, seed):
    """Estouro de PAPEL recortado: 3 camadas (cor de quem bateu, amarelo, branco) + confete de papel + riscos de giz."""
    vida = vida_efeito("A", pesado)
    if not 0 <= idade < vida:
        return ""
    rnd = random.Random(seed)
    R = 22.0 if pesado else 13.0
    s = _escala_pop(idade, vida)
    out = []
    forma = _estrela_irregular(rnd, 11 if pesado else 8, R, R * 0.5, giro=rnd.uniform(0, 30))
    if s > 0.05:
        out.append(f'<g transform="rotate({idade * 3 * d:.1f}) scale({1.2 * s:.3f},{s:.3f})">'
                   f'<path d="{_pol(forma)}" fill="{shade(cor, -0.35)}" transform="translate(1.4,1.8)"/>'
                   f'<path d="{_pol(forma)}" fill="{cor}"/><path d="{_pol(forma, 0.7)}" fill="#ffd84a"/>'
                   f'<path d="{_pol(forma, 0.42)}" fill="{CREME}"/></g>')
    if pesado and idade < 9:                       # anel de choque
        r = R * (1.0 + 0.32 * idade)
        out.append(f'<circle r="{r:.1f}" fill="none" stroke="{CREME}" stroke-width="{3.4 * (1 - idade / 9):.2f}" '
                   f'opacity="{1 - idade / 9:.2f}"/>')
    n_l = 7 if pesado else 4                       # riscos de giz que abrem
    for i in range(n_l):
        a = math.radians(-90 + (i - (n_l - 1) / 2) * (150 / n_l) + (0 if d > 0 else 180) * 0 + rnd.uniform(-8, 8))
        a = a if d > 0 else math.pi - a
        r0, r1 = R * (1.15 + 0.12 * idade), R * (1.55 + 0.2 * idade)
        if idade < 6:
            out.append(f'<path d="M{math.cos(a) * r0:.1f},{math.sin(a) * r0:.1f} L{math.cos(a) * r1:.1f},{math.sin(a) * r1:.1f}" '
                       f'stroke="{CREME}" stroke-width="{2.6 * (1 - idade / 6):.2f}" stroke-linecap="round"/>')
    n_c = 10 if pesado else 5                      # confete de papel voando para o lado do golpe
    for i in range(n_c):
        vx, vy = d * rnd.uniform(1.2, 4.2) + rnd.uniform(-1.6, 1.6), rnd.uniform(-4.4, -1.4)
        t = idade
        x, y = vx * t * 1.6, vy * t * 1.6 + 0.22 * t * t
        tam = rnd.uniform(2.2, 3.6) * (1.25 if pesado else 1.0)
        c = (cor, "#ffd84a", CREME)[i % 3]
        op = max(0.0, 1 - max(0, t - vida * 0.55) / (vida * 0.45))
        if idade >= 1 and op > 0:
            forma_c = (f'<rect x="{-tam / 2:.2f}" y="{-tam * 0.3:.2f}" width="{tam:.2f}" height="{tam * 0.6:.2f}"/>' if i % 2
                       else f'<path d="M{-tam / 2:.2f},{tam * 0.4:.2f} L0,{-tam * 0.5:.2f} L{tam / 2:.2f},{tam * 0.4:.2f} Z"/>')
            out.append(f'<g transform="translate({x:.1f},{y:.1f}) rotate({rnd.uniform(0, 360) + t * 35:.0f})" fill="{c}" '
                       f'opacity="{op:.2f}">{forma_c}</g>')
    return "".join(out)


def _efeito_B(pesado, idade, d, cor, seed):
    """POEIRA redonda (ref1): bolas de poeira marrom que abrem, lascas de pedra, brilhos de 4 pontas; no pesado, clarão em
    camadas amarelo/laranja com fumaça escura na borda (ref2)."""
    vida = vida_efeito("B", pesado)
    if not 0 <= idade < vida:
        return ""
    rnd = random.Random(seed)
    out = []
    R = 20.0 if pesado else 11.0
    t_fl = 4 if pesado else 3                       # clarão: os primeiros ticks
    if idade < t_fl:
        s = ((0.8, 1.15, 1.0, 0.75) if pesado else (0.9, 1.25, 0.8))[idade]
        bolas = [(rnd.uniform(-0.5, 0.5) * R, rnd.uniform(-0.5, 0.5) * R, rnd.uniform(0.45, 0.7) * R) for _ in range(6)]
        if pesado:
            for x, y, r in bolas:                  # fumaça escura por trás (contorno de nuvem)
                out.append(f'<circle cx="{x * s * 1.15:.1f}" cy="{y * s * 1.15:.1f}" r="{r * s * 1.12:.1f}" fill="#4b3f3c"/>')
        for col_f, k in (("#ff9a3c", 1.0), ("#ffd84a", 0.72), (CREME, 0.38)):
            for x, y, r in bolas:
                out.append(f'<circle cx="{x * s:.1f}" cy="{y * s:.1f}" r="{r * s * k:.1f}" fill="{col_f}"/>')
    n_p = 11 if pesado else 7                      # bolas de poeira: um anel que abre devagar e sobe
    for i in range(n_p):
        a = math.radians(-195 + i * 210 / (n_p - 1) + rnd.uniform(-10, 10))
        sp = rnd.uniform(1.6, 2.6)
        t = idade
        dist = R * 0.6 + sp * t * 1.1
        x, y = math.cos(a) * dist + d * t * 0.5, math.sin(a) * dist * 0.75 - t * 0.35
        r = (R * 0.34 + t * 0.55) * rnd.uniform(0.8, 1.2) * (1 - max(0, t - vida * 0.6) / (vida * 0.5))
        if t >= 1 and r > 0.4:
            out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="#b98d62"/>'
                       f'<circle cx="{x - r * 0.22:.1f}" cy="{y - r * 0.25:.1f}" r="{r * 0.72:.1f}" fill="#d9b58b"/>')
    n_l = 7 if pesado else 3                       # lascas
    for i in range(n_l):
        vx, vy = d * rnd.uniform(1.0, 3.6) + rnd.uniform(-1.5, 1.5), rnd.uniform(-4.6, -1.8)
        t = idade
        x, y = vx * t * 1.8, vy * t * 1.8 + 0.3 * t * t
        tam = rnd.uniform(1.8, 3.2) * (1.3 if pesado else 1.0)
        if t >= 1 and t < vida - 1:
            out.append(f'<path d="M{x - tam:.1f},{y:.1f} L{x - tam * 0.2:.1f},{y - tam:.1f} L{x + tam:.1f},{y - tam * 0.3:.1f} '
                       f'L{x + tam * 0.4:.1f},{y + tam * 0.8:.1f} Z" fill="#8b8780" transform="rotate({t * 30 * d:.0f} {x:.1f} {y:.1f})"/>')
    for i in range(6 if pesado else 3):            # brilhos que piscam em volta
        t0 = rnd.randint(0, 4)
        tt = idade - t0
        if 0 <= tt < 4:
            a = math.radians(rnd.uniform(0, 360))
            rr = R * rnd.uniform(0.9, 1.6)
            out.append(_quatro(math.cos(a) * rr, math.sin(a) * rr, (1.5, 3.4, 2.6, 1.2)[tt] * (1.3 if pesado else 1.0)))
    return "".join(out)


def _efeito_C(pesado, idade, d, cor, seed, golpe):
    """Balão de QUADRINHO com a onomatopeia do golpe + linhas de impacto; o pesado tem estrela amarela por trás."""
    vida = vida_efeito("C", pesado)
    if not 0 <= idade < vida:
        return ""
    rnd = random.Random(seed)
    R = 21.0 if pesado else 13.5
    s = _escala_pop(idade, vida)
    out = []
    if idade < 5:                                  # linhas de impacto (radiais)
        n = 16 if pesado else 10
        for i in range(n):
            a = math.radians(i * 360 / n + rnd.uniform(-7, 7))
            r0, r1 = R * (1.25 + 0.1 * idade), R * (1.9 + 0.25 * idade) * rnd.uniform(0.85, 1.15)
            out.append(f'<path d="M{math.cos(a) * r0:.1f},{math.sin(a) * r0:.1f} L{math.cos(a) * r1:.1f},{math.sin(a) * r1:.1f}" '
                       f'stroke="{INK}" stroke-width="{(1.6 if pesado else 1.2) * (1 - idade / 5):.2f}" stroke-linecap="round" '
                       f'opacity="0.75"/>')
    if s > 0.05:
        bal = _estrela_irregular(rnd, 12 if pesado else 9, R, R * 0.72, giro=rnd.uniform(0, 20))
        g = f'<g transform="rotate({-8 * d:.1f}) scale({1.25 * s:.3f},{s:.3f})">'
        if pesado:
            g += f'<path d="{_pol(_estrela_irregular(rnd, 10, R * 1.3, R * 0.8))}" fill="#ffd84a"/>'
        g += (f'<path d="{_pol(bal)}" fill="{cor}" transform="translate(1.8,2.2)"/>'
              f'<path d="{_pol(bal)}" fill="{CREME}"/></g>')
        out.append(g)
        txt = ONO.get(golpe, "PÁ!")
        tam = R * (0.62 if len(txt) <= 4 else 0.5)
        for dx, dy, c in ((1.2, 1.4, cor), (0, 0, INK)):    # letra de tinta com sombra na cor de quem bateu
            out.append(f'<text x="{dx}" y="{tam * 0.36 + dy:.1f}" text-anchor="middle" font-family="Fredoka" font-weight="700" '
                       f'font-size="{tam:.1f}" fill="{c}" transform="rotate({-8 * d:.1f}) scale({s:.3f})">{txt}</text>')
    return "".join(out)


def clang_C(pesado, idade, seed):
    """Choque de marretas no estilo C: balão de metal "CLANG!" com faíscas amarelas que abrem (pesado maior)."""
    vida = 14 if pesado else 10
    if not 0 <= idade < vida:
        return ""
    rnd = random.Random(seed)
    R = 22.0 if pesado else 15.0
    s = _escala_pop(idade, vida)
    out = []
    for i in range(14 if pesado else 10):           # faíscas: riscos amarelos que voam para fora
        a = math.radians(i * 360 / (14 if pesado else 10) + rnd.uniform(-10, 10))
        r0 = R * (0.9 + 0.35 * idade)
        r1 = r0 + R * (0.5 - 0.03 * idade)
        if idade < 8 and r1 > r0:
            out.append(f'<path d="M{math.cos(a) * r0:.1f},{math.sin(a) * r0:.1f} L{math.cos(a) * r1:.1f},{math.sin(a) * r1:.1f}" '
                       f'stroke="#ffd84a" stroke-width="{2.4 * (1 - idade / 8):.2f}" stroke-linecap="round"/>')
    if s > 0.05:
        bal = _estrela_irregular(rnd, 12, R, R * 0.7)
        out.append(f'<g transform="scale({1.3 * s:.3f},{s:.3f})"><path d="{_pol(bal)}" fill="{ACO_D}" transform="translate(1.8,2.2)"/>'
                   f'<path d="{_pol(bal)}" fill="#dfe5ea"/><path d="{_pol(bal, 0.55)}" fill="#ffffff"/></g>')
        tam = R * 0.5
        for dx, dy, c in ((1.2, 1.4, "#ffd84a"), (0, 0, INK)):
            out.append(f'<text x="{dx}" y="{tam * 0.36 + dy:.1f}" text-anchor="middle" font-family="Fredoka" font-weight="700" '
                       f'font-size="{tam:.1f}" fill="{c}" transform="scale({s:.3f})">CLANG!</text>')
    return "".join(out)


# ---------------------------------------------------------------- quem apanha e o adesivo (filtros SVG)
def filtros(cores):
    """Filtros: adesivo (borda creme + sombra) e, por cor de jogador, o clarão na cor de quem bateu."""
    out = ('<filter id="adesivo" x="-25%" y="-25%" width="150%" height="150%">'
           '<feMorphology in="SourceAlpha" operator="dilate" radius="2.0" result="d"/>'
           f'<feFlood flood-color="{CREME}"/><feComposite in2="d" operator="in" result="borda"/>'
           '<feOffset in="d" dx="0.5" dy="1.6" result="dd"/><feFlood flood-color="#2a1a2e" flood-opacity="0.25"/>'
           '<feComposite in2="dd" operator="in" result="sombra"/>'
           '<feMerge><feMergeNode in="sombra"/><feMergeNode in="borda"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
           '<filter id="preso_borda" x="-25%" y="-25%" width="150%" height="150%">'
           '<feColorMatrix in="SourceGraphic" type="saturate" values="0.35" result="pal"/>'
           '<feComponentTransfer in="pal" result="cl"><feFuncR type="linear" slope="0.8" intercept="0.2"/>'
           '<feFuncG type="linear" slope="0.8" intercept="0.2"/><feFuncB type="linear" slope="0.8" intercept="0.2"/></feComponentTransfer>'
           '<feMorphology in="SourceAlpha" operator="dilate" radius="1.6" result="d"/>'
           f'<feFlood flood-color="{CREME}"/><feComposite in2="d" operator="in" result="borda"/>'
           '<feMerge><feMergeNode in="borda"/><feMergeNode in="cl"/></feMerge></filter>'
           '<filter id="tinta" x="-25%" y="-25%" width="150%" height="150%">'
           '<feMorphology in="SourceAlpha" operator="dilate" radius="2.0" result="d"/>'
           f'<feFlood flood-color="{CREME}"/><feComposite in2="d" operator="in" result="borda"/>'
           f'<feFlood flood-color="{INK}"/><feComposite in2="SourceAlpha" operator="in" result="miolo"/>'
           '<feMerge><feMergeNode in="borda"/><feMergeNode in="miolo"/></feMerge></filter>')
    for c in cores:
        out += (f'<filter id="flash_{c[1:]}" x="-25%" y="-25%" width="150%" height="150%">'
                '<feMorphology in="SourceAlpha" operator="dilate" radius="1.6" result="d"/>'
                f'<feFlood flood-color="{CREME}"/><feComposite in2="d" operator="in" result="borda"/>'
                f'<feFlood flood-color="{c}"/><feComposite in2="SourceAlpha" operator="in" result="miolo"/>'
                '<feMerge><feMergeNode in="borda"/><feMergeNode in="miolo"/></feMerge></filter>')
    return out


def vitima(look, congelado, cor_atacante):
    """Filtro de quem apanha. Atual (bíblia §7): clarão branco na congelada, silhueta creme enquanto preso.
    A: clarão branco → depois o desenho continua, desbotado e com borda de papel creme.
    B: clarão NA COR DE QUEM BATEU → depois desbotado com borda.  C: silhueta de tinta (quadro de impacto) → desbotado."""
    if look == "A":
        return "branco" if congelado else "preso_borda"
    if look == "B":
        return f"flash_{cor_atacante[1:]}" if congelado else "preso_borda"
    if look == "C":
        return "tinta" if congelado else "preso_borda"
    return "branco" if congelado else "creme"


# ---------------------------------------------------------------- prancha das propostas
DESC = {
    "atual": ["Capacete grande cobre a cabeça chata;", "pelo, braço e cabo no mesmo marrom;", "marreta pequena; estrela fina."],
    "A": ["Papel e giz, evolução da atual:", "capacete pequeno no alto, olho calmo,", "luva e bota de obra, 2 faixas no colete."],
    "B": ["Mais bicho, mais rústico (ref6):", "óculos na testa, olho de bolinha,", "jardineira na cor do jogador."],
    "C": ["Mais perto do UCH (ref4):", "recorte de adesivo em volta, olhão,", "capacete com as orelhas para fora."],
}
MARRETA_TXT = {"atual": "aço cinza, cabo fino", "A": "aço + faixa na cor", "B": "pedra amarrada", "C": "listras de obra"}
EFEITO_TXT = {"atual": "estrela amarela fina", "A": "estouro de papel + confete", "B": "poeira, lascas e clarão",
              "C": "balão de quadrinho"}


def _efeito_atual(pesado, idade):
    """O acerto de hoje (piloto.acertos), em unidades do mundo, para comparar."""
    out = []
    big = 1.45 if pesado else 1.0
    r = (24 + 8 * min(idade, 2) - 3.5 * max(0, idade - 2)) * big * 0.34
    if r > 2 and idade < 12:
        pts = []
        for i in range(16):
            rr = r if i % 2 == 0 else r * 0.42
            a = math.radians(i * 22.5 - 90 + idade * 4)
            pts.append((math.cos(a) * rr, math.sin(a) * rr))
        op = 1.0 if idade < 6 else (12 - idade) / 6
        out.append(f'<path d="{_pol(pts)}" fill="#ffe27a" stroke="#fffaf0" stroke-width="1.7" opacity="{op:.2f}"/>'
                   f'<circle r="{r * 0.36:.1f}" fill="#ffffff" opacity="{op:.2f}"/>')
    for i in range(8):
        a = math.radians(i * 45 + 22)
        r0, r1 = (26 + idade * 9) * big * 0.42, (40 + idade * 12) * big * 0.42
        out.append(f'<path d="M{math.cos(a) * r0:.1f},{math.sin(a) * r0:.1f} L{math.cos(a) * r1:.1f},{math.sin(a) * r1:.1f}" '
                   f'stroke="#ffffff" stroke-width="{1.7 * (1 - idade / 12):.2f}" stroke-linecap="round" opacity="{1 - idade / 12:.2f}"/>')
    return "".join(out)


def _t(x, y, txt, size=24, col=INK, anchor="start", weight=700):
    return (f'<text x="{x}" y="{y}" font-family="Fredoka" font-weight="{weight}" font-size="{size}" fill="{col}" '
            f'text-anchor="{anchor}">{txt}</text>')


def _boneco(look, pose, col, x, y, k, expr=None):
    usa(look)
    corpo = C.draw(pose, col, expr)
    fil = ' filter="url(#adesivo)"' if look == "C" else ""
    return f'<g transform="translate({x},{y}) scale({k})"{fil}>{corpo}</g>'


def _cabeca(look, col, expr, x, y, k):
    usa(look)
    h = C.head_svg(col, expr)
    fil = ' filter="url(#adesivo)"' if look == "C" else ""
    return f'<g transform="translate({x},{y}) scale({k})"{fil}>{h}</g>'


def prancha():
    from papel import rough
    from svg import doc
    import piloto as P
    W, LH = 1920, 520
    looks = ["atual", "A", "B", "C"]
    H = 170 + LH * 4 + 330
    b = [f'<rect width="{W}" height="{H}" fill="#a9e4ec"/>',
         _t(W / 2, 64, "DESIGN — capivara, marreta e acerto: 3 propostas", 46, anchor="middle"),
         _t(W / 2, 106, "A animação NÃO muda (mesmas poses e tempos). Só o desenho. Dá para misturar: capivara de uma, "
            "marreta de outra, efeito de outra.", 22, "#2a4a58", "middle", 500),
         _t(80, 152, "CAPIVARA", 22, "#2a4a58"), _t(560, 152, "ROSTOS", 22, "#2a4a58"),
         _t(905, 152, "MARRETA", 22, "#2a4a58"), _t(1170, 152, "ACERTO  (leve em cima, pesado embaixo · ticks depois do impacto)", 22, "#2a4a58"),
         _t(1170, 152 + 230, "", 22)]
    poses_rosto = [("normal", "normal"), ("esforco", "esforço"), ("grito", "grito"), ("apanha", "apanhou")]
    for i, lk in enumerate(looks):
        y0 = 170 + i * LH
        col = C.PLAYER[[0, 1, 2, 3][i]]
        b.append(f'<rect x="20" y="{y0}" width="{W - 40}" height="{LH - 16}" rx="22" fill="#ffffff" '
                 f'opacity="{0.22 if lk == "atual" else 0.42}"/>')
        b.append(_t(44, y0 + 46, NOMES[lk], 36, "#b3261e" if lk == "atual" else INK))
        b.extend(_t(44, y0 + 80 + j * 25, ln, 19, "#2a4a58", weight=500) for j, ln in enumerate(DESC[lk]))
        gy = y0 + LH - 40
        b.append(f'<path d="M40,{gy} H520" stroke="#7fb8c4" stroke-width="5" stroke-linecap="round"/>')
        b.append(_boneco(lk, C.POSES["parado"], col, 310, gy, 3.0))
        for j, (e, nm) in enumerate(poses_rosto):
            cx, cy = 600 + (j % 2) * 160, y0 + 140 + (j // 2) * 190
            b.append(_cabeca(lk, col, e, cx, cy, 2.4))
            b.append(_t(cx + 20, cy + 70, nm, 18, "#2a4a58", "middle", 500))
        usa(lk)
        b.append(f'<g transform="translate(1000,{y0 + 385}) rotate(-90) scale(4.4)">{C.tool_svg(col)}</g>')
        b.append(_t(1000, y0 + LH - 30, MARRETA_TXT[lk], 18, "#2a4a58", "middle", 500))
        # efeito: leve em cima, pesado embaixo (unidades do mundo × k)
        for row, (pesado, ticks, k) in enumerate(((False, (1, 2, 4, 6), 3.0), (True, (1, 2, 4, 7), 2.6))):
            yy = y0 + (120 if not pesado else 345)
            b.append(_t(1170, yy - 78 if not pesado else yy - 110, "", 18))
            for j, t in enumerate(ticks):
                xx = 1250 + j * 175
                fx = (_efeito_atual(pesado, t) if lk == "atual"
                      else efeito(lk, pesado, t, 1, col, 11 + row, "Batida" if not pesado else "Emenda"))
                b.append(f'<g transform="translate({xx},{yy}) scale({k})">{fx}</g>')
            b.append(_t(1172, yy + (4 if not pesado else 8), "leve" if not pesado else "pesado", 18, "#2a4a58", "end", 500))
        b.append(_t(1880, y0 + LH - 30, EFEITO_TXT[lk], 18, "#2a4a58", "end", 500))
    # tamanho de jogo
    y0 = 170 + 4 * LH
    b.append(f'<rect x="20" y="{y0}" width="{W - 40}" height="310" rx="22" fill="#ffffff" opacity="0.42"/>')
    b.append(_t(44, y0 + 44, "TAMANHO DE JOGO (1×) — caixote de 64 px; as 4 cores de jogador", 26))
    for i, lk in enumerate(looks):
        x0 = 60 + i * 465
        gy = y0 + 250
        b.append(f'<rect x="{x0 - 20}" y="{gy}" width="440" height="34" fill="#d9c7a6"/>')
        b.append(C.crate(x0, gy))
        for j in range(4):
            b.append(_boneco(lk, C.POSES["parado"] if j < 3 else C.POSES["pesado_golpe"], C.PLAYER[j], x0 + 120 + j * 82, gy, 1.0))
        b.append(_t(x0 + 200, y0 + 92, NOMES[lk], 24, "#b3261e" if lk == "atual" else INK, "middle"))
    usa("atual")
    defs = rough(seed=8, scale=0.7, freq=0.08) + filtros(C.PLAYER) + P.defs().split("</filter>", 1)[0][:0] + (
        f'<style>@font-face{{font-family:"Fredoka";src:url(data:font/woff2;base64,{P.FONTE}) format("woff2");}}</style>')
    return doc(W, H, f'<g filter="url(#rough)">{"".join(b)}</g>', defs), W, H


def prancha_oficial():
    """Prancha da capivara no design C aprovado (substitui a do refino 1): herói, rostos, poses, cores, tamanho de jogo."""
    from papel import rough
    from svg import doc
    import piloto as P
    W, H = 1920, 2010
    lb, card, tb = C.label, C.card, C.text_block
    b = [f'<rect width="{W}" height="{H}" fill="#a9e4ec"/>',
         lb(W / 2, 62, "CAPIVARA — design C \"adesivo\" (aprovado em 2026-12-14)", 44),
         lb(W / 2, 100, "Boneco de curvas em papel e giz, recortado como adesivo (borda creme), desenhado quadro a quadro por "
            "código. Mais perto do UCH (ref4).", 22, "#2a4a58", weight=500)]
    b.append(card(30, 130, 700, 620))
    b.append(lb(380, 172, "PARADO (apoiado na marreta)", 26, "#2a4a58"))
    gx, gy = 300, 700
    b.append(f'<path d="M60,{gy} H700" stroke="#7fb8c4" stroke-width="6" stroke-linecap="round"/>')
    b.append(_boneco("C", C.POSES["parado"], C.PLAYER[0], gx, gy, 4.6))
    b.append(card(750, 130, 1140, 620))
    b.append(lb(1320, 172, "ROSTOS (olhão; trocam com a ação)", 26, "#2a4a58"))
    exprs = [("normal", "normal"), ("piscar", "piscar"), ("esforco", "esforço"), ("susto", "susto"),
             ("vitoria", "vitória"), ("apanha", "apanhou"), ("tonto", "tonto"), ("eliminado", "eliminado")]
    for i, (e, nm) in enumerate(exprs):
        x, y = 860 + (i % 4) * 270, 340 + (i // 4) * 270
        b.append(_cabeca("C", C.PLAYER[0], e, x, y, 3.2))
        b.append(lb(x + 25, y + 95, nm, 24))
    b.append(card(30, 770, 1860, 700))
    b.append(lb(W / 2, 812, "POSES-CHAVE", 26, "#2a4a58"))
    for i, (key, nm) in enumerate(C.POSE_NAMES):
        cx, gy = 150 + (i % 5) * 380, 1120 + (i // 5) * 290
        b.append(f'<path d="M{cx - 120},{gy} H{cx + 170}" stroke="#7fb8c4" stroke-width="5" stroke-linecap="round"/>')
        b.append(_boneco("C", C.POSES[key], C.PLAYER[0], cx, gy, 2.25))
        b.append(lb(cx + 25, gy + 36, nm, 23))
    b.append(card(30, 1490, 860, 300))
    b.append(lb(460, 1532, "4 JOGADORES (capacete, colete e marreta na cor)", 26, "#2a4a58"))
    for i in range(4):
        cx = 140 + i * 200
        b.append(f'<path d="M{cx - 80},1760 H{cx + 100}" stroke="#7fb8c4" stroke-width="5" stroke-linecap="round"/>')
        b.append(_boneco("C", C.POSES["parado"], C.PLAYER[i], cx, 1760, 2.05))
    b.append(card(910, 1490, 980, 300))
    b.append(lb(1400, 1532, "TAMANHO DE JOGO (1x): caixote 64 px · tracejado = hitbox 48×72", 24, "#2a4a58"))
    b.append('<rect x="940" y="1700" width="920" height="60" fill="#d9c7a6"/>')
    b.append(C.crate(990, 1700))
    for i in range(4):
        b.append(_boneco("C", C.POSES["parado"], C.PLAYER[i], 1150 + i * 110, 1700, 1.0))
    b.append(f'<rect x="1126" y="1628" width="48" height="72" fill="none" stroke="{INK}" stroke-width="2" stroke-dasharray="5 4"/>')
    b.append(_boneco("C", C.POSES["corre_contato"], C.PLAYER[1], 1700, 1700, 1.0))
    b.append(_boneco("C", C.POSES["pesado_golpe"], C.PLAYER[2], 1760, 1700, 1.0))
    b.append(card(30, 1810, 1860, 180))
    b.append(lb(60, 1852, "DESIGN C", 24, "#1d6b52", "start"))
    b.append(tb(60, 1886, [
        "• Recorte de adesivo: borda creme + sombra leve em volta do boneco inteiro (lê em qualquer fundo).",
        "• Olhão com brilho; capacete redondo na cor do jogador com as ORELHAS saindo por furos (balançam atrasadas).",
        "• Luva e bota de obra (mão e pé separados do pelo); colete com 2 faixas refletivas.",
        "• Marretão de listras de obra na cor do jogador (cabe na caixa de acerto de sempre)."], 19))
    b.append(lb(1180, 1852, "ACERTO (piloto)", 24, "#2a4a58", "start"))
    b.append(tb(1180, 1886, [
        "Balão de quadrinho com a palavra do golpe + linhas;",
        "quem apanha: tinta escura 3 ticks, depois desbota;",
        "rastro em 3 tiras; choque = balão de metal CLANG!.",
        "Nome: a decidir."], 19))
    usa("atual")
    defs = rough(seed=8, scale=0.7, freq=0.08) + filtros(C.PLAYER) + (
        f'<style>@font-face{{font-family:"Fredoka";src:url(data:font/woff2;base64,{P.FONTE}) format("woff2");}}</style>')
    return doc(W, H, f'<g filter="url(#rough)">{"".join(b)}</g>', defs), W, H


if __name__ == "__main__":
    from svg import queue, render_all
    if "propostas" in sys.argv:
        svg, W, H = prancha()
        queue(svg, f"{C.SRC}/design_capivara.svg", f"{C.OUT}/design_capivara.png", W, H, 1)
    else:
        svg, W, H = prancha_oficial()
        queue(svg, f"{C.SRC}/prancha.svg", f"{C.OUT}/capivara_prancha.png", W, H, 1)
    print("prancha:", render_all())
