#!/usr/bin/env python3
"""MP13 — derivados para o jogo a partir do pacote aprovado (os originais em fonte/ NÃO são tocados).

Para cada peça MP12:
  1. alfa: remove só RESÍDUOS FORA da silhueta (componentes conexos pequenos e soltos) e devolve opacidade 255 ao
     MIOLO sólido (pixels a ≥ 3 px da borda com alfa ≥ 200; o pacote chega com 250–254 no sólido). Borda, furos e
     granulação interna ficam como estão: nada de limiar global, nada de dilatar o fundo, nada de RGB opaco.
  2. recorta na caixa do alfa (+ margem) e reduz com alfa PRÉ-MULTIPLICADO (sem halo escuro/colorido na redução).
  3. RGB sob alfa 0 = cor da borda mais próxima (a filtragem linear/mipmap não puxa cor de fundo escondida).
Cabeças: os 6 rostos (MP12-18..23) entram na tela do monitor da cabeça com UMA transformação comum (o mesmo sistema
local para os seis; nenhum rosto é recortado e centralizado sozinho) e máscara rigorosa da tela → cabeca_<rosto>.png.
Saída: game/assets/robo/mp13/*.png + manifesto.json (origem do recorte e fator px_textura / px_peça de cada uma).
Uso: python3 art/src/mp13/deriva.py
"""
import glob
import json
import os

import cv2
import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.abspath(os.path.join(AQUI, '../../..'))
FONTE = os.path.join(AQUI, 'fonte')
DEST = os.path.join(RAIZ, 'game/assets/robo/mp13')
PROVA = os.path.join(RAIZ, 'art/out/mp13')

# nome no jogo: (peça, fator px_textura / px_peça). Fator ≈ escala da peça na guarda × 0,1 (guarda→jogo) × 6
# (textura a ~6× o tamanho no jogo: nítida no ampliado; mipmaps cuidam do 1×).
PECAS = {
    'antena': ('MP12-02', 0.16), 'tronco': ('MP12-03', 0.20), 'quadril': ('MP12-04', 0.19),
    'ombreira_am': ('MP12-05', 0.13), 'ombreira_vm': ('MP12-06', 0.12), 'braco': ('MP12-07', 0.13),
    'antebraco': ('MP12-08', 0.13), 'mao_pegada': ('MP12-09', 0.12), 'coxa': ('MP12-10', 0.14),
    'canela': ('MP12-11', 0.14), 'bota': ('MP12-12', 0.15), 'lenco_base': ('MP12-13', 0.17),
    'lenco_ext': ('MP12-14', 0.15), 'marreta': ('MP12-15', 0.55), 'mao_aberta': ('MP12-16', 0.12),
    'punho': ('MP12-17', 0.12),
}
CABECA = ('MP12-01', 0.25)
ROSTO_ZOOM = 1.3   # na guarda MP11-01 o rosto ocupa ~90% da largura da tela; os tracinhos laterais saem pela máscara
ROSTOS = {'travesso': 'MP12-18', 'determinado': 'MP12-19', 'esforco': 'MP12-20', 'panico': 'MP12-21',
          'exausto': 'MP12-22', 'alegria': 'MP12-23'}


def le(cod, pasta='02_MP12_Componentes'):
    return cv2.imread(glob.glob(f'{FONTE}/{pasta}/{cod}*')[0], cv2.IMREAD_UNCHANGED)   # BGRA uint8


def limpa_alfa(im):
    """Resíduos fora da silhueta → 0; miolo sólido → 255. Retorna cópia + nº de pixels mexidos (relatório)."""
    im = im.copy()
    a = im[:, :, 3]
    n, lab, st, _ = cv2.connectedComponentsWithStats((a > 12).astype(np.uint8), 8)
    if n > 1:
        areas = st[1:, cv2.CC_STAT_AREA]
        grande = areas.max()
        fora = np.zeros_like(a, bool)
        for i, ar in enumerate(areas, start=1):
            if ar < grande * 0.02:
                fora |= lab == i
        removidos = int((fora & (a > 0)).sum())
        a[fora] = 0
    else:
        removidos = 0
    # pó quase invisível (alfa ≤ 12) longe da silhueta também sai
    sil = (a > 12).astype(np.uint8)
    longe = cv2.dilate(sil, np.ones((9, 9), np.uint8)) == 0
    removidos += int((longe & (a > 0)).sum())
    a[longe] = 0
    dist = cv2.distanceTransform((a >= 128).astype(np.uint8), cv2.DIST_L2, 5)
    miolo = (dist >= 3.0) & (a >= 200)
    restaurados = int((miolo & (a < 255)).sum())
    a[miolo] = 255
    im[:, :, 3] = a
    return im, removidos, restaurados


def recorta(im, margem=6):
    ys, xs = np.where(im[:, :, 3] > 0)
    x0, y0 = max(xs.min() - margem, 0), max(ys.min() - margem, 0)
    x1, y1 = min(xs.max() + 1 + margem, im.shape[1]), min(ys.max() + 1 + margem, im.shape[0])
    return im[y0:y1, x0:x1], (int(x0), int(y0))


