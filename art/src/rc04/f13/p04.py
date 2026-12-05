#!/usr/bin/env python3
"""RC04 F1.3 — P04: síntese revisada (10 momentos) no rig real em réplica. Nada entra no jogo.

Seleção por momento (pedido da direção, F1.3):
  1, 2, 3, 6  da P03 (F1.2), sem mudança
  4           P03 com a VISEIRA livre: as mãos vão 12 px para trás (atrás da cabeça) e a cabeça sobe 4° — a viseira
              passa de 0 % para ≥ 90 % visível sem mudar a ordem de desenho (ver `viseira4.png`)
  5           P03 com a transição de apoio resolvida — duas versões controladas:
                'passo'  o pé da frente está NO AR (5 px, ponta erguida) e pousa de calcanhar no 6 → quadro de PASSAGEM
                'apoios' o pé da frente fica plantado em 12 do 3 ao 9; só o calcanhar de trás sobe → TRANSFERÊNCIA
  7           refeito a partir do novo impacto: corpo a 75 % do caminho 6 → 8, marreta acelerando (6→7 < 7→8)
  8           I01 (variantes.py) com os pés da P03 (trás −17, frente 19): corpo da P03 mais fundo, braços 0,99/0,99
  9           continuidade da P02 (o corpo passa por cima das mãos) + sustentação da P01 (a face fica no alvo)
  10          recuperação BAIXA da P03, mais perto da guarda: tronco quase em pé, cabeça da marreta embaixo e à frente
              (cabo a 82°, girando sempre no mesmo sentido desde o impacto), pé da frente já recolheu um passo (19 → 13)
Equilíbrio por tipo: estático (1–4, 10), passagem (5 'passo'), transferência dinâmica (5 'apoios', 6–9).
"""
import json
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import lab13 as L  # noqa: E402
import variantes as V  # noqa: E402

E, T = L.E, L.T
_F12 = json.load(open(os.path.join(AQUI, '..', 'f12', 'poses_f12.json')))['propostas']
GUARDA = {'bacia': [0, -41], 'tronco': 0, 'cab': 0, 'marreta': [-36, -81, -145]}
TIPO = ['estático', 'estático', 'estático', 'estático', 'passagem', 'transferência', 'transferência', 'transferência',
        'transferência', 'estático']
TIPO_APOIOS = TIPO[:4] + ['transferência'] + TIPO[5:]


def _p03(i):
    q = dict(_F12['P03']['poses'][i])
    q.pop('_medidas', None)
    return q


def _mix(a, b, u, chaves=('bgiro', 'lombar', 'tronco', 'cab', 'giro')):
    o = {'bacia': [a['bacia'][k] + (b['bacia'][k] - a['bacia'][k]) * u for k in (0, 1)]}
    for k in chaves:
        o[k] = round(a.get(k, 0) + (b.get(k, 0) - a.get(k, 0)) * u, 2)
    o['ombro'] = [round(a.get('ombro', [0, 0])[k] + (b.get('ombro', [0, 0])[k] - a.get('ombro', [0, 0])[k]) * u, 2)
                  for k in (0, 1)]
    return o


# impacto = I01 com os pés da P03 (busca semeada de variantes.py com pés fixos; mesma nota, mesmos critérios)
V8 = [-28, 40, 0.7, 4, 62, -17.5, 1, 4, 8, 19, -17]


def impacto():
    p, J, m, vis = V.avalia(V8)
    return p


def momento4():
    q = _p03(3)
    q.pop('marreta', None)
    q.update({'maos': [-20, -84, -100], 'cab': 20})
    return q


