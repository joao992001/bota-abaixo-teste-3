#!/usr/bin/env python3
"""RC04 — TRILHA da marretada pesada do Marretão: pose por quadro escrita no ESPAÇO VISÍVEL.

Uma pose diz onde ficam as coisas que o olho vê (bacia, tronco, cabeça, ombros e a CABEÇA da marreta com o ângulo do
cabo). Braços e pernas saem por IK de 2 barras; o IK não mexe na pose, só fecha os contatos (mãos nas pegas, pés no
chão, face da marreta na superfície do alvo no quadro do acerto). É a MESMA conta de `game/player/rig/rig_novo.gd`
(`_trilha_*`): o teste de igualdade réplica × motor compara as juntas quadro a quadro.

Convenções (olhando para a direita): x para a frente, y para BAIXO, chão em y = 0, raiz (meio dos pés) em x = 0.
Ângulos do corpo em graus, positivo = inclinado para a frente. Marreta: ângulo do cabo como no rig (0 = frente,
−90 = para cima, −180 = para trás), `marreta = [x, y, ang]` = centro da cabeça da marreta.
"""
import cmath
import json
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../rc03'))
import boneco_rig as BR  # noqa: E402  (mesmo boneco, mesmas cores e peças)

RAIZ = BR.RAIZ
ARQ = os.path.join(RAIZ, 'data/rigs/marretao_rc04.json')
D = json.load(open(ARQ))
L_LOMB = float(D['corpo2'].get('lombar', 6.0))
FE = D['ferramenta']
PEGA_MIN = float(D['corpo2'].get('pega_min', 6.0))


def rad(g):
    return math.radians(g)


def rot(v, a):
    return v * cmath.exp(1j * a)


# ---------------------------------------------------------------- pose de dados → pose no "mundo relativo" (P)
def para_P(pose, fx=1.0):
    """Pose de dados (olhando para a direita) → parâmetros relativos à raiz no lado `fx` (±1; frações na virada)."""
    face = 1.0 if fx >= 0 else -1.0
    bx, by = pose['bacia']
    tronco = pose['tronco']
    lomb = pose.get('lombar', (pose.get('bgiro', 0.0) + tronco) * 0.5)
    ox, oy = pose.get('ombro', (0.0, 0.0))
    giro = pose.get('giro', 0.0)
    o_f, o_t = D['ombro'], D['ombro_tras']
    hx, hy, a = pose['marreta']
    ang = math.atan2(math.sin(rad(a)), math.cos(rad(a)) * fx)
    dirf = complex(math.cos(ang), math.sin(ang))
    fim = complex(hx * fx, hy)
    return {
        'pel': complex(bx * fx, by), 'bac': rad(pose.get('bgiro', 0.0)) * face, 'lomb': rad(lomb) * face,
        'peito': rad(tronco) * face, 'cab': rad(pose.get('cab', 0.0)) * face,
        'sf': complex(o_f[0] * fx + (giro * 0.6 + ox) * face, o_f[1] + L_LOMB + oy),
        'st': complex(o_t[0] * fx + (-giro * 0.6 + ox) * face, o_t[1] + L_LOMB + oy),
        'piv': fim - dirf * FE['comp'], 'ang': ang,
    }


def mistura(A, B, u):
    """Mistura de duas poses P (u = 0 → A). Ângulos pelo caminho curto; a marreta por PIVÔ + ângulo (a cabeça faz arco)."""
    o = {}
    for k in A:
        if k in ('bac', 'lomb', 'peito', 'cab', 'ang'):
            d = (B[k] - A[k] + math.pi) % (2 * math.pi) - math.pi
            o[k] = A[k] + d * u
        else:
            o[k] = A[k] + (B[k] - A[k]) * u
    return o


def curva(nome, u):
    u = min(max(u, 0.0), 1.0)
    if nome.startswith('h:'):   # Hermite: velocidade no início/fim = a/b × a média do trecho (F1.4: volta sem trepidar)
        a, b = (float(x) for x in nome[2:].split(':'))
        return (a + b - 2) * u ** 3 + (3 - 2 * a - b) * u ** 2 + a * u
    if nome == 'acelera':
        return u ** 2.2
    if nome == 'solta':
        return 1 - (1 - u) ** 2
    if nome == 'linear':
        return u
    if nome == 'segura':   # chega rápido e assenta devagar (antecipação que "carrega")
        return 1 - (1 - u) ** 3
    return u * u * (3 - 2 * u)


