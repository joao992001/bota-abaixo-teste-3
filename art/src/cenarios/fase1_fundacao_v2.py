"""FOTOGRAFIA CONCEITUAL — Canteiro, cena 2 REFEITA: FUNDAÇÃO = ESCAVAÇÃO A CÉU ABERTO (direção A escolhida pelo usuário,
2026-12-03). A cena inteira (40×18 tiles = 2560×1152, grid 64), papel e giz, com o elenco e etiquetas.
Identidade: o fundo do BURACO DA OBRA (a laje do Térreo cedeu e abriu o céu): paredes de terra escoradas por estacas-prancha,
ESTRONCAS de aço atravessando o buraco, blocos de coroamento com ferragem de espera, e a regra própria — CONCRETO FRESCO:
a bomba de concreto despeja onde está marcado; quem pisa fica lento; depois ENDURECE e vira plataforma (ou tampa um vão).
Rodar: NODE_PATH=$(npm root -g) python3 art/src/cenarios/fase1_fundacao_v2.py → art/out/fase1/fundacao_v2.png
"""
import os
import random
import sys

HERE = os.path.dirname(__file__)
sys.path.insert(0, HERE)
import f2_prancha as fp  # noqa: E402
from f2_prancha import R, E, PL, S, INK, YEL, robot, tag, sign, zebra, fonte, grad  # noqa: E402
import elenco as el  # noqa: E402
from papel import rough  # noqa: E402
from svg import doc, queue, render_all, shade  # noqa: E402

ROOT = fp.ROOT
OUT = os.path.join(ROOT, "art/out/fase1")
T = 64
W, H = 40 * T, 18 * T
CONC, CONC_D = "#cfc8bc", "#9d968a"
ACO, ACO_D = "#e0a83a", "#b07a1e"
MAD, MAD_D = "#c98a4b", "#9a6a3a"
FERR = "#a8582e"
TERRA = ["#f3dcc0", "#ecd0b2", "#e3c3a3", "#d8b595", "#cca788"]   # FUNDO pastel (recua; o jogável salta)
ESC = 6 * T          # linha das estroncas
BLOCOS = [(3, 10, 14), (16, 24, 13), (30, 37, 14)]   # blocos de coroamento (FIXOS): coluna inicial, final, linha do topo


def veios(x, y, w, h, cor=MAD_D, seed=1):
    """Veios de madeira (giz) numa prancha."""
    rnd = random.Random(seed)
    o = ""
    for k in range(max(1, int(h / 8))):
        yy = y + 5 + k * 8
        xa = x + rnd.uniform(6, 40)
        o += f'<path d="M{xa:.0f},{yy:.0f} q{w * 0.25:.0f},{rnd.uniform(-3, 3):.1f} {w * rnd.uniform(0.4, 0.8):.0f},0" stroke="{cor}" stroke-width="2" fill="none" opacity="0.55"/>'
    for k in range(int(w / 90)):   # pregos
        o += f'<circle cx="{x + 30 + k * 90}" cy="{y + h / 2}" r="2.5" fill="#5a4a3a"/>'
    return o


def plateia():
    """Operários olhando lá de cima, na borda do buraco (silhuetas pastel, como a plateia da ref. 1)."""
    o = R(0, 132, W, 18, "#b8a68e", 0, 0.8)   # calçada/borda da rua
    for k in range(8):   # tapume de obra na borda
        o += R(15 * T + k * 120, 92, 110, 42, "#e7c9a0" if k % 2 else "#d9b88a", 2, 0.6)
    rnd = random.Random(21)
    for k in range(9):
        x = 15.5 * T + k * 106 + rnd.uniform(-10, 10)
        o += R(x - 18, 96, 36, 40, "#9fb2c2", 14, 0.6) + E(x, 86, 15, 15, "#9fb2c2", 0.4) + f'<path d="M{x - 17},{82} a17,15 0 0 1 34,0 Z" fill="#c9b27a"/>'
    return o


