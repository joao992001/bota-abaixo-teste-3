#!/usr/bin/env python3
"""DV01 — pranchas dos três conceitos e o comparativo atual × propostas (sem efeitos, mesma cor e escala).

Fundos a 1× = quadros REAIS do jogo (Canteiro, câmera padrão, 1920×1080) guardados em art/out/dv01/fonte/:
  arena_oficial_1x.png  (P1 = Marretão oficial azul)   arena_rc05_1x.png (P1 = RC05 articulado azul)
  oficial_rc05_2x.png   (quadro 0 do vídeo de comparação 60 fps: oficial | RC05, zoom 2×)
Uso: python3 art/src/dv01/pranchas.py
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(__file__))
import dv01 as D  # noqa: E402

OUT = D.OUT
FONTE = os.path.join(OUT, 'fonte')
BG = (238, 241, 245, 255)
TINTA = (32, 28, 40, 255)
CINZA = (96, 100, 112, 255)
CHAO_1X = 720            # topo do piso no quadro do jogo (px)


def fonte(sz, bold=True):
    p = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf' if bold else '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
    return ImageFont.truetype(p, sz)


def recorta(im, m=6):
    bb = im.split()[3].getbbox()
    if not bb:
        return im
    return im.crop((max(bb[0] - m, 0), max(bb[1] - m, 0), min(bb[2] + m, im.width), min(bb[3] + m, im.height)))


def robo(c, nome, escala, **extra):
    """PNG recortado + deslocamento do chão (y do chão dentro do recorte) para alinhar pés."""
    im, J = D.png(c, D.pose_de(c, nome, **extra), escala)
    cx0, cy0 = -75, -125                      # caixa padrão de D.png
    chao_y = (0 - cy0) * escala
    raiz_x = (0 - cx0) * escala
    bb = im.split()[3].getbbox()
    m = 6
    x0, y0 = max(bb[0] - m, 0), max(bb[1] - m, 0)
    return im.crop((x0, y0, min(bb[2] + m, im.width), min(bb[3] + m, im.height))), raiz_x - x0, chao_y - y0, J


def cola_no_chao(fundo, c, nome, x_raiz, y_chao, escala=1.0, **extra):
    im, rx, cy, J = robo(c, nome, escala, **extra)
    fundo.alpha_composite(im, (int(round(x_raiz - rx)), int(round(y_chao - cy))))
    return J


def rotulo(d, xy, txt, sz=22, cor=TINTA, bold=True, anchor='la'):
    d.text(xy, txt, font=fonte(sz, bold), fill=cor, anchor=anchor)


def painel(folha, caixa, cor=(250, 251, 252, 255)):
    d = ImageDraw.Draw(folha)
    d.rounded_rectangle(caixa, radius=14, fill=cor)


def arena_1x(nome='arena_oficial_1x.png', x0=380, x1=1320, y0=540, y1=780):
    im = Image.open(os.path.join(FONTE, nome)).convert('RGBA')
    return im.crop((x0, y0, x1, y1)), CHAO_1X - y0, x0


POSES_ROT = [('guarda', 'guarda'), ('corrida', 'corrida'), ('golpe', 'golpe pesado (contato)'), ('reacao', 'reação a dano')]


def prancha_conceito(c):
    W, H = 1920, 1080
    f = Image.new('RGBA', (W, H), BG)
    d = ImageDraw.Draw(f)
    rotulo(d, (40, 26), f'DV01 · Conceito {c["nome"]}', 40)
    rotulo(d, (40, 80), f'{c["frase"]}  ·  personalidade: {c["personalidade"]}', 21, CINZA, False)
    # guarda grande
    painel(f, (30, 120, 620, 700))
    im, rx, cy, _ = robo(c, 'guarda', 5.0)
    f.alpha_composite(im, (int(325 - im.width / 2), int(660 - cy)))
    rotulo(d, (50, 132), 'GUARDA (cor P1, sem efeitos)', 22)
    # três poses de ação
    for i, (nome, txt) in enumerate(POSES_ROT[1:]):
        x0 = 640 + i * 425
        painel(f, (x0, 120, x0 + 410, 700))
        im, rx, cy, _ = robo(c, nome, 3.2)
        f.alpha_composite(im, (int(x0 + 205 - im.width / 2), int(640 - cy)))
        rotulo(d, (x0 + 20, 132), txt.upper(), 22)
    # silhuetas
    painel(f, (30, 720, 900, 1060))
    rotulo(d, (50, 732), 'SILHUETAS (leitura sem cor)', 22)
    for i, (nome, txt) in enumerate(POSES_ROT):
        im, rx, cy, _ = robo(c, nome, 2.2)
        s = D.silhueta(im)
        f.alpha_composite(s, (int(140 + i * 210 - im.width / 2), int(1030 - cy)))
    # 1× na arena real (junto dos robôs oficiais do quadro)
    painel(f, (920, 720, 1890, 1060))
    rotulo(d, (940, 732), '1× NA ARENA (tamanho real; os outros robôs são os oficiais do jogo)', 19)
    ar, chao, _ = arena_1x()
    for i, (nome, _t) in enumerate(POSES_ROT):
        cola_no_chao(ar, c, nome, 70 + i * 80, chao)
    f.alpha_composite(ar, (935, 790))
    rotulo(d, (940, 1036), 'esq.: as 4 poses do conceito · centro/dir.: P3, P1 (Marretão oficial) e P2', 16, CINZA, False)
    f.convert('RGB').save(os.path.join(OUT, f'conceito_{c["id"]}.png'))


def recolore_verde_azul(im):
    """RC05 foi gravada com o P1 verde no vídeo de comparação: leva o verde do corpo para o azul P1 (só esse matiz)."""
    hsv = im.convert('RGB').convert('HSV')
    h, s, v = hsv.split()
    alvo = 152  # ~215° em 0..255
    hp = h.point(lambda x: alvo if 55 <= x <= 120 else x)
    out = Image.merge('HSV', (hp, s, v)).convert('RGBA')
    out.putalpha(im.split()[3] if im.mode == 'RGBA' else 255)
    return out


def comparativo():
    W, H = 1920, 1080
    f = Image.new('RGBA', (W, H), BG)
    d = ImageDraw.Draw(f)
    rotulo(d, (40, 26), 'DV01 · Atual × propostas — guarda, sem efeitos, mesma cor (P1) e mesma escala', 34)
    rotulo(d, (40, 74), 'em cima: 3× · embaixo: 1× na arena real (Canteiro, câmera padrão do jogo)', 21, CINZA, False)
    # 3×: oficial e RC05 vêm do quadro 0 do vídeo de comparação (zoom 2× → ×1,5)
    q = Image.open(os.path.join(FONTE, 'oficial_rc05_2x.png')).convert('RGBA')
    cols = [('OFICIAL (atual)', None), ('RC05 (articulado)', None)] + [(f'{c["id"]} · {c["nome"][4:]}', c) for c in D.CONCEITOS]
    larg = 362
    for i, (txt, c) in enumerate(cols):
        x0 = 30 + i * (larg + 10)
        painel(f, (x0, 110, x0 + larg, 640))
        rotulo(d, (x0 + 14, 122), txt, 20)
        if c is None:
            # recortes do vídeo (oficial à esq., RC05 à dir.); chão no y do vídeo
            box = (285, 512, 485, 702) if i == 0 else (1225, 466, 1435, 698)
            crop = q.crop(box)
            if i == 1:
                crop = recolore_verde_azul(crop)
            crop = crop.resize((int(crop.width * 1.5), int(crop.height * 1.5)), Image.LANCZOS)
            f.alpha_composite(crop, (int(x0 + larg / 2 - crop.width / 2), 625 - crop.height + 8))
        else:
            im, rx, cy, _ = robo(c, 'guarda', 3.0)
            f.alpha_composite(im, (int(x0 + larg / 2 - im.width / 2), int(625 - cy)))
    # 1×: quadro real do jogo com P1 oficial; RC05 (P1 da outra captura) recortada da mesma arena; A/B/C colados no chão
    painel(f, (30, 660, 1890, 1060))
    ar, chao, x_quadro = arena_1x(x0=300, x1=1300)
    for i, c in enumerate(D.CONCEITOS):
        cola_no_chao(ar, c, 'guarda', 75 + i * 75, chao)
    f.alpha_composite(ar, (45, 700))
    try:
        r = Image.open(os.path.join(FONTE, 'arena_rc05_1x.png')).convert('RGBA')
        rx, ry = (int(v) for v in open(os.path.join(FONTE, 'arena_rc05_1x.txt')).read().split()[:2])
        rc = r.crop((rx - 60, ry, rx + 60, ry + 240))
        f.alpha_composite(rc, (1080, 700))
        rotulo(d, (1080, 945), 'RC05 a 1× (P1)', 16, CINZA, False)
    except FileNotFoundError:
        pass
    rotulo(d, (45, 945), 'A, B, C (guarda) colados no chão · P3 · P1 = Marretão oficial · P2 (oficial verde)', 16, CINZA, False)
    rotulo(d, (1230, 700), 'Leitura a 1× (olhando a tela inteira):', 18)
    notas = ['A: rosto de tela e capacete aparecem mesmo', '    pequenos; a marreta fica fora do rosto.',
             'B: balde + lente amarela leem; remendo,', '    rebites e manômetro somem.',
             'C: V do peito, viseira e botas leem; o rosto', '    vira uma faixa de luz (pouca expressão).',
             'Oficial: compacto, olhos grandes; tronco', '    pequeno e coberto pela marreta.',
             'RC05: alto e fino; cabeça pequena.', '(o quadro do vídeo traz o fundo do laboratório)']
    for k, t in enumerate(notas):
        rotulo(d, (1230, 732 + k * 30), t, 17, TINTA, False)
    f.convert('RGB').save(os.path.join(OUT, 'comparativo_atual_x_propostas.png'))


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for c in D.CONCEITOS:
        prancha_conceito(c)
        print('ok conceito', c['id'])
    comparativo()
    print('ok comparativo')
