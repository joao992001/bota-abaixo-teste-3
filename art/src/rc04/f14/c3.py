#!/usr/bin/env python3
"""RC04 F1.4 — C3 (experimental): P04 "apoios" + I01-alto (E02) + rampa do arranque (E03) + rebote/volta contra alvo
IMÓVEL (E01). Réplica Python do rig (mesma conta da Godot, `../trilha.py`); as chaves deste arquivo são exportadas para
`data/rigs/marretao_rc04c3.json` (modo "chaves") e o motor as executa no relógio do golpe do MOTOR.

Relógio (igual à F1.3): N+q no preparo (acerto em N+24); depois do congelamento, +k (guarda em +16 = N+51 com 11
quadros congelados). Curvas por PARTE: corpo, ferramenta (posição) e, opcional, o giro do cabo.

  python3 art/src/rc04/f14/c3.py [mede]   → telemetria no terminal
"""
import json
import math
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, '..', 'f13'))
sys.path.insert(0, os.path.join(AQUI, '..', 'f12'))
sys.path.insert(0, AQUI)
import microtestes as M  # noqa: E402
import p04 as P4  # noqa: E402
import variantes as V  # noqa: E402

E, T, L = M.E, M.T, M.L
tau, rotulo = M.tau, M.rotulo
V_ALTO = [-37, 35, 0.6, -4, 62, -17.5, 3, 4, 8, 12, -17]     # E02: I01-alto escolhido (mãos 11,5 px abaixo do topo)


def _res(p):
    q, r = E.resolve(dict(p))
    q, r2 = E.resolve(q)
    return q


def impacto(v=V_ALTO):
    return V.avalia(v)[0]


# ---------------------------------------------------------------- chaves
def base_p04(v_imp=None):
    """Momentos 1–10 da P04 "apoios" com o impacto dado (None = I01 da F1.3)."""
    if v_imp is None:
        seq, _ = P4.chaves('apoios')
        return seq
    q8 = impacto(v_imp)
    r5 = _res(P4.momento5('apoios'))
    q6 = P4.momento6('apoios', r5, q8)
    r6 = _res(q6)
    q7 = P4.momento7('apoios', r6, q8, r5)
    q9 = P4.momento9(q8, 'apoios')
    brutas = [P4._p03(0), P4._p03(1), P4._p03(2), P4.momento4(), P4.momento5('apoios'), q6, q7, q8, q9,
              P4.momento10('apoios')]
    return [_res(p) for p in brutas]


GUARDA = dict(M.GUARDA, pes=M.PES_GUARDA)


def volta_e01(q8, k=None):
    """E01 — o alvo é IMÓVEL: a marreta bate, QUICA (a cabeça sobe e volta um pouco), o corpo cede para trás (o peso vai
    para o pé de trás, a ponta da frente sobe) e puxa a cabeça para FORA da borda da frente do alvo; só então ela cai,
    girando no sentido do golpe, baixa à frente, e volta à guarda por baixo/pelo quadril.
    k: parâmetros (dicionário) para os testes; None = os escolhidos."""
    k = dict(VOLTA, **(k or {}))
    bx, by = q8['bacia']
    tr = q8['tronco']
    reb = {'bacia': [bx - 2, by - 2], 'bgiro': q8.get('bgiro', 0), 'lombar': q8.get('lombar', 0) - 4, 'tronco': tr + k['reb_tronco'],
           'cab': q8.get('cab', 0) + 6, 'ombro': q8.get('ombro', [0, 0]), 'giro': q8.get('giro', 0),
           'maos': k['reb'], 'pes': {'t': [-17, 4, 0], 'f': [12, 0, 0]}}
    pux = {'bacia': k['pux_bacia'], 'bgiro': 0, 'lombar': 2, 'tronco': k['pux_tronco'], 'cab': -12, 'ombro': [-1, 0],
           'giro': 0, 'maos': k['pux'], 'pes': {'t': [-17, 0, 0], 'f': [12, -9, 0]}}
    cai = {'bacia': k['cai_bacia'], 'bgiro': 0, 'lombar': 2, 'tronco': 3, 'cab': -6, 'ombro': [-1, 0], 'giro': 0,
           'maos': k['cai'], 'pes': {'t': [-17, 0, 0], 'f': [12, -4, 0]}}
    baixa = {'bacia': k['baixa_bacia'], 'bgiro': 2, 'lombar': 4, 'tronco': 6, 'cab': 4, 'ombro': [1, 2], 'giro': 0,
             'maos': k['baixa'], 'pes': {'t': [-17, 0, 0], 'f': [12, 0, 0]}}
    pas = dict(T_mix(baixa, GUARDA, 0.5), maos=k['pas'], pes={'t': [-9, 0, 0], 'f': [12, 0, 0]})
    t = k['tempos']
    return [(t[0], _res(reb)), (t[1], _res(pux)), (t[2], _res(cai)), (t[3], _res(baixa)), (t[4], _res(pas))]


