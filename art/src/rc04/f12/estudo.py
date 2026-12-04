#!/usr/bin/env python3
"""RC04 F1.2 — biblioteca do estudo de poses-chave da marretada pesada do Marretão.

Usa o RIG REAL em réplica: `art/src/rc04/trilha.py` (mesma conta de `rig_novo.gd:_trilha_monta`, igual ao motor em
≤ 0,013 px) e o desenho de `art/src/rc03/boneco_rig.py` (peças, cores e ordem do `_draw` do rig). Proporções e peças vêm
de `data/rigs/marretao_rc04c2.json` (a base C2; nada é gravado em data/).

Uma pose é escrita no formato das poses do rig (`golpes.pesado.poses`) e ganha só o que o estudo precisa:
  'pes':  {'t': [x, rol, alt], 'f': [x, rol, alt]}   x do tornozelo com o pé plano; rol > 0 = calcanhar sobe (a ponta
          fica no chão), rol < 0 = ponta sobe (o calcanhar fica); alt = pé no ar.
  'golpe': [px, py, ang]   (só no impacto) ponto do ALVO onde a FACE encosta + ângulo do cabo: a cabeça é posta para a
          face cair exatamente no ponto (contato matemático, sem IK escondido).
"""
import cmath
import json
import math
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, '..'))
import trilha as T  # noqa: E402
import boneco_rig as BR  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

RAIZ = T.RAIZ
D = T.D
FE = T.FE
ARQ_C2 = os.path.join(RAIZ, 'data/rigs/marretao_rc04c2.json')
C2 = json.load(open(ARQ_C2))['golpes']['pesado']
ALVO_DIST = 62.0
ALVO = T.alvo_caixa(ALVO_DIST)          # caixa de contato do boneco de treino (x 49…75, y −70…0)
TH = D['tornozelo_h']
ALC = (D['braco'] + D['antebraco']) * 0.97
c2 = json.load(open(ARQ_C2))['corpo2']
COM_FERR, MASSA_FERR = float(c2.get('com_ferr', 0.6)), float(c2.get('massa_ferr', 0.1))

MOMENTOS = ['guarda', 'intenção', 'elevação', 'antecipação máx.', 'início da transferência', 'descida intermediária',
            'antes do contato', 'impacto', 'dissipação', 'recuperação']

FONTE = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
NEGRITO = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
FUNDO = (0xee, 0xf1, 0xf5)
CHAO = (0xb9, 0x8b, 0x5a)
TINTA = (0x20, 0x24, 0x2c)
TINTA2 = (0x6b, 0x72, 0x80)


def fonte(t, negrito=False):
    return ImageFont.truetype(NEGRITO if negrito else FONTE, t)


# ---------------------------------------------------------------- pose → juntas (rig real)
def pes_de(pose):
    p = pose.get('pes', {})
    out = []
    for k, x0 in (('t', -9.0), ('f', 9.0)):
        x, rol, alt = (list(p.get(k, [x0, 0.0, 0.0])) + [0.0, 0.0])[:3]
        a = math.radians(rol)
        if rol > 0:      # calcanhar sobe, ponta plantada
            ponta = complex(x + D['pe_frente'], 0.0)
            tor = ponta - T.rot(complex(D['pe_frente'], TH), a)
        elif rol < 0:    # ponta sobe, calcanhar plantado
            calc = complex(x - D['pe_tras'], 0.0)
            tor = calc - T.rot(complex(-D['pe_tras'], TH), a)
        else:
            tor = complex(x, -TH)
        out.append((tor - complex(0, alt), rol))
    return out


def com_golpe(pose):
    """'golpe': [px, py, ang] → 'marreta' com a face exatamente no ponto (face = centro da cabeça + ½ altura na normal).
    'maos': [mx, my, ang] → 'marreta' pelo meio das duas pegas (mais fácil de posar os braços)."""
    q = dict(pose)
    if 'golpe' in pose:
        px, py, a = pose['golpe'][:3]
        folga = pose['golpe'][3] if len(pose['golpe']) > 3 else 0.0
        n = complex(-math.sin(math.radians(a)), math.cos(math.radians(a)))
        fim = complex(px, py) - n * FE['cabeca'][1] * 0.5
        # PRIMEIRO TOQUE: com a cabeça inclinada, o canto da face chega antes do centro — recua no sentido do golpe até
        # nenhum canto ficar dentro do alvo (+ folga opcional, para as poses de depois do contato)
        d = complex(math.cos(math.radians(a)), math.sin(math.radians(a)))
        for _ in range(400):
            borda = [fim + n * FE['cabeca'][1] / 2 + d * FE['cabeca'][0] * (i / 20.0 - 0.5) for i in range(21)]
            if min(T.dist_caixa(c, ALVO) for c in _cantos(fim, d) + borda) >= -0.05:
                break
            fim -= n * 0.05
        fim -= n * folga
        q['marreta'] = [fim.real, fim.imag, a]
    elif 'maos' in pose:
        mx, my, a = pose['maos']
        d = complex(math.cos(math.radians(a)), math.sin(math.radians(a)))
        fim = complex(mx, my) + d * (FE['comp'] - (FE['pega1'] + FE['pega2']) * 0.5)
        q['marreta'] = [fim.real, fim.imag, a]
    return q


