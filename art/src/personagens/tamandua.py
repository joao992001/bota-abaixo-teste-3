"""Tamanduá-bandeira — 4º bicho do elenco (O LONGO ALCANCE), no estilo C "adesivo" (proposta de 2026-12-14).

Mesmo esqueleto, mesmos botões e mesma hitbox 48×72 da capivara (capivara.draw): este módulo só troca o DESENHO.
- Focinho comprido em TUBO, com o narizinho na ponta (e a língua comprida quando grita).
- A FAIXA preta com borda branca que vem da garganta e sobe pelo ombro: a marca do tamanduá-bandeira.
- Braço claro com a "pulseira" preta no punho e as 2 GARRAS saindo da luva sem dedo.
- O RABO-BANDEIRA: grande, de pelo comprido, atrás de tudo.
- A PICARETA de cabo comprido nas 2 mãos (o alcance dele).

  with vestido():  C.draw(pose, cor)    → desenha o tamanduá (fora do with, volta a ser a capivara)

Regra do usuário: todo bicho é um trabalhador DA OBRA. ROUPA[0] escolhe a profissão (ROUPAS).
Uso: python3 art/src/personagens/tamandua.py roupas → art/out/personagens/tamandua_roupas.png
     python3 art/src/personagens/tamandua.py teste  → folha rápida (TAMANDUA_TESTE=/caminho/sem_extensão)
Proposta: docs/revisoes/design_tamandua.md · elenco: docs/revisoes/elenco_bichos.md
"""
import math
import os
import sys
from contextlib import contextmanager

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import capivara as C  # noqa: E402
import visual as V  # noqa: E402
import tatu as T  # noqa: E402
from papel import ellipse_d  # noqa: E402
from svg import shade  # noqa: E402

INK = C.INK
# pelo cinza-pardo (cabeça, focinho, corpo), braço creme, faixa preta de borda branca, rabo pardo-escuro
PELO, PELO_S, PELO_D = "#a39280", "#8a7967", "#5f5246"
FOCINHO = "#8e7f70"
FUR, FUR_S, FUR_D = "#e9e1d1", "#cdc2ad", "#8f8471"        # braços (o claro do tamanduá-bandeira)
FUR_B, FUR_BS = "#d3c9b5", "#b4a993"
FAIXA, FAIXA_L = "#2b2529", "#f3eee2"
RABO, RABO_S, RABO_D, RABO_L = "#6f5f51", "#5a4c40", "#3e342c", "#b2a392"
NARIZ = "#2a2226"
LINGUA = "#e2707e"
ACO, ACO_D, ACO_L = V.ACO, V.ACO_D, V.ACO_L
MADEIRA, MADEIRA_D = "#c99558", "#8f6434"
GARRA, GARRA_D = "#d8cdb8", "#3b3330"

# ---------------------------------------------------------------- formas (mesmas convenções da capivara)
# tronco alto, de ombro alto e pescoço grosso (o pescoço do tamanduá continua a cabeça)
TORSO = [(-12, 2), (-16.6, -7), (-17.8, -19), (-15, -29), (-7, -35.4), (3, -38.4), (11, -37), (15, -30), (15.6, -19),
         (14.4, -7), (9, 1), (-2, 3.6)]
# a faixa: da garganta (frente, embaixo da cabeça) sobe pelo ombro até um bico no meio das costas
FAIXA_PTS = [(16.6, -36), (16.4, -21.6), (5, -22.6), (-6, -26.6), (-15.4, -32.4), (-19.4, -35.6), (-8, -34.2), (4, -34.4),
             (10, -37.4)]
CAMISA = [(15.6, -18.4), (4, -19.4), (-6, -22.6), (-18.6, -28.6), (-18.6, -7), (-12, 2), (-2, 3.8), (9, 1), (14.4, -7),
          (15.8, -13)]
_H = [(-13, 1), (-12, -7), (-6.6, -12.4), (1, -13.6), (8, -11.6), (14, -8.4), (22, -5.8), (31, -4.0), (38.6, -3.0),
      (41.8, -1.3), (41.8, 1.3), (38.6, 2.8), (30, 3.9), (21, 5.4), (13, 8.2), (6, 11.2), (-2, 12), (-8.6, 9.6),
      (-12.4, 5.6)]
HEAD0 = _H
HK = 1.2
HEAD = [(x * HK, y * HK) for x, y in HEAD0]
RIG = {
    "hip_h": 22,
    "sh_f": (8, -28), "sh_b": (-2, -29),
    "hp_f": (4, -2), "hp_b": (-7, -2),
    "arm": (12.5, 11.5, 7.2, 5.6),        # braço comprido: o alcance
    "leg": (11.0, 10.5, 9.6, 7.6),
    "neck": (9, -35),
    "head_c": (7, -9),
    "hand_r": 4.2,
}
GRIPS = [(0, 0), (-13, 0)]                # picareta: as 2 mãos no cabo comprido
EYE = (2.4, -4.6)
PONTA_PIC = 52.0                          # da pegada da frente ao olho da picareta
PEGA = [0.0]                              # pose["pega"]: as mãos escorregam para o fim do cabo (estocada longa)


def torso_svg(col, B=None):
    """Tronco: pelo pardo, a FAIXA preta de borda branca no ombro e a roupa da profissão por cima (da faixa para baixo)."""
    m = (lambda pts: [B(q) for q in pts]) if B else (lambda pts: pts)
    torso = m(TORSO)
    C._n[0] += 1
    cid = f"mt{C._n[0]}"
    tras = ROUPAS[ROUPA[0]].get("tras")
    out = (tras(col, m) if tras else "") + C.vol(torso, PELO, PELO_S, dark=PELO_D, off=(2.2, -2.0))
    out += f'<clipPath id="{cid}"><path d="{C.smooth(torso)}"/></clipPath><g clip-path="url(#{cid})">'
    fx = C.smooth(m(FAIXA_PTS))
    out += f'<path d="{fx}" fill="{FAIXA_L}" stroke="{FAIXA_L}" stroke-width="4.4" stroke-linejoin="round"/>'
    out += C.S(fx, FAIXA, C.bbox(m(FAIXA_PTS)), k=0.35)
    for x, y in ((-12, -16), (-8, -10), (-15, -22), (2, -14), (10, -12)):          # pelinhos (pelo grosso)
        p = m([(x, y)])[0]
        out += f'<path d="M{p[0]:.2f},{p[1]:.2f} q-1.6,1.8 -3.4,2.2" stroke="{PELO_D}" stroke-width="0.7" fill="none" opacity="0.6"/>'
    out += "</g>"
    out += ROUPAS[ROUPA[0]]["corpo"](col, m)
    return out


def olho(expr, look):
    V.SOBR, sobr = "#3e342c", V.SOBR
    try:
        return V._olho(expr, look, EYE[0], EYE[1], 4.8, 5.8, 2.5, 0.0, 2.4)
    finally:
        V.SOBR = sobr