def reduz(im, f):
    """Redução com alfa pré-multiplicado; volta a RGB reto. RGB sob alfa 0 = vizinho opaco mais próximo."""
    a = im[:, :, 3:4].astype(np.float32) / 255.0
    pm = np.dstack([im[:, :, :3].astype(np.float32) * a, a * 255.0])
    w, h = max(1, round(im.shape[1] * f)), max(1, round(im.shape[0] * f))
    r = cv2.resize(pm, (w, h), interpolation=cv2.INTER_AREA)
    al = r[:, :, 3:4] / 255.0
    rgb = np.where(al > 1e-4, r[:, :, :3] / np.maximum(al, 1e-4), 0)
    out = np.dstack([np.clip(rgb, 0, 255), np.clip(r[:, :, 3], 0, 255)]).astype(np.uint8)
    # sangria de cor para fora da silhueta (só RGB; o alfa continua 0)
    vazio = (out[:, :, 3] == 0).astype(np.uint8)
    if vazio.any() and (1 - vazio).any():
        _, idx = cv2.distanceTransformWithLabels(vazio, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
        ys, xs = np.where(vazio == 0)
        mapa = np.zeros((idx.max() + 1, 3), np.uint8)
        mapa[idx[ys, xs]] = out[ys, xs, :3]
        sel = vazio.astype(bool)
        out[sel, :3] = mapa[idx[sel]]
    return out


def tela_da_cabeca(cab):
    """Máscara da tela do monitor: maior região verde-escura e opaca da cabeça (sem furos), afastada 6 px da moldura."""
    hsv = cv2.cvtColor(cab[:, :, :3], cv2.COLOR_BGR2HSV)       # tela: verde-escuro (matiz ~85); contorno: marrom (~5)
    esc = ((hsv[:, :, 0] > 55) & (hsv[:, :, 0] < 115) & (hsv[:, :, 2] < 75) & (cab[:, :, 3] > 200)).astype(np.uint8)
    esc = cv2.morphologyEx(esc, cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(esc, 8)
    i = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
    m = (lab == i).astype(np.uint8)
    cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    cheia = np.zeros_like(m)
    cv2.drawContours(cheia, cs, -1, 1, -1)
    return cv2.erode(cheia, np.ones((13, 13), np.uint8))


def rostos_na_cabeca(cab):
    """Uma transformação comum (escala + translação) leva a tela dos rostos (1536×1024, caixa da UNIÃO dos seis) ao
    retângulo útil da tela; cada rosto é composto e cortado pela máscara da tela."""
    m = tela_da_cabeca(cab)
    ys, xs = np.where(m > 0)
    sx0, sy0, sx1, sy1 = xs.min(), ys.min(), xs.max(), ys.max()
    rs = {k: le(c, '03_MP12_Expressoes') for k, c in ROSTOS.items()}
    uni = np.zeros(next(iter(rs.values())).shape[:2], bool)
    for r in rs.values():
        uni |= r[:, :, 3] > 40
    ys, xs = np.where(uni)
    fx0, fy0, fx1, fy1 = xs.min(), ys.min(), xs.max(), ys.max()
    # caixa da união dos seis cabe na tela; ×ROSTO_ZOOM aproxima da guarda (tracinhos laterais cortados pela máscara)
    k = min((sx1 - sx0) * 1.0 / (fx1 - fx0), (sy1 - sy0) * 0.92 / (fy1 - fy0)) * ROSTO_ZOOM
    cx, cy = (sx0 + sx1) / 2, (sy0 + sy1) / 2
    M = np.array([[k, 0, cx - k * (fx0 + fx1) / 2], [0, k, cy - k * (fy0 + fy1) / 2]], np.float32)
    saida = {}
    for nome, r in rs.items():
        w = cv2.warpAffine(r, M, (cab.shape[1], cab.shape[0]), flags=cv2.INTER_AREA,
                           borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
        al = (w[:, :, 3:4].astype(np.float32) / 255.0) * m[:, :, None]
        c = cab.copy()
        c[:, :, :3] = (cab[:, :, :3] * (1 - al) + w[:, :, :3] * al).astype(np.uint8)
        saida[nome] = c
    return saida, {'tela_caixa': [int(sx0), int(sy0), int(sx1), int(sy1)], 'rosto_M': M.tolist()}


def grava(nome, im, fator, org, man, rel):
    t = reduz(im, fator)
    cv2.imwrite(os.path.join(DEST, nome + '.png'), t)
    man[nome] = {'fator': fator, 'org': list(org), 'tam': [int(t.shape[1]), int(t.shape[0])]}
    rel.append(f'{nome:14s} {t.shape[1]:4d}x{t.shape[0]:<4d} fator {fator}')


def main():
    os.makedirs(DEST, exist_ok=True)
    os.makedirs(PROVA, exist_ok=True)
    man, rel = {}, []
    for nome, (cod, f) in PECAS.items():
        im, rem, res = limpa_alfa(le(cod))
        im, org = recorta(im)
        grava(nome, im, f, org, man, rel)
        man[nome].update({'peca': cod, 'alfa_residuos_removidos': rem, 'alfa_miolo_restaurado': res})
    cab, rem, res = limpa_alfa(le(CABECA[0]))
    comp, info = rostos_na_cabeca(cab)
    for k, im in comp.items():
        im, org = recorta(im)
        grava('cabeca_' + k, im, CABECA[1], org, man, rel)
        man['cabeca_' + k].update({'peca': CABECA[0], 'rosto': ROSTOS[k]})
    man['_cabeca'] = info | {'alfa_residuos_removidos': rem, 'alfa_miolo_restaurado': res}
    json.dump(man, open(os.path.join(DEST, 'manifesto.json'), 'w'), indent=1)
    print('\n'.join(rel))


if __name__ == '__main__':
    main()
