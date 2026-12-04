#!/usr/bin/env python3
"""DV01 — três direções visuais do Marretão (PROPOSTA para a direção escolher; não é arte aprovada nem do jogo).

Boneco de RECORTE com a mesma hierarquia do rig do jogo (`game/player/rig/rig_novo.gd`): bacia → tronco → cabeça;
ombro → braço → antebraço → mão; quadril → coxa → canela → pé; marreta presa às mãos. Cada peça é desenhada UMA vez no
seu próprio espaço (pivô na origem) em papel e giz (`art/src/papel.py`) e só é girada/posta no lugar quadro a quadro —
o giz não "ferve" e a lista de peças/pivôs/ordem de desenho é a prova de recorte da direção escolhida.

Pose escrita no ESPAÇO VISÍVEL (como `art/src/rc04/trilha.py`): bacia, inclinação do tronco e da cabeça, onde ficam os
pés, para onde vai a mão da frente (fração do alcance + direção) e o ângulo do cabo; braços e pernas saem por IK de 2
barras. Unidades = px de jogo (robô ~80 px), olhando para a direita, y para BAIXO, chão em y = 0, raiz em x = 0.
Ângulos em graus; tronco/cabeça positivos = para a frente; cabo: 0 = frente, −90 = para cima, ±180 = para trás.

Uso: python3 art/src/dv01/dv01.py [pranchas|tudo]   → art/out/dv01/
"""
import io
import math
import os
import sys

import cairosvg
from PIL import Image

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from papel import ellipse_d, rect_d, shape  # noqa: E402
from svg import shade  # noqa: E402

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..'))
OUT = os.path.join(RAIZ, 'art/out/dv01')

AZUL = '#4f86d9'          # P1 (mesma cor do elenco oficial)
INK = '#2a1a2e'
STEEL, STEEL_D, STEEL_L = '#9aa4ae', '#6b7783', '#c9d1d8'
JUNTA = '#4a5260'
WOOD, WOOD_D = '#c98a4b', '#8a5a2b'
YEL, YEL_D = '#f2c84b', '#c49a2a'
LARANJA = '#f08a3d'
CREME, CREME_D = '#f4f1ea', '#c9c2b4'
VISOR = '#1f2a3a'
BRILHO = '#9ff7c8'
AMBAR = '#ffcf5a'
FERRUGEM = '#b5653a'

_N = [0]


def sid(p='d'):
    _N[0] += 1
    return f'{p}{_N[0]}'


def S(d, fill, box, k=0.55, dens=1.2, **kw):
    """Forma de giz (k = escala do traço: a peça é desenhada em px de jogo e as pranchas ampliam)."""
    return shape(sid(), d, fill, _N[0] * 7 + 3, box, k=k, dens=dens, **kw)


def R(x, y, w, h, r, fill, **kw):
    return S(rect_d(x, y, w, h, min(r, w / 2, h / 2)), fill, (x - 1, y - 1, x + w + 1, y + h + 1), **kw)


def E(cx, cy, rx, ry, fill, **kw):
    return S(ellipse_d(cx, cy, rx, ry), fill, (cx - rx - 1, cy - ry - 1, cx + rx + 1, cy + ry + 1), **kw)


def P(pts, fill, **kw):
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    d = 'M' + ' L'.join(f'{x:.2f},{y:.2f}' for x, y in pts) + ' Z'
    return S(d, fill, (min(xs) - 1, min(ys) - 1, max(xs) + 1, max(ys) + 1), **kw)


def C(x, y, r, fill, op=1.0):
    """Círculo chapado sem giz (detalhe pequeno: rebite, brilho)."""
    return f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r:.2f}" fill="{fill}" fill-opacity="{op}"/>'


def L(x0, y0, x1, y1, w, col, op=1.0):
    return (f'<path d="M{x0:.2f},{y0:.2f} L{x1:.2f},{y1:.2f}" stroke="{col}" stroke-width="{w:.2f}" '
            f'stroke-linecap="round" stroke-opacity="{op}" fill="none"/>')


def capsula(L_, w, fill, **kw):
    """Segmento de membro: de (0,0) a (L,0), largura w."""
    r = w / 2
    d = (f'M0,{-r:.2f} L{L_:.2f},{-r:.2f} A{r:.2f},{r:.2f} 0 0 1 {L_:.2f},{r:.2f} L0,{r:.2f} '
         f'A{r:.2f},{r:.2f} 0 0 1 0,{-r:.2f} Z')
    return S(d, fill, (-r - 1, -r - 1, L_ + r + 1, r + 1), **kw)


def listras(x, y, w, h, n=3, ang=1.0, cor=INK, op=0.85):
    """Faixa de segurança: fundo amarelo + listras diagonais (recortadas no retângulo)."""
    cid = sid('c')
    out = [f'<clipPath id="{cid}"><path d="{rect_d(x, y, w, h, min(1.2, h / 2))}"/></clipPath>',
           R(x, y, w, h, 1.2, YEL)]
    passo = w / max(n, 1)
    g = [f'<g clip-path="url(#{cid})">']
    for i in range(-1, n + 2):
        x0 = x + i * passo
        g.append(f'<path d="M{x0:.2f},{y + h:.2f} L{x0 + passo * 0.5:.2f},{y + h:.2f} '
                 f'L{x0 + passo * 0.5 + h * ang:.2f},{y:.2f} L{x0 + h * ang:.2f},{y:.2f} Z" fill="{cor}" fill-opacity="{op}"/>')
    g.append('</g>')
    return ''.join(out + g)


