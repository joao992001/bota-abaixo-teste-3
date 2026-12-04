#!/usr/bin/env python3
"""RC04 F1.3 — pranchas do impacto (I01/I02/I03) e do limite estrutural. Réplica do rig; nada entra no jogo.

  python3 art/src/rc04/f13/pranchas13.py impacto     → art/out/rc04/f13/
      impacto_variantes.png        LIMPA: P03·8 (F1.2) · I01 · I02 · I03 (B+), mesmo enquadramento, ampliado
      impacto_silhuetas.png        sombra chapada no tamanho de estudo e no tamanho REAL do jogo (1:1), + cor 1:1
      impacto_tecnica.png          TÉCNICA: alcance dos braços, linha do cabo para face plana, topo da cabeça, números
      estrutura_I03.png            LIMPA: as duas faces (−17,5° e −7,5°) × G0 · B+ · C− · P+ (mesma busca, mesmo alvo)
      estrutura_I03_tecnica.png    TÉCNICA: a mesma grade com juntas, alcance e números
      fronteira_face_maos.png      gráfico: ângulo da face × altura mínima das mãos (fronteira.json)
"""
import json
import math
import os
import sys

from PIL import Image, ImageDraw

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
sys.path.insert(0, os.path.join(AQUI, '..', 'f12'))
import lab13 as L  # noqa: E402
import pranchas as PR  # noqa: E402  (F1.2)

E, T, BR = L.E, L.T, L.BR
RAIZ = os.path.normpath(os.path.join(AQUI, '..', '..', '..', '..'))
SAIDA = os.path.join(RAIZ, 'art', 'out', 'rc04', 'f13')
CINZA = (0xa3, 0xaa, 0xb6)
TINTA2 = (0x55, 0x5c, 0x68)
SERIE = {'G0': '#257de0', 'B+': '#f47230', 'C-': '#00b894', 'P+': '#f2a600'}   # ordem fixa (dataviz, validada)
GNOME = {'G0': 'G0 oficial', 'B+': 'B+ braços +15 %', 'C-': 'C− cabo −15 %', 'P+': 'P+ pegas +10 px'}
_t = PR._texto


def hexrgb(h, a=255):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)) + (a,)


def variantes():
    return json.load(open(os.path.join(AQUI, 'variantes.json')))


def J_de(g, pose):
    with L.geometria(g):
        return E.junta(pose)


def J_p03(i):
    q = dict(json.load(open(os.path.join(AQUI, '..', 'f12', 'poses_f12.json')))['propostas']['P03']['poses'][i])
    q.pop('_medidas', None)
    return E.junta(q)


def impactos():
    V = variantes()['melhor']
    return [('P03 · 8 (F1.2)', 'G0', J_p03(7), None),
            ('I01 — face −17,5°', 'G0', J_de('G0', V['G0']['-17.5']['pose']), V['G0']['-17.5']),
            ('I02 — face −7,5°', 'G0', J_de('G0', V['G0']['-7.5']['pose']), V['G0']['-7.5']),
            ('I03 — B+ face −7,5°', 'B+', J_de('B+', V['B+']['-7.5']['pose']), V['B+']['-7.5'])]


def limpa(itens, saida, k=4.4, cw=135, ch=150):
    W, H = int(cw * k), int(ch * k)
    tela = BR.Tela(W * len(itens), 46 + H, fundo=E.FUNDO)
    for c, (rot, g, J, _) in enumerate(itens):
        _t(tela, c * W + W / 2, 12, rot, 20, negrito=True, ancora='ma')
        E.celula(tela, c * W + 48 * k, 46 + H - 12 * k, k, J)
    tela.final().save(saida)


