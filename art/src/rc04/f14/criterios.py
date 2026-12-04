#!/usr/bin/env python3
"""RC04 F1.4 — resumo de telemetria dos CRITÉRIOS DE REJEIÇÃO, C2 (pista A) × C3 (pista C), por situação do roteiro f14.
Entrada: DIR/telemetria.csv de `RIG04_ROTEIRO=f14 RIG04_A=marretao_rc04c2 RIG04_C=marretao_rc04c3 … --rig04=DIR`.
Saída: tabela no terminal (markdown) + art/out/rc04/f14/C2xC3_criterios.csv

  python3 art/src/rc04/f14/criterios.py DIR

Medidas (por versão e situação, do comando do golpe até a volta do controle/guarda):
  golpe     quadro do comando (N+0), do try_attack do motor (N+24 sem carga) e congelamento visto pela animação;
  face      distância da FACE ao alvo no quadro do acerto (0 = encosta);
  atravessa menor distância da cabeça da marreta (cantos e bordas) ao alvo nos quadros CONGELADOS do acerto
            (marreta_cong: a "mordida" do IK de contato) e na VOLTA (marreta_volta), e das juntas do corpo na volta
            (negativo = dentro; juntas como pontos: o centro da cabeça do robô, não o contorno);
  teleporte maior aceleração de junta do corpo (2ª diferença, px/quadro², relativa ao robô) e da ponta da ferramenta;
  ferramenta maior variação brusca da velocidade angular do cabo (°/quadro²) fora do quadro do acerto;
  controle  quadros entre a 1ª entrada que o motor atende (andar/esquiva) e a animação ceder (fase da trilha acaba).
"""
import csv
import math
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(AQUI, '..', '..', '..', '..', 'art', 'out', 'rc04', 'f14')
SITUACOES = ['1 parado', '2 alvo perto', '3 carregado', '4 corrida', '5 virada', '6 erro', '7 esquiva', '8 controle',
             '8b golpe rápido', '9a alvo recua', '9b alvo destruído']


def _pts(s):
    return [complex(*map(float, p.split(','))) for p in s.split('|')]


def _f(x):
    return float(x) if x not in ('', None) else 0.0


