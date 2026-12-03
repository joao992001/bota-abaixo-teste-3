#!/usr/bin/env python3
"""RC04 — poses da marretada PESADA do Marretão (fonte da trilha em data/rigs/marretao_rc04.json).

Cada pose é escrita no espaço visível (ver trilha.py). Quadros = os do MOTOR (controller.json, medidos no lab):
  preparo  N+0 … N+20 (a pose de N+20 = ARMADA = pose de CARGA, presa enquanto segura o botão)
  chicote  3 quadros antes do acerto (N+21, N+22, N+23 no toque; soltura, +1, +2 na carga) — sem interpolação
  contato  quadro do try_attack (N+24): face da marreta encostada no alvo (IK de contato); o hitstop congela ESTA imagem
  acerto   quadros depois do congelamento (controle volta em N+43)
  erro     quadros depois do quadro do acerto (a marreta vai ao chão; controle volta em N+58)

Uso: python3 art/src/rc04/poses_pesado.py   (grava o bloco golpes.pesado do marretao_rc04.json)
"""
import json
import os

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..'))
ARQ = os.path.join(RAIZ, 'data/rigs/marretao_rc04.json')

# guarda medida no motor (locomoção parada): marreta no ombro, cabeça atrás
P = {
    'guarda':   {'bacia': [0, -41], 'tronco': 0, 'cab': 0, 'marreta': [-36, -81, -145]},
    # B1 intenção (N+3): o peso cai no pé de trás — a bacia desce e recua, os joelhos dobram; as mãos sobem e a cabeça
    # da marreta FICA (atraso de 1–2 quadros)
    'intencao': {'bacia': [-4, -37], 'bgiro': -4, 'lombar': 2, 'tronco': 2, 'cab': 0, 'ombro': [-1, 1],
                 'marreta': [-38, -83, -153]},
    # B2 carregamento (N+11): a marreta sobe por trás da cabeça; o corpo começa a se esticar para cima e para trás
    'sobe':     {'bacia': [-6, -39], 'bgiro': -7, 'lombar': -8, 'tronco': -12, 'cab': 8, 'ombro': [-1, -2], 'giro': -1,
                 'marreta': [-40, -104, -136]},
    # ARMADA (N+20 = pose de carga): alta e vertical — peso atrás, peito arqueado, mãos acima da cabeça, marreta em pé
    'armada':   {'bacia': [-7, -39], 'bgiro': -9, 'lombar': -14, 'tronco': -22, 'cab': 14, 'ombro': [-1, -3], 'giro': -2,
                 'marreta': [-31, -128, -113]},
    # CARGA no máximo (0,8 s): mais funda e mais torta (a mistura armada → carga segue a carga do motor)
    'carga':    {'bacia': [-9, -38], 'bgiro': -11, 'lombar': -17, 'tronco': -27, 'cab': 17, 'ombro': [-2, -3], 'giro': -3,
                 'marreta': [-38, -124, -120]},
    # B3 chicote: bacia → peito → braços → marreta (a cabeça da marreta chega por último, espaçamento crescente)
    'c3':       {'bacia': [-1, -37], 'bgiro': -3, 'lombar': -6, 'tronco': -12, 'cab': 9, 'ombro': [0, -3], 'giro': -1,
                 'marreta': [-35.5, -129, -112]},
    'c2':       {'bacia': [6, -33], 'bgiro': 4, 'lombar': 6, 'tronco': 10, 'cab': 0, 'ombro': [2, -2], 'giro': 1,
                 'marreta': [-4.5, -130, -98]},
    'c1':       {'bacia': [10, -30], 'bgiro': 7, 'lombar': 15, 'tronco': 26, 'cab': -8, 'ombro': [3, 0], 'giro': 2,
                 'marreta': [34.5, -122.5, -73]},
    # B4 contato: corpo no ponto mais baixo e à frente; uma linha do pé de trás à cabeça da marreta
    'contato':  {'bacia': [12, -29], 'bgiro': 8, 'lombar': 20, 'tronco': 35, 'cab': -14, 'ombro': [3, 2], 'giro': 3,
                 'marreta': [64, -83, -24]},
    # B5a acerto: rebote curto, o corpo sobe e a marreta volta ao ombro por cima
    'rebote':   {'bacia': [11, -30.5], 'bgiro': 7, 'lombar': 17, 'tronco': 30, 'cab': -11, 'ombro': [2, 1], 'giro': 2,
                 'marreta': [57, -97, -40]},
    'assenta':  {'bacia': [4, -37], 'bgiro': 2, 'lombar': 6, 'tronco': 10, 'cab': -3, 'ombro': [1, -1],
                 'marreta': [22, -120, -94]},
    # B5b erro: passa do ponto do alvo, crava no chão, alavanca com esforço, ergue
    'passa':    {'bacia': [13, -28], 'bgiro': 8, 'lombar': 22, 'tronco': 40, 'cab': -15, 'ombro': [3, 2], 'giro': 3,
                 'marreta': [72, -60, -2]},
    'chao':     {'bacia': [14, -26], 'bgiro': 9, 'lombar': 26, 'tronco': 50, 'cab': -18, 'ombro': [3, 3], 'giro': 3,
                 'marreta': [74, -14, 37]},
    'cravada':  {'bacia': [14, -25.5], 'bgiro': 9, 'lombar': 27, 'tronco': 52, 'cab': -15, 'ombro': [3, 4], 'giro': 3,
                 'marreta': [74, -14, 35]},
    'alavanca': {'bacia': [6, -30], 'bgiro': 3, 'lombar': 20, 'tronco': 34, 'cab': -6, 'ombro': [1, 2],
                 'marreta': [50, -38, -6]},
    'ergue':    {'bacia': [-1, -38], 'bgiro': -3, 'lombar': 0, 'tronco': 2, 'cab': 3, 'ombro': [0, -1],
                 'marreta': [-12, -106, -118]},
}