def silhuetas(itens, saida):
    k1, cw, ch = 2.2, 135, 150
    W1, H1 = int(cw * k1), int(ch * k1)
    W2, H2 = cw, ch
    tela = BR.Tela(W1 * len(itens), 40 + H1 + 50 + H2 * 2 + 20, fundo=(0xf7, 0xf8, 0xfa))
    for c, (rot, g, J, _) in enumerate(itens):
        _t(tela, c * W1 + W1 / 2, 10, rot, 16, negrito=True, ancora='ma')
        E.celula(tela, c * W1 + 48 * k1, 40 + H1 - 12 * k1, k1, J, silhueta=PR.SOMBRA, cor_alvo=PR.SOMBRA_ALVO)
    y2 = 40 + H1 + 14
    _t(tela, 14, y2, 'Tamanho real no jogo (1 px = 1 px da tela 1920×1080): sombra e cor', 15, negrito=True)
    for c, (rot, g, J, _) in enumerate(itens):
        x = c * W1 + (W1 - W2) / 2
        E.celula(tela, x + 48, y2 + 30 + H2 - 12, 1.0, J, silhueta=PR.SOMBRA, cor_alvo=PR.SOMBRA_ALVO)
        E.celula(tela, x + 48, y2 + 30 + 2 * H2 - 12, 1.0, J)
    tela.final().save(saida)


def topo_cabeca(J):
    cs = T.D['cabeca']
    return (J['cabeca'] + T.rot(complex(0, -cs[1]), J['cabeca_a'])).imag


def marcas_impacto(tela, ox, oy, k, J, g):
    """Juntas + alcance dos braços (círculo em volta de cada ombro) + linha do cabo para face PLANA no topo do alvo
    (y = −70 − ½ altura da cabeça da marreta) + topo da cabeça + ponto de toque e o canto que lidera."""
    pc = BR.Pincel(tela, ox, oy, k)
    pc.esqueleto(J)
    with L.geometria(g):
        alc = (T.D['braco'] + T.D['antebraco']) * 0.97
    for o, cor in ((J['ombro_f'], (0x25, 0x7d, 0xe0, 200)), (J['ombro_t'], (0x25, 0x7d, 0xe0, 110))):
        pc.circulo(o, alc, None, contorno=cor, larg=1.5)
    yh = L.TOPO - E.FE['cabeca'][1] / 2
    pc.linha([complex(-60, yh), complex(85, yh)], (0xd9, 0x3d, 0x5a, 230), 2, tracejada=5)
    yc = topo_cabeca(J)
    pc.linha([complex(-60, yc), complex(40, yc)], (0x55, 0x5c, 0x68, 200), 1.2, tracejada=3)
    pt = L.ponto_toque(J)
    pc.circulo(pt, 5, (0xd9, 0x3d, 0x5a, 255), px=True)
    face = J['ferr_fim'] + J['normal'] * E.FE['cabeca'][1] / 2
    d = J['ferr_dir'] * E.FE['cabeca'][0] / 2
    pc.linha([face - d, face + d], (0xd9, 0x3d, 0x5a, 255), 3)
    pc.circulo((J['mao0'] + J['mao1']) / 2, 4, (0x00, 0x9e, 0x73, 255), contorno=(255, 255, 255, 255), larg=1.5,
               px=True)


def numeros(J, g):
    m = L.medidas(J, L.ponto_toque(J))
    vis = L.viseira_visivel(J)
    maos = ((J['mao0'] + J['mao1']) / 2).imag
    return ['face %.1f° · canto lidera %.1f px' % (m['face_graus'], abs(E.FE['cabeca'][0] * math.sin(
                math.radians(m['face_graus'])))),
            'mãos %.0f px %s do topo da cabeça' % (abs(maos - topo_cabeca(J)), 'abaixo' if maos > topo_cabeca(J)
                                                  else 'acima'),
            'braços trás/frente %.2f / %.2f · viseira %d %%' % (J['ext'][0], J['ext'][1], round(vis * 100)),
            'bacia y %.0f · tronco %.0f° · equilíbrio %+.0f px' % (J['bacia'].imag, math.degrees(J['incl']),
                                                                 m['equilibrio'])]


