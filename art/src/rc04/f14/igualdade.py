#!/usr/bin/env python3
"""RC04 F1.4 — igualdade réplica Python (c3.py) × motor (rig_novo.gd, modo "chaves") na situação "1 parado".
Entrada: o log de `RIG_J=1 … --rig04=DIR` (linhas RIGJ) + DIR/telemetria.csv. Compara as juntas do corpo e da marreta
no referencial da raiz de ANTES do avanço do motor (motor + avanço segurado L·w = réplica). Fora da comparação: N+0…N+2
e +12…+16 (a "guarda" do motor é a pose viva da locomoção) e o IK de contato (N+21…+2: o motor gira a marreta até a face
encostar no alvo DELE; a réplica não tem IK).

  python3 art/src/rc04/f14/igualdade.py LOG DIR
"""
import csv
import os
import re
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import c3  # noqa: E402
import exporta as X  # noqa: E402

JUNTAS = ['bacia', 'peito', 'cabeca', 'ombro_f', 'ombro_t', 'pega1', 'pega2', 'ferr_fim', 'face', 'joelho0', 'joelho1']


def main(log, d):
    rows = list(csv.reader(open(os.path.join(d, 'telemetria.csv')), delimiter=';'))
    h = rows[0]
    tel = {int(r[0]): dict(zip(h, r)) for r in rows[1:]}
    juntas = {}
    for lin in open(log):
        if not lin.startswith('RIGJ;'):
            continue
        p = lin.strip().split(';')
        q = int(p[1])
        J = {}
        for kv in p[3:]:
            k, _, v = kv.partition('=')
            if ',' in v:
                x, y = v.split(',')
                J[k] = complex(float(x), float(y))
        juntas[q] = J
    sq = c3.sequencia()
    pior = []
    for q, r in sorted(tel.items()):
        if not r['fase_roteiro'].startswith('1 parado') or q not in juntas:
            continue
        f = r['C_fase']
        m = re.match(r'(preparo|chicote) q(\d+)', f)
        m2 = re.match(r'acerto \+(\d+)', f)
        if m:
            t, j = int(m.group(2)), None
            if t <= 2 or t >= 21:
                continue
        elif m2:
            j = int(m2.group(1))
            if j <= 2 or j >= 12:
                continue
            t = c3.tau('+%d' % j)
        else:
            continue
        L = float(r['C_avanco'] or 0)
        s = L * X.w_avanco('acerto', j) if j is not None else 0.0
        Jp = sq.quadro(t)
        Jm = juntas[q]
        dif = {k: abs(Jm[k] + s - Jp[k]) for k in JUNTAS if k in Jm and k in Jp}
        corpo = {k: v for k, v in dif.items() if not k.startswith('joelho')}
        k_c = max(corpo, key=corpo.get)
        k_p = max(('joelho0', 'joelho1'), key=lambda k: dif.get(k, 0.0))
        pior.append((corpo[k_c], f, k_c))
        print('%-16s corpo+marreta %.2f px (%s) · joelhos %.2f px' % (f, corpo[k_c], k_c, dif.get(k_p, 0.0)))
    if pior:
        print('CORPO+MARRETA pior: %.2f px em %s (%s); quadros comparados: %d' % (*max(pior), len(pior)))


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