TRILHA = {
    'modo': 'trilha',
    'nota': ('RC04: pose por quadro no espaço visível (art/src/rc04/poses_pesado.py gera este bloco). Relógio = motor. '
             'guarda = pose viva da locomoção. IK só fecha contatos (mãos, pés, face no alvo).'),
    'empurrao': [460, -220], 'giro': 6.0,
    'estrela': {'raio': 17},
    'poses': {k: v for k, v in P.items() if k != 'guarda'},
    'preparo': [[0, 'guarda', 'linear'], [3, 'intencao', 'solta'], [11, 'sobe', 'suave'], [20, 'armada', 'segura']],
    'carga': {'pose': 'carga', 's': 0.8, 'tremor': 0.9},
    'chicote': ['c3', 'c2', 'c1'],
    'contato': 'contato',
    'contato_erro': 'passa',
    'acerto': [[0, 'contato', 'linear'], [3, 'rebote', 'solta'], [8, 'assenta', 'suave'], [16, 'guarda', 'suave']],
    'erro': [[0, 'passa', 'linear'], [1, 'chao', 'linear'], [10, 'cravada', 'linear'], [20, 'alavanca', 'suave'],
             [28, 'ergue', 'suave'], [36, 'guarda', 'suave']],
    # passos: [pé ('t' = de trás, 'f' = da frente), quadro de início, quadro de chegada, x de destino (relativo à raiz)].
    # Quadros: preparo 0–20, chicote 21–23, contato 24, depois 24 + j (acerto/erro). Base abre para a marretada
    # (pé de trás recua: linha reta do pé de trás à marreta no contato) e fecha na volta à guarda.
    'pes': {'inicio': [-9, 9],
            'preparo': [['t', 2, 8, -19], ['f', 6, 12, 13]],
            'acerto': [['t', 33, 39, -9], ['f', 36, 41, 9]],
            'erro': [['t', 50, 56, -9], ['f', 54, 59, 9]]},
    # IK de contato: giro da marreta em torno das mãos (±max_graus); se não basta, o corpo acima dos pés recua/avança
    # (o menor deslocamento que encosta a face: alvo perto → recua, longe → avança). Fração por quadro do chicote.
    # Avanço > passo_se_avanco px: o pé da frente dá um passo do mesmo tamanho no chicote (alcance do motor ≈ 100 px).
    'ik_contato': {'max_graus': 30, 'recuo_max': 30, 'avanco_max': 30, 'passo_se_avanco': 6, 'fracao': [0.0, 0.35, 0.7, 1.0]},
}


