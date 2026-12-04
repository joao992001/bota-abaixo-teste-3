#!/usr/bin/env python3
"""RC04 F1.4 — exporta a C3 (réplica Python, `c3.py`) para `data/rigs/marretao_rc04c3.json`, golpe pesado em modo
"chaves": poses já no ESPAÇO P (as mesmas contas da Godot: a Godot só interpola e espelha), curvas por parte, pés por
chave (x, rol, alt, contato) e os dois ramos do motor (acerto / erro). O resto do arquivo é a C2 (intocado).

Relógio (o do MOTOR): preparo q = 0…24 (N+q; acerto no N+24); depois do contato, q = 24 + j (j = quadros DEPOIS do
congelamento no acerto; no erro não há congelamento). A Godot conta j como a trilha da C2.

Avanço do motor no acerto: o robot.gd leva a raiz +4,3 px no quadro do try_attack e +9,3 px até o +2 (avanco_px_s). A C3
SEGURA o corpo no lugar (contra o alvo imóvel) e devolve esse avanço depois que a marreta saiu de perto do alvo
("avanco": [segura até j, devolve até j]); os passos da volta já miram a raiz nova. Física intocada.

  python3 art/src/rc04/f14/exporta.py          → data/rigs/marretao_rc04c3.json + verificação no terminal
"""
import json
import math
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import c3  # noqa: E402

T, M, E = c3.T, c3.M, c3.E
RAIZ = os.path.join(AQUI, '..', '..', '..', '..')
CONG = M.CONGELA
AVANCO = {'acerto': [10, 15], 'erro': [20, 30]}   # [segura até j, devolve até j] (curva suave)
LUNGE = [(0, 4.3), (1, 7.3), (2, 9.0), (3, 9.3)]   # avanço da raiz medido no motor (telemetria C2, parado): j → px


def lunge(j):
    v = 0.0
    for jj, px in LUNGE:
        if j >= jj:
            v = px
    return v


def w_avanco(ramo, j):
    a, b = AVANCO[ramo]
    if j <= a:
        return 1.0 if b > a else 0.0
    if j >= b:
        return 0.0
    u = (j - a) / float(b - a)
    return 1.0 - u * u * (3 - 2 * u)


def _q(t):
    return t if t <= 24 else t - CONG


def Pj(P):
    return {k: ([round(v.real, 4), round(v.imag, 4)] if isinstance(v, complex) else round(v, 6)) for k, v in P.items()}


def _curvas_de(sq, rots):
    out = []
    for r0, r1 in zip(rots, rots[1:]):
        cv = sq.curvas.get((r0, r1), ('suave', 'suave'))
        out.append([cv[0], cv[1], cv[2] if len(cv) > 2 else ''])
    return out


# ---------------------------------------------------------------- ramo de ERRO (sem alvo)
def erro_c3(q8):
    """A marreta passa do ponto de contato e CRAVA no chão à frente (o corpo segura o avanço do motor até a alavanca e o devolve nos passos da volta), fica
    presa enquanto o motor deixa o robô exposto e volta à guarda POR BAIXO (as mesmas chaves finais da volta do acerto)."""
    bx, by = q8['bacia']
    chao = {'bacia': [bx + 6, by + 6], 'bgiro': 8, 'lombar': 26, 'tronco': 48, 'cab': -20, 'ombro': [3, 4], 'giro': 3,
            'marreta': [74, -14, 37], 'pes': {'t': [-17, 14, 0], 'f': [12, 0, 0]}}
    cravada = dict(chao, bacia=[bx + 6, by + 7], lombar=27, tronco=50, cab=-16, marreta=[74, -14, 35],
                   pes={'t': [-17, 6, 0], 'f': [12, 0, 0]})
    alavanca = {'bacia': [bx + 1, by + 3], 'bgiro': 4, 'lombar': 12, 'tronco': 20, 'cab': -8, 'ombro': [1, 2], 'giro': 1,
                'maos': [10.0, -62.0, 66.0], 'pes': {'t': [-17, 0, 0], 'f': [12, -6, 0]}}
    v = dict((t, p) for t, p in c3.volta_e01(q8))
    baixa, pas = v[c3.VOLTA['tempos'][3]], v[c3.VOLTA['tempos'][4]]
    ch = [(0, 'contato', q8), (2, 'chao', c3._res(chao)), (10, 'cravada', c3._res(cravada)),
          (20, 'alavanca', c3._res(alavanca)), (25, 'baixa', baixa), (29, 'passa', pas), (34, 'guarda', c3.GUARDA)]
    curvas = [['linear', 'linear', ''], ['solta', 'solta', ''], ['suave', 'suave', '']]
    # da alavanca à guarda: velocidade contínua nas chaves (mesma regra da volta do acerto)
    curvas += [[cb, cf, ''] for cb, cf in c3.fluxo([q for q, _, _ in ch[3:]], [M._P(p) for _, _, p in ch[3:]])]
    pes_extra = {'f': [(29, 12.0, 0.0, 0.0), (32, 9.0, 0.0, 0.0), (34, 9.0, 0.0, 0.0)]}
    return ch, curvas, pes_extra


