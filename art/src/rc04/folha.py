#!/usr/bin/env python3
"""RC04 — folhas de quadros da trilha da marretada pesada (réplica Python do rig; mesmo boneco do jogo).

  python3 art/src/rc04/folha.py [saida_dir]
Gera: rc04_quadros.png (N-1 … N+24 + continuação de acerto e de erro), rc04_trajetoria.png (sobreposição com o
espaçamento da cabeça da marreta) e rc04_silhuetas.png (armada × contato só pela sombra). Avisos (mão fora da pega,
perna curta, marreta dentro do chão) saem no terminal.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import trilha as T  # noqa: E402
import boneco_rig as BR  # noqa: E402
from PIL import ImageDraw, ImageFont  # noqa: E402

FONTE = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'


def fonte(t):
    try:
        return ImageFont.truetype(FONTE, t)
    except OSError:
        return ImageFont.load_default()


def sequencia(dist=62.0, erro=False, carga=0.0):
    """[(rótulo, J, congelado?)] quadro a quadro, no relógio do motor (toque), com o IK de contato."""
    tr = T.trilha()
    cx = T.alvo_caixa(dist)
    G = T.pose_P('armada')
    Pg = T.para_P({'bacia': [0, -41], 'tronco': 0, 'cab': 0, 'marreta': [-36, -81, -145]})
    out = []
    for q in range(-1, 21):
        P = Pg if q < 0 else T.P_quadro('preparo', q, P_guarda=Pg)
        out.append(('N%+d' % q if q else 'N', P, T.pes_quadro('preparo', max(q, 0))))
    fr = tr['ik_contato']['fracao']
    ik = T.ik_contato(T.pose_P(tr['contato']), cx)   # (giro, deslocamento do corpo) — mesma conta do rig
    for k, nome in enumerate(tr['chicote']):
        P = T.aplica_ik(T.pose_P(nome), ik, fr[k + 1] if not erro else 0.0)
        out.append(('N+%d' % (21 + k), P, T.pes_quadro('chicote', 0)))
    P = T.pose_P(tr['contato_erro']) if erro else T.aplica_ik(T.pose_P(tr['contato']), ik)
    out.append(('N+24 ' + ('ERRO' if erro else 'CONTATO'), P, T.pes_quadro('chicote', 0)))
    lista = tr['erro'] if erro else tr['acerto']
    for j in range(1, lista[-1][0] + 1):
        P = T.P_quadro('erro' if erro else 'acerto', j, P_guarda=Pg)
        if not erro and j <= lista[2][0]:   # solta a correção do contato até o "assenta" (igual ao rig)
            e = 1 - j / lista[2][0]
            P = T.aplica_ik(P, ik, e * e * (3 - 2 * e))
        out.append(('+%d' % j, P, T.pes_quadro('erro' if erro else 'acerto', j)))
    res = []
    for item in out:
        rot, P, pes = item[0], item[1], item[2]
        J = T.monta(P, pes)
        if J['avisos']:
            print('%-14s %s' % (rot, '; '.join(J['avisos'])))
        base = max(z.imag for z in BR._cantos(J['ferr_fim'], J['ferr_dir']))
        if base > 0.5:
            print('%-14s marreta %.1f px dentro do chão' % (rot, base))
        res.append((rot, J))
    return res, cx


def desenha_alvo(pc, cx, cor=(0xc8, 0xa0, 0x6a, 255)):
    x0, y0, x1, y1 = cx
    pc.poligono([complex(x0, y0), complex(x1, y0), complex(x1, y1), complex(x0, y1)], cor)


def quadros(saida, dist=62.0, erro=False, nome='rc04_quadros.png', k=1.6, por_linha=12):
    seq, cx = sequencia(dist, erro)
    W, H = 230, 270
    lin = (len(seq) + por_linha - 1) // por_linha
    tela = BR.Tela(W * por_linha, H * lin + 40)
    dr = ImageDraw.Draw(tela.im)
    f = fonte(15 * tela.ss)
    ant = None
    for i, (rot, J) in enumerate(seq):
        ox, oy = (i % por_linha) * W + 75, (i // por_linha) * H + H - 14 + 40
        pc = BR.Pincel(tela, ox, oy, k)
        pc.linha([complex(-30, 0), complex(90, 0)], (0x9a, 0xa4, 0xb4, 255), 1.5)
        desenha_alvo(pc, cx)
        if ant is not None:   # fantasma do quadro anterior (só a marreta e a linha do corpo)
            pc2 = BR.Pincel(tela, ox, oy, k, cor_unica=(0x2f, 0x9c, 0xd8, 70))
            pc2.ferramenta(ant)
        pc.robo(J)
        pc.circulo(J['face'], 2.2, (0xd4, 0x20, 0x35, 255), px=False)
        x, y = (i % por_linha) * W * tela.ss + 8 * tela.ss, ((i // por_linha) * H + 44) * tela.ss
        dr.text((x, y), rot, fill=(0x20, 0x24, 0x2c, 255), font=f)
        ant = J
    tela.final().save(os.path.join(saida, nome))


def trajetoria(saida, dist=62.0, nome='rc04_trajetoria.png'):
    seq, cx = sequencia(dist, False)
    seq_e, _ = sequencia(dist, True)
    tela = BR.Tela(1500, 760)
    dr = ImageDraw.Draw(tela.im)
    f = fonte(16 * tela.ss)
    for lado, (s, tit) in enumerate(((seq, 'ACERTO'), (seq_e, 'ERRO'))):
        ox, oy, k = 330 + lado * 740, 690, 3.6
        pc = BR.Pincel(tela, ox, oy, k)
        pc.linha([complex(-90, 0), complex(110, 0)], (0x9a, 0xa4, 0xb4, 255), 2)
        if lado == 0:
            desenha_alvo(pc, cx)
        chaves = {'N+3', 'N+11', 'N+20', 'N+21', 'N+22', 'N+23'}
        for rot, J in s:
            if rot in chaves or rot.startswith('N+24'):
                pc2 = BR.Pincel(tela, ox, oy, k, cor_unica=(0x8d, 0x97, 0xa8, 60 if not rot.startswith('N+24') else 140))
                pc2.robo(J)
        pts = [J['ferr_fim'] for rot, J in s]
        pc.linha(pts, (0xd4, 0x20, 0x35, 200), 1.5)
        for i, (rot, J) in enumerate(s):
            c = (0xd4, 0x20, 0x35, 255) if rot.startswith('N') else (0x2f, 0x9c, 0xd8, 255)
            pc.circulo(J['ferr_fim'], 3.2 if rot.startswith('N+2') else 2.2, c, px=True)
        dr.text(((ox - 300) * tela.ss, 20 * tela.ss), tit + ' · cabeça da marreta quadro a quadro (vermelho = até o contato)',
                fill=(0x20, 0x24, 0x2c, 255), font=f)
        # espaçamento (px por quadro) das últimas batidas
        vel = []
        for (r0, J0), (r1, J1) in zip(s, s[1:]):
            if r1 in ('N+18', 'N+19', 'N+20', 'N+21', 'N+22', 'N+23') or r1.startswith('N+24'):
                vel.append('%s %.0f' % (r1.split()[0], abs(J1['ferr_fim'] - J0['ferr_fim'])))
        dr.text(((ox - 300) * tela.ss, 48 * tela.ss), 'px/quadro: ' + ' · '.join(vel), fill=(0x7a, 0x4a, 0x00, 255), font=f)
    tela.final().save(os.path.join(saida, nome))


def silhuetas(saida, dist=62.0, nome='rc04_silhuetas.png'):
    seq, cx = sequencia(dist, False)
    d = dict(seq)
    tela = BR.Tela(900, 420)
    for i, rot in enumerate(('N', 'N+20', 'N+22', 'N+24 CONTATO')):
        pc = BR.Pincel(tela, 120 + i * 210, 390, 2.6, cor_unica=(0x20, 0x24, 0x2c, 255))
        pc.robo(d[rot])
    tela.final().save(os.path.join(saida, nome))


def zoom(saida, rotulos, dist=62.0, erro=False, nome='rc04_zoom.png', k=3.4):
    seq, cx = sequencia(dist, erro)
    d = dict(seq)
    W, H = 380, 560
    tela = BR.Tela(W * len(rotulos), H)
    dr = ImageDraw.Draw(tela.im)
    f = fonte(20 * tela.ss)
    for i, rot in enumerate(rotulos):
        pc = BR.Pincel(tela, i * W + 120, H - 30, k)
        pc.linha([complex(-34, 0), complex(80, 0)], (0x9a, 0xa4, 0xb4, 255), 2)
        if not erro:
            desenha_alvo(pc, cx)
        pc.robo(d[rot], juntas=False)
        pc.circulo(d[rot]['face'], 3, (0xd4, 0x20, 0x35, 255), px=True)
        dr.text(((i * W + 10) * tela.ss, 10 * tela.ss), rot, fill=(0x20, 0x24, 0x2c, 255), font=f)
    tela.final().save(os.path.join(saida, nome))


if __name__ == '__main__':
    saida = sys.argv[1] if len(sys.argv) > 1 else os.path.join(T.RAIZ, 'art/out/rc04')
    os.makedirs(saida, exist_ok=True)
    quadros(saida)
    quadros(saida, erro=True, nome='rc04_quadros_erro.png')
    trajetoria(saida)
    silhuetas(saida)
    zoom(saida, ['N', 'N+3', 'N+11', 'N+20', 'N+21', 'N+22', 'N+23', 'N+24 CONTATO'])
    zoom(saida, ['+2', '+4', '+8', '+12'], nome='rc04_zoom_acerto.png')
    zoom(saida, ['N+24 ERRO', '+2', '+10', '+20', '+28'], erro=True, nome='rc04_zoom_erro.png')
    print('ok', saida)
