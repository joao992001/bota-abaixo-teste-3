#!/usr/bin/env python3
"""RC04 F1.4 · E02 — "I01-alto": mesmo ângulo da face (−17,5°), mesmo ponto de contato (px 62 no topo do alvo), geometria
oficial, pés da variante "apoios" (trás −17 com calcanhar 8, frente 12) — e as MÃOS 10–15 px abaixo do topo da cabeça
(o corpo fica mais acima das mãos). Mesma busca semeada e mesmos critérios de leitura da F1.3 (`variantes.py`); a escolha
final é visual (silhueta a 1x), não pela nota.

  python3 art/src/rc04/f14/e02.py   → art/src/rc04/f14/e02.json
"""
import json
import os
import random
import sys
from multiprocessing import Pool

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, '..', 'f13'))
import lab13 as L  # noqa: E402
import variantes as V  # noqa: E402

E = L.E
A = -17.5
PES = (-17, 12)          # (pé de trás x, pé da frente x) — variante "apoios"


def topo_cabeca(J):
    """y do topo da cabeça (mesma conta de f13/fronteira.py)."""
    cs = L.T.D['cabeca']
    return (J['cabeca'] + L.T.rot(complex(0, -cs[1]), J['cabeca_a'])).imag


def rel_maos(J):
    """+ = mãos abaixo do topo da cabeça (px)."""
    return ((J['mao0'] + J['mao1']) / 2).imag - topo_cabeca(J)


def tarefa(seed):
    random.seed(1000 + seed)
    res = []
    for _ in range(9000):
        v = [random.choice(range(-40, -25)), random.choice(range(0, 46, 5)), random.choice((0.6, 0.7, 0.8, 0.9, 1.0)),
             random.choice(range(-8, 9, 2)), 62, A, random.choice((0, 1, 2, 3)), random.choice((-4, -2, 0, 2, 4)),
             random.choice((0, 4, 8, 12)), PES[1], PES[0]]
        r = V.avalia(v)
        if r is None:
            continue
        p, J, m, vis = r
        rel = rel_maos(J)
        res.append([round(V.nota(v, J, m, vis), 3), round(rel, 1), v])
    return res


if __name__ == '__main__':
    with Pool(4) as pl:
        brutos = sum(pl.map(tarefa, range(8)), [])
    # referência: I01 (a pose da P04, com os pés da variante apoios)
    ref = list(V.__dict__.get('V8', [-28, 40, 0.7, 4, 62, -17.5, 1, 4, 8, 19, -17]))
    ref[9], ref[10] = PES[1], PES[0]
    r0 = V.avalia(ref)
    out = {'I01': {'v': ref, 'rel_maos': round(rel_maos(r0[1]), 1) if r0 else None, 'nota': round(V.nota(ref, r0[1], r0[2], r0[3]), 3) if r0 else None},
           'viaveis': len(brutos), 'faixas': {}}
    for lo, hi in ((4, 8), (8, 12), (10, 15), (15, 20)):
        f = [b for b in brutos if lo <= b[1] <= hi]
        f.sort(key=lambda b: -b[0])
        out['faixas']['%d-%d' % (lo, hi)] = {'n': len(f), 'top': f[:6]}
    json.dump(out, open(os.path.join(AQUI, 'e02.json'), 'w'), indent=1)
    print('viáveis', len(brutos), 'I01', out['I01'])
    for k, d in out['faixas'].items():
        print(k, d['n'], [(b[0], b[1], b[2][:4], b[2][6:9]) for b in d['top'][:4]])


def candidatos():
    """[(rótulo, v)] para a comparação visual: I01 (P04 apoios) e as melhores I01-alto por faixa de altura das mãos."""
    d = json.load(open(os.path.join(AQUI, 'e02.json')))
    it = [('I01 (P04) · mãos %.0f px abaixo do topo' % d['I01']['rel_maos'], d['I01']['v'])]
    for faixa in ('8-12', '10-15', '15-20'):
        b = d['faixas'][faixa]['top'][0]
        it.append(('I01-alto · mãos %.0f px abaixo' % b[1], b[2]))
    return it


def pranchas():
    sys.path.insert(0, os.path.join(AQUI, '..', 'f13'))
    import pranchas13 as P13
    it = []
    for rot, v in candidatos():
        p, J, m, vis = V.avalia(v)
        it.append((rot, 'G0', J, None))
        print(rot, 'tronco', v[1], 'bacia', v[0], 'braços', [round(x, 2) for x in J['ext']], 'equilíbrio %.1f' % m['equilibrio'],
              'olhar %.0f' % m['olhar'], 'viseira %.2f' % vis)
    out = os.path.join(AQUI, '..', '..', '..', 'out', 'rc04', 'f14')
    os.makedirs(out, exist_ok=True)
    P13.limpa(it, os.path.join(out, 'E02_impacto_limpo.png'), k=3.4)
    P13.silhuetas(it, os.path.join(out, 'E02_impacto_silhuetas.png'))
