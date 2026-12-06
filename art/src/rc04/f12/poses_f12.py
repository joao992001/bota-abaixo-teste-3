#!/usr/bin/env python3
"""RC04 F1.2 — três propostas de direção corporal para a marretada PESADA do Marretão (10 momentos cada).

Formato = o das poses do rig (`golpes.pesado.poses` em data/rigs/marretao_rc04c2.json) + 'pes', 'maos' e 'golpe'
(ver estudo.py). Olhando para a direita: x para a frente, y para BAIXO, chão y = 0, raiz = meio dos pés na guarda.
Tronco/lombar/bacia/cabeça em graus (+ = inclina para a frente); marreta: ângulo do cabo (0 = frente, −90 = para cima).
O alvo é o boneco de treino a 62 px (caixa x 49…75, y −70…0); no impacto a FACE encosta no TOPO dele.

Referências traduzidas em pose (detalhes no registro docs/revisoes/rc04_f12_poses.md):
  M376 = Muybridge, Animal Locomotion pl. 376 (1887, domínio público), ferreiro de perfil, marreta com as duas mãos;
  M377 = pl. 377 (dois ferreiros; o batedor gira a marreta por baixo e por trás).

Uso: python3 art/src/rc04/f12/pranchas.py   (confere, desenha as pranchas e grava poses_f12.json ao lado)
"""
import json
import os

GUARDA = {'bacia': [0, -41], 'tronco': 0, 'cab': 0, 'marreta': [-36, -81, -145]}   # guarda viva do motor (= C2)

# ======================================================================================== P01 — PESO E SUSTENTAÇÃO
# A marreta é uma CARGA. Base larga e plantada (pés chapados do 3 em diante), nada rápido no corpo; o contrapeso aparece:
# no alto a marreta fica DEITADA atrás da cabeça (pesada demais para ficar em pé) e o peito vai à FRENTE para equilibrar;
# a carga passa por cima num arco longo, puxada pelo corpo inteiro; no impacto o peso desce reto pelas pernas
# (agachamento, bacia atrás do meio dos pés). Depois a marreta pesa: assenta no alvo e é apoiada no chão.
P01 = [
    dict(GUARDA),
    # 2 intenção: o corpo "senta" sob o peso — bacia desce 4 px, ombros caem, cabeça baixa no alvo; a cabeça da
    #   marreta CEDE para trás (a carga atrasa) enquanto as mãos sobem do ombro
    {'bacia': [-2, -37], 'bgiro': 2, 'lombar': 6, 'tronco': 9, 'cab': 6, 'ombro': [0, 2.5],
     'marreta': [-43, -76, -156], 'pes': {'t': [-12, 0, 0], 'f': [10, 0, 0]}},
    # 3 elevação: levanta a carga por cima do ombro com esforço — joelhos seguram, base abre, marreta DEITADA atrás
    {'bacia': [2, -38], 'bgiro': -3, 'lombar': -2, 'tronco': -4, 'cab': 6, 'ombro': [0, -1],
     'maos': [-2, -76, -152], 'pes': {'t': [-22, 0, 0], 'f': [16, 0, 0]}},
    # 4 antecipação máxima: a CARGA atrás puxa e o corpo responde como CONTRAPESO — peito à frente sobre a base larga e
    #   baixa, marreta deitada atrás da cabeça (pesada demais para ficar em pé), joelhos dobrados seguram, viseira no alvo
    {'bacia': [-3, -34.5], 'bgiro': -4, 'lombar': 4, 'tronco': 10, 'cab': -4, 'ombro': [0, -1], 'giro': -2,
     'maos': [-8, -80, -162], 'pes': {'t': [-22, 0, 0], 'f': [16, 0, 0]}},
    # 5 início da transferência: as pernas empurram, a bacia avança e o peito ALAVANCA para trás — a carga passa por
    #   cima (ainda atrás da cabeça); o esforço é do corpo inteiro
    {'bacia': [0, -35.5], 'bgiro': -1, 'lombar': -3, 'tronco': -8, 'cab': 8, 'ombro': [-1, -2],
     'maos': [-5, -84, -124], 'pes': {'t': [-22, 0, 0], 'f': [16, 0, 0]}},
    # 6 descida intermediária: o peito cai para a frente e leva a marreta por cima da cabeça
    {'bacia': [-5, -33], 'bgiro': 4, 'lombar': 14, 'tronco': 20, 'cab': -2, 'ombro': [1, 0],
     'maos': [6, -78, -82], 'pes': {'t': [-22, 0, 0], 'f': [16, 0, 0]}},
    # 7 antes do contato: dobradiça quase completa, braços estendem, a cabeça da marreta logo acima do alvo
    {'bacia': [-9, -31], 'bgiro': 6, 'lombar': 22, 'tronco': 34, 'cab': -8, 'ombro': [2, 2],
     'maos': [14, -66, -48], 'pes': {'t': [-22, 0, 0], 'f': [16, 0, 0]}},
    # 8 IMPACTO: AGACHAMENTO — o peso desce reto pelas pernas (bloco baixo e largo), tronco mais em pé, bacia um pouco
    #   atrás do meio dos pés, braços à frente; a marreta "cai" sobre o alvo com o cabo inclinado
    {'bacia': [-6, -26], 'bgiro': 3, 'lombar': 14, 'tronco': 20, 'cab': -4, 'ombro': [2, 4], 'giro': 1,
     'golpe': [66, -70, -34], 'busca': {'bx': [-4, 4], 'ext': 0.8, 'peso_ang': 0.1}, 'pes': {'t': [-22, 0, 0], 'f': [16, 0, 0]}},
    # 9 dissipação: o peso ASSENTA — afunda mais 1,5 px, os ombros caem, a cabeça baixa (expira); a marreta fica deitada
    {'bacia': [-1, -25], 'bgiro': 3, 'lombar': 18, 'tronco': 24, 'cab': -16, 'ombro': [1, 6], 'giro': 1,
     'golpe': [66, -70, -26, 1.5], 'pes': {'t': [-22, 0, 0], 'f': [16, 0, 0]}},
    # 10 recuperação: tira a marreta do alvo e a APOIA no chão à frente; o corpo se debruça sobre o cabo (descansa o
    #   peso), olhar no alvo
    {'bacia': [-6, -36], 'bgiro': 2, 'lombar': 8, 'tronco': 14, 'cab': -2, 'ombro': [0, 3],
     'marreta': [27, -15, 46], 'pes': {'t': [-22, 0, 0], 'f': [16, 0, 0]}},
]

