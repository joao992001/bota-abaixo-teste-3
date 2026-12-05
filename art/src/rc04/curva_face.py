#!/usr/bin/env python3
"""RC04 — curva de velocidade da FACE da marreta (px/quadro), A × C, medida na telemetria do motor.

  python3 art/src/rc04/curva_face.py telemetria.csv saida.png [telemetria_c2.csv]

O 3º arquivo (opcional) é uma rodada com outra versão na pista C (RIG04_C=marretao_rc04c2): entra como "C2".

A face vem da telemetria, a mesma conta para os dois: centro da cabeça + meia altura da cabeça na normal do cabo.
Eixo x = quadros desde o botão (N); a faixa cinza é o congelamento do impacto (hitstop do motor).
"""
import csv
import math
import sys

from PIL import Image, ImageDraw, ImageFont

FONTE = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
NEGRITO = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
COR = {'A': (0x25, 0x7d, 0xe0), 'C': (0xf4, 0x72, 0x30), 'C2': (0x00, 0xb8, 0x94)}   # categóricas 1–3 (validadas)
TEXTO, TEXTO2, GRADE, FUNDO = (0x20, 0x24, 0x2c), (0x6b, 0x72, 0x80), (0xe3, 0xe6, 0xeb), (255, 255, 255)


def faces(linhas, lado):
    """A telemetria já traz a FACE (centro da cabeça + meia altura na normal do cabo) para A e C."""
    return [(float(x[lado + '_px']), float(x[lado + '_py'])) for x in linhas]


def main(arq, saida, arq_c2=None, roteiro='pesado parado'):
    r = list(csv.DictReader(open(arq), delimiter=';'))
    r2 = list(csv.DictReader(open(arq_c2), delimiter=';')) if arq_c2 else None
    i_hit = next(i for i, x in enumerate(r) if x['try_attack'] == '1' and x['fase_roteiro'].startswith(roteiro))
    n0 = i_hit - 24
    q0, q1 = n0 - 2, n0 + 50
    seg = r[q0:q1 + 1]
    vel = {}
    series = [('A', seg, 'A'), ('C', seg, 'C')] + ([('C2', r2[q0:q1 + 1], 'C')] if r2 else [])
    for nome, linhas, lado in series:
        f = faces(linhas, lado)
        vel[nome] = [None] + [math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(f, f[1:])]
    nomes = [x[0] for x in series]
    cong = [k for k, x in enumerate(seg) if x['congelado'] == '1']
    W, H = 1400, 640
    ml, mr, mt, mb = 90, 150, 90, 80
    im = Image.new('RGB', (W, H), FUNDO)
    d = ImageDraw.Draw(im)
    f13, f15, f18 = (ImageFont.truetype(FONTE, t) for t in (15, 17, 20))
    fb = ImageFont.truetype(NEGRITO, 22)
    ymax = 60.0
    X = lambda k: ml + (W - ml - mr) * k / (len(seg) - 1)
    Y = lambda v: H - mb - (H - mt - mb) * min(v, ymax) / ymax
    if cong:   # faixa do congelamento (motor)
        d.rectangle([X(cong[0] - 0.5), mt, X(cong[-1] + 0.5), H - mb], fill=(0xf1, 0xf2, 0xf4))
        d.text(((X(cong[0]) + X(cong[-1])) / 2, Y(30)), 'congelado\n(hitstop do motor)', fill=TEXTO2, font=f13,
               anchor='mm', align='center')
    for v in range(0, int(ymax) + 1, 10):
        d.line([ml, Y(v), W - mr, Y(v)], fill=GRADE, width=1)
        d.text((ml - 12, Y(v)), str(v), fill=TEXTO2, font=f13, anchor='rm')
    for k in range(len(seg)):
        n = k + q0 - n0
        if n % 6 == 0:
            d.text((X(k), H - mb + 14), 'N' if n == 0 else 'N%+d' % n, fill=TEXTO2, font=f13, anchor='mt')
    k_hit = i_hit - q0
    d.line([X(k_hit), mt, X(k_hit), H - mb], fill=TEXTO2, width=2)
    d.text((X(k_hit) - 6, Y(6)), 'acerto\nN+24', fill=TEXTO, font=f13, anchor='rm', align='right')
    d.line([ml, H - mb, W - mr, H - mb], fill=TEXTO2, width=1)
    picos = []
    fim_y = {}
    for lado in nomes:
        pts = [(X(k), Y(v)) for k, v in enumerate(vel[lado]) if v is not None]
        d.line(pts, fill=COR[lado], width=3, joint='curve')
        # pico antes do acerto (rótulo seletivo); o rótulo direto vai no fim da linha
        ks = [k for k in range(1, k_hit + 1)]
        kp = max(ks, key=lambda k: vel[lado][k])
        d.ellipse([X(kp) - 5, Y(vel[lado][kp]) - 5, X(kp) + 5, Y(vel[lado][kp]) + 5], fill=COR[lado], outline=FUNDO, width=2)
        picos.append('pico %s: %.0f em N%+d' % (lado, vel[lado][kp], kp + q0 - n0))
        fim_y[lado] = pts[-1][1]
    ys = sorted(nomes, key=lambda n: fim_y[n])   # rótulos diretos sem encavalar (≥ 26 px)
    pos = {}
    for n in ys:
        y = fim_y[n]
        if pos and y < max(pos.values()) + 26:
            y = max(pos.values()) + 26
        pos[n] = y
    for n in nomes:
        d.line([W - mr + 4, fim_y[n], W - mr + 22, pos[n]], fill=COR[n], width=3)
        d.text((W - mr + 28, pos[n]), n, fill=TEXTO, font=fb, anchor='lm')
    d.text((ml, 22), 'Velocidade da face da marreta — marretada pesada parada (motor, 60 q/s)', fill=TEXTO, font=f18)
    leg = 'A = RC03b · C = RC04' + (' · C2 = RC04 só tempo' if 'C2' in nomes else '')
    d.text((ml, 52), 'px por quadro · ' + leg + ' · ' + ' · '.join(picos), fill=TEXTO2, font=f15)
    for i, lado in enumerate(nomes):   # legenda
        x = W - mr - 110 * len(nomes) + i * 110
        d.line([x, 34, x + 26, 34], fill=COR[lado], width=3)
        d.text((x + 32, 34), lado, fill=TEXTO, font=f15, anchor='lm')
    im.save(saida)
    for lado in nomes:
        v = vel[lado]
        print(lado, ' '.join('%s:%.0f' % ('N%+d' % (k + q0 - n0), v[k]) for k in range(k_hit - 6, k_hit + 1)))


if __name__ == '__main__':
    main(*sys.argv[1:])
