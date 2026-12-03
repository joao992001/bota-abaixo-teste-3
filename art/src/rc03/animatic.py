#!/usr/bin/env python3
"""RC03c — ANIMATIC das poses-chave (teste de poses em movimento, antes de levar ao rig).

Interpola as chaves de poses_marretao.py com as curvas e os tempos do jogo; o mesmo boneco do rig. Mostra o rastro da
cabeça da marreta nos quadros do chicote, a estrela na face que bate e o alvo voando só depois do hitstop.
Uso: python3 art/src/rc03/animatic.py PASTA  → PASTA/q_%04d.png (60/s); depois ffmpeg.
"""
import math
import os
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(__file__))
from boneco_rig import Pincel, Tela, monta  # noqa: E402
import poses_marretao as PM  # noqa: E402
import prancha_direcao as PD  # noqa: E402

W, H = 1280, 720
K = 3.4


def _canon(p):
    return PD._canon(p)


def interp(linha, q):
    """linha = [(q, pose, (curva_marreta, curva_corpo))]; troca de lado (esp) acontece num quadro só."""
    for i in range(1, len(linha)):
        qa, pa, _ = linha[i - 1]
        qb, pb, cv = linha[i]
        if q <= qb:
            a, b = _canon(pa), _canon(pb)
            u = (q - qa) / max(qb - qa, 1)
            if a.get('esp', False) != b.get('esp', False):
                return a if u < 0.5 else b
            out = {}
            for k in set(a) | set(b):
                va, vb = a.get(k, b.get(k)), b.get(k, a.get(k))
                e = PD.ease(cv[0] if k in PD.FERR_K else cv[1], u)
                if isinstance(va, (bool, str)):
                    out[k] = va if u < 0.5 else vb
                elif isinstance(va, tuple):
                    out[k] = tuple(x + (y - x) * e for x, y in zip(va, vb))
                else:
                    out[k] = va + (vb - va) * e
            return out
    return _canon(linha[-1][1])


def troca_pernas(p):
    """Mesmo passo com a outra perna (ciclo de corrida)."""
    p = dict(p)
    p['pe_t'], p['pe_f'] = p['pe_f'], p['pe_t']
    p['giro'] = -p.get('giro', 0.0)
    return p


def _pose(lista, nome):
    return dict(next(x[3] for x in lista if x[0] == nome))


def linha_pesado():
    ks = PM.PESADO
    hi, hq = PD.HITSTOP['pesado']
    out = [(0, ks[0][3], ('linear', 'linear'))]
    for i in range(1, len(ks)):
        q = ks[i][1]
        if i - 1 == hi:   # congela o contato
            out.append((ks[hi][1] + hq, ks[hi][3], ('linear', 'linear')))
        out.append((q, ks[i][3], PD.CURVAS['pesado'][i]))
    return out


def linha_rapido(q0=0):
    ks = PM.RAPIDO
    hi, hq = PD.HITSTOP['rapido']
    out = [(q0, ks[0][3], ('linear', 'linear'))]
    for i in range(1, len(ks)):
        if i - 1 == hi:
            out.append((q0 + ks[hi][1] + hq, ks[hi][3], ('linear', 'linear')))
        out.append((q0 + ks[i][1], ks[i][3], PD.CURVAS['rapido'][i]))
    return out


def linha_corrida():
    L = PM.LOCO
    g = PM.PESADO[0][3]
    ct, bx, ps, im = (_pose(L, n) for n in ('CONTATO', 'BAIXA', 'PASSAGEM', 'IMPULSO'))
    out = [(0, g, ('linear', 'linear')), (8, g, ('linear', 'linear')), (10, _pose(L, 'ARRANCA'), ('solta', 'solta'))]
    q = 16
    seq = [(0, ct), (2, bx), (3, ps), (5, im)]
    for passo in range(6):
        for dq, p in seq:
            out.append((q + dq, p if passo % 2 == 0 else troca_pernas(p), ('lento', 'lento')))
        q += 6
    out[-1] = (out[-1][0], out[-1][1], ('lento', 'lento'))
    out += [(q, _pose(L, 'PLANTA'), ('solta', 'solta')), (q + 4, _pose(L, 'TRANCO'), ('solta', 'solta')),
            (q + 11, _pose(L, 'ASSENTA'), ('lento', 'lento')), (q + 22, g, ('lento', 'lento')), (q + 34, g, ('linear', 'linear'))]
    return out