def _alcance(pose):
    """Correção do pivô que o rig faria (laço de alcance das mãos) para esta pose: (pivô corrigido − pivô) em px."""
    P = T.para_P(pose)
    J = T.monta(P, pes_de(pose))
    return J['ferr_piv'] - P['piv'], J


def resolve(pose, tol=0.3):
    """Deixa a pose LIMPA para o rig (sem correção escondida), fazendo o que o rig faria e gravando o resultado:
    - perna apoiada que não alcança o pé: a bacia desce (igual a rig_novo.gd:_trilha_monta);
    - impacto ('golpe'): procura o ângulo do cabo mais perto do pedido (±40°) em que as duas mãos alcançam as pegas
      SEM mover a face do ponto de contato;
    - demais: aplica a correção do pivô do rig à cabeça da marreta.
    Devolve (pose resolvida, relatório)."""
    q = com_golpe(pose)
    rel = []
    pes = pes_de(q)
    pel = complex(*q['bacia'])
    L = D['coxa'] + D['canela'] - 0.08
    bac = math.radians(q.get('bgiro', 0.0))
    y_ok = pel.imag
    for i, (tor, _) in enumerate(pes):
        if i == 1 and (q.get('pes', {}).get('f', [0, 0, 0]) + [0, 0, 0])[2] > 0:
            continue
        if i == 0 and (q.get('pes', {}).get('t', [0, 0, 0]) + [0, 0, 0])[2] > 0:
            continue
        hip = pel + T.rot(complex((-1 if i == 0 else 1) * D['quadril_dx'], 3.0), bac)
        dx = abs(tor.real - hip.real)
        if dx < L:
            y = tor.imag - math.sqrt(L * L - dx * dx) - (hip.imag - pel.imag)
            y_ok = max(y_ok, y)
    if y_ok > pel.imag + 1e-6:
        rel.append('bacia desce %.1f px' % (y_ok - pel.imag))
        q['bacia'] = [pel.real, round(y_ok, 2)]
    if 'golpe' in pose and 'busca' in pose:
        # impacto com busca: ângulo do cabo (±40°) × deslocamento da bacia (faixa dada) — face fixa no ponto; escolhe o
        # par sem correção cujo braço da FRENTE fica mais perto da extensão pedida (desempate: perto do pedido)
        px, py, a0 = pose['golpe'][:3]
        resto = list(pose['golpe'][3:])
        bx0, bx1 = pose['busca'].get('bx', [0, 0])
        alvo_ext = pose['busca'].get('ext', 0.9)
        melhor, mcusto = None, 1e9
        b0 = list(q['bacia'])
        for ib in range(int(round((bx1 - bx0) * 2)) + 1):
            bx = bx0 + ib * 0.5
            for ia in range(-160, 161):
                a = a0 + ia * 0.25
                t = dict(q)
                t['bacia'] = [b0[0] + bx, b0[1]]
                t['golpe'] = [px, py, a] + resto
                c, J = _alcance(com_golpe(t))
                if abs(c) > tol:
                    continue
                e = abs(J['pega1'] - J['ombro_f']) / ALC
                e2 = abs(J['pega2'] - J['ombro_t']) / ALC
                custo = (abs(e - alvo_ext) * 10 + max(0, 0.45 - e2) * 10 + abs(a - a0) * pose['busca'].get('peso_ang', 0.01)
                         + abs(bx) * 0.02)
                if custo < mcusto:
                    melhor, mcusto = (bx, a, e, e2), custo
        if melhor is None:
            rel.append('IMPACTO SEM ALCANCE')
        else:
            bx, a, e, e2 = melhor
            rel.append('impacto: bacia %+.1f px, cabo %.1f°, braços %.2f/%.2f' % (bx, a, e2, e))
            q['bacia'] = [b0[0] + bx, b0[1]]
            q['golpe'] = [px, py, a] + resto
            q = com_golpe(q)
        q.pop('busca', None)
    elif 'golpe' in pose:
        px, py, a0 = pose['golpe'][:3]
        resto = list(pose['golpe'][3:])
        melhor = None
        for i in range(0, 321):
            for s in ((1,) if i == 0 else (1, -1)):
                a = a0 + s * i * 0.25
                t = dict(q)
                t['golpe'] = [px, py, a] + resto
                c, _ = _alcance(com_golpe(t))
                if abs(c) <= tol:
                    melhor = a
                    break
            if melhor is not None:
                break
        if melhor is None:
            rel.append('IMPACTO SEM ALCANCE')
        else:
            if abs(melhor - a0) > 0.01:
                rel.append('cabo %.1f° → %.1f°' % (a0, melhor))
            q['golpe'] = [px, py, melhor] + resto
            q = com_golpe(q)
    else:
        c, _ = _alcance(q)
        if abs(c) > tol:
            rel.append('pivô corrigido %.1f px' % abs(c))
            hx, hy, a = q['marreta']
            q['marreta'] = [round(hx + c.real, 2), round(hy + c.imag, 2), a]
    q.pop('maos', None)
    return q, rel


