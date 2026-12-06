#!/usr/bin/env python3
"""DV08 / MA02 V2.0 — derivados para o jogo a partir do pacote da direção de arte (fonte/ NÃO é tocada).

Para cada recurso ATIVO da MA02 (sprites/*.png e faces/*_alinhado.png):
  1. alfa: o pacote chega com o miolo sólido em 250–254 (não 255) — nas sobreposições do rig isso deixaria ver a peça
     de trás. O miolo (≥ 3 px da borda, alfa ≥ 200) vai a 255; resíduos soltos fora da silhueta saem. Borda e
     granulação ficam (mesmo tratamento do MP13, sem limiar global).
  2. reduz com alfa PRÉ-MULTIPLICADO (sem halo) a ~K× o tamanho no jogo; RGB sob alfa 0 = cor da borda mais próxima.
  3. a tela inteira de cada PNG é mantida (sem recorte): os `pivot_uv` do rig_ma02.json continuam valendo como estão.
Os rostos alinhados têm EXATAMENTE a tela da cabeça (1245×892): saem no MESMO tamanho da cabeça derivada.
Saída: game/assets/robo/ma02/<código>.png (+ manifesto.json com tamanhos e fatores).
Uso: python3 art/src/ma02/deriva.py
"""
import json
import os

import cv2
import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.abspath(os.path.join(AQUI, '../../..'))
FONTE = os.path.join(AQUI, 'fonte', 'MA02')
DEST = os.path.join(RAIZ, 'game/assets/robo/ma02')
K = 6.0          # textura ≈ 6× o tamanho no jogo (nítida no ampliado; mipmaps cuidam do 1× e do 0,727×)
K_FAIXA = 8.0    # as fitas dos membros são finas (3–4 px de jogo): um pouco mais de resolução na largura


def limpa_alfa(im):
    im = im.copy()
    a = im[:, :, 3]
    n, lab, st, _ = cv2.connectedComponentsWithStats((a > 12).astype(np.uint8), 8)
    if n > 1:
        areas = st[1:, cv2.CC_STAT_AREA]
        grande = areas.max()
        for i, ar in enumerate(areas, start=1):
            if ar < grande * 0.02:
                a[lab == i] = 0
    sil = (a > 12).astype(np.uint8)
    a[cv2.dilate(sil, np.ones((9, 9), np.uint8)) == 0] = 0
    dist = cv2.distanceTransform((a >= 128).astype(np.uint8), cv2.DIST_L2, 5)
    a[(dist >= 3.0) & (a >= 200)] = 255
    im[:, :, 3] = a
    return im


