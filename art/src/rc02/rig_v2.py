"""RC02 — BONECO NOVO dos robôs (conceito, não está no jogo): corpo em SEGMENTOS com JUNTAS de verdade (pescoço, ombro,
cotovelo, punho, cintura, quadril, joelho, tornozelo), placas na cor do jogador sobre juntas mecânicas cinza (direção da
ref7_usuario_robo_blindado.jpg, traduzida para papel e giz: sem contorno, sombra de um lado, textura de giz).
Pose = posição da bacia, inclinação da coluna/peito/cabeça, alvo de cada pé (pernas por cinemática inversa: o pé PLANTA)
e a ferramenta (pega + ângulo; as duas mãos vão até ela por cinemática inversa). Coordenadas: chão em y=0, frente = +x.
"""
import math
import os
import sys

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, ".."))
from svg import shade  # noqa: E402

INK = "#2a1a2e"
JUNTA, JUNTA_D = "#8f96a2", "#5d6470"
CHASSI = "#4a505c"
SOLA = "#f08a3d"
HAZ_Y = "#f2c84b"
OLHO = "#ffb43a"


def rot(p, a):
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    return (p[0] * c - p[1] * s, p[0] * s + p[1] * c)


def add(a, b):
    return (a[0] + b[0], a[1] + b[1])


def ik(root, tgt, a, b, bend):
    """Duas barras (a, b) de root até tgt; bend = +1/-1 escolhe o lado do cotovelo/joelho. Devolve (junta, ponta)."""
    dx, dy = tgt[0] - root[0], tgt[1] - root[1]
    d = max(min(math.hypot(dx, dy), a + b - 0.01), abs(a - b) + 0.01)
    ang = math.atan2(dy, dx)
    cos_a = (a * a + d * d - b * b) / (2 * a * d)
    k = math.acos(max(-1.0, min(1.0, cos_a))) * bend
    j = (root[0] + math.cos(ang - k) * a, root[1] + math.sin(ang - k) * a)
    e = (root[0] + math.cos(ang) * d, root[1] + math.sin(ang) * d)
    return j, e


def _quad(p0, p1, w0, w1, cor, k=1.0, sombra=True, brilho=True):
    """Placa de membro (trapézio arredondado) de p0 a p1, com sombra num lado e risco de brilho no outro."""
    ang = math.atan2(p1[1] - p0[1], p1[0] - p0[0])
    nx, ny = -math.sin(ang), math.cos(ang)
    a = (p0[0] + nx * w0 / 2, p0[1] + ny * w0 / 2)
    b = (p1[0] + nx * w1 / 2, p1[1] + ny * w1 / 2)
    c = (p1[0] - nx * w1 / 2, p1[1] - ny * w1 / 2)
    d = (p0[0] - nx * w0 / 2, p0[1] - ny * w0 / 2)
    r = min(w0, w1) * 0.45
    o = f'<path d="M{a[0]:.1f},{a[1]:.1f} L{b[0]:.1f},{b[1]:.1f} Q{p1[0] + math.cos(ang) * r:.1f},{p1[1] + math.sin(ang) * r:.1f} {c[0]:.1f},{c[1]:.1f} L{d[0]:.1f},{d[1]:.1f} Q{p0[0] - math.cos(ang) * r:.1f},{p0[1] - math.sin(ang) * r:.1f} {a[0]:.1f},{a[1]:.1f} Z" fill="{cor}"/>'
    if sombra:   # sombra chapada do lado de baixo/trás
        s0 = (d[0] + nx * w0 * 0.28, d[1] + ny * w0 * 0.28)
        s1 = (c[0] + nx * w1 * 0.28, c[1] + ny * w1 * 0.28)
        o += f'<path d="M{d[0]:.1f},{d[1]:.1f} L{c[0]:.1f},{c[1]:.1f} L{s1[0]:.1f},{s1[1]:.1f} L{s0[0]:.1f},{s0[1]:.1f} Z" fill="{shade(cor, -0.22)}"/>'
    if brilho:
        h0 = (a[0] - nx * w0 * 0.18, a[1] - ny * w0 * 0.18)
        h1 = (b[0] - nx * w1 * 0.18, b[1] - ny * w1 * 0.18)
        o += f'<path d="M{h0[0] + math.cos(ang) * 4:.1f},{h0[1] + math.sin(ang) * 4:.1f} L{h1[0] - math.cos(ang) * 4:.1f},{h1[1] - math.sin(ang) * 4:.1f}" stroke="{shade(cor, 0.28)}" stroke-width="2.2" stroke-linecap="round" opacity="0.9"/>'
    return o


