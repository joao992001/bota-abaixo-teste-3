#!/usr/bin/env python3
"""RC04 F1.5 — leitura quadro a quadro da telemetria do motor (C2/C3/C3.1) numa situação do roteiro.

  python3 art/src/rc04/f15/olha.py DIR "2 alvo perto" [A|C] [de_j] [ate_j]

Colunas: fase da animação · ângulo do cabo na tela e giro por quadro · velocidade da cabeça da marreta (px/q) ·
atravessamento da cabeça no alvo (negativo = dentro) · cotovelo de trás e da frente: velocidade e aceleração (px/q, px/q²)
relativas ao robô · bacia (y) · avanço segurado.
"""
import csv
import math
import os
import sys

JUNTAS = ["cabeca", "pescoco", "peito", "bacia", "ombro_f", "ombro_t", "cot0", "cot1", "mao0", "mao1",
          "joelho0", "joelho1", "tornozelo0", "tornozelo1", "ponta0", "ponta1", "calc0", "calc1", "ferr_fim"]


def le(d):
    rows = list(csv.reader(open(os.path.join(d, 'telemetria.csv')), delimiter=';'))
    return [dict(zip(rows[0], r)) for r in rows[1:]]


def pts(s):
    return {k: complex(*map(float, p.split(','))) for k, p in zip(JUNTAS, s.split('|'))}


def situacao(lin, nome):
    sel = [x for x in lin if x['fase_roteiro'] == nome]
    if sel:
        ult = int(sel[-1]['quadro'])
        sel += [x for x in lin if int(x['quadro']) > ult and x['fase_roteiro'] == 'guarda' and int(x['quadro']) <= ult + 40]
    return sel


def serie(sel, v):
    """[(quadro, fase, ang°(desenrolado), J{junta: complex}, pen_ferr, avanco)] a partir do comando do golpe."""
    i0 = next((i for i, d in enumerate(sel) if 'heavy' in d['cmd']), 0)
    out = []
    ant = None
    for d in sel[i0:]:
        a = float(d[v + '_ang'])
        if ant is not None:
            while a - ant > 180:
                a -= 360
            while a - ant < -180:
                a += 360
        ant = a
        out.append((int(d['quadro']), d[v + '_fase'], a, pts(d[v + '_juntas']), float(d[v + '_pen_ferr']),
                    float(d.get('C_avanco', 0) or 0) if v == 'C' else 0.0, d))
    return out


def main():
    d, nome = sys.argv[1], sys.argv[2]
    v = sys.argv[3] if len(sys.argv) > 3 else 'C'
    s = serie(situacao(le(d), nome), v)
    print('%-26s %7s %6s %6s %7s %6s %6s %6s %6s %7s' % ('fase', 'cabo°', 'giro', 'v_cab', 'dentro', 'vc0', 'ac0', 'vc1', 'ac1', 'bacia_y'))
    for i, (q, f, a, J, pen, av, _) in enumerate(s):
        if not f or f.startswith('preparo') and 'q2' not in f:
            if not f:
                print('(fim da animação no quadro %d)' % q)
                break
            continue
        g = a - s[i - 1][2] if i else 0
        vc = abs(J['ferr_fim'] - s[i - 1][3]['ferr_fim']) if i else 0
        vel = [abs(J[c] - s[i - 1][3][c]) if i else 0 for c in ('cot0', 'cot1')]
        ace = [abs(J[c] - 2 * s[i - 1][3][c] + s[i - 2][3][c]) if i > 1 else 0 for c in ('cot0', 'cot1')]
        print('%-26s %7.1f %6.1f %6.1f %7s %6.1f %6.1f %6.1f %6.1f %7.1f' % (
            f[:26], a, g, vc, ('%.1f' % pen) if pen < 9000 else '—', vel[0], ace[0], vel[1], ace[1], J['bacia'].imag))


if __name__ == '__main__':
    main()