def _cantos(fim, d):
    return [fim + d * sx * FE['cabeca'][0] / 2 + d * 1j * sy * FE['cabeca'][1] / 2 for sx in (-1, 1) for sy in (-1, 1)]


def junta(pose):
    pose = com_golpe(pose)
    P = T.para_P(pose)
    J = T.monta(P, pes_de(pose))
    J['P'] = P
    # alcance dos braços (1 = esticado) e centro de massa (mesma conta do rig: _trilha_monta → J["cm"])
    J['ext'] = [abs(J['pega2'] - J['ombro_t']) / ALC, abs(J['pega1'] - J['ombro_f']) / ALC]
    com = J['ferr_piv'] + J['ferr_dir'] * FE['comp'] * COM_FERR
    J['cm'] = (J['bacia'] * 0.3 + J['peito'] * 0.28 + J['cabeca'] * 0.1 + com * (0.12 + MASSA_FERR * 0.3)
               + J['joelho0'] * 0.08 + J['joelho1'] * 0.08) / (0.96 + MASSA_FERR * 0.3)
    # base de apoio = só o que TOCA o chão (calcanhar erguido, ponta erguida e pé no ar não apoiam)
    toca = [z.real for z in (J['calc0'], J['calc1'], J['ponta0'], J['ponta1']) if z.imag > -1.0] or [
        z.real for z in (J['calc0'], J['calc1'], J['ponta0'], J['ponta1'])]   # perna que não alcança: pose inválida
    J['base'] = (min(toca), max(toca))
    J['face_alvo'] = T.dist_caixa(J['face'], ALVO)
    cantos = _cantos(J['ferr_fim'], J['ferr_dir'])
    J['cabeca_dentro'] = min(T.dist_caixa(c, ALVO) for c in cantos)
    J['toque'] = _toque(J)
    J['cabeca_chao'] = max(c.imag for c in cantos)
    return J


def _toque(J):
    """Distância da BORDA da face (segmento entre os dois cantos do lado que bate) ao alvo; < 0 = dentro."""
    n = J['normal']
    d = J['ferr_dir']
    a = J['ferr_fim'] + n * FE['cabeca'][1] / 2
    pts = [a + d * FE['cabeca'][0] * (i / 20.0 - 0.5) for i in range(21)]
    return min(T.dist_caixa(p, ALVO) for p in pts)


def confere(nome, J, impacto=False):
    """Restrições do rig real + contato. Devolve lista de problemas (vazia = a pose é reproduzível pelo rig)."""
    pr = list(J['avisos'])
    if impacto and abs(J['toque']) > 0.5:
        pr.append('face (borda) a %.1f px do alvo' % J['toque'])
    if impacto and J['cabeca_dentro'] < -0.5:
        pr.append('cabeça da marreta dentro do alvo %.1f px' % -J['cabeca_dentro'])
    if not impacto and J['cabeca_dentro'] < -0.5:
        pr.append('cabeça da marreta dentro do alvo %.1f px' % -J['cabeca_dentro'])
    if J['cabeca_chao'] > 0.5:
        pr.append('cabeça da marreta abaixo do chão %.1f px' % J['cabeca_chao'])
    return ['%s: %s' % (nome, p) for p in pr]


def resumo(J):
    b0, b1 = J['base']
    cm = J['cm'].real
    margem = min(cm - b0, b1 - cm)
    return 'braços %.2f/%.2f · cm x %.1f (base %.0f…%.0f, margem %.1f) · face→alvo %.1f · borda %.1f · canto %.1f' % (
        J['ext'][0], J['ext'][1], cm, b0, b1, margem, J['face_alvo'], J.get('toque', 0), J.get('cabeca_dentro', 0))


# ---------------------------------------------------------------- C2 (base aprovada) nos mesmos 10 momentos
def _P_c2(nome):
    return T.para_P(C2['poses'][nome])


