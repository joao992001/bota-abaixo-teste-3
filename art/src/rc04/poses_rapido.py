#!/usr/bin/env python3
"""RC04 F2.2 — golpe RÁPIDO do Marretão no formato de ação (rc04_f20_infraestrutura.md §7).

Gera data/rigs/marretao_rc04r1<sufixo>.json = cópia da C3.1 (locomoção, pesado e reações intactos) com golpes.rapido
trocado por uma ação `modo: "acao"`. As poses são escritas olhando para a direita, relativas à raiz (pés), em graus:
bacia, lombar, peito, cabeça (giro > 0 = inclina para a frente) e a marreta pelo MEIO DAS PEGAS (mãos) + ângulo da
ferramenta na tela (0 = para a frente, −90 = para cima, 90 = para baixo).

Uso:  python3 art/src/rc04/poses_rapido.py [--variante A|C] [--saida data/rigs/marretao_rc04r1.json]
Relógio (motor, data/controller.json, só leitura): comando N (preparo q1), N+1 (q2), ACERTO N+2 (q3); congelamento
N+3…N+5; recuperação +1…+14 (o motor libera em N+17). Sem antecipação antes do comando: q0 = pose da tela ("inicio").
"""
import argparse
import copy
import json
import math
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[3]
BASE = RAIZ / 'data/rigs/marretao_rc04c31.json'
PM = 9.0   # meio das pegas a partir do pivô (pega1 4, pega2 14)


L_LOMB, PEGA_MIN, ALC = 6.0, 9.0, 26 * 0.97   # corpo2.lombar, corpo2.pega_min, (braço + antebraço) × 0,97 do rig


def _rot(v, a):
    return (v[0] * math.cos(a) - v[1] * math.sin(a), v[0] * math.sin(a) + v[1] * math.cos(a))


def alcanca(pel, bac, lomb, peito, sf, st, piv, a):
    """Mesma correção do rig (_trilha_monta): pegas dentro do alcance dos braços e ≥ pega_min do ombro. A pose já sai
    alcançável — o que se escreve é o que se vê (sem a montagem mexer na marreta depois do IK de contato)."""
    ci = (pel[0] + _rot((0, -6), bac)[0], pel[1] + _rot((0, -6), bac)[1])
    m = _rot((0, -L_LOMB), lomb)
    meio = (ci[0] + m[0], ci[1] + m[1])
    om = [(meio[0] + _rot(st, peito)[0], meio[1] + _rot(st, peito)[1]),
          (meio[0] + _rot(sf, peito)[0], meio[1] + _rot(sf, peito)[1])]
    dr = (math.cos(a), math.sin(a))
    x, y = piv
    for _ in range(6):
        for k, pg in ((0, 14.0), (1, 4.0)):
            dx, dy = x + dr[0] * pg - om[k][0], y + dr[1] * pg - om[k][1]
            dd = math.hypot(dx, dy)
            if dd > ALC:
                x, y = x - dx / dd * (dd - ALC), y - dy / dd * (dd - ALC)
            elif 0 < dd < PEGA_MIN:
                x, y = x + dx / dd * (PEGA_MIN - dd), y + dy / dd * (PEGA_MIN - dd)
    return (x, y)


def pose(pel, bac, lomb, peito, cab, maos, ang, sf=(3.0, -11.0), st=(-5.0, -12.0)):
    a = math.radians(ang)
    piv = (maos[0] - math.cos(a) * PM, maos[1] - math.sin(a) * PM)
    piv = alcanca(pel, math.radians(bac), math.radians(lomb), math.radians(peito), sf, st, piv, a)
    r = lambda v: round(v, 4)
    return {'pel': [r(pel[0]), r(pel[1])], 'bac': r(math.radians(bac)), 'lomb': r(math.radians(lomb)),
            'peito': r(math.radians(peito)), 'cab': r(math.radians(cab)), 'sf': [sf[0], sf[1]], 'st': [st[0], st[1]],
            'piv': [r(piv[0]), r(piv[1])], 'ang': r(a)}


