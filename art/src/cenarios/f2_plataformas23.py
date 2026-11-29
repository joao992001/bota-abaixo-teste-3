"""PLATAFORMAS NO TEMA + SUSTENTAÇÃO (A57) — Cenas 2 (Atlântida) e 3 (Destroços) do Cargueiro Perdido.
Mesma ideia da cena 1 (f2_plataformas.py): toda peça é do tema e tem apoio visível; fases recheadas de plataformas.
  DESTROÇOS: convés quebrado dos lados ganha MÃO-FRANCESA de aço chumbada na rocha (saía uma "mangueira" solta embaixo e
             a peça flutuava); tábuas de obra → PASSARELAS DE AÇO do navio; pernas do convés → montantes de aço;
             NOVAS: 2 passarelas penduradas na lança da grua (alto-esquerda e meio).
  ATLÂNTIDA: a tábua pendurada, a corrente da laje e o lustre prendem na ARMAÇÃO DOURADA da cúpula, com abraçadeira
             (no jogo a armação passa para a camada do palco, presa ao mundo: hoje ela está no fundo com paralaxe e os
             cabos "terminavam no nada"); tábua de obra → LAJE DE MÁRMORE; NOVA: GAIOLA DE MERGULHO pendurada na grua.
Rodar: NODE_PATH=$(npm root -g) python3 art/src/cenarios/f2_plataformas23.py [--prancha]
"""
import math
import os
import sys

HERE = os.path.dirname(__file__)
sys.path.insert(0, HERE)
import f2_prancha as fp  # noqa: E402
import f2_jogo as fj  # noqa: E402
import f2_plataformas as fpl  # noqa: E402
from f2_prancha import R, E, T, W, H, INK, CONT, conteiner, robot  # noqa: E402
import elenco as el  # noqa: E402
from papel import rough  # noqa: E402
from svg import doc, queue, render_all  # noqa: E402

ROOT = os.path.abspath(os.path.join(HERE, "../../.."))
OUT = os.path.join(ROOT, "art/out/fase2")
ACO, ACO_D, ACO_L = fpl.ACO, fpl.ACO_D, fpl.ACO_L


# ---------------------------------------------------------------- comuns
def cabo_lanca(x, y0, y1):
    return f'<path d="M{x},{y0} V{y1}" stroke="{INK}" stroke-width="3"/>' + R(x - 7, y0, 14, 12, "#8a909c", 3, 0.5)


def passarela_pendurada(x0, x1, y, y_lanca, seed=1):
    """Passarela de aço pendurada na lança por dois cabos nas pontas (moitão na lança, manilha na passarela)."""
    a, b = x0 + 16, x1 - 16
    o = cabo_lanca(a, y_lanca, y) + cabo_lanca(b, y_lanca, y)
    o += fpl.passarela(x0, y, x1 - x0, seed)
    return o


TORRE_X = fp.BALSA2[0] + fp.BALSA2[1] - 34   # face esquerda da torre da grua dos Destroços


def passarela_torre(x0, x1, y, y_lanca, seed=1):
    """Passarela de aço com a ponta de fora num cabo da lança e a outra PRESA NA TORRE (cantoneira + mão-francesa)."""
    o = cabo_lanca(x0 + 16, y_lanca, y) + fpl.passarela(x0, y, x1 - x0, seed)
    o += R(x1 - 6, y - 8, 20, 44, ACO_L, 2, 0.8, dark=ACO) + f'<circle cx="{x1 + 4}" cy="{y + 4}" r="3" fill="{ACO_D}"/><circle cx="{x1 + 4}" cy="{y + 26}" r="3" fill="{ACO_D}"/>'
    o += fpl.console(x1, y + 110, x1 - 90, y + 28)
    return o


def chumbador(x, y):
    """Placa de aço chumbada na rocha (base da mão-francesa)."""
    return R(x - 16, y - 10, 32, 20, ACO_D, 3, 0.6) + f'<circle cx="{x - 8}" cy="{y}" r="3" fill="#2f3843"/><circle cx="{x + 8}" cy="{y}" r="3" fill="#2f3843"/>'