# ======================================================================================== P02 — TRANSFERÊNCIA E POTÊNCIA
# A força nasce no chão: o pé de trás empurra (calcanhar sobe), a bacia avança e gira primeiro, o peito vem depois, os
# braços puxam e a marreta chega por último (sequência proximal → distal). A subida é um BALANÇO por baixo e por trás
# (o batedor do M377 ~7–10): a marreta ganha embalo antes de subir. No impacto uma linha longa vai da ponta do pé de
# trás à cabeça da marreta, com passo do pé da frente.
P02 = [
    dict(GUARDA),
    # 2 intenção: o pé de trás recua (abre a base para empurrar), a bacia gira para trás, a marreta DESCE do ombro
    {'bacia': [-3, -39], 'bgiro': -7, 'lombar': 2, 'tronco': 4, 'cab': 2, 'ombro': [0, 1],
     'maos': [-4, -58, -170], 'pes': {'t': [-17, 0, 0], 'f': [9, 0, 0]}},
    # 3 elevação: balanço BAIXO por trás — a cabeça da marreta passa atrás da perna de trás, o tronco se inclina sobre a
    #   perna da frente para equilibrar (M377 ~8)
    {'bacia': [-3, -37], 'bgiro': -10, 'lombar': 6, 'tronco': 12, 'cab': -4, 'ombro': [0, 2], 'giro': -2,
     'maos': [-12, -50, 160], 'pes': {'t': [-20, 0, 0], 'f': [10, 0, 0]}},
    # 4 antecipação máxima: o balanço levou a marreta ao alto, por trás; mola carregada — bacia sobre o pé de trás,
    #   tronco enrolado para trás, BAIXA sobre o joelho de trás dobrado (a mola é a perna), ponta do pé da frente leve
    {'bacia': [-10, -34.5], 'bgiro': -14, 'lombar': -18, 'tronco': -30, 'cab': 20, 'ombro': [-2, -3], 'giro': -3,
     'maos': [-15, -76, -135], 'pes': {'t': [-22, 0, 0], 'f': [12, -6, 0]}},
    # 5 início da transferência: a BACIA dispara para a frente e gira; o peito ainda atrás (alongamento); a marreta
    #   ainda lá em cima (atraso); calcanhar de trás sobe, pé da frente no ar num passo
    {'bacia': [3, -37.5], 'bgiro': 5, 'lombar': -2, 'tronco': -16, 'cab': 12, 'ombro': [-2, -3], 'giro': -2,
     'maos': [-6, -86, -114], 'pes': {'t': [-22, 14, 0], 'f': [19, 0, 4]}},
    # 6 descida intermediária: o pé da frente planta; o peito chicoteia, os braços puxam a marreta por cima
    {'bacia': [7, -35], 'bgiro': 8, 'lombar': 12, 'tronco': 16, 'cab': 0, 'ombro': [1, -1], 'giro': 1,
     'maos': [14, -78, -64], 'pes': {'t': [-23, 20, 0], 'f': [24, 0, 0]}},
    # 7 antes do contato: corpo longo na diagonal, braços estendidos, marreta a 45° (ainda sem cruzar o alvo)
    {'bacia': [9, -33.5], 'bgiro': 9, 'lombar': 22, 'tronco': 32, 'cab': -6, 'ombro': [3, 1], 'giro': 2,
     'maos': [24, -68, -46], 'pes': {'t': [-24, 18, 0], 'f': [24, 0, 0]}},
    # 8 IMPACTO: UMA LINHA do pé de trás (calcanhar no ar, perna esticada) pela bacia e costas até a marreta; o joelho
    #   da frente, dobrado sobre o pé que plantou, segura; cabeça olha o contato
    {'bacia': [4, -31], 'bgiro': 10, 'lombar': 30, 'tronco': 36, 'cab': -8, 'ombro': [3, 2], 'giro': 3,
     'golpe': [60, -70, -38], 'busca': {'bx': [0, 12], 'ext': 0.92, 'peso_ang': 0.1}, 'pes': {'t': [-24, 16, 0], 'f': [24, 0, 0]}},
    # 9 dissipação: a marreta QUICA para cima e o corpo segue além (a energia continua); o calcanhar de trás desce
    {'bacia': [6, -31], 'bgiro': 10, 'lombar': 44, 'tronco': 50, 'cab': -6, 'ombro': [3, 3], 'giro': 2,
     'marreta': [54, -95, -52], 'pes': {'t': [-24, 8, 0], 'f': [24, 0, 0]}},
    # 10 recuperação: recolhe — puxa a marreta para o quadril (cabo deitado, cabeça à frente e baixa), o peso volta para a
    #   perna de trás e o pé da frente recua; daí a marreta vira para o ombro
    {'bacia': [-2, -38], 'bgiro': -4, 'lombar': 0, 'tronco': 2, 'cab': 0, 'ombro': [-1, 2],
     'maos': [-14, -50, 28], 'pes': {'t': [-20, 0, 0], 'f': [16, 0, 0]}},
]