# ------------------------------------------------------------------------------------------------ olhos (expressões)
# normal · ataque (decidido) · esforco (força) · susto (levou dano) · esquiva (foge) · piscar · alivio · erro (ops)
def olho_tela(x, y, rx, ry, expr, cor=BRILHO, olhar=1.0):
    """Olho de tela (A e C): forma do olho É a expressão; sem pupila separada (lê a 1×)."""
    if expr == 'piscar':
        return L(x - rx, y, x + rx, y, ry * 0.45, cor)
    if expr == 'esforco':   # > <
        return (L(x - rx, y - ry * 0.6, x + rx * 0.6, y, ry * 0.35, cor) + L(x + rx * 0.6, y, x - rx, y + ry * 0.6, ry * 0.35, cor))
    if expr == 'susto':
        return (f'<ellipse cx="{x:.2f}" cy="{y:.2f}" rx="{rx * 1.15:.2f}" ry="{ry * 1.25:.2f}" fill="{cor}"/>'
                + C(x + rx * 0.2 * olhar, y, rx * 0.35, VISOR))
    if expr in ('ataque', 'esquiva'):
        h = ry * (0.55 if expr == 'ataque' else 0.7)
        return f'<ellipse cx="{x + rx * 0.15 * olhar:.2f}" cy="{y + ry * 0.2:.2f}" rx="{rx:.2f}" ry="{h:.2f}" fill="{cor}"/>'
    if expr == 'erro':
        return (f'<ellipse cx="{x:.2f}" cy="{y:.2f}" rx="{rx * 0.9:.2f}" ry="{ry * 1.05:.2f}" fill="{cor}"/>'
                + C(x - rx * 0.25, y + ry * 0.25, rx * 0.3, VISOR))
    if expr == 'alivio':
        return (f'<path d="M{x - rx:.2f},{y + ry * 0.2:.2f} Q{x:.2f},{y - ry * 1.1:.2f} {x + rx:.2f},{y + ry * 0.2:.2f}" '
                f'stroke="{cor}" stroke-width="{ry * 0.45:.2f}" fill="none" stroke-linecap="round"/>')
    return (f'<ellipse cx="{x:.2f}" cy="{y:.2f}" rx="{rx:.2f}" ry="{ry:.2f}" fill="{cor}"/>'
            + C(x + rx * 0.3 * olhar, y - ry * 0.35, min(rx, ry) * 0.28, '#ffffff', 0.9))


def sobrancelha(x, y, w, expr, cor, esp=1.0):
    """Barra de LED/aba acima do olho: inclina com a expressão."""
    incl = {'ataque': 0.45, 'esforco': 0.5, 'susto': -0.35, 'erro': -0.45, 'esquiva': 0.2, 'alivio': -0.15}.get(expr, 0.0)
    dy = {'susto': -1.6, 'erro': -1.0}.get(expr, 0.0)
    return L(x - w / 2, y - incl * w / 2 + dy, x + w / 2, y + incl * w / 2 + dy, esp, cor)


# ================================================================================================ CONCEITO A
# OPERÁRIO DE BRINQUEDO — compacto, cabeção de tela com olhos grandes, capacete com giroflex, manoplas e botas grandes,
# marreta desproporcional. Personalidade: confiante e exibido ("deixa comigo").
def A_cabeca(cor, expr, olhar=1.0):
    o = []
    o.append(R(-15, -25, 31, 25, 8, cor))                        # caixa da cabeça (cor do jogador)
    o.append(R(-14, -4, 29, 4, 2, shade(cor, -0.22)))             # queixo/sombra
    o.append(R(-6, -21, 20, 16, 5, VISOR, k=0.45))                # tela do rosto (lado da frente)
    o.append(olho_tela(-0.5, -13.2, 2.6, 3.6, expr, olhar=olhar))
    o.append(olho_tela(7.6, -13.2, 2.9, 4.0, expr, olhar=olhar))
    o.append(sobrancelha(-0.5, -18.6, 5.2, expr, BRILHO, 1.1))
    o.append(sobrancelha(7.6, -18.9, 5.6, expr, BRILHO, 1.1))
    if expr in ('susto', 'erro'):
        o.append(E(4.5, -6.8, 1.6, 1.3, BRILHO, k=0.3))
    elif expr == 'esforco':
        o.append(L(1.0, -7.0, 8.5, -7.0, 1.2, BRILHO))
    o.append(R(-13.5, -15, 4, 8, 2, shade(cor, -0.3)))            # orelha/parafuso lateral
    o.append(C(-11.5, -11, 1.1, STEEL_L))
    # capacete de obra + giroflex
    o.append(S(f'M-16,-23 C-16,-35 15,-36 16,-24 L20,-23 C20,-21 -16,-21 -16,-23 Z', YEL, (-17, -37, 21, -20)))
    o.append(R(-9, -32.5, 18, 2.2, 1, YEL_D, k=0.4))
    o.append(R(-2, -38, 5, 4, 1.5, LARANJA, k=0.4))
    o.append(C(0.5, -37.2, 1.2, '#ffe6a8', 0.9))
    return ''.join(o)


def A_tronco(cor):
    o = [S(f'M-12,0 C-13,-9 -12,-17 -6,-19 L7,-19 C12,-17 13,-9 12,0 Z', cor, (-14, -20, 14, 1))]
    o.append(S(f'M-12,0 C-13,-6 -12.5,-11 -11,-14 L-9,-14 C-10,-8 -9.5,-3 -9,0 Z', shade(cor, -0.25), (-14, -15, -8, 1)))
    o.append(E(4, -11, 3.6, 3.6, CREME, k=0.35))                 # emblema (● do P1)
    o.append(C(4, -11, 1.5, cor))
    o.append(listras(-12, -4.5, 24, 4.2, n=4))
    return ''.join(o)


def A_bacia(cor):
    return R(-10, -3, 20, 8, 3.5, STEEL_D)


def A_coxa(cor, L_):
    return capsula(L_, 8.5, cor)


def A_canela(cor, L_):
    return capsula(L_, 8.0, cor) + E(0, 0, 3.6, 3.6, JUNTA, k=0.35)


def A_pe(cor):
    o = [S('M-6,-7 C-8,-7 -8,0 -6,0 L13,0 C15,0 15,-4 12,-6 L6,-8 Z', '#424a5a', (-9, -9, 16, 1))]
    o.append(R(-7, -2.2, 21, 2.6, 1.3, LARANJA, k=0.35))
    o.append(R(-3, -9.5, 7, 4, 1.5, '#424a5a', k=0.35))         # tornozelo
    return ''.join(o)


def A_braco(cor, L_):
    return capsula(L_, 7.0, cor)