def tecnica(itens, saida, k=3.4, cw=135, ch=150, titulo=None):
    W, H = int(cw * k), int(ch * k)
    tela = BR.Tela(W * len(itens), 60 + H + 92, fundo=(0xfb, 0xfb, 0xfc))
    _t(tela, 14, 8, titulo or 'Impacto — técnica', 15, negrito=True)
    _t(tela, 14, 30, 'azul: alcance dos braços (círculo em volta do ombro)   vermelho tracejado: altura do cabo para a '
                     'face ficar PLANA no topo do alvo   cinza: topo da cabeça   verde: meio das mãos   vermelho: face e '
                     '1º toque', 11.5, cor=TINTA2)
    for c, (rot, g, J, _) in enumerate(itens):
        ox, oy = c * W + 48 * k, 60 + H - 12 * k
        E.celula(tela, ox, oy, k, J)
        marcas_impacto(tela, ox, oy, k, J, g)
        _t(tela, c * W + 12, 62, rot, 14, negrito=True)
        for i, s in enumerate(numeros(J, g)):
            _t(tela, c * W + 12, 60 + H + 6 + i * 20, s, 12, cor=TINTA2)
    tela.final().save(saida)


def estrutura():
    V = variantes()
    linhas = []
    for a, rot in (('-17.5', 'face −17,5° (família I01)'), ('-7.5', 'face −7,5° (família I02)')):
        lin = []
        for g in L.GEOMETRIAS:
            d = V['melhor'].get(g, {}).get(a)
            lin.append((GNOME[g], g, J_de(g, d['pose']) if d else None, d))
        linhas.append((rot, lin))
    return linhas, V


def estrutura_pranchas(saida_limpa, saida_tec):
    linhas, V = estrutura()
    for tec, saida in ((False, saida_limpa), (True, saida_tec)):
        k, cw, ch = 3.0, 135, 150
        W, H = int(cw * k), int(ch * k)
        extra = 92 if tec else 0
        esq = 40
        tela = BR.Tela(esq + W * 4, 40 + (H + extra + 30) * 2, fundo=(0xfb, 0xfb, 0xfc) if tec else E.FUNDO)
        for c, g in enumerate(L.GEOMETRIAS):
            _t(tela, esq + c * W + W / 2, 10, GNOME[g] + ('  (controle)' if g == 'G0' else ''), 17, negrito=True,
               ancora='ma')
        for r, (rot, lin) in enumerate(linhas):
            y0 = 40 + r * (H + extra + 30)
            _t(tela, esq + 8, y0 + 4, rot, 14, negrito=True, cor=TINTA2)
            for c, (nome, g, J, d) in enumerate(lin):
                ox, oy = esq + c * W + 48 * k, y0 + 30 + H - 12 * k
                if J is None:
                    _t(tela, esq + c * W + W / 2, y0 + H / 2, 'nenhuma pose passa', 15, cor=TINTA2, ancora='ma')
                    continue
                E.celula(tela, ox, oy, k, J)
                if tec:
                    marcas_impacto(tela, ox, oy, k, J, g)
                    n = V['viaveis'][g][rot.split('°')[0].replace('face ', '').replace('−', '-').replace(',', '.')]
                    txt = numeros(J, g)[1:] + ['poses aprovadas na busca: %d de 48 000' % n]
                    for i, s in enumerate(txt):
                        _t(tela, esq + c * W + 12, oy + 14 + i * 20, s, 12, cor=TINTA2)
        tela.final().save(saida)


