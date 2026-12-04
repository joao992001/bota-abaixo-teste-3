#!/usr/bin/env python3
"""RC04 F1.5 — critérios de rejeição C2 × C3 × C3.1 nas 11 situações (mesmas medidas da F1.4: f14/criterios.mede) e as
20 interrupções da volta (anda / vira / pula / esquiva em +1, +4, +7, +10, +13: giro do cabo na TELA na saída).

Entrada: duas rodadas do roteiro f15 com as MESMAS condições (física determinística):
  DIR1 = RIG04_A=marretao_rc04c2  RIG04_C=marretao_rc04c3      (C2 na pista A, C3 na pista C)
  DIR2 = RIG04_A=marretao_rc04c3  RIG04_C=marretao_rc04c31     (C3 na pista A, C3.1 na pista C)
A C3 aparece nas duas: a igualdade das duas medidas é a prova de que as rodadas são comparáveis.

  python3 art/src/rc04/f15/criterios31.py DIR1 DIR2   → tabela (markdown) + art/out/rc04/f15/C2xC3xC31_*.csv
"""
import csv
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, '..', 'f14'))
sys.path.insert(0, AQUI)
import criterios as K  # noqa: E402
import e04  # noqa: E402

OUT = os.path.join(AQUI, '..', '..', '..', '..', 'art', 'out', 'rc04', 'f15')


def _le(d):
    rows = list(csv.reader(open(os.path.join(d, 'telemetria.csv')), delimiter=';'))
    return [dict(zip(rows[0], r)) for r in rows[1:]]


def _sel(lin, s):
    sel = [x for x in lin if x['fase_roteiro'] == s]
    if sel:
        ult = int(sel[-1]['quadro'])
        sel += [x for x in lin if int(x['quadro']) > ult and x['fase_roteiro'] == 'guarda' and int(x['quadro']) <= ult + 40]
    return sel


def main(d1, d2):
    l1, l2 = _le(d1), _le(d2)
    os.makedirs(OUT, exist_ok=True)
    tab = []
    iguais = True
    for s in K.SITUACOES:
        m_c2 = K.mede(_sel(l1, s), 'A')
        m_c3 = K.mede(_sel(l1, s), 'C')
        m_c3b = K.mede(_sel(l2, s), 'A')
        m_c31 = K.mede(_sel(l2, s), 'C')
        for k in m_c3:
            if k not in ('cong',) and str(m_c3[k]) != str(m_c3b.get(k)):
                iguais = False
                print('  ! C3 difere entre as rodadas: %s %s %s × %s' % (s, k, m_c3[k], m_c3b.get(k)))
        for nome, m in (('C2', m_c2), ('C3', m_c3), ('C3.1', m_c31)):
            if m:
                m.pop('cong', None)
                tab.append(dict(situacao=s, versao=nome, **m))
    print('C3 idêntica nas duas rodadas: %s' % ('sim' if iguais else 'NÃO'))
    cols = []
    for t in tab:
        for k in t:
            if k not in cols:
                cols.append(k)
    with open(os.path.join(OUT, 'C2xC3xC31_criterios.csv'), 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=cols, delimiter=';')
        w.writeheader()
        for t in tab:
            w.writerow(t)
    print('| ' + ' | '.join(cols) + ' |')
    print('|' + '---|' * len(cols))
    for t in tab:
        print('| ' + ' | '.join(str(t.get(k, '')) for k in cols) + ' |')
    # interrupções da volta: giro do cabo na tela (C3 = pista A da rodada 2, C3.1 = pista C)
    inter = []
    for v, nome in (('A', 'C3'), ('C', 'C3.1')):
        for r in e04.saidas(d2, v, so=['I ', '8 controle']):
            inter.append(dict(situacao=r['situacao'], versao=nome, inicio=r['inicio'], quadros=r['quadros'],
                              pico_tela=round(r['pico_tela'], 1), giro_tela=round(r['giro_tela']),
                              percurso=round(r['percurso']), corrido=round(r['corrido']), reversoes=r['reversoes'],
                              acel=round(r['acel'][0], 1), inversao=round(r['acel'][1], 1), cabeca_alvo=round(r['pen_min'], 1)))
    with open(os.path.join(OUT, 'C3xC31_interrupcoes.csv'), 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(inter[0]), delimiter=';')
        w.writeheader()
        for t in inter:
            w.writerow(t)
    print()
    print('| situação | C3 pico °/q | C3 percurso ° | C3 contínuo ° | C3 Δω inv. °/q² | C3 cabeça–alvo px | C3.1 pico °/q | '
          'C3.1 percurso ° | C3.1 contínuo ° | C3.1 Δω máx / inv. °/q² | C3.1 cabeça–alvo px | C3 / C3.1 quadros |')
    print('|---|---|---|---|---|---|---|---|---|---|---|---|')
    por = {}
    for t in inter:
        por.setdefault(t['situacao'], {})[t['versao']] = t
    for s, dd in por.items():
        a, c = dd.get('C3', {}), dd.get('C3.1', {})
        print('| %s | %s | %s | %s | %s | %s | %s | %s | %s | %s / %s | %s | %s / %s |' % (
            s, a.get('pico_tela', '—'), a.get('percurso', '—'), a.get('corrido', '—'), a.get('inversao', '—'),
            a.get('cabeca_alvo', '—'), c.get('pico_tela', '—'), c.get('percurso', '—'), c.get('corrido', '—'),
            c.get('acel', '—'), c.get('inversao', '—'), c.get('cabeca_alvo', '—'), a.get('quadros', '—'), c.get('quadros', '—')))


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
