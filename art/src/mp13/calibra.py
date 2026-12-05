#!/usr/bin/env python3
"""MP13 — calibração das peças MP12 pela guarda MP11-01 (casamento de molde com máscara alfa, em JANELAS locais).

A guarda é o modelo-mestre. Para cada peça (e cada instância: perto/longe) procura, só dentro da janela onde ela aparece
na guarda, a escala, a rotação e o espelho que melhor casam (TM_CCOEFF_NORMED com máscara = alfa da peça; média zero,
então cinza liso não "casa" em qualquer lugar). Resultado = transformação afim peça→guarda (2×3) de cada instância:
base da escala relativa, dos pivôs e da ordem de desenho do rig. A prancha de sobreposição serve para CONFERIR A OLHO.

Uso: python3 art/src/mp13/calibra.py [ids...]      → art/out/mp13/calibra.json + art/out/mp13/calibra_sobreposicao.png
"""
import glob
import json
import os
import sys

import cv2
import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.abspath(os.path.join(AQUI, '../../..'))
FONTE = os.path.join(AQUI, 'fonte')
OUT = os.path.join(RAIZ, 'art/out/mp13')

# id: (peça, janela x0,y0,x1,y1 na guarda, escala min,max, ângulo min,max (graus, anti-horário), espelhos)
BUSCA = {
    'cabeca':         ('MP12-01', (400, 100, 980, 470), (0.32, 0.46), (-20, 20), (False,)),
    'antena':         ('MP12-02', (380, 0, 680, 180), (0.15, 0.34), (-35, 35), (False, True)),
    'tronco':         ('MP12-03', (430, 360, 860, 700), (0.24, 0.42), (-25, 25), (False, True)),
    'quadril':        ('MP12-04', (420, 600, 880, 820), (0.18, 0.34), (-25, 25), (False, True)),
    'ombreira_am':    ('MP12-05', (250, 330, 600, 600), (0.14, 0.27), (-35, 35), (False, True)),
    'ombreira_vm':    ('MP12-06', (760, 400, 960, 600), (0.10, 0.24), (-40, 40), (False, True)),
    'lenco_base':     ('MP12-13', (500, 360, 820, 580), (0.18, 0.34), (-30, 30), (False, True)),
    'lenco_ext':      ('MP12-14', (160, 240, 520, 500), (0.16, 0.32), (-40, 40), (False, True)),
    'marreta':        ('MP12-15', (230, 260, 1520, 840), (0.82, 1.02), (0, 25), (False,)),
    'mao_tras':       ('MP12-09', (360, 660, 600, 830), (0.13, 0.24), (-60, 60), (False, True)),
    'mao_frente':     ('MP12-09', (860, 520, 1090, 720), (0.13, 0.24), (-60, 60), (False, True)),
    'antebraco_tras': ('MP12-08', (260, 560, 500, 760), (0.14, 0.26), (-150, 150), (False, True)),
    'antebraco_frente': ('MP12-08', (840, 560, 1080, 780), (0.14, 0.26), (-150, 150), (False, True)),
    'braco_tras':     ('MP12-07', (240, 440, 480, 680), (0.12, 0.24), (-150, 150), (False, True)),
    'braco_frente':   ('MP12-07', (760, 470, 960, 760), (0.12, 0.24), (-150, 150), (False, True)),
    'coxa_tras':      ('MP12-10', (280, 680, 560, 900), (0.13, 0.24), (-150, 150), (False, True)),
    'coxa_frente':    ('MP12-10', (640, 660, 900, 860), (0.13, 0.24), (-150, 150), (False, True)),
    'canela_tras':    ('MP12-11', (260, 780, 460, 960), (0.12, 0.24), (-150, 150), (False, True)),
    'canela_frente':  ('MP12-11', (680, 760, 900, 940), (0.12, 0.24), (-150, 150), (False, True)),
    'bota_tras':      ('MP12-12', (170, 820, 520, 1024), (0.18, 0.32), (-20, 20), (False, True)),
    'bota_frente':    ('MP12-12', (630, 820, 1040, 1024), (0.18, 0.32), (-20, 20), (False, True)),
}


def le(caminho):
    return cv2.imread(caminho, cv2.IMREAD_UNCHANGED)          # BGRA


def neutro(im, cinza=128):
    """RGB composto sobre cinza (o RGB escondido sob alfa 0 tem brilhos coloridos que atrapalham o casamento)."""
    al = im[:, :, 3:4].astype(np.float32) / 255.0
    rgb = im[:, :, :3].astype(np.float32) * al + cinza * (1 - al)
    return np.dstack([rgb.astype(np.uint8), im[:, :, 3]])


def recorta(im, lim=16):
    ys, xs = np.where(im[:, :, 3] > lim)
    return im[ys.min():ys.max() + 1, xs.min():xs.max() + 1], (int(xs.min()), int(ys.min()))


def peca(cod):
    return recorta(neutro(le(glob.glob(f'{FONTE}/02_MP12_Componentes/{cod}*')[0])))


def guarda():
    return neutro(le(glob.glob(f'{FONTE}/01_MP11_Poses/MP11-01*')[0]))


def afim(w, h, s, ang, esp):
    """Peça (recorte w×h) → plano com rotação ang (graus, anti-horário na tela) e escala s, centrada em (0,0)."""
    E = np.array([[-1, 0, w - 1], [0, 1, 0], [0, 0, 1]], float) if esp else np.eye(3)
    C = np.array([[1, 0, -w / 2], [0, 1, -h / 2], [0, 0, 1]], float)
    r = np.radians(ang)
    R = np.array([[np.cos(r) * s, np.sin(r) * s, 0], [-np.sin(r) * s, np.cos(r) * s, 0], [0, 0, 1]], float)
    return R @ C @ E