def A_antebraco(cor, L_):
    return capsula(L_, 7.4, cor) + E(0, 0, 3.0, 3.0, JUNTA, k=0.3)


def A_mao(cor, fechada=True):
    o = [E(0, 0, 5.6, 5.2, CREME)]
    o.append(R(-3.5, -6.5, 7, 3.2, 1.5, CREME_D, k=0.35))       # punho da manopla
    if fechada:
        o.append(L(-2.5, 1.5, 3.0, 1.5, 0.9, CREME_D))
    return ''.join(o)


def A_marreta(cor, L_):
    o = [capsula(L_, 3.2, WOOD)]
    o.append(capsula(9, 3.6, '#5a3f2a', k=0.35))                 # empunhadura
    hx = L_
    o.append(R(hx - 8, -12, 16, 24, 2.5, STEEL))                 # cabeça enorme (perpendicular ao cabo)
    o.append(R(hx - 8, -12, 16, 3.5, 1.5, STEEL_D, k=0.35))
    o.append(R(hx - 8, 8.5, 16, 3.5, 1.5, STEEL_D, k=0.35))
    o.append(listras(hx - 8, -2.5, 16, 5, n=3, ang=0.8))
    return ''.join(o)


CONCEITO_A = {
    'id': 'A', 'nome': 'A · Operário de brinquedo',
    'frase': 'compacto, cabeção de tela com olhos grandes, manoplas e botas grandes, marreta desproporcional',
    'personalidade': 'confiante e exibido: "deixa comigo"',
    'coxa': 11.0, 'canela': 11.0, 'tornozelo': 3.0, 'perna_w': 8.5,
    'quadril_f': (2.5, 2.0), 'quadril_t': (-2.5, 2.0),
    'lombar': (0.0, -3.0), 'tronco_h': 19.0,
    'ombro_f': (3.0, -14.0), 'ombro_t': (-3.5, -15.0),
    'pescoco': (0.5, -18.0),
    'braco': 9.5, 'antebraco': 10.0,
    'cabo': 44.0, 'pegas': (12.0, 3.0),
    'cabeca_mao': 5.0,
    'partes': {'cabeca': A_cabeca, 'tronco': A_tronco, 'bacia': A_bacia, 'coxa': A_coxa, 'canela': A_canela,
               'pe': A_pe, 'braco': A_braco, 'antebraco': A_antebraco, 'mao': A_mao, 'marreta': A_marreta},
}


# ================================================================================================ CONCEITO B
# SUCATA CARISMÁTICA — barril de caldeira remendado com chaminé, cabeça de lata com UMA lente grande + um olhinho,
# balde amassado de capacete, braço da frente de pistão com garra, pés diferentes, marreta de bloco de ferro num cano
# com fita. Personalidade: improvisado e teimoso ("vai na marra").
def B_cabeca(cor, expr, olhar=1.0):
    o = []
    o.append(S('M-3,0 L3,0 L3.5,-2 L-3.5,-2 Z', STEEL_D, (-4, -3, 4, 1)))
    for i in range(3):                                            # pescoço sanfona
        o.append(R(-4, -3.2 - i * 1.6, 8, 1.4, 0.7, JUNTA if i % 2 else STEEL_D, k=0.3))
    o.append(R(-9, -24, 19, 18, 3.5, STEEL, ))                   # lata
    o.append(R(-9, -24, 19, 3, 1.5, STEEL_L, k=0.35))
    o.append(R(-9, -9.5, 19, 3.2, 1.2, STEEL_D, k=0.35))
    o.append(E(-5.5, -15, 1.6, 2.4, STEEL_D, k=0.3))             # amassado
    o.append(C(-6.5, -20.5, 0.7, JUNTA))
    o.append(C(-6.5, -11.5, 0.7, JUNTA))
    # lente grande (abertura = expressão)
    ab = {'susto': 3.6, 'erro': 3.2, 'ataque': 1.7, 'esforco': 1.2, 'esquiva': 2.0, 'piscar': 0.4, 'alivio': 2.6}.get(expr, 2.6)
    o.append(E(6.5, -15.5, 6.2, 6.2, '#3a3f4a', k=0.35))
    o.append(E(7.2, -15.5, 4.8, 4.8, VISOR, k=0.3))
    o.append(f'<ellipse cx="{7.4 + 0.6 * olhar:.2f}" cy="-15.5" rx="{min(ab, 3.4):.2f}" ry="{ab:.2f}" fill="{AMBAR}"/>')
    o.append(C(8.6, -17.5, 0.9, '#ffffff', 0.9))
    # olhinho de trás + aba de lata (sobrancelha)
    o.append(E(-1.5, -19.5, 1.7, 1.7, VISOR, k=0.3))
    o.append(C(-1.2, -19.5, 0.9 if expr != 'piscar' else 0.2, AMBAR))
    o.append(sobrancelha(7.0, -22.8, 9.0, expr, STEEL_D, 1.6))
    # balde amassado de capacete (cor do jogador), torto
    o.append(S('M-11,-23 L12,-25 L9.5,-35 L-7.5,-33.5 Z', cor, (-12, -36, 13, -22)))
    o.append(S('M-11.5,-23 L12.5,-25 L12.6,-23 L-11.4,-21 Z', shade(cor, -0.3), (-12, -26, 13, -20)))
    o.append(f'<path d="M-6,-33 Q1,-42 9,-34.5" stroke="{STEEL_D}" stroke-width="0.9" fill="none"/>')
    return ''.join(o)