# ------------------------------------------------------------------ moldura: céu, borda do Térreo, paredes de terra
def ceu():
    o = f'<rect width="{W}" height="{H}" fill="url(#fceu)"/>'
    rnd = random.Random(5)
    for k in range(9):   # prédios da cidade lá em cima (silhuetas claras)
        x = 300 + k * 250 + rnd.uniform(-40, 40)
        h = rnd.uniform(60, 140)
        o += R(x, 150 - h, rnd.uniform(90, 150), h + 40, "#b9cfe0", 3, 0.8)
    for k in range(6):   # luz do dia descendo pelo buraco
        x = 500 + k * 300
        o += f'<path d="M{x},0 L{x + 160},0 L{x + 420},{H} L{x + 140},{H} Z" fill="#fff6d8" opacity="0.10"/>'
    return o


def paredes():
    """Parede de terra do fundo do buraco (estratos) + cortina de estacas-prancha nas duas laterais e no alto."""
    o = ""
    ys = [150, 330, 560, 800, 1000]
    for i, y in enumerate(ys):
        y1 = ys[i + 1] if i + 1 < len(ys) else H
        o += f'<path d="M0,{y} ' + "".join(f"q80,{(-1) ** k * 14} 160,0 " for k in range(16)) + f'L{W},{y1 + 20} L0,{y1 + 20} Z" fill="{TERRA[i]}"/>'
    rnd = random.Random(9)
    for _ in range(70):   # pedras e raízes na terra
        x, y = rnd.uniform(0, W), rnd.uniform(170, H - 60)
        o += E(x, y, rnd.uniform(5, 14), rnd.uniform(4, 9), shade(TERRA[min(int((y - 150) / 220), 4)], -0.10), 0.6)
    for _ in range(14):   # raízes finas e veios de giz na terra (textura, sem contraste)
        x, y = rnd.uniform(80, W - 80), rnd.uniform(300, H - 200)
        o += f'<path d="M{x:.0f},{y:.0f} q{rnd.uniform(-30, 30):.0f},{rnd.uniform(20, 50):.0f} {rnd.uniform(-20, 20):.0f},{rnd.uniform(60, 110):.0f}" stroke="#c9a888" stroke-width="3" fill="none" opacity="0.6"/>'
    # escavadeira lá atrás, na borda oposta do buraco (silhueta pastel: profundidade)
    o += R(26 * T, 230, 5 * T, 70, "#d8c8b8", 10, 1.0) + R(27 * T, 170, 2 * T, 70, "#d8c8b8", 6, 0.8)
    o += f'<path d="M{29 * T},{200} L{31 * T + 30},{130} L{33 * T},{230}" stroke="#d8c8b8" stroke-width="22" fill="none" stroke-linecap="round"/>'

    # cortina de estacas-prancha (aço ondulado) no alto do buraco, presa por longarina com tirantes
    o += R(0, 150, W, 2 * T + 20, "#c9d2dc", 0, 1.6, dark="#b3bdc8")
    for x in range(0, W, 32):
        o += f'<path d="M{x},{160} v{2 * T}" stroke="#b3bdc8" stroke-width="5"/>'
    o += R(0, 4 * T + 6, W, 26, "#b8c0ca", 2, 1.4) + "".join(E(120 + k * 260, 4 * T + 19, 12, 12, "#a9b1bc", 0.6) for k in range(10))
    # laterais: cortina descendo até o fundo (a terra não desaba sobre o palco)
    for x0 in (0, W - 70):
        o += R(x0, 150, 70, H - 150, "#b9c2cd", 0, 1.6, dark="#a3adb9")
        for y in range(180, H, 90):
            o += f'<path d="M{x0 + 8},{y} h54" stroke="#a3adb9" stroke-width="4"/>'
    return o