VOLTA = {'reb': [34.6, -35.0, -53.7], 'reb_tronco': -10.9, 'pux': [-4.5, -44.9, -49.9], 'pux_bacia': [-8.9, -38], 'pux_tronco': -7.8, 'cai': [-16.0, -59.1, 16.8], 'cai_bacia': [-10.2, -39], 'baixa': [10.6, -64.5, 84.2], 'baixa_bacia': [9.2, -39], 'pas': [21.0, -61.5, 150.0], 'tempos': ['+2', '+4', '+7', '+10', '+13']}   # E01: k0 de e01.json (tempos B; F1.4 no motor: passagem em +13)


def T_mix(a, b, u):
    return P4._mix(a, b, u)


CURVAS_P04 = dict(M.CURVAS)
PUXA = {'piv_a': 2.0, 'giro_b': 0.8}   # F1.4 no motor: curva do trecho topo (+4) → cai (+7)
CURVAS_E01 = {('+0', '+2'): ('solta', 'solta'), ('+2', '+4'): ('suave', 'suave')}   # rebote e topo; de +4 à guarda: fluxo()


def _desenrola(a0, a1):
    while a1 - a0 > math.pi:
        a1 -= 2 * math.pi
    while a1 - a0 < -math.pi:
        a1 += 2 * math.pi
    return a1


def fluxo(tempos, Ps, v0=0.0, v1=0.0):
    """Curvas Hermite 'h:a:b' (corpo, ferramenta) para uma cadeia de chaves SEM parar nas chaves do meio: a velocidade
    em cada chave interna é a média harmônica ponderada dos trechos vizinhos (Fritsch–Carlson: monótona, sem passar da
    chave) e zero onde o movimento inverte; v0/v1 = velocidades nas pontas (0 = parte/chega parado).
    Medidas: corpo = deslocamento da bacia (vetor, inversão pelo produto escalar); ferramenta = ângulo do cabo."""
    n = len(Ps) - 1
    h = [float(tempos[i + 1] - tempos[i]) for i in range(n)]
    out = [['', ''] for _ in range(n)]
    for parte in (0, 1):
        if parte == 0:
            dv = [Ps[i + 1]['pel'] - Ps[i]['pel'] for i in range(n)]
            m = [abs(v) for v in dv]
            inverte = [(dv[i - 1].real * dv[i].real + dv[i - 1].imag * dv[i].imag) < 0 for i in range(1, n)]
        else:
            da = [_desenrola(Ps[i]['ang'], Ps[i + 1]['ang']) - Ps[i]['ang'] for i in range(n)]
            m = [abs(v) for v in da]
            inverte = [da[i - 1] * da[i] < 0 for i in range(1, n)]
        d = [m[i] / h[i] for i in range(n)]
        v = [v0] + [0.0] * (n - 1) + [v1]
        for k in range(1, n):
            if inverte[k - 1] or d[k - 1] < 1e-6 or d[k] < 1e-6:
                continue
            w1, w2 = 2 * h[k] + h[k - 1], h[k] + 2 * h[k - 1]
            v[k] = (w1 + w2) / (w1 / d[k - 1] + w2 / d[k])
        for i in range(n):
            if d[i] < 1e-6:
                out[i][parte] = 'suave'
                continue
            a, b = min(v[i] / d[i], 3.0), min(v[i + 1] / d[i], 3.0)
            out[i][parte] = 'h:%.3f:%.3f' % (a, b)
    return [tuple(c) for c in out]


