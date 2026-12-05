#!/usr/bin/env python3
"""MP13 — prancha de conferência dos derivados (fundo claro, escuro e xadrez), lado a lado com o original."""
import glob, json, os
import cv2, numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.abspath(os.path.join(AQUI, '../../..'))
D = os.path.join(RAIZ, 'game/assets/robo/mp13'); OUT = os.path.join(RAIZ, 'art/out/mp13')
man = json.load(open(os.path.join(D, 'manifesto.json')))
def fundo(h, w, tipo):
    if tipo == 'claro': return np.full((h, w, 3), (226, 236, 242), np.uint8)
    if tipo == 'escuro': return np.full((h, w, 3), (40, 32, 28), np.uint8)
    f = np.full((h, w, 3), 150, np.uint8); yy, xx = np.mgrid[0:h, 0:w]; f[((xx // 12 + yy // 12) % 2) == 1] = 105; return f
def sobre(im, tipo, cel):
    k = min(cel / im.shape[1], cel / im.shape[0], 1.6)
    im = cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_LINEAR)
    f = fundo(cel, cel, tipo); y0, x0 = (cel - im.shape[0]) // 2, (cel - im.shape[1]) // 2
    a = im[:, :, 3:4] / 255.0
    f[y0:y0 + im.shape[0], x0:x0 + im.shape[1]] = (f[y0:y0 + im.shape[0], x0:x0 + im.shape[1]] * (1 - a) + im[:, :, :3] * a).astype(np.uint8)
    return f
nomes = [k for k in man if not k.startswith('_')]
cel = 190; linhas = []
for i in range(0, len(nomes), 8):
    grupo = nomes[i:i + 8]
    for tipo in ('claro', 'escuro', 'xadrez'):
        lin = [sobre(cv2.imread(os.path.join(D, n + '.png'), cv2.IMREAD_UNCHANGED), tipo, cel) for n in grupo]
        lin += [fundo(cel, cel, tipo)] * (8 - len(lin))
        linhas.append(np.hstack(lin))
    rot = np.full((22, cel * 8, 3), 255, np.uint8)
    for j, n in enumerate(grupo): cv2.putText(rot, n, (j * cel + 4, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 1)
    linhas.insert(len(linhas) - 3, rot)
cv2.imwrite(os.path.join(OUT, 'derivados.png'), np.vstack(linhas))
print('ok')