def linha_virada():
    L = PM.LOCO
    ct, bx, ps, im = (_pose(L, n) for n in ('CONTATO', 'BAIXA', 'PASSAGEM', 'IMPULSO'))
    out, q = [], 0
    for passo in range(2):
        for dq, p in ((0, ct), (2, bx), (3, ps), (5, im)):
            out.append((q + dq, p if passo % 2 == 0 else troca_pernas(p), ('lento', 'lento')))
        q += 6
    out += [(q, _pose(L, 'OLHA'), ('solta', 'solta')), (q + 2, _pose(L, 'VIRA'), ('linear', 'linear')),
            (q + 6, _pose(L, 'EMPURRA'), ('lento', 'solta'))]
    q += 12
    for passo in range(3):
        for dq, p in ((0, ct), (2, bx), (3, ps), (5, im)):
            pp = dict(p if passo % 2 == 0 else troca_pernas(p))
            pp['esp'] = True
            out.append((q + dq, pp, ('lento', 'lento')))
        q += 6
    return out


def velocidade(nome, q, linha):
    """px/quadro do chão (o robô fica no lugar; o chão corre) — perfil do jogo: arranque 6 q, parada 7 q, virada 11 q."""
    if nome == 'corrida':
        q_fim = [x[0] for x in linha if x[1] is _pose(PM.LOCO, 'PLANTA') or False]
        q_pl = linha[-5][0]
        if q < 10:
            return 0.0
        if q < 16:
            return 9.6 * (q - 10) / 6
        if q < q_pl:
            return 9.6
        return max(0.0, 9.6 * (1 - (q - q_pl) / 7))
    if nome == 'virada':
        q_ol = 12
        if q < q_ol:
            return 9.6
        return 9.6 - 19.2 * min(1.0, (q - q_ol) / 11)
    return 0.0


def quadro_img(pose, titulo, q, rotulo, alvo=None, rastro=(), estrela=None, chao_off=0.0):
    t = Tela(W, H, PD.FUNDO, ss=2)
    pc = Pincel(t, W * 0.42, H - 110, K, espelho=pose.get('esp', False))
    base = Pincel(t, W * 0.42, H - 110, K)
    base.linha([complex(-200, 0), complex(200, 0)], (0x9a, 0x7a, 0x55, 255), 3)
    for x in range(-220, 240, 32):   # marcas do chão (correm com a velocidade)
        xx = ((x - chao_off) % 448) - 220
        base.linha([complex(xx, 4), complex(xx - 6, 14)], (0xb8, 0xa0, 0x80, 255), 2)
    if alvo is not None:
        dx, ang = alvo
        x0, w, h = PM.ALVO
        cx = x0 + dx
        import cmath
        rot = cmath.exp(1j * math.radians(ang))
        pe = complex(cx, 0)
        def R(z):
            return pe + (z - pe) * rot
        base.poligono([complex(cx - 22, -6), complex(cx + 22, -6), complex(cx + 22, 0), complex(cx - 22, 0)], (0x4a, 0x50, 0x5c, 255))
        base.poligono([R(complex(cx - 3, -22)), R(complex(cx + 3, -22)), R(complex(cx + 3, -6)), R(complex(cx - 3, -6))], (0x7d, 0x85, 0x91, 255))
        base.poligono([R(complex(cx - w / 2, -h)), R(complex(cx + w / 2, -h)), R(complex(cx + w / 2, -22)), R(complex(cx - w / 2, -22))], (0xc8, 0xa0, 0x6a, 255))
        base.poligono([R(complex(cx - w / 2, -50)), R(complex(cx + w / 2, -50)), R(complex(cx + w / 2, -46)), R(complex(cx - w / 2, -46))], (0xb8, 0x3a, 0x34, 255))
    J = monta(pose)
    for j, Jr in enumerate(rastro):   # rastro: só a CABEÇA da marreta nos quadros anteriores, cada vez mais fraca
        a = int(90 * (j + 1) / (len(rastro) + 1))
        pc.cabeca_ferramenta(Jr, (0xb4, 0xba, 0xc4, a))
    pc.robo(J)
    im = t.final().convert('RGB')
    dr = ImageDraw.Draw(im, 'RGBA')
    if estrela is not None:
        z = estrela
        x = pc.ox + (-z.real if pc.esp else z.real) * pc.k
        PD.estrela(dr, (x, pc.oy + z.imag * pc.k), 46)
    dr.text((30, 22), titulo, font=PD.fonte(30, True), fill=PD.TINTA)
    dr.text((30, 62), 'q%d  %s' % (q, rotulo), font=PD.fonte(22), fill=PD.VERM)
    dr.text((30, H - 40), 'RC03c · direção de animação · animatic de poses-chave (o mesmo boneco do rig)', font=PD.fonte(16),
            fill=(0x6a, 0x70, 0x7c))
    return im, J