# ---------------------------------------------------------------- variantes (blocking)
# A · PANCADA CURTA: só braços e ombros; a cabeça da marreta vem por cima e cai na frente (contato no topo/canto do alvo
#     com o cabo quase horizontal); rebote curto e a marreta volta ao ombro com as mãos junto ao peito.
# C · IMPULSO CORPORAL: a bacia e o tronco levam o golpe (quadril à frente, peito inclina), mãos mais baixas e à frente;
#     contato mais adiante, o corpo assenta e volta.
def variante(v):
    # contato: cabo a −15° (a cabeça um pouco acima da horizontal), mãos na altura do ombro → a FACE cai no topo do alvo
    # quase plana (a ponta perto toca primeiro; a de longe fica ~4 px acima). Erro: a cabeça segue o embalo por BAIXO e
    # volta ao ombro por trás (nada de reerguer pela frente).
    if v == 'A':
        cont = pose((2, -40.5), 3, 6, 12, -8, (18, -68), -15)
        prep = [[0, 'inicio', None],
                [1, 'arranque', pose((0.5, -41.5), 1, 1, -2, 2, (10, -66), -120)],
                [2, 'passagem', pose((1.5, -41), 2, 3, 6, -4, (15, -67), -62)],
                [3, 'contato', cont]]
        acerto = [[0, 'contato', cont],
                  [2, 'rebote', pose((1.8, -40.6), 3, 5, 10, -7, (15, -70), -34)],
                  [5, 'passa', pose((1, -41), 1, 2, 4, -2, (7, -62), -100)],
                  [8, 'ombro', pose((0.3, -41), 0, 0.5, 1, 0, (5, -55), -140)],
                  [14, 'guarda', None]]
        erro = [[0, 'contato', cont],
                [2, 'embalo', pose((3, -39.5), 4, 9, 18, -10, (17, -62), 35)],
                [5, 'baixo', pose((2, -39.5), 3, 6, 10, -5, (11, -56), 85)],
                [8, 'atras', pose((0.5, -40.5), 1, 2, 3, -1, (3, -52), 150)],
                [11, 'sobe', pose((0, -41), 0, 0.5, 1, 0, (4, -52), -160)],
                [14, 'guarda', None]]
    else:
        cont = pose((7, -38.5), 6, 12, 22, -14, (20, -64), -12)
        prep = [[0, 'inicio', None],
                [1, 'arranque', pose((2, -40.5), 3, 3, 4, -2, (11, -64), -118)],
                [2, 'passagem', pose((5, -39.5), 5, 8, 14, -8, (17, -67), -60)],
                [3, 'contato', cont]]
        # R1 (refino 1): a volta passa a vertical em 1 quadro e com as mãos baixas (sem "mastro"); o corpo assenta antes.
        # As duas voltas terminam em +12 = o quadro em que o MOTOR devolve o controle (acerto: N+17; erro: N+14)
        acerto = [[0, 'contato', cont],
                  [2, 'rebote', pose((6.5, -38.8), 5, 10, 19, -12, (18, -66), -32)],
                  [4, 'solta', pose((4, -40), 3, 5, 9, -5, (10, -60), -78)],
                  [6, 'passa', pose((2, -40.6), 1.5, 2.5, 4, -2, (6, -57), -122)],
                  [8, 'ombro', pose((0.6, -41), 0.5, 1, 1.5, 0, (5, -54), -141)],
                  [12, 'guarda', None]]
        erro = [[0, 'contato', cont],
                [2, 'embalo', pose((9, -37.5), 7, 15, 28, -16, (20, -58), 38)],
                [4, 'baixo', pose((6, -38.5), 5, 9, 15, -7, (13, -62), 88)],
                [7, 'atras', pose((2, -40.3), 1, 3, 4, -1, (3, -55), 150)],
                [10, 'sobe', pose((0.5, -41), 0, 0.5, 1, 0, (4, -53), -160)],
                [12, 'guarda', None]]
    # curvas por componente [corpo, pivô (mãos), ângulo]: o preparo ACELERA a cabeça (sai da pose sem recuo e chega rápido);
    # o corpo chega antes (sucessão: bacia/tronco puxam, a ferramenta vem depois)
    c_prep = [['solta', 'acelera_leve', 'acelera_leve'], ['solta', 'linear', 'linear'], ['solta', 'solta', 'linear']]
    c_acerto = ([['solta', 'solta', 'solta'], ['suave', 'suave', 'suave'], ['solta', 'solta', 'solta'], ['suave', 'segura', 'segura']]
                if v == 'A' else
                [['solta', 'solta', 'solta'], ['suave', 'acelera_leve', 'acelera_leve'], ['solta', 'linear', 'linear'],
                 ['suave', 'solta', 'solta'], ['suave', 'segura', 'segura']])
    c_erro = [['solta', 'solta', 'solta'], ['suave', 'linear', 'linear'], ['linear', 'linear', 'linear'], ['suave', 'solta', 'solta'],
              ['suave', 'segura', 'segura']]
    return {
        'modo': 'acao', 'versao': 'rc04r1' + v.lower(), 'relogio': 'motor',
        'nota': 'F2.2 piloto do formato de ação: golpe rápido frontal (variante %s). Fonte: art/src/rc04/poses_rapido.py' % v,
        'trechos': {'preparo': {'ancora': 'N', 'chaves': prep, 'curvas': c_prep, 'sem_recuo': True},
                    'acerto': {'ancora': 'acerto', 'chaves': acerto, 'curvas': c_acerto},
                    'erro': {'ancora': 'acerto', 'chaves': erro, 'curvas': c_erro}},
        'eventos': {'contato': {'quadro': 'acerto', 'fracao': [0.0, 0.34, 0.67, 1.0], 'solta_q': 3}},
        'ik_contato': {'max_graus': 30, 'recuo_max': 14, 'avanco_max': 14},
        'borrao_q': 2,
        'interrupcoes': {'cede_depois_q': 1},
        'empurrao': [240, -80], 'giro': 3.0,
        'saida_controle': 5, 'saida_giro_max': 25.0, 'saida_tela': True,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--variante', default='A')
    ap.add_argument('--saida', default='')
    a = ap.parse_args()
    d = json.load(open(BASE))
    o = copy.deepcopy(d)
    o['golpes']['rapido'] = variante(a.variante.upper())
    o['nota_rc04r1'] = ('F2.2: C3.1 + golpe rápido no formato de ação (variante %s). Locomoção, pesado e reações = C3.1.'
                        % a.variante.upper())
    saida = (RAIZ / a.saida if not Path(a.saida).is_absolute() else Path(a.saida)) if a.saida else RAIZ / ('data/rigs/marretao_rc04r1%s.json' % a.variante.lower())
    saida.write_text(json.dumps(o, ensure_ascii=False, indent=1) + '\n')
    print('ok', saida.relative_to(RAIZ))


if __name__ == '__main__':
    main()