def borda_terreo():
    """O que sobrou do Térreo lá em cima: pontas de laje quebradas com ferragem (moldura; foi por aqui que caíram)."""
    o = PL([(6 * T, 0), (14 * T, 0), (14 * T + 40, 70), (12 * T, 120), (10 * T, 96), (7 * T, 130), (6 * T, 90)], "#b9b2a4", 1.8, dark="#8f887c")
    o += PL([(31 * T, 0), (W, 0), (W, 90), (37 * T, 110), (34 * T, 80), (32 * T, 96), (31 * T - 30, 50)], "#b9b2a4", 1.8, dark="#8f887c")
    for x in (13 * T + 20, 13 * T + 50, 31 * T - 10, 31 * T + 30):
        o += f'<path d="M{x},60 q6,40 -8,80" stroke="{FERR}" stroke-width="5" fill="none"/>'
    return o


# ------------------------------------------------------------------ base FIXA: blocos de coroamento sobre estacas
def blocos():
    o = f'<rect x="0" y="{15 * T}" width="{W}" height="{H - 15 * T}" fill="url(#fvao)"/>'   # o vão escuro lá embaixo = KO
    o += f'<rect x="0" y="{15 * T}" width="{W}" height="40" fill="#e8d6c0" opacity="0.18"/>'   # névoa de poeira na boca do vão
    for c0, c1, lin in BLOCOS:
        x0, x1, y = c0 * T, (c1 + 1) * T, lin * T
        for k in range(3):   # estacas descendo para o escuro
            xe = x0 + 40 + k * (x1 - x0 - 80) / 2
            o += R(xe - 22, y + 60, 44, H - y, "#8f887c", 4, 1.2, dark="#6f685c")
        o += R(x0, y, x1 - x0, 80, CONC, 4, 2.0, dark=CONC_D) + R(x0, y + 60, x1 - x0, 20, CONC_D, 2, 1.0)
        for k in range(int((x1 - x0) / 48)):   # ferragem de espera (arranques) só na face, sem atrapalhar o pé
            xx = x0 + 24 + k * 48
            o += f'<path d="M{xx},{y + 6} v28" stroke="{FERR}" stroke-width="4" opacity="0.6"/>'
    return o


# ------------------------------------------------------------------ estroncas de aço (QUEBRAM) e pilares de apoio (FIXOS)
def _estronca(x0, x1, y):
    o = R(x0, y, x1 - x0, 30, ACO, 3, 1.8, dark=ACO_D) + R(x0, y + 22, x1 - x0, 8, ACO_D, 2, 0.6)
    o += zebra(x0 + 20, y - 8, 100, 8) + zebra(x1 - 120, y - 8, 100, 8)
    o += f'<path d="M{x0 + 6},{y + 5} H{x1 - 6}" stroke="#ffe6a8" stroke-width="4" opacity="0.8"/>'   # brilho de um lado
    for k in range(int((x1 - x0) / 110)):
        o += f'<circle cx="{x0 + 60 + k * 110}" cy="{y + 15}" r="4" fill="{ACO_D}"/>'   # parafusos da emenda
    return o


def _pilar_h(x, y_top, y_bot):
    """Pilar de apoio (perfil H cravado no bloco), com mão-francesa segurando a estronca."""
    o = R(x - 18, y_top, 36, y_bot - y_top, "#7a808c", 2, 1.4, dark="#5a606c")
    for y in range(int(y_top) + 40, int(y_bot), 70):
        o += f'<path d="M{x - 18},{y} h36" stroke="#5a606c" stroke-width="3"/>'
    return o


# Estroncas SEPARADAS, em alturas diferentes (usuário 2026-12-03: "muito plana e contínua"): cada uma da parede até um
# pilar cravado no bloco do seu lado; o meio fica aberto (viga içada + gaiola fazem os degraus da travessia).
EST_E = (70, 10 * T + 40, 6 * T)          # esquerda: da parede ao pilar no bloco da esquerda (linha 6)
EST_D = (30 * T + 20, W - 70, 5 * T)      # direita: do pilar no bloco da direita à parede (linha 5, mais alta)


