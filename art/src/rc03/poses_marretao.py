#!/usr/bin/env python3
"""RC03c — POSES-CHAVE do Marretão (direção de animação). Cada pose está nos canais do rig (ver boneco_rig.py).

Tempos em QUADROS a 60/s, alinhados ao jogo (data/controller.json): pesado acerta em 0,40 s (24 q), hitstop 0,085 s (5 q);
rápido acerta em 0,05 s (3 q), ativo 0,06 s; corrida 576 px/s, arranque ~6 q, parada ~7 q, virada ~11 q.
Alvo de treino a 62 px (saco de x 49 a 75, topo em y −70) — como no laboratório.

Uso: python3 art/src/rc03/poses_marretao.py [folha SEQ] → art/out/rc03/...
"""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from boneco_rig import D, Pincel, Tela, monta, rad  # noqa: E402

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..'))
SAIDA = os.path.join(RAIZ, 'art/out/rc03')
ALVO = (62, 26, 70)   # x do centro, largura, altura do saco (topo em y = −70)

# ------------------------------------------------------------------ MARRETADA PESADA (referência de qualidade)
# Ideia: silhueta ALTA e VERTICAL na preparação (peso no pé de trás, costas arqueadas, marreta em pé) × silhueta BAIXA e
# DIAGONAL no contato (peso no pé da frente, tronco dobrado, braços e cabo numa linha só descendo no alvo).
# Trajetória da cabeça da marreta: um círculo grande — desce atrás (antecipação), sobe por trás até o alto, cai na frente.
PESADO = [
    ('GUARDA', 0, 'K', {
        'pe_t': (-10, 0, 0), 'pe_f': (10, 0, 0), 'bx': 0, 'bh': 38.5, 'bac': 2, 'lomb': 2, 'peito': 3, 'cab': -5,
        'omb': (0, 1), 'piv': (14, -1), 'ferr': -140}),
    ('ANTECIPA', 6, 'K', {   # agacha e a marreta cai para trás e para baixo (o contrário de onde vai)
        'pe_t': (-10, 0, 0), 'pe_f': (10, 0, 0), 'bx': -2, 'bh': 33, 'bac': 6, 'lomb': 7, 'peito': 6, 'cab': -16,
        'omb': (0, 2), 'giro': -4, 'piv_mundo': (-4, -36), 'ferr': -192}),
    ('ARMADA', 16, 'K', {   # tudo para cima e para trás: peso no pé de trás, passo à frente com a ponta erguida
        'pe_t': (-12, 0, 0), 'pe_f': (17, -16, 0), 'bx': -5, 'bh': 39, 'bac': -6, 'lomb': -10, 'peito': -8, 'cab': 12,
        'omb': (-1, -5), 'giro': -6, 'piv_mundo': (-14, -82), 'ferr': -108}),
    ('ARRASTO', 21, 'Q', {   # o corpo desce primeiro (pé da frente planta, bacia vai à frente); a marreta ainda em pé
        'pe_t': (-12, 8, 0), 'pe_f': (19, 0, 0), 'bx': 3, 'bh': 33, 'bac': 9, 'lomb': 10, 'peito': 7, 'cab': -14,
        'omb': (2, -2), 'giro': 3, 'piv_mundo': (0, -82), 'ferr': -100}),
    ('CONTATO', 24, 'K', {   # pé de trás empurra → bacia → coluna → braços → cabo → cabeça no topo do alvo: UMA linha
        'pe_t': (-14, 22, 0), 'pe_f': (20, 0, 0), 'bx': 2, 'bh': 30, 'bac': 10, 'lomb': 12, 'peito': 10, 'cab': -22,
        'omb': (3, 2), 'giro': 6, 'piv_mundo': (2.5, -44.6), 'ferr': -35}),
    ('CHÃO', 33, 'K', {   # o alvo voa; a marreta segue e crava no chão; o corpo vai junto (mais fundo)
        'pe_t': (-14, 26, 0), 'pe_f': (20, 0, 0), 'bx': 5, 'bh': 27, 'bac': 13, 'lomb': 14, 'peito': 12, 'cab': -26,
        'omb': (3, 4), 'giro': 6, 'piv_mundo': (16, -44), 'ferr': 30}),
    ('ASSENTA', 42, 'Q', {   # quica de leve; o peito sobe um pouco, ombros caem (solta o ar)
        'pe_t': (-14, 12, 0), 'pe_f': (20, 0, 0), 'bx': 4, 'bh': 29, 'bac': 11, 'lomb': 11, 'peito': 8, 'cab': -20,
        'omb': (2, 5), 'giro': 4, 'piv_mundo': (15, -46), 'ferr': 27}),
    ('ALAVANCA', 54, 'K', {   # bacia recua e sobe primeiro; os braços puxam a marreta do chão (corpo faz contrapeso)
        'pe_t': (-12, 0, 0), 'pe_f': (18, 0, 0), 'bx': -2, 'bh': 34, 'bac': -2, 'lomb': -4, 'peito': -2, 'cab': 4,
        'omb': (-1, 1), 'giro': -2, 'piv_mundo': (12, -52), 'ferr': -55}),
    ('GUARDA', 66, 'K', {
        'pe_t': (-10, 0, 0), 'pe_f': (10, 0, 0), 'bx': 0, 'bh': 38.5, 'bac': 2, 'lomb': 2, 'peito': 3, 'cab': -5,
        'omb': (0, 1), 'piv': (14, -1), 'ferr': -140}),
]