def carga_c3(s):
    """Carga (segurando o pesado): do N+20 para trás e para baixo — o topo do N+16 mais fundo (bacia desce, tronco e
    marreta recuam). A Godot mistura pela carga do motor (1 − (1 − u)²) e treme."""
    q = dict(s[3])
    bx, by = q['bacia']
    q.update(bacia=[bx - 1, by + 3], bgiro=-7, lombar=-15, tronco=-25, cab=22, ombro=[-1, -4], giro=-2)
    hx, hy, a = q['marreta']
    d = complex(math.cos(math.radians(a)), math.sin(math.radians(a)))
    mid = complex(hx, hy) - d * (E.FE['comp'] - (E.FE['pega1'] + E.FE['pega2']) * 0.5)
    q.pop('marreta')
    q['maos'] = [mid.real - 2, mid.imag + 2, a - 8]
    return c3._res(q)


# ---------------------------------------------------------------- avaliação (MESMA conta da Godot: _ch_aval)
def curva(nome, u):
    u = min(max(u, 0.0), 1.0)
    if nome == 'acelera_leve':
        return u ** 1.35
    return T.curva(nome, u)


def aval(lst, curvas, q):
    """lst = [(q, nome, P)], curvas[i] = (corpo, ferramenta, giro) do trecho i → i+1."""
    if q <= lst[0][0]:
        return dict(lst[0][2])
    for i in range(len(lst) - 1):
        q0, _, A = lst[i]
        q1, _, B = lst[i + 1]
        if q0 <= q <= q1 and q1 > q0:
            u = (q - q0) / float(q1 - q0)
            cb, cf, cg = curvas[i]
            P = T.mistura(A, B, curva(cb, u))
            Pf = T.mistura(A, B, curva(cf, u))
            P['piv'], P['ang'] = Pf['piv'], Pf['ang']
            if cg:
                P['ang'] = T.mistura(A, B, curva(cg, u))['ang']
            return P
    return dict(lst[-1][2])


def pes_lista(chaves, extra):
    """Chaves por pé (q no relógio do motor): [(q, x, rol, alt)] das poses + extras, sem repetidas."""
    out = {'t': [], 'f': []}
    for q, _, pose in chaves:
        if pose.get('_sem_pes'):
            continue
        p = M._pes(pose)
        for k in 'tf':
            out[k].append((q, *[float(v) for v in p[k]]))
    for k, lst in extra.items():
        out[k] += [(q, float(x), float(r), float(a)) for q, x, r, a in lst]
    for k in out:
        lst = sorted(out[k], key=lambda e: e[0])
        lim = []
        for e in lst:
            if lim and lim[-1][0] == e[0]:
                lim[-1] = e
            else:
                lim.append(e)
        out[k] = lim
    return out


def monta():
    sq = c3.sequencia()
    s = c3.base_p04(c3.V_ALTO)
    rots = [r for _, r, _ in sq.Ps]
    keys = [(_q(t), r, P) for t, r, P in sq.Ps]
    prep = [(q, r, P) for q, r, P in keys if q <= 24 and r.startswith('N+')]
    ac = [(q - 24, r, P) for q, r, P in keys if r.startswith('+')]
    cprep = _curvas_de(sq, [r for _, r, _ in prep])
    cac = _curvas_de(sq, [r for _, r, _ in ac])
    # pés: as chaves da Seq (tau → q), divididas em preparo e acerto
    pes_ac = {k: [(_q(t), x, r, a) for t, x, r, a in sq.pes[k]] for k in 'tf'}
    for k in pes_ac:
        lim = []
        for e in pes_ac[k]:
            if lim and lim[-1][0] == e[0]:
                lim[-1] = e
            else:
                lim.append(e)
        pes_ac[k] = lim
    ech, ecurv, eextra = erro_c3(s[7])
    erro = [(q, n, M._P(p)) for q, n, p in ech]
    pes_er = pes_lista([(q + 24, n, p) for q, n, p in ech], {k: [(q + 24, x, r, a) for q, x, r, a in v] for k, v in eextra.items()})
    prep_pes = {k: [e for e in pes_ac[k] if e[0] <= 24] for k in 'tf'}
    for k in 'tf':
        pes_er[k] = prep_pes[k] + [e for e in pes_er[k] if e[0] > 24]
    carga = M._P(carga_c3(s))
    return dict(sq=sq, prep=prep, ac=ac, cprep=cprep, cac=cac, erro=erro, cerro=ecurv, pes_ac=pes_ac, pes_er=pes_er,
                carga=carga, rots=rots)