def B_tronco(cor):
    o = [S('M-14,0 C-15,-10 -15,-22 -11,-28 L10,-28 C14,-22 15,-10 14,0 Z', cor, (-16, -29, 16, 1))]
    o.append(S('M-14,0 C-15,-10 -15,-20 -12,-26 L-9,-26 C-11.5,-18 -11.5,-8 -10.5,0 Z', shade(cor, -0.25), (-16, -27, -9, 1)))
    for y in (-24.5, -3.0):                                       # aros rebitados
        o.append(R(-14, y, 28, 2.6, 1.2, shade(cor, -0.35), k=0.35))
        for x in range(-11, 13, 5):
            o.append(C(x, y + 1.3, 0.55, STEEL_L))
    o.append(P([(-1, -21), (11.5, -20), (12.5, -8), (0.5, -9.5)], STEEL))   # remendo torto
    for x, y in ((0.5, -19.5), (10.5, -19), (11.2, -9.5), (1.6, -10.5)):
        o.append(C(x, y, 0.6, JUNTA))
    o.append(E(6.2, -14.5, 3.4, 3.4, CREME, k=0.3))              # manômetro
    o.append(L(6.2, -14.5, 8.4, -16.2, 0.7, '#c0392b'))
    o.append(R(-13, -36, 5, 10, 1.4, STEEL_D))                    # chaminé nas costas
    o.append(R(-14, -37.5, 7, 2.5, 1, JUNTA, k=0.3))
    return ''.join(o)


def B_bacia(cor):
    o = [R(-10, -3, 20, 8, 2.5, JUNTA)]
    for x in (-6, 0, 6):
        o.append(R(x - 1.5, -4.2, 3, 2, 0.6, JUNTA, k=0.3))       # dentes de engrenagem
    return ''.join(o)


def B_coxa(cor, L_):
    return capsula(L_, 6.5, STEEL_D) + capsula(L_ * 0.55, 7.8, STEEL, k=0.4)


def B_canela(cor, L_):
    o = [capsula(L_, 5.0, STEEL)]
    for i in range(4):                                            # mola
        x = 3 + i * (L_ - 6) / 3.5
        o.append(L(x, -3.2, x + 2.2, 3.2, 1.3, '#d4a24a'))
    o.append(E(0, 0, 3.4, 3.4, JUNTA, k=0.3))
    return ''.join(o)


def B_pe(cor, tras=False):
    if tras:   # botina velha
        o = [S('M-5,-7 C-7,-7 -7,0 -5,0 L11,0 C13,0 13,-3 10,-5 L4,-7.5 Z', '#6e4a33', (-8, -9, 14, 1))]
        o.append(R(-6, -1.8, 18, 2.2, 1, '#3f2c20', k=0.3))
        return ''.join(o)
    o = [P([(-7, 0), (14, 0), (13, -4.5), (-6, -4.5)], STEEL)]    # sapata de ferro de passar
    o.append(R(-7, -1.6, 21, 1.8, 0.8, STEEL_D, k=0.3))
    o.append(R(-3, -9, 6, 5, 1.5, STEEL_D, k=0.3))
    return ''.join(o)


def B_braco(cor, L_, tras=False):
    if tras:
        return capsula(L_, 3.6, STEEL_D)
    return capsula(L_, 6.0, STEEL)


def B_antebraco(cor, L_, tras=False):
    if tras:
        return capsula(L_, 3.6, STEEL_D) + E(0, 0, 2.2, 2.2, JUNTA, k=0.3)
    o = [capsula(L_, 8.5, cor)]                                   # antebraço de pistão (cor do jogador)
    o.append(R(2, -1.2, L_ - 4, 2.4, 1.2, STEEL_L, k=0.3))
    o.append(E(0, 0, 3.4, 3.4, JUNTA, k=0.3))
    return ''.join(o)


def B_mao(cor, fechada=True, tras=False):
    if tras:
        return E(0, 0, 3.4, 3.2, CREME_D) + L(-1.5, 0.8, 1.8, 0.8, 0.7, '#a69f92')
    o = [E(-1.0, 0, 3.6, 3.6, JUNTA, k=0.3)]                      # garra de 3 dedos
    for a in ((-50, 6.0), (0, 6.5), (50, 6.0)):
        ang = math.radians(a[0])
        x1, y1 = math.cos(ang) * a[1], math.sin(ang) * a[1]
        o.append(L(0, 0, x1, y1, 2.4, STEEL_D))
        o.append(L(x1, y1, x1 + math.cos(ang + (0.9 if a[0] <= 0 else -0.9)) * 2.4,
                   y1 + math.sin(ang + (0.9 if a[0] <= 0 else -0.9)) * 2.4, 2.0, STEEL_D))
    return ''.join(o)


def B_marreta(cor, L_):
    o = [capsula(L_, 3.0, STEEL_D)]                               # cano
    for x in (6, 14, L_ - 9):
        o.append(R(x, -2.1, 4, 4.2, 1, '#e8d26a' if x != 14 else AZUL, k=0.3))   # fita
    hx = L_
    o.append(R(hx - 7, -11, 14, 22, 2, FERRUGEM))                 # bloco de ferro
    o.append(R(hx - 7, -11, 14, 4, 1.5, shade(FERRUGEM, -0.3), k=0.35))
    o.append(E(hx, 2.5, 4.6, 4.6, STEEL_D, k=0.35))               # engrenagem parafusada
    for i in range(8):
        a = i * math.pi / 4
        o.append(C(hx + math.cos(a) * 4.8, 2.5 + math.sin(a) * 4.8, 1.1, STEEL_D))
    o.append(C(hx, 2.5, 1.4, STEEL_L))
    return ''.join(o)


CONCEITO_B = {
    'id': 'B', 'nome': 'B · Sucata carismática',
    'frase': 'barril de caldeira remendado, cabeça de lata com uma lente grande, garra de pistão, pés diferentes',
    'personalidade': 'improvisado e teimoso: "vai na marra"',
    'coxa': 12.0, 'canela': 12.5, 'tornozelo': 3.0, 'perna_w': 6.5,
    'quadril_f': (2.5, 2.0), 'quadril_t': (-2.5, 2.0),
    'lombar': (0.0, -3.0), 'tronco_h': 28.0,
    'ombro_f': (2.5, -21.0), 'ombro_t': (-4.0, -22.0),
    'pescoco': (1.0, -27.5),
    'braco': 11.0, 'antebraco': 11.5,
    'cabo': 46.0, 'pegas': (13.0, 4.0),
    'cabeca_mao': 5.5,
    'assimetrico': True,
    'partes': {'cabeca': B_cabeca, 'tronco': B_tronco, 'bacia': B_bacia, 'coxa': B_coxa, 'canela': B_canela,
               'pe': B_pe, 'braco': B_braco, 'antebraco': B_antebraco, 'mao': B_mao, 'marreta': B_marreta},
}


