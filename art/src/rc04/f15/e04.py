#!/usr/bin/env python3
"""RC04 F1.5 · E04 — giro do cabo na SAÍDA para o controle: espaço LOCAL do robô × espaço da TELA.

O motor projeta a pose do robô no lado atual com fx (−1…1; na virada passa por 0 aos poucos). O teto `saida_giro_max`
(25°/quadro) vale para o ângulo do cabo no espaço do robô (ad). Na tela o ângulo é atan2(sin ad, fx·cos ad): quando fx
muda, o desenho do cabo gira mesmo com ad parado (espelhamento da virada).

  python3 art/src/rc04/f15/e04.py DIR [A|C]     → por situação de saída: pico local, pico na tela, sentido, quadros
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import olha as O  # noqa: E402


def local(ang_tela, fx):
    """Inverso da projeção: ad = atan2(sin a, cos a / fx)."""
    if abs(fx) < 1e-3:
        return None
    a = math.radians(ang_tela)
    return math.degrees(math.atan2(math.sin(a), math.cos(a) / fx))


def desenrola(lst):
    out = []
    for a in lst:
        if a is None:
            out.append(None)
            continue
        if out and out[-1] is not None:
            while a - out[-1] > 180:
                a -= 360
            while a - out[-1] < -180:
                a += 360
        out.append(a)
    return out


def _passos(tr, v):
    a = desenrola([float(x[v + '_ang']) for x in tr])
    return [a[i] - a[i - 1] for i in range(1, len(a))]


def _reversoes(ds, lim=3.0):
    """Trocas de sentido do giro na tela (só passos > lim °/q contam)."""
    sg = [1 if x > 0 else -1 for x in ds if abs(x) > lim]
    return sum(1 for a, b in zip(sg, sg[1:]) if a != b)


def _corrido(ds, lim=3.0):
    """Maior giro CONTÍNUO num sentido só (°; passos ≤ lim °/q não quebram a sequência): o que se lê como molinete."""
    best = cur = 0.0
    sg = 0
    for x in ds:
        if abs(x) <= lim:
            cur += abs(x)
            continue
        s_ = 1 if x > 0 else -1
        cur = cur + abs(x) if s_ == sg else abs(x)
        sg = s_
        best = max(best, cur)
    return best


def _acel(ds, lim=3.0):
    """(maior |Δω| em °/q², maior |Δω| numa troca de sentido): parada seca ou inversão num quadro."""
    dw = [abs(b - a) for a, b in zip(ds, ds[1:])]
    inv = [abs(b - a) for a, b in zip(ds, ds[1:]) if a * b < 0 and max(abs(a), abs(b)) > lim]
    return (max(dw) if dw else 0.0), (max(inv) if inv else 0.0)


def saidas(d, v='C', so=None):
    lin = O.le(d)
    nomes = []
    for x in lin:
        n = x['fase_roteiro']
        if n not in nomes and n not in ('guarda', 'volta', 'prepara'):
            nomes.append(n)
    res = []
    for n in nomes:
        if so and not any(n.startswith(s) for s in so):
            continue
        sel = O.situacao(lin, n)
        fases = [x[v + '_fase'] for x in sel]
        i0 = next((i for i, f in enumerate(fases) if f.startswith('cede') or f.startswith('saida')), None)
        if i0 is None:
            continue
        i1 = next((i for i in range(i0, len(sel)) if fases[i] == ''), len(sel))
        tr = sel[max(i0 - 1, 0):i1 + 1]
        fx = [float(x[v + '_fx']) for x in tr]
        tela = desenrola([float(x[v + '_ang']) for x in tr])
        loc = desenrola([local(float(x[v + '_ang']), f) for x, f in zip(tr, fx)])
        dt = [abs(tela[i] - tela[i - 1]) for i in range(1, len(tr))]
        dl = [abs(loc[i] - loc[i - 1]) if loc[i] is not None and loc[i - 1] is not None else None for i in range(1, len(tr))]
        res.append(dict(situacao=n, inicio=fases[i0], quadros=i1 - i0, fx=fx, tela=dt, local=dl,
                        giro_tela=tela[-1] - tela[0], giro_local=(loc[-1] - loc[0]) if loc[-1] is not None and loc[0] is not None else None,
                        pico_tela=max(dt) if dt else 0, pico_local=max([x for x in dl if x is not None] or [0]),
                        percurso=sum(dt), reversoes=_reversoes([tela[i] - tela[i - 1] for i in range(1, len(tr))]),
                        corrido=_corrido([tela[i] - tela[i - 1] for i in range(1, len(tr))]),
                        pen_min=min(float(x[v + '_pen_ferr']) for x in tr),
                        # Δω desde o giro que a volta trazia (2 quadros antes do "cede") até o fim da saída
                        acel=_acel(_passos(sel[max(i0 - 2, 0):i1 + 1], v))))
    return res


if __name__ == '__main__':
    d = sys.argv[1]
    v = sys.argv[2] if len(sys.argv) > 2 else 'C'
    for r in saidas(d, v):
        print('%-16s %-22s %2d q · pico local %5.1f°/q · pico tela %5.1f°/q · giro líquido local %s° tela %.0f° · '
              'percurso na tela %.0f° · reversões %d · cabeça no alvo %.1f px' % (
                  r['situacao'], r['inicio'], r['quadros'], r['pico_local'], r['pico_tela'],
                  '%.0f' % r['giro_local'] if r['giro_local'] is not None else '—', r['giro_tela'], r['percurso'],
                  r['reversoes'], r['pen_min']))
        print('    fx   ', ' '.join('%5.2f' % f for f in r['fx']))
        print('    tela ', ' '.join('%5.1f' % f for f in r['tela']))
        print('    local', ' '.join(('%5.1f' % f) if f is not None else '  —  ' for f in r['local']))