def estroncas():
    o = ""
    xe, xd = EST_E[1] - 20, EST_D[0] + 20
    o += _pilar_h(xe, EST_E[2] + 30, 14 * T) + _pilar_h(xd, EST_D[2] + 30, 14 * T)
    o += f'<path d="M{xe},{EST_E[2] + 120} L{xe - 110},{EST_E[2] + 30}" stroke="#7a808c" stroke-width="12" stroke-linecap="round"/>'   # mãos-francesas
    o += f'<path d="M{xd},{EST_D[2] + 120} L{xd + 110},{EST_D[2] + 30}" stroke="#7a808c" stroke-width="12" stroke-linecap="round"/>'
    o += _estronca(*EST_E) + _estronca(*EST_D)
    for x, y in ((70, EST_E[2]), (W - 70, EST_D[2])):   # consolo da estronca na cortina (cada ponta apoia em algo)
        o += PL([(x, y + 28), (x + (40 if x < W / 2 else -40), y + 28), (x, y + 80)], ACO_D, 1.0)
    # viga içada no meio (degrau entre a estronca da esquerda e a gaiola): dois cabos verticais até a lança da grua
    vx0, vx1, vy = 12 * T + 20, 16 * T + 10, 7 * T + 30   # degrau entre a estronca (linha 6) e a gaiola (linha 8)
    o += fp.pendurada(vx0, vx1, vy, 52, 52) + R(vx0, vy, vx1 - vx0, 26, "#7a808c", 2, 1.6, dark="#5a606c") + R(vx0, vy + 18, vx1 - vx0, 8, "#5a606c", 2, 0.6)
    # holofotes presos nas estroncas, iluminando o fundo
    for x, y in ((6 * T, EST_E[2]), (35 * T, EST_D[2])):
        o += R(x - 6, y + 30, 12, 30, "#5a5f6a", 2, 0.6)
        for rr, a in ((90, 0.10), (60, 0.16), (40, 0.25)):   # brilho em camadas suaves
            o += f'<circle cx="{x}" cy="{y + 70}" r="{rr}" fill="#fff4c8" opacity="{a}"/>'
        o += E(x, y + 70, 26, 18, "#fff4c8", 1.0)
        o += f'<path d="M{x - 24},{y + 80} L{x - 160},{13 * T} L{x + 160},{13 * T} L{x + 24},{y + 80} Z" fill="#fff4c8" opacity="0.10"/>'
    return o


# ------------------------------------------------------------------ peças do palco que QUEBRAM (tema da obra, com apoio)
def forma_pilar():
    """Esquerda: fôrma de madeira de um pilar sendo concretado + plataforma de trabalho sobre escoras metálicas."""
    y0 = 14 * T
    o = R(6 * T + 10, 9 * T + 20, 84, y0 - 9 * T - 20, MAD, 3, 1.6, dark=MAD_D)
    for y in range(9 * T + 50, y0, 60):
        o += R(6 * T, y, 104, 12, MAD_D, 2, 0.6)   # gravatas da fôrma
    for x in (4 * T + 20, 10 * T - 20):   # escoras metálicas reguláveis (base no bloco, topo na plataforma)
        o += R(x - 6, 9 * T + 18, 12, y0 - 9 * T - 18, "#8a909a", 2, 1.0) + R(x - 16, y0 - 8, 32, 8, YEL, 2, 0.6) + R(x - 14, 9 * T + 18, 28, 8, YEL, 2, 0.6)
    o += R(4 * T - 10, 9 * T, 6 * T + 20, 20, MAD, 3, 1.4, dark=MAD_D) + R(4 * T - 10, 9 * T - 10, 6 * T + 20, 10, "#e9e2d2", 2, 0.6)   # pranchas + guarda-rodapé
    o += veios(4 * T - 10, 9 * T, 6 * T + 20, 20, seed=2) + veios(6 * T + 10, 9 * T + 30, 84, 4 * T, seed=3)
    return o


