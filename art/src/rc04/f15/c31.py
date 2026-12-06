#!/usr/bin/env python3
"""RC04 F1.5 — C3.1 (experimental): a C3 da F1.4 com a SAÍDA DO CONGELAMENTO e a VOLTA refeitas. O preparo, o impacto
(I01-alto, face −17,5°), os apoios, a rampa do arranque e o relógio do motor são os da C3 (importados de
`../f14/c3.py`, intocados). Réplica Python do rig (mesma conta da Godot).

  R01 — o MESMO caminho da C3 (mesmas poses-chave da volta), com outro TEMPO: peso de ferramenta pesada (sai devagar do
        topo, cai acelerando, passa mais rápida embaixo, entra devagar na guarda) e sem o toque de +6.
  R02 — caminho mais ECONÔMICO: rebote menor, as mãos LIDERAM e ficam mais baixas (braços menos dobrados), a cabeça faz
        um arco único (cai rente ao alvo, passa por baixo, sobe atrás) — menos giro acumulado, sem parar no chão.
  Os dois: rebote espalhado em +1…+3 (E01), cotovelo de trás contínuo em +8…+10 (E03).

  python3 art/src/rc04/f15/c31.py [R01|R02|C3 ...]   → telemetria da volta no terminal (alvo imóvel de projeto)
"""
import math
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, '..', 'f14'))
import c3  # noqa: E402

E, T, M = c3.E, c3.T, c3.M
tau = c3.tau
_res = c3._res
GUARDA = c3.GUARDA


# ---------------------------------------------------------------- chaves da volta
def _pose(q8, d):
    """Pose de dados a partir de um dicionário curto (o que faltar vem do contato q8)."""
    p = {'bacia': d['bacia'], 'bgiro': d.get('bgiro', 0), 'lombar': d.get('lombar', 2), 'tronco': d['tronco'],
         'cab': d.get('cab', 0), 'ombro': d.get('ombro', [0, 0]), 'giro': d.get('giro', 0), 'maos': d['maos'],
         'pes': d['pes']}
    return _res(p)


def rebote(q8, k):
    """E01 — o quique depois do congelamento: a cabeça sobe pouco e recua sobre o alvo; as mãos descem e o tronco cede.
    Espalhado em +1…+3 (a C3 fazia 28° no +1)."""
    bx, by = q8['bacia']
    return _pose(q8, {'bacia': [bx - 2, by - 2], 'bgiro': q8.get('bgiro', 0), 'lombar': q8.get('lombar', 0) - 4,
                      'tronco': q8['tronco'] + k['reb_tronco'], 'cab': q8.get('cab', 0) + 6,
                      'ombro': q8.get('ombro', [0, 0]), 'giro': q8.get('giro', 0), 'maos': k['reb'],
                      'pes': {'t': [-17, 4, 0], 'f': [12, 0, 0]}})


def chaves_R01(q8, k=None):
    """R01: as poses da volta da C3 (mesmo caminho); o rebote é o do E01 (mais curto, em +3) e, se pedido, as mãos das
    poses "cai" (afasta a cabeça do canto do alvo: sem o toque de +6), "baixa" e "pas" (E03: mãos longe do ombro, o corpo
    recua embaixo) — k[nome] = mãos [x, y, cabo°]; k['baixa_bacia'] / k['cai_bacia'] = [x, y]."""
    v = dict((r, p) for r, p in c3.volta_e01(q8, {kk: k[kk] for kk in ('baixa', 'cai', 'pas', 'baixa_bacia', 'cai_bacia')
                                                  if kk in k} if k else None))
    t = c3.VOLTA['tempos']   # +2 reb · +4 pux · +7 cai · +10 baixa · +13 pas (C3)
    return {'reb': rebote(q8, REB), 'pux': v[t[1]], 'cai': v[t[2]], 'baixa': v[t[3]], 'pas': v[t[4]]}


