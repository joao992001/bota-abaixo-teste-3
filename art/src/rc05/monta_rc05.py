#!/usr/bin/env python3
"""RC05 — Marretão completo: data/rigs/marretao_rc05.json = R1 (C3.1 + rápido da F2.2), intacta, + `pele` (o rig
vestido com a arte oficial: assets/robo) + `esquiva` (1ª esquiva própria). As versões A/C/C2/C3/C3.1/R1 não mudam.
Uso: python3 art/src/rc05/monta_rc05.py"""
import json
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[3]
d = json.load(open(RAIZ / 'data/rigs/marretao_rc04r1.json'))
d['nota_rc05'] = ('RC05: R1 + pele oficial (cabeça/capacete/rosto/antena, tronco, membros na cor do jogador, mãos, '
                  'botas e marreta oficiais) + esquiva própria. Fonte: art/src/rc05/monta_rc05.py')
d['pele'] = {
    'cabeca_esc': 0.21,    # textura 512 → px (o oficial usa 0,25: cabeça grande; o corpo articulado é mais alto)
    'tronco_esc': 0.4,     # domo oficial (76 px na textura) ≈ largura do peito do rig
    'tronco_desce': 8.0,   # a faixa zebrada fica na cintura, abaixo da lombar
    'perna_w': 6.5, 'braco_w': 4.8,
    'mao_esc': 0.2, 'pe_esc': 0.85, 'cabo_w': 1.3,
}
# ESQUIVA PRÓPRIA (1ª versão): mesma camada das reações (pose somada às molas + fases), disparada pela esquiva do MOTOR
# (dodge_t), sem tranco nem clarão; termina quando o motor termina. Leitura do oficial: corpo baixo e inclinado para onde
# vai, rastro de fantasmas e anel de proteção. Chão = dash rasante (pés deslizam como na derrapagem, poeira);
# ar = corpo inclina para a direção, pernas ficam para trás.
d['reacoes']['esquiva'] = {
    'nota': 'RC05: dash rasante no chão', 'tremor': 0, 'flash': 0.0, 'dur': 0.2, 'tronco': 480, 'agacha': 140,
    'pose': {'incl': 26, 'agacha': 14, 'cab': 7, 'bacia_x': 4},
    'derrapa': {'incl': 32, 'agacha': 18, 'cab': 8, 'bacia_x': 6, 'ombro_y': 3, 'desvio_max': 20, 'ferr_chao': True},
    'derrapa_v': 0, 'volta_s': 0.16,
}
d['reacoes']['esquiva_ar'] = {
    'nota': 'RC05: esquiva aérea', 'tremor': 0, 'flash': 0.0, 'dur': 0.2, 'tronco': 200, 'giro': 520, 'f_giro': 3.0,
    'z_giro': 0.6, 'giro_max': 40,
    'pose': {'incl': 16, 'cab': 4},
    'ar': {'incl': 18, 'cab': 4, 'pernas_x': 10, 'encolhe': 0.8, 'desvio_max': 30, 'ombro_y': -1},
    'pouso_agacha': 20, 'pouso_tronco': 120, 'derrapa_v': 0, 'volta_s': 0.18,
}
(RAIZ / 'data/rigs/marretao_rc05.json').write_text(json.dumps(d, ensure_ascii=False, indent=1) + '\n')
print('ok data/rigs/marretao_rc05.json')