def _junta(p, r, cor=JUNTA):
    return (f'<circle cx="{p[0]:.1f}" cy="{p[1]:.1f}" r="{r:.1f}" fill="{cor}"/>'
            f'<path d="M{p[0] - r * 0.7:.1f},{p[1] + r * 0.35:.1f} A{r:.1f},{r:.1f} 0 0 0 {p[0] + r * 0.7:.1f},{p[1] + r * 0.35:.1f}" stroke="{JUNTA_D}" stroke-width="{r * 0.35:.1f}" fill="none"/>'
            f'<circle cx="{p[0]:.1f}" cy="{p[1]:.1f}" r="{r * 0.28:.1f}" fill="{JUNTA_D}"/>')


def _pistao(p0, p1, w):
    return f'<path d="M{p0[0]:.1f},{p0[1]:.1f} L{p1[0]:.1f},{p1[1]:.1f}" stroke="{CHASSI}" stroke-width="{w:.1f}" stroke-linecap="round"/>'


# ------------------------------------------------------------------ desenhos por personagem
MODELOS = {
    "marretao": dict(nome="MARRETÃO", coxa=30, canela=30, pe=30, calcanhar=10, bacia=(40, 20), abdome=12, peito=(64, 54),
                     pescoco=6, cabeca=(42, 40), braco=30, antebraco=30, punho=14, ombro_dx=8, larg_coxa=(24, 19), larg_canela=(20, 17),
                     larg_braco=(19, 16), larg_ante=(19, 22), bota=(44, 20), numero="01", estilo="blindado"),
    "guindaste": dict(nome="GUINDASTE", coxa=38, canela=40, pe=26, calcanhar=9, bacia=(30, 16), abdome=18, peito=(44, 40),
                      pescoco=12, cabeca=(44, 36), braco=36, antebraco=36, punho=11, ombro_dx=4, larg_coxa=(15, 13), larg_canela=(13, 11),
                      larg_braco=(11, 10), larg_ante=(12, 13), bota=(32, 14), numero="02", estilo="treliça"),
}


def _bota(tornozelo, ang, m, cor, fundo=False):
    """Bota grande com sola laranja; o calcanhar fica embaixo do tornozelo, a ponta para a frente."""
    L, h = m["bota"]
    c = shade(cor, -0.35) if fundo else cor
    p = [(-m["calcanhar"], -2), (L - m["calcanhar"], -2), (L - m["calcanhar"] + 4, h * 0.55), (L - m["calcanhar"] - 6, h * 0.9),
         (-m["calcanhar"] + 2, h * 0.9), (-m["calcanhar"] - 3, h * 0.4)]
    pts = [add(tornozelo, rot((x, y - h * 0.25), ang)) for x, y in p]
    d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts) + " Z"
    sola = [add(tornozelo, rot((x, y - h * 0.25), ang)) for x, y in [(-m["calcanhar"] - 2, h * 0.72), (L - m["calcanhar"] - 2, h * 0.72),
                                                                      (L - m["calcanhar"] - 6, h * 0.98), (-m["calcanhar"] + 2, h * 0.98)]]
    ds = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in sola) + " Z"
    return f'<path d="{d}" fill="{shade(c, -0.15)}"/><path d="{ds}" fill="{shade(SOLA, -0.2) if fundo else SOLA}"/>'


def _punho(p, ang, m, fundo=False):
    r = m["punho"]
    c = "#3d4250" if not fundo else "#2f333d"
    o = f'<g transform="translate({p[0]:.1f},{p[1]:.1f}) rotate({ang:.1f})"><rect x="{-r * 0.6:.1f}" y="{-r * 0.9:.1f}" width="{r * 1.7:.1f}" height="{r * 1.8:.1f}" rx="{r * 0.55:.1f}" fill="{c}"/>'
    for k in range(3):
        o += f'<path d="M{r * 0.95:.1f},{-r * 0.55 + k * r * 0.55:.1f} h{-r * 0.5:.1f}" stroke="{shade(c, 0.3)}" stroke-width="1.6"/>'
    return o + "</g>"