# ======================================================================================== P03 — SÍNTESE EXPRESSIVA
# "O operário": decide, sobe reto, cai com o corpo e segura o golpe no chão. Do P02: a sequência (bacia → peito → braços
# → marreta; a marreta fica no alto enquanto o corpo já desce) e o passo do pé da frente. Do P01: o contrapeso da bacia
# no impacto e a base que segura. Do M376: subida vertical alta (~1–2), descida puxada pela dobradiça do quadril com a
# marreta ainda em cima (~3–4), impacto em triângulo (~6) e recuperação com a marreta pendurada (~11).
# Personalidade: a viseira trava no alvo do 2 ao 10; os ombros "travam" (sobem no alto, descem no impacto); sem elástico.
P03 = [
    dict(GUARDA),
    # 2 intenção: estalo de máquina — a cabeça vira para o alvo, os ombros esquadram e a marreta DESCOLA do ombro
    #   (sobe 7 px); pequena carga nos joelhos
    {'bacia': [-1, -38.5], 'bgiro': 0, 'lombar': 2, 'tronco': 3, 'cab': 6, 'ombro': [0, 0],
     'marreta': [-35, -93, -136], 'pes': {'t': [-12, 0, 0], 'f': [11, 0, 0]}},
    # 3 elevação: subida RETA (empurra para o alto), o corpo se estica de baixo para cima
    {'bacia': [0, -39.5], 'bgiro': -2, 'lombar': -2, 'tronco': -6, 'cab': 8, 'ombro': [0, -2],
     'maos': [-4, -76, -122], 'pes': {'t': [-17, 0, 0], 'f': [12, 0, 0]}},
    # 4 antecipação máxima: alto e vertical — corpo inteiro estendido em arco invertido, marreta EM PÉ atrás da cabeça
    {'bacia': [4, -40.5], 'bgiro': -6, 'lombar': -12, 'tronco': -20, 'cab': 16, 'ombro': [-1, -4], 'giro': -2,
     'maos': [-8, -87, -100], 'pes': {'t': [-17, 0, 0], 'f': [12, 0, 0]}},
    # 5 início da transferência: o corpo CAI sob a marreta — bacia desce e recua, joelhos dobram, calcanhar de trás
    #   descola; o pé da frente desliza à frente; a marreta continua no alto (M376 ~3)
    {'bacia': [-1, -36], 'bgiro': 2, 'lombar': 2, 'tronco': 2, 'cab': 4, 'ombro': [-1, -3],
     'maos': [-1, -86, -97], 'pes': {'t': [-17, 10, 0], 'f': [16, 0, 2]}},
    # 6 descida intermediária: dobradiça a meio, braços ainda altos — a marreta vertical sobre a viseira (M376 ~4)
    {'bacia': [-4, -33.5], 'bgiro': 5, 'lombar': 14, 'tronco': 22, 'cab': -4, 'ombro': [1, -1],
     'maos': [8, -78, -64], 'pes': {'t': [-17, 14, 0], 'f': [19, 0, 0]}},
    # 7 antes do contato: braços estendem e a marreta passa a 45°, o joelho da frente começa a receber
    {'bacia': [-5, -31.5], 'bgiro': 7, 'lombar': 24, 'tronco': 36, 'cab': -10, 'ombro': [2, 1], 'giro': 1,
     'maos': [16, -66, -46], 'pes': {'t': [-17, 12, 0], 'f': [19, 0, 0]}},
    # 8 IMPACTO: DOBRADIÇA — bacia atrás do meio dos pés, costas retas (lombar = peito), braços estendidos, ombros
    #   travados para baixo, viseira no contato; o calcanhar de trás quase no chão: o golpe é SEGURADO pela base (M376 ~6)
    {'bacia': [-9, -30], 'bgiro': 8, 'lombar': 46, 'tronco': 50, 'cab': -18, 'ombro': [3, 4], 'giro': 2,
     'golpe': [58, -70, -30], 'busca': {'bx': [-4, 4], 'ext': 0.85, 'peso_ang': 0.05}, 'pes': {'t': [-17, 4, 0], 'f': [19, 0, 0]}},
    # 9 dissipação: a marreta fica plantada no alvo; a bacia sobe 1 px e a VISEIRA levanta para conferir o estrago
    {'bacia': [-7, -31], 'bgiro': 7, 'lombar': 40, 'tronco': 46, 'cab': -2, 'ombro': [2, 3], 'giro': 1,
     'golpe': [59, -70, -24, 3], 'busca': {'bx': [-4, 4], 'ext': 0.85}, 'pes': {'t': [-17, 0, 0], 'f': [19, 0, 0]}},
    # 10 recuperação: endireita com a marreta PENDURADA na frente (cabeça rente ao chão, M376 ~11), viseira no alvo;
    #   daqui a marreta volta ao ombro por baixo, nunca por cima da cabeça
    {'bacia': [-3, -37.5], 'bgiro': 2, 'lombar': 8, 'tronco': 12, 'cab': -4, 'ombro': [1, 3],
     'maos': [21, -63, 86], 'pes': {'t': [-16, 0, 0], 'f': [14, 0, 0]}},
]

