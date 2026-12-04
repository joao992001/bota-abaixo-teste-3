#!/usr/bin/env python3
"""RC04 F1.3 — variantes de IMPACTO I01 / I02 / I03 (réplica do rig; nada entra no jogo).

Procedimento (o mesmo para todas): face fixa num ângulo, primeiro toque no topo do alvo (62 px, nunca movido);
busca aleatória SEMEADA (8 × 6000 poses, sementes 0…7) em bacia (x, y), tronco, lombar/tronco, ombros, pés (x e
calcanhar de trás) e ponto de contato; só entram poses que o rig monta SEM correção e que passam nos critérios de
leitura (viseira ≥ 85 % visível, olhar ≤ 25°, equilíbrio ≥ 4 px, cabo ≥ 6 px da cabeça). Nota (só para ordenar):
tronco inclinado + bacia baixa + braços estendidos + viseira + olhar.

  I01 — geometria oficial, família 'mãos na frente do peito' com a face mais plana que essa família permite (−17,5°)
  I02 — geometria oficial, contato frontal (−7,5°): mãos na altura do topo da cabeça
  I03 — mesma busca, mesmos ângulos, em CÓPIAS com UM parâmetro mudado (B+ braços, C− cabo, P+ pegas)

  python3 art/src/rc04/f13/variantes.py   → art/src/rc04/f13/variantes.json
"""
import json
import os
import random
import sys
from multiprocessing import Pool

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import lab13 as L  # noqa: E402
import impacto as I  # noqa: E402

E = L.E
ANGULOS = {'I01': -17.5, 'I02': -7.5}
CAMPOS = ['by', 'tronco', 'lombar_k', 'bx', 'px', 'a', 'ombro_x', 'ombro_y', 'calcanhar_t', 'pe_f', 'pe_t']


def monta(v):
    by, tr, lk, bx, px, a, o0, o1, heel, fx, tx = v
    return {'bacia': [bx, by], 'bgiro': round(tr * 0.16, 2), 'lombar': round(tr * lk, 2), 'tronco': tr, 'cab': 0,
            'ombro': [o0, o1], 'giro': 2, 'marreta': L.golpe_topo(px, a), 'pes': {'t': [tx, heel, 0], 'f': [fx, 0, 0]}}


def avalia(v):
    """Pose completa (cabeça virada para o ponto de contato) + medidas, ou None se o rig corrige ou a leitura falha."""
    p = monta(v)
    J = E.junta(p)
    if J['corr'] > 0.3 or J['avisos']:
        return None
    pt = L.ponto_toque(J)
    p['cab'] = round(I.olhar_cab(J, pt, v[1]), 1)
    J = E.junta(p)
    if J['corr'] > 0.3 or J['avisos']:
        return None
    m = L.medidas(J, pt)
    vis = L.viseira_visivel(J)
    if m['olhar'] > 25 or m['equilibrio'] < 4 or m['cabo_cabeca'] < 6 or vis < 0.85:
        return None
    return p, J, m, vis


def nota(v, J, m, vis):
    return min(v[1], 50) / 50 + (v[0] + 28) * 0.06 + J['ext'][1] * 0.5 + J['ext'][0] * 0.3 + 0.3 * vis - m['olhar'] / 80


def tarefa(args):
    """(geometria, ângulo, semente[, (pé de trás x, pé da frente x) fixos]) → [(nota, v)] das poses aprovadas."""
    g, a, seed = args[:3]
    fixos = args[3] if len(args) > 3 else None
    random.seed(seed)
    res = []
    with L.geometria(g):
        for _ in range(6000):
            v = [random.choice(range(-36, -27)), random.choice(range(25, 56, 5)), random.choice((0.6, 0.7, 0.8, 0.9, 1.0)),
                 random.choice(range(-6, 9, 2)), random.choice(range(50, 63, 2)), a, random.choice((0, 1, 2, 3)),
                 random.choice((-4, -2, 0, 2, 4)), random.choice((0, 4, 8, 12)), random.choice((14, 16, 18, 20)),
                 random.choice((-20, -17, -14))]
            if fixos:
                v[10], v[9] = fixos
            r = avalia(v)
            if r is not None:
                p, J, m, vis = r
                res.append([round(nota(v, J, m, vis), 3), v])
    return g, a, res


def medir(g, v):
    with L.geometria(g):
        p, J, m, vis = avalia(v)
        return {'pose': p, 'v': v, 'bracos_tf': [round(J['ext'][0], 2), round(J['ext'][1], 2)],
                'equilibrio': round(m['equilibrio'], 1), 'olhar': round(m['olhar'], 1), 'viseira': round(vis, 2),
                'face_graus': round(m['face_graus'], 1), 'maos_y': round(m['maos_y'], 1), 'bacia_y': v[0],
                'tronco': v[1], 'lider_canto_px': round(abs(E.FE['cabeca'][0] * __import__('math').sin(
                    __import__('math').radians(v[5]))), 1)}


if __name__ == '__main__':
    trabalhos = [(g, a, s) for g in L.GEOMETRIAS for a in sorted(set(ANGULOS.values()) | {-5.0}) for s in range(8)]
    with Pool(4) as pl:
        brutos = pl.map(tarefa, trabalhos)
    melhor = {}
    for g, a, res in brutos:
        for n, v in res:
            k = (g, a)
            if k not in melhor or n > melhor[k][0]:
                melhor[k] = (n, v)
    saida = {'campos': CAMPOS, 'angulos': ANGULOS, 'geometrias': {g: L.GEOMETRIAS[g][0] for g in L.GEOMETRIAS},
             'viaveis': {}, 'melhor': {}}
    for g, a, res in brutos:
        saida['viaveis'].setdefault(g, {}).setdefault(str(a), 0)
        saida['viaveis'][g][str(a)] += len(res)
    for (g, a), (n, v) in sorted(melhor.items()):
        d = medir(g, v)
        d['nota'] = n
        saida['melhor'].setdefault(g, {})[str(a)] = d
    json.dump(saida, open(os.path.join(AQUI, 'variantes.json'), 'w'), indent=1)
    for g in L.GEOMETRIAS:
        for a in sorted(set(ANGULOS.values()) | {-5.0}):
            d = saida['melhor'].get(g, {}).get(str(a))
            n = saida['viaveis'][g][str(a)]
            print(g, a, n, 'nenhuma' if d is None else (d['nota'], d['v'], d['bracos_tf'], d['viseira'], d['equilibrio']))
