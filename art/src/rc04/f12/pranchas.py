#!/usr/bin/env python3
"""RC04 F1.2 — pranchas do estudo de poses-chave (rig real do Marretão em réplica; ver estudo.py).

  python3 art/src/rc04/f12/pranchas.py [saida]        (padrão: art/out/rc04/f12/)

Artísticas (sem setas, legendas ou números além do índice do momento): p01_peso.png, p02_transferencia.png,
p03_sintese.png, comparativa_C2_P01_P02_P03.png, recortes_antecipacao_impacto.png.
Legibilidade: silhuetas.png (sombra chapada, tamanho de estudo e tamanho REAL do jogo 1:1).
Técnicas: tecnica_<C2|P01|P02|P03>.png (juntas, apoio, centro de massa, linha de ação, trajetória da cabeça da marreta).
Conferência: imprime, por pose, alcance dos braços, margem de equilíbrio e contato; falha se uma pose não for limpa.
"""
import cmath
import math
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import estudo as E  # noqa: E402
import poses_f12 as PF  # noqa: E402
from PIL import ImageDraw  # noqa: E402

BR = E.BR
ORDEM = ['C2', 'P01', 'P02', 'P03']
ARQ = {'P01': 'p01_peso.png', 'P02': 'p02_transferencia.png', 'P03': 'p03_sintese.png'}
SOMBRA = (0x1d, 0x22, 0x30, 255)
SOMBRA_ALVO = (0xc9, 0xce, 0xd6, 255)
ESQ = {'linha': (0xd9, 0x3d, 0x5a, 255), 'traj': (0x25, 0x7d, 0xe0, 255), 'cm_ok': (0x00, 0x9e, 0x73, 255),
       'cm_mal': (0xe0, 0x4a, 0x2c, 255), 'apoio': (0x00, 0x9e, 0x73, 255)}


def sequencias():
    """{nome: [(rótulo, J, pose_limpa)]} — as propostas resolvidas (sem correção escondida) e a C2 (base)."""
    out = {'C2': [(r, J, None) for r, J in E.poses_c2()]}
    problemas = []
    for nome, lista in PF.PROPOSTAS.items():
        seq = []
        for i, p in enumerate(lista):
            q, rel = E.resolve(p)
            q, rel2 = E.resolve(q)
            J = E.junta(q)
            problemas += E.confere('%s %d' % (nome, i + 1), J, impacto=(i == 7))
            if rel + rel2:
                print('  %s %d resolvido: %s' % (nome, i + 1, '; '.join(rel + rel2)))
            seq.append(('%d' % (i + 1), J, q))
        out[nome] = seq
    if problemas:
        print('\n'.join('!! ' + p for p in problemas))
        raise SystemExit('pose não reproduzível pelo rig')
    return out


# ---------------------------------------------------------------- utilidades de desenho
def _texto(tela, x, y, s, t=14, cor=E.TINTA, negrito=False, ancora='la'):
    ImageDraw.Draw(tela.im).text((x * tela.ss, y * tela.ss), s, fill=cor, font=E.fonte(int(t * tela.ss), negrito),
                                 anchor=ancora)


def _indice(tela, x, y, i):
    _texto(tela, x, y, str(i), 13, cor=(0xa3, 0xaa, 0xb6))


def grade(seqs, nomes, k, cel_w, cel_h, saida, silhueta=False, rotulos=True, titulo=None, topo=0, esq=0,
          tela=None, y0=0):
    """Grade linhas × 10 momentos com o mesmo enquadramento (raiz da pose no mesmo ponto de cada célula)."""
    W, H = int(cel_w * k), int(cel_h * k)
    if tela is None:
        tela = BR.Tela(esq + W * 10, topo + H * len(nomes), fundo=E.FUNDO)
    for r, nome in enumerate(nomes):
        for i, (_, J, _) in enumerate(seqs[nome]):
            ox = esq + i * W + 70 * k
            oy = y0 + topo + (r + 1) * H - 14 * k
            E.celula(tela, ox, oy, k, J, silhueta=SOMBRA if silhueta else None,
                     cor_alvo=SOMBRA_ALVO if silhueta else None)
            if rotulos and r == 0:
                _indice(tela, esq + i * W + W / 2, y0 + topo - 18, i + 1)
        if esq:
            _texto(tela, 10, y0 + topo + r * H + H / 2, nome, 18, negrito=True, ancora='lm')
    if titulo:
        _texto(tela, 14, y0 + 12, titulo, 18, negrito=True)
    if saida:
        tela.final().save(saida)
    return tela


