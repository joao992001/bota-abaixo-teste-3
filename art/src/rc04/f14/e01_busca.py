#!/usr/bin/env python3
"""RC04 F1.4 · E01 — busca dos parâmetros da volta contra o alvo IMÓVEL (rebote → puxa → cai → baixa → passa → guarda).
Os CRITÉRIOS de rejeição são cortes (cabeça da marreta dentro do alvo ou do chão, face > 28 px/quadro, cotovelo > 40°/quadro,
pivô corrigido, centro de massa fora da base com um pé só); a nota só ordena o que passa (aceleração suave da face e
MENOS recuo das mãos). A escolha final é visual (tiras e vídeo), não da nota.

  python3 art/src/rc04/f14/e01_busca.py [tempos]   → art/src/rc04/f14/e01.json
"""
import json
import os
import random
import sys
from multiprocessing import Pool

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import c3  # noqa: E402

TEMPOS = {'A': ['+2', '+4', '+6', '+9', '+12'], 'B': ['+2', '+4', '+7', '+10', '+12'], 'C': ['+2', '+5', '+7', '+10', '+13']}


def custo(k):
    try:
        sq = c3.sequencia(k=k)
        lin = c3.M.mede([(t, sq.quadro(t)) for t in [24] + list(range(c3.tau('+0'), c3.tau('+16') + 1))])
    except Exception:
        return 1e9, None
    pen = 0.0
    suave = 0.0
    vs = []
    for l in lin[2:]:
        v = float(l['face_desloc_px'] or 0)
        vs.append(v)
        pen += 1000 * l['marreta_dentro_alvo_px'] + 200 * l['marreta_abaixo_chao_px']
        pen += 50 * max(0.0, v - 28) + 10 * max(0.0, float(l['salto_cotovelo_graus'] or 0) - 40)
        pen += 100 * max(0.0, l['pivo_corrigido_px'] - 0.3)
        m = l['margem_cm_px']
        if l['apoio'] != 'dois pés':
            pen += 20 * max(0.0, -m)
        else:
            pen += 5 * max(0.0, -m)
    for a, b in zip(vs, vs[1:]):
        suave += (b - a) ** 2
    # o cabo passa pela horizontal (à frente) BAIXO, perto do quadril, e em no máximo 1 quadro: sem "estocada" no alvo
    horiz = [l for l in lin[2:] if abs(float(l['cabo_graus'])) < 22]
    pen += 15 * max(0, len(horiz) - 1)
    for l in horiz:
        pen += 2.0 * max(0.0, -44.0 - l['face_y'])
    sobe = -(lin[3]['face_y'] - lin[0]['face_y'])      # +2 em relação ao contato (px para cima)
    pen += 20 * max(0.0, 6 - sobe) + 20 * max(0.0, sobe - 12)
    recuo = -min(k['pux'][0], k['cai'][0])
    return pen + 0.02 * suave + 0.3 * recuo, (pen, round(suave), recuo, round(sobe, 1))


def aleatorio(rng, tempos):
    u = rng.uniform
    return {'reb': [u(6, 18), u(-74, -58), u(-40, -24)], 'reb_tronco': u(-14, -2),
            'pux': [u(-12, 10), u(-60, -42), u(-70, -35)], 'pux_bacia': [u(-11, -3), -38], 'pux_tronco': u(-4, 10),
            'cai': [u(-26, -8), u(-60, -38), u(5, 45)], 'cai_bacia': [u(-10, -2), -39],
            'baixa': [u(0, 12), u(-66, -56), u(66, 88)], 'baixa_bacia': [u(0, 7), -39],
            'pas': [u(0, 8), u(-70, -62), 150.0], 'tempos': tempos}


def vizinho(rng, k, esc):
    q = json.loads(json.dumps(k))
    for nome in ('reb', 'pux', 'cai', 'baixa', 'pas'):
        for i in range(2 if nome == 'pas' else 3):
            q[nome][i] += rng.gauss(0, esc * (3.0 if i < 2 else 4.0))
    for nome in ('pux_bacia', 'cai_bacia', 'baixa_bacia'):
        q[nome][0] += rng.gauss(0, esc * 1.5)
    for nome in ('reb_tronco', 'pux_tronco'):
        q[nome] += rng.gauss(0, esc * 2)
    return q


def tarefa(args):
    seed, tempos = args
    rng = random.Random(seed)
    melhor = (1e18, None, None)
    for _ in range(1500):
        k = aleatorio(rng, tempos)
        c, info = custo(k)
        if c < melhor[0]:
            melhor = (c, k, info)
    c0, k0, i0 = melhor
    for it in range(1500):   # refino local
        esc = 1.0 if it < 700 else 0.4
        k = vizinho(rng, k0, esc)
        c, info = custo(k)
        if c < c0:
            c0, k0, i0 = c, k, info
    return c0, k0, i0


if __name__ == '__main__':
    tset = sys.argv[1:] or list(TEMPOS)
    trab = [(s, TEMPOS[t]) for t in tset for s in range(4)]
    with Pool(4) as pl:
        res = pl.map(tarefa, trab)
    res.sort(key=lambda r: r[0])
    for c, k, info in res[:8]:
        print(round(c, 1), info, k['tempos'])
    json.dump({'melhores': [[c, k, info] for c, k, info in res]}, open(os.path.join(AQUI, 'e01.json'), 'w'), indent=1)
