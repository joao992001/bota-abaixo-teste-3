#!/usr/bin/env python3
"""DV01 — prova de recorte/articulação da direção recomendada (A · Operário de brinquedo).

Mesmo boneco de dv01.py (as peças são as mesmas da demo): peças explodidas com pivô, montagem com esqueleto e ordem de
desenho, juntas dobrando (sobreposição sem fresta) e o mapa para os parâmetros do rig real (rig_novo.gd + JSON).
Uso: python3 art/src/dv01/prova_rig.py   →  art/out/dv01/prova_rig_A.png
"""
import io
import json
import math
import os
import sys

import cairosvg
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(__file__))
import dv01 as D  # noqa: E402
import pranchas as PR  # noqa: E402

C = D.CONCEITO_A
COR = D.AZUL
BG = (238, 241, 245, 255)
TINTA = (32, 28, 40, 255)
CINZA = (96, 100, 112, 255)
VERM = '#e2455b'


def render(corpo, vb, esc):
    x0, y0, w, h = vb
    s = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{int(w * esc)}" height="{int(h * esc)}" '
         f'viewBox="{x0} {y0} {w} {h}">{corpo}</svg>')
    return Image.open(io.BytesIO(cairosvg.svg2png(bytestring=s.encode()))).convert('RGBA')


def cruz(x, y, r=2.2, cor=VERM, w=0.55):
    return (f'<path d="M{x - r:.2f},{y:.2f} H{x + r:.2f} M{x:.2f},{y - r:.2f} V{y + r:.2f}" stroke="{cor}" '
            f'stroke-width="{w}"/><circle cx="{x:.2f}" cy="{y:.2f}" r="{r * 0.45:.2f}" fill="none" stroke="{cor}" stroke-width="{w * 0.7}"/>')


def ponto(x, y, r=1.1, cor='#2a9d8f'):
    return f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r:.2f}" fill="{cor}" stroke="#ffffff" stroke-width="0.35"/>'


# peça → (svg local, caixa local (x0,y0,w,h), pontos-filho [(x,y,nome)], texto da medida)
def pecas():
    c = C
    lomb = c['lombar']
    ofs = lambda k: (c[k][0], c[k][1])  # noqa: E731
    L = [
        ('cabeça', D.A_cabeca(COR, 'normal'), (-20, -42, 42, 46), [], '31×25 + capacete · pivô: pescoço'),
        ('tronco', D.A_tronco(COR), (-16, -24, 32, 28),
         [(*ofs('pescoco'), 'pescoço'), (*ofs('ombro_f'), 'ombro F'), (*ofs('ombro_t'), 'ombro T')], f'altura {c["tronco_h"]:.0f} · pivô: lombar'),
        ('bacia', D.A_bacia(COR), (-13, -8, 26, 16),
         [(lomb[0], lomb[1], 'lombar'), (*c['quadril_f'], 'quadril F'), (*c['quadril_t'], 'quadril T')], '20×8 · pivô: quadril'),
        ('coxa', D.A_coxa(COR, c['coxa']), (-6, -7, c['coxa'] + 12, 14), [(c['coxa'], 0, 'joelho')], f'{c["coxa"]:.0f} px'),
        ('canela', D.A_canela(COR, c['canela']), (-6, -7, c['canela'] + 12, 14), [(c['canela'], 0, 'tornozelo')],
         f'{c["canela"]:.0f} px · tampa do joelho'),
        ('pé', D.A_pe(COR), (-10, -12, 26, 15), [], 'bota 21 · pivô: tornozelo'),
        ('braço', D.A_braco(COR, c['braco']), (-6, -6, c['braco'] + 12, 12), [(c['braco'], 0, 'cotovelo')], f'{c["braco"]:.1f} px'),
        ('antebraço', D.A_antebraco(COR, c['antebraco']), (-6, -6, c['antebraco'] + 12, 12), [(c['antebraco'], 0, 'mão')],
         f'{c["antebraco"]:.0f} px · tampa do cotovelo'),
        ('mão', D.A_mao(COR), (-8, -9, 16, 16), [], 'manopla · gira com o cabo'),
    ]
    return L