class Seq(M.Proposta):
    """Chaves [(rótulo, pose)] no relógio do motor + curvas por parte {(r0, r1): (corpo, ferramenta[, giro])}."""
    def __init__(self, nome, chaves, curvas, pes_extra=None):
        self.nome = nome
        self.ch = sorted(chaves, key=lambda rq: tau(rq[0]))
        self.Ps = [(tau(r), r, M._P(q)) for r, q in self.ch]
        self.curvas = curvas
        self.pes = M._pes_chaves(self.ch, pes_extra or {})

    def quadro(self, t):
        salva = M.CURVAS
        M.CURVAS = self.curvas
        try:
            return M.Proposta.quadro(self, t)
        finally:
            M.CURVAS = salva


def sequencia(v_imp=V_ALTO, e01=True, e03=True, k=None):
    s = base_p04(v_imp)
    rot = ['N+0', 'N+3', 'N+10', 'N+16', 'N+20', 'N+22', 'N+23', 'N+24']
    ch = list(zip(rot, s[:8])) + [('+0', s[7])]
    curvas = dict(CURVAS_P04)
    if e01:
        ch += volta_e01(s[7], k)
        curvas.update(CURVAS_E01)
        extra = {'t': [(tau('+16'), -9.0, 0.0, 0.0)], 'f': [(tau('+13'), 12.0, 0.0, 0.0), (tau('+16'), 9.0, 0.0, 0.0)]}
    else:
        ch += [('+3', s[8]), ('+8', s[9])]
        g12 = _res(P4.passagem_guarda(s[9]))
        g12['_sem_pes'] = True
        ch += [('+12', g12)]
        extra = {'f': [(tau('+11'), float(s[9]['pes']['f'][0]), 0.0, 0.0), (tau('+15'), 9.0, 0.0, 0.0)]}
    ch.append(('+16', GUARDA))
    if e03:
        curvas[('N+16', 'N+20')] = RAMPA['curva16']
    sq = Seq('C3', ch, curvas, extra)
    if e01:   # da volta (topo do rebote, +4) até a guarda: velocidade contínua nas chaves
        rv = ['+4'] + VOLTA['tempos'][2:] + ['+16']
        cad = [(t, P) for t, r, P in sq.Ps if r in rv]
        for (r0, r1), cv in zip(zip(rv, rv[1:]), fluxo([t for t, _ in cad], [P for _, P in cad])):
            sq.curvas[(r0, r1)] = cv
        # topo → cai: as mãos PUXAM o cabo logo no topo (pivô sai rápido) e a cabeça cai girando (giro parte do zero);
        # sem isso a cabeça passa rente demais e entra 2,3 px no alvo imóvel em +6. A chave +7 mantém a velocidade do giro.
        r0, r1, r2 = rv[0], rv[1], rv[2]
        cb = sq.curvas[(r0, r1)][0]
        sq.curvas[(r0, r1)] = (cb, 'h:%.2f:%.2f' % (PUXA['piv_a'], PUXA['giro_b']), 'h:0:%.2f' % PUXA['giro_b'])
        cb2, cf2 = sq.curvas[(r1, r2)][:2]
        sq.curvas[(r1, r2)] = (cb2, 'h:%.2f:%s' % (PUXA['giro_b'], cf2.split(':')[2]))
    if e01 and e03:
        pes_preparo(sq)
    if e03:
        rampa(sq)
    return sq


def pes_preparo(sq):
    """C3 (motor, F1.4): na P04 os DOIS pés mudavam de lugar no N+0→N+3 (os dois no ar = pulinho). Agora um de cada
    vez: o de trás recua N+0→N+6 (−9 → −17) e só então o da frente ajusta N+6→N+10 (9 → 12)."""
    for k, novo in (('t', [(0, -9.0, 0.0, 0.0), (6, -17.0, 0.0, 0.0), (10, -17.0, 0.0, 0.0)]),
                    ('f', [(0, 9.0, 0.0, 0.0), (6, 9.0, 0.0, 0.0), (10, 12.0, 0.0, 0.0)])):
        sq.pes[k] = novo + [e for e in sq.pes[k] if e[0] > 10]
    return sq