def grafico_fronteira(saida):
    """Linha por geometria: x = ângulo da face no impacto (0 = plana), y = quanto as mãos conseguem ficar ABAIXO do
    topo da cabeça. Gráfico estático: legenda + rótulo direto no fim de cada linha (contraste < 3:1 em 3 cores)."""
    F = json.load(open(os.path.join(AQUI, 'fronteira.json')))['fronteira']
    s = 2
    Wd, Hd = 1100, 560
    im = Image.new('RGB', (Wd * s, Hd * s), (255, 255, 255))
    dr = ImageDraw.Draw(im)
    x0, x1, y0, y1 = 90, 960, 470, 70           # área do gráfico
    ax, bx_, ay, by_ = -45.0, 0.0, -2.0, 36.0

    def X(a):
        return (x0 + (a - ax) / (bx_ - ax) * (x1 - x0)) * s

    def Y(v):
        return (y0 + (v - ay) / (by_ - ay) * (y1 - y0)) * s

    def txt(x, y, t, tam=13, cor=(0x19, 0x19, 0x19), anc='la', neg=False):
        dr.text((x, y), t, fill=cor, font=E.fonte(tam * s, neg), anchor=anc)

    txt(20 * s, 14 * s, 'Quanto mais plana a face no topo do alvo, mais alto as mãos precisam subir', 17, neg=True)
    txt(20 * s, 38 * s, 'Mãos mais baixas possíveis (px abaixo do topo da cabeça) em cada ângulo da face, entre as poses '
                        'que o rig monta e que passam nos critérios de leitura', 12, cor=(0x66, 0x66, 0x66))
    for v in range(0, 36, 5):
        dr.line([(X(ax), Y(v)), (X(bx_), Y(v))], fill=(0xee, 0xee, 0xee), width=s)
        txt(X(ax) - 8 * s, Y(v), '%d' % v, 11, cor=(0x66, 0x66, 0x66), anc='rm')
    for a in range(-45, 1, 5):
        txt(X(a), Y(ay) + 8 * s, '%d°' % a, 11, cor=(0x66, 0x66, 0x66), anc='ma')
    dr.line([(X(ax), Y(0)), (X(bx_), Y(0))], fill=(0x99, 0x99, 0x99), width=s)
    txt(X(ax), Y(0) - 4 * s, 'mãos na altura do topo da cabeça', 11, cor=(0x66, 0x66, 0x66), anc='ld')
    txt((x0 + x1) / 2 * s, Y(ay) + 30 * s, 'ângulo da face no impacto (0° = face plana no topo do alvo)', 12,
        cor=(0x66, 0x66, 0x66), anc='ma')
    for a, rot in ((-24.5, 'P03'), (-17.5, 'I01'), (-7.5, 'I02')):
        dr.line([(X(a), Y(by_)), (X(a), Y(ay))], fill=(0xcc, 0xcc, 0xcc), width=s)
        txt(X(a), Y(by_) - 4 * s, rot, 11, cor=(0x66, 0x66, 0x66), anc='md')
    rotulos = []
    for g in ('G0', 'B+', 'C-', 'P+'):
        pts = sorted((float(a), v[0]) for a, v in F[g].items())
        cor = hexrgb(SERIE[g])[:3]
        q = [(X(a), Y(v)) for a, v in pts]
        dr.line(q, fill=cor, width=2 * s, joint='curve')
        for x, y in q:
            dr.ellipse([x - 4 * s, y - 4 * s, x + 4 * s, y + 4 * s], fill=cor, outline=(255, 255, 255), width=s)
        rotulos.append((pts[-1], g, cor))
    # legenda (sempre presente) à direita, com amostra de cor + nome em tinta de texto
    for i, g in enumerate(('G0', 'B+', 'C-', 'P+')):
        y = (y1 + 10 + i * 26) * s
        dr.line([(980 * s, y), (1004 * s, y)], fill=hexrgb(SERIE[g])[:3], width=3 * s)
        txt(1010 * s, y, GNOME[g].split(' ')[0], 13, anc='lm', neg=True)
        txt(1010 * s, y + 13 * s, ' '.join(GNOME[g].split(' ')[1:]), 10, cor=(0x66, 0x66, 0x66), anc='lm')
    im.resize((Wd, Hd), Image.LANCZOS).save(saida)


if __name__ == '__main__':
    os.makedirs(SAIDA, exist_ok=True)
    if len(sys.argv) < 2 or sys.argv[1] == 'impacto':
        it = impactos()
        limpa(it, os.path.join(SAIDA, 'impacto_variantes.png'))
        silhuetas(it, os.path.join(SAIDA, 'impacto_silhuetas.png'))
        tecnica(it, os.path.join(SAIDA, 'impacto_tecnica.png'),
                titulo='Impacto — técnica (mesmo alvo a 62 px, mesmo enquadramento)')
        estrutura_pranchas(os.path.join(SAIDA, 'estrutura_I03.png'), os.path.join(SAIDA, 'estrutura_I03_tecnica.png'))
        grafico_fronteira(os.path.join(SAIDA, 'fronteira_face_maos.png'))
        for rot, g, J, d in it:
            print(rot, '|', ' | '.join(numeros(J, g)))
