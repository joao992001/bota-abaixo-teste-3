#!/usr/bin/env python3
"""RC04 F1.5 — exporta a C3.1 (réplica `c31.py`, volta escolhida + rebote E01) para `data/rigs/marretao_rc04c31.json`.

Parte de `marretao_rc04c3.json` (a C3 da F1.4) e troca SÓ o ramo do acerto do golpe pesado (chaves, curvas e pés depois
do contato) e uma chave de comportamento do rig:
  saida_tela true          — E04: na saída para o controle o cabo anda no espaço da TELA com teto de 25°/q
  (E01, também REJEITADO: recuo do alvo perto em ease-out logo em +1 — a mordida de +1 piora para −10,6/−8,3 px, porque
   o recuo da ferramenta muda o pivô do giro do IK que ainda está sendo solto)
  (E01, hipótese REJEITADA: ik_contato.max_graus 12 — o corpo não completa o contato a tempo e a face entra no alvo no
   quadro congelado; alvo perto/corrida: face −1,2/−3,6 px, mordida −9,6/−11,0 px contra −8,3/−9,2 da C3. Para refazer o
   teste: python3 art/src/rc04/f15/exporta31.py R02 --ik12)
  (E04, hipótese REJEITADA: limitar a ACELERAÇÃO do cabo na tela na saída (12/16/20°/q², com e sem exceção "o alvo
   para a marreta" e só longe do alvo) para tirar a inversão seca de ~30°/q² nas interrupções em +7/+13. Nos +13/+10 fica
   suave, mas em +7 o cabo embalado entra no alvo: vira +7 −11,5/−8,7/−3,1 px (era +0,8), esquiva +7 −2,8 px (era +6,2).
   Ver docs/revisoes/rc04_f15_c31.md, "Defeitos restantes".)
O preparo, a carga, o erro, o avanço do motor, a soltura do IK e o resto do arquivo são os da C3 (verificado abaixo).

  python3 art/src/rc04/f15/exporta31.py [R01|R02]     (padrão: R02, a escolhida)
"""
import json
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import busca31  # noqa: E402
import c31  # noqa: E402

sys.path.insert(0, os.path.join(AQUI, '..', 'f14'))
import exporta as X  # noqa: E402

RAIZ = os.path.join(AQUI, '..', '..', '..', '..')


def sequencia(volta):
    x = json.load(open(os.path.join(AQUI, 'busca31_%s.json' % volta)))['x']
    return busca31.monta(volta, x)


if __name__ == '__main__':
    volta = sys.argv[1] if len(sys.argv) > 1 else 'R02'
    sq = sequencia(volta)
    orig = X.c3.sequencia
    X.c3.sequencia = lambda *a, **k: sq          # exporta.monta() lê a sequência por aqui
    try:
        m = X.monta()
    finally:
        X.c3.sequencia = orig
    X.verifica(m)
    base = json.load(open(os.path.join(RAIZ, 'data', 'rigs', 'marretao_rc04c3.json')))
    g = base['golpes']['pesado']
    prep = [[q, 'guarda' if n == 'N+0' else n, X.Pj(P)] for q, n, P in m['prep']]
    dif = max(abs(a - b) for p1, p2 in zip(prep, g['preparo']) for k in p1[2]
              for a, b in zip(p1[2][k] if isinstance(p1[2][k], list) else [p1[2][k]],
                              p2[2][k] if isinstance(p2[2][k], list) else [p2[2][k]]))
    print('preparo C3.1 × C3: dif máx %.2e (%d chaves)' % (dif, len(prep)))
    assert len(prep) == len(g['preparo']) and dif < 1e-6, 'o preparo da C3 mudou'
    g['acerto'] = [[q, 'guarda' if n == '+16' else n, X.Pj(P)] for q, n, P in m['ac']]
    g['curvas_acerto'] = m['cac']
    g['pes_chaves']['acerto'] = {k: X.pe_json(v) for k, v in m['pes_ac'].items()}
    if '--ik12' in sys.argv:
        g['ik_contato'] = dict(g['ik_contato'], max_graus=12.0)
    g['saida_tela'] = True
    g['nota'] = ('RC04 C3.1 (F1.5, experimental): a C3 com rebote espalhado em +1…+3 (E01), volta %s (E02/E03) '
                 'e saída para o controle no espaço da tela (E04). Gerado por art/src/rc04/f15/exporta31.py (não editar '
                 'à mão).' % volta)
    base['nota_rc04'] = 'RC04 F1.5 — C3.1 EXPERIMENTAL (laboratório). Igual à C3 exceto o acerto do golpes.pesado. ' \
        + base.get('nota_rc04', '').replace('RC04 F1.4 — C3 EXPERIMENTAL (laboratório). ', '')
    saida = os.path.join(RAIZ, 'data', 'rigs', 'marretao_rc04c31.json')
    with open(saida, 'w') as f:
        json.dump(base, f, ensure_ascii=False, indent=1)
    lin = c31.mede(sq)
    r = c31.resumo(lin)
    print('volta %s: giro máx %.1f°/q · total %.0f° · caminho %.0f px · fora do alvo ≥ %.1f px · cotovelo %.1f/%.1f · '
          'mão–ombro ≥ %.1f' % (volta, r['giro_max'], r['giro_tot'], r['caminho'], r['dentro'], r['ac0'], r['ac1'],
                                r['mao_ombro']))
    print('ok', os.path.normpath(saida))