def explodidas(folha, x0, y0):
    d = ImageDraw.Draw(folha)
    esc = 5.0
    col_w = 230
    for i, (nome, svg, vb, filhos, txt) in enumerate(pecas()):
        cx = x0 + (i % 3) * col_w
        cy = y0 + (i // 3) * 200
        extra = cruz(0, 0) + ''.join(ponto(x, y) for (x, y, _n) in filhos)
        im = render(svg + extra, vb, 3.4 if nome == 'cabeça' else esc)
        folha.alpha_composite(im, (int(cx + col_w / 2 - im.width / 2), int(cy + 26)))
        PR.rotulo(d, (cx + 6, cy + 2), nome.upper(), 18)
        PR.rotulo(d, (cx + 6, cy + 176), txt, 13, CINZA, False)
    # marreta (longa) numa linha própria
    L = C['cabo']
    vb = (-6, -14, L + 16, 28)
    peg = C['pegas']
    extra = cruz(0, 0) + ponto(peg[0], 0, cor='#f08a3d') + ponto(peg[1], 0, cor='#f08a3d') + ponto(L + 8, 0)
    im = render(D.A_marreta(COR, L) + extra, vb, 5.0)
    yy = y0 + 3 * 200 + 6
    folha.alpha_composite(im, (x0 + 20, yy + 24))
    PR.rotulo(d, (x0 + 6, yy), 'MARRETA', 18)
    PR.rotulo(d, (x0 + 6, yy + 170), f'cabo {L:.0f} · cabeça 16×24 · pivô no pé do cabo · pegas a {peg[1]:.0f} e {peg[0]:.0f} (laranja) · face (verde)',
              13, CINZA, False)


ORDEM = ['braço de trás', 'mão de trás', 'perna de trás (coxa, canela, pé)', 'bacia', 'tronco', 'perna da frente',
         'cabeça', 'marreta', 'braço da frente', 'mão da frente']


def montado(folha, x0, y0, pose, titulo):
    d = ImageDraw.Draw(folha)
    corpo, J = D.desenha(C, pose, COR)
    J = D.resolve(C, pose)
    ossos = [('lombar', 'pescoco'), ('lombar', 'ombro_f'), ('lombar', 'ombro_t'), ('quadril', 'lombar'),
             ('quadril_f', 'joelho_f'), ('joelho_f', 'tornoz_f'), ('quadril_t', 'joelho_t'), ('joelho_t', 'tornoz_t'),
             ('ombro_f', 'cotovelo_f'), ('cotovelo_f', 'mao_f'), ('ombro_t', 'cotovelo_t'), ('cotovelo_t', 'mao_t'),
             ('cabo_ponta', 'cabeca_marreta')]
    sk = []
    for a, b in ossos:
        sk.append(f'<path d="M{J[a][0]:.2f},{J[a][1]:.2f} L{J[b][0]:.2f},{J[b][1]:.2f}" stroke="#1d1d2b" stroke-width="0.9" '
                  f'stroke-linecap="round" opacity="0.85"/>')
    for k in ('lombar', 'pescoco', 'ombro_f', 'ombro_t', 'quadril', 'quadril_f', 'quadril_t', 'joelho_f', 'joelho_t',
              'tornoz_f', 'tornoz_t', 'cotovelo_f', 'cotovelo_t', 'mao_f', 'mao_t', 'cabo_ponta'):
        sk.append(cruz(J[k][0], J[k][1], r=1.6, w=0.45))
    vb = (-42, -88, 110, 92)
    im_a = render(f'<g opacity="0.55">{corpo}</g>' + ''.join(sk), vb, 4.2)
    folha.alpha_composite(im_a, (x0, y0 + 30))
    PR.rotulo(d, (x0 + 4, y0), titulo, 18)
    return J


def juntas(folha, x0, y0):
    """Cotovelo e joelho dobrando: as tampas (círculos de junta) cobrem a emenda em qualquer ângulo."""
    d = ImageDraw.Draw(folha)
    PR.rotulo(d, (x0, y0), 'JUNTAS DOBRANDO (sem fresta)', 18)
    c = C
    esc = 4.0
    for i, dobra in enumerate((10, 60, 110, 150)):
        a0 = -20.0
        cot = (math.cos(math.radians(a0)) * c['braco'], math.sin(math.radians(a0)) * c['braco'])
        a1 = a0 + dobra
        mao = (cot[0] + math.cos(math.radians(a1)) * c['antebraco'], cot[1] + math.sin(math.radians(a1)) * c['antebraco'])
        svg = (D.g(D.A_braco(COR, c['braco']), (0, 0), a0) + D.g(D.A_antebraco(COR, c['antebraco']), cot, a1)
               + D.g(D.A_mao(COR), mao, a1) + cruz(0, 0, 1.6, w=0.45) + cruz(*cot, 1.6, w=0.45))
        im = render(svg, (-8, -16, 30, 32), esc)
        folha.alpha_composite(im, (x0 + i * 118, y0 + 28))
        PR.rotulo(d, (x0 + i * 118 + 14, y0 + 160), f'cotovelo {dobra}°', 13, CINZA, False)
    for i, dobra in enumerate((5, 40, 75, 110)):
        a0 = 90.0 - 20.0
        jo = (math.cos(math.radians(a0)) * c['coxa'], math.sin(math.radians(a0)) * c['coxa'])
        a1 = a0 + dobra * -1 + 0.0
        a1 = a0 + dobra
        # perna: canela dobra para trás (joelho para a frente)
        a1 = a0 + dobra
        to = (jo[0] + math.cos(math.radians(a1)) * c['canela'], jo[1] + math.sin(math.radians(a1)) * c['canela'])
        svg = (D.g(D.A_coxa(COR, c['coxa']), (0, 0), a0) + D.g(D.A_canela(COR, c['canela']), jo, a1)
               + D.g(D.A_pe(COR), (to[0], to[1] + c['tornozelo']), 0) + cruz(0, 0, 1.6, w=0.45) + cruz(*jo, 1.6, w=0.45))
        im = render(svg, (-14, -6, 30, 32), esc)
        folha.alpha_composite(im, (x0 + i * 118, y0 + 200))
        PR.rotulo(d, (x0 + i * 118 + 14, y0 + 332), f'joelho {dobra}°', 13, CINZA, False)


def mapa_rig(folha, x0, y0):
    d = ImageDraw.Draw(folha)
    rc = json.load(open(os.path.join(D.RAIZ, 'data/rigs/marretao_rc05.json')))
    PR.rotulo(d, (x0, y0), 'MAPA PARA O RIG REAL (rig_novo.gd + JSON)', 18)
    f = rc['ferramenta']
    linhas = [
        ('parâmetro', 'RC05 hoje', 'DV01-A'),
        ('coxa / canela', f'{rc["coxa"]} / {rc["canela"]}', f'{C["coxa"]:.0f} / {C["canela"]:.0f}'),
        ('tronco', f'{rc["tronco"]}', f'{C["tronco_h"]:.0f}'),
        ('cabeça (L×A)', f'{rc["cabeca"][0]}×{rc["cabeca"][1]}', '31×25 (+capacete)'),
        ('braço / antebraço', f'{rc["braco"]} / {rc["antebraco"]}', f'{C["braco"]:.1f} / {C["antebraco"]:.0f}'),
        ('ombro F / T', '(3,−17) (−5,−18)', '(3,−14) (−3.5,−15)'),
        ('ferramenta comp', f'{f["comp"]}', f'{C["cabo"]:.0f}'),
        ('pegas', f'{f["pega1"]} e {f["pega2"]}', f'{C["pegas"][1]:.0f} e {C["pegas"][0]:.0f}'),
        ('cabeça da marreta', f'{f["cabeca"][0]}×{f["cabeca"][1]}', '16×24'),
        ('alcance da face (pesado)', f'alvo a {rc["alvo_dist"]}', '≈ 72 (IK ajusta)'),
        ('hitbox / controller', '48×72 · atual', 'sem mudança'),
    ]
    for k, (a, b, cc) in enumerate(linhas):
        yy = y0 + 32 + k * 25
        bold = k == 0
        PR.rotulo(d, (x0, yy), a, 15, TINTA, bold)
        PR.rotulo(d, (x0 + 245, yy), b, 15, CINZA if not bold else TINTA, bold)
        PR.rotulo(d, (x0 + 420, yy), cc, 15, TINTA, True)


def main():
    W, H = 1920, 1080
    f = Image.new('RGBA', (W, H), BG)
    d = ImageDraw.Draw(f)
    PR.rotulo(d, (30, 18), 'DV01 · Prova de recorte e articulação — A · Operário de brinquedo', 32)
    PR.rotulo(d, (30, 62), 'cada peça é desenhada UMA vez (giz preso na peça, não ferve) e só gira/move no pivô (+ vermelho) · '
              'pontos verdes = onde a peça-filha encaixa · mesma hierarquia do rig_novo.gd', 17, CINZA, False)
    PR.painel(f, (20, 96, 730, 1066))
    PR.rotulo(d, (36, 104), 'PEÇAS EXPLODIDAS (5×)', 20)
    explodidas(f, 36, 134)
    PR.painel(f, (745, 96, 1235, 560))
    J = montado(f, 760, 106, D.pose_de(C, 'guarda'), 'MONTADO: esqueleto + pivôs (guarda)')
    PR.painel(f, (1250, 96, 1900, 560))
    PR.rotulo(d, (1266, 106), 'ORDEM DE DESENHO (fundo → frente)', 18)
    for k, t in enumerate(ORDEM):
        PR.rotulo(d, (1266, 140 + k * 27), f'{k + 1:2d}. {t}', 16, TINTA, False)
    notas = ['membros de trás = cor do jogador 28% mais escura (profundidade)',
             'marreta passa para trás do corpo (item 3½) quando a pose pede',
             'a cabeça fica ACIMA do tronco e ABAIXO da marreta e do braço da frente:',
             '  mão acima do ombro cobre o rosto → golpes com as mãos na cintura',
             'giroflex = "antena" do rig (já balança com a aceleração)']
    for k, t in enumerate(notas):
        PR.rotulo(d, (1266, 418 + k * 25), t, 14, CINZA, False)
    PR.painel(f, (745, 575, 1225, 1066))
    juntas(f, 760, 585)
    PR.painel(f, (1240, 575, 1900, 1066))
    mapa_rig(f, 1256, 585)
    PR.rotulo(d, (1256, 892), 'Caminho (só depois da aprovação; sem mexer em motor/hitbox):', 16)
    passos = ['1. exportar as peças de A nas telas da pele oficial', '   (cabeça 512 c/ pescoço, tronco 512, mão, bota, marreta) × 4 cores',
              '2. data/rigs/marretao_dv01a.json = cópia da RC05 com a tabela', '3. mesmo roteiro desta demo no laboratório do rig + --so=rig',
              '4. pedir autorização: mão por modelo (hoje robo/mao é única)']
    for k, t in enumerate(passos):
        PR.rotulo(d, (1256, 918 + k * 26), t, 14, TINTA, False)
    out = os.path.join(D.OUT, 'prova_rig_A.png')
    f.convert('RGB').save(out)
    print('ok', out, 'avisos guarda:', J['avisos'])


if __name__ == '__main__':
    main()