def rotulo_de(linha_nomes, q):
    r = ''
    for qq, nome in linha_nomes:
        if q >= qq:
            r = nome
    return r


def gera(pasta):
    os.makedirs(pasta, exist_ok=True)
    n = 0

    def salva(im):
        nonlocal n
        im.save(os.path.join(pasta, 'q_%04d.png' % n))
        n += 1

    # 1) PESADO — 3 vezes a mesma (olhe a armada, o arrasto, o contato congelado, o alvo voando depois)
    lp = linha_pesado()
    nomes = []
    hi, hq = PD.HITSTOP['pesado']
    for i, (nome, q, tipo, pose) in enumerate(PM.PESADO):
        nomes.append((q, nome))
    q_ct = PM.PESADO[hi][1]
    fim = lp[-1][0]
    for rep in range(2):
        hist = []
        for q in range(0, fim + 12):
            pose = interp(lp, min(q, fim))
            dx, ang = 0.0, 0.0
            if q >= q_ct + hq:   # o alvo voa DEPOIS do hitstop e volta devagar
                u = q - q_ct - hq
                dx = 95 * (1 - math.exp(-u / 2.2)) * math.exp(-u / 70)
                ang = 22 * math.exp(-u / 10) * math.cos(u / 5)
            est = None
            J = monta(pose)
            if q_ct <= q < q_ct + hq:
                est = PD.face_que_bate(J)
            rast = hist[-2:] if q_ct - 3 <= q <= q_ct else ()
            im, J = quadro_img(pose, 'MARRETADA PESADA', q, rotulo_de(nomes, q) + ('  · HITSTOP' if est is not None else ''),
                               alvo=(dx, ang), rastro=rast, estrela=est)
            hist.append(J)
            salva(im)
    # 2) RÁPIDO — três seguidos (cancelável a partir do rebote)
    nomes_r = [(q, nome) for (nome, q, t_, p) in PM.RAPIDO]
    hi_r, hq_r = PD.HITSTOP['rapido']
    for rep in range(3):
        lr = linha_rapido()
        fim_r = lr[-1][0] - 5 if rep < 2 else lr[-1][0] + 10
        hist = []
        for q in range(0, fim_r):
            pose = interp(lr, min(q, lr[-1][0]))
            J = monta(pose)
            q_c = PM.RAPIDO[hi_r][1]
            est = PD.face_que_bate(J) if q_c <= q < q_c + hq_r else None
            dx = 0.0
            if q >= q_c + hq_r:
                u = q - q_c - hq_r
                dx = 26 * (1 - math.exp(-u / 3)) * math.exp(-u / 12)
            rast = hist[-2:] if q_c - 2 <= q <= q_c else ()
            im, J = quadro_img(pose, 'GOLPE RÁPIDO (3 seguidos)', q, rotulo_de(nomes_r, q), alvo=(dx, 0.0), rastro=rast,
                               estrela=est)
            hist.append(J)
            salva(im)
    # 3) CORRIDA → FREADA
    lc = linha_corrida()
    off = 0.0
    nomes_c = [(0, 'GUARDA'), (8, 'ARRANCA'), (16, 'CORRIDA')]
    q_pl = lc[-5][0]
    nomes_c += [(q_pl, 'PLANTA (freada)'), (q_pl + 4, 'TRANCO'), (q_pl + 11, 'ASSENTA'), (q_pl + 22, 'GUARDA')]
    for q in range(0, lc[-1][0] + 1):
        off += velocidade('corrida', q, lc)
        im, _ = quadro_img(interp(lc, q), 'CORRIDA → FREADA', q, rotulo_de(nomes_c, q), chao_off=off)
        salva(im)
    # 4) VIRADA
    lv = linha_virada()
    off = 0.0
    nomes_v = [(0, 'CORRIDA →'), (12, 'OLHA (cabeça primeiro)'), (14, 'VIRA (1 quadro)'), (18, 'EMPURRA'), (24, '← CORRIDA')]
    for q in range(0, lv[-1][0] + 1):
        off += velocidade('virada', q, lv)
        im, _ = quadro_img(interp(lv, q), 'VIRADA', q, rotulo_de(nomes_v, q), chao_off=off)
        salva(im)
    print(pasta, n, 'quadros')


if __name__ == '__main__':
    gera(sys.argv[1])