REB = {'reb': [22.0, -47.0, -44.0], 'reb_tronco': -8.0}   # E01: rebote menor (C3: mãos [34,6, −35], cabo −53,7°)

# R01: o mesmo caminho, outro tempo. Topo do rebote em +3, puxada (topo) +5, cai +8, baixa (embaixo) +10, passa +13,
# guarda +16. Velocidades nas chaves (× a média dos trechos vizinhos): parte do topo devagar, cai acelerando, máxima
# embaixo, sobe freando, chega parada na guarda.
R01 = {'tempos': {'reb': '+3', 'pux': '+5', 'cai': '+8', 'baixa': '+10', 'pas': '+13'},
       'vel': {'reb': 0.35, 'pux': 0.15, 'cai': 1.35, 'baixa': 1.25, 'pas': 0.8}}


def chaves_R02(q8, k=None):
    """R02: rebote curto, mãos puxam para trás e BAIXO (o corpo recua sobre o pé de trás), a cabeça cai rente à face do
    alvo e segue num arco só por baixo e por trás até a guarda; as mãos fazem o contra-arco (lideram o cabo)."""
    k = dict(R02_K, **(k or {}))
    bx, by = q8['bacia']
    pux = _pose(q8, {'bacia': k['pux_bacia'], 'tronco': k['pux_tronco'], 'lombar': 2, 'cab': -10, 'ombro': [-1, 0],
                     'maos': k['pux'], 'pes': {'t': [-17, 0, 0], 'f': [12, -8, 0]}})
    cai = _pose(q8, {'bacia': k['cai_bacia'], 'tronco': k['cai_tronco'], 'lombar': 2, 'cab': -4, 'ombro': [-1, 0],
                     'maos': k['cai'], 'pes': {'t': [-17, 0, 0], 'f': [12, -3, 0]}})
    baixo = _pose(q8, {'bacia': k['baixo_bacia'], 'bgiro': 3, 'tronco': k['baixo_tronco'], 'lombar': 5, 'cab': 2,
                       'ombro': [1, 2], 'maos': k['baixo'], 'pes': {'t': [-17, 0, 0], 'f': [12, 0, 0]}})
    sobe = dict(T_mix(baixo, GUARDA, 0.55), maos=k['sobe'], pes={'t': [-9, 0, 0], 'f': [12, 0, 0]})
    return {'reb': rebote(q8, REB), 'pux': pux, 'cai': cai, 'baixa': baixo, 'pas': _res(sobe)}


def T_mix(a, b, u):
    return c3.T_mix(a, b, u)


R02_K = {'pux': [-6.0, -47.0, -47.0], 'pux_bacia': [-10.0, -38], 'pux_tronco': -6.0,
         'cai': [-16.0, -50.0, 12.0], 'cai_bacia': [-11.0, -39], 'cai_tronco': 4.0,
         'baixo': [8.0, -62.0, 92.0], 'baixo_bacia': [6.0, -37], 'baixo_tronco': 10.0,
         'sobe': [14.0, -57.0, 160.0]}
R02 = {'tempos': {'reb': '+3', 'pux': '+5', 'cai': '+8', 'baixa': '+10', 'pas': '+13'},
       'vel': {'reb': 0.35, 'pux': 0.2, 'cai': 1.3, 'baixa': 1.3, 'pas': 0.8}}


# ---------------------------------------------------------------- curvas: perfil de velocidade nas chaves
def _medida(A, B, parte):
    if parte == 0:
        return abs(B['pel'] - A['pel'])
    if parte == 1:
        return abs(B['piv'] - A['piv'])
    return abs(c3._desenrola(A['ang'], B['ang']) - A['ang'])