# ================================================================================================ CONCEITO C
# ATLETA MECÂNICO — peito em V com ombreira numerada, cintura fina, base larga, capacete compacto com viseira e olhos
# acesos, joelheiras claras, punhos e botas grandes de sola laranja, marreta longa com fita de empunhadura.
# Personalidade: competitivo e decidido ("bora!"). Tradução em papel e giz da direção do ref7 do usuário.
def C_cabeca(cor, expr, olhar=1.0):
    o = []
    o.append(R(-3.5, -3, 7, 3.5, 1.2, JUNTA, k=0.3))
    o.append(S('M-10,-4 C-11,-14 -9,-21 0,-22 C8,-22 12,-17 12,-11 L12,-4 Z', cor, (-12, -23, 13, -3)))
    o.append(S('M-10,-4 C-11,-12 -10,-17 -6,-20 L-4,-19 C-7,-15 -7,-9 -6,-4 Z', shade(cor, -0.25), (-12, -21, -3, -3)))
    o.append(S('M-1,-15.5 L13,-16.5 L13.5,-8.5 L-1,-9 Z', VISOR, (-2, -17, 14, -8), k=0.4))   # viseira
    vy = -12.6
    if expr == 'piscar':
        o.append(L(3, vy, 6.5, vy, 1.1, AMBAR) + L(8.5, vy, 12, vy, 1.1, AMBAR))
    elif expr == 'esforco':
        o.append(L(3, vy - 1.4, 6.5, vy, 1.3, AMBAR) + L(12, vy - 1.4, 8.5, vy, 1.3, AMBAR))
    elif expr in ('susto', 'erro'):
        o.append(E(4.8, vy, 1.8, 2.3, AMBAR, k=0.3) + E(10.2, vy, 1.8, 2.3, AMBAR, k=0.3))
    else:
        tilt = {'ataque': 1.3, 'esquiva': 0.6, 'alivio': -0.6}.get(expr, 0.3)
        o.append(f'<path d="M3,{vy - 1.0 + tilt:.2f} L6.8,{vy - 1.0 + tilt * 0.2:.2f} L6.8,{vy + 1.4:.2f} L3,{vy + 1.4:.2f} Z" fill="{AMBAR}"/>')
        o.append(f'<path d="M8.5,{vy - 1.0 + tilt * 0.2:.2f} L12.4,{vy - 1.0 - tilt * 0.4:.2f} L12.4,{vy + 1.4:.2f} L8.5,{vy + 1.4:.2f} Z" fill="{AMBAR}"/>')
    o.append(P([(2, -8.5), (13, -8), (11.5, -3.5), (1, -4)], STEEL_L))       # queixeira
    o.append(E(-4, -11, 3.0, 3.0, STEEL_D, k=0.3))                           # disco da orelha
    o.append(R(-2, -26, 3, 5, 1.2, STEEL_D, k=0.3))                          # antena curta
    o.append(C(-0.5, -26.5, 1.5, LARANJA))
    return ''.join(o)


def C_tronco(cor):
    o = [S('M-9,0 L9,0 L15,-20 C15,-25 11,-27 6,-27 L-9,-27 C-14,-27 -15,-23 -14,-19 Z', cor, (-16, -28, 16, 1))]
    o.append(S('M-9,0 L-6,0 L-10,-19 C-11,-23 -10,-26 -8,-27 L-9,-27 C-14,-27 -15,-23 -14,-19 Z', shade(cor, -0.25), (-15, -28, -5, 1)))
    o.append(R(-8, -8, 16, 8, 2, STEEL_D, k=0.4))                            # abdômen
    o.append(L(-6, -4.5, 6, -4.5, 0.8, JUNTA))
    o.append(listras(-4, -22.5, 16, 4.5, n=3, ang=0.9))                      # faixa de perigo no peito
    return ''.join(o)


def C_bacia(cor):
    o = [R(-10, -3, 20, 7, 2.5, STEEL_D)]
    o.append(R(-3, -2.5, 6, 5, 1.2, STEEL_L, k=0.3))
    return ''.join(o)


def C_coxa(cor, L_):
    return capsula(L_, 9.5, JUNTA) + capsula(L_ * 0.7, 10.0, cor, k=0.45)


def C_canela(cor, L_):
    o = [capsula(L_, 8.5, JUNTA)]
    o.append(capsula(L_ * 0.8, 9.5, cor, k=0.45))
    o.append(E(0.5, 0, 4.8, 4.2, CREME, k=0.35))                             # joelheira
    return ''.join(o)


def C_pe(cor):
    o = [S('M-6,-8 C-8,-8 -8,0 -6,0 L14,0 C16,0 16,-4 13,-6.5 L6,-9 Z', JUNTA, (-9, -10, 17, 1))]
    o.append(R(-7, -2.6, 22, 3.0, 1.4, LARANJA, k=0.35))
    o.append(S('M0,-8.5 L7,-8.5 L12,-5.5 L2,-5 Z', cor, (-1, -9, 13, -4), k=0.4))
    return ''.join(o)


def C_braco(cor, L_):
    return capsula(L_, 7.5, JUNTA)


def C_ombreira(cor):
    o = [S('M-7,3 C-8,-6 -2,-9 4,-8 C9,-7 10,-2 8,4 Z', cor, (-9, -10, 11, 5))]
    o.append(S('M-7,3 C-7.5,1 -6.8,-1 -6,-2 L8.6,0.5 L8,4 Z', shade(cor, -0.3), (-9, -3, 10, 5)))
    o.append(f'<text x="0.5" y="-0.8" font-family="DejaVu Sans" font-weight="bold" font-size="7" '
             f'text-anchor="middle" fill="{CREME}">1</text>')
    return ''.join(o)