def _cabeca(m, cor, ang, base, expr="normal"):
    """Capacete com viseira e olhos acesos (Marretão) ou cabine do guindaste com o OLHÃO-LENTE (Guindaste)."""
    w, h = m["cabeca"]
    o = f'<g transform="translate({base[0]:.1f},{base[1]:.1f}) rotate({ang:.1f})">'
    if m["estilo"] == "blindado":
        o += f'<path d="M{-w * 0.5:.1f},0 L{-w * 0.55:.1f},{-h * 0.55:.1f} Q{-w * 0.45:.1f},{-h * 1.08:.1f} {w * 0.05:.1f},{-h * 1.05:.1f} Q{w * 0.55:.1f},{-h * 1.0:.1f} {w * 0.6:.1f},{-h * 0.5:.1f} L{w * 0.5:.1f},0 Z" fill="{cor}"/>'
        o += f'<path d="M{-w * 0.55:.1f},{-h * 0.55:.1f} Q{-w * 0.45:.1f},{-h * 1.08:.1f} {w * 0.05:.1f},{-h * 1.05:.1f} L{-w * 0.1:.1f},{-h * 0.62:.1f} Z" fill="{shade(cor, -0.2)}"/>'
        o += f'<path d="M{-w * 0.05:.1f},{-h * 0.62:.1f} L{w * 0.62:.1f},{-h * 0.6:.1f} L{w * 0.6:.1f},{-h * 0.28:.1f} L{-w * 0.02:.1f},{-h * 0.3:.1f} Z" fill="#22262e"/>'   # viseira
        olhos = {"normal": (0, 1.0), "raiva": (-6, 0.7), "dor": (0, 0.35)}.get(expr, (0, 1.0))
        for k, ex in enumerate((w * 0.2, w * 0.46)):
            o += f'<rect x="{ex - 4:.1f}" y="{-h * 0.5 - 3 * olhos[1]:.1f}" width="9" height="{6 * olhos[1]:.1f}" rx="2" fill="{OLHO}" transform="rotate({olhos[0] * (1 if k else -1)} {ex:.1f} {-h * 0.47:.1f})"/>'
        o += f'<circle cx="{w * 0.33:.1f}" cy="{-h * 0.47:.1f}" r="{w * 0.42:.1f}" fill="{OLHO}" opacity="0.12"/>'
        o += f'<rect x="{-w * 0.05:.1f}" y="{-h * 0.25:.1f}" width="{w * 0.55:.1f}" height="{h * 0.25:.1f}" rx="4" fill="{JUNTA}"/>'   # queixo
        o += f'<rect x="{-w * 0.18:.1f}" y="{-h * 1.25:.1f}" width="{w * 0.34:.1f}" height="{h * 0.2:.1f}" rx="5" fill="{OLHO}"/>' + f'<circle cx="0" cy="{-h * 1.15:.1f}" r="{w * 0.5:.1f}" fill="{OLHO}" opacity="0.12"/>'   # giroflex
    else:
        o += f'<rect x="{-w * 0.45:.1f}" y="{-h:.1f}" width="{w:.1f}" height="{h:.1f}" rx="7" fill="{cor}"/>'
        o += f'<rect x="{-w * 0.45:.1f}" y="{-h:.1f}" width="{w * 0.3:.1f}" height="{h:.1f}" rx="7" fill="{shade(cor, -0.2)}"/>'
        o += f'<rect x="{-w * 0.4:.1f}" y="{-h * 1.18:.1f}" width="{w * 0.7:.1f}" height="{h * 0.22:.1f}" rx="4" fill="{HAZ_Y}"/>'   # teto amarelo da cabine
        r = h * 0.36
        pup = {"normal": 1.0, "raiva": 0.8, "dor": 0.4}.get(expr, 1.0)
        o += f'<circle cx="{w * 0.28:.1f}" cy="{-h * 0.52:.1f}" r="{r + 4:.1f}" fill="{JUNTA}"/><circle cx="{w * 0.28:.1f}" cy="{-h * 0.52:.1f}" r="{r:.1f}" fill="#bfe6ff"/>'
        o += f'<ellipse cx="{w * 0.34:.1f}" cy="{-h * 0.52:.1f}" rx="{r * 0.45:.1f}" ry="{r * 0.45 * pup:.1f}" fill="#1d2b3a"/><circle cx="{w * 0.24:.1f}" cy="{-h * 0.62:.1f}" r="{r * 0.18:.1f}" fill="#ffffff"/>'
        o += f'<rect x="{-w * 0.3:.1f}" y="{-h * 1.36:.1f}" width="6" height="12" fill="{OLHO}"/>'   # luz de topo
    return o + "</g>"