def boca(expr):
    """A boca é pequena, na ponta do tubo; gritando, sai a LÍNGUA comprida."""
    if expr in ("grito", "vitoria"):
        return (f'<path d="M33,3.2 Q36.6,5.8 39.6,3.0 Z" fill="#6e2430"/>'
                f'<path d="M35.4,4.0 Q41,8.6 47.4,6.4 Q49.6,5.4 48.6,7.6 Q42,12.4 35,5.6 Z" fill="{LINGUA}"/>'
                f'<path d="M37.6,5.8 Q42,8.6 46.6,7.2" stroke="#c4505e" stroke-width="0.6" fill="none"/>')
    if expr == "susto":
        return '<ellipse cx="36.4" cy="3.6" rx="1.8" ry="1.4" fill="#6e2430"/>'
    if expr in ("esforco", "forca", "preso", "brilho"):
        return f'<path d="M31.6,3.6 Q35.6,5.2 39.4,3.2" stroke="{INK}" stroke-width="1.3" fill="none" stroke-linecap="round"/>'
    if expr in ("eliminado", "tonto"):
        return (f'<path d="M30.6,4.0 q1.4,-1.2 2.8,0 q1.4,1.2 2.8,0 q1.4,-1.2 2.8,0" stroke="{INK}" stroke-width="1.1" '
                f'fill="none" stroke-linecap="round"/>')
    if expr == "apanha":
        return f'<path d="M31.6,4.8 Q35.6,2.6 39.4,4.0" stroke="{INK}" stroke-width="1.2" fill="none" stroke-linecap="round"/>'
    if expr == "negado":
        return f'<path d="M33,3.8 H38.6" stroke="{INK}" stroke-width="1.1" stroke-linecap="round"/>'
    return f'<path d="M39.6,2.6 Q36.6,5.6 32,3.6" stroke="{INK}" stroke-width="1.15" fill="none" stroke-linecap="round"/>'


def orelha(ear=0.0):
    """Orelha pequena e redonda, atrás do olho."""
    a = -20 + ear * 0.5
    return (f'<g transform="translate(-7.4,-8.6) rotate({a:.1f})">'
            + C.S(C.smooth([(-3.4, 0.6), (-3.8, -4.4), (-1.4, -7.6), (1.8, -7.2), (3.6, -3.4), (3.2, 0.8)]), PELO_S,
                  (-5, -9, 5, 2), k=0.4, dark=PELO_D)
            + f'<path d="M-1.6,-0.4 Q-2,-4.6 -0.2,-5.8 Q1.8,-3.6 1.4,-0.2 Z" fill="#7d6a5c" opacity="0.85"/></g>')


def head_svg(col, expr, ear=0.0, helmet_dy=0.0, look=(1.2, 0.3)):
    roupa = ROUPAS[ROUPA[0]]
    out = C.vol(HEAD0, PELO, PELO_S, dark=PELO_D, off=(2.4, -2.2))
    C._n[0] += 1
    cid = f"mh{C._n[0]}"
    out += f'<clipPath id="{cid}"><path d="{C.smooth(HEAD0)}"/></clipPath><g clip-path="url(#{cid})">'
    # o tubo do focinho: um tom mais escuro e liso; a garganta clara embaixo
    out += C.S(C.smooth([(14, -9), (30, -5), (44, -3), (44, 4), (30, 5), (14, 9)]), FOCINHO, (12, -10, 45, 10), k=0.45)
    out += f'<path d="M12,-7.4 Q26,-5.4 39,-2.8" stroke="#ffffff" stroke-width="1.1" fill="none" stroke-linecap="round" opacity="0.35"/>'
    for x in (18, 24, 30):                                           # ruguinhas do tubo
        out += f'<path d="M{x},{-5.6 + (x - 18) * 0.12:.2f} q-0.8,2.6 0,5.2" stroke="{PELO_D}" stroke-width="0.55" fill="none" opacity="0.45"/>'
    out += C.S(ellipse_d(-1, 8.6, 10, 4.2), shade(PELO, 0.14), (-12, 4, 10, 14), k=0.45)
    out += "</g>"
    out += C.S(ellipse_d(41, 0, 1.9, 2.0), NARIZ, (38.6, -2.4, 43.4, 2.4), k=0.4)
    out += f'<ellipse cx="41.4" cy="-0.6" rx="0.7" ry="0.5" fill="#8a7d80" opacity="0.8"/>'
    out += f'<ellipse cx="7.4" cy="2.6" rx="3.4" ry="2.0" fill="#e2806e" opacity="0.4"/>'
    out += boca(expr)
    out += f'<clipPath id="{cid}o"><path d="{C.smooth([(x, y - 1.5) for x, y in HEAD0])}"/></clipPath>'
    out += f'<g clip-path="url(#{cid}o)">{olho(expr, look)}</g>'
    out += "" if roupa.get("sem_orelha") else orelha(ear)
    out += roupa["cabeca"](col, helmet_dy, expr, ear)
    if expr in ("segura", "preso", "negado"):
        out += (f'<path d="M-11,-1 q-3.2,4.6 0,6.2 q3.2,-1.6 0,-6.2 Z" fill="#bfe9ff"/>'
                f'<ellipse cx="-11.7" cy="3.2" rx="0.7" ry="1.1" fill="#ffffff"/>')
    return f'<g transform="scale({HK:.4f})">{out}</g>'


def picareta(col=None):
    """Picareta de cabo comprido: origem na pegada da frente, +x para a cabeça (a 46). Cabo de madeira com a fita
    na cor do jogador nas pegadas; a cabeça de aço atravessa o cabo: BICO comprido e curvo de um lado (+y, o lado
    que bate quando gira para a frente) e a PÁ curta e larga do outro."""
    col = col or C.PLAYER[0]
    L = PONTA_PIC
    d = PEGA[0]
    out = f'<g transform="translate({d:.1f},0)">'
    out += C.S(f"M-30,-1.9 H{L + 3} V1.9 H-30 Z", MADEIRA, (-31, -3, L + 4, 3), k=0.4, dark=MADEIRA_D)
    out += f'<path d="M-30,0.9 H{L}" stroke="{MADEIRA_D}" stroke-width="1" opacity="0.5"/>'
    out += f'<ellipse cx="-30" cy="0" rx="1.4" ry="2.2" fill="{MADEIRA_D}"/>'
    for x0 in (-4.4 - d, -17.4 - d):                                  # fita das 2 pegadas, na cor do jogador
        out += f'<rect x="{x0}" y="-2.2" width="9" height="4.4" rx="1" fill="{col}"/>'
        out += "".join(f'<path d="M{x0 + 1 + i * 2.6:.1f},2 l1.6,-4" stroke="{shade(col, -0.3)}" stroke-width="0.8"/>'
                       for i in range(3))
    # cabeça: olho (luva de aço no cabo), bico para +y, pá para -y
    out += C.vol([(L - 3.6, -4.6), (L + 3.6, -4.6), (L + 3.6, 4.6), (L - 3.6, 4.6)], ACO_D, shade(ACO_D, -0.2), k=0.4,
                 off=(0, 1), closed_d=C.poly_d)
    bico = [(L - 2.8, 3.6), (L + 2.8, 3.6), (L + 2.2, 12), (L + 0.4, 20), (L - 2.6, 26.6), (L - 2.6, 19), (L - 3.0, 11)]
    out += C.vol(bico, ACO, ACO_D, k=0.42, off=(1.2, 0), closed_d=C.smooth)
    pa = [(L - 2.8, -3.6), (L + 2.8, -3.6), (L + 3.6, -10), (L + 5.4, -15.6), (L - 4.6, -15.6), (L - 3.6, -10)]
    out += C.vol(pa, ACO, ACO_D, k=0.42, off=(1.2, 0), closed_d=C.poly_d)
    out += f'<path d="M{L - 4.6},-15.4 H{L + 5.4}" stroke="{ACO_L}" stroke-width="1.4" stroke-linecap="round"/>'
    out += f'<path d="M{L - 1.6},5 Q{L - 1.2},15 {L - 2.2},23" stroke="#ffffff" stroke-width="0.9" fill="none" stroke-linecap="round" opacity="0.6"/>'
    out += f'<rect x="{L - 3.6}" y="-1.4" width="7.2" height="2.8" fill="#f2c230"/>'       # faixa de aviso no olho
    out += f'<path d="M{L - 2},-1.4 l-1.4,2.8 M{L + 1},-1.4 l-1.4,2.8" stroke="#2c2a2e" stroke-width="1.1"/>'
    return out + "</g>"