def C_antebraco(cor, L_):
    o = [capsula(L_, 8.0, JUNTA)]
    o.append(S(f'M1,-5 L{L_ - 1:.1f},-4.6 L{L_ - 1:.1f},4.6 L1,5 Z', cor, (0, -6, L_, 6), k=0.45))   # manopla
    o.append(E(0, 0, 3.4, 3.4, STEEL_D, k=0.3))
    return ''.join(o)


def C_mao(cor, fechada=True):
    o = [E(0, 0, 5.4, 5.0, '#3b4250')]
    o.append(L(-2.6, -2.5, -2.6, 2.5, 0.9, '#5b6372'))
    o.append(L(0.4, -3.0, 0.4, 3.0, 0.9, '#5b6372'))
    return ''.join(o)


def C_marreta(cor, L_):
    o = [capsula(L_, 3.0, '#5b4636')]
    o.append(capsula(13, 3.6, VISOR, k=0.3))                                 # fita de empunhadura
    for x in (2, 5, 8, 11):
        o.append(L(x, -1.8, x + 1.6, 1.8, 0.5, '#4b5a72'))
    hx = L_
    o.append(R(hx - 7.5, -10.5, 15, 21, 2, STEEL))
    o.append(R(hx - 7.5, -10.5, 15, 3, 1.4, STEEL_L, k=0.3))
    o.append(R(hx - 7.5, 7.5, 15, 3, 1.4, STEEL_D, k=0.3))
    o.append(listras(hx - 7.5, -3, 15, 6, n=3, ang=0.9))
    return ''.join(o)


CONCEITO_C = {
    'id': 'C', 'nome': 'C · Atleta mecânico',
    'frase': 'peito em V com ombreira numerada, base larga, capacete com viseira e olhos acesos, punhos e botas grandes',
    'personalidade': 'competitivo e decidido: "bora!"',
    'coxa': 14.0, 'canela': 14.0, 'tornozelo': 3.5, 'perna_w': 9.5,
    'quadril_f': (3.0, 1.5), 'quadril_t': (-3.0, 1.5),
    'lombar': (0.0, -3.0), 'tronco_h': 27.0,
    'ombro_f': (4.0, -22.0), 'ombro_t': (-5.0, -22.5),
    'pescoco': (1.5, -26.5),
    'braco': 12.0, 'antebraco': 12.0,
    'cabo': 52.0, 'pegas': (14.0, 3.5),
    'cabeca_mao': 5.2,
    'ombreira': True,
    'partes': {'cabeca': C_cabeca, 'tronco': C_tronco, 'bacia': C_bacia, 'coxa': C_coxa, 'canela': C_canela,
               'pe': C_pe, 'braco': C_braco, 'antebraco': C_antebraco, 'mao': C_mao, 'marreta': C_marreta},
}

CONCEITOS = [CONCEITO_A, CONCEITO_B, CONCEITO_C]


# ================================================================================================ cinemática
def rot(v, a):
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    return (v[0] * c - v[1] * s, v[0] * s + v[1] * c)


def soma(a, b):
    return (a[0] + b[0], a[1] + b[1])


def ang(a, b):
    return math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))


def ik2(raiz, alvo, l1, l2, prefere):
    """Junta do meio de 2 barras; devolve (meio, ponta alcançada)."""
    dx, dy = alvo[0] - raiz[0], alvo[1] - raiz[1]
    d = max(min(math.hypot(dx, dy), l1 + l2 - 0.01), abs(l1 - l2) + 0.01)
    th = math.atan2(dy, dx)
    al = math.acos(max(-1.0, min(1.0, (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d))))
    c1 = (raiz[0] + math.cos(th + al) * l1, raiz[1] + math.sin(th + al) * l1)
    c2 = (raiz[0] + math.cos(th - al) * l1, raiz[1] + math.sin(th - al) * l1)
    fim = (raiz[0] + math.cos(th) * d, raiz[1] + math.sin(th) * d)
    return (c1 if prefere(c1) >= prefere(c2) else c2), fim


POSE_BASE = {
    'x': 0.0, 'agacha': 1.0, 'bx': 0.0, 'bacia': 0.0, 'tronco': 4.0, 'cab': 0.0, 'olhar': 1.0,
    'pf': (7.0, 0.0, 0.0), 'pt': (-7.0, 0.0, 0.0),   # pé: (x no chão, altura, ângulo)
    'mao': (0.75, 60.0), 'cabo': -140.0, 'pegas': None, 'solta_t': False, 'mao_t': (0.8, 100.0),
    'expr': 'normal', 'cot': 'baixo', 'marreta_atras': False,
}