def artistica(seqs, nome, saida):
    """Prancha de UMA proposta: 2 linhas × 5, grande, sem anotações (só o índice discreto do momento)."""
    k = 2.7
    W, H = int(150 * k), int(175 * k)
    tela = BR.Tela(W * 5, H * 2 + 40, fundo=E.FUNDO)
    _texto(tela, 16, 10, '%s — %s' % (nome, PF.NOMES.get(nome, 'base aprovada (F1.1)')), 20, negrito=True)
    for i, (_, J, _) in enumerate(seqs[nome]):
        c, r = i % 5, i // 5
        E.celula(tela, c * W + 62 * k, 40 + (r + 1) * H - 12 * k, k, J)
        _texto(tela, c * W + 10, 40 + r * H + 6, '%d %s' % (i + 1, E.MOMENTOS[i]), 13, cor=(0xa3, 0xaa, 0xb6))
    tela.final().save(saida)


def recortes(seqs, saida):
    """Antecipação máxima (4) e impacto (8) ampliados, C2 e as três propostas, mesmo enquadramento."""
    k = 4.4
    W, H = int(150 * k), int(175 * k)
    tela = BR.Tela(70 + W * 4, 40 + H * 2, fundo=E.FUNDO)
    for c, nome in enumerate(ORDEM):
        _texto(tela, 70 + c * W + W / 2, 12, nome, 20, negrito=True, ancora='ma')
        for r, i in enumerate((3, 7)):
            E.celula(tela, 70 + c * W + 62 * k, 40 + (r + 1) * H - 12 * k, k, seqs[nome][i][1])
    for r, i in enumerate((3, 7)):
        _texto(tela, 30, 40 + r * H + H / 2, str(i + 1), 20, cor=(0xa3, 0xaa, 0xb6), ancora='mm')
    tela.final().save(saida)


def silhuetas(seqs, saida):
    """Sombra chapada (sem cor, sem efeito): tamanho de estudo em cima, tamanho REAL do jogo (1:1) embaixo."""
    k1, cw, ch = 1.45, 160, 165
    W1, H1 = int(cw * k1), int(ch * k1)
    k2 = 1.0
    W2, H2 = int(cw * k2), int(ch * k2)
    esq = 70
    alt = 50 + H1 * 4 + 70 + H2 * 4 + 20
    tela = BR.Tela(esq + W1 * 10, alt, fundo=(0xf7, 0xf8, 0xfa))
    _texto(tela, 14, 10, 'Silhuetas', 18, negrito=True)
    grade(seqs, ORDEM, k1, cw, ch, None, silhueta=True, topo=50, esq=esq, tela=tela)
    y2 = 50 + H1 * 4 + 40
    _texto(tela, 14, y2, 'Tamanho real no jogo (1 px = 1 px da tela 1920×1080)', 15, negrito=True)
    for r, nome in enumerate(ORDEM):
        for i, (_, J, _) in enumerate(seqs[nome]):
            ox = esq + i * W2 + 70 * k2
            oy = y2 + 30 + (r + 1) * H2 - 14 * k2
            E.celula(tela, ox, oy, k2, J, silhueta=SOMBRA, cor_alvo=SOMBRA_ALVO)
        _texto(tela, 10, y2 + 30 + r * H2 + H2 / 2, nome, 15, negrito=True, ancora='lm')
    tela.final().save(saida)