# ---------------------------------------------------------------- DESTROÇOS (cena 3 no código)
def conves_quebrado_mar(lado, x0, x1, escora=True):
    """Pedaço do convés encravado na rocha, agora com mão-francesa de aço da rocha até a ponta de fora."""
    y = 12 * T
    o = R(x0, y, x1 - x0, 22, "#6b6f7a", 2, 1.4, dark="#4a4f5a") + R(x0, y + 22, x1 - x0, 22, "#9a4a38", 2, 1.2, dark="#7a3424")
    o += fp.zebra(x0, y - 6, x1 - x0, 7)
    ex = x0 if lado < 0 else x1
    o += f'<path d="M{ex},{y - 6} l{lado * 14},10 l{-lado * 10},8 l{lado * 16},10 l{-lado * 12},10 l{lado * 8},10" stroke="{INK}" stroke-width="4" fill="none"/>'
    for k in range(3):
        o += f'<path d="M{ex - lado * (30 + k * 46)},{y - 6} v-26" stroke="#e9e2d2" stroke-width="4"/>'
    o += f'<path d="M{ex - lado * 30},{y - 32} L{ex - lado * 122},{y - 32}" stroke="#e9e2d2" stroke-width="4"/>'
    # mão-francesa: da rocha (ponta de dentro, mais embaixo) até a ponta de fora
    rx = 12 * T + 22 if lado < 0 else 17 * T + 14     # flanco da rocha-arco nessa altura (R2_MEIO + desenho da rocha)
    ry = y + 150
    px = ex + (lado * -40)
    if escora:
        o += fpl.console(rx, ry, px, y + 44) + chumbador(rx, ry)
    return o


def deck_mar():
    dk0, dk1, dky = 11 * T + 10, 19 * T - 10, 8 * T
    la, lb = 13 * T + 16, 16 * T + 20   # pés no TOPO PLANO da rocha-arco (828..1068), longe das quinas chanfradas
    o = fpl.montante(la, dky + 56, 11 * T) + fpl.montante(lb, dky + 56, 11 * T)
    o += chumbador(la + 7, 11 * T) + chumbador(lb + 7, 11 * T)
    o += R(dk0, dky, dk1 - dk0, 26, "#6b6f7a", 2, 1.6, dark="#4a4f5a") + R(dk0, dky + 26, dk1 - dk0, 30, "#9a4a38", 2, 1.4, dark="#7a3424")
    o += fp.zebra(dk0, dky - 6, dk1 - dk0, 8)
    for x in range(int(dk0 + 10), int(dk1), 44):
        o += f'<path d="M{x},{dky - 6} v-30" stroke="#e9e2d2" stroke-width="4"/>'
    o += f'<path d="M{dk0},{dky - 30} H{dk1}" stroke="#e9e2d2" stroke-width="4"/>' + E(16 * T + 30, dky - 14, 18, 14, "#5a5f6a", 0.8)
    return o


def pecas_e3_mar():
    p = fj._pecas_e3_base()
    L = fp.LANCA2 + 6
    p["p3_prancha_0"] = conves_quebrado_mar(-1, 9 * T + 10, 12 * T + 40)
    p["p3_prancha_1"] = conves_quebrado_mar(1, 17 * T + 12, 21 * T - 10)   # a ponta de dentro ENCOSTA no flanco da rocha
    p["p3_prancha_2"] = deck_mar()
    p["p3_prancha_3"] = passarela_pendurada(19 * T + 10, 23 * T - 10, 9 * T - 4, L, 3)   # [19,9,4]: sai de baixo do convés
    p["p3_prancha_4"] = passarela_torre(23 * T + 10, TORRE_X, 5 * T - 4, L, 4)              # [23,5,6]: cabo à esquerda, presa na torre
    p["p3_prancha_9"] = passarela_pendurada(7 * T + 10, 10 * T - 10, 7 * T - 4, L, 5)     # NOVA [7,7,3]: alto-esquerda
    p["p3_prancha_10"] = passarela_pendurada(16 * T + 10, 19 * T - 10, 6 * T - 4, L, 6)   # NOVA [16,6,3]: meio
    return p


NOVAS3 = [(7 * T + 10, 7 * T - 4, 3 * T - 20, 40), (16 * T + 10, 6 * T - 4, 3 * T - 20, 40)]


