#!/usr/bin/env python3
"""DV08 / MA02 V2.0 — dados do rig do jogo (data/rigs/marretao_ma02.json) a partir do rig_ma02.json da direção de arte.

O que vem da MA02 (fonte, sem mudar): peças, larguras em jogo, pivôs e âncoras UV, ordem de camadas, montagem neutra e
guarda. O que este script DERIVA da montagem neutra (para o rig poder mexer as peças mantendo a anatomia):
  - offsets peça→peça no referencial da peça-mãe (pelve→tronco, pescoço→pescoço/lenço/cabeça, bota→sola);
  - comprimento de repouso das fitas (arco da Bézier neutra) e a curvatura (bow, skew) de cada membro na guarda;
  - a marreta da guarda no referencial do peito (meio dos ombros) e o ângulo das mãos fechadas em relação ao cabo.
As POSES de animação (corrida, salto, golpes, esquivas, reações) são escritas aqui (POSES) no mesmo formato da guarda;
BP01/BP02/BP03 são a referência de intenção (não quadros obrigatórios). Unidades: px de jogo, origem nos pés, olhando
para a direita, y para baixo, ângulos em graus no sentido horário (o mesmo da Godot e da MA02).
Uso: python3 art/src/ma02/monta_ma02.py   (verifica a guarda e grava o JSON)
"""
import json
import math
import os

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.abspath(os.path.join(AQUI, '../../..'))
FONTE = os.path.join(AQUI, 'fonte', 'MA02')
SAIDA = os.path.join(RAIZ, 'data/rigs/marretao_ma02.json')
MAN = os.path.join(RAIZ, 'game/assets/robo/ma02/manifesto.json')


def rot(v, a_deg):
    a = math.radians(a_deg)
    c, s = math.cos(a), math.sin(a)
    return (v[0] * c - v[1] * s, v[0] * s + v[1] * c)


def add(a, b):
    return (a[0] + b[0], a[1] + b[1])


def sub(a, b):
    return (a[0] - b[0], a[1] - b[1])


def r4(v):
    return [round(v[0], 4), round(v[1], 4)]


class Peca:
    def __init__(self, cod, larg, piv, asp):
        self.cod, self.larg, self.piv, self.asp = cod, larg, piv, asp

    def loc(self, uv):
        """UV da textura → ponto local da peça (px de jogo, pivô na origem, sem giro)."""
        return ((uv[0] - self.piv[0]) * self.larg, (uv[1] - self.piv[1]) * self.larg * self.asp)