# E03 — a pose do N+20 avança 22 % (ferramenta) / 10 % (corpo) no caminho N+20→N+22 e a do N+22 avança 10 % para o
# N+23; o corpo sai "suave" do N+16. Face: 0,8 · 2,7 · 4,8 · 7,4 · 11,8 · 18,5 · 27,1 · 38,9 px/quadro (N+17…N+24),
# aceleração crescente 1,9 · 2,1 · 2,6 · 4,4 · 6,6 · 8,7 · 11,8 (antes: 2,8 → 13,9, salto de 11 px/quadro em 1 quadro).
RAMPA = {'curva16': ('suave', 'acelera'), 'avancos': [('N+22', 0.10, 0.10), ('N+20', 0.10, 0.22)]}


def _avanca(sq, rot, fb, ff):
    """Leva a chave `rot` uma fração do caminho até a chave seguinte (corpo fb, ferramenta ff), no espaço P."""
    rs = [r for _, r, _ in sq.Ps]
    i = rs.index(rot)
    t0, r0, A = sq.Ps[i]
    B = sq.Ps[i + 1][2]
    P = T.mistura(A, B, fb)
    Pf = T.mistura(A, B, ff)
    P['piv'], P['ang'] = Pf['piv'], Pf['ang']
    sq.Ps[i] = (t0, r0, P)


def rampa(sq):
    for rot, fb, ff in RAMPA['avancos']:      # N+22 primeiro (o N+20 mistura com o N+22 já avançado)
        _avanca(sq, rot, fb, ff)
    return sq


def mede(seq, t0=0, t1=None):
    t1 = tau('+16') if t1 is None else t1
    return M.mede([(t, seq.quadro(t)) for t in range(t0, t1 + 1)])


if __name__ == '__main__':
    cfg = {'C3': {}} if 'so' in sys.argv else {'P04 apoios (F1.3)': dict(v_imp=None, e01=False, e03=False), 'C3': {}}
    for nome, kw in cfg.items():
        sq = sequencia(**kw)
        print('==', nome)
        for l in mede(sq):
            if l['tau'] < 16 or 25 <= l['tau'] <= 35:
                continue
            print('%-11s v %5s cabo %6s cot %5s dentro %4s chão %4s corr %4s apoio %-18s cm %5s vis %s' % (
                l['quadro'].replace('acerto ', ''), l['face_desloc_px'], l['cabo_graus'], l['salto_cotovelo_graus'],
                l['marreta_dentro_alvo_px'], l['marreta_abaixo_chao_px'], l['pivo_corrigido_px'], l['apoio'],
                l['margem_cm_px'], l['viseira']))


def tira(seqs, ts, saida, k=1.6, tecnico=False):
    """Tira de quadros: uma linha por sequência {nome: Seq}, um quadro (tau) por coluna."""
    cw, ch = 140, 150
    W, H = int(cw * k), int(ch * k)
    tela = M.BR.Tela(110 + W * len(ts), 30 + H * len(seqs), fundo=E.FUNDO)
    for c, t in enumerate(ts):
        M.PR._texto(tela, 110 + c * W + W / 2, 8, rotulo(t).replace('acerto ', ''), 13, cor=(0x8a, 0x91, 0x9c), ancora='ma')
    for r, (n, sq) in enumerate(seqs.items()):
        M.PR._texto(tela, 8, 30 + r * H + H / 2, n, 15, negrito=True, ancora='lm')
        for c, t in enumerate(ts):
            J = sq.quadro(t)
            ox, oy = 110 + c * W + 58 * k, 30 + (r + 1) * H - 12 * k
            E.celula(tela, ox, oy, k, J)
            if tecnico:
                pc = M.BR.Pincel(tela, ox, oy, k)
                pc.esqueleto(J)
    tela.final().save(saida)
    return saida