PROPOSTAS = {'P01': P01, 'P02': P02, 'P03': P03}
NOMES = {'P01': 'Peso e sustentação', 'P02': 'Transferência e potência', 'P03': 'Síntese expressiva'}


def grava(seqs=None):
    """Grava poses_f12.json com as poses JÁ RESOLVIDAS (as mesmas desenhadas nas pranchas: sem correção escondida)."""
    import pranchas as PR
    E = PR.E
    seqs = seqs or PR.sequencias()
    out = {'nota': ('RC04 F1.2 — estudo de poses-chave (NÃO é animação; não é lido pelo jogo). Formato das poses do rig '
                    '+ pes {t,f: [x, rol, alt]}; marreta já resolvida (no impacto a borda da face encosta no alvo). '
                    'Gerado por art/src/rc04/f12/pranchas.py a partir de poses_f12.py.'),
           'momentos': E.MOMENTOS, 'alvo_dist': E.ALVO_DIST, 'propostas': {}}
    for k in PROPOSTAS:
        poses = []
        for _, J, q in seqs[k]:
            q = {c: v for c, v in q.items() if c != 'golpe'}
            q['marreta'] = [round(v, 2) for v in q['marreta']]
            b0, b1 = J['base']
            q['_medidas'] = {'bracos': [round(J['ext'][0], 2), round(J['ext'][1], 2)],
                             'equilibrio_px': round(min(J['cm'].real - b0, b1 - J['cm'].real), 1),
                             'borda_alvo_px': round(J['toque'], 2)}
            poses.append(q)
        out['propostas'][k] = {'nome': NOMES[k], 'poses': poses}
    arq = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'poses_f12.json')
    open(arq, 'w').write(json.dumps(out, ensure_ascii=False, indent=1) + '\n')
    return arq


if __name__ == '__main__':
    print(grava())