# ---------------------------------------------------------------- ATLÂNTIDA (cena 2 no código)
def arco_y(x):
    """Altura da armação dourada da cúpula em x (mesma geometria de f2_prancha.c3_cupula)."""
    cx, base, rx, ry = 15 * T, H + 60, 15 * T + 60, H + 30
    u = (x - cx) / rx
    return base - ry * math.sqrt(max(0.0, 1.0 - u * u))


def abracadeira(x, y):
    """Abraçadeira dourada na armação da cúpula (onde o cabo/corrente prende)."""
    return R(x - 12, y - 12, 24, 24, fp.OURO, 5, 0.6, dark=fp.OURO_D) + f'<circle cx="{x}" cy="{y + 6}" r="5" fill="none" stroke="{fp.OURO_D}" stroke-width="3"/>'


def corrente(x, y0, y1, cor=None):
    cor = cor or fp.OURO_D
    return f'<path d="M{x},{y0} V{y1}" stroke="{cor}" stroke-width="6" stroke-dasharray="10 6"/>'


def gaiola(x0, x1, y, y_lanca):
    """GAIOLA DE MERGULHO da equipe (QUEBRA): topo de chapa (é onde se pisa), grades, pendurada na grua por 2 cabos."""
    w, h = x1 - x0, 96
    o = cabo_lanca(x0 + 18, y_lanca, y) + cabo_lanca(x1 - 18, y_lanca, y)
    o += f'<rect x="{x0 + 4}" y="{y + 14}" width="{w - 8}" height="{h - 14}" fill="#1f5f78" opacity="0.25"/>'
    for k in range(int((w - 8) / 22) + 1):
        xx = x0 + 6 + k * 22
        o += f'<path d="M{xx},{y + 14} V{y + h}" stroke="{ACO_D}" stroke-width="5"/>'
    o += R(x0, y + h - 10, w, 12, ACO, 2, 0.8, dark=ACO_D)
    o += R(x0, y, w, 16, ACO, 2, 1.2, dark=ACO_D) + f'<rect x="{x0}" y="{y}" width="{w}" height="4" fill="{fp.YEL}"/>'
    o += fpl.rebites(x0 + 12, y + 10, x1 - 8, 24, 2.2, "#2f3843")
    o += R(x0 + w / 2 - 18, y + 40, 36, 30, "#f2c84b", 4, 0.6) + f'<text x="{x0 + w / 2}" y="{y + 61}" font-family="Fredoka" font-weight="700" font-size="14" fill="{INK}" text-anchor="middle">OBRA</text>'
    return o


def cabeca_estatua(cx):
    """Cabeça de estátua com coroa (QUEBRA), centrada em cx, sobre o piso 12T."""
    y = 12 * T
    o = E(cx, y - 48, 48, 48, "#cfc6b0", 1.6, dark="#a89c82") + E(cx + 18, y - 58, 9, 6, "#8a826e", 0.6)
    o += fp.PL([(cx - 44, y - 82), (cx - 18, y - 118), (cx + 2, y - 92), (cx + 34, y - 122), (cx + 50, y - 82)], fp.OURO, 1.0)
    return o


def e2_longe_mar():
    """Fundo da Atlântida SEM a armação dourada da cúpula (ela vai para o palco, presa ao mundo)."""
    import re
    c = fp.c3_cupula()
    c = re.sub(r'<path d="M[^"]*A[^"]*" fill="none" stroke="#e8bc4a" stroke-width="10" opacity="0.8"/>', "", c)
    c = re.sub(r'<path d="M[^"]*" stroke="#e8bc4a" stroke-width="4" opacity="0.35"/>', "", c)
    # a água alagada da direita é desenhada pela zona de água do jogo (sobe com o M7): sem a lâmina pintada no fundo
    c = re.sub(r'<rect x="[^"]*" y="[^"]*" width="[^"]*" height="[^"]*" fill="#3fc6dc" opacity="0.32"/>', "", c)
    c = re.sub(r'<path d="M[^"]*(?: q20,-8 40,0)+ ?" stroke="#ffffff" stroke-width="4" fill="none"/>', "", c)
    return fp.c3_agua() + fp.c3_cidade_fundo() + c