# ---------------------------------------------------------------- C2 (RC04 F1.1): SÓ O TEMPO muda (mesmas poses de C)
# Parecer do usuário (2026-12-03): sem a pausa no alto (N+16–N+20 parado em C) e descida em 5–6 quadros, contato em N+24.
# Preparo: a marreta sobe ACELERANDO até "sobe" e desacelera até o topo em N+18 (um quadro quase parado, como um pêndulo).
# Descida: a cabeça da marreta percorre armada → c2 → c1 → contato com o parâmetro s = comprimento do caminho da cabeça;
# o quadro k de F mostra s = (k/F)^p, com p = 1,2 + (p6 − 1,2)·(F − 2)/4 (F = quadros até o contato: 6 no toque; na
# carga ou soltura tardia são menos e o mesmo caminho fica mais rápido). Segurando o botão o topo espera (carga).
PREPARO_C2 = [[0, 'guarda', 'linear'], [3, 'intencao', 'solta'], [10, 'sobe', 'acelera'], [18, 'armada', 'solta']]
CHAVES_C2 = ['armada', 'c2', 'c1', 'contato']
ARQ_C2 = os.path.join(RAIZ, 'data/rigs/marretao_rc04c2.json')


def s_das_chaves(chaves=CHAVES_C2):
    """Posição s (0–1) de cada chave pelo comprimento do caminho da cabeça da marreta (réplica do rig)."""
    import math
    import sys
    sys.path.insert(0, os.path.dirname(__file__))
    import trilha as T
    Ps = [T.para_P(P[n]) for n in chaves]

    def cab(Q):
        return Q['piv'] + complex(math.cos(Q['ang']), math.sin(Q['ang'])) * T.FE['comp']
    L = [0.0]
    for a, b in zip(Ps, Ps[1:]):
        comp, ant = 0.0, cab(a)
        for i in range(1, 101):
            h = cab(T.mistura(a, b, i / 100))
            comp, ant = comp + abs(h - ant), h
        L.append(L[-1] + comp)
    return [[n, round(x / L[-1], 4)] for n, x in zip(chaves, L)]


def trilha_c2():
    t = json.loads(json.dumps(TRILHA))
    t['nota'] = ('RC04 C2: as MESMAS poses de C; muda só o tempo (preparo sem pausa no alto, descida em 6 quadros com '
                 'aceleração crescente). Gerado por art/src/rc04/poses_pesado.py.')
    t['preparo'] = PREPARO_C2
    t['descida'] = {'chaves': s_das_chaves(), 'quadros': 6, 'p6': 2.5}
    return t


def grava():
    d = json.load(open(ARQ))
    d['nota_rc04'] = 'RC04 C: igual à RC03b (marretao.json) exceto golpes.pesado = TRILHA. A RC03b segue intocada.'
    d['golpes']['pesado'] = TRILHA
    txt = json.dumps(d, ensure_ascii=False, indent=1)
    open(ARQ, 'w').write(txt + '\n')
    d['nota_rc04'] = 'RC04 C2: igual à C (marretao_rc04.json) exceto o TEMPO do golpes.pesado (preparo e descida).'
    d['golpes']['pesado'] = trilha_c2()
    open(ARQ_C2, 'w').write(json.dumps(d, ensure_ascii=False, indent=1) + '\n')


if __name__ == '__main__':
    grava()
    print('ok', ARQ, ARQ_C2)
