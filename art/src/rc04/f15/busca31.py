#!/usr/bin/env python3
"""RC04 F1.5 — busca local (semente fixa) das chaves e do tempo da volta da C3.1 na réplica do rig.

Critérios FIXOS antes da busca (corte = penalidade grande; nota = o resto):
  corte  cabeça da marreta fora do alvo imóvel (com o avanço do motor devolvido): ≥ 6 px em +4…+9 (sem "novo golpe" ao
         cair rente à face; 2 px não se distinguem de um toque a 1x), ≥ 2 px no resto · nada abaixo do chão ·
         mãos nas pegas sem correção do rig (≤ 1 px) · mão a ≥ 12 px do ombro (braço não dobra até o batente) ·
         aceleração do cotovelo ≤ 18 px/q² (a da C3)
  nota   giro do cabo ≤ 28°/q · cotovelos, mãos e cabeça sem tranco (acelerações) · rebote +1…+3 ≤ 12°/q · giro sem solavanco ·
         PESO: a cabeça passa embaixo mais rápida do que sobe atrás, sem parar no meio do arco, e entra devagar na guarda ·
         viseira ≥ 50 %
         R01: caminho da cabeça a ≤ 6 px do da C3 · R02: menos giro acumulado e caminho da cabeça mais curto.
A busca não decide a escolha artística: o resultado é olhado em tira e vídeo.

  python3 art/src/rc04/f15/busca31.py R01|R02 [iterações]   → art/src/rc04/f15/busca31_<R>.json
"""
import json
import os
import random
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import c31  # noqa: E402

TEMPOS = {
    'A': {'reb': '+3', 'pux': '+5', 'cai': '+7', 'baixa': '+10', 'pas': '+13'},
    'D': {'reb': '+3', 'pux': '+6', 'cai': '+8', 'baixa': '+10', 'pas': '+13'},
    'C': {'reb': '+3', 'pux': '+5', 'cai': '+8', 'baixa': '+10', 'pas': '+13'},
}
ORDEM = ['reb', 'pux', 'cai', 'baixa', 'pas']


def nota(lin, r02=False):
    r = c31.resumo(lin)
    p = 0.0
    for l in lin[1:]:
        p += 100 * max(0.0, (6.0 if 4 <= l['j'] <= 9 else 2.0) - l['dentro']) + 100 * max(0.0, l['chao'] - 0.5) + 50 * max(0.0, l['corr'] - 1.0) \
            + 60 * max(0.0, 12.0 - l['mao_ombro'])
    p += 3 * max(0.0, r['giro_max'] - 28)
    p += sum(4 * max(0.0, abs(lin[j]['giro']) - 12) for j in (1, 2, 3))
    ac = [max(l['ac0'], l['ac1']) for l in lin[1:]]
    p += 3 * max(ac) + sum(max(0.0, a - 8.0) for a in ac) + 10 * max(0.0, max(ac) - 18.0)
    # mãos e cabeça sem tranco: aceleração do ponto médio das mãos e variação da velocidade da cabeça
    m = [(l['J']['pega1'] + l['J']['pega2']) / 2 for l in lin]
    p += sum(1.5 * max(0.0, abs(m[i] - 2 * m[i - 1] + m[i - 2]) - 8.0) for i in range(2, len(m)))
    p += sum(1.0 * max(0.0, abs(lin[i]['v_cab'] - lin[i - 1]['v_cab']) - 12.0) for i in range(2, len(lin)))
    p += 0.5 * r['acel_giro']
    # peso: a parte mais baixa da volta (cabeça mais baixa depois do +5) é a mais rápida; entra devagar na guarda
    j_b = max(range(5, 15), key=lambda j: lin[j]['J']['ferr_fim'].imag)
    v_b = max(lin[j]['v_cab'] for j in (j_b, j_b + 1))
    v_sobe = max(l['v_cab'] for l in lin[j_b + 2:])
    p += 2 * max(0.0, v_sobe - 0.85 * v_b)
    p += 2 * max(0.0, lin[16]['v_cab'] - 0.5 * lin[14]['v_cab']) + 2 * max(0.0, abs(lin[16]['giro']) - 10)
    p += 40 * max(0.0, 0.5 - r['vis'])
    # sem parada no meio do arco (+6…+14): a cabeça não freia a < 70 % dos dois vizinhos
    v = [l['v_cab'] for l in lin]
    p += sum(3 * max(0.0, 0.7 * min(v[i - 1], v[i + 1]) - v[i]) for i in range(6, 15))
    if r02:
        p += 0.3 * r["giro_tot"] + 0.1 * r["caminho"]
    else:   # R01 = o MESMO caminho da cabeça da C3 (+3…+16): desvio ≤ 6 px
        p += sum(5 * max(0.0, _desvio(l['J']['ferr_fim']) - 6.0) for l in lin[3:])
    return p


_C3_CAB = None


def _desvio(z):
    """Distância do ponto à polilinha da cabeça da marreta na C3 (+2…+16)."""
    global _C3_CAB
    if _C3_CAB is None:
        _C3_CAB = [l['J']['ferr_fim'] for l in c31.mede(c31.c3_seq())[2:]]
    best = 1e9
    for a, b in zip(_C3_CAB, _C3_CAB[1:]):
        ab = b - a
        t = 0.0 if abs(ab) < 1e-9 else max(0.0, min(1.0, ((z - a) * ab.conjugate()).real / abs(ab) ** 2))
        best = min(best, abs(z - (a + t * ab)))
    return best