def perfil(tempos, Ps, vel, parte):
    """Curvas Hermite 'h:a:b' por trecho com a velocidade em cada chave = vel[k] × a média dos trechos vizinhos
    (vel = 0 → parado na chave). a, b ≤ 3 (sem passar da chave). parte: 0 corpo (bacia), 1 mãos (pivô), 2 giro do cabo."""
    n = len(Ps) - 1
    h = [float(tempos[i + 1] - tempos[i]) for i in range(n)]
    d = [_medida(Ps[i], Ps[i + 1], parte) / h[i] for i in range(n)]
    v = []
    for k in range(n + 1):
        viz = [d[i] for i in (k - 1, k) if 0 <= i < n]
        v.append(vel[k] * sum(viz) / len(viz))
    out = []
    for i in range(n):
        if d[i] < 1e-6:
            out.append('suave')
            continue
        a, b = min(v[i] / d[i], 3.0), min(v[i + 1] / d[i], 3.0)
        out.append('h:%.3f:%.3f' % (a, b))
    return out


def _v(cfg, n, parte):
    x = cfg['vel'][n]
    return x[parte] if isinstance(x, (list, tuple)) else x


def sequencia(volta='R01', k=None, cfg=None):
    """C3.1: o preparo e o contato da C3 + rebote E01 + volta R01/R02 (chaves e tempos), pés da C3."""
    base = c3.sequencia()                       # C3 inteira (preparo com E02/E03, pés do preparo)
    q8 = c3.base_p04(c3.V_ALTO)[7]
    cfg = cfg or (R01 if volta == 'R01' else R02)
    ch_v = chaves_R01(q8, k) if volta == 'R01' else chaves_R02(q8, k)
    tempos = cfg['tempos']
    pre = [(r, q) for r, q in base.ch if r.startswith('N+') or r == '+0']
    ordem = ['reb', 'pux', 'cai', 'baixa', 'pas']
    ch = pre + [(tempos[n], ch_v[n]) for n in ordem] + [('+16', GUARDA)]
    curvas = {kk: vv for kk, vv in base.curvas.items() if kk[0].startswith('N+')}
    extra = {'t': [(tau('+16'), -9.0, 0.0, 0.0)], 'f': [(tau('+13'), 12.0, 0.0, 0.0), (tau('+16'), 9.0, 0.0, 0.0)]}
    sq = c3.Seq('C3.1 ' + volta, ch, curvas, extra)
    # preparo: as mesmas chaves avançadas da rampa (E03 da F1.4) e os pés do preparo da C3
    for i, (t, r, P) in enumerate(sq.Ps):
        for t2, r2, P2 in base.Ps:
            if r2 == r and r.startswith('N+'):
                sq.Ps[i] = (t2, r2, P2)
    c3.pes_preparo(sq)
    # depois do contato: perfil de velocidade por parte (corpo, mãos, giro do cabo) nas chaves
    rots = ['+0'] + [tempos[n] for n in ordem] + ['+16']
    cad = [(t, P) for t, r, P in sq.Ps if r in rots]
    ts = [t for t, _ in cad]
    Pv = [P for _, P in cad]
    cv = []
    for parte in (0, 1, 2):
        vel = [REB_V0] + [_v(cfg, n, parte) for n in ordem] + [0.0]
        cv.append(perfil(ts, Pv, vel, parte))
    for i, (r0, r1) in enumerate(zip(rots, rots[1:])):
        sq.curvas[(r0, r1)] = (cv[0][i], cv[1][i], cv[2][i])
    return sq


REB_V0 = 1.25   # velocidade de saída do rebote (× a média do trecho +0 → reb): quique sem tranco


