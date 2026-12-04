#!/usr/bin/env python3
"""RC04 F1.5 — folhas de quadros do MOTOR para a revisão: C2 × C3 × C3.1 do último quadro congelado ao fim da volta, e
C3 × C3.1 nas interrupções (do quadro antes do "cede" ao fim da saída). Cada quadro com o número e a fase da C3.1.

  python3 art/src/rc04/f15/folhas31.py V1 V2 VI   → art/out/rc04/f15/quadros/*.png
"""
import csv
import os
import sys

from PIL import Image, ImageDraw, ImageFont

AQUI = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(AQUI, '..', '..', '..', '..', 'art', 'out', 'rc04', 'f15', 'quadros')
CORTE = {'A': (170, 300, 690, 650), 'C': (970, 300, 1490, 650)}   # painéis do layout "ac" (1600×900)
ESC = 0.5
COLS = 10
F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 13)
FB = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 16)
VOLTA = ['1 parado', '2 alvo perto', '4 corrida', '5 virada', '8 controle', '9a alvo recua']
INTER = ['I vira +7', 'I vira +10', 'I esquiva +7', 'I anda +7', 'I pula +10']


def linhas(d):
    rows = list(csv.reader(open(os.path.join(d, 'telemetria.csv')), delimiter=';'))
    return [dict(zip(rows[0], r)) for r in rows[1:]]


def quadro(d, q):
    return Image.open(os.path.join(d, 'rc04_%04d.jpg' % int(q)))


def folha(nome, linhas_, sel, rotulos, titulo):
    """linhas_: [(dir, lado)], sel: índices de quadro (iguais nas duas rodadas), rotulos: textos por quadro."""
    w = int((CORTE['A'][2] - CORTE['A'][0]) * ESC)
    h = int((CORTE['A'][3] - CORTE['A'][1]) * ESC)
    nl = (len(sel) + COLS - 1) // COLS
    bloco = len(linhas_) * h + 20
    img = Image.new('RGB', (70 + COLS * w, 30 + nl * bloco), 'white')
    dr = ImageDraw.Draw(img)
    dr.text((8, 6), titulo, font=FB, fill='black')
    for n, (q, rot) in enumerate(zip(sel, rotulos)):
        x0 = 70 + (n % COLS) * w
        y0 = 30 + (n // COLS) * bloco
        for k, (d, lado, _) in enumerate(linhas_):
            img.paste(quadro(d, q).crop(CORTE[lado]).resize((w, h), Image.LANCZOS), (x0, y0 + 18 + k * h))
        dr.text((x0 + 3, y0 + 2), rot, font=F, fill='black')
        dr.line([(x0, y0), (x0, y0 + bloco - 2)], fill='#999')
        if n % COLS == 0:
            for k, (_, _, r) in enumerate(linhas_):
                dr.text((6, y0 + 18 + k * h + h // 2 - 8), r, font=FB, fill='black')
    img.save(os.path.join(OUT, nome + '.png'))


def _nome(s):
    return s.replace(' ', '_').replace('+', '').replace('á', 'a').replace('í', 'i')


if __name__ == '__main__':
    v1, v2, vi = sys.argv[1:4]
    os.makedirs(OUT, exist_ok=True)
    l1, l2, li = linhas(v1), linhas(v2), linhas(vi)
    for s in VOLTA:
        idx = [i for i, x in enumerate(l2) if x['fase_roteiro'] == s]
        cg = [i for i in idx if l2[i]['congelado'] == '1']
        ini = cg[-1] if cg else next(i for i in idx if 'heavy' in l2[i]['cmd']) + 22
        fim = ini + 1
        while fim < len(l2) - 1 and (l2[fim]['C_fase'] or l2[fim]['A_fase'] or l1[fim]['A_fase']) and fim - ini < 40:
            fim += 1
        sel = list(range(ini, min(fim + 3, len(l2))))
        rot = ['q%s %s' % (l2[i]['quadro'], (l2[i]['C_fase'] or 'locom.').replace('acerto ', '').replace('cede ao controle', 'cede')[:16])
               for i in sel]
        folha('volta_' + _nome(s), [(v1, 'A', 'C2'), (v1, 'C', 'C3'), (v2, 'C', 'C3.1')], [int(l2[i]['quadro']) for i in sel],
              rot, '%s — do último quadro congelado ao fim da volta (motor, 60 q/s; rótulo = fase da C3.1)' % s)
        print(s, len(sel))
    for s in INTER:
        idx = [i for i, x in enumerate(li) if x['fase_roteiro'] == s]
        ced = next(i for i in idx if li[i]['C_fase'].startswith('cede'))
        fim = ced
        while fim < len(li) - 1 and (li[fim]['C_fase'] or li[fim]['A_fase']) and fim - ced < 30:
            fim += 1
        sel = list(range(ced - 2, min(fim + 2, len(li))))
        rot = ['q%s %s' % (li[i]['quadro'], (li[i]['C_fase'] or 'locom.').replace('acerto ', '').replace('cede ao controle', 'cede')[:16])
               for i in sel]
        folha('interrupcao_' + _nome(s), [(vi, 'A', 'C3'), (vi, 'C', 'C3.1')], [int(li[i]['quadro']) for i in sel], rot,
              '%s — interrupção da volta (motor; rótulo = fase da C3.1)' % s)
        print(s, len(sel))
