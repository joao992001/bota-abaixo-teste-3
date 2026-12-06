#!/usr/bin/env python3
"""RC04 F1.4 — folhas de quadros C2 × C3 por situação (a partir da captura do motor, layout "ac") e quadros rotulados
para o vídeo lento de diagnóstico.

  python3 art/src/rc04/f14/folhas.py DIR_CAPTURA [DIR_LENTO]
    → art/out/rc04/f14/quadros/<situação>.png  (linha de cima C2, de baixo C3; quadros do motor com fase)
    → DIR_LENTO/%05d.jpg  (quadros das situações com o rótulo da fase do motor, A e C — só para o vídeo lento)
"""
import csv
import os
import sys

from PIL import Image, ImageDraw

AQUI = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(AQUI, '..', '..', '..', '..', 'art', 'out', 'rc04', 'f14', 'quadros')
SITUACOES = ['1 parado', '2 alvo perto', '3 carregado', '4 corrida', '5 virada', '6 erro', '7 esquiva', '8 controle',
             '8b golpe rápido', '9a alvo recua', '9b alvo destruído']
CORTE = {'A': (170, 260, 690, 650), 'C': (970, 260, 1490, 650)}   # painéis do layout "ac" (1600×900)
ESC = 0.5
COLS = 14


def linhas(d):
    rows = list(csv.reader(open(os.path.join(d, 'telemetria.csv')), delimiter=';'))
    return [dict(zip(rows[0], r)) for r in rows[1:]]


def janela(lin, s):
    """Quadros da situação: 3 antes do comando até 6 depois de a animação C3 terminar (ou ceder)."""
    idx = [i for i, x in enumerate(lin) if x['fase_roteiro'] == s]
    cmd = next(i for i in idx if 'heavy' in lin[i]['cmd'])
    fim = cmd + 1
    while fim < len(lin) - 1 and (lin[fim]['C_fase'] != '' or lin[fim]['A_fase'] != '' or lin[fim]['atk'] != ''):
        fim += 1
    return cmd, list(range(max(0, cmd - 3), min(len(lin), fim + 7)))


def escolhe(lin, cmd, js):
    """Preparo a cada 3 quadros até N+17; daí em diante todos, menos o congelamento (mostra o 1º e o último)."""
    out = []
    for i in js:
        f = lin[i]['C_fase']
        q = i - cmd
        if lin[i]['congelado'] == '1' and i + 1 < len(lin) and lin[i + 1]['congelado'] == '1' and lin[i - 1]['congelado'] == '1':
            continue
        if 0 <= q < 18 and q % 3 and 'carga' not in f:
            continue
        if 'carga' in f and q % 6:
            continue
        out.append(i)
    return out


def folha(dcap, lin, s):
    cmd, js = janela(lin, s)
    sel = escolhe(lin, cmd, js)
    w = int((CORTE['A'][2] - CORTE['A'][0]) * ESC)
    h = int((CORTE['A'][3] - CORTE['A'][1]) * ESC)
    nl = (len(sel) + COLS - 1) // COLS
    img = Image.new('RGB', (COLS * w, nl * (2 * h + 22)), 'white')
    dr = ImageDraw.Draw(img)
    for n, i in enumerate(sel):
        fr = Image.open(os.path.join(dcap, 'rc04_%04d.jpg' % int(lin[i]['quadro'])))
        x0 = (n % COLS) * w
        y0 = (n // COLS) * (2 * h + 22)
        for k, v in enumerate('AC'):
            c = fr.crop(CORTE[v]).resize((w, h), Image.LANCZOS)
            img.paste(c, (x0, y0 + 20 + k * h))
        dr.text((x0 + 3, y0 + 2), 'q%s N%+d C3:%s' % (lin[i]['quadro'], i - cmd, lin[i]['C_fase'][:14]), fill='black')
        dr.line([(x0, y0), (x0, y0 + 2 * h + 20)], fill='#999')
    nome = s.replace(' ', '_').replace('á', 'a').replace('í', 'i')
    img.save(os.path.join(OUT, nome + '.png'))
    return len(sel)


def lento(dcap, lin, dl):
    os.makedirs(dl, exist_ok=True)
    n = 0
    for s in SITUACOES:
        cmd, js = janela(lin, s)
        for i in js:
            fr = Image.open(os.path.join(dcap, 'rc04_%04d.jpg' % int(lin[i]['quadro']))).convert('RGB')
            dr = ImageDraw.Draw(fr)
            dr.rectangle([0, 820, 1600, 900], fill='white')
            dr.text((12, 828), '%s   N%+d   motor: atk=%s congelado=%s' % (s, i - cmd, lin[i]['atk'] or '-', lin[i]['congelado']),
                    fill='black')
            dr.text((12, 852), 'C2: %s' % (lin[i]['A_fase'] or 'locomoção'), fill='black')
            dr.text((812, 852), 'C3: %s' % (lin[i]['C_fase'] or 'locomoção'), fill='black')
            fr.save(os.path.join(dl, '%05d.jpg' % n), quality=90)
            n += 1
    return n


if __name__ == '__main__':
    dcap = sys.argv[1]
    os.makedirs(OUT, exist_ok=True)
    lin = linhas(dcap)
    for s in SITUACOES:
        print(s, folha(dcap, lin, s), 'quadros')
    if len(sys.argv) > 2:
        print('lento:', lento(dcap, lin, sys.argv[2]), 'quadros')