# ------------------------------------------------------------------ GOLPE RÁPIDO (3 q até o contato, como no jogo)
# Ideia: o QUADRIL dá o tranco — enrola para trás (2 q), estala para a frente com um passinho; ombros vêm logo atrás e a
# marreta chicoteia curta de cima para baixo. Corpo compacto (não dobra como no pesado): pronto para o próximo.
RAPIDO = [
    ('GUARDA', 0, 'K', {
        'pe_t': (-10, 0, 0), 'pe_f': (10, 0, 0), 'bx': 0, 'bh': 38.5, 'bac': 2, 'lomb': 2, 'peito': 3, 'cab': -5,
        'omb': (0, 1), 'piv': (14, -1), 'ferr': -140}),
    ('ENROLA', 2, 'K', {   # quadril e ombros giram para trás, peso no pé de trás, calcanhar da frente sobe
        'pe_t': (-10, 0, 0), 'pe_f': (10, 12, 0), 'bx': -3, 'bh': 37, 'bac': -4, 'lomb': -3, 'peito': -2, 'cab': 6,
        'omb': (-2, -1), 'giro': -9, 'piv_mundo': (3, -56), 'ferr': -168}),
    ('CONTATO', 4, 'K', {   # quadril estala à frente com passinho; ombros chegam; marreta desce no topo do alvo
        'pe_t': (-10, 0, 0), 'pe_f': (17, 0, 0), 'bx': 3, 'bh': 34, 'bac': 6, 'lomb': 6, 'peito': 5, 'cab': -12,
        'omb': (3, 1), 'giro': 7, 'piv_mundo': (2.5, -49.5), 'ferr': -30}),
    ('REBOTE', 9, 'Q', {   # a marreta quica no alvo e volta um pouco; tronco recua; já dá para golpear de novo
        'pe_t': (-10, 0, 0), 'pe_f': (16, 0, 0), 'bx': 1, 'bh': 35, 'bac': 3, 'lomb': 3, 'peito': 2, 'cab': -8,
        'omb': (1, 0), 'giro': 3, 'piv_mundo': (4, -54), 'ferr': -62}),
    ('GUARDA', 16, 'K', {
        'pe_t': (-10, 0, 0), 'pe_f': (12, 0, 0), 'bx': 0, 'bh': 38.5, 'bac': 2, 'lomb': 2, 'peito': 3, 'cab': -5,
        'omb': (0, 1), 'piv': (14, -1), 'ferr': -140}),
]

