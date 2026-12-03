#!/usr/bin/env python3
"""RC04 — curva de velocidade da FACE da marreta (px/quadro), A × C, medida na telemetria do motor.

  python3 art/src/rc04/curva_face.py telemetria.csv saida.png [roteiro]

A face vem da telemetria, a mesma conta para os dois: centro da cabeça + meia altura da cabeça na normal do cabo.
Eixo x = quadros desde o botão (N); a faixa cinza é o congelamento do impacto (hitstop do motor).
"""
import csv
import math
import sys

from PIL import Image, ImageDraw, ImageFont

FONTE = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
NEGRITO = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
COR = {'A': (0x25, 0x7d, 0xe0), 'C': (0xf4, 0x72, 0x30)}   # categóricas 1 e 2 (validadas)
TEXTO, TEXTO2, GRADE, FUNDO = (0x20, 0x24, 0x2c), (0x6b, 0x72, 0x80), (0xe3, 0xe6, 0xeb), (255, 255, 255)


def faces(linhas, lado):
    """A telemetria já traz a FACE (centro da cabeça + meia altura na normal do cabo) para A e C."""
    return [(float(x[lado + '_px']), float(x[lado + '_py'])) for x in linhas]


def main(arq, saida, roteiro='pesado parado'):
    r = list(csv.DictReader(open(arq), delimiter=';'))
    i_hit = next(i for i, x in enumerate(r) if x['try_attack'] == '1' and x['fase_roteiro'].startswith(roteiro))
    n0 = i_hit - 24
    q0, q1 = n0 - 2, n0 + 50
    seg = r[q0:q1 + 1]
    vel = {}
    for lado in 'AC':
        f = faces(seg, lado)
        vel[lado] = [None] + [math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(f, f[1:])]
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
    for lado in 'AC':
        pts = [(X(k), Y(v)) for k, v in enumerate(vel[lado]) if v is not None]
        d.line(pts, fill=COR[lado], width=3, joint='curve')
        # pico antes do acerto (rótulo seletivo) e rótulo direto no fim da linha
        ks = [k for k in range(1, k_hit + 1)]
        kp = max(ks, key=lambda k: vel[lado][k])
        d.ellipse([X(kp) - 5, Y(vel[lado][kp]) - 5, X(kp) + 5, Y(vel[lado][kp]) + 5], fill=COR[lado], outline=FUNDO, width=2)
        picos.append('pico %s: %.0f px/q em N%+d' % (lado, vel[lado][kp], kp + q0 - n0))
        d.text((W - mr + 12, pts[-1][1]), lado, fill=TEXTO, font=fb, anchor='lm')
        d.line([W - mr + 34, pts[-1][1], W - mr + 54, pts[-1][1]], fill=COR[lado], width=3)
    d.text((ml, 22), 'Velocidade da face da marreta — marretada pesada parada (motor, 60 q/s)', fill=TEXTO, font=f18)
    d.text((ml, 52), 'px por quadro · A = RC03b · C = RC04 (trilha) · ' + ' · '.join(picos), fill=TEXTO2, font=f15)
    for i, lado in enumerate('AC'):   # legenda
        x = W - mr - 220 + i * 110
        d.line([x, 34, x + 26, 34], fill=COR[lado], width=3)
        d.text((x + 32, 34), lado, fill=TEXTO, font=f15, anchor='lm')
    im.save(saida)
    for lado in 'AC':
        v = vel[lado]
        print(lado, ' '.join('%s:%.0f' % ('N%+d' % (k + q0 - n0), v[k]) for k in range(k_hit - 6, k_hit + 1)))


if __name__ == '__main__':
    main(*sys.argv[1:])