def mao(p, back=False, ang=0.0):
    """Luva sem dedo: a pulseira preta do tamanduá-bandeira no punho e as 2 garras compridas saindo da luva."""
    r = RIG["hand_r"] * 1.2
    a = math.radians(ang)
    c, s_ = math.cos(a), math.sin(a)
    q = lambda u, v: (p[0] + u * c - v * s_, p[1] + u * s_ + v * c)  # noqa: E731
    k0, k1 = q(-r * 2.5, 0), q(-r * 1.5, 0)
    cor = shade(FAIXA, 0.1) if back else FAIXA
    out = (f'<path d="M{k0[0]:.2f},{k0[1]:.2f} L{k1[0]:.2f},{k1[1]:.2f}" stroke="{cor}" stroke-width="{r * 1.45:.2f}" '
           f'stroke-linecap="round"/>')
    out += V.luva(p, back, ang)
    for v0 in (-2.0, 1.2):                                           # 2 garras curvas, escuras, de ponta clara
        pts = [q(r * 0.5, v0 - 1.3), q(r * 1.5, v0 - 0.9), q(r * 2.05, v0 + 1.6), q(r * 1.3, v0 + 1.1), q(r * 0.5, v0 + 1.1)]
        out += f'<path d="{C.smooth(pts)}" fill="{shade(GARRA_D, -0.1) if back else GARRA_D}"/>'
        t0, t1 = q(r * 1.55, v0 - 0.4), q(r * 1.95, v0 + 1.3)
        out += (f'<path d="M{t0[0]:.2f},{t0[1]:.2f} L{t1[0]:.2f},{t1[1]:.2f}" stroke="{GARRA}" stroke-width="0.9" '
                f'stroke-linecap="round" opacity="0.8"/>')
    return out


def rabo(pose, Tf, col):
    """O rabo-bandeira: grande, de pelo comprido caindo para baixo, saindo baixo das costas. pose["rabo"] = (meio,
    ponta) em coordenadas do mundo, como nos outros bichos."""
    base = Tf((-15, -6))
    lean = pose.get("lean", 0)
    if pose.get("rabo"):
        mid, tip = (tuple(q) for q in pose["rabo"])
    else:
        mid = C.add(base, C.rot((-14, -3), lean * 0.4))
        tip = C.add(base, C.rot((-30, 1), lean * 0.3))
    u = T._dir(base, tip)
    nx, ny = -u[1], u[0]                                   # normal (para baixo quando o rabo vai para trás)
    if ny < 0:
        nx, ny = -nx, -ny
    # silhueta de pluma: em cima uma curva lisa; embaixo o pelo comprido pendurado (bem cheio no meio), com
    # tufinhos pequenos na borda; os fios correm AO LONGO do rabo (fio atravessado lê como pena)
    cima, baixo = [], []
    n_ = 18
    for i in range(n_ + 1):
        t = i / n_
        p = _q(base, mid, tip, t)
        cima.append(C.add(p, (-nx * (3.6 * (1 - t) + 1.4), -ny * (3.6 * (1 - t) + 1.4))))
        h = 15 * math.sin(math.pi * min(1.0, t * 1.08)) ** 0.7 + 2.4 * (1 - t)
        h += (1.9, 0.1, 1.1, -0.4, 2.4, 0.5, 0.0, 1.5, -0.2)[i % 9] * (0.4 + t)
        baixo.append(C.add(p, (nx * h, ny * h)))
    pluma = cima + [C.add(tip, (-u[0] * 2.4, -u[1] * 2.4))] + baixo[::-1]
    out = C.vol(pluma, RABO, RABO_S, k=0.55, off=(1.2, -1.2), dark=RABO_D, closed_d=C.poly_d)
    for k_, op in ((0.25, 0.55), (0.55, 0.6), (0.8, 0.5)):              # fios ao longo do rabo
        pts = []
        for i in range(2, 17):
            t = i / n_
            p = _q(base, mid, tip, t)
            h = (15 * math.sin(math.pi * min(1.0, t * 1.08)) ** 0.7) * k_
            pts.append(C.add(p, (nx * h, ny * h)))
        out += (f'<path d="{C._linha(pts)}" stroke="{RABO_D}" stroke-width="0.8" fill="none" opacity="{op}" '
                f'stroke-dasharray="5 2.4"/>')
    a, b = _q(base, mid, tip, 0.15), _q(base, mid, tip, 0.8)
    out += (f'<path d="M{a[0] - nx * 2.6:.2f},{a[1] - ny * 2.6:.2f} L{b[0] - nx * 1.2:.2f},{b[1] - ny * 1.2:.2f}" stroke="{RABO_L}" '
            f'stroke-width="1.3" stroke-linecap="round" opacity="0.55"/>')
    return out