def molde(p, s, ang, esp):
    h, w = p.shape[:2]
    A = afim(w, h, s, ang, esp)
    cs = np.array([[0, 0, 1], [w, 0, 1], [0, h, 1], [w, h, 1]], float) @ A.T
    x0, y0 = cs[:, 0].min(), cs[:, 1].min()
    T = np.array([[1, 0, -x0], [0, 1, -y0], [0, 0, 1]], float) @ A
    tw, th = int(np.ceil(cs[:, 0].max() - x0)) + 1, int(np.ceil(cs[:, 1].max() - y0)) + 1
    t = cv2.warpAffine(p, T[:2], (tw, th), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
    return t, T


def busca(g, p, jan, escalas, angulos, espelhos, red):
    x0, y0, x1, y1 = jan
    gj = cv2.resize(g[y0:y1, x0:x1], None, fx=1 / red, fy=1 / red, interpolation=cv2.INTER_AREA)
    gb = gj[:, :, :3].astype(np.float32)
    melhor = (-2.0, None)
    for esp in espelhos:
        for s in escalas:
            for a in angulos:
                t, T = molde(p, s / red, a, esp)
                if t.shape[0] >= gb.shape[0] or t.shape[1] >= gb.shape[1] or min(t.shape[:2]) < 6:
                    continue
                m = (t[:, :, 3] > 160).astype(np.float32)
                if m.sum() < 40:
                    continue
                r = cv2.matchTemplate(gb, t[:, :, :3].astype(np.float32), cv2.TM_CCOEFF_NORMED, mask=np.dstack([m] * 3))
                r = np.nan_to_num(r, nan=-1, posinf=-1, neginf=-1)
                _, v, _, loc = cv2.minMaxLoc(r)
                if v > melhor[0]:
                    # peça → guarda (resolução cheia)
                    M = T.copy()
                    M[:2, :2] *= red
                    M[:2, 2] = (T[:2, 2] + np.array(loc)) * red + np.array([x0, y0])
                    melhor = (float(v), (esp, float(s), float(a), M))
    return melhor


def calibra(ident):
    cod, jan, (s0, s1), (a0, a1), esps = BUSCA[ident]
    g = guarda()
    p, org = peca(cod)
    v, (e, s, a, _) = busca(g, p, jan, np.linspace(s0, s1, 15), np.arange(a0, a1 + 0.1, 4), esps, 4)
    ds = (s1 - s0) / 14
    v, (e, s, a, M) = busca(g, p, jan, np.linspace(s - ds, s + ds, 7), np.arange(a - 3, a + 3.1, 1), (e,), 2)
    return {'id': ident, 'peca': cod, 'corr': round(v, 4), 'espelho': e, 'escala': round(s, 4), 'ang': a,
            'M': [[round(float(x), 5) for x in linha] for linha in M[:2]], 'recorte_org': list(org),
            'recorte_tam': [int(p.shape[1]), int(p.shape[0])]}


def prancha(res, arq):
    """Contorno de cada peça casada (cor por peça) sobre a guarda, + a peça colada semi-transparente."""
    g = guarda()
    base = g[:, :, :3].copy()
    cores = [(0, 0, 255), (0, 200, 0), (255, 0, 0), (0, 200, 255), (255, 0, 255), (255, 255, 0), (0, 128, 255),
             (128, 0, 255), (255, 128, 0), (0, 255, 128)]
    sob = base.copy()
    for i, (ident, r) in enumerate(sorted(res.items())):
        p, _ = peca(r['peca'])
        M = np.array(r['M'])
        t = cv2.warpAffine(p, M, (g.shape[1], g.shape[0]), flags=cv2.INTER_AREA)
        al = (t[:, :, 3:4] / 255.0) * 0.55
        sob = (sob * (1 - al) + t[:, :, :3] * al).astype(np.uint8)
        cs, _ = cv2.findContours((t[:, :, 3] > 128).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        c = cores[i % len(cores)]
        cv2.drawContours(sob, cs, -1, c, 3)
        if cs:
            x, y, w, h = cv2.boundingRect(max(cs, key=cv2.contourArea))
            cv2.putText(sob, f"{ident} {r['corr']:.2f}", (x, y + 14), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 3)
            cv2.putText(sob, f"{ident} {r['corr']:.2f}", (x, y + 14), cv2.FONT_HERSHEY_SIMPLEX, 0.5, c, 1)
    cv2.imwrite(arq, np.hstack([base, sob]))


if __name__ == '__main__':
    import multiprocessing
    ids = sys.argv[1:] or list(BUSCA)
    os.makedirs(OUT, exist_ok=True)
    arq = os.path.join(OUT, 'calibra.json')
    velho = json.load(open(arq)) if os.path.exists(arq) else {}
    velho = {k: v for k, v in velho.items() if k in BUSCA}
    with multiprocessing.Pool(4) as pool:
        for r in pool.imap_unordered(calibra, ids):
            velho[r['id']] = r
            print(r['id'], r['corr'], 'esp' if r['espelho'] else '   ', r['escala'], r['ang'], flush=True)
    json.dump(velho, open(arq, 'w'), indent=1)
    prancha(velho, os.path.join(OUT, 'calibra_sobreposicao.png'))