# ---------------------------------------------------------------- P → juntas (igual a rig_novo.gd: _trilha_monta)
def monta(P, pes, fx=1.0):
    """P = pose relativa à raiz; pes = [(tornozelo_t, rol_t), (tornozelo_f, rol_f)] relativos à raiz (pé apoiado)."""
    J = {'avisos': []}
    lado = math.copysign(1.0, fx) * min(abs(fx) / 0.9, 1.0)
    pel = P['pel']
    bac = P['bac']
    cintura = pel + rot(-6j, bac)
    meio = cintura + rot(complex(0, -L_LOMB), P['lomb'])
    peito = meio + rot(complex(0, -(D['tronco'] - L_LOMB)), P['peito'])
    ombro_f = meio + rot(P['sf'], P['peito'])
    ombro_t = meio + rot(P['st'], P['peito'])
    dir_p = complex(math.sin(P['peito']), -math.cos(P['peito']))
    pescoco = peito + dir_p * 2.0
    cab_a = P['peito'] + P['cab']
    cabeca = pescoco + rot(complex(0, -D['pescoco']), cab_a)
    dirf = complex(math.cos(P['ang']), math.sin(P['ang']))
    piv = P['piv']
    alc = (D['braco'] + D['antebraco']) * 0.97
    corr = 0.0
    piv0 = piv
    for _ in range(6):   # só age se a pega ficar fora do alcance (mistura com a locomoção); pose autoral já alcança
        for k in range(2):
            sh = ombro_t if k == 0 else ombro_f
            pg = piv + dirf * (FE['pega2'] if k == 0 else FE['pega1'])
            dd = pg - sh
            if abs(dd) > alc:
                piv -= dd / abs(dd) * (abs(dd) - alc)
            elif abs(dd) < PEGA_MIN:   # mão colada no ombro: o cotovelo não fecha tanto (igual ao rig)
                piv += dd / max(abs(dd), 1e-6) * (PEGA_MIN - abs(dd))
    corr = abs(piv - piv0)
    if corr > 0.5:
        J['avisos'].append('pega fora do alcance: pivô corrigido %.1f px' % corr)
    pega1 = piv + dirf * FE['pega1']
    pega2 = piv + dirf * FE['pega2']
    fim = piv + dirf * FE['comp']
    cot0, mao0 = BR.ik2(ombro_t, pega2, D['braco'], D['antebraco'], lado, D['cotovelo_max'])
    cot1, mao1 = BR.ik2(ombro_f, pega1, D['braco'], D['antebraco'], lado, D['cotovelo_max'])
    th = D['tornozelo_h']
    L = D['coxa'] + D['canela']
    for i in range(2):
        tor, rol = pes[i]
        hip = pel + rot(complex((-1 if i == 0 else 1) * D['quadril_dx'] * fx, 3.0), bac)
        if abs(tor - hip) > L - 0.02:
            J['avisos'].append('perna %d curta: falta %.1f px' % (i, abs(tor - hip) - L))
        jo, to = BR.ik2(hip, tor, D['coxa'], D['canela'], -lado, D['joelho_max'])
        J['quadril%d' % i], J['joelho%d' % i], J['tornozelo%d' % i] = hip, jo, to
        a_pe = rad(rol) * (1 if fx >= 0 else -1)
        J['ponta%d' % i] = to + rot(complex(D['pe_frente'] * lado, th), a_pe)
        J['calc%d' % i] = to + rot(complex(-D['pe_tras'] * lado, th), a_pe)
    n = complex(-math.sin(P['ang']), math.cos(P['ang'])) * (1 if fx >= 0 else -1)   # sentido do golpe (perpendicular ao cabo)
    J.update(bacia=pel, cintura=cintura, meio=meio, peito=peito, incl=P['peito'], bac_rot=bac, lomb_w=P['lomb'],
             ombro_f=ombro_f, ombro_t=ombro_t, cabeca=cabeca, cabeca_a=cab_a, ferr_piv=piv, ferr_dir=dirf, ferr_fim=fim,
             pega1=pega1, pega2=pega2, cot0=cot0, cot1=cot1, mao0=mao0, mao1=mao1, face=fim + n * FE['cabeca'][1] * 0.5,
             normal=n, pose={}, corr=corr)
    for m, g in ((mao0, pega2), (mao1, pega1)):
        if abs(m - g) > 0.5:
            J['avisos'].append('mão fora da pega %.1f px' % abs(m - g))
    return J