def momento5(versao):
    """P03 5 com a viseira livre (mãos 14 px para trás, cabeça +4°: 0 % → 97 % visível; é a pose que SEGURA a carga)
    e o apoio resolvido em uma das duas versões."""
    q = _p03(4)
    J = E.junta(q)
    m = (J['mao0'] + J['mao1']) / 2
    q['maos'] = [round(m.real - 14, 2), round(m.imag, 2), q.pop('marreta')[2]]
    q['cab'] = q['cab'] + 4
    if versao == 'passo':
        q['pes'] = {'t': [-17, 10, 0], 'f': [15.5, -12, 5]}
    else:
        q['pes'] = {'t': [-17, 10, 0], 'f': [12, 0, 0]}
        q['bacia'] = [q['bacia'][0] + 2, q['bacia'][1]]
    return q


# espaçamento da descida (T01): a cabeça da marreta tem de ACELERAR até o contato. Com o 6 da P03 intacto, a face
# andava 12 → 40 → 24 → 31 px/quadro (freava no 7). O 6 mantém o CORPO da P03 e só atrasa a marreta (−64° → −75°); as mãos seguem
# frações do caminho 5 → 8 (o chicote: as mãos freiam no fim enquanto a cabeça acelera).
ANG6, F6 = -75.0, 0.45
ANG7, F7 = -55.0, 0.8


def _maos(q):
    J = E.junta(q)
    return (J['mao0'] + J['mao1']) / 2


def momento6(versao, q5=None, q8=None):
    q = _p03(5)
    q['pes'] = {'t': [-17, 14, 0], 'f': [19, -8, 0] if versao == 'passo' else [12, 0, 0]}
    if q5 is not None:
        m5, m8 = _maos(q5), _maos(q8)
        m = m5 + (m8 - m5) * F6
        q.pop('marreta', None)
        q['maos'] = [round(m.real, 2), round(m.imag, 2), ANG6]
    return q


def momento7(versao, q6, q8, q5=None):
    """Corpo a 75 % de 6 → 8; marreta: cabo a ANG7 e mãos a F7 do caminho 5 → 8."""
    m5 = _maos(q5) if q5 is not None else _maos(q6)
    m8 = _maos(q8)
    m7 = m5 + (m8 - m5) * F7
    q = _mix(q6, q8, 0.75)
    q['maos'] = [round(m7.real, 2), round(m7.imag, 2), ANG7]
    q['pes'] = {'t': [-17, 12, 0], 'f': [19, 0, 0] if versao == 'passo' else [12, 0, 0]}
    return q


def momento9(q8, versao):
    """P01: a face FICA no alvo (sustentação; assenta 0,5° no sentido do golpe, nunca ao contrário). P02: o corpo
    continua — passa por cima das mãos (bacia 4 px à frente e 2 acima, tronco +6°), o calcanhar de trás sobe mais e a
    cabeça recebe o tranco. Os braços estavam no limite no impacto: o corpo NÃO pode continuar para baixo sem levantar a
    marreta (testado: o rig corrige o pivô), só para a frente."""
    q = dict(q8)
    q['bacia'] = [q8['bacia'][0] + 4, q8['bacia'][1] - 2]
    q['tronco'] = q8['tronco'] + 6
    q['lombar'] = q8['lombar'] + 2
    q['cab'] = q8['cab'] + 6
    hx, hy, _ = L.golpe_topo(V8[4], -17.0)
    q['marreta'] = [hx, hy, -17.0]
    q['pes'] = {'t': [-17, 12, 0], 'f': [V8[9] if versao == 'passo' else 12, 0, 0]}
    return q


def momento10(versao):
    """Recuperação BAIXA da P03 (cabeça da marreta embaixo, à frente, perto do chão), mais perto da guarda: tronco
    quase em pé, mãos entre as da P03·10 e as da guarda. O cabo gira SEMPRE no mesmo sentido desde o impacto
    (−17° → 0° → 82° → guarda 215°): a marreta 'rola' para baixo e volta por trás, nunca por cima.
    Pés: o de TRÁS acompanha o corpo (passo −17 → −9 entre +3 e +8, com o peso ainda sobre o pé da frente); o da
    frente só volta depois (+11 → +15), quando o peso já passou para trás — nenhum pé sai do chão com o peso em cima."""
    return {'bacia': [1, -38.5], 'bgiro': 2, 'lombar': 4, 'tronco': 6, 'cab': 4, 'ombro': [1, 2], 'giro': 0,
            'maos': [13, -60, 82], 'pes': {'t': [-9, 0, 0], 'f': [19 if versao == 'passo' else 12, 0, 0]}}