# ---------------------------------------------------------------- prancha técnica
def _catmull(pts, n=10):
    if len(pts) < 3:
        return pts
    p = [pts[0]] + pts + [pts[-1]]
    out = []
    for i in range(1, len(p) - 2):
        p0, p1, p2, p3 = p[i - 1], p[i], p[i + 1], p[i + 2]
        for j in range(n):
            t = j / n
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t
                              + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    out.append(pts[-1])
    return out


def _chaikin(pts, it=4):
    """Curva suave DENTRO do polígono de controle (sem laços nem ultrapassagens, ao contrário do Catmull-Rom)."""
    for _ in range(it):
        q = [pts[0]]
        for a, b in zip(pts, pts[1:]):
            q += [a * 0.75 + b * 0.25, a * 0.25 + b * 0.75]
        pts = q + [pts[-1]]
    return pts


def linha_de_acao(J):
    """Do pé mais longe da cabeça da marreta, pela bacia e peito, até a cabeça da marreta (a ferramenta é a ponta da
    linha; as mãos ficam fora para a linha não fazer zigue-zague quando estão atrás do peito)."""
    fim = J['ferr_fim']
    pe = max((J['tornozelo0'], J['tornozelo1']), key=lambda z: abs(z - fim))
    pe = complex(pe.real, 0.0)
    return _chaikin([pe, J['bacia'], J['peito'], fim])


def tecnica(seqs, nome, saida):
    k = 2.0
    W, H = int(160 * k), int(175 * k)
    kg = 3.0
    Wg, Hg = int(260 * kg), int(175 * kg)
    tela = BR.Tela(W * 5, 40 + H * 2 + 30 + Hg + 70, fundo=(0xfb, 0xfb, 0xfc))
    _texto(tela, 14, 10, '%s — técnica: juntas, apoio (verde), centro de massa (ponto + prumo), linha de ação '
                         '(vermelha), trajetória da cabeça da marreta (azul)' % nome, 15, negrito=True)
    seq = seqs[nome]
    for i, (rot, J, _) in enumerate(seq):
        c, r = i % 5, i // 5
        ox, oy = c * W + 62 * k, 40 + (r + 1) * H - 26 * k
        pc = E.celula(tela, ox, oy, k, J)
        BR.Pincel(tela, ox, oy, k).esqueleto(J)
        _marcas(tela, ox, oy, k, J)
        b0, b1 = J['base']
        cm = J['cm'].real
        m = min(cm - b0, b1 - cm)
        ext = J['ext']
        _texto(tela, c * W + 8, 40 + r * H + 4, '%d %s' % (i + 1, E.MOMENTOS[i] if nome != 'C2' else
                                                            '%s (%s)' % (E.MOMENTOS[i], rot)), 12, negrito=True)
        txt = 'braços %.2f/%.2f · equilíbrio %+.0f px' % (ext[0], ext[1], m)
        if i == 7:
            txt += ' · borda→alvo %.1f' % J['toque']
        _texto(tela, c * W + 8, 40 + r * H + 20, txt, 10.5, cor=E.TINTA2)
        del pc
    # painel grande: 3 → 10 sobrepostos (fantasmas) + trajetória da cabeça da marreta e da face
    y = 40 + H * 2 + 30
    _texto(tela, 14, y, 'Trajetória pretendida da cabeça da marreta (2 → 10) sobre as poses 4, 6, 8 e 10', 14,
           negrito=True)
    ox, oy = 120 * kg, y + Hg + 30
    E.chao(BR.Pincel(tela, ox, oy, kg))
    E.alvo(BR.Pincel(tela, ox, oy, kg))
    for i in (3, 5, 9):
        BR.Pincel(tela, ox, oy, kg, cor_unica=(0xc9, 0xd1, 0xdc, 150)).robo(seq[i][1])
    BR.Pincel(tela, ox, oy, kg).robo(seq[7][1])
    pc = BR.Pincel(tela, ox, oy, kg)
    caminho = [seq[i][1]['ferr_fim'] for i in range(1, 10)]
    pc.linha(_catmull(caminho[:7]), ESQ['traj'], 3)
    pc.linha(_catmull(caminho[6:]), ESQ['traj'], 2, tracejada=6)
    for i, z in enumerate(caminho):
        pc.circulo(z, 5, (255, 255, 255, 255), contorno=ESQ['traj'], larg=2, px=True)
        x, yy = pc.P(z)
        _texto(tela, x / tela.ss + 8, yy / tela.ss - 16, str(i + 2), 13, cor=ESQ['traj'])
    pc.circulo(seq[7][1]['face'], 6, ESQ['linha'], px=True)
    _sequencia(tela, 720, y + 40, seq)
    tela.final().save(saida)