def _peito(m, cor, base, ang, numero=True):
    w, h = m["peito"]
    o = f'<g transform="translate({base[0]:.1f},{base[1]:.1f}) rotate({ang:.1f})">'
    if m["estilo"] == "blindado":
        o += f'<path d="M{-w * 0.42:.1f},0 L{-w * 0.5:.1f},{-h * 0.7:.1f} Q{-w * 0.4:.1f},{-h * 1.02:.1f} {0:.1f},{-h:.1f} Q{w * 0.5:.1f},{-h * 1.0:.1f} {w * 0.55:.1f},{-h * 0.6:.1f} L{w * 0.42:.1f},0 Z" fill="{cor}"/>'
        o += f'<path d="M{-w * 0.42:.1f},0 L{-w * 0.5:.1f},{-h * 0.7:.1f} Q{-w * 0.4:.1f},{-h * 1.02:.1f} {-w * 0.05:.1f},{-h:.1f} L{-w * 0.2:.1f},0 Z" fill="{shade(cor, -0.22)}"/>'
        # faixa de perigo diagonal no peito
        o += f'<g><clipPath id="cp{id(o) % 100000}"><path d="M{-w * 0.42:.1f},0 L{-w * 0.5:.1f},{-h * 0.7:.1f} Q{-w * 0.4:.1f},{-h * 1.02:.1f} 0,{-h:.1f} Q{w * 0.5:.1f},{-h:.1f} {w * 0.55:.1f},{-h * 0.6:.1f} L{w * 0.42:.1f},0 Z"/></clipPath>'
        o += f'<g clip-path="url(#cp{id(o) % 100000})"><path d="M{-w * 0.6:.1f},{-h * 0.2:.1f} L{w * 0.7:.1f},{-h * 0.7:.1f} L{w * 0.7:.1f},{-h * 0.48:.1f} L{-w * 0.6:.1f},0 Z" fill="{HAZ_Y}"/>'
        for k in range(5):
            x = -w * 0.4 + k * w * 0.26
            o += f'<path d="M{x:.1f},{-h * 0.06 - k * h * 0.1:.1f} l{w * 0.1:.1f},{-h * 0.26:.1f} l{w * 0.08:.1f},0 l{-w * 0.1:.1f},{h * 0.26:.1f} Z" fill="{INK}" opacity="0.85"/>'
        o += "</g></g>"
        o += f'<rect x="{-w * 0.45:.1f}" y="-6" width="{w * 0.92:.1f}" height="10" rx="3" fill="#3d4250"/>' + f'<rect x="{w * 0.05:.1f}" y="-4" width="{w * 0.22:.1f}" height="14" rx="3" fill="#8a5a3a"/>'   # cinto e bolsinha
    else:
        o += f'<rect x="{-w * 0.45:.1f}" y="{-h:.1f}" width="{w * 0.9:.1f}" height="{h:.1f}" rx="8" fill="{cor}"/>'
        o += f'<rect x="{-w * 0.45:.1f}" y="{-h:.1f}" width="{w * 0.28:.1f}" height="{h:.1f}" rx="8" fill="{shade(cor, -0.22)}"/>'
        for k in range(3):   # treliça amarela no peito (identidade de guindaste)
            o += f'<path d="M{-w * 0.2 + k * w * 0.18:.1f},{-h * 0.85:.1f} l{w * 0.09:.1f},{h * 0.3:.1f} l{w * 0.09:.1f},{-h * 0.3:.1f}" stroke="{HAZ_Y}" stroke-width="3" fill="none"/>'
        o += f'<rect x="{-w * 0.42:.1f}" y="-5" width="{w * 0.84:.1f}" height="8" rx="3" fill="#3d4250"/>'
    return o + "</g>"