def _q(p0, c, p1, t):
    return ((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * c[0] + t * t * p1[0],
            (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * c[1] + t * t * p1[1])


# ---------------------------------------------------------------- ROUPAS DA OBRA (proposta de 2026-12-14)
WEB = T.WEB
BRIM, COURO, COURO_D = "#5d6a7a", "#8a5f37", "#6b4a2e"
CAQUI = "#b9a27a"


def _calca(hp, knee, end, col, side, cor, faixa_t=None, ate=1.0, joelho=None):
    a, b, w0, w1 = RIG["leg"]
    c = cor if side == "f" else shade(cor, -0.16)
    fim = T._lerp(knee, end, ate)
    pts = C.tube_pts(hp, knee, fim, w0 + 1.4, w1 + 1.4)
    out = C.vol(pts, c, shade(c, -0.2), k=0.55, off=(1.1, -1.0), closed_d=C.poly_d)
    if faixa_t is not None:
        t, seg = faixa_t
        p0, p1 = (hp, knee) if seg == "coxa" else (knee, fim)
        out += T._faixa(T._lerp(p0, p1, t), T._dir(p0, p1), w0 + 1.2,
                        C.STRIPE if side == "f" else shade(C.STRIPE, -0.15), 2.4)
    if joelho:                                                    # joelheira de couro (cava ajoelhado)
        u = T._dir(hp, knee)
        p = T._lerp(hp, knee, 0.92)
        jc = joelho if side == "f" else shade(joelho, -0.15)
        out += (f'<ellipse cx="{p[0]:.2f}" cy="{p[1]:.2f}" rx="{w0 * 0.46:.2f}" ry="{w0 * 0.38:.2f}" fill="{jc}" '
                f'transform="rotate({math.degrees(math.atan2(u[1], u[0])):.1f} {p[0]:.2f} {p[1]:.2f})"/>'
                + T._faixa(T._lerp(hp, knee, 0.6), u, w0 + 0.6, shade(jc, -0.2), 1.3)
                + T._fivela(T._lerp(hp, knee, 0.6), 1.3))
    return out


def calca_vala(hp, knee, end, col, side):
    """Valeteiro: calça de brim com joelheira de couro e faixa na canela."""
    return _calca(hp, knee, end, col, side, BRIM, (0.45, "canela"), joelho=COURO)


def calca_sinal(hp, knee, end, col, side):
    """Sinaleiro: calça de brim com faixa refletiva na coxa e na canela."""
    return (_calca(hp, knee, end, col, side, "#4f5b6b", (0.5, "coxa"))
            + T._faixa(T._lerp(knee, end, 0.5), T._dir(knee, end), RIG["leg"][3] + 1.2,
                       C.STRIPE if side == "f" else shade(C.STRIPE, -0.15), 2.4))


def calca_cargo(hp, knee, end, col, side):
    """Topógrafo: calça cargo caqui (bolso na coxa) com faixa na canela."""
    out = _calca(hp, knee, end, col, side, CAQUI, (0.5, "canela"), ate=0.9)
    u = T._dir(hp, knee)
    p = T._lerp(hp, knee, 0.5)
    c = shade(CAQUI, -0.12 if side == "f" else -0.26)
    return out + (f'<rect x="{p[0] - 3:.2f}" y="{p[1] - 3.4:.2f}" width="6" height="6.8" rx="1" fill="{c}" '
                  f'transform="rotate({math.degrees(math.atan2(u[1], u[0])) - 90:.1f} {p[0]:.2f} {p[1]:.2f})"/>')


def botina(p, ang, back=False):
    return T._bota(p, ang, back, T.BOTINA, T.BOTINA_B, T.BOTINA_S)


def botina_aco(p, ang, back=False):
    return T._bota(p, ang, back, T.BOTINA, T.BOTINA_B, T.BOTINA_S, biqueira=True)


def bota_preta(p, ang, back=False):
    return T._bota(p, ang, back, T.BORR, T.BORR_B, T.BORR_S, biqueira=True)


# --- cabeças (o crânio do tamanduá é pequeno: capacete menor, a aba avança sobre o tubo)
DOME = [(-14, -8.4), (-13.2, -16.4), (-7.6, -22.8), (1, -25), (9.4, -22.6), (13.8, -16.4), (14.2, -9.6), (0, -9.4)]


def _capacete(col, hdy, aba=True, rot=-6, aba_tras=False):
    hcd = shade(col, -0.3)
    out = f'<g transform="translate(-1,{hdy:.2f}) rotate({rot} 0 -10) translate(0,-9.6) scale(0.86) translate(0,9.6)">'
    out += C.cast([(-15, -10.4), (8, -11), (22, -10), (22, -8.4), (8, -8.8), (-15, -8.4)], HEAD0, off=(0, 0.6), op=0.18)
    out += C.vol(DOME, col, shade(col, -0.16), dark=hcd, off=(2.2, -2.4))
    out += f'<path d="M-5.6,-22 Q2.6,-26 10.4,-20.6" stroke="{shade(col, 0.28)}" stroke-width="2.4" fill="none" stroke-linecap="round"/>'
    if aba:
        x0 = -21 if aba_tras else -16.4
        aba_ = [(x0, -12.2), (0, -13), (14, -12.8), (22.4, -11.2), (22.8, -9), (14, -9.4), (0, -9.4), (x0, -9.2)]
        out += C.S(C.smooth(aba_), hcd, (x0 - 1, -14, 24, -8), k=0.45)
    out += f'<path d="M4.6,-23.6 Q11,-21.4 12.8,-16" stroke="#ffffff" stroke-width="1.3" fill="none" stroke-linecap="round" opacity="0.55"/>'
    return out, hcd


def capacete_vala(col, hdy, expr, ear=0.0):
    """Valeteiro: capacete de aba total (sol da vala), com a faixa refletiva em volta e o lenço no pescoço."""
    out, hcd = _capacete(col, hdy, aba_tras=True)
    out += f'<path d="M-13,-12.6 Q0,-15 13.6,-12.4" stroke="{C.STRIPE}" stroke-width="2.2" fill="none"/>'
    out += (f'<circle cx="-6" cy="-19" r="2.6" fill="#ffffff"/>'
            f'<path d="M-6,-20.6 V-17.4 M-7.6,-19 H-4.4" stroke="#2e9e55" stroke-width="1.2"/>')
    out += "</g>"
    # lenço de pescoço (na cor do jogador, mais escuro), com a ponta caindo
    lc = shade(col, -0.22)
    out += C.S(C.smooth([(-9, 8.6), (0, 11.6), (9, 11), (8, 14.6), (0, 15.6), (-9, 12.6)]), lc, (-10, 8, 10, 16), k=0.45)
    out += C.S(C.smooth([(-10.6, 10), (-6, 12), (-8.6, 19), (-12.6, 16.4)]), shade(lc, -0.1), (-13, 9, -5, 20), k=0.45)
    out += "".join(f'<circle cx="{x}" cy="{y}" r="0.7" fill="#ffffff" opacity="0.7"/>' for x, y in ((-4, 12.6), (2, 13.2), (6, 12.4)))
    return out


def capacete_apito(col, hdy, expr, ear=0.0):
    """Sinaleiro: capacete com 2 faixas refletivas e o APITO pendurado no pescoço."""
    out, hcd = _capacete(col, hdy, rot=-5)
    for y0 in (-15.6, -20):
        out += f'<path d="M-12.4,{y0 + 3} Q0,{y0 - 1} 12.6,{y0 + 3.4}" stroke="{C.STRIPE}" stroke-width="1.6" fill="none"/>'
    out += "</g>"
    out += f'<path d="M-6,9 Q2,16 10,10" stroke="#e24a3a" stroke-width="1.1" fill="none"/>'
    out += (f'<g transform="translate(4,15.4) rotate(14)"><rect x="-2.4" y="-1.6" width="6.4" height="3.4" rx="1.2" fill="{ACO}"/>'
            f'<circle cx="-1.6" cy="0.2" r="2.2" fill="{ACO}"/><circle cx="-1.6" cy="0.2" r="1" fill="{ACO_D}"/></g>')
    return out


def capacete_oculos(col, hdy, expr, ear=0.0):
    """Topógrafo: capacete e óculos escuros de sol (mira longe)."""
    out, hcd = _capacete(col, hdy, rot=-5)
    out += f'<path d="M-12.6,-13 Q0,-15.4 13,-12.6" stroke="{C.STRIPE}" stroke-width="1.8" fill="none"/>'
    out += "</g>"
    out += (f'<path d="M-9,-4.4 L-1,-4.8" stroke="{WEB}" stroke-width="1.3"/>'
            f'<path d="M-1.6,-8 Q3.6,-9.4 8.4,-7.4 Q8.6,-2.4 4.6,-1.2 Q-0.4,-1.4 -1.6,-4.8 Z" fill="#2c2f3a"/>'
            f'<path d="M0.4,-7 Q3,-7.8 5,-7" stroke="#8fd0f0" stroke-width="1" fill="none" stroke-linecap="round" opacity="0.8"/>')
    return out


# --- corpos (da faixa para baixo: a faixa do tamanduá fica à mostra no ombro)
def camiseta_vala(col, m):
    """Valeteiro: camiseta na cor do jogador (gola, costura), cinto de couro com a trena e o cantil."""
    cam = m(CAMISA)
    out = C.vol(cam, col, shade(col, -0.2), off=(2.2, -1.8))
    out += T._costura(m([(14.4, -16.6), (4, -17.4), (-6, -20.6), (-17.4, -26.4)]))
    out += T._costura(m([(14.4, -9), (13.8, -3), (9, 0.4)]))
    out += f'<path d="{C._linha(m(C._qpts((-19.6, -6.8), (-3, -2.6), (16, -5.6))))}" stroke="{COURO_D}" stroke-width="3.4" fill="none"/>'
    out += T._fivela(m([(13.4, -5.4)])[0], 1.7)
    tr = m([(2, -8.2), (9, -8.2), (9, -1.6), (2, -1.6)])                       # trena no cinto
    out += C.vol(tr, "#f2c230", "#c99a1e", k=0.4, off=(0.6, -0.6), closed_d=C.poly_d)
    cx, cy = m([(5.5, -4.9)])[0]
    out += f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="1.6" fill="{WEB}"/>'
    ct = m([(-17.6, -9.4), (-10.6, -9.4), (-10.2, 1), (-14, 2.6), (-18, 1)])    # cantil de lona
    out += C.vol(ct, "#7e8a5a", "#5f6b40", k=0.45, off=(0.8, -0.8), closed_d=C.poly_d)
    out += f'<path d="{C.poly_d(m([(-15.4, -11.8), (-12.6, -11.8), (-12.6, -9.4), (-15.4, -9.4)]))}" fill="{ACO}"/>'
    return out


def jaqueta_sinal(col, m):
    """Sinaleiro: camisa na cor do jogador, cinto refletivo e as 2 BANDEIRINHAS (vermelha e verde) no bolso de trás."""
    out = ""
    for cor, d in (("#2e9e55", 0), ("#e24a3a", 4)):                          # bandeirinhas atrás (saem do bolso)
        pau = m([(-17 + d, -4), (-22 + d, -24)])
        out += f'<path d="{C._linha(pau)}" stroke="{MADEIRA_D}" stroke-width="1.2" stroke-linecap="round"/>'
        bd = m([(-22 + d, -24), (-30 + d, -22), (-29 + d, -16), (-21 + d, -18)])
        out += f'<path d="{C.poly_d(bd)}" fill="{cor}"/>'
    cam = m(CAMISA)
    out += C.vol(cam, col, shade(col, -0.2), off=(2.2, -1.8))
    out += T._costura(m([(14.4, -16.6), (4, -17.4), (-6, -20.6), (-17.4, -26.4)]))
    bx, by = m([(10.6, -15.4)])[0]                                            # bolso com a caneta
    out += (f'<rect x="{bx - 3:.2f}" y="{by - 2:.2f}" width="6" height="5.4" rx="1" fill="{shade(col, -0.2)}"/>'
            f'<path d="M{bx + 1:.2f},{by - 4:.2f} v3" stroke="#e24a3a" stroke-width="1.2" stroke-linecap="round"/>')
    for i in range(3):                                                         # botões
        p = m([(14.6 - i * 0.6, -18 + i * 5.4)])[0]
        out += f'<circle cx="{p[0]:.2f}" cy="{p[1]:.2f}" r="0.7" fill="{shade(col, 0.35)}"/>'
    out += f'<path d="{C._linha(m(C._qpts((-19.6, -6.8), (-3, -2.6), (16, -5.6))))}" stroke="{C.STRIPE}" stroke-width="2.8" fill="none"/>'
    out += T._fivela(m([(13.4, -5.4)])[0], 1.6)
    rq = m([(-8, -10), (-3.6, -10), (-3.6, 2), (-8, 2)])                       # raquete PARE/SIGA no cinto
    out += f'<path d="{C.poly_d(m([(-6.4, -10), (-5.2, -10), (-5.2, -14), (-6.4, -14)]))}" fill="{WEB}"/>'
    out += C.vol(rq, "#e24a3a", "#b8382c", k=0.4, off=(0.6, -0.6), closed_d=C.poly_d)
    cx, cy = m([(-5.8, -4)])[0]
    out += f'<rect x="{cx - 1.6:.2f}" y="{cy - 0.6:.2f}" width="3.2" height="1.2" fill="#ffffff"/>'
    return out


def polo_topo(col, m):
    """Topógrafo: camisa polo na cor do jogador, rádio no cinto (antena) e a trena grande de fita."""
    cam = m(CAMISA)
    out = C.vol(cam, col, shade(col, -0.2), off=(2.2, -1.8))
    gola = m([(15.8, -18.4), (8, -18.8), (9.6, -15.4), (15.6, -16)])
    out += f'<path d="{C.poly_d(gola)}" fill="{shade(col, -0.25)}"/>'
    out += T._costura(m([(-19, -14), (-6, -11.4), (14.6, -12)]))
    out += f'<path d="{C._linha(m(C._qpts((-19.6, -6.8), (-3, -2.6), (16, -5.6))))}" stroke="{WEB}" stroke-width="3" fill="none"/>'
    out += T._fivela(m([(13.4, -5.4)])[0], 1.6)
    rd = m([(4, -11), (9.4, -11), (9.4, 0), (4, 0)])                           # rádio comunicador
    out += C.vol(rd, WEB, "#25222a", k=0.4, off=(0.6, -0.6), closed_d=C.poly_d)
    an = m([(5.2, -11), (5.2, -19)])
    out += f'<path d="{C._linha(an)}" stroke="{WEB}" stroke-width="1.2" stroke-linecap="round"/>'
    lx, ly = m([(7.8, -9)])[0]
    out += f'<circle cx="{lx:.2f}" cy="{ly:.2f}" r="0.8" fill="#7fe07a"/>'
    tr = m([(-16.4, -10.4), (-8.6, -10.4), (-8.6, -2.6), (-16.4, -2.6)])     # trena de fita grande
    out += C.vol(tr, "#f2c230", "#c99a1e", k=0.4, off=(0.6, -0.6), closed_d=C.poly_d)
    cx, cy = m([(-12.5, -6.5)])[0]
    out += f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="2.2" fill="{WEB}"/><circle cx="{cx:.2f}" cy="{cy:.2f}" r="0.8" fill="#f2c230"/>'
    return out


ROUPAS = {
    "valeteiro": {"cabeca": capacete_vala, "corpo": camiseta_vala, "estilo": {"pe": botina, "perna": calca_vala}},
    "sinaleiro": {"cabeca": capacete_apito, "corpo": jaqueta_sinal, "estilo": {"pe": bota_preta, "perna": calca_sinal}},
    "topografo": {"cabeca": capacete_oculos, "corpo": polo_topo, "estilo": {"pe": botina_aco, "perna": calca_cargo}},
}
ROUPA = ["topografo"]          # escolhida pelo usuário em 2026-12-14 ("C")

TROCA = {"TORSO": TORSO, "HEAD": HEAD, "RIG": RIG, "GRIPS": GRIPS, "FUR": FUR, "FUR_S": FUR_S, "FUR_D": FUR_D,
         "FUR_B": FUR_B, "FUR_BS": FUR_BS, "head_svg": head_svg, "torso_svg": torso_svg, "tool_svg": picareta}
ESTILO = {"mao": mao, "pe": botina, "rabo": rabo}


@contextmanager
def vestido():
    """Dentro do with, capivara.draw desenha o tamanduá (troca as formas e as cores; o esqueleto é o mesmo)."""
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
RABO_PARADO = ((-30, -21), (-45, -9))
POSES = {
    "parado": {"lean": 6, "tool": (18, -52, 72), "tool_back": True, "feet": [(-8, 0, 0), (9, 0, 0)], "ear": 0, "rabo": RABO_PARADO},
    "corre_contato": {"lean": 16, "dy": 1, "head": -6, "tool": (14, -36, -150), "swap": True, "tool_back": True,
                      "feet": [(-15, -1, 28), (17, 0, -14)], "ear": -16, "rabo": ((-36, -26), (-56, -24))},
    "corre_passagem": {"lean": 13, "dy": -3, "head": -6, "tool": (14, -40, -150), "swap": True, "tool_back": True,
                       "feet": [(-8, -13, 55), (2, 0, 0)], "ear": -10, "rabo": ((-36, -30), (-56, -30))},
    "pulo": {"air": -30, "sq": 1.1, "lean": 6, "tool": (8, -50, -116), "tool_back": True,
             "feet": [(-6, -1, 40), (4, 0, 25)], "face": "esforco", "ear": -18, "rabo": ((-32, -10), (-46, 2))},
    "queda": {"air": -40, "lean": -6, "sq": 1.03, "head": 6, "tool": (-2, -54, -128), "tool_back": True, "free": "f",
              "hand_free": (26, -44), "feet": [(-10, -6, -20), (11, -9, 25)], "look": (0.9, 2.1), "helmet_dy": -3,
              "ear": 26, "rabo": ((-30, -40), (-42, -56))},
    "pouso": {"sq": 0.8, "dy": 6, "lean": 10, "tool": (18, -26, 30), "feet": [(-12, 0, 0), (13, 0, 0)],
              "face": "esforco", "ear": 18, "rabo": ((-34, -10), (-52, -2)),
              "fx": [("poeira", -12, 0, 0.8), ("poeira", 14, 0, 0.8)]},
    "rapido": {"lean": 14, "tool": (26, -40, 2), "pega": 17, "feet": [(-13, 0, 10), (15, 0, 0)], "face": "esforco", "ear": 10,
               "rabo": ((-36, -22), (-54, -18)), "fx_b": [("linhas", 26, -46, 3, 14)], "fx": [("estrela", 96, -30, 8)]},
    "pesado_prep": {"lean": -12, "sq": 1.05, "tool": (-6, -50, 210), "tool_back": True,
                    "feet": [(-13, 0, 0), (12, 0, 0)], "face": "forca", "ear": -12, "rabo": ((-34, -14), (-50, -6))},
    "pesado_golpe": {"lean": 24, "sq": 0.86, "dy": 5, "tool": (28, -32, 20), "feet": [(-14, 0, 15), (15, 0, 0)],
                     "face": "grito", "ear": 18, "helmet_dy": -2, "rabo": ((-36, -30), (-54, -34)),
                     "fx_b": [("arco", 4, -46, 72, -150, 25, 9)],
                     "fx": [("estrela", 76, -6, 14), ("pedras", 78, 0), ("poeira", 76, 0, 1.0)]},
    # esquiva própria (proposta): agacha e se cobre com o rabo-bandeira, como o tamanduá dorme, escorregando para trás
    "esquiva": {"lean": 16, "dy": 9, "sq": 0.84, "head": 26, "dx": -4, "tool": (14, -32, 2), "feet": [(-12, 0, 0), (12, 0, 0)],
                "face": "esquiva", "ear": -20, "rabo_frente": True, "rabo": ((-14, -84), (34, -62)),
                "fx_b": [("linhas", 34, -30, 4, 18)], "fx": [("poeira", 20, 0, 0.8)]},
}
NOMES_POSE = {"rapido": "golpe rápido: fisgada", "esquiva": "esquiva: se cobre com o rabo"}


def draw(pose, col, expr=None):
    PEGA[0] = min(17.0, pose.get("pega", 0.0))          # o cabo vai de -30 a +52: as mãos (0 e -13) ficam nele
    with vestido():
        if not pose.get("rabo_frente"):
            return C.draw(pose, col, expr)
        C.ESTILO.pop("rabo")                     # o rabo vai POR CIMA do corpo (o cobertor do tamanduá)
        corpo = C.draw(pose, col, expr)
        sq = pose.get("sq", 1.0)
        sx, sy, lean = 1 / sq ** 0.5, sq ** 0.5, pose.get("lean", 0)
        hip = (pose.get("dx", 0), -RIG["hip_h"] + pose.get("dy", 0))
        Tf = lambda q: C.add(C.rot((q[0] * sx, q[1] * sy), lean), hip)  # noqa: E731
        air = pose.get("air", 0)
        cobre = f'<g transform="translate(0,{air})">{rabo(pose, Tf, col)}</g>'
        fx = C.fx_draw(pose.get("fx", []), air)
        return corpo[:len(corpo) - len(fx)] + cobre + fx if fx and corpo.endswith(fx) else corpo + cobre


def cabeca(col, expr, x, y, k):
    with vestido():
        h = C.head_svg(col, expr)
    return f'<g transform="translate({x},{y}) scale({k})" filter="url(#adesivo)">{h}</g>'


def boneco(pose, col, x, y, k, expr=None):
    return f'<g transform="translate({x},{y}) scale({k})" filter="url(#adesivo)">{draw(pose, col, expr)}</g>'


def _defs():
    from papel import rough
    import piloto as P
    return rough(seed=8, scale=0.7, freq=0.08) + V.filtros(C.PLAYER) + (
        f'<style>@font-face{{font-family:"Fredoka";src:url(data:font/woff2;base64,{P.FONTE}) format("woff2");}}</style>')


def teste():
    """Folha rápida para conferir o desenho: as 3 roupas paradas, grandes, e 3 poses."""
    from svg import doc
    W, H = 1700, 640
    salvo = ROUPA[0]
    b = [f'<rect width="{W}" height="{H}" fill="#a9e4ec"/>']
    for i, r in enumerate(ROUPAS):
        ROUPA[0] = r
        b.append(boneco(POSES["parado"], C.PLAYER[0], 230 + i * 330, 580, 4.6))
    ROUPA[0] = salvo
    b.append(boneco(POSES["corre_contato"], C.PLAYER[1], 1170, 580, 3.0))
    b.append(boneco(POSES["pesado_golpe"], C.PLAYER[2], 1420, 580, 3.0))
    b.append(cabeca(C.PLAYER[3], "grito", 1500, 140, 2.4))
    b.append(boneco(POSES["esquiva"], C.PLAYER[3], 1170, 300, 2.6))
    b.append(boneco(POSES["pulo"], C.PLAYER[0], 1350, 300, 2.0))
    return doc(W, H, f'<g filter="url(#rough)">{"".join(b)}</g>', _defs()), W, H


OPCOES = [("valeteiro", "A · VALETEIRO", True, [
              "Cava a vala da obra: a picareta é a",
              "  ferramenta dele (e cava formigueiro).",
              "• Capacete de aba total com faixa",
              "  refletiva e adesivo de segurança.",
              "• Lenço no pescoço; camiseta com",
              "  costuras; cinto de couro com a trena",
              "  e o cantil de lona.",
              "• Calça de brim com joelheira de couro",
              "  e faixa na canela; botina."]),
          ("sinaleiro", "B · SINALEIRO", False, [
              "O tamanduá-BANDEIRA sinaliza o",
              "  guindaste: manda parar e seguir.",
              "• Capacete com 2 faixas refletivas e",
              "  o apito no pescoço.",
              "• Camisa com bolso e caneta, cinto",
              "  refletivo, raquete PARE/SIGA e as",
              "  2 bandeirinhas no bolso de trás.",
              "• Calça com faixa na coxa e na canela;",
              "  bota preta de bico de aço."]),
          ("topografo", "C · TOPÓGRAFO", False, [
              "Mede a obra de longe (o longo",
              "  alcance dele).",
              "• Capacete com faixa e óculos escuros",
              "  de sol.",
              "• Camisa polo com gola; rádio no cinto",
              "  (com antena) e a trena de fita.",
              "• Calça cargo caqui com bolso na coxa",
              "  e faixa; botina de bico de aço."])]


def roupas():
    """Prancha das 3 roupas da OBRA do tamanduá (proposta): python3 tamandua.py roupas."""
    from svg import doc
    import ariranha as AR
    W, H = 1920, 1830
    salvo = ROUPA[0]
    lb, card, tb = C.label, C.card, C.text_block
    az = "#2a4a58"
    chao = lambda x0, x1, y, w=5: f'<path d="M{x0},{y} H{x1}" stroke="#7fb8c4" stroke-width="{w}" stroke-linecap="round"/>'  # noqa: E731
    b = [f'<rect width="{W}" height="{H}" fill="#a9e4ec"/>',
         lb(W / 2, 62, "TAMANDUÁ-BANDEIRA — 3 roupas DA OBRA (a escolher)", 44),
         lb(W / 2, 100, "O LONGO ALCANCE do elenco: focinho em tubo, faixa no ombro, garras, rabo-bandeira e a picareta de "
            "cabo comprido.", 22, az, weight=500),
         lb(W / 2, 128, "Igual para todos: proteção de cabeça, luva e bota de obra, faixa refletiva e a cor do jogador grande.",
            22, az, weight=500)]
    b.append(card(30, 150, 360, 1440))
    b.append(lb(210, 192, "JÁ APROVADOS", 28, az))
    b.append(lb(210, 222, "capivara · ariranha · tatu", 20, az, weight=500))
    b.append(chao(50, 370, 600))
    b.append(T.capi(C.POSES["parado"], C.PLAYER[0], 85, 600, 1.6))
    b.append(T.ari(AR.POSES["parado"], C.PLAYER[2], 200, 600, 1.6))
    b.append(T.boneco(T.POSES["parado"], C.PLAYER[1], 310, 600, 1.6))
    b.append(chao(50, 370, 840))
    b.append(T.capi(C.POSES["corre_contato"], C.PLAYER[0], 85, 840, 1.35))
    b.append(T.ari(AR.POSES["corre_contato"], C.PLAYER[2], 200, 840, 1.35))
    b.append(T.boneco(T.POSES["corre_contato"], C.PLAYER[1], 315, 840, 1.35))
    b.append(lb(210, 872, "correndo", 20, az, weight=500))
    b.append(lb(210, 960, "O QUE FAZ LER \"TAMANDUÁ\"", 22, az))
    b.append(tb(56, 1000, ["• o focinho comprido em tubo,", "  com o narizinho na ponta",
                           "• a faixa preta de borda branca", "  que sobe da garganta ao ombro",
                           "• o braço claro com a pulseira", "  preta e as 2 garras",
                           "• o rabo-bandeira de pelo", "  comprido",
                           "• gritando, a língua comprida"], 19))
    for i, (r, nome, rec, notas) in enumerate(OPCOES):
        x0 = 410 + i * 500
        cx = x0 + 240
        ROUPA[0] = r
        b.append(card(x0, 150, 480, 1440))
        b.append(lb(cx, 192, nome, 27, "#1d6b52" if rec else az))
        if rec:
            b.append(lb(cx, 222, "★ recomendo", 20, "#1d6b52"))
        b.append(chao(x0 + 30, x0 + 450, 640))
        b.append(boneco(POSES["parado"], C.PLAYER[0], cx - 45, 640, 3.5))
        b.append(chao(x0 + 30, x0 + 450, 880))
        b.append(boneco(POSES["corre_contato"], C.PLAYER[0], x0 + 120, 880, 1.7))
        b.append(boneco(POSES["pesado_golpe"], C.PLAYER[0], x0 + 300, 880, 1.7))
        b.append(lb(cx, 912, "corre · pesado", 20, az, weight=500))
        b.append(chao(x0 + 30, x0 + 450, 1070))
        for j in range(4):
            b.append(boneco(POSES["parado"], C.PLAYER[j], x0 + 85 + j * 102, 1070, 1.1))
        b.append(lb(cx, 1100, "4 jogadores", 20, az, weight=500))
        b.append(f'<rect x="{x0 + 30}" y="1235" width="420" height="34" fill="#d9c7a6"/>')
        b.append(C.crate(x0 + 40, 1235))
        b.append(T.capi(C.POSES["parado"], C.PLAYER[0], x0 + 160, 1235, 1.0))
        b.append(T.ari(AR.POSES["parado"], C.PLAYER[2], x0 + 225, 1235, 1.0))
        b.append(T.boneco(T.POSES["parado"], C.PLAYER[1], x0 + 290, 1235, 1.0))
        b.append(boneco(POSES["parado"], C.PLAYER[3], x0 + 375, 1235, 1.0))
        b.append(lb(cx, 1295, "tamanho de jogo (1×): capivara, ariranha, tatu, tamanduá", 17, az, weight=500))
        b.append(tb(x0 + 26, 1335, [n for n in notas if n], 18))
    ROUPA[0] = salvo
    b.append(card(30, 1610, 1860, 200))
    b.append(lb(60, 1652, "RECOMENDO A · VALETEIRO", 24, "#1d6b52", "start"))
    b.append(tb(60, 1688, [
        "• A picareta é a ferramenta de quem cava vala, e o tamanduá cava (o ▼ do kit é o Formigueiro). O lenço e o capacete de aba",
        "  total deixam a faixa do ombro e o focinho à mostra; a cor do jogador vai no capacete, no lenço, na camiseta e na fita do cabo.",
        "• Nas 3: nenhum colete de 2 faixas (o da capivara continua só dela); a faixa preta do tamanduá aparece no ombro.",
        "• Dá para misturar: por exemplo, o capacete de A com o apito e as bandeirinhas de B."], 19))
    return doc(W, H, f'<g filter="url(#rough)">{"".join(b)}</g>', _defs()), W, H


def prancha():
    """Prancha de design do tamanduá topógrafo (roupa escolhida): python3 tamandua.py prancha → tamandua_prancha.png."""
    from svg import doc
    import ariranha as AR
    W, H = 1920, 2085
    lb, card, tb = C.label, C.card, C.text_block
    az = "#2a4a58"
    hb = lambda x, y, k: (f'<rect x="{x - 24 * k:.1f}" y="{y - 72 * k:.1f}" width="{48 * k:.1f}" height="{72 * k:.1f}" '  # noqa: E731
                          f'fill="none" stroke="{INK}" stroke-width="2" stroke-dasharray="6 5"/>')
    b = [f'<rect width="{W}" height="{H}" fill="#a9e4ec"/>',
         lb(W / 2, 62, "TAMANDUÁ-BANDEIRA — topógrafo (estilo C \"adesivo\")", 44),
         lb(W / 2, 100, "O LONGO ALCANCE do elenco: focinho em tubo, picareta de cabo comprido nas 2 mãos. Mesmo esqueleto, "
            "mesmos botões e mesma hitbox 48×72 da capivara.", 22, az, weight=500)]
    # A. herói
    b.append(card(30, 130, 700, 620))
    b.append(lb(380, 172, "PARADO (apoiado na picareta)", 26, az))
    gx, gy, k = 330, 700, 4.6
    b.append(f'<path d="M60,{gy} H700" stroke="#7fb8c4" stroke-width="6" stroke-linecap="round"/>')
    b.append(boneco(POSES["parado"], C.PLAYER[0], gx, gy, k))
    top = gy - 92 * k
    b.append(f'<path d="M680,{gy} V{top}" stroke="{INK}" stroke-width="3"/><path d="M668,{gy} h24 M668,{top} h24" '
             f'stroke="{INK}" stroke-width="3"/>')
    b.append(lb(660, top - 10, "≈ 92 px", 22, INK, "middle"))
    # B. rostos
    b.append(card(750, 130, 1140, 620))
    b.append(lb(1320, 172, "ROSTOS (mesmo olhão da capivara; trocam com a ação)", 26, az))
    exprs = [("normal", "normal"), ("piscar", "piscar"), ("esforco", "esforço"), ("susto", "susto"),
             ("grito", "grito (a língua)"), ("apanha", "apanhou"), ("tonto", "tonto"), ("eliminado", "eliminado")]
    for i, (e, nm) in enumerate(exprs):
        x, y = 830 + (i % 4) * 270, 350 + (i // 4) * 265
        b.append(cabeca(C.PLAYER[0], e, x, y, 3.0))
        b.append(lb(x + 55, y + 88, nm, 24))
    # C. poses
    b.append(card(30, 770, 1860, 745))
    b.append(lb(W / 2, 812, "POSES-CHAVE (base das animações)", 26, az))
    rotulos = []
    for i, (key, nm) in enumerate(C.POSE_NAMES):
        cx, gy = 165 + (i % 5) * 375, 1150 + (i // 5) * 310
        b.append(f'<path d="M{cx - 135},{gy} H{cx + 185}" stroke="#7fb8c4" stroke-width="5" stroke-linecap="round"/>')
        b.append(boneco(POSES[key], C.PLAYER[0], cx, gy, 2.3))
        rotulos.append(lb(cx + 25, gy + 36, NOMES_POSE.get(key, nm), 23))
    b += rotulos                                     # por cima do arco do pesado
    # D. 4 jogadores · lado a lado · tamanho de jogo
    b.append(card(30, 1535, 640, 310))
    b.append(lb(350, 1577, "4 JOGADORES (capacete, camisa e fita do cabo)", 24, az))
    for i in range(4):
        cx = 115 + i * 150
        b.append(f'<path d="M{cx - 70},1805 H{cx + 80}" stroke="#7fb8c4" stroke-width="5" stroke-linecap="round"/>')
        b.append(boneco(POSES["parado"], C.PLAYER[i], cx, 1805, 1.45))
    b.append(card(690, 1535, 520, 310))
    b.append(lb(950, 1577, "LADO A LADO (1,4×) · tracejado = hitbox", 24, az))
    b.append('<path d="M710,1805 H1190" stroke="#7fb8c4" stroke-width="5" stroke-linecap="round"/>')
    for x, d, nm in ((760, "capi", "capivara"), (870, "ari", "ariranha"), (980, "tatu", "tatu"), (1105, "tam", "tamanduá")):
        if d == "capi":
            b.append(T.capi(C.POSES["parado"], C.PLAYER[0], x, 1805, 1.4))
        elif d == "ari":
            b.append(T.ari(AR.POSES["parado"], C.PLAYER[2], x, 1805, 1.4))
        elif d == "tatu":
            b.append(T.boneco(T.POSES["parado"], C.PLAYER[1], x, 1805, 1.4))
        else:
            b.append(boneco(POSES["parado"], C.PLAYER[3], x, 1805, 1.4))
        b.append(hb(x, 1805, 1.4))
        b.append(lb(x, 1835, nm, 20, az))
    b.append(card(1230, 1535, 660, 310))
    b.append(lb(1560, 1577, "TAMANHO DE JOGO (1×): caixote 64 px", 24, az))
    b.append('<rect x="1250" y="1755" width="620" height="60" fill="#d9c7a6"/>')
    b.append(C.crate(1270, 1755))
    b.append(T.capi(C.POSES["parado"], C.PLAYER[0], 1380, 1755, 1.0))
    b.append(T.ari(AR.POSES["parado"], C.PLAYER[2], 1445, 1755, 1.0))
    b.append(T.boneco(T.POSES["parado"], C.PLAYER[1], 1515, 1755, 1.0))
    b.append(boneco(POSES["parado"], C.PLAYER[3], 1600, 1755, 1.0))
    b.append(hb(1600, 1755, 1.0))
    b.append(boneco(POSES["pesado_golpe"], C.PLAYER[3], 1720, 1755, 1.0))
    b.append(boneco(POSES["esquiva"], C.PLAYER[0], 1835, 1755, 1.0))
    # E. notas
    b.append(card(30, 1865, 1860, 200))
    b.append(lb(60, 1907, "TOPÓGRAFO (roupa escolhida)", 24, "#1d6b52", "start"))
    b.append(tb(60, 1941, [
        "• Focinho em tubo, faixa preta no ombro, braço claro com pulseira e garras, rabo-bandeira: lê \"tamanduá\" de longe.",
        "• Capacete com faixa e óculos escuros; polo com gola, rádio e trena no cinto; calça cargo; botina de bico de aço.",
        "• Picareta de cabo comprido (fita na cor): o alcance dele. O golpe rápido é a Fisgada, de longe.",
        "• Esquiva própria (proposta): agacha e se cobre com o rabo-bandeira, como o tamanduá dorme, e escorrega para trás."], 19))
    b.append(lb(1250, 1907, "AINDA EM ABERTO", 24, az, "start"))
    b.append(tb(1250, 1941, [
        "1. Esquiva \"se cobre com o rabo\": aprova?",
        "2. Colete da ariranha igual ao da capivara:",
        "    trocar a faixa para o arnês dela?",
        "3. Nomes: a decidir."], 19))
    return doc(W, H, f'<g filter="url(#rough)">{"".join(b)}</g>', _defs()), W, H


if __name__ == "__main__":
    from svg import queue, render_all
    if "prancha" in sys.argv[1:]:
        svg, W, H = prancha()
        queue(svg, f"{C.SRC}/tamandua_prancha.svg", f"{C.OUT}/tamandua_prancha.png", W, H, 1)
    elif "teste" in sys.argv[1:]:
        svg, W, H = teste()
        t = os.environ.get("TAMANDUA_TESTE", "/tmp/tamandua_teste")
        queue(svg, t + ".svg", t + ".png", W, H, 1)
    else:
        svg, W, H = roupas()
        queue(svg, f"{C.SRC}/tamandua_roupas.svg", f"{C.OUT}/tamandua_roupas.png", W, H, 1)
    print("prancha:", render_all())