def passarelas():
    """Pontes sobre os vãos (KO): pranchas sobre sacos de cimento (esq.) e chapa de aço sobre dormentes (dir.)."""
    o = ""
    for k in range(3):   # sacos de cimento empilhados no bloco da esquerda
        o += R(9 * T + 10 + (k % 2) * 30, 14 * T - (k + 1) * 22, 70, 22, "#e9e2d2", 6, 0.8, dark="#c9c2b2")
    o += "".join(f'<text x="{9 * T + 45 + (k % 2) * 30}" y="{14 * T - k * 22 - 6}" font-family="Fredoka" font-weight="700" font-size="11" fill="#8a7f6c">CIMENTO</text>' for k in range(3))
    o += R(9 * T + 20, 13 * T - 2, 7 * T, 18, MAD, 3, 1.4, dark=MAD_D) + veios(9 * T + 20, 13 * T - 2, 7 * T, 18, seed=4)
    for k in range(6):
        o += f'<path d="M{9 * T + 60 + k * 64},{13 * T + 2} v12" stroke="{MAD_D}" stroke-width="3"/>'
    for k in range(3):   # dormentes de madeira no bloco da direita
        o += R(30 * T + 10, 14 * T - (k + 1) * 22, 90, 22, "#8a5a3a", 3, 0.8)
    o += R(24 * T + 60, 13 * T - 6, 6 * T + 40, 24, "#8f96a2", 2, 1.6, dark="#6a717d") + zebra(24 * T + 60, 13 * T - 14, 6 * T + 40, 8)
    for k in range(10):
        o += f'<path d="M{24 * T + 80 + k * 40},{13 * T} l14,8" stroke="#6a717d" stroke-width="3"/>'   # chapa xadrez
    o += f'<path d="M{24 * T + 64},{13 * T - 2} H{30 * T + 96}" stroke="#d9dee6" stroke-width="3" opacity="0.8"/>'
    return o


def direita():
    """Direita: paletes de tijolo (2 de altura) e pranchão sobre cavaletes."""
    o = ""
    for j in range(2):
        y = 14 * T - (j + 1) * T
        o += R(30 * T + 110, y + 50, 3 * T - 30, 14, "#b07a3e", 2, 0.6)   # palete
        o += R(30 * T + 110, y + 4, 3 * T - 30, 46, "#c4553a", 3, 1.2, dark="#9a3f2a")
        for k in range(5):
            o += f'<path d="M{30 * T + 110},{y + 12 + k * 9} h{3 * T - 30}" stroke="#e9c9b0" stroke-width="2" opacity="0.7"/>'
    for x in (35 * T + 10, 37 * T + 10):   # cavaletes de madeira (pés abertos no bloco), à direita do palete
        o += f'<path d="M{x - 30},{14 * T} L{x},{11 * T + 20} L{x + 30},{14 * T}" stroke="{MAD_D}" stroke-width="10" fill="none" stroke-linecap="round"/>'
    o += R(34 * T + 30, 11 * T, 3 * T + 50, 20, MAD, 3, 1.4, dark=MAD_D) + veios(34 * T + 30, 11 * T, 3 * T + 50, 20, seed=5)
    return o


def gaiola():
    """Centro: gaiola de ferragem pendurada no gancho da grua (cabo até o gancho, duas lingas até as quinas)."""
    o = R(9 * T, 30, W - 9 * T, 22, ACO, 3, 1.4, dark=ACO_D)   # lança da grua (a torre fica fora do buraco, à direita)
    for x in range(9 * T + 20, W, 60):
        o += f'<path d="M{x},{34} l20,14 l20,-14" stroke="{ACO_D}" stroke-width="3" fill="none"/>'
    x0, x1, y = 19 * T + 30, 24 * T - 10, 8 * T
    o += fp.icado((x0 + x1) / 2, 52, y - 80, x0, x1, y)
    o += R(x0, y, x1 - x0, 46, "none", 2, 1.0) if False else ""
    for k in range(int((x1 - x0) / 30) + 1):   # vergalhões verticais
        o += f'<path d="M{x0 + k * 30},{y} v46" stroke="{FERR}" stroke-width="5"/>'
    for yy in (y, y + 22, y + 46):
        o += f'<path d="M{x0},{yy} H{x1}" stroke="{FERR}" stroke-width="6"/>'
    for k in range(int((x1 - x0) / 30) + 1):   # arame de amarração nos cruzamentos
        for yy in (y, y + 22, y + 46):
            o += f'<circle cx="{x0 + k * 30}" cy="{yy}" r="3.5" fill="#d9d2c4"/>'
    o += f'<path d="M{x0},{y} H{x1}" stroke="#e08a5a" stroke-width="2" opacity="0.8"/>'
    return o