def _descida_c2(sd):
    ch = C2['descida']['chaves']
    Ps = [(_P_c2(n), s) for n, s in ch]
    for (A, sa), (B, sb) in zip(Ps, Ps[1:]):
        if sd <= sb:
            return T.mistura(A, B, (sd - sa) / max(sb - sa, 1e-9))
    return Ps[-1][0]


def poses_c2():
    """[(momento, J)] da C2 parada contra o alvo de 62 px — mesmos quadros do motor que a C2 desenha (réplica)."""
    guarda = T.para_P({'bacia': [0, -41], 'tronco': 0, 'cab': 0, 'marreta': [-36, -81, -145]})
    ik = T.ik_contato(_P_c2('contato'), ALVO)
    p6 = 1.2 + (2.5 - 1.2) * (6 - 2) / 4.0

    def prep(q):
        lista = C2['preparo']
        a, b, e = T.segmento(lista, q)
        A = guarda if a == 'guarda' else _P_c2(a)
        B = guarda if b == 'guarda' else _P_c2(b)
        return T.mistura(A, B, e)

    def pes(q):
        return T.pes_quadro('preparo', q) if q <= 24 else T.pes_quadro('acerto', q - 24)

    def desc(k):
        sd = (k / 6.0) ** p6
        return T.aplica_ik(_descida_c2(sd), ik, sd)

    def acerto(q):
        lista = C2['acerto']
        a, b, e = T.segmento(lista, q)
        A = T.aplica_ik(_P_c2(a), ik) if a == 'contato' else (guarda if a == 'guarda' else _P_c2(a))
        B = guarda if b == 'guarda' else _P_c2(b)
        return T.mistura(A, B, e)

    seq = [(0, prep(0)), (3, prep(3)), (10, prep(10)), (18, prep(18)), (20, desc(2)), (22, desc(4)), (23, desc(5)),
           (24, T.aplica_ik(_P_c2('contato'), ik)), (27, acerto(3)), (32, acerto(8))]
    out = []
    for q, P in seq:
        J = T.monta(P, pes(q))
        J['P'] = P
        J['ext'] = [abs(J['pega2'] - J['ombro_t']) / ALC, abs(J['pega1'] - J['ombro_f']) / ALC]
        com = J['ferr_piv'] + J['ferr_dir'] * FE['comp'] * COM_FERR
        J['cm'] = (J['bacia'] * 0.3 + J['peito'] * 0.28 + J['cabeca'] * 0.1 + com * (0.12 + MASSA_FERR * 0.3)
                   + J['joelho0'] * 0.08 + J['joelho1'] * 0.08) / (0.96 + MASSA_FERR * 0.3)
        J['base'] = (min(J['calc0'].real, J['ponta0'].real, J['calc1'].real, J['ponta1'].real),
                     max(J['calc0'].real, J['ponta0'].real, J['calc1'].real, J['ponta1'].real))
        J['face_alvo'] = T.dist_caixa(J['face'], ALVO)
        J['cabeca_dentro'] = min(T.dist_caixa(c, ALVO) for c in _cantos(J['ferr_fim'], J['ferr_dir']))
        J['toque'] = _toque(J)
        out.append(('N+%d' % q, J))
    return out


# ---------------------------------------------------------------- desenho
def alvo(pc, cor_unica=None):
    """Boneco de treino do laboratório (alvo_treino.gd), parado, a 62 px."""
    x = ALVO_DIST

    def r(x0, y0, w, h, c):
        pc.poligono([complex(x0, y0), complex(x0 + w, y0), complex(x0 + w, y0 + h), complex(x0, y0 + h)],
                    cor_unica or c)
    r(x - 22, -6, 44, 6, (0x4a, 0x50, 0x5c, 255))
    r(x - 14, -10, 28, 4, (0x6b, 0x72, 0x80, 255))
    r(x - 3, -62, 6, 52, (0x7d, 0x85, 0x91, 255))
    r(x - 13, -70, 26, 48, (0xc9, 0xa4, 0x6a, 255))
    r(x - 13, -70, 26, 5, (0xd4, 0xb6, 0x88, 255))
    r(x - 13, -70 + 48 * 0.45, 26, 6, (0xb5, 0x41, 0x3a, 255))


def chao(pc, x0=-70, x1=95, cor=None):
    pc.poligono([complex(x0, 0), complex(x1, 0), complex(x1, 7), complex(x0, 7)], cor or CHAO + (255,))


def celula(tela, ox, oy, k, J, com_alvo=True, silhueta=None, cor_alvo=None):
    pc = BR.Pincel(tela, ox, oy, k, cor_unica=silhueta)
    chao(BR.Pincel(tela, ox, oy, k, cor_unica=cor_alvo))
    if com_alvo:
        alvo(BR.Pincel(tela, ox, oy, k), cor_unica=cor_alvo)
    pc.robo(J)
    return pc