def _mudancas(seq):
    """Quanto cada parte muda de uma pose-chave para a seguinte (não é tempo: é a DISTÂNCIA entre as chaves).
    bacia: deslocamento (px) · tronco: ângulo bacia→peito (°) · braços: mãos em relação ao peito (px) ·
    marreta: ângulo do cabo (°)."""
    def ang(z):
        return math.degrees(cmath.phase(z))

    def dang(a, b):
        return abs((b - a + 180) % 360 - 180)
    linhas = {'bacia': [], 'tronco': [], 'braços': [], 'marreta': []}
    for (_, A, _), (_, B, _) in zip(seq, seq[1:]):
        linhas['bacia'].append(abs(B['bacia'] - A['bacia']))
        linhas['tronco'].append(dang(ang(A['peito'] - A['bacia']), ang(B['peito'] - B['bacia'])))
        ma, mb = (A['mao0'] + A['mao1']) / 2 - A['peito'], (B['mao0'] + B['mao1']) / 2 - B['peito']
        linhas['braços'].append(abs(mb - ma))
        linhas['marreta'].append(dang(ang(A['ferr_dir']), ang(B['ferr_dir'])))
    return linhas


def _sequencia(tela, x0, y0, seq):
    linhas = _mudancas(seq)
    cw, ch = 110, 42
    _texto(tela, x0, y0, 'Cadeia de força na descida (4 → 8)', 14, negrito=True)
    _texto(tela, x0, y0 + 20, 'quanto cada parte muda de uma pose-chave para a seguinte (escuro = '
                              'o maior salto DELA na descida); é distância, não tempo', 10.5, cor=E.TINTA2)
    _texto(tela, x0, y0 + 35, 'cadeia proximal → distal = a mancha escura desce em diagonal '
                              '(bacia antes, marreta por último)', 10.5, cor=E.TINTA2)
    yt = y0 + 70
    pc = BR.Pincel(tela, 0, 0, 1)
    trans = [3, 4, 5, 6]      # 4→5 … 7→8 (antecipação máx. → impacto)
    for c, t in enumerate(trans):
        _texto(tela, x0 + 90 + c * cw + cw / 2, yt - 4, '%d→%d' % (t + 1, t + 2), 11, cor=E.TINTA2, ancora='md')
    for r, (nome, v) in enumerate(linhas.items()):
        y = yt + r * ch
        _texto(tela, x0, y + ch / 2, nome, 13, negrito=True, ancora='lm')
        vm = max(v[t] for t in trans) or 1.0
        for c, t in enumerate(trans):
            f = v[t] / vm
            cor = tuple(int(255 - (255 - b) * f) for b in (0x1d, 0x22, 0x30)) + (255,)
            x = x0 + 90 + c * cw
            pc.poligono([complex(x + 2, y + 2), complex(x + cw - 2, y + 2), complex(x + cw - 2, y + ch - 2),
                         complex(x + 2, y + ch - 2)], cor)
            un = '°' if nome in ('tronco', 'marreta') else ' px'
            _texto(tela, x + cw / 2, y + ch / 2, '%.0f%s' % (v[t], un), 11,
                   cor=(255, 255, 255) if f > 0.55 else E.TINTA, ancora='mm')


