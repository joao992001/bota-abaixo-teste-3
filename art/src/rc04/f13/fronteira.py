#!/usr/bin/env python3
"""RC04 F1.3 — fronteira 'ângulo da face × altura das mãos' (o limite que o alvo à altura da cabeça impõe).

Para cada geometria e cada ângulo do cabo no impacto, entre as poses viáveis da busca (`impacto.py`) que também passam
nos critérios de leitura (olhar ≤ 25°, equilíbrio ≥ 4 px, bacia não mais baixa que −39, cabo ≥ 6 px da cabeça, viseira
≥ 85 % visível), guarda a pose com as MÃOS MAIS BAIXAS (medidas em relação ao topo da cabeça; + = abaixo do topo).

  python3 art/src/rc04/f13/fronteira.py   (precisa de out/rc04_f13/impacto_busca.json)
      → art/src/rc04/f13/fronteira.json
"""
import json
import os
import sys
from multiprocessing import Pool

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import lab13 as L  # noqa: E402
import impacto as I  # noqa: E402

E, T = L.E, L.T
RAIZ = os.path.normpath(os.path.join(AQUI, '..', '..', '..', '..'))
D = json.load(open(os.path.join(RAIZ, 'out', 'rc04_f13', 'impacto_busca.json')))
IX = {c: i for i, c in enumerate(D['campos'])}


def legivel(r):
    return (r[IX['olhar']] <= 25 and r[IX['equilibrio']] >= 4 and r[IX['by']] >= -39 and r[IX['cabo_cabeca']] >= 6)


def topo_cabeca(J):
    cs = T.D['cabeca']
    return (J['cabeca'] + T.rot(complex(0, -cs[1]), J['cabeca_a'])).imag


def pose_de(r):
    return I.pose(*r[:8])


def calcula(g):
    por_a = {}
    with L.geometria(g):
        for r in D['poses'][g]:
            if not legivel(r):
                continue
            J = E.junta(pose_de(r))
            if L.viseira_visivel(J) < 0.85:
                continue
            maos = ((J['mao0'] + J['mao1']) / 2).imag
            rel = maos - topo_cabeca(J)          # + = mãos abaixo do topo da cabeça
            a = r[IX['a']]
            if a not in por_a or rel > por_a[a][0]:
                por_a[a] = (round(rel, 1), r)
    return g, {str(a): v for a, v in sorted(por_a.items())}


if __name__ == '__main__':
    with Pool(4) as p:
        res = dict(p.map(calcula, list(L.GEOMETRIAS)))
    json.dump({'campos': D['campos'], 'fronteira': res}, open(os.path.join(AQUI, 'fronteira.json'), 'w'), indent=0)
    for g, v in res.items():
        print(g, ' '.join('%s:%+.0f' % (a, x[0]) for a, x in v.items()))