def ombreira(m, cor, p, ang, num):
    w = m["larg_braco"][0] * (1.55 if m["estilo"] == "blindado" else 1.3)
    o = f'<g transform="translate({p[0]:.1f},{p[1]:.1f}) rotate({ang:.1f})"><path d="M{-w * 0.6:.1f},{w * 0.25:.1f} Q{-w * 0.7:.1f},{-w * 0.8:.1f} 0,{-w * 0.75:.1f} Q{w * 0.75:.1f},{-w * 0.7:.1f} {w * 0.65:.1f},{w * 0.3:.1f} Z" fill="{cor}"/>'
    o += f'<path d="M{-w * 0.6:.1f},{w * 0.25:.1f} Q{-w * 0.7:.1f},{-w * 0.8:.1f} 0,{-w * 0.75:.1f} L{-w * 0.1:.1f},{w * 0.25:.1f} Z" fill="{shade(cor, -0.2)}"/>'
    if num:
        o += f'<text x="{w * 0.15:.1f}" y="{w * 0.05:.1f}" font-family="Fredoka" font-weight="700" font-size="{w * 0.55:.1f}" fill="#ffffff" text-anchor="middle">{num}</text>'
    return o + "</g>"


def ferramenta(cid, g, ang):
    """Marreta enorme (cabo de madeira + cabeça de aço com faixa de perigo) ou a lança treliçada com gancho no cabo."""
    o = f'<g transform="translate({g[0]:.1f},{g[1]:.1f}) rotate({ang:.1f})">'
    if cid == "marretao":
        o += '<rect x="-22" y="-4.5" width="132" height="9" rx="4" fill="#8a5a3a"/><rect x="-22" y="-4.5" width="132" height="3" rx="2" fill="#b07a4e"/>'
        o += '<rect x="96" y="-24" width="40" height="48" rx="6" fill="#9aa1ac"/><rect x="96" y="-24" width="12" height="48" rx="4" fill="#7a808c"/>'
        o += '<g><clipPath id="mh"><rect x="96" y="-24" width="40" height="48" rx="6"/></clipPath><g clip-path="url(#mh)">'
        for k in range(5):
            o += f'<path d="M{100 + k * 9},{-24} l-14,48 l6,0 l14,-48 Z" fill="{HAZ_Y}"/>'
        o += '</g></g><rect x="134" y="-26" width="6" height="52" rx="3" fill="#c3c9d2"/>'
    else:
        o += '<rect x="-16" y="-5" width="166" height="10" rx="3" fill="#e0a83a"/>'
        for k in range(10):
            o += f'<path d="M{-12 + k * 16},5 l8,-10 l8,10" stroke="#b07a1e" stroke-width="2.4" fill="none"/>'
        o += '<circle cx="150" cy="0" r="6" fill="#5a5f6a"/><path d="M150,4 V30" stroke="#5a5f6a" stroke-width="2.4" stroke-dasharray="4 3"/>'
        o += '<path d="M150,30 q0,14 11,14 q9,0 9,-9" stroke="#8f96a2" stroke-width="5" fill="none" stroke-linecap="round"/>'
    return o + "</g>"


GRIPS = {"marretao": [(0, 0), (62, 0)], "guindaste": [(0, 0), (40, 0)]}