def mede(linhas, v):
    """v = 'A' ou 'C'. linhas = as linhas da situação, em ordem."""
    r = {}
    q = [int(d['quadro']) for d in linhas]
    cmd_i = next((i for i, d in enumerate(linhas) if 'heavy' in d['cmd']), None)
    if cmd_i is None:
        return r
    solta_i = next((i for i in range(cmd_i, len(linhas)) if 'heavy' not in linhas[i]['cmd']), cmd_i)
    hit_i = next((i for i in range(cmd_i, len(linhas)) if linhas[i]['try_attack'] == '1'), None)
    r['N+0'] = q[cmd_i]
    r['solta'] = solta_i - cmd_i
    r['acerto_N+'] = (q[hit_i] - q[cmd_i]) if hit_i is not None else '—'
    r['cong'] = sum(1 for d in linhas if d['congelado'] == '1') if v == 'C' else '—'
    fase = [d[v + '_fase'] for d in linhas]
    if hit_i is not None:
        r['face_px'] = round(_f(linhas[hit_i][v + '_dist']), 2)
    # fim da animação do golpe (fase vazia depois do comando) e quadro em que o motor libera (atk vazio)
    fim_i = next((i for i in range(cmd_i + 1, len(linhas)) if fase[i] == ''), None)
    lib_i = next((i for i in range(cmd_i + 1, len(linhas)) if linhas[i]['atk'] == ''), None)
    base = hit_i if hit_i is not None else cmd_i
    r['anim_fim'] = ('+%d' % (q[fim_i] - q[base])) if fim_i is not None else 'não acaba'
    r['motor_livre'] = ('+%d' % (q[lib_i] - q[base])) if lib_i is not None else '—'
    # entrada atendida pelo motor (andar/esquiva) depois do golpe → quadros até a animação ceder
    ent_i = next((i for i in range(cmd_i + 1, len(linhas)) if any(k in linhas[i]['cmd'] for k in ('left', 'right', 'dodge'))
                  and linhas[i]['cmd'] != 'heavy'), None)
    if ent_i is not None:
        ced = next((i for i in range(ent_i, len(linhas)) if fase[i] == '' or fase[i].startswith('saida')
                    or fase[i].startswith('cede')), None)
        r['cede_q'] = (q[ced] - q[ent_i]) if ced is not None else 'não cede'
        fim2 = next((i for i in range(ent_i, len(linhas)) if fase[i] == ''), None)
        r['livre_q'] = (q[fim2] - q[ent_i]) if fim2 is not None else 'não'
    # atravessamento depois do acerto (o quadro do acerto é o encosto; tolerância 0,5 px)
    if hit_i is not None:
        cong = [i for i in range(hit_i, len(linhas)) if fase[i].startswith('contato')]
        volta = [i for i in range(hit_i + 1, len(linhas)) if not fase[i].startswith('contato')]
        m = min((_f(linhas[i][v + '_pen_ferr']), fase[i]) for i in cong) if cong else (9999, '')
        r['marreta_cong'] = '%.1f' % m[0] if m[0] < 9000 else '—'
        for nome, col in (('marreta_volta', '_pen_ferr'), ('corpo_volta', '_pen_corpo')):
            m = min((_f(linhas[i][v + col]), fase[i]) for i in volta) if volta else (9999, '')
            r[nome] = ('%.1f (%s)' % m) if m[0] < 9000 else 'sem alvo'
    # teleporte / estalo: 2ª diferença das juntas relativas ao robô (do comando até 10 quadros depois de a animação ceder)
    fim_med = min(len(linhas), (fim_i if fim_i is not None else len(linhas) - 1) + 10)
    J = [_pts(linhas[i][v + '_juntas']) for i in range(cmd_i, fim_med)]
    pior_c, pior_f = (0.0, ''), (0.0, '')
    for i in range(2, len(J)):
        f_i = fase[cmd_i + i]
        for k in range(len(J[i])):
            a = abs(J[i][k] - 2 * J[i - 1][k] + J[i - 2][k])
            if k == len(J[i]) - 1:
                pior_f = max(pior_f, (a, f_i))
            else:
                pior_c = max(pior_c, (a, f_i))
    r['acel_corpo'] = '%.1f (%s)' % pior_c
    r['acel_ponta'] = '%.1f (%s)' % pior_f
    # ferramenta: variação da velocidade angular do cabo (desenrolada), fora do quadro do acerto e do seguinte
    ang = [_f(linhas[i][v + '_ang']) for i in range(cmd_i, fim_med)]
    for i in range(1, len(ang)):
        while ang[i] - ang[i - 1] > 180:
            ang[i] -= 360
        while ang[i] - ang[i - 1] < -180:
            ang[i] += 360
    pior_a = (0.0, '')
    for i in range(2, len(ang)):
        gi = cmd_i + i
        if hit_i is not None and gi in (hit_i, hit_i + 1):
            continue
        pior_a = max(pior_a, (abs(ang[i] - 2 * ang[i - 1] + ang[i - 2]), fase[gi]))
    r['ferr_ang'] = '%.1f (%s)' % pior_a
    r['mao_px'] = round(_f(linhas[fim_med - 1][v + '_mao']), 2)
    r['pe_desl_px'] = round(_f(linhas[fim_med - 1][v + '_desl']), 2)
    return r


def main(d):
    rows = list(csv.reader(open(os.path.join(d, 'telemetria.csv')), delimiter=';'))
    h = rows[0]
    lin = [dict(zip(h, r)) for r in rows[1:]]
    os.makedirs(OUT, exist_ok=True)
    tab = []
    for s in SITUACOES:
        sel = [x for x in lin if x['fase_roteiro'] == s]
        # a situação continua na "guarda" seguinte (volta do controle) até a próxima situação
        if sel:
            ult = int(sel[-1]['quadro'])
            sel += [x for x in lin if int(x['quadro']) > ult and x['fase_roteiro'] == 'guarda'
                    and int(x['quadro']) <= ult + 40]
        for v, nome in (('A', 'C2'), ('C', 'C3')):
            m = mede(sel, v)
            if m:
                tab.append(dict(situacao=s, versao=nome, **m))
    cols = []
    for t in tab:
        for k in t:
            if k not in cols:
                cols.append(k)
    with open(os.path.join(OUT, 'C2xC3_criterios.csv'), 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=cols, delimiter=';')
        w.writeheader()
        for t in tab:
            w.writerow(t)
    print('| ' + ' | '.join(cols) + ' |')
    print('|' + '---|' * len(cols))
    for t in tab:
        print('| ' + ' | '.join(str(t.get(k, '')) for k in cols) + ' |')


if __name__ == '__main__':
    main(sys.argv[1])