# ------------------------------------------------------------------ a regra própria: CONCRETO FRESCO
def bomba():
    """Caminhão-bomba lá em cima (na rua, fora do buraco) com a lança articulada entrando no buraco até o bloco central."""
    o = R(-40, 20, 5 * T, 90, "#e0e3e8", 6, 1.6, dark="#b9bcc6") + R(4 * T - 40, 0, 2 * T, 110, "#d14b4b", 6, 1.4)
    o += E(60, 112, 26, 26, "#2a2a30", 0.8) + E(3 * T, 112, 26, 26, "#2a2a30", 0.8)
    pts = [(4 * T, 40), (10 * T, -10), (15 * T, 2 * T + 20), (17 * T + 20, 9 * T)]   # lança em 3 lances (passa à esquerda da gaiola)
    for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
        o += f'<path d="M{xa},{ya} L{xb},{yb}" stroke="#d14b4b" stroke-width="22" stroke-linecap="round"/>'
        o += f'<path d="M{xa},{ya} L{xb},{yb}" stroke="#8a2a2a" stroke-width="6" stroke-linecap="round"/>'
        o += E(xb, yb, 14, 14, "#5a5f6a", 0.6)
    o += f'<path d="M{17 * T + 20},{9 * T} q16,80 50,{4 * T - 40}" stroke="#2a2a30" stroke-width="16" fill="none" stroke-linecap="round"/>'   # mangote até a poça
    return o


def concreto():
    """No bloco central: a poça de CONCRETO FRESCO (lento, borbulha) sob o mangote e, ao lado, um monte que já ENDURECEU."""
    y = 13 * T
    o = f'<path d="M{17 * T + 30},{y + 2} q40,-34 150,-32 q110,2 170,-8 q70,-4 100,40 Z" fill="#8f8a82"/>'
    o += f'<path d="M{17 * T + 60},{y - 10} q90,-22 190,-16 q80,4 130,-2" stroke="#d6d1c8" stroke-width="6" fill="none"/>'
    o += E(18 * T + 60, y - 16, 40, 7, "#e8e4dc", 0.4)   # brilho molhado
    bx, by = 17 * T + 70, y - 40   # ponta do mangote
    o += R(bx - 20, by - 18, 40, 26, "#5a5f6a", 4, 0.6)   # bocal
    for k in range(3):   # concreto caindo do bocal direto na poça
        o += f'<path d="M{bx - 8 + k * 8},{by + 8} q{3 - k * 2},16 {k * 4 - 4},{30 - k * 4}" stroke="#9a958c" stroke-width="{10 - k * 2}" fill="none" opacity="0.95"/>'
    for k in range(5):
        o += f'<circle cx="{18 * T + 50 + k * 60}" cy="{y - 14 - (k % 2) * 6}" r="7" fill="none" stroke="#e8e4dc" stroke-width="3"/>'
    o += R(22 * T + 10, y - 50, 110, 50, "#b9b4aa", 10, 1.4, dark="#8f8a80")   # endureceu: vira plataforma
    return o


def desmorona():
    """Parede da direita (no alto): racha + torrões caindo — a terra vai ceder (aviso)."""
    o = f'<path d="M{33 * T},{7 * T + 10} l40,30 l-20,40 l50,40 l-16,50 l30,40" stroke="{INK}" stroke-width="6" fill="none"/>'
    o += f'<path d="M{33 * T + 40},{7 * T + 40} l60,-10 l30,30" stroke="{INK}" stroke-width="4" fill="none"/>'
    rnd = random.Random(3)
    for _ in range(8):   # torrões se soltando da terra
        o += E(33 * T + rnd.uniform(-20, 140), 8 * T + rnd.uniform(40, 200), rnd.uniform(8, 16), rnd.uniform(6, 12), TERRA[3], 0.6)
    o += sign(W - 70 - 300, 3 * T, "RISCO DE DESMORONAMENTO", 300, "#f2c84b")   # pregada na cortina
    return o