def reduz(im, w, h):
    a = im[:, :, 3:4].astype(np.float32) / 255.0
    pm = np.dstack([im[:, :, :3].astype(np.float32) * a, a * 255.0])
    r = cv2.resize(pm, (w, h), interpolation=cv2.INTER_AREA)
    al = r[:, :, 3:4] / 255.0
    rgb = np.where(al > 1e-4, r[:, :, :3] / np.maximum(al, 1e-4), 0)
    out = np.dstack([np.clip(rgb, 0, 255), np.clip(r[:, :, 3], 0, 255)]).astype(np.uint8)
    vazio = (out[:, :, 3] == 0).astype(np.uint8)
    if vazio.any() and (1 - vazio).any():
        _, idx = cv2.distanceTransformWithLabels(vazio, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
        ys, xs = np.where(vazio == 0)
        mapa = np.zeros((idx.max() + 1, 3), np.uint8)
        mapa[idx[ys, xs]] = out[ys, xs, :3]
        sel = vazio.astype(bool)
        out[sel, :3] = mapa[idx[sel]]
    return out


# cor do jogador (Data.COLORS do jogo, na mesma ordem): o VERMELHO do conceito nestas peças vira a cor do jogador;
# sombra e granulação do giz ficam (a cor nova é multiplicada pelo valor relativo de cada pixel ao vermelho médio).
CORES = ['#4f86d9', '#5cc45c', '#f06aa8', '#f2c84b']
PECAS_COR = ['CA01-01', 'CA01-06', 'CA01-06_frente', 'CA02-06']


def recolore(im, hexcor):
    hsv = cv2.cvtColor(np.ascontiguousarray(im[:, :, :3]), cv2.COLOR_BGR2HSV).astype(np.float32)
    h, s, v = hsv[:, :, 0], hsv[:, :, 1] / 255.0, hsv[:, :, 2] / 255.0
    dh = np.minimum(h, 180.0 - h)
    m = np.clip((13.0 - dh) / 6.0, 0, 1) * np.clip((s - 0.3) / 0.2, 0, 1) * (im[:, :, 3] > 0)
    if m.sum() < 10:
        return im.copy()
    vref = float(np.median(v[m > 0.9])) if (m > 0.9).any() else 0.8
    rgb = np.array([int(hexcor[i:i + 2], 16) for i in (1, 3, 5)], np.float32)[::-1] / 255.0   # BGR
    k = (v / max(vref, 1e-3))[:, :, None]
    novo = np.where(k <= 1.0, rgb[None, None, :] * k, rgb[None, None, :] + (1.0 - rgb[None, None, :]) * (k - 1.0) * 1.5)
    base = im[:, :, :3].astype(np.float32) / 255.0
    out = im.copy()
    out[:, :, :3] = (np.clip(base * (1 - m[:, :, None]) + novo * m[:, :, None], 0, 1) * 255).astype(np.uint8)
    return out


def largura_jogo(rig):
    """Maior largura em jogo de cada sprite nas montagens da MA02 (neutro e guarda)."""
    w = {}
    for pose in rig['poses'].values():
        for p in pose['parts'].values():
            sp = p.get('sprite', '')
            if 'width_game' in p:
                w[sp] = max(w.get(sp, 0.0), float(p['width_game']))
    return w


def main():
    rig = json.load(open(os.path.join(FONTE, 'rig_ma02.json')))
    larg = largura_jogo(rig)
    larg['CA01-06_frente'] = larg['CA01-06']
    os.makedirs(DEST, exist_ok=True)
    man = {}
    itens = [(n[:-4], os.path.join(FONTE, 'sprites', n)) for n in sorted(os.listdir(os.path.join(FONTE, 'sprites')))
             if n.endswith('.png') and n[:-4] in larg]
    for nome, cam in itens:
        im = cv2.imread(cam, cv2.IMREAD_UNCHANGED)
        k = K_FAIXA if nome.endswith('_faixa') else K
        f = larg[nome] * k / im.shape[1]
        w, h = max(1, round(im.shape[1] * f)), max(1, round(im.shape[0] * f))
        cv2.imwrite(os.path.join(DEST, nome + '.png'), reduz(limpa_alfa(im), w, h))
        man[nome] = {'origem': [im.shape[1], im.shape[0]], 'textura': [w, h], 'largura_jogo': larg[nome]}
    for nome in PECAS_COR:   # variantes por cor de jogador (feitas na textura já reduzida: rápidas e sem halo)
        im = cv2.imread(os.path.join(DEST, nome + '.png'), cv2.IMREAD_UNCHANGED)
        for i, c in enumerate(CORES):
            cv2.imwrite(os.path.join(DEST, '%s_c%d.png' % (nome, i)), recolore(im, c))
            man['%s_c%d' % (nome, i)] = dict(man[nome], cor=c)
    cab = man['CA01-01']
    for i in range(1, 7):
        cod = 'EF01-%02d' % i
        im = cv2.imread(os.path.join(FONTE, 'faces', cod + '_alinhado.png'), cv2.IMREAD_UNCHANGED)
        assert [im.shape[1], im.shape[0]] == cab['origem'], cod
        w, h = cab['textura']
        cv2.imwrite(os.path.join(DEST, cod + '.png'), reduz(limpa_alfa(im), w, h))
        man[cod] = {'origem': cab['origem'], 'textura': [w, h], 'largura_jogo': cab['largura_jogo'], 'mesma_tela': 'CA01-01'}
    json.dump(man, open(os.path.join(DEST, 'manifesto.json'), 'w'), indent=1)
    tot = sum(v['textura'][0] * v['textura'][1] for v in man.values())
    print('%d texturas, %.2f Mpx' % (len(man), tot / 1e6))
    for k_, v in man.items():
        print(k_, v['textura'])


if __name__ == '__main__':
    main()