def resolve(c, pose):
    """Pose (espaço visível) → posição/ângulo de cada peça. Devolve dict de juntas + avisos."""
    p = dict(POSE_BASE)
    p.update(pose)
    av = []
    perna = c['coxa'] + c['canela']
    h0 = perna + c['tornozelo'] - 0.8
    quadril = (p['x'] + p['bx'], -(h0 - p['agacha']) - 2.0)
    J = {'quadril': quadril, 'bacia_a': p['bacia']}
    # tronco: pivô lombar na bacia; inclina para a frente com +ang
    lomb = soma(quadril, rot(c['lombar'], p['bacia']))
    J['lombar'] = lomb
    J['tronco_a'] = p['tronco']
    for nome in ('ombro_f', 'ombro_t', 'pescoco'):
        J[nome] = soma(lomb, rot(c[nome], p['tronco']))
    J['cab_a'] = p['tronco'] + p['cab']
    # pernas
    for lado, chave in (('f', 'pf'), ('t', 'pt')):
        px, alt, pa = p[chave]
        tornoz = (p['x'] + px, -c['tornozelo'] - alt)
        q = soma(quadril, rot(c['quadril_' + lado], p['bacia']))
        joelho, fim = ik2(q, tornoz, c['coxa'], c['canela'], lambda j: j[0])   # joelho para a frente
        if math.hypot(fim[0] - tornoz[0], fim[1] - tornoz[1]) > 0.6:
            av.append(f'pé {lado} fora do alcance ({math.hypot(fim[0] - tornoz[0], fim[1] - tornoz[1]):.1f} px)')
        J['quadril_' + lado], J['joelho_' + lado], J['tornoz_' + lado] = q, joelho, fim
        J['pe_' + lado + '_a'] = pa
    # mão da frente: fração do alcance + direção a partir do ombro da frente
    alc = c['braco'] + c['antebraco']
    fr, dirm = p['mao']
    mf = soma(J['ombro_f'], (math.cos(math.radians(dirm)) * alc * fr, math.sin(math.radians(dirm)) * alc * fr))
    ca = p['cabo']
    u = (math.cos(math.radians(ca)), math.sin(math.radians(ca)))
    pegas = p['pegas'] or c['pegas']
    ponta = (mf[0] - u[0] * pegas[0], mf[1] - u[1] * pegas[0])       # ponta do cabo (pé da marreta)
    J['cabo_ponta'], J['cabo_a'] = ponta, ca
    J['cabeca_marreta'] = (ponta[0] + u[0] * c['cabo'], ponta[1] + u[1] * c['cabo'])
    mt = (ponta[0] + u[0] * pegas[1], ponta[1] + u[1] * pegas[1])
    if p['solta_t']:
        fr2, d2 = p['mao_t']
        mt = soma(J['ombro_t'], (math.cos(math.radians(d2)) * alc * fr2, math.sin(math.radians(d2)) * alc * fr2))
    cima = p['cot'] == 'cima'
    for lado, alvo in (('f', mf), ('t', mt)):
        o = J['ombro_' + lado]
        cot, fim = ik2(o, alvo, c['braco'], c['antebraco'], (lambda j: -j[1]) if cima else (lambda j: j[1] - 0.3 * j[0]))
        if math.hypot(fim[0] - alvo[0], fim[1] - alvo[1]) > 0.8:
            av.append(f'mão {lado} fora do alcance ({math.hypot(fim[0] - alvo[0], fim[1] - alvo[1]):.1f} px)')
        J['cotovelo_' + lado], J['mao_' + lado] = cot, fim
    J['p'] = p
    J['avisos'] = av
    return J


# ================================================================================================ desenho
_CACHE = {}


def peca(c, nome, cor, *args):
    """Peça desenhada uma vez por (conceito, peça, cor, args) — o giz não muda de um quadro para o outro."""
    k = (c['id'], nome, cor) + tuple(args)
    if k not in _CACHE:
        f = c['partes'][nome]
        _CACHE[k] = f(cor, *args)
    return _CACHE[k]


def g(svg, pos, a, extra=''):
    return f'<g transform="translate({pos[0]:.3f},{pos[1]:.3f}) rotate({a:.3f})"{extra}>{svg}</g>'


def desenha(c, pose, cor=AZUL, sombra=True):
    """SVG (corpo) do robô na pose, em px de jogo."""
    J = resolve(c, pose)
    p = J['p']
    tras = c.get('assimetrico', False)
    esc_t = shade(cor, -0.28)              # membros do fundo: cor escurecida (profundidade)
    o = []
    if sombra:
        o.append(f'<ellipse cx="{(J["tornoz_f"][0] + J["tornoz_t"][0]) / 2:.2f}" cy="0.5" rx="16" ry="2.4" fill="{INK}" fill-opacity="0.18"/>')

    def braco(lado, cor_b):
        kw = (True,) if (tras and lado == 't') else ()
        o.append(g(peca(c, 'braco', cor_b, c['braco'], *kw), J['ombro_' + lado], ang(J['ombro_' + lado], J['cotovelo_' + lado])))
        o.append(g(peca(c, 'antebraco', cor_b, c['antebraco'], *kw), J['cotovelo_' + lado], ang(J['cotovelo_' + lado], J['mao_' + lado])))

    def mao(lado, cor_b):
        kw = (True, True) if (tras and lado == 't') else (True,)
        a = J['cabo_a'] if not (lado == 't' and p['solta_t']) else ang(J['cotovelo_t'], J['mao_t'])
        o.append(g(peca(c, 'mao', cor_b, *kw), J['mao_' + lado], a))

    def perna(lado, cor_b):
        kw = (True,) if (tras and lado == 't' and c['id'] == 'B') else ()
        o.append(g(peca(c, 'coxa', cor_b, c['coxa']), J['quadril_' + lado], ang(J['quadril_' + lado], J['joelho_' + lado])))
        o.append(g(peca(c, 'canela', cor_b, c['canela']), J['joelho_' + lado], ang(J['joelho_' + lado], J['tornoz_' + lado])))
        o.append(g(peca(c, 'pe', cor_b, *kw), (J['tornoz_' + lado][0], J['tornoz_' + lado][1] + c['tornozelo']), J['pe_' + lado + '_a']))

    def marreta():
        o.append(g(peca(c, 'marreta', cor, c['cabo']), J['cabo_ponta'], J['cabo_a']))

    braco('t', esc_t)
    mao('t', esc_t)
    perna('t', esc_t)
    if p['marreta_atras']:
        marreta()
    o.append(g(peca(c, 'bacia', cor), J['quadril'], J['bacia_a']))
    o.append(g(peca(c, 'tronco', cor), J['lombar'], J['tronco_a']))
    perna('f', cor)
    o.append(g(peca(c, 'cabeca', cor, p['expr'], round(p['olhar'], 1)), J['pescoco'], J['cab_a']))
    if not p['marreta_atras']:
        marreta()
    braco('f', cor)
    if c.get('ombreira'):
        if ('ombreira', cor) not in _CACHE:
            _CACHE[('ombreira', cor)] = C_ombreira(cor)
        ab = ang(J['ombro_f'], J['cotovelo_f']) - 90.0 - J['tronco_a']      # braço em relação ao tronco
        ab = (ab + 180.0) % 360.0 - 180.0
        o.append(g(_CACHE[('ombreira', cor)], J['ombro_f'], J['tronco_a'] + 0.35 * ab))
    mao('f', cor)
    return ''.join(o), J


def svg_doc(w, h, corpo, vb):
    x0, y0, vw, vh = vb
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="{x0} {y0} {vw} {vh}">'
            f'{corpo}</svg>')