def puxada(q9, q10):
    """Chave intermediária da volta (+6, só nos microtestes). A face sai do alvo DESLIZANDO para trás sobre o topo
    (cabo parado em −17°) enquanto o corpo sobe e recua; só quando a cabeça chega à frente do alvo (x ≈ 40) ela cai,
    girando no sentido do golpe até a pose 10. Medido no T03: girar para baixo direto (P03, e a 1ª versão da P04)
    enfia a cabeça 9–13 px dentro do alvo; puxar antes não dá (os braços não alcançam com o corpo ainda à frente)."""
    q = _mix(q9, q10, 0.7)
    q['marreta'] = [40.0, -83.5, -17.0]
    q['pes'] = {'t': [-12, 0, 3], 'f': list(q10['pes']['f'])}     # pé de trás no fim do passo (só para o rig)
    q['_sem_pes'] = True
    return q


def passagem_guarda(q10):
    """Chave intermediária da volta à guarda (+12, só nos microtestes): as mãos sobem 6 px enquanto a marreta passa
    por trás (cabo a 150°) — sem ela, o meio do caminho 10 → guarda arrasta a cabeça 2 px no chão e o rig corrige o
    pivô em até 3,9 px (T03)."""
    q = _mix(q10, GUARDA, 0.5)
    q['maos'] = [8.0, -66.0, 150.0]
    q['pes'] = {'t': [-9, 0, 0], 'f': list(q10['pes']['f'])}
    q['_sem_pes'] = True
    return q


def chaves(versao='passo'):
    """[pose limpa (resolvida)] × 10 para a versão de apoio dada."""
    q8 = impacto()
    if versao != 'passo':
        q8['pes'] = {'t': [-17, 8, 0], 'f': [12, 0, 0]}
    r5, _ = E.resolve(momento5(versao))
    q6 = momento6(versao, r5, q8)
    brutas = [_p03(0), _p03(1), _p03(2), momento4(), momento5(versao), q6, None, q8, None, momento10(versao)]
    r6, _ = E.resolve(q6)
    brutas[6] = momento7(versao, r6, q8, r5)
    brutas[8] = momento9(q8, versao)
    out, rel = [], []
    for i, p in enumerate(brutas):
        p = dict(p)
        q, r = E.resolve(p)
        q, r2 = E.resolve(q)
        out.append(q)
        if r + r2:
            rel.append('%d: %s' % (i + 1, '; '.join(r + r2)))
    return out, rel


def confere(seq, nome='P04'):
    pr = []
    for i, q in enumerate(seq):
        J = E.junta(q)
        pr += [p for p in E.confere('%s %d' % (nome, i + 1), J, impacto=False)
               if i != 7 and 'dentro do alvo' not in p or i != 7]
    return pr


if __name__ == '__main__':
    for versao in ('passo', 'apoios'):
        seq, rel = chaves(versao)
        print(versao, rel)
        for i, q in enumerate(seq):
            J = E.junta(q)
            print(' %2d %-13s %s · viseira %d%%' % (i + 1, (TIPO if versao == 'passo' else TIPO_APOIOS)[i], E.resumo(J), round(L.viseira_visivel(J) * 100)),
                  J['avisos'] or '')
        hs = [E.junta(q)['ferr_fim'] for q in seq]
        print('  cabeça da marreta 6→7 %.1f px · 7→8 %.1f px' % (abs(hs[6] - hs[5]), abs(hs[7] - hs[6])))