def _marcas(tela, ox, oy, k, J):
    pc = BR.Pincel(tela, ox, oy, k)
    b0, b1 = J['base']
    pc.linha([complex(b0, 1.5), complex(b1, 1.5)], ESQ['apoio'], 5)
    pc.linha(linha_de_acao(J), ESQ['linha'] + (0,) * 0, 3)
    cm = J['cm']
    ok = b0 + 2 <= cm.real <= b1 - 2
    cor = ESQ['cm_ok'] if ok else ESQ['cm_mal']
    pc.linha([cm, complex(cm.real, 0)], cor, 1, tracejada=3)
    pc.circulo(cm, 4, cor, contorno=(255, 255, 255, 255), larg=1.5, px=True)
    pc.circulo(J['ferr_fim'], 3, ESQ['traj'], px=True)


def main(saida):
    os.makedirs(saida, exist_ok=True)
    seqs = sequencias()
    for nome in ('P01', 'P02', 'P03'):
        artistica(seqs, nome, os.path.join(saida, ARQ[nome]))
    grade(seqs, ORDEM, 1.6, 160, 165, os.path.join(saida, 'comparativa_C2_P01_P02_P03.png'), esq=70, topo=40)
    recortes(seqs, os.path.join(saida, 'recortes_antecipacao_impacto.png'))
    silhuetas(seqs, os.path.join(saida, 'silhuetas.png'))
    for nome in ORDEM:
        tecnica(seqs, nome, os.path.join(saida, 'tecnica_%s.png' % nome))
    print('poses:', PF.grava(seqs))
    for nome in ORDEM:
        for rot, J, _ in seqs[nome]:
            print(nome, rot, E.resumo(J))
    return seqs


def fidelidade(quadros, saida, crop=(1050, 230, 1400, 640), raiz=(149.5, 395.0), k=2.5):
    """Prova de que as pranchas usam o rig REAL: quadros da Godot (C2, `--rig04=DIR`, 1600×900) × a réplica desenhada
    pelas pranchas, na mesma escala, lado a lado e sobrepostos (50 %). N+18 = topo, N+22 = descida (sem rastro)."""
    from PIL import Image
    c2 = dict(E.poses_c2())
    w, h = crop[2] - crop[0], crop[3] - crop[1]
    out = Image.new('RGB', (w * 3 + 40, h * 2 + 70), (0xfb, 0xfb, 0xfc))
    d = ImageDraw.Draw(out)
    for r, (rot, q) in enumerate((('N+18', 48), ('N+22', 52))):
        god = Image.open(os.path.join(quadros, 'rc04_%04d.jpg' % q)).convert('RGB').crop(crop)
        t = BR.Tela(w, h, fundo=(0xee, 0xf1, 0xf5))
        E.celula(t, raiz[0], raiz[1], k, c2[rot])
        rep = t.final().convert('RGB')
        y = 50 + r * (h + 10)
        for c, im in enumerate((god, rep, Image.blend(god, rep, 0.5))):
            out.paste(im, (c * (w + 20), y))
        d.text((6, y + 4), rot, fill=E.TINTA, font=E.fonte(16, True))
    for c, txt in enumerate(('Godot (jogo, quadro gravado)', 'réplica das pranchas', 'sobreposição 50 %')):
        d.text((c * (w + 20) + 4, 14), txt, fill=E.TINTA, font=E.fonte(16, True))
    out.save(saida)


if __name__ == '__main__':
    if len(sys.argv) > 2 and sys.argv[1] == '--fidelidade':
        # python3 pranchas.py --fidelidade DIR_QUADROS_C2 [saida]
        fidelidade(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else
                   os.path.join(E.RAIZ, 'art/out/rc04/f12/fidelidade_rig_godot_x_replica.png'))
    else:
        main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(E.RAIZ, 'art/out/rc04/f12'))
