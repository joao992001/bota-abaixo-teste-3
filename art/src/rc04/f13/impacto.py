#!/usr/bin/env python3
"""RC04 F1.3 — busca controlada da pose de IMPACTO no rig real (réplica) para cada geometria de `lab13.GEOMETRIAS`.

Família de corpo varrida (a mesma para todas as geometrias): base dos pés (larga −20/18 ou média −15/14, chapados),
bacia x (−14…6) e altura (−42…−26), inclinação do tronco 0…60° com costas retas (lombar = 0,9 × tronco, giro da bacia
= 0,16 × tronco), ombros baixos [2, 4] ou altos [1, −2]; marreta com o PRIMEIRO TOQUE no topo do alvo (px 50…74) e cabo
de −45° a +5°. A cabeça (viseira) é virada para o ponto de contato dentro de −30…+20°.
Só entram poses que o rig monta SEM correção (mãos nas pegas, pernas alcançando os pés).

  python3 art/src/rc04/f13/impacto.py      → out/rc04_f13/impacto_busca.json (todas as poses viáveis; ~30 MB, fora do git)
                                            + art/src/rc04/f13/impacto_contagem.json (contagens por geometria)
"""
import json
import math
import os
import sys
from multiprocessing import Pool

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import lab13 as L  # noqa: E402

E, T = L.E, L.T
PES = {'larga': {'t': [-20, 0, 0], 'f': [18, 0, 0]}, 'media': {'t': [-15, 0, 0], 'f': [14, 0, 0]}}
OMBROS = {'baixos': [2, 4], 'altos': [1, -2]}
CAMPOS = ['pes', 'bx', 'by', 'tronco', 'ombros', 'px', 'a', 'cab', 'ext_t', 'ext_f', 'equilibrio', 'maos_cabeca',
          'cabo_cabeca', 'olhar', 'maos_y']


def pose(pes, bx, by, tr, omb, px, a, cab=0.0):
    return {'bacia': [bx, by], 'bgiro': round(tr * 0.16, 2), 'lombar': round(tr * 0.9, 2), 'tronco': tr, 'cab': cab,
            'ombro': OMBROS[omb], 'giro': 2, 'marreta': L.golpe_topo(px, a), 'pes': PES[pes]}


def olhar_cab(J, ponto, tronco):
    """Cabeça virada para o ponto de contato, limitada a −30…+20° em relação ao peito."""
    c, _ = L.viseira(J)
    phi = math.degrees(math.atan2(ponto.imag - c.imag, ponto.real - c.real))
    return max(-30.0, min(20.0, phi - tronco))


def varre(g):
    out = []
    with L.geometria(g):
        for pes in PES:
            for omb in OMBROS:
                for by in range(-42, -25, 2):
                    for tr in range(0, 61, 5):
                        for bx in range(-14, 7, 2):
                            for px in range(50, 75, 4):
                                for a10 in range(-450, 51, 25):
                                    a = a10 / 10.0
                                    J = E.junta(pose(pes, bx, by, tr, omb, px, a))
                                    if J['corr'] > 0.3 or J['avisos']:
                                        continue
                                    pt = L.ponto_toque(J)
                                    cab = olhar_cab(J, pt, tr)
                                    J = E.junta(pose(pes, bx, by, tr, omb, px, a, cab))
                                    m = L.medidas(J, pt)
                                    out.append([pes, bx, by, tr, omb, px, a, round(cab, 1), round(J['ext'][0], 3),
                                                round(J['ext'][1], 3), round(m['equilibrio'], 1),
                                                round(m['maos_cabeca'], 1), round(m['cabo_cabeca'], 1),
                                                round(m['olhar'], 1), round(m['maos_y'], 1)])
    return g, out


if __name__ == '__main__':
    with Pool(4) as p:
        res = dict(p.map(varre, list(L.GEOMETRIAS)))
    raiz = os.path.normpath(os.path.join(AQUI, '..', '..', '..', '..'))
    os.makedirs(os.path.join(raiz, 'out', 'rc04_f13'), exist_ok=True)
    arq = os.path.join(raiz, 'out', 'rc04_f13', 'impacto_busca.json')
    json.dump({'campos': CAMPOS, 'geometrias': {g: L.GEOMETRIAS[g][0] for g in L.GEOMETRIAS}, 'poses': res},
              open(arq, 'w'), separators=(',', ':'))
    cont = {g: {'viaveis': len(v), 'menor_angulo_face': min((abs(r[6]) for r in v), default=None)} for g, v in res.items()}
    json.dump(cont, open(os.path.join(AQUI, 'impacto_contagem.json'), 'w'), indent=1)
    for g, v in res.items():
        print(g, len(v), 'poses viáveis')