def bez_len(p0, c, p2, n=200):
    L, prev = 0.0, p0
    for i in range(1, n + 1):
        t = i / n
        q = ((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * c[0] + t * t * p2[0], (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * c[1] + t * t * p2[1])
        L += math.dist(prev, q)
        prev = q
    return L


# lado para onde cada membro dobra (referencial do rig, olhando para a direita): braços para baixo/trás, perna de trás
# para trás e perna da frente para a frente (pernas arqueadas da MA02). O rig acha o lado de forma CONTÍNUA (sem virar).
PREF = {'braco_perto': (-0.5, 1.0), 'braco_longe': (-0.5, 1.0), 'perna_perto': (-1.0, 0.0), 'perna_longe': (1.0, 0.0)}


def curva(p0, c, p2, pref):
    """Bézier (p0, c, p2) → (bow, skew): c = meio + u·skew·d + n·bow·d·sinal(n·pref), u = (p2-p0)/d, n = (-u.y, u.x).
    bow > 0 = dobra para o lado preferido do membro."""
    p0, c, p2 = tuple(p0), tuple(c), tuple(p2)
    d = math.dist(p0, p2)
    u = ((p2[0] - p0[0]) / d, (p2[1] - p0[1]) / d)
    n = (-u[1], u[0])
    sg = 1.0 if n[0] * pref[0] + n[1] * pref[1] >= 0 else -1.0
    m = ((p0[0] + p2[0]) / 2, (p0[1] + p2[1]) / 2)
    o = sub(c, m)
    return [round(sg * (o[0] * n[0] + o[1] * n[1]) / d, 4), round((o[0] * u[0] + o[1] * u[1]) / d, 4)]


def curvas(parts):
    nomes = {'braco_perto': 'braco_proximo', 'braco_longe': 'braco_distante', 'perna_perto': 'perna_proxima', 'perna_longe': 'perna_distante'}
    return {k: curva(*parts[v]['bezier_game'], PREF[k]) for k, v in nomes.items()}


# ─────────────── POSES (intenção: BP01/BP02/BP03; formato = o da guarda derivada) ───────────────
# bacia: pivô da pelve · ab: giro da pelve · tronco: giro do tronco sobre a pelve · cabeca: giro da cabeça sobre o tronco
# m_pos: pivô da marreta em relação ao PEITO (meio dos ombros) · m_ang: ângulo do cabo (−35 = guarda; 0 = cabeça à frente)
# pes: solas [perto (atrás), longe (à frente)] · pe_ang: + = calcanhar sobe (na ponta do pé), − = ponta sobe · maos: "pega" (fechada no cabo) | "aberta" | "punho" (livre)
# livre: punho livre em relação ao ombro · curva: {membro: [bow, skew]} · rosto: normal|piscar|esforco|susto|vitoria|eliminado
# contato: {face: impact_lower|impact_upper|frente, alvo: [x, y]} (a face vai ao alvo no quadro do acerto do motor)
# atras: marreta desenhada atrás do corpo · antena: giro extra da antena sobre a cabeça
POSES = {
    'corrida': {'bacia': [6, -25], 'ab': 8, 'tronco': 20, 'cabeca': -14, 'm_pos': [24, 2], 'm_ang': -58,
                'pes': [[-22, -7], [24, 0]], 'pe_ang': [-30, 0], 'rosto': 'esforco', 'antena': -24},
    # freada (BP: corpo para trás, pé da frente travando; a marreta segue para a frente pela inércia)
    'freada': {'bacia': [-6, -21], 'ab': -10, 'tronco': -22, 'cabeca': 16, 'm_pos': [18, 4], 'm_ang': 4,
               'pes': [[-18, 0], [26, 0]], 'pe_ang': [0, -20], 'rosto': 'susto', 'antena': 26},
    'agacha': {'bacia': [0, -20.5], 'ab': 0, 'tronco': 14, 'cabeca': -6, 'm_pos': [8, 6], 'm_ang': -20,
               'pes': [[-13, 0], [17, 0]], 'rosto': 'normal'},
    # salto (BP01-P04..P06): AGACHA enrolado (antecipação, 1º instante) → ESTICA subindo → abre no ápice → cai com as
    # pernas buscando o chão e a marreta erguida → amortece fundo
    'impulso': {'bacia': [2, -16], 'ab': 6, 'tronco': 26, 'cabeca': -16, 'm_pos': [20, 14], 'm_ang': -20,
                'pes': [[-14, 0], [16, 0]], 'pe_ang': [0, 0], 'rosto': 'esforco', 'antena': -26},
    'sobe': {'bacia': [0, -31], 'ab': -6, 'tronco': 8, 'cabeca': -14, 'm_pos': [22, -22], 'm_ang': -72,
             'pes': [[-15, -9], [13, -17]], 'pe_ang': [34, -8], 'rosto': 'esforco', 'antena': 30},
    'topo': {'bacia': [0, -31], 'ab': -2, 'tronco': 0, 'cabeca': -6, 'm_pos': [24, -18], 'm_ang': -66,
             'pes': [[-19, -10], [19, -14]], 'pe_ang': [22, 10], 'rosto': 'normal', 'antena': 6},
    'cai': {'bacia': [0, -31], 'ab': 4, 'tronco': -8, 'cabeca': 12, 'm_pos': [22, -26], 'm_ang': -86,
            'pes': [[-11, -6], [15, -3]], 'pe_ang': [10, 16], 'rosto': 'susto', 'antena': -30},
    'aterrissa': {'bacia': [0, -15], 'ab': 4, 'tronco': 30, 'cabeca': -18, 'm_pos': [20, 18], 'm_ang': -6,
                  'pes': [[-19, 0], [24, 0]], 'rosto': 'esforco', 'antena': -34},
    # pulo duplo: ENCOLHE abraçado à marreta (joelhos no peito) enquanto o corpo dá uma cambalhota para a frente
    'pulo2': {'bacia': [0, -38], 'ab': 10, 'tronco': 34, 'cabeca': -18, 'm_pos': [8, -2], 'm_ang': -140,
              'pes': [[-4, -20], [10, -18]], 'pe_ang': [-50, -30], 'rosto': 'esforco', 'antena': -40},
    # golpe rápido (BP02-P01..P03): puxa a marreta para trás/cima, varre horizontal, volta
    # rápido (LAB01): enrola o tronco para trás em 3 quadros, ESTOCA com o quadril à frente e o pé da frente avançado,
    # a marreta continua a varrida depois do contato (rec) e volta
    'rapido_prep': {'bacia': [-4, -22], 'ab': -10, 'tronco': -16, 'cabeca': 10, 'm_pos': [-4, 14], 'm_ang': -168,
                    'pes': [[-17, 0], [18, 0]], 'rosto': 'esforco', 'antena': 18, 'ss': 0.04},
    'rapido_hit': {'bacia': [8, -21], 'ab': 10, 'tronco': 26, 'cabeca': -12, 'm_pos': [16, 2], 'm_ang': 0,
                   'pes': [[-22, 0], [29, 0]], 'rosto': 'esforco', 'antena': -22, 'ss': -0.04,
                   'contato': {'face': 'frente', 'alvo': [62, -36]}},
    'rapido_rec': {'bacia': [5, -22], 'ab': 6, 'tronco': 18, 'cabeca': -2, 'm_pos': [14, 10], 'm_ang': 34,
                   'pes': [[-18, 0], [25, 0]], 'rosto': 'normal', 'antena': -8},
    # combo: 2º golpe = varrida de baixo para cima (revés); 3º = pancada de cima para baixo
    'rapido2_prep': {'bacia': [3, -19], 'ab': 8, 'tronco': 26, 'cabeca': -10, 'ss': -0.05, 'm_pos': [6, 12], 'm_ang': 62,
                     'pes': [[-15, 0], [21, 0]], 'rosto': 'esforco'},
    'rapido2_hit': {'bacia': [6, -27], 'ab': -4, 'tronco': -8, 'cabeca': -16, 'ss': 0.05, 'm_pos': [16, -6], 'm_ang': -28,
                    'pes': [[-15, 0], [23, 0]], 'rosto': 'esforco', 'antena': 14,
                    'contato': {'face': 'frente', 'alvo': [60, -46]}},
    'rapido3_prep': {'bacia': [-2, -25.5], 'ab': -4, 'tronco': -14, 'cabeca': 8, 'm_pos': [-28, -22], 'm_ang': -122,
                     'pes': [[-15, 0], [20, 0]], 'atras': True, 'rosto': 'esforco', 'antena': 16},
    'rapido3_hit': {'bacia': [7, -19], 'ab': 10, 'tronco': 34, 'cabeca': -16, 'ss': -0.06, 'm_pos': [16, 8], 'm_ang': 14,
                    'pes': [[-16, 0], [24, 0]], 'rosto': 'esforco', 'antena': -20,
                    'contato': {'face': 'impact_lower', 'alvo': [58, -14]}},
    'rapido_cima_prep': {'bacia': [0, -23], 'ab': 0, 'tronco': 10, 'cabeca': 0, 'm_pos': [10, 8], 'm_ang': 30,
                         'rosto': 'esforco'},
    'rapido_cima_hit': {'bacia': [1, -28], 'ab': 0, 'tronco': -8, 'cabeca': -12, 'm_pos': [24, -26], 'm_ang': -108,
                        'rosto': 'esforco', 'antena': 20, 'contato': {'face': 'frente', 'alvo': [16, -94]}},
    'rapido_baixo_hit': {'bacia': [2, -27], 'ab': 2, 'tronco': 24, 'cabeca': -10, 'm_pos': [6, 12], 'm_ang': 80,
                         'pes': [[-10, -6], [12, -8]], 'rosto': 'esforco', 'contato': {'face': 'frente', 'alvo': [10, 18]}},
    # golpe pesado (BP02-P04..P06): antecipação curta, ergue a marreta atrás da cabeça (corpo arqueado), desce com o
    # corpo inteiro, impacto baixo à frente com os dois pés plantados, recuperação cansada
    # pesado (LAB01, BP02): MERGULHA com a marreta baixa à frente (pegar impulso) → ARQUEIA para trás, corpo alto e
    # esticado, cabeça jogada para trás, marreta pesando atrás da cabeça → desce acelerando com o quadril na frente →
    # IMPACTO baixo e largo, corpo achatado → a marreta fica cravada, o corpo quica e só então volta
    'pesado_ante': {'bacia': [4, -18], 'ab': 8, 'tronco': 24, 'cabeca': -12, 'm_pos': [16, 6], 'm_ang': 4,
                    'pes': [[-17, 0], [22, 0]], 'rosto': 'esforco', 'antena': -16, 'ss': -0.07},
    'pesado_prep': {'bacia': [-6, -27], 'ab': -14, 'tronco': -34, 'cabeca': 18, 'm_pos': [-30, -30], 'm_ang': -142,
                    'pes': [[-18, 0], [19, 0]], 'pe_ang': [0, -14], 'atras': True, 'rosto': 'esforco', 'antena': 32,
                    'ss': 0.08},
    'pesado_desce': {'bacia': [4, -22], 'ab': 8, 'tronco': 20, 'cabeca': -12, 'm_pos': [30, -16], 'm_ang': -36,
                     'pes': [[-19, 0], [25, 0]], 'rosto': 'esforco', 'antena': -14, 'ss': 0.03},
    'pesado_hit': {'bacia': [8, -16], 'ab': 12, 'tronco': 40, 'cabeca': -22, 'm_pos': [18, 16], 'm_ang': 8,
                   'pes': [[-21, 0], [28, 0]], 'rosto': 'esforco', 'antena': -36, 'ss': -0.1,
                   'contato': {'face': 'impact_lower', 'alvo': [60, 0]}},
    'pesado_rec': {'bacia': [0, -22], 'ab': 0, 'tronco': 8, 'cabeca': 8, 'm_pos': [18, 8], 'm_ang': 34,
                   'pes': [[-19, 0], [24, 0]], 'rosto': 'esforco', 'antena': 24, 'ss': 0.06, 'giro': -6},
    # LAB02 · pesado: AP01 ganha a subida da marreta pela frente (ergue) e a continuação com DESEQUILÍBRIO (a marreta fica
    # cravada no chão e puxa o corpo: pé de trás sai do chão), depois rebote para trás (rec) e assenta (fim)
    'ap1_ergue': {'bacia': [0, -25], 'ab': -2, 'tronco': 2, 'cabeca': 6, 'm_pos': [12, -22], 'm_ang': -92,
                  'pes': [[-17, 0], [20, 0]], 'rosto': 'esforco', 'antena': 18, 'ss': 0.05},
    'pesado_seg': {'bacia': [13, -16], 'ab': 16, 'tronco': 52, 'cabeca': -14, 'm_pos': [18, 16], 'm_ang': 14,
                   'pes': [[-8, -3], [28, 0]], 'pe_ang': [34, 0], 'rosto': 'susto', 'antena': -40, 'ss': -0.05, 'giro': 10,
                   'contato': {'face': 'impact_lower', 'alvo': [64, 2]}},
    'pesado_fim': {'bacia': [2, -23], 'ab': 0, 'tronco': 12, 'cabeca': -4, 'm_pos': [16, 8], 'm_ang': -22,
                   'pes': [[-12, 0], [20, 0]], 'rosto': 'normal', 'antena': -6},
    # AP02 · preparo CIRCULAR: a marreta cai à frente, passa por baixo para trás, sobe atrás da cabeça (corpo gira e
    # arqueia, balança no calcanhar) e desce pela frente — volta completa (≈300°) antes do impacto
    'ap2_a': {'bacia': [7, -17], 'ab': 10, 'tronco': 34, 'cabeca': -20, 'm_pos': [18, 4], 'm_ang': 58,
              'pes': [[-18, 0], [24, 0]], 'rosto': 'esforco', 'antena': -24, 'ss': -0.08, 'giro': 7},
    'ap2_b': {'bacia': [-6, -17], 'ab': -2, 'tronco': 10, 'cabeca': 18, 'm_pos': [-16, 4], 'm_ang': 150,
              'pes': [[-20, 0], [21, 0]], 'atras': True, 'rosto': 'esforco', 'antena': 20, 'ss': -0.06, 'giro': -8},
    'ap2_c': {'bacia': [-8, -28], 'ab': -16, 'tronco': -30, 'cabeca': 24, 'm_pos': [-28, -8], 'm_ang': 205,
              'pes': [[-18, 0], [19, 0]], 'pe_ang': [0, -26], 'atras': True, 'rosto': 'esforco', 'antena': 36, 'ss': 0.1,
              'giro': -14},
    # LAB02 · três leves com silhuetas e trajetórias próprias (sequência do motor: combo 0, 1, 2)
    # AL01 VARREDURA: marreta engatilhada atrás e baixa, tronco torcido para trás → varre por baixo até a frente com o peso
    # passando para o pé da frente → continua subindo e o tronco passa do ponto
    'al1_prep': {'bacia': [-6, -22], 'ab': -10, 'tronco': -12, 'cabeca': 10, 'm_pos': [-20, 12], 'm_ang': 160,
                 'pes': [[-16, 0], [18, 0]], 'atras': True, 'rosto': 'esforco', 'antena': 20, 'ss': 0.03, 'giro': -4},
    'al1_hit': {'bacia': [8, -21], 'ab': 10, 'tronco': 22, 'cabeca': -12, 'm_pos': [16, 2], 'm_ang': 0,
                'pes': [[-20, 0], [27, 0]], 'rosto': 'esforco', 'antena': -24, 'ss': -0.04,
                'contato': {'face': 'frente', 'alvo': [62, -36]}},
    'al1_seg': {'bacia': [10, -21], 'ab': 12, 'tronco': 30, 'cabeca': -4, 'm_pos': [14, -12], 'm_ang': -62,
                'pes': [[-21, 0], [27, 0]], 'rosto': 'esforco', 'antena': -10, 'giro': 5},
    'al1_fim': {'bacia': [1, -23], 'ab': 0, 'tronco': 8, 'cabeca': 4, 'm_pos': [12, -15], 'm_ang': -84,
                'pes': [[-18, 0], [24, 0]], 'rosto': 'normal', 'antena': 12},
    # AL02 RETORNO: aproveita a marreta alta do AL01, sobe por cima do ombro e corta na diagonal para baixo; o quadril
    # RECUA enquanto o tronco dobra (compensa); a cabeça vai por conta própria (olha o alvo, depois levanta)
    'al2_prep': {'bacia': [-7, -24], 'ab': -8, 'tronco': -6, 'cabeca': 14, 'm_pos': [6, -22], 'm_ang': -112,
                 'pes': [[-17, 0], [22, 0]], 'rosto': 'esforco', 'antena': 22, 'ss': 0.05, 'giro': -3},
    'al2_hit': {'bacia': [-2, -21], 'ab': 6, 'tronco': 30, 'cabeca': -4, 'm_pos': [18, 8], 'm_ang': 34,
                'pes': [[-18, 0], [24, 0]], 'rosto': 'esforco', 'antena': -20, 'ss': -0.05,
                'contato': {'face': 'impact_lower', 'alvo': [58, -20]}},
    'al2_seg': {'bacia': [-3, -20], 'ab': 8, 'tronco': 34, 'cabeca': -18, 'm_pos': [14, 6], 'm_ang': 58,
                'pes': [[-18, 0], [24, 0]], 'rosto': 'esforco', 'antena': -6, 'giro': 3},
    'al2_fim': {'bacia': [1, -18], 'ab': 8, 'tronco': 28, 'cabeca': -12, 'm_pos': [14, 6], 'm_ang': 64,
                'pes': [[-17, 0], [21, 0]], 'rosto': 'esforco', 'antena': -16, 'ss': -0.04},
    # AL03 FINALIZAÇÃO ASCENDENTE: comprime fundo com a marreta para baixo → explode para cima (gancho), as pernas
    # empurram até os pés quase saírem do chão → pose final com a marreta no alto → cai de volta amassando
    'al3_prep': {'bacia': [2, -14], 'ab': 10, 'tronco': 32, 'cabeca': -14, 'm_pos': [12, 6], 'm_ang': 78,
                 'pes': [[-17, 0], [19, 0]], 'rosto': 'esforco', 'antena': -30, 'ss': -0.1},
    'al3_hit': {'bacia': [6, -30], 'ab': -8, 'tronco': -8, 'cabeca': -18, 'm_pos': [20, -14], 'm_ang': -10,
                'pes': [[-14, 0], [20, 0]], 'pe_ang': [28, 10], 'rosto': 'esforco', 'antena': 26, 'ss': 0.1,
                'contato': {'face': 'impact_upper', 'alvo': [58, -50]}},
    'al3_seg': {'bacia': [4, -32], 'ab': -10, 'tronco': -16, 'cabeca': -24, 'm_pos': [12, -34], 'm_ang': -100,
                'pes': [[-13, 0], [19, 0]], 'pe_ang': [32, 18], 'rosto': 'vitoria', 'antena': 34, 'ss': 0.16, 'giro': -3},
    'al3_fim': {'bacia': [3, -19], 'ab': 4, 'tronco': 18, 'cabeca': -2, 'm_pos': [18, 4], 'm_ang': -30,
                'pes': [[-16, 0], [22, 0]], 'rosto': 'esforco', 'antena': -16, 'ss': -0.08},
    'pesado_cima_hit': {'bacia': [1, -28], 'ab': -4, 'tronco': -14, 'cabeca': -14, 'm_pos': [24, -28], 'm_ang': -112,
                        'rosto': 'esforco', 'antena': 22, 'contato': {'face': 'frente', 'alvo': [14, -98]}},
    # esquivas (BP03-P01/P02): mergulho rasante com a marreta arrastada atrás; no ar, encolhe abraçado à marreta
    'esquiva': {'bacia': [-2, -17.5], 'ab': 10, 'tronco': 46, 'cabeca': -26, 'm_pos': [-26, 14], 'm_ang': 176,
                'pes': [[-28, 0], [14, 0]], 'pe_ang': [26, 0], 'atras': True, 'rosto': 'normal', 'antena': -34, 'ss': -0.12},
    'esquiva_tras': {'bacia': [-3, -27], 'ab': -10, 'tronco': -16, 'cabeca': 10, 'm_pos': [24, 0], 'm_ang': -62,
                     'pes': [[-16, -6], [12, -4]], 'pe_ang': [-14, 10], 'rosto': 'susto', 'antena': 22, 'ss': 0.05},
    'esquiva_ar': {'bacia': [0, -32], 'ab': 12, 'tronco': 26, 'cabeca': -12, 'm_pos': [-4, -18], 'm_ang': -128,
                   'pes': [[-10, -14], [10, -10]], 'pe_ang': [-30, -20], 'atras': True, 'rosto': 'piscar', 'antena': -24, 'ss': -0.08},
    # reações (BP03-P03..P06)
    'dano': {'bacia': [-8, -22], 'ab': -14, 'tronco': -30, 'cabeca': 26, 'm_pos': [24, 0], 'm_ang': -48,
             'pes': [[-16, 0], [14, -8]], 'pe_ang': [0, -18], 'rosto': 'susto', 'antena': 26, 'ss': 0.04},
    'dano_pesado': {'bacia': [-6, -27], 'ab': -14, 'tronco': -26, 'cabeca': 22, 'm_pos': [26, -2], 'm_ang': -58,
                    'maos': ['pega', 'aberta'], 'livre': [[0, 0], [16, -14]], 'pes': [[-14, -4], [14, -10]],
                    'pe_ang': [-10, -24], 'rosto': 'susto', 'antena': 34},
    'arremesso': {'bacia': [0, -31], 'ab': -10, 'tronco': -24, 'cabeca': 24, 'm_pos': [-16, -10], 'm_ang': -160,
                  'maos': ['pega', 'aberta'], 'livre': [[0, 0], [16, -16]], 'pes': [[-12, -8], [14, -14]],
                  'pe_ang': [20, 30], 'atras': True, 'rosto': 'susto', 'antena': 30},
    'levanta': {'bacia': [-2, -20], 'ab': 2, 'tronco': 20, 'cabeca': -4, 'm_pos': [16, 12], 'm_ang': 14,
                'pes': [[-14, 0], [16, 0]], 'rosto': 'susto', 'antena': -6},
    'comemora': {'bacia': [0, -26], 'ab': 0, 'tronco': -6, 'cabeca': -10, 'm_pos': [26, -14], 'm_ang': -80,
                 'maos': ['pega', 'aberta'], 'livre': [[0, 0], [-12, -10]], 'pes': [[-12, 0], [14, 0]],
                 'rosto': 'vitoria', 'antena': 10},
}


def main():
    src = json.load(open(os.path.join(FONTE, 'rig_ma02.json')))
    man = json.load(open(MAN))
    A = src['native_anchor_uv']
    N = src['poses']['neutro']['parts']
    G = src['poses']['guarda']['parts']

    def asp(cod):
        o = man[cod]['origem']
        return o[1] / o[0]

    pecas = {}
    for cod, anc in A.items():
        larg = max(float(p['width_game']) for pose in src['poses'].values() for p in pose['parts'].values()
                   if p.get('sprite') == cod and 'width_game' in p)
        pecas[cod] = {'larg': round(larg, 4), 'piv': anc['pivot'], 'asp': round(asp(cod), 5),
                      'pts': {k: v for k, v in anc.items() if k != 'pivot'}}
    pecas['CA01-06_frente'] = dict(pecas['CA01-06'])
    # marreta: faces de contato extras medidas no alfa do CA02-03 (cabeça de x 0,644 a 0,959 + tampa até 0,997)
    pecas['CA02-03']['pts']['frente'] = [0.99, 0.5]
    pecas['CA02-03']['pts']['centro'] = [0.80, 0.5]
    P = {c: Peca(c, d['larg'], d['piv'], d['asp']) for c, d in pecas.items()}

    # ── montagem NEUTRA → offsets
    pel0 = tuple(N['pelve']['pivot_game'])
    tor0 = tuple(N['tronco']['pivot_game'])
    t_off = sub(tor0, pel0)
    neck = add(tor0, P['CA01-02'].loc(A['CA01-02']['neck']))
    off = {k: r4(sub(tuple(N[k]['pivot_game']), neck)) for k in ('pescoco', 'lenco', 'cabeca')}
    # bota: pivô (tornozelo) → sola no chão (y da sola = 0 na montagem)
    bota_piv = tuple(N['bota_proxima']['pivot_game'])
    sola = (P['CA01-06'].loc(A['CA01-06']['sole'])[0], -bota_piv[1])
    # repouso das fitas
    L = {}
    for k, nome in (('braco_proximo', 'braco'), ('braco_distante', 'braco'), ('perna_proxima', 'perna'), ('perna_distante', 'perna')):
        b = N[k]['bezier_game']
        L.setdefault(nome, []).append(bez_len(*[tuple(x) for x in b]))
    membros = {
        'braco': {'tex': 'CA01-04_faixa', 'larg': N['braco_proximo']['width_game'], 'L': round(sum(L['braco']) / 2, 4),
                  'estica': 2.5, 'pref': [PREF['braco_perto'], PREF['braco_longe']]},
        # LAB02.04 · perna ROBUSTA (referência 83296): tubo 1,75× mais grosso e repouso um pouco mais longo (15 px), para a
        # perna CURVAR em arco "( )" nas bases largas em vez de esticar fina; gomos largos (ver GOMOS no rig)
        'perna': {'tex': 'CA01-05_faixa', 'larg': round(N['perna_proxima']['width_game'] * 1.75, 4), 'L': 15.0,
                  'estica': 2.0, 'pref': [PREF['perna_perto'], PREF['perna_longe']]},
    }

    # ── GUARDA → parâmetros de pose (reproduz a montagem da MA02 com a mesma conta do rig)
    gp = tuple(G['pelve']['pivot_game'])
    ab = G['pelve']['angle_clockwise_deg']
    at = G['tronco']['angle_clockwise_deg']
    ac = G['cabeca']['angle_clockwise_deg']
    tor = tuple(G['tronco']['pivot_game'])
    t_extra = sub(sub(tor, gp), rot(t_off, ab))   # deslocamento do tronco na guarda além do encaixe neutro
    sh_n = add(tor, rot(P['CA01-02'].loc(A['CA01-02']['shoulder_near']), at))
    sh_f = add(tor, rot(P['CA01-02'].loc(A['CA01-02']['shoulder_far']), at))
    peito = ((sh_n[0] + sh_f[0]) / 2, (sh_n[1] + sh_f[1]) / 2)
    mar = G['marreta']
    m_pos = sub(tuple(mar['pivot_game']), peito)
    m_ang = mar['angle_clockwise_deg']
    mao_ang = [G['mao_proxima']['angle_clockwise_deg'] - m_ang, G['mao_distante']['angle_clockwise_deg'] - m_ang]
    # conferência: ombros da conta = início das fitas dos braços na MA02
    for nome, sh in (('braco_proximo', sh_n), ('braco_distante', sh_f)):
        e = math.dist(sh, tuple(G[nome]['bezier_game'][0]))
        assert e < 0.05, (nome, e)
    # quadris
    hp_n = add(gp, rot(P['CA01-03'].loc(A['CA01-03']['hip_near']), ab))
    for nome, hp in (('perna_proxima', hp_n),):
        e = math.dist(hp, tuple(G[nome]['bezier_game'][0]))
        assert e < 0.05, (nome, e)
    pes = []
    for k in ('bota_proxima', 'bota_distante'):
        b = tuple(G[k]['pivot_game'])
        pes.append(r4((b[0] + sola[0], b[1] + sola[1])))
    guarda = {
        'bacia': r4(gp), 'ab': ab, 'tronco': at - ab, 'cabeca': ac - at, 't_extra': r4(t_extra),
        'm_pos': r4(m_pos), 'm_ang': m_ang, 'pes': pes, 'pe_ang': [0, 0],
        'curva': curvas(G), 'rosto': 'normal', 'antena': G['antena']['angle_clockwise_deg'] - ac,
    }
    neutro = {
        'bacia': r4(pel0), 'ab': 0, 'tronco': 0, 'cabeca': 0, 'm_pos': r4(m_pos), 'm_ang': m_ang,
        'pes': [r4(add(tuple(N['bota_proxima']['pivot_game']), sola)), r4(add(tuple(N['bota_distante']['pivot_game']), sola))],
        'pe_ang': [0, 0], 'maos': ['aberta', 'aberta'], 'sem_marreta': True,
        'curva': curvas(N),
        'punho_livre': [r4(tuple(N['mao_proxima']['pivot_game'])), r4(tuple(N['mao_distante']['pivot_game']))],
        'mao_livre_ang': [N['mao_proxima']['angle_clockwise_deg'], N['mao_distante']['angle_clockwise_deg']],
        'rosto': 'normal', 'antena': 0,
    }
    neutro.setdefault('ss', 0.0)
    guarda.setdefault('ss', 0.0)
    neutro.setdefault('giro', 0.0)
    guarda.setdefault('giro', 0.0)
    poses = {'neutro': neutro, 'guarda': guarda}
    for k, v in POSES.items():
        p = dict(v)
        p.setdefault('curva', guarda['curva'])
        p.setdefault('ss', 0.0)
        p.setdefault('giro', 0.0)
        poses[k] = p

    dados = {
        'versao': 'DV08-OP01',
        'fonte': 'art/src/ma02/fonte/MA02/rig_ma02.json (montagem neutra e guarda da direção de arte, sem mudança)',
        'nota': 'gerado por art/src/ma02/monta_ma02.py — não editar à mão',
        'pecas': pecas,
        'monta': {'tronco_na_pelve': r4(t_off), 'pescoco': off['pescoco'], 'lenco': off['lenco'], 'cabeca': off['cabeca'],
                  'sola': r4(sola), 'mao_ang': mao_ang, 'mao_larg_aberta': [N['mao_proxima']['width_game'], N['mao_distante']['width_game']],
                  'mao_larg_pega': G['mao_proxima']['width_game']},
        'membros': membros,
        'ordem': src['poses']['guarda']['layers_back_to_front'],
        'rostos': {'normal': 'EF01-01', 'piscar': 'EF01-02', 'esforco': 'EF01-03', 'susto': 'EF01-04', 'vitoria': 'EF01-05',
                   'eliminado': 'EF01-06'},
        # cor do jogador: o vermelho destas peças vira a cor do jogador (variantes geradas por deriva.py)
        'cor_jogador': {'pecas': ['CA01-01', 'CA01-06', 'CA01-06_frente', 'CA02-06']},
        'poses': poses,
        'corrida': {'meia_passada_max': 22, 'freq_min': 2.4, 'freq_max': 3.2, 'erguer': 13, 'quique': 3.2, 'duty_min': 0.2,
                    'duty_max': 0.56},
        # molas (LAB01): corpo e marreta mais soltos (continuação e arrasto), CABEÇA com mola própria mais lenta
        # (sobreposição: a cabeça chega depois do tronco), compressão/extensão do corpo inteiro (gelatina) com rebote
        'molas': {'membro_f': 6.5, 'membro_z': 0.38, 'corpo_f': 10, 'corpo_z': 0.5, 'cabeca_f': 6.0, 'cabeca_z': 0.42,
                  'marreta_f': 7.5, 'marreta_z': 0.45, 'antena_f': 4.0, 'antena_z': 0.15,
                  'lenco_f': 3.0, 'lenco_z': 0.2, 'ss_f': 4.6, 'ss_z': 0.3},
    }
    os.makedirs(os.path.dirname(SAIDA), exist_ok=True)
    json.dump(dados, open(SAIDA, 'w'), indent=1, ensure_ascii=False)
    print('ok', SAIDA)
    print('L membros', {k: v['L'] for k, v in membros.items()}, 'sola', r4(sola), 'monta', dados['monta'])
    print('guarda', json.dumps(guarda))


if __name__ == '__main__':
    main()