# ---------------------------------------------------------------- medidas (alvo imóvel de projeto + avanço do motor)
def mede(sq, nome=''):
    """Por quadro (+0…+16): giro do cabo, velocidade da cabeça, cotovelos, mão–ombro, cabeça no alvo (com o avanço do
    motor que o corpo devolve, como em f14/exporta.verifica) e no chão."""
    sys.path.insert(0, os.path.join(AQUI, '..', 'f14'))
    import exporta as X
    lin = []
    ant = ant2 = None
    for j in range(0, 17):
        J = sq.quadro(tau('+%d' % j))
        s_ = X.lunge(j) * (1.0 - X.w_avanco('acerto', j))
        dentro = min(T.dist_caixa(c - s_, E.ALVO) for c in E._cantos(J['ferr_fim'], J['ferr_dir']))
        chao = max(0.0, max(c.imag for c in E._cantos(J['ferr_fim'], J['ferr_dir'])))
        ang = math.degrees(math.atan2(J['ferr_dir'].imag, J['ferr_dir'].real))
        d_m = min(abs(J['pega2'] - J['ombro_t']), abs(J['pega1'] - J['ombro_f']))
        lin.append(dict(j=j, ang=ang, J=J, dentro=dentro, chao=chao, mao_ombro=d_m, corr=J.get('corr', 0.0),
                        vis=M.L.viseira_visivel(J)))
    for i, l in enumerate(lin):
        if i == 0:
            l.update(giro=0.0, v_cab=0.0, vc0=0.0, vc1=0.0, ac0=0.0, ac1=0.0)
            continue
        a = l['ang'] - lin[i - 1]['ang']
        while a > 180:
            a -= 360
        while a < -180:
            a += 360
        l['giro'] = a
        l['v_cab'] = abs(l['J']['ferr_fim'] - lin[i - 1]['J']['ferr_fim'])
        for c in (0, 1):
            k = 'cot%d' % c
            l['vc%d' % c] = abs(l['J'][k] - lin[i - 1]['J'][k])
            l['ac%d' % c] = abs(l['J'][k] - 2 * lin[i - 1]['J'][k] + lin[i - 2]['J'][k]) if i > 1 else 0.0
    return lin


def resumo(lin):
    giro_tot = sum(abs(l['giro']) for l in lin[1:])
    return dict(giro_max=max(abs(l['giro']) for l in lin[1:]), giro_tot=giro_tot,
                acel_giro=max(abs(lin[i]['giro'] - lin[i - 1]['giro']) for i in range(2, len(lin))),
                caminho=sum(l['v_cab'] for l in lin[1:]), v_max=max(l['v_cab'] for l in lin[1:]),
                dentro=min(l['dentro'] for l in lin[1:]), chao=max(l['chao'] for l in lin[1:]),
                ac0=max(l['ac0'] for l in lin), ac1=max(l['ac1'] for l in lin), vc0=max(l['vc0'] for l in lin),
                mao_ombro=min(l['mao_ombro'] for l in lin[1:]), corr=max(l['corr'] for l in lin[1:]),
                vis=min(l['vis'] for l in lin[1:]))


def imprime(lin, nome):
    print('==', nome)
    print('  j   cabo°  giro  v_cab  dentro  chão  vc0  ac0  vc1  ac1  mão-omb  corr  vis')
    for l in lin:
        print('%3d %7.1f %5.1f %6.1f %7.1f %5.1f %4.1f %4.1f %4.1f %4.1f %6.1f %5.1f %4.2f' % (
            l['j'], l['ang'], l['giro'], l['v_cab'], l['dentro'], l['chao'], l['vc0'], l['ac0'], l['vc1'], l['ac1'],
            l['mao_ombro'], l['corr'], l['vis']))
    r = resumo(lin)
    print('  giro máx %.1f°/q · giro total %.0f° · var. giro %.1f°/q² · caminho da cabeça %.0f px (máx %.1f px/q) · '
          'dentro do alvo %.1f · chão %.1f · cotovelo acel. %.1f/%.1f px/q² · mão–ombro mín %.1f · correção %.1f · '
          'viseira mín %.2f' % (r['giro_max'], r['giro_tot'], r['acel_giro'], r['caminho'], r['v_max'], r['dentro'],
                                r['chao'], r['ac0'], r['ac1'], r['mao_ombro'], r['corr'], r['vis']))


def c3_seq():
    return c3.sequencia()


if __name__ == '__main__':
    for nome in (sys.argv[1:] or ['C3', 'R01', 'R02']):
        sq = c3_seq() if nome == 'C3' else sequencia(nome)
        imprime(mede(sq), nome)