# ---------------------------------------------------------------- linha do tempo da trilha (quadros do MOTOR)
def trilha():
    return D['golpes']['pesado']


def pose_P(nome, fx=1.0):
    return para_P(trilha()['poses'][nome], fx)


def segmento(lista, q):
    """lista = [[q, pose, curva], ...] (ordem crescente). Devolve (pose_a, pose_b, e) para o quadro q."""
    for i in range(1, len(lista)):
        q0, a, _ = lista[i - 1]
        q1, b, cv = lista[i]
        if q <= q1:
            return a, b, curva(cv, (q - q0) / max(q1 - q0, 1e-6))
    return lista[-1][1], lista[-1][1], 1.0


def P_quadro(fase, q, fx=1.0, P_guarda=None):
    """Pose P da trilha. fase: 'preparo' (q = quadros desde o botão: N = 0), 'chicote' (q = 3, 2, 1 quadros para o
    acerto), 'contato', 'acerto'/'erro' (q = quadros depois do acerto, sem contar o congelamento)."""
    T = trilha()
    if fase == 'chicote':
        return pose_P(T['chicote'][3 - q], fx)
    if fase == 'contato':
        return pose_P(T['contato'], fx)
    lista = T[fase]
    a, b, e = segmento(lista, q)
    A = P_guarda if a == 'guarda' and P_guarda is not None else pose_P(a, fx)
    B = P_guarda if b == 'guarda' and P_guarda is not None else pose_P(b, fx)
    return mistura(A, B, e)


def pes_quadro(fase, q):
    """Tornozelos (relativos à raiz) e rolagem dos pés — réplica dos passos pedidos pela trilha (`pes`)."""
    T = trilha()
    th = D['tornozelo_h']
    qq = {'preparo': q, 'chicote': 24 - q, 'contato': 24}.get(fase, 24 + q)
    x = {'t': float(T['pes']['inicio'][0]), 'f': float(T['pes']['inicio'][1])}
    alt = {'t': 0.0, 'f': 0.0}
    passos = list(T['pes']['preparo']) + list(T['pes']['erro' if fase == 'erro' else 'acerto'])
    for pe, q0, q1, dest in passos:
        if qq <= q0:
            continue
        u = min((qq - q0) / max(q1 - q0, 1), 1.0)
        e = curva('suave', u)
        x[pe] = x[pe] + (dest - x[pe]) * e
        alt[pe] = 2.5 * math.sin(math.pi * u) if u < 1 else 0.0
    return [(complex(x['t'], -th - alt['t']), 0.0), (complex(x['f'], -th - alt['f']), 0.0)]


def alvo_caixa(dist=62.0, larg=26.0, alt=70.0):
    return (dist - larg / 2, -alt, dist + larg / 2, 0.0)


def dist_caixa(p, cx):
    x0, y0, x1, y1 = cx
    qx = min(max(p.real, x0), x1)
    qy = min(max(p.imag, y0), y1)
    fora = abs(p - complex(qx, qy))
    if fora > 0:
        return fora
    return -min(p.real - x0, x1 - p.real, p.imag - y0, y1 - p.imag)


def desloca(P, sx, fx=1.0):
    Q = dict(P)
    v = sx * (1 if fx >= 0 else -1)
    Q['pel'] = P['pel'] + v
    Q['piv'] = P['piv'] + v
    return Q