def arco_cupula():
    cx, base, rx, ry = 15 * T, H + 60, 15 * T + 60, H + 30
    o = f'<path d="M{cx - rx},{base} A{rx},{ry} 0 0 1 {cx + rx},{base}" fill="none" stroke="{fp.OURO}" stroke-width="10" opacity="0.8"/>'
    for k in range(1, 8):
        a = math.pi * k / 8
        o += f'<path d="M{cx - math.cos(a) * rx},{base - math.sin(a) * ry} L{cx - math.cos(a) * rx * 0.96},{base}" stroke="{fp.OURO}" stroke-width="4" opacity="0.35"/>'
    return o


def e2_palco_mar():
    """Palco da Atlântida: a armação da cúpula (mundo) por trás dos pilares e da grua."""
    return arco_cupula() + fj._e2_palco_base()


def pecas_e2_mar():
    p = fj._pecas_e2_base()
    c2, l2, al = fp.coluna2, fp.laje2, fp.alga
    # laje-ponte [5,9,8]: a coluna da esquerda DENTRO do pilar (antes passava 14 px da borda)
    p["p2_prancha_0"] = c2(6 * T - 44, 9 * T + 34, 12 * T - 14) + c2(12 * T, 9 * T + 34, 11 * T - 14, larg=40) + l2(5 * T + 10, 9 * T, 8 * T - 20) + al(7 * T, 9 * T + 34, 2, 110)
    # laje alta esq. [0,6,6]: coluna até o PISO (antes flutuava em cima dos tambores) + coluna sobre a laje-ponte (2º andar)
    p["p2_prancha_1"] = c2(1 * T + 20, 6 * T + 34, 12 * T - 14) + c2(6 * T - 54, 6 * T + 34, 9 * T) + l2(10, 6 * T, 6 * T - 20) + al(2 * T, 6 * T + 34, 2, 90)
    p["p2_conteiner_7"] = fp.tambores(2 * T + 6, 12 * T, 2)                       # [2,10,2,2]: ao lado da coluna, no piso
    p["p2_conteiner_8"] = cabeca_estatua(4 * T + 36)                              # [4,10,2,2]
    a, b = 18 * T + 24, 22 * T - 24
    ya, yb = arco_y(a), arco_y(b)
    p["p2_prancha_5"] = (corrente(a, ya + 10, 3 * T) + corrente(b, yb + 10, 3 * T) + abracadeira(a, ya) + abracadeira(b, yb)
                         + fp.laje2(18 * T + 10, 3 * T, 4 * T - 20))
    px = 22 * T + 43
    yp = arco_y(px)
    p["p2_prancha_6"] = (corrente(px, yp + 10, 9 * T - 26, "#5a5f6a") + abracadeira(px, yp) + fp.gancho(px, 9 * T - 26)
                         + f'<path d="M{px},{9 * T - 12} L{21 * T + 20},{9 * T} M{px},{9 * T - 12} L{24 * T - 20},{9 * T}" stroke="#5a5f6a" stroke-width="4"/>'
                         + R(21 * T + 10, 9 * T, 3 * T - 20, 40, fp.MARM, 4, 1.6, dark=fp.MARM_D) + R(21 * T + 10, 9 * T + 30, 3 * T - 20, 10, fp.OURO, 2, 0.6))
    p["p2_prancha_7"] = abracadeira(660, arco_y(660)) + p["p2_prancha_7"]
    p["p2_prancha_8"] = gaiola(2 * T + 10, 5 * T - 10, 3 * T, 1 * T + 44)   # NOVA [2,3,3]: na lança da grua submarina
    return p


NOVAS2 = [(2 * T + 10, 3 * T, 3 * T - 20, 96)]


# ---------------------------------------------------------------- DESTROÇOS v3 (A59): MANGUE GIGANTE no lugar da grua
# Escolha do usuário (2026-11-28): "uma árvore segurando o que sobrou do navio… em vez das pilastras cinza, todos containers".
# O mangue nasce da rocha do meio; raízes entram no mar e seguram os pedaços de convés; os galhos atravessam a cena e cada
# contêiner fica APOIADO em cima de um galho (ou preso pelas cintas, pendurado); a rede de carga enroscou num galho alto.
TRONCO, TRONCO_D, TRONCO_L = "#7a5a3c", "#5a3f28", "#9a7650"
FOLHA, FOLHA_D, FOLHA_L = "#3f8a4f", "#2f6a3c", "#5faa62"