def desenha(cid, pose, cor, tool_on=True):
    """Robô inteiro numa pose. pose: bacia (x, y), incl (coluna, graus), peito (graus extra), cabeca (graus),
    pes [(x, y), (x, y)] (trás, frente), pe_ang [a, a], ferr (x, y, ang), expr."""
    m = MODELOS[cid]
    bx, by = pose["bacia"]
    incl = pose.get("incl", 0)
    bac = (bx, by)
    hip_b = add(bac, rot((-5, 2), incl))
    hip_f = add(bac, rot((5, 2), incl))
    cintura = add(bac, rot((0, -m["bacia"][1] * 0.6), incl))
    peito_base = add(cintura, rot((0, -m["abdome"]), incl))
    pa = incl + pose.get("peito", 0)
    pw, ph = m["peito"]
    ombro_f = add(peito_base, rot((m["ombro_dx"], -ph * 0.82), pa))
    ombro_b = add(peito_base, rot((m["ombro_dx"] - 10, -ph * 0.86), pa))
    pescoco = add(peito_base, rot((4, -ph), pa))
    cab = add(pescoco, rot((0, -m["pescoco"]), pa))
    ca = pa + pose.get("cabeca", 0)
    fundo = lambda c: shade(c, -0.3)  # noqa: E731
    parts = []

    def perna(hip, pe, pang, back):
        joelho, tor = ik(hip, (pe[0], pe[1] - m["calcanhar"] * 0.9), m["coxa"], m["canela"], 1)   # joelho para a FRENTE
        c = fundo(cor) if back else cor
        o = _quad(hip, joelho, *m["larg_coxa"], c) + _quad(joelho, tor, *m["larg_canela"], c)
        o += _pistao(add(hip, rot((6, 6), 0)), add(joelho, (2, -4)), 3)
        o += _junta(hip, m["larg_coxa"][0] * 0.42, shade(JUNTA, -0.25) if back else JUNTA)
        o += _junta(joelho, m["larg_coxa"][1] * 0.45, shade(JUNTA, -0.25) if back else JUNTA)
        if not back:   # joelheira clara
            o += f'<ellipse cx="{joelho[0] + 4:.1f}" cy="{joelho[1]:.1f}" rx="{m["larg_coxa"][1] * 0.42:.1f}" ry="{m["larg_coxa"][1] * 0.62:.1f}" fill="#d9d2c4"/>'
        o += _bota(tor, pang, m, cor, back)
        return o

    tool = pose.get("ferr")
    gr = GRIPS[cid]
    if tool:
        tg, ta = (tool[0], tool[1]), tool[2]
        g_f = add(tg, rot(gr[0], ta))
        g_b = add(tg, rot(gr[1], ta))
    else:
        g_f = add(ombro_f, (24, 24))
        g_b = add(ombro_b, (14, 30))

    def braco(sh, alvo, back):
        cot, mao = ik(sh, alvo, m["braco"], m["antebraco"], 1)
        c = fundo(cor) if back else cor
        o = _quad(sh, cot, *m["larg_braco"], c) + _quad(cot, mao, *m["larg_ante"], shade(c, -0.05))
        o += _junta(cot, m["larg_braco"][1] * 0.45, shade(JUNTA, -0.25) if back else JUNTA)
        o += _punho(mao, math.degrees(math.atan2(mao[1] - cot[1], mao[0] - cot[0])), m, back)
        return o

    parts.append(braco(ombro_b, g_b, True))
    parts.append(perna(hip_b, pose["pes"][0], pose.get("pe_ang", [0, 0])[0], True))
    # bacia, abdome (pistões), peito, cabeça
    o = _quad(add(bac, rot((-m["bacia"][0] * 0.5, 0), incl)), add(bac, rot((m["bacia"][0] * 0.5, 0), incl)), m["bacia"][1], m["bacia"][1], "#3d4250", sombra=False)
    o += _quad(cintura, peito_base, m["bacia"][0] * 0.55, m["bacia"][0] * 0.6, CHASSI, brilho=False)
    o += _pistao(add(cintura, rot((-8, 0), incl)), add(peito_base, rot((-9, 0), incl)), 4) + _pistao(add(cintura, rot((8, 0), incl)), add(peito_base, rot((9, 0), incl)), 4)
    o += _peito(m, cor, peito_base, pa)
    o += _quad(pescoco, cab, 10, 10, CHASSI, brilho=False)
    o += _cabeca(m, cor, ca, cab, pose.get("expr", "normal"))
    parts.append(o)
    parts.append(perna(hip_f, pose["pes"][1], pose.get("pe_ang", [0, 0])[1], False))
    if tool and tool_on:
        parts.append(ferramenta(cid, tg, ta))
    parts.append(braco(ombro_f, g_f, False))
    parts.append(ombreira(m, cor, ombro_f, pa, m["numero"]))
    return "".join(parts)