def ik_giro(P, cx, fx=1.0):
    """Só o giro da marreta em torno das mãos: (graus rad do 1º toque, 0) ou (giro mais perto, distância restante)."""
    dirf = complex(math.cos(P['ang']), math.sin(P['ang']))
    mid = P['piv'] + dirf * (FE['pega1'] + FE['pega2']) * 0.5

    def face_de(d):
        a = P['ang'] + d
        df = complex(math.cos(a), math.sin(a))
        piv = mid + rot(P['piv'] - mid, d)
        n = complex(-math.sin(a), math.cos(a)) * (1 if fx >= 0 else -1)
        return piv + df * FE['comp'] + n * FE['cabeca'][1] * 0.5

    s = 1 if fx >= 0 else -1
    mx = rad(float(D['golpes']['pesado'].get('ik_contato', {}).get('max_graus', 30)))
    lo, hi = -mx * s, mx * s
    if dist_caixa(face_de(lo), cx) <= 0:
        return (0.0, 0.0) if dist_caixa(face_de(0.0), cx) <= 0 else (lo, 0.0)
    n = 24
    best = (0.0, 1e18)
    for i in range(n + 1):
        d = lo + (hi - lo) * i / n
        v = dist_caixa(face_de(d), cx)
        if v <= 0:
            a, b = lo + (hi - lo) * (i - 1) / n, d
            for _ in range(24):
                m = (a + b) / 2
                if dist_caixa(face_de(m), cx) > 0:
                    a = m
                else:
                    b = m
            return (b, 0.0)
        if v < best[1]:
            best = (d, v)
    return best


def ik_contato(P, cx, fx=1.0):
    """IK de contato (mesma conta do rig): giro em torno das mãos; se não basta, o corpo acima dos pés recua/avança o
    mínimo. Devolve (giro rad, deslocamento px no sentido do olhar)."""
    ik = D['golpes']['pesado'].get('ik_contato', {})
    rmax, amax = float(ik.get('recuo_max', 30)), float(ik.get('avanco_max', 16))
    g0, r0 = ik_giro(P, cx, fx)
    if r0 <= 0:
        return (g0, 0.0)
    melhor, melhor_d = (g0, 0.0), r0
    # grosso (4 px, alternando recuo/avanço) e refino de 1 px: o MENOR deslocamento que encosta (igual ao rig)
    for i in range(1, int(math.ceil(max(rmax, amax) / 4.0)) + 1):
        for sg in (-1.0, 1.0):
            lim = rmax if sg < 0 else amax
            sx = min(4.0 * i, lim) * sg
            if abs(sx) <= 4.0 * (i - 1):
                continue
            g, resto = ik_giro(desloca(P, sx, fx), cx, fx)
            if resto <= 0:
                k = 4.0 * (i - 1) * sg + sg
                while abs(k) < abs(sx):
                    gk, rk = ik_giro(desloca(P, k, fx), cx, fx)
                    if rk <= 0:
                        return (gk, k)
                    k += sg
                return (g, sx)
            if resto < melhor_d:
                melhor, melhor_d = (g, sx), resto
    return melhor


def aplica_ik(P, ik, f=1.0, fx=1.0):
    g, sx = ik
    if (g == 0 and sx == 0) or f == 0:
        return P
    Q0 = desloca(P, sx * f, fx)
    d = g * f
    dirf = complex(math.cos(Q0['ang']), math.sin(Q0['ang']))
    mid = Q0['piv'] + dirf * (FE['pega1'] + FE['pega2']) * 0.5
    Q = dict(Q0)
    Q['ang'] = Q0['ang'] + d
    Q['piv'] = mid + rot(Q0['piv'] - mid, d)
    return Q


def ajusta_cabo(pose, faixa=45.0):
    """Mantém a CABEÇA da marreta onde a pose pede e gira o cabo (± faixa graus) até as duas mãos alcançarem as pegas
    sem corrigir o pivô. Devolve (ângulo, correção restante px)."""
    hx, hy, a0 = pose['marreta']
    melhor = (a0, 1e9)
    for i in range(int(faixa * 4) * 2 + 1):
        a = a0 - faixa + i * 0.25
        q = dict(pose)
        q['marreta'] = [hx, hy, a]
        J = monta(para_P(q), [(complex(-9, -4), 0), (complex(9, -4), 0)])
        custo = J['corr'] + abs(a - a0) * 0.02
        if custo < melhor[1]:
            melhor = (a, custo)
    q = dict(pose)
    q['marreta'] = [hx, hy, melhor[0]]
    return melhor[0], monta(para_P(q), [(complex(-9, -4), 0), (complex(9, -4), 0)])['corr']