def _cr(pts, seg=8):
    """Catmull-Rom pelos pontos (curva suave)."""
    out = []
    n = len(pts)
    for i in range(n - 1):
        p0, p1, p2, p3 = pts[max(i - 1, 0)], pts[i], pts[i + 1], pts[min(i + 2, n - 1)]
        for j in range(seg):
            t = j / seg
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * ((2 * p1[k]) + (-p0[k] + p2[k]) * t + (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * t2 + (-p0[k] + 3 * p1[k] - 3 * p2[k] + p3[k]) * t3) for k in (0, 1)))
    out.append(pts[-1])
    return out


def galho(pts, w0, w1, cor=TRONCO, dark=TRONCO_D, risco=True):
    """Galho/raiz afinando de w0 até w1 ao longo da curva (recorte de papel + riscos de casca)."""
    c = _cr(pts)
    n = len(c)
    esq, dir_ = [], []
    for i, (x, y) in enumerate(c):
        a = c[max(i - 1, 0)]
        b = c[min(i + 1, n - 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        L = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / L, dx / L
        w = (w0 + (w1 - w0) * i / (n - 1)) / 2
        esq.append((x + nx * w, y + ny * w))
        dir_.append((x - nx * w, y - ny * w))
    o = fp.PL(esq + dir_[::-1], cor, 1.6, dark=dark)
    if risco:
        for i in range(2, n - 2, 4):
            x, y = c[i]
            o += f'<path d="M{x - 3},{y - 2} l6,3" stroke="{dark}" stroke-width="3" opacity="0.6"/>'
    return o


def copa(cx, cy, rx, ry, seed=3):
    """Tufo de folhas (camadas de papel)."""
    import random
    rnd = random.Random(seed)
    o = ""
    for k in range(7):
        x = cx + rnd.uniform(-rx, rx) * 0.8
        y = cy + rnd.uniform(-ry, ry) * 0.6
        o += E(x, y, rnd.uniform(0.45, 0.7) * rx, rnd.uniform(0.5, 0.8) * ry, FOLHA_D if k < 3 else FOLHA, 1.4)
    for k in range(4):
        o += E(cx + rnd.uniform(-rx, rx) * 0.6, cy - ry * 0.3 + rnd.uniform(-10, 10), rx * 0.22, ry * 0.25, FOLHA_L, 0.8)
    return o


MX = 15 * T            # eixo do tronco (centro da rocha-arco)


def mangue():
    """Tronco, galhos e raízes (FIXO, palco). As peças (contêineres) ficam em cima dos galhos."""
    o = ""
    # copa no alto (atrás de tudo)
    for (cx, cy, rx, ry, sd) in [(220, 90, 200, 90, 1), (560, 60, 220, 90, 2), (960, 40, 260, 100, 3), (1380, 70, 240, 90, 4), (1760, 110, 200, 90, 5)]:
        o += copa(cx, cy, rx, ry, sd)
    # raízes-escora: do pé do tronco, por cima dos flancos, até o mar (as de fora passam POR BAIXO dos pedaços de convés)
    raizes = [
        ([(MX - 60, 11 * T), (MX - 170, 11 * T + 30), (9 * T + 60, 12 * T + 50), (9 * T, 15 * T + 10)], 36, 18),   # segura o convés esq.
        ([(MX + 60, 11 * T), (MX + 170, 11 * T + 30), (21 * T - 60, 12 * T + 50), (21 * T, 15 * T + 10)], 36, 18),  # segura o convés dir.
        ([(MX - 30, 11 * T), (MX - 120, 12 * T + 40), (13 * T - 10, 15 * T + 10)], 26, 14),
        ([(MX + 30, 11 * T), (MX + 120, 12 * T + 40), (17 * T + 10, 15 * T + 10)], 26, 14),
    ]
    for pts, w0, w1 in raizes:
        o += galho(pts, w0, w1)
    # galhos (o centro de cada um passa logo ABAIXO do contêiner que segura)
    G = [
        ([(MX - 10, 3 * T), (12 * T, 2 * T + 30), (7 * T, 2 * T + 10), (2 * T, 2 * T + 30)], 46, 16),          # alto-esq.: rede e contêiner amarelo penduram
        ([(MX - 20, 6 * T + 40), (13 * T, 7 * T + 20), (10 * T, 8 * T - 10), (6 * T + 30, 8 * T)], 40, 16),   # meio-esq.: contêiner [7,7]
        ([(MX + 20, 6 * T + 10), (17 * T, 7 * T + 10), (19 * T + 20, 7 * T + 4)], 34, 16),                   # meio-dir.: contêiner [16,6]
        ([(MX + 30, 9 * T + 40), (19 * T, 10 * T + 10), (23 * T + 30, 10 * T + 4)], 40, 18),                 # baixo-dir.: contêineres [19,9]
        ([(MX + 10, 3 * T + 20), (19 * T, 4 * T + 40), (24 * T, 6 * T + 4), (29 * T + 20, 6 * T)], 46, 18),  # alto-dir.: contêineres [23,5]
    ]
    for pts, w0, w1 in G:
        o += galho(pts, w0, w1)
    # forquilha que segura o convés grande (dois braços até a barriga dele)
    o += galho([(MX - 10, 10 * T), (MX - 70, 9 * T + 20), (12 * T + 40, 9 * T - 2)], 30, 18)
    o += galho([(MX + 10, 10 * T), (MX + 70, 9 * T + 20), (18 * T - 40, 9 * T - 2)], 30, 18)
    # tronco por cima dos pés dos galhos
    o += galho([(MX, 11 * T + 10), (MX - 8, 8 * T), (MX + 6, 5 * T), (MX - 4, 2 * T)], 120, 60)
    for (cx, cy, rx, ry, sd) in [(2 * T + 40, 2 * T, 120, 50, 6), (29 * T, 5 * T + 30, 90, 40, 7), (MX, 1 * T + 30, 160, 60, 8)]:
        o += copa(cx, cy, rx, ry, sd)                                                     # tufos nas pontas e no topo
    return o


def e3_palco_arvore():
    """Destroços: rochas, balsa da equipe (SEM a grua), coqueiro, caranguejo e o MANGUE (mesmas rochas de f2_jogo.e3_palco)."""
    rx0, rx1, ry = fp.R2_ESQ
    mx0, mx1, my = fp.R2_MEIO
    bx, bw = fp.BALSA2
    o = mangue()
    o += fp.rocha2([(rx0 - 40, H), (rx0 - 20, ry + 50), (rx0 + 10, ry), (rx1 - 10, ry), (rx1 + 30, ry + 60), (rx1 + 10, H)], rx0 + 10, rx1 - 10, ry, 3)
    o += fp.rocha2([(mx0 - 30, H), (mx0 - 10, my + 50), (mx0 + 20, my), (mx1 - 20, my), (mx1 + 20, my + 60), (mx1 + 10, H)], mx0 + 20, mx1 - 20, my, 7)
    o += f'<path d="M{mx0 + 60},{H} q{(mx1 - mx0 - 120) / 2},-150 {mx1 - mx0 - 120},0" fill="#174a5a"/>'
    o += fp.balsa(bx, bw)
    o += f'<path d="M{rx0 + 24},{ry} q-26,-120 40,-230" stroke="#8a6b4f" stroke-width="16" fill="none"/>'   # coqueiro
    for a in range(5):
        ang = -2.7 + a * 0.5
        o += f'<path d="M{rx0 + 64},{ry - 230} q{math.cos(ang) * 50},{math.sin(ang) * 26 - 26} {math.cos(ang) * 110},{math.sin(ang) * 56 + 20}" stroke="#4f9a52" stroke-width="14" fill="none" stroke-linecap="round"/>'
    o += fp.caranguejo(mx0 + 120, my)
    # o pé do tronco e as raízes por CIMA do topo da rocha (cresce dela)
    o += galho([(MX - 40, my + 6), (MX - 90, my + 2)], 30, 10) + galho([(MX + 40, my + 6), (MX + 90, my + 2)], 30, 10)
    o += galho([(MX, my + 8), (MX - 4, my - 120)], 124, 112, risco=False)
    return o


def cont_peca(x, y, w, cor, n=1):
    """Peça (QUEBRA) = contêiner(es) do navio com o topo em y (é onde se pisa)."""
    o = ""
    cw = w / n
    for k in range(n):
        o += conteiner(x + k * cw + (2 if k else 0), y, cw - (2 if k else 0), T - 8, CONT[(cor + k * 3) % 7], 0, k == n - 1)
    return o


def pecas_e3_arvore():
    p = fj._pecas_e3_base()
    p["p3_prancha_0"] = conves_quebrado_mar(-1, 9 * T + 10, 12 * T + 40, False)   # sem mão-francesa: a RAIZ do mangue segura
    p["p3_prancha_1"] = conves_quebrado_mar(1, 17 * T + 12, 21 * T - 10, False)
    dk0, dk1, dky = 11 * T + 10, 19 * T - 10, 8 * T
    dk = R(dk0, dky, dk1 - dk0, 26, "#6b6f7a", 2, 1.6, dark="#4a4f5a") + R(dk0, dky + 26, dk1 - dk0, 30, "#9a4a38", 2, 1.4, dark="#7a3424") + fp.zebra(dk0, dky - 6, dk1 - dk0, 8)
    for x in range(int(dk0 + 10), int(dk1), 44):
        dk += f'<path d="M{x},{dky - 6} v-30" stroke="#e9e2d2" stroke-width="4"/>'
    p["p3_prancha_2"] = dk + f'<path d="M{dk0},{dky - 30} H{dk1}" stroke="#e9e2d2" stroke-width="4"/>'
    p["p3_prancha_3"] = cont_peca(19 * T + 10, 9 * T, 4 * T - 20, 1)          # [19,9,4] em cima do galho baixo-dir.
    p["p3_prancha_4"] = cont_peca(23 * T + 10, 5 * T, 6 * T - 20, 4, 2)       # [23,5,6] dois contêineres no galho alto-dir.
    p["p3_prancha_9"] = cont_peca(7 * T + 10, 7 * T, 3 * T - 20, 6)           # [7,7,3] no galho meio-esq.
    p["p3_prancha_10"] = cont_peca(16 * T + 10, 6 * T, 3 * T - 20, 2)         # [16,6,3] no galho meio-dir.
    # contêiner amarelo [4,5,3] e rede [12,4,3]: penduram do galho alto-esq. (cintas/corda até o galho, ~2T+20)
    yg = 2 * T + 22
    ci = f'<path d="M{5.5 * T},{yg} V{5 * T - 70}" stroke="{INK}" stroke-width="4"/>' + fp.gancho(5.5 * T, 5 * T - 70)
    ci += f'<path d="M{5.5 * T},{5 * T - 56} L{4 * T + 18},{5 * T} M{5.5 * T},{5 * T - 56} L{7 * T - 18},{5 * T}" stroke="{INK}" stroke-width="3"/>'
    p["p3_prancha_5"] = ci + conteiner(4 * T + 10, 5 * T, 3 * T - 20, T - 8, CONT[5], 0, True)
    p["p3_prancha_6"] = p["p3_prancha_6"].replace(f'M{(12 * T + 10 + 15 * T - 10) / 2},{fp.LANCA2 + 6}', f'M{(12 * T + 10 + 15 * T - 10) / 2},{2 * T + 30}')
    return p


# ---------------------------------------------------------------- montagem
def cena_depois(n, marcar=False):
    defs = fp.fonte() + rough(seed=31, scale=0.8, freq=0.05) + fj.DEFS["e%d_longe" % n]
    if n == 3:
        body = fj.e3_longe() + e3_palco_arvore() + "".join(pecas_e3_arvore().values())
        for i, (cx, cy, cw, chh) in enumerate([[3, 10, 3, 1], [3, 11, 3, 1], [23, 11, 3, 1], [23, 12, 3, 1], [26, 12, 3, 1]]):   # contêineres (manifesto)
            body += conteiner(cx * T, cy * T, cw * T, chh * T, CONT[(i * 3 + 2) % 7])
        body += robot("marretao", "parado", el.COLORS[0], 8 * T + 30, 7 * T - 4, s=0.62)
        body += robot("chave", "parado", el.COLORS[2], 17 * T + 20, 6 * T - 4, s=0.62, flip=True)
        body += robot("picareta", "parado", el.COLORS[1], 14 * T, 11 * T, s=0.62)
        body += fp.ondas_frente(fp.MAR2, "#2f8fa8", "#bff0fa", 14, 3)
        novas = NOVAS3
    else:
        body = e2_longe_mar() + e2_palco_mar() + "".join(pecas_e2_mar().values())
        body += robot("marretao", "parado", el.COLORS[0], 3 * T + 20, 3 * T, s=0.62)
        body += robot("chave", "parado", el.COLORS[2], 15 * T, 4 * T, s=0.62, flip=True)
        novas = NOVAS2
    if marcar:
        for (x, y, w, h) in novas:
            body += f'<rect x="{x - 8}" y="{y - 10}" width="{w + 16}" height="{h + 20}" rx="10" fill="none" stroke="#3fe07a" stroke-width="5" stroke-dasharray="14 8"/>'
            body += fp.tag(x + w / 2, y - 28, "NOVA")
    return doc(W, H, f'<g filter="url(#rough)">{body}</g>', defs)


def main():
    os.makedirs(OUT, exist_ok=True)
    pngs = []
    for n, nome in ((3, "destrocos"), (2, "atlantida")):
        png = os.path.join(OUT, f"plataformas_{nome}_depois.png")
        queue(cena_depois(n, True), os.path.join(HERE, f"svg/fase2/plataformas_{nome}_depois.svg"), png, W, H, 1)
        pngs.append(png)
    print(render_all(), *pngs)


def prancha():
    """Antes (captura do jogo) × depois, uma por cena, com as notas do que mudou."""
    from PIL import Image, ImageDraw, ImageFont
    fb = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    f_t, f_s = ImageFont.truetype(fb, 38), ImageFont.truetype(fb, 22)
    notas = {
        "destrocos": ["A59: MANGUE GIGANTE no lugar da grua — nasce da rocha do meio, raízes no mar seguram os pedaços de convés",
                      "Passarelas cinza → CONTÊINERES, cada um apoiado em cima de um galho · o convés grande preso na forquilha do tronco",
                      "Rede de carga e contêiner amarelo pendurados no galho alto · NOVOS: 2 contêineres nos galhos (marcados)"],
        "atlantida": ["Coluna da laje alta esq. vai até o PISO (flutuava) + 2ª coluna sobre a laje-ponte · tambores ao lado",
                      "Coluna da laje-ponte dentro do pilar (passava da borda) · lustre, laje e corrente presos na armação da cúpula",
                      "No jogo a armação vai para o palco (presa ao mundo) · tábua → mármore · NOVA: gaiola de mergulho na grua"],
    }
    for nome, tit in (("destrocos", "DESTROÇOS"), ("atlantida", "ATLÂNTIDA")):
        antes = Image.open(os.path.join(OUT, f"uso/{nome}_jogo_antes.png")).convert("RGB")
        depois = Image.open(os.path.join(OUT, f"plataformas_{nome}_depois.png")).convert("RGB")
        pw, ph = 940, 529
        img = Image.new("RGB", (1920, 100 + ph + 60 + 3 * 36 + 30), "#2a1a2e")
        d = ImageDraw.Draw(img)
        d.text((960, 50), f"PLATAFORMAS NO TEMA + APOIO VISÍVEL (A57) · {tit}", font=f_t, fill="white", anchor="mm")
        for i, (im, t) in enumerate(((antes, "ANTES (no jogo hoje)"), (depois, "DEPOIS (proposta)"))):
            x = 13 + i * (pw + 14)
            img.paste(im.resize((pw, ph)), (x, 100))
            d.text((x + pw / 2, 100 + ph + 28), t, font=f_s, fill="white", anchor="mm")
        y = 100 + ph + 70
        for n in notas[nome]:
            d.text((40, y), "• " + n, font=f_s, fill="#f2c84b")
            y += 36
        png = os.path.join(OUT, f"plataformas_{nome}.png")
        img.save(png)
        print(png)


if __name__ == "__main__":
    if "--prancha" in sys.argv:
        prancha()
    else:
        main()