def png(c, pose, escala, cor=AZUL, caixa=(-75, -125, 165, 133), sombra=True):
    """PNG RGBA do robô; caixa = (x0, y0, w, h) em px de jogo; escala = px de tela por px de jogo."""
    corpo, J = desenha(c, pose, cor, sombra)
    w, h = int(caixa[2] * escala), int(caixa[3] * escala)
    s = svg_doc(w, h, corpo, caixa)
    im = Image.open(io.BytesIO(cairosvg.svg2png(bytestring=s.encode())))
    return im.convert('RGBA'), J


def silhueta(im, cor=(28, 24, 34, 255)):
    a = im.split()[3].point(lambda v: 255 if v > 90 else 0)
    out = Image.new('RGBA', im.size, (0, 0, 0, 0))
    out.paste(Image.new('RGBA', im.size, cor), mask=a)
    return out


# ================================================================================================ poses-chave
# Mesmas intenções para os três; cada conceito ajusta a atuação (personalidade) por cima.
POSES = {
    'guarda': {'agacha': 2.0, 'tronco': 5.0, 'cab': -3.0, 'pf': (8.0, 0, 0), 'pt': (-8.0, 0, 0),
               'mao': (0.62, 75.0), 'cabo': -128.0, 'expr': 'normal'},
    'corrida': {'agacha': 3.0, 'bx': 3.0, 'tronco': 20.0, 'cab': -12.0, 'pf': (14.0, 5.0, -18), 'pt': (-11.0, 2.0, 25),
                'mao': (0.55, 110.0), 'cabo': -160.0, 'expr': 'ataque'},
    'golpe': {'agacha': 7.0, 'bx': 5.0, 'tronco': 34.0, 'cab': -18.0, 'pf': (17.0, 0, 0), 'pt': (-12.0, 0, 12),
              'mao': (0.95, 22.0), 'cabo': 35.0, 'expr': 'esforco'},
    'reacao': {'agacha': 1.0, 'bx': -5.0, 'tronco': -22.0, 'cab': -16.0, 'pf': (10.0, 6.0, -25), 'pt': (-10.0, 0, 0),
               'mao': (0.8, -60.0), 'cabo': -55.0, 'expr': 'susto', 'solta_t': True, 'mao_t': (0.85, -20.0), 'cot': 'cima'},
}
AJUSTE = {
    # A: marreta deitada no ombro, peito estufado (confiança); corre com ela no ombro
    'A': {'guarda': {'tronco': -3.0, 'cab': -7.0, 'mao': (0.5, 80.0), 'cabo': -158.0, 'pegas': (7.0, 1.0)},
          'corrida': {'mao': (0.5, 95.0), 'cabo': -165.0, 'pegas': (7.0, 1.0)},
          'golpe': {}, 'reacao': {}},
    # B: encurvado, apoiado na marreta como numa bengala; corre arrastando a marreta no chão
    'B': {'guarda': {'tronco': 16.0, 'cab': 8.0, 'agacha': 3.0, 'mao': (0.62, 35.0), 'cabo': 54.0, 'pegas': (3.0, 9.0),
                     'expr': 'normal'},
          'corrida': {'tronco': 26.0, 'mao': (0.8, 118.0), 'cabo': 152.0, 'pegas': (3.0, 10.0), 'marreta_atras': True},
          'golpe': {}, 'reacao': {}},
    # C: base larga, marreta apontada para a frente na altura do peito (en garde); corre com ela atravessada
    'C': {'guarda': {'agacha': 5.0, 'tronco': 12.0, 'cab': -8.0, 'pf': (11.0, 0, 0), 'pt': (-11.0, 0, 0),
                     'mao': (0.7, 55.0), 'cabo': -18.0, 'pegas': (12.0, 2.0)},
          'corrida': {'tronco': 24.0, 'mao': (0.55, 85.0), 'cabo': -142.0},
          'golpe': {}, 'reacao': {'mao': (0.9, -150.0), 'cabo': -95.0, 'mao_t': (0.85, -40.0)}},
}


def no_piso(c, pose, voo=0.0):
    """A cabeça da marreta não entra no chão: a mão da frente SOBE o que faltar (a marreta inteira sobe junto, sem girar
    nem estalar) — o "levanta um pouco" de quem arrasta a marreta. Devolve (pose, px que subiu)."""
    hw, hh = 8.0, 12.0                                  # meia cabeça ao longo do cabo / de lado (a maior dos conceitos)
    J = resolve(c, pose)
    a = math.radians(J['p']['cabo'])
    fundo = J['cabeca_marreta'][1] - voo + hw * abs(math.sin(a)) + hh * abs(math.cos(a))
    if fundo <= 0.3:
        return pose, 0.0
    alc = c['braco'] + c['antebraco']
    o = J['ombro_f']
    vx, vy = J['mao_f'][0] - o[0], J['mao_f'][1] - o[1] - fundo
    fr = min(1.0, math.hypot(vx, vy) / alc)
    return dict(pose, mao=(fr, math.degrees(math.atan2(vy, vx)))), fundo


def pose_de(c, nome, **extra):
    p = dict(POSES[nome])
    p.update(AJUSTE.get(c['id'], {}).get(nome, {}))
    p.update(extra)
    return no_piso(c, p)[0]


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    tiras = []
    for c in CONCEITOS:
        linha = []
        for nome in ('guarda', 'corrida', 'golpe', 'reacao'):
            im, J = png(c, pose_de(c, nome), 3.0)
            if J['avisos']:
                print(c['id'], nome, J['avisos'])
            linha.append(im)
        w = sum(i.width for i in linha)
        t = Image.new('RGBA', (w, linha[0].height), (236, 239, 244, 255))
        x = 0
        for i in linha:
            t.alpha_composite(i, (x, 0))
            x += i.width
        tiras.append(t)
    H = sum(t.height for t in tiras)
    folha = Image.new('RGBA', (tiras[0].width, H), (236, 239, 244, 255))
    y = 0
    for t in tiras:
        folha.alpha_composite(t, (0, y))
        y += t.height
    folha.convert('RGB').save(os.path.join(OUT, 'rascunho_poses.png'))
    print('ok', os.path.join(OUT, 'rascunho_poses.png'))