# ------------------------------------------------------------------ CORRIDA · FREADA · VIRADA
# Corrida: o peso da marreta nas costas inclina o corpo à frente (contrapeso); passada curta e pesada; a cabeça da
# marreta atrasa 1–2 q em relação ao ombro (desce na BAIXA, sobe no IMPULSO). Freada: os pés param, o peito e a marreta
# continuam (tranco) e voltam assentando. Virada: a CABEÇA olha primeiro, o corpo vira em 1 quadro, a marreta passa por
# cima da cabeça atrasada, os pés ainda derrapam no sentido antigo.
CORRE = {'bac': 4, 'lomb': 5, 'peito': 5, 'cab': -12, 'omb': (0, 1), 'piv': (13, 0)}
LOCO = [
    ('ARRANCA', 0, 'K', {   # 1º quadro do movimento: tomba à frente, pé de trás empurra, marreta fica para trás
        'pe_t': (-16, 28, 0), 'pe_f': (10, 0, 6), 'bx': 4, 'bh': 34, 'bac': 8, 'lomb': 10, 'peito': 10, 'cab': -24,
        'omb': (1, 2), 'giro': 4, 'piv': (12, 1), 'ferr': -166}),
    ('CONTATO', 6, 'K', dict(CORRE, **{   # pé da frente toca de calcanhar, perna de trás estendida
        'pe_t': (-22, 24, 3), 'pe_f': (20, -12, 0), 'bx': 0, 'bh': 36.5, 'giro': -4, 'ferr': -140})),
    ('BAIXA', 8, 'K', dict(CORRE, **{   # o peso cai: joelho dobra, bacia no ponto mais baixo, marreta e ombro descem
        'pe_t': (-18, 10, 9), 'pe_f': (8, 0, 0), 'bx': 0, 'bh': 33, 'bac': 6, 'peito': 7, 'giro': -2,
        'omb': (0, 3), 'ferr': -152})),
    ('PASSAGEM', 9, 'Q', dict(CORRE, **{   # perna livre passa por baixo, bacia sobe
        'pe_t': (2, 0, 12), 'pe_f': (0, 0, 0), 'bx': 0, 'bh': 36, 'giro': 0, 'ferr': -146})),
    ('IMPULSO', 11, 'K', dict(CORRE, **{   # perna de apoio empurra atrás, corpo no alto, marreta sobe atrasada
        'pe_t': (18, -8, 7), 'pe_f': (-12, 30, 0), 'bx': 0, 'bh': 39, 'bac': 2, 'peito': 4, 'giro': 4,
        'omb': (0, -1), 'ferr': -132})),
    ('PLANTA', 0, 'K', {   # FREADA q0: pé da frente crava de calcanhar, bacia recua e desce; peito ainda vai à frente
        'pe_t': (-8, 0, 0), 'pe_f': (24, -20, 0), 'bx': -5, 'bh': 32, 'bac': -5, 'lomb': 4, 'peito': 10, 'cab': -10,
        'omb': (1, 1), 'piv': (13, 0), 'ferr': -118}),
    ('TRANCO', 4, 'K', {   # pés parados derrapando; peito e cabeça passam da conta; marreta vem por cima do ombro
        'pe_t': (-8, 0, 0), 'pe_f': (22, 0, 0), 'bx': -2, 'bh': 30, 'bac': 2, 'lomb': 8, 'peito': 14, 'cab': 4,
        'omb': (3, 2), 'giro': 3, 'piv': (14, -3), 'ferr': -84}),
    ('ASSENTA', 11, 'K', {   # tudo volta e passa um pouco para trás; a marreta cai no ombro (ombro afunda com o peso)
        'pe_t': (-9, 0, 0), 'pe_f': (14, 0, 0), 'bx': -1, 'bh': 35, 'bac': -2, 'lomb': -3, 'peito': -2, 'cab': -2,
        'omb': (-1, 4), 'piv': (13, 1), 'ferr': -152}),
    ('OLHA', 0, 'K', {   # VIRADA q0: freia e a CABEÇA já olha para trás (intenção em 1 quadro)
        'pe_t': (-10, 0, 0), 'pe_f': (24, -18, 0), 'bx': -4, 'bh': 33, 'bac': -4, 'lomb': 2, 'peito': 6, 'cab': -6,
        'omb': (0, 1), 'piv': (13, 0), 'ferr': -122, 'cab_esp': True}),
    ('VIRA', 2, 'K', {   # o corpo vira (espelhado) com os pés onde estavam; a marreta ainda aponta para o lado antigo
        'esp': True, 'pe_t': (-24, 0, 0), 'pe_f': (10, 0, 0), 'bx': -2, 'bh': 32, 'bac': 8, 'lomb': 6, 'peito': 6,
        'cab': -14, 'omb': (1, 0), 'giro': 4, 'piv': (14, -4), 'ferr': -52}),
    ('EMPURRA', 6, 'K', {   # empurra para o lado novo; a marreta passa por cima da cabeça e assenta no outro ombro
        'esp': True, 'pe_t': (-18, 28, 0), 'pe_f': (12, 0, 5), 'bx': 4, 'bh': 34, 'bac': 8, 'lomb': 10, 'peito': 9,
        'cab': -22, 'omb': (1, 2), 'giro': 4, 'piv': (12, 1), 'ferr': -118}),
]