# ---------------------------------------------------------------- vetores de busca
def x0(r):
    x = {'reb': list(c31.REB['reb']), 'reb_tronco': c31.REB['reb_tronco'], 'tempos': 'A',
         'vel': {n: [0.4, 0.4, 0.4] if n == 'reb' else [0.5, 1.0, 0.3] if n == 'pux' else [1.0, 1.0, 1.2]
                 if n == 'cai' else [1.0, 1.0, 1.3] if n == 'baixa' else [0.8, 0.8, 0.8] for n in ORDEM}}
    if r == 'R01':
        x['baixa'] = [10.6, -64.5, 84.2]
        x['cai'] = [-16.0, -59.1, 16.8]
        x['pas'] = [21.0, -61.5, 150.0]
        x['baixa_bacia'] = [9.2, -39.0]
    else:
        x['k'] = {kk: (list(v) if isinstance(v, list) else v) for kk, v in c31.R02_K.items()}
    return x


def monta(r, x):
    c31.REB['reb'] = list(x['reb'])
    c31.REB['reb_tronco'] = x['reb_tronco']
    cfg = {'tempos': TEMPOS[x['tempos']], 'vel': x['vel']}
    if r == 'R01':
        return c31.sequencia('R01', {kk: x[kk] for kk in ('baixa', 'cai', 'pas', 'baixa_bacia') if kk in x}, cfg)
    return c31.sequencia('R02', x['k'], cfg)


def muta(x, rng, r, fixa_reb=False):
    y = json.loads(json.dumps(x))
    n = rng.randint(1, 3)
    for _ in range(n):
        alvo = rng.random()
        if alvo < 0.15 and not fixa_reb:
            i = rng.randrange(3)
            y['reb'][i] += rng.gauss(0, 3.0 if i < 2 else 4.0)
        elif alvo < 0.2 and not fixa_reb:
            y['reb_tronco'] += rng.gauss(0, 2)
        elif alvo < 0.25:
            y['tempos'] = rng.choice(list(TEMPOS))
        elif alvo < 0.6:
            nk = rng.choice(ORDEM)
            pt = rng.randrange(3)
            if fixa_reb and nk == 'reb':
                continue
            y['vel'][nk][pt] = min(2.5, max(0.0, y['vel'][nk][pt] + rng.gauss(0, 0.2)))
        elif r == 'R01':   # mesmo caminho (nota: desvio da cabeça ≤ 6 px); "cai" ±6 px/±10°; baixa/pas/bacia = E03
            nk = rng.choice(['baixa', 'cai', 'pas', 'baixa_bacia'])
            y.setdefault('pas', [21.0, -61.5, 150.0])
            y.setdefault('baixa_bacia', [9.2, -39.0])
            i = rng.randrange(len(y[nk]))
            y[nk][i] += rng.gauss(0, 2.5 if i < 2 else 5.0)
            if nk == 'cai':
                c0 = [-16.0, -59.1, 16.8]
                lim = 10.0 if i == 2 else 6.0
                y[nk][i] = min(c0[i] + lim, max(c0[i] - lim, y[nk][i]))
        else:
            kk = rng.choice([k for k in y['k']])
            v = y['k'][kk]
            if isinstance(v, list):
                i = rng.randrange(len(v))
                v[i] += rng.gauss(0, 2.5 if (i < 2 or len(v) == 2) else 5.0)
            else:
                y['k'][kk] = v + rng.gauss(0, 2.0)
    return y


def busca(r, it=3000, semente=7, x=None, fixa_reb=False):
    rng = random.Random(semente)
    x = x or x0(r)
    best = nota(c31.mede(monta(r, x)), r == 'R02')
    for i in range(it):
        y = muta(x, rng, r, fixa_reb)
        try:
            s = nota(c31.mede(monta(r, y)), r == 'R02')
        except Exception:
            continue
        if s < best:
            x, best = y, s
    return x, best


if __name__ == '__main__':
    r = sys.argv[1]
    it = int(sys.argv[2]) if len(sys.argv) > 2 else 3000
    ini = None
    fixa = False
    saida = os.path.join(AQUI, 'busca31_%s.json' % r)
    if r == 'R02' and os.path.exists(os.path.join(AQUI, 'busca31_R01.json')):   # o rebote (E01) é o mesmo da R01
        x01 = json.load(open(os.path.join(AQUI, 'busca31_R01.json')))['x']
        ini = x0('R02')
        ini['reb'], ini['reb_tronco'] = x01['reb'], x01['reb_tronco']
        fixa = False   # R02 pode diminuir o rebote (menos giro acumulado)
    if os.path.exists(saida) and '--continua' in sys.argv:
        ini = json.load(open(saida))['x']
    melhor = None
    for sem in (7, 11, 23):
        x_, s_ = busca(r, it, sem, x=json.loads(json.dumps(ini)) if ini else None, fixa_reb=fixa)
        print('semente %d: nota %.1f' % (sem, s_))
        if melhor is None or s_ < melhor[1]:
            melhor = (x_, s_)
    x, s = melhor
    json.dump({'x': x, 'nota': s}, open(saida, 'w'), indent=1)
    c31.imprime(c31.mede(monta(r, x)), '%s (nota %.1f)' % (r, s))
