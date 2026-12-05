#!/usr/bin/env python3
"""RC04 F1.4 — tiras E01/E03 e a sequência C3 inteira (réplica Python), P04 "apoios" (F1.3) × C3, mesmo relógio do motor.
Saída: art/out/rc04/f14/{E01_volta_alvo_imovel, E03_arranque, C3_sequencia}.png + C3_python_telemetria.csv

  python3 art/src/rc04/f14/pranchas.py
"""
import csv
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import c3  # noqa: E402

OUT = os.path.join(AQUI, '..', '..', '..', 'out', 'rc04', 'f14')
tau = c3.tau

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    p04 = c3.sequencia(v_imp=None, e01=False, e03=False)
    c3s = c3.sequencia()
    so_e01 = c3.sequencia(v_imp=None, e01=True, e03=False)
    so_e03 = c3.sequencia(v_imp=None, e01=False, e03=True)
    volta = [tau('+0')] + [tau('+%d' % j) for j in range(1, 17)]
    c3.tira({'P04 (F1.3)': p04, 'P04 + E01': so_e01, 'C3': c3s}, volta, os.path.join(OUT, 'E01_volta_alvo_imovel.png'), k=1.0)
    c3.tira({'P04 (F1.3)': p04, 'P04 + E03': so_e03, 'C3': c3s}, list(range(16, 25)), os.path.join(OUT, 'E03_arranque.png'),
            k=1.3, tecnico=True)
    seq = [0, 3, 6, 10, 13, 16, 18, 20, 21, 22, 23, 24] + [tau('+%d' % j) for j in (1, 2, 4, 6, 8, 10, 12, 14, 16)]
    c3.tira({'P04 (F1.3)': p04, 'C3': c3s}, seq, os.path.join(OUT, 'C3_sequencia.png'), k=1.0)
    with open(os.path.join(OUT, 'C3_python_telemetria.csv'), 'w', newline='') as f:
        w = None
        for nome, sq in (('P04', p04), ('C3', c3s)):
            for lin in c3.mede(sq):
                lin = dict(versao=nome, **lin)
                if w is None:
                    w = csv.DictWriter(f, fieldnames=list(lin))
                    w.writeheader()
                w.writerow(lin)
    print('ok', OUT)