SEQS = {'pesado': PESADO, 'rapido': RAPIDO, 'loco': LOCO}


def alvo(pc, cor=(0xc8, 0xa0, 0x6a, 255)):
    x, w, h = ALVO
    pc.poligono([complex(x - w / 2, -h), complex(x + w / 2, -h), complex(x + w / 2, -22), complex(x - w / 2, -22)], cor)
    pc.poligono([complex(x - 3, -22), complex(x + 3, -22), complex(x + 3, -6), complex(x - 3, -6)], (0x7d, 0x85, 0x91, 255))
    pc.poligono([complex(x - 22, -6), complex(x + 22, -6), complex(x + 22, 0), complex(x - 22, 0)], (0x4a, 0x50, 0x5c, 255))
    pc.poligono([complex(x - w / 2, -50), complex(x + w / 2, -50), complex(x + w / 2, -46), complex(x - w / 2, -46)],
                (0xb8, 0x3a, 0x34, 255))


def folha(seq, k=2.4, W=260, H=430, com_alvo=True):
    from PIL import Image, ImageDraw
    poses = SEQS[seq]
    t = Tela(W * len(poses), H, (0xec, 0xef, 0xf3))
    for i, (nome, q, tipo, pose) in enumerate(poses):
        pc = Pincel(t, i * W + W * 0.42, H - 40, k, espelho=pose.get('esp', False))
        pc.linha([complex(-60, 0), complex(80, 0)], (0x9a, 0x7a, 0x55, 255), 2)
        if com_alvo:
            alvo(pc)
        J = monta(pose)
        pc.robo(J)
        if J['avisos']:
            print(seq, nome, J['avisos'])
    im = t.final()
    dr = ImageDraw.Draw(im)
    for i, (nome, q, tipo, pose) in enumerate(poses):
        dr.text((i * W + 6, 6), '%s  q%d %s' % (nome, q, tipo), fill=(40, 40, 40))
        dr.line([(i * W, 0), (i * W, H)], fill=(200, 200, 200))
    os.makedirs(SAIDA, exist_ok=True)
    out = os.path.join(SAIDA, 'folha_%s.png' % seq)
    im.convert('RGB').save(out)
    print(out)


if __name__ == '__main__':
    if len(sys.argv) > 2 and sys.argv[1] == 'folha':
        folha(sys.argv[2], com_alvo=sys.argv[2] != 'loco')
