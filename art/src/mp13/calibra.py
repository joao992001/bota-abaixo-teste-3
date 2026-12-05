#!/usr/bin/env python3
"""MP13 — calibração das peças MP12 pela guarda MP11-01 (casamento de molde com máscara alfa).

Para cada peça: procura escala, rotação (e espelho) e posição na guarda que melhor casam (correlação normalizada sobre
o recorte alfa da peça). Resultado = escala relativa da peça e sua colocação na guarda → base dos pivôs do rig.
Uso: python3 art/src/mp13/calibra.py [codigos...]   (saída: art/out/mp13/calibra.json + prancha)
"""
import json
import os
import sys

import cv2
import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.abspath(os.path.join(AQUI, '../../..'))
FONTE = os.path.join(AQUI, 'fonte')
OUT = os.path.join(RAIZ, 'art/out/mp13')


def le(caminho):
    im = cv2.imread(caminho, cv2.IMREAD_UNCHANGED)          # BGRA
    return im


def recorta(im, lim=16):
    a = im[:, :, 3]
    ys, xs = np.where(a > lim)
    return im[ys.min():ys.max() + 1, xs.min():xs.max() + 1], (xs.min(), ys.min())


def gira(im, ang, esc, espelho=False):
    if espelho:
        im = im[:, ::-1]
    h, w = im.shape[:2]
    M = cv2.getRotationMatrix2D((w / 2, h / 2), ang, esc)
    c, s = abs(M[0, 0]), abs(M[0, 1])
    nw, nh = int(h * s + w * c) + 2, int(h * c + w * s) + 2
    M[0, 2] += nw / 2 - w / 2
    M[1, 2] += nh / 2 - h / 2
    return cv2.warpAffine(im, M, (nw, nh), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0)), M


def casa(guarda, peca, escalas, angulos, espelhos=(False,), red=4):
    """Busca grosseira na guarda reduzida (1/red) e refino a 1/2."""
    g = cv2.resize(guarda, None, fx=1 / red, fy=1 / red, interpolation=cv2.INTER_AREA)
    gb = g[:, :, :3].astype(np.float32)
    melhor = (-2, None)
    for esp in espelhos:
        for s in escalas:
            for a in angulos:
                t, _ = gira(peca, a, s / red, esp)
                if t.shape[0] >= gb.shape[0] or t.shape[1] >= gb.shape[1] or t.shape[0] < 6 or t.shape[1] < 6:
                    continue
                m = (t[:, :, 3] > 128).astype(np.float32)
                if m.sum() < 30:
                    continue
                r = cv2.matchTemplate(gb, t[:, :, :3].astype(np.float32), cv2.TM_CCORR_NORMED, mask=np.dstack([m] * 3))
                r = np.nan_to_num(r, nan=-1, posinf=-1, neginf=-1)
                _, v, _, loc = cv2.minMaxLoc(r)
                if v > melhor[0]:
                    melhor = (v, (esp, s, a, loc[0] * red, loc[1] * red))
    return melhor



def guarda_neutra():
    """Guarda sobre cinza neutro (o RGB escondido sob o alfa 0 tem brilhos coloridos que atrapalham o casamento)."""
    import glob
    g = le(glob.glob(FONTE + '/01_MP11_Poses/MP11-01*')[0])
    al = g[:, :, 3:4] / 255.0
    rgb = (g[:, :, :3] * al + 128 * (1 - al)).astype(np.uint8)
    return np.dstack([rgb, g[:, :, 3]])


def peca_neutra(cod):
    import glob
    p, org = recorta(le(glob.glob(FONTE + f'/02_MP12_Componentes/{cod}*')[0]))
    return p, org


def calibra_peca(cod, s0=0.2, s1=0.66, passo_a=6):
    g = guarda_neutra()
    p, org = peca_neutra(cod)
    v, (e, s, a, x, y) = casa(g, p, np.arange(s0, s1, 0.015), np.arange(-180, 180, passo_a), (False, True), red=4)
    v2, (e2, s2, a2, x2, y2) = casa(g, p, np.arange(s - 0.02, s + 0.021, 0.005), np.arange(a - 4, a + 4.1, 1), (e,), red=2)
    t, M = gira(p, a2, s2, e2)
    return {'cod': cod, 'corr': round(float(v2), 4), 'espelho': bool(e2), 'escala': round(float(s2), 4), 'ang': float(a2),
            'pos': [int(x2), int(y2)], 'tam': [int(t.shape[1]), int(t.shape[0])], 'recorte_org': [int(org[0]), int(org[1])],
            'peca_tam': [int(p.shape[1]), int(p.shape[0])]}


if __name__ == '__main__':
    import multiprocessing
    cods = sys.argv[1:] or [f'MP12-{i:02d}' for i in range(1, 18)]
    with multiprocessing.Pool(4) as pool:
        res = pool.map(calibra_peca, cods)
    os.makedirs(OUT, exist_ok=True)
    arq = os.path.join(OUT, 'calibra.json')
    velho = json.load(open(arq)) if os.path.exists(arq) else {}
    for r in res:
        velho[r['cod']] = r
        print(r['cod'], r['corr'], 'esp' if r['espelho'] else '   ', r['escala'], r['ang'], r['pos'])
    json.dump(velho, open(arq, 'w'), indent=1)