def atores():
    o = robot("marretao", "pesado_prep", el.COLORS[0], 6 * T, 9 * T - 10)
    o += robot("picareta", "rapido", el.COLORS[1], 14 * T, 7 * T + 30, flip=True)
    o += robot("chave", "parado", el.COLORS[2], 22 * T, 8 * T)
    o += robot("britadeira", "parado", el.COLORS[3], 19 * T, 13 * T - 18, flip=True)
    return o


def etiquetas():
    o = tag(10 * T, 2 * T + 30, "LAJE DO TÉRREO QUE CEDEU (MOLDURA)") + tag(29 * T, 3 * T + 40, "ESTACAS-PRANCHA + TIRANTES (MOLDURA)")
    o += tag(5 * T, 6 * T + 50, "ESTRONCA DE AÇO (QUEBRA)") + tag(35 * T, 5 * T + 50, "ESTRONCA (mais alta)") + tag(14 * T + 20, 8 * T + 40, "VIGA IÇADA")
    o += tag(10 * T + 20, 12 * T - 20, "PILAR DE APOIO (FIXO)")
    o += tag(22 * T, 7 * T + 20, "GAIOLA DE FERRAGEM NO GANCHO") + tag(15 * T, 10 * T + 40, "BOMBA DE CONCRETO")
    o += tag(6 * T + 50, 11 * T + 30, "FÔRMA DE PILAR + ESCORAS") + tag(7 * T, 8 * T + 30, "PLATAFORMA DE TRABALHO")
    o += tag(12 * T + 40, 12 * T + 30, "PASSARELA") + tag(27 * T + 40, 12 * T + 40, "CHAPA DE AÇO")
    o += tag(20 * T, 14 * T + 10, "CONCRETO FRESCO (lento → endurece)") + tag(23 * T + 20, 12 * T - 10, "ENDURECEU")
    o += tag(32 * T, 12 * T + 50, "PALETE DE TIJOLO") + tag(35 * T + 20, 10 * T + 30, "CAVALETES")
    o += tag(6 * T + 40, 15 * T + 40, "BLOCO DE COROAMENTO (FIXO)") + tag(20 * T, 15 * T + 50, "BLOCO (FIXO)") + tag(33 * T + 40, 15 * T + 40, "BLOCO (FIXO)")
    o += tag(13 * T, 17 * T, "VÃO = KO") + tag(27 * T, 17 * T, "VÃO = KO") + tag(1 * T + 40, 17 * T, "KO") + tag(W - 100, 17 * T, "KO")
    o += tag(35 * T, 9 * T + 10, "TERRA DESMORONA (aviso)")
    return o


def cena(com_etiquetas=True):
    defs = (fonte() + rough(seed=61, scale=0.8, freq=0.05) + grad("fceu", [(0, "#cfe6f2"), (0.25, "#f3e6c8"), (1, "#e8c9a0")])
            + grad("fvao", [(0, "#6a5444"), (0.5, "#3a2a22"), (1, "#1a120e")]))
    body = ceu() + plateia() + paredes() + borda_terreo() + blocos() + estroncas() + forma_pilar() + passarelas() + direita() + gaiola() + bomba() + concreto() + desmorona() + atores() + (etiquetas() if com_etiquetas else "")
    return doc(W, H, f'<g filter="url(#rough)">{body}</g>', defs)


def main():
    os.makedirs(OUT, exist_ok=True)
    queue(cena(False), os.path.join(HERE, "svg/fase1/fundacao_v2.svg"), os.path.join(OUT, "fundacao_v2.png"), W, H, 1)
    queue(cena(True), os.path.join(HERE, "svg/fase1/fundacao_v2_etiquetas.svg"), os.path.join(OUT, "fundacao_v2_etiquetas.png"), W, H, 1)
    print("fundação v2:", render_all(), os.path.join(OUT, "fundacao_v2.png"))


if __name__ == "__main__":
    main()
