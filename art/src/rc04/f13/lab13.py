#!/usr/bin/env python3
"""RC04 F1.3 — laboratório (réplica do rig real; nada é gravado em data/ e nada entra no jogo).

- `geometria(nome)`: CÓPIA experimental do rig com UM parâmetro mudado (braços, cabo ou pegas); ao sair, volta ao
  original. 'G0' = geometria oficial (controle). O alvo fica sempre a 62 px.
- `golpe_topo(px, a)`: marreta com o PRIMEIRO TOQUE da face no topo do alvo (canto mais baixo da face em (px, −70)).
- `avalia(...)`: monta a pose no rig e mede o que importa no impacto (ângulo da face, braços, olhar, equilíbrio, mãos
  e cabo longe da viseira).
"""
import cmath
import contextlib
import math
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, '..', 'f12'))
import estudo as E  # noqa: E402

T, BR = E.T, E.BR
TOPO = -70.0                     # topo do boneco de treino (y); caixa x 49…75
GEOMETRIAS = {
    'G0': ('geometria oficial (controle)', {}),
    'B+': ('braços +15 % (13 + 13 → 15 + 15)', {'braco': 15, 'antebraco': 15}),
    'C-': ('cabo −15 % (60 → 51)', {'comp': 51}),
    'P+': ('pegas 10 px mais perto da cabeça (4 / 14 → 14 / 24 do fim do cabo)', {'pega1': 14, 'pega2': 24}),
}


@contextlib.contextmanager
def geometria(nome):
    mud = GEOMETRIAS[nome][1]
    antes = []
    for k, v in mud.items():
        alvo = T.FE if k in ('comp', 'pega1', 'pega2') else T.D
        antes.append((alvo, k, alvo[k]))
        alvo[k] = v
    E.ALC = (T.D['braco'] + T.D['antebraco']) * 0.97
    try:
        yield
    finally:
        for alvo, k, v in antes:
            alvo[k] = v
        E.ALC = (T.D['braco'] + T.D['antebraco']) * 0.97


def golpe_topo(px, a):
    """[hx, hy, a]: cabeça da marreta com o canto mais baixo da face tocando (px, −70); cabo plano → meio da face."""
    ar = math.radians(a)
    d, n = complex(math.cos(ar), math.sin(ar)), complex(-math.sin(ar), math.cos(ar))
    cx, cy = E.FE['cabeca']
    if abs(math.sin(ar)) < 1e-3:
        toque = n * cy / 2
    else:
        toque = max((n * cy / 2 + d * cx / 2, n * cy / 2 - d * cx / 2), key=lambda c: c.imag)
    fim = complex(px, TOPO) - toque
    return [fim.real, fim.imag, a]


def viseira(J):
    """Centro da viseira e direção para onde ela olha (igual ao desenho do rig)."""
    cs = T.D['cabeca']
    ca = J['cabeca_a']
    centro = J['cabeca'] + T.rot(complex(cs[0] * 0.275, -cs[1] * 0.58), ca)
    return centro, cmath.exp(1j * ca)


def olhar_erro(J, ponto):
    c, f = viseira(J)
    v = ponto - c
    return abs(math.degrees(cmath.phase(v / f)))


def dist_seg(p, a, b):
    ab = b - a
    t = max(0.0, min(1.0, ((p - a) * ab.conjugate()).real / max(abs(ab) ** 2, 1e-9)))
    return abs(p - (a + ab * t))


def medidas(J, ponto=None):
    """Medidas do impacto (ou de qualquer pose) — o que se vê, em px do rig e graus."""
    cs = T.D['cabeca']
    centro_cab = J['cabeca'] + T.rot(complex(0, -cs[1] * 0.5), J['cabeca_a'])
    maos = (J['mao0'] + J['mao1']) / 2
    b0, b1 = J['base']
    cm = J['cm'].real
    m = {
        'face_graus': math.degrees(cmath.phase(J['normal'])) - 90.0,       # 0 = face plana no topo
        'bracos': (round(J['ext'][0], 2), round(J['ext'][1], 2)),
        'equilibrio': min(cm - b0, b1 - cm),
        'maos_cabeca': abs(maos - centro_cab),
        'cabo_cabeca': dist_seg(centro_cab, J['ferr_piv'], J['ferr_fim']),
        'maos_y': maos.imag,
        'bacia_y': J['bacia'].imag,
        'tronco': math.degrees(J['incl']),
    }
    if ponto is not None:
        m['olhar'] = olhar_erro(J, ponto)
    return m


def ponto_toque(J):
    """Ponto da face mais perto do alvo (onde o primeiro toque acontece)."""
    n, d = J['normal'], J['ferr_dir']
    a = J['ferr_fim'] + n * E.FE['cabeca'][1] / 2
    pts = [a + d * E.FE['cabeca'][0] * (i / 20.0 - 0.5) for i in range(21)]
    return min(pts, key=lambda p: T.dist_caixa(p, E.ALVO))


def viseira_visivel(J):
    """Fração da viseira NÃO coberta pelo que o rig desenha por cima da cabeça (braço da frente, mãos, marreta)."""
    cs = T.D['cabeca']
    ca, cab = J['cabeca_a'], J['cabeca']
    x0, w = cs[0] * 0.05, cs[0] * 0.45
    y0, h = -cs[1] * 0.72, cs[1] * 0.28
    caps = [(J['ombro_f'], J['cot1'], 4.25), (J['cot1'], J['mao1'], 3.75), (J['mao0'], J['mao0'], 3.4),
            (J['mao1'], J['mao1'], 3.4), (J['ferr_piv'] - J['ferr_dir'] * 4, J['ferr_fim'], 2.25)]
    cx, cy = E.FE['cabeca']
    ang = cmath.phase(J['ferr_dir'])
    livres = tot = 0
    for i in range(8):
        for k in range(4):
            p = cab + T.rot(complex(x0 + w * (i + 0.5) / 8, y0 + h * (k + 0.5) / 4), ca)
            tot += 1
            if any(dist_seg(p, a, b) <= r for a, b, r in caps):
                continue
            q = T.rot(p - J['ferr_fim'], -ang)
            if abs(q.real) <= cx / 2 and abs(q.imag) <= cy / 2:
                continue
            livres += 1
    return livres / tot