def pe_json(lst):
    return [[q, round(x, 2), round(r, 2), round(a, 2), True] for q, x, r, a in lst]


def verifica(m):
    """(1) a avaliação por listas == Seq.quadro (mesmas poses); (2) com o avanço do motor devolvido na volta, a cabeça da
    marreta não entra no alvo imóvel; (3) o erro não fura o chão."""
    sq = m['sq']
    dif = 0.0
    for t in list(range(0, 25)) + list(range(24 + CONG + 1, c3.tau('+16') + 1)):
        q = _q(t)
        P1 = sq.quadro(t)['P']
        P2 = aval(m['prep'], m['cprep'], q) if q <= 24 else aval(m['ac'], m['cac'], q - 24)
        for k in P1:
            dif = max(dif, abs(P1[k] - P2[k]))
    print('listas × Seq.quadro: dif máx %.2e' % dif)
    pior = 0.0
    for j in range(0, 17):
        J = sq.quadro(c3.tau('+%d' % j))
        s_ = lunge(j) * (1.0 - w_avanco('acerto', j))
        cx = E.ALVO
        box = (cx[0] - s_, cx[1], cx[2], cx[3]) if isinstance(cx, tuple) else cx
        dentro = min(T.dist_caixa(c - s_, E.ALVO) for c in E._cantos(J['ferr_fim'], J['ferr_dir']))
        pior = min(pior, dentro)
        if dentro < 0:
            print('  +%d: cabeça %.1f px dentro do alvo (avanço devolvido %.1f px)' % (j, -dentro, s_))
    print('volta com o avanço devolvido em %s: penetração máx %.2f px' % (AVANCO['acerto'], -pior))
    erro_m = []
    for j in range(0, 35):
        P = aval(m['erro'], m['cerro'], j)
        pt = M._pe_no_quadro(m['pes_er']['t'], 24 + j)
        pf = M._pe_no_quadro(m['pes_er']['f'], 24 + j)
        J = M.junta_P(P, M._tornozelos(pt, pf))
        chao = max(0.0, max(c.imag for c in E._cantos(J['ferr_fim'], J['ferr_dir'])))
        erro_m.append(round(chao, 1))
    print('erro: cabeça abaixo do chão (px) por quadro:', erro_m)


if __name__ == '__main__':
    m = monta()
    verifica(m)
    base = json.load(open(os.path.join(RAIZ, 'data', 'rigs', 'marretao_rc04c2.json')))
    g2 = base['golpes']['pesado']
    g = {
        'modo': 'chaves',
        'nota': 'RC04 C3 (F1.4, experimental): P04 "apoios" + I01-alto (E02) + rampa do arranque (E03) + rebote e volta '
                'por baixo contra alvo IMÓVEL (E01); erro crava no chão. Poses no espaço P, geradas por '
                'art/src/rc04/f14/exporta.py (não editar à mão).',
        'empurrao': g2['empurrao'], 'giro': g2['giro'], 'estrela': g2['estrela'], 'ik_contato': g2['ik_contato'],
        # "guarda" (N+0 e +16) = pose viva da locomoção na Godot (como a C2); aqui = GUARDA
        'preparo': [[q, 'guarda' if n == 'N+0' else n, Pj(P)] for q, n, P in m['prep']], 'curvas_preparo': m['cprep'],
        'acerto': [[q, 'guarda' if n == '+16' else n, Pj(P)] for q, n, P in m['ac']], 'curvas_acerto': m['cac'],
        'erro': [[q, n, Pj(P)] for q, n, P in m['erro']], 'curvas_erro': m['cerro'],
        'pes_chaves': {'acerto': {k: pe_json(v) for k, v in m['pes_ac'].items()},
                       'erro': {k: pe_json(v) for k, v in m['pes_er'].items()}, 'arco': M.LEVANTA},
        'carga': {'P': Pj(m['carga']), 'q': 20, 'tremor': 0.9, 'residuo': [0.6, 0.3, 0.1]},
        'avanco': AVANCO,
        'ik_solta': 3,
        'alvo_borda': E.ALVO[0],   # borda do alvo de PROJETO (px à frente da raiz): alvo real mais perto → o corpo recua a diferença na volta
        'saida_controle': 5,
        'saida_giro_max': 25.0,   # °/quadro: teto do giro do cabo na saída para o controle (revisor F1.4: molinete na virada)
    }
    base['golpes']['pesado'] = g
    base['nota_rc04'] = ('RC04 F1.4 — C3 EXPERIMENTAL (laboratório). Igual à C2 exceto golpes.pesado (modo "chaves"). '
                         + base.get('nota_rc04', ''))
    saida = os.path.join(RAIZ, 'data', 'rigs', 'marretao_rc04c3.json')
    with open(saida, 'w') as f:
        json.dump(base, f, ensure_ascii=False, indent=1)
    print('ok', os.path.normpath(saida))
