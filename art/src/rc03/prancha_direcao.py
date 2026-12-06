#!/usr/bin/env python3
"""RC03c — PRANCHAS de direção de animação do Marretão (poses-chave antes de mexer no rig).

Para cada sequência: poses-chave grandes (linha de ação, centro de massa, apoio), arco da cabeça da marreta quadro a
quadro (espaçamento), silhuetas, régua de tempo alinhada ao jogo e comparação com a RC03b (quadros gravados).
Uso: python3 art/src/rc03/prancha_direcao.py [pesado|rapido|loco|animatic] (sem argumento = todas)
Quadros da RC03b: RC03B_DIR=<pasta com marretao_%04d.jpg> RC03B_LOG=<log da gravação> (layout "lado").
"""
import cmath
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(__file__))
from boneco_rig import D, Pincel, Tela, monta, rad, _cantos  # noqa: E402
import poses_marretao as PM  # noqa: E402

SAIDA = PM.SAIDA
FUNDO = (0xec, 0xef, 0xf3)
TINTA = (0x2b, 0x30, 0x3a)
VERM = (0xd9, 0x3b, 0x2f)
LARANJA = (0xf0, 0x8a, 0x24)
VERDE = (0x2e, 0xa0, 0x5a)
AZUL = (0x2f, 0x7f, 0xd8)
CINZA = (0x8a, 0x92, 0x9e)


def fonte(t, negrito=False):
    return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf' % ('-Bold' if negrito else ''), t)


# ------------------------------------------------------------------ tempo: curvas por trecho, hitstop, interpolação
CURVAS = {   # trecho que CHEGA na chave i: (curva da marreta, curva do corpo) — como `curva`/`curva_corpo` do rig
    'pesado': [None, ('lento', 'lento'), ('lento', 'lento'), ('acelera', 'solta'), ('acelera', 'solta'),
               ('solta', 'solta'), ('lento', 'lento'), ('lento', 'solta'), ('lento', 'lento')],
    'rapido': [None, ('solta', 'solta'), ('acelera', 'solta'), ('solta', 'solta'), ('lento', 'lento')],
}
HITSTOP = {'pesado': (4, 5), 'rapido': (2, 2)}   # (índice da chave de contato, quadros congelados) — controller.json
FERR_K = ('ferr', 'piv')


def ease(nome, u):
    u = min(max(u, 0.0), 1.0)
    if nome == 'acelera':
        return u ** 2.2
    if nome == 'solta':
        return 1 - (1 - u) ** 2.2
    if nome == 'lento':
        return u * u * (3 - 2 * u)
    return u


def _canon(pose):
    """Pose com o pivô no referencial do peito (como o rig interpola piv_x/piv_y)."""
    J = monta(pose)
    p = dict(J['pose'])
    p.pop('piv_mundo', None)
    return p


def quadro(seq, q):
    """Pose interpolada no quadro q (com o hitstop congelando o contato)."""
    ks = PM.SEQS[seq]
    hi, hq = HITSTOP.get(seq, (-1, 0))
    for i in range(1, len(ks)):
        qa, qb = ks[i - 1][1], ks[i][1]
        if q <= qb or i == len(ks) - 1:
            a, b = _canon(ks[i - 1][3]), _canon(ks[i][3])
            q0 = qa + (hq if i - 1 == hi else 0)
            u = 0.0 if q <= q0 else (q - q0) / max(qb - q0, 1)
            cf, cc = CURVAS[seq][i]
            out = {}
            for k in a:
                e = ease(cf if k in FERR_K else cc, u)
                va, vb = a[k], b.get(k, a[k])
                if isinstance(va, bool) or isinstance(va, str):
                    out[k] = va if u < 0.5 else vb
                elif isinstance(va, tuple):
                    out[k] = tuple(x + (y - x) * e for x, y in zip(va, vb))
                else:
                    out[k] = va + (vb - va) * e
            return out
    return _canon(ks[-1][3])


def n_quadros(seq):
    return PM.SEQS[seq][-1][1]


# ------------------------------------------------------------------ anotações sobre uma pose
def face_que_bate(J, sentido=1):
    """Centro da face da cabeça da marreta que lidera o giro (sentido +1 = de cima para a frente/baixo)."""
    cy = D['ferramenta']['cabeca'][1]
    return J['ferr_fim'] + J['ferr_dir'] * 1j * sentido * cy / 2


def apoio(J):
    """Trechos do chão que sustentam o peso (pé no chão: do calcanhar à ponta; calcanhar erguido: só a ponta)."""
    out = []
    for i, ch in enumerate(('pe_t', 'pe_f')):
        x, rol, alt = J['pose'][ch]
        if alt > 0.01:
            continue
        c, p = J['calc%d' % i], J['ponta%d' % i]
        if rol > 4:
            out.append((p.real - 3, p.real + 1))
        elif rol < -4:
            out.append((c.real - 1, c.real + 3))
        else:
            out.append((min(c.real, p.real), max(c.real, p.real)))
    return out


def bezier(a, b, c, n=24):
    return [a * (1 - t) ** 2 + b * 2 * t * (1 - t) + c * t * t for t in (i / n for i in range(n + 1))]


def linha_acao(J, modo):
    """Curva da linha de ação: do pé que empurra/apoia, pela coluna, até a cabeça (ou até a cabeça da marreta)."""
    sup = [i for i in (0, 1) if J['pose'][('pe_t', 'pe_f')[i]][2] <= 0.01]
    i = 0 if 0 in sup else (sup[0] if sup else 0)
    if modo == 'marreta':
        pe = J['ponta0'] if J['pose']['pe_t'][1] > 4 else J['tornozelo0']
        return bezier(pe, J['meio'], J['ferr_fim'])
    if modo == 'frente':
        pe = J['tornozelo1']
    else:
        pe = J['tornozelo%d' % i]
    topo = J['cabeca'] + cmath.exp(1j * J['cabeca_a']) * -12j
    return bezier(pe, J['meio'] + (J['meio'] - (pe + topo) / 2) * 0.6, topo)


def desenha_pose(t, pc, J, anot=True, modo_la='cabeca', alvo=False, fantasma=None):
    pc.linha([complex(-70, 0), complex(95, 0)], (0x9a, 0x7a, 0x55, 255), 2)
    if alvo:
        PM.alvo(pc)
    if fantasma is not None:
        Pincel(t, pc.ox, pc.oy, pc.k, pc.esp, cor_unica=(0x2b, 0x30, 0x3a, 38)).robo(fantasma)
    if anot:
        for a, b in apoio(J):
            pc.linha([complex(a, 2.5), complex(b, 2.5)], VERDE + (255,), 5)
    pc.robo(J)
    if anot:
        pc.linha(linha_acao(J, modo_la), LARANJA + (170,), 5)
        cm = J['cm']
        pc.linha([cm, complex(cm.real, 0)], VERM + (200,), 1.6, tracejada=4)
        pc.circulo(cm, 5, VERM + (255,), contorno=(255, 255, 255, 255), larg=2, px=True)


def silhueta(t, pc, J, cor=(0x1d, 0x21, 0x28, 255)):
    Pincel(t, pc.ox, pc.oy, pc.k, pc.esp, cor_unica=cor).robo(J)


def estrela(dr, c, r, cor=(255, 214, 77, 235)):
    pts = []
    for q in range(16):
        rr = r if q % 2 == 0 else r * 0.36
        a = q * math.tau / 16 + 0.2
        pts.append((c[0] + rr * math.cos(a), c[1] + rr * math.sin(a)))
    dr.polygon(pts, fill=cor)
    dr.ellipse([c[0] - r * 0.27, c[1] - r * 0.27, c[0] + r * 0.27, c[1] + r * 0.27], fill=(255, 255, 255, 255))


def texto_quebrado(dr, xy, txt, f, larg, cor=TINTA, entre=4):
    x, y = xy
    linha = ''
    for pal in txt.split():
        cand = (linha + ' ' + pal).strip()
        if dr.textlength(cand, font=f) > larg and linha:
            dr.text((x, y), linha, font=f, fill=cor)
            y += f.size + entre
            linha = pal
        else:
            linha = cand
    if linha:
        dr.text((x, y), linha, font=f, fill=cor)
        y += f.size + entre
    return y


# ------------------------------------------------------------------ RC03b: quadros gravados (layout "lado")
def rc03b_info():
    log = os.environ.get('RC03B_LOG', '')
    info = {}
    if log and os.path.exists(log):
        for l in open(log):
            if l.startswith('RIG;marretao;'):
                p = l.strip().split(';')
                info[int(p[2])] = (float(p[5]), float(p[6]), float(p[9]), float(p[10]), p[8])
    return info


def rc03b_recorte(info, f, W=300, H=330, painel=1, dx=0.0, dy=0.0):
    d = os.environ.get('RC03B_DIR', '')
    arq = os.path.join(d, 'marretao_%04d.jpg' % f)
    if f not in info or not os.path.exists(arq):
        return None
    x, y, cx, cy, chao = info[f]
    K = 3.0 * 1600 / 1920
    sx = (x - cx) * K + 400 + painel * 800 + dx * K
    sy = (y + 56 - cy) * K + 450 + (0 if chao == 'true' else -40) + dy * K
    return Image.open(arq).crop((int(sx - W * 0.42), int(sy - H + 50), int(sx + W * 0.58), int(sy + 50)))


def sincronia(im, x0, y0, x1):
    """Cabeça da marreta × alvo × hitbox × efeito: RC03b (quadros gravados) × proposta (q23, q24)."""
    dr = ImageDraw.Draw(im, 'RGBA')
    dr.text((x0, y0 - 8), 'SINCRONIA DO IMPACTO — cabeça da marreta × alvo × hitbox × efeito', font=fonte(22, True), fill=TINTA)
    L = 250
    info = rc03b_info()
    cols = []
    for f, nome in ((1086, 'RC03b · quadro antes'), (1087, 'RC03b · quadro do acerto')):
        r = rc03b_recorte(info, f, 300, 300, dx=55, dy=-45) if info else None
        cols.append((nome, r.resize((L, L)) if r is not None else None))
    for q, nome in ((23, 'PROPOSTA · q23'), (24, 'PROPOSTA · q24 (congela 5 q)')):
        J = monta(quadro('pesado', q))
        t = Tela(L, L, (0xec, 0xef, 0xf3), ss=3)
        pc = Pincel(t, L / 2 - 42 * 2.6, L / 2 + 82 * 2.6, 2.6)
        PM.alvo(pc)
        pc.robo(J)
        if q == 24:
            cs = _cantos(J['ferr_fim'], J['ferr_dir'])
            face = [cs[2], cs[3]] if abs(cs[2] - face_que_bate(J)) < abs(cs[0] - face_que_bate(J)) else [cs[0], cs[1]]
            pc.linha(face, VERDE + (255,), 4)
            pc.circulo(J['ferr_fim'], 15, None, contorno=VERM + (255,), larg=2)
        img = t.final().convert('RGB')
        if q == 24:
            d2 = ImageDraw.Draw(img, 'RGBA')
            fc = face_que_bate(J)
            estrela(d2, (pc.ox + fc.real * pc.k, pc.oy + fc.imag * pc.k), 30)
        cols.append((nome, img))
    for j, (nome, img) in enumerate(cols):
        xx = int(x0 + j * (L + 14))
        if img is not None:
            im.paste(img, (xx, int(y0 + 52)))
        dr.rectangle([xx, y0 + 52, xx + L, y0 + 52 + L], outline=(0xb0, 0xb6, 0xc0), width=2)
        dr.text((xx + 2, y0 + 28), nome, font=fonte(15, True), fill=VERM if 'RC03b' in nome else VERDE)
    regras = [
        'RC03b: num quadro a cabeça está ACIMA do alvo; no seguinte já está DENTRO dele (a ponta andou ~40 px), a '
        'estrela nasce no meio da cabeça e o hitstop congela a marreta cravada.',
        'Proposta: o acerto é testado na FACE que lidera o giro (verde), não num círculo de 15 px na ponta do cabo '
        '(vermelho). No quadro do acerto a face é recuada até ENCOSTAR na superfície do alvo; a estrela nasce nesse '
        'ponto; o hitstop congela essa imagem; o alvo só voa depois (e a marreta segue para o chão).',
        'Contato = quadro 24 = fim do preparo do jogo (0,40 s): animação, hitbox e efeito no MESMO quadro.',
    ]
    yy = y0 + 52 + L + 16
    for rg in regras:
        dr.ellipse([x0, yy + 5, x0 + 9, yy + 14], fill=VERM)
        yy = texto_quebrado(dr, (x0 + 16, yy), rg, fonte(15), int(x1 - x0 - 20)) + 4


# ------------------------------------------------------------------ a prancha
TEXTOS = {
    'pesado': {
        'titulo': 'MARRETADA PESADA — direção de animação (referência de qualidade)',
        'sub': 'Silhueta ALTA e VERTICAL na armada (peso atrás, costas arqueadas, marreta em pé) × BAIXA e DIAGONAL no contato '
               '(peso à frente, tronco dobrado, do pé de trás à cabeça da marreta numa linha só). O corpo desce PRIMEIRO; '
               'a marreta chega atrasada e acelera. Contato no quadro 24 = 0,40 s, como o preparo do pesado no jogo.',
        'legendas': [
            'neutra, peso no meio',
            'agacha; a marreta cai para TRÁS e para baixo (o contrário do golpe)',
            'peso no pé de trás, passo à frente com a ponta erguida, braços no alto, marreta em pé (segurar = carga)',
            'pé da frente planta, bacia e peito descem; marreta ainda em pé = ARRASTO (chicote)',
            'pé de trás empurra; bacia, coluna, braços e cabo numa linha; a face de baixo da cabeça bate no topo do alvo',
            'o alvo voa; a marreta crava no chão e o corpo vai junto (mais fundo)',
            'quica de leve; ombros caem (soltou o ar)',
            'bacia sobe e recua primeiro; braços puxam a marreta do chão com o corpo de contrapeso',
            'de volta, pronta para o próximo',
        ],
        'linha_acao': ['cabeca', 'cabeca', 'cabeca', 'cabeca', 'marreta', 'cabeca', 'cabeca', 'cabeca', 'cabeca'],
        'notas': [
            'ESPAÇAMENTO: 10 q subindo devagar (lento-lento) → 5 q do corpo caindo (solta) → 3 q da marreta chicoteando '
            '(acelera: pontos cada vez mais longe). O olho lê a armada parada e o contato congelado (5 q de hitstop).',
            'PESO: o centro de massa (●) sai do pé de trás na armada e passa para o da frente no arrasto — a força vem do '
            'chão. Na armada o calcanhar da frente toca com a ponta erguida; no contato quem sobe é o calcanhar de trás.',
            'SINCRONIA (corrigir): o acerto passa a ser na FACE da cabeça que lidera o giro, não no meio da ponta do cabo; '
            'o quadro do acerto mostra a face ENCOSTADA no alvo (sem atravessar) e a estrela nasce nessa face; o hitstop '
            'congela esse quadro; o alvo só voa depois.',
            'RIG: mesmas juntas e comprimentos. Pede: bacia mais baixa (agacha até 13 px), passo da frente maior (20 px), '
            'pivô das mãos no alto (canais piv_x/piv_y já existem) e o rastro da cabeça da marreta nos 3 q do chicote.',
        ],
        'arco': 'A cabeça da marreta desenha um círculo grande: desce atrás, sobe por trás, cai na frente.',
        'rc03b': [(1079, 'RC03b armada'), (1083, 'RC03b descida'), (1087, 'RC03b contato')],
        'alvo': True,
    },
    'rapido': {
        'titulo': 'GOLPE RÁPIDO — direção de animação',
        'sub': 'O QUADRIL dá o tranco: enrola para trás (2 q) e estala para a frente com um passinho; os ombros vêm logo '
               'atrás e a marreta chicoteia curta de cima para baixo. Corpo compacto (não dobra como no pesado) para '
               'recuperar rápido. Contato no quadro 4 (jogo: preparo 0,05 s + ativo).',
        'legendas': [
            'neutra',
            'quadril e ombros giram para trás; peso no pé de trás; marreta engatilhada na horizontal (≠ armada do pesado)',
            'quadril estala à frente com passinho, ombros chegam, marreta bate no topo do alvo (2 q de hitstop)',
            'a marreta quica no alvo e volta; tronco recua; já pode golpear de novo',
            'guarda',
        ],
        'linha_acao': ['cabeca', 'cabeca', 'marreta', 'cabeca', 'cabeca'],
        'notas': [
            'LEITURA: a silhueta de preparo do rápido (marreta deitada atrás, mãos no ombro) é o OPOSTO da armada do '
            'pesado (marreta em pé, braços no alto) — quem joga sabe em 1 quadro qual golpe vem.',
            'QUADRIL × OMBRO: o quadril chega 1 quadro antes dos ombros (giro −9 → +7). É isso que tira o golpe "só do '
            'braço" sem perder velocidade.',
            'ESPAÇAMENTO: 2 q de preparo (solta), 2 q de golpe (acelera, rastro na cabeça da marreta), 2 q congelado, '
            'rebote em 5 q e guarda em 7 q — 16 q no total, cancelável a partir do rebote.',
        ],
        'arco': 'Arco curto: 2 quadros para 140° — no jogo pede RASTRO na cabeça da marreta (o olho não vê o meio).',
        'rc03b': [(990, 'RC03b carga'), (994, 'RC03b contato')],
        'alvo': True,
    },
    'loco': {
        'titulo': 'CORRIDA · FREADA · VIRADA — direção de animação',
        'sub': 'A marreta nas costas dita a postura: o corpo inclina à frente como contrapeso e a cabeça da marreta atrasa '
               '1–2 quadros em relação ao ombro. Na freada os pés param e a parte de cima continua (tranco) e volta '
               'assentando. Na virada a CABEÇA olha primeiro e o corpo vira em 1 quadro; a marreta passa por cima, atrasada.',
        'legendas': [
            'ARRANQUE q0: tomba à frente, o pé de trás empurra, a marreta fica para trás (inércia)',
            'CORRIDA: calcanhar da frente toca, perna de trás estendida',
            'BAIXA: o peso cai; joelho dobra; ombro e cabeça da marreta descem (atraso)',
            'PASSAGEM: perna livre passa por baixo; bacia sobe',
            'IMPULSO: perna de apoio empurra; corpo no alto; marreta sobe atrasada',
            'FREADA q0: calcanhar crava, bacia recua e desce; o peito ainda vai à frente',
            'TRANCO q4: pés derrapam parados; peito e cabeça passam da conta; marreta vem por cima do ombro',
            'ASSENTA q11: volta e passa um pouco para trás; a marreta cai no ombro e o ombro afunda',
            'VIRADA q0: freia e a CABEÇA já olha para o lado novo (intenção em 1 quadro)',
            'VIRA q2: corpo espelha com os pés onde estavam; a marreta ainda aponta para o lado antigo',
            'EMPURRA q6: arranca para o lado novo; a marreta passa por cima da cabeça e assenta no outro ombro',
        ],
        'linha_acao': ['cabeca'] * 5 + ['frente', 'frente', 'cabeca', 'frente', 'cabeca', 'cabeca'],
        'notas': [
            'CORRIDA: passo de 6 q a 576 px/s (jogo). Bacia sobe e desce ~6 px (BAIXA ↔ IMPULSO), contra-giro ombro × '
            'quadril ±4°, peito à frente 14–17°. A marreta não balança sozinha: ela RESPONDE ao passo (desce na BAIXA, sobe no IMPULSO).',
            'FREADA (jogo para em ~7 q): pés e bacia param primeiro; peito, cabeça e marreta chegam depois (q4) e voltam '
            'passando um pouco (q11). Sobreposição, não mola solta: cada parte tem sua chave e seu atraso.',
            'VIRADA (jogo inverte em ~11 q): sem "cartão achatado" — a cabeça vira no q0, o corpo troca de lado no q2 em '
            'um quadro só, os pés seguem derrapando e a marreta faz o arco por cima da cabeça até o q8. A ação principal '
            '(andar para o outro lado) começa no quadro do comando.',
        ],
        'grupos': [(0, 5, 'CORRIDA — arranque + 1 passo (6 q)'), (5, 8, 'FREADA (~7 q até parar)'), (8, 11, 'VIRADA (~11 q)')],
        'sentido': ['→ 0 a 576', '→ 576', '→ 576', '→ 576', '→ 576', '→ freando', '→ quase parado', '· parado',
                    '→ freando', '→ ainda desliza', '← arranca'],
        'rc03b': [(60, 'RC03b corrida'), (80, 'RC03b freada'), (150, 'RC03b virada')],
        'alvo': False,
    },
}


def prancha(seq):
    T = TEXTOS[seq]
    poses = PM.SEQS[seq]
    n = len(poses)
    k, PW, PH = {'pesado': (2.4, 330, 560), 'rapido': (2.6, 400, 470), 'loco': (2.4, 262, 420)}[seq]
    larg = max(PW * n, 2400) + 80
    y_pose = 150 if seq != 'loco' else 190
    y_arco = y_pose + PH + 70
    H_ARCO = 520 if seq != 'loco' else 0
    y_sil = y_arco + H_ARCO + (50 if H_ARCO else 0)
    H_SIL = 300
    y_tempo = y_sil + H_SIL + 60
    H_TEMPO = 150 if seq != 'loco' else 0
    y_notas = y_tempo + H_TEMPO + 30
    altura = y_notas + 260
    t = Tela(larg, altura, FUNDO, ss=2)
    x0 = 40 + (larg - 80 - PW * n) // 2
    Js = []
    for i, (nome, q, tipo, pose) in enumerate(poses):
        J = monta(pose)
        Js.append(J)
        xs = [z.real for z in (J['ferr_fim'], J['ferr_piv'], J['ponta0'], J['ponta1'], J['calc0'], J['calc1'], J['cabeca'])]
        if T['alvo']:
            xs += [PM.ALVO[0] + PM.ALVO[1] / 2 + 6]
        if pose.get('esp'):
            xs = [-x for x in xs]
        meio_x = (min(xs) - 10 + max(xs) + 10) / 2
        ox = x0 + i * PW + PW / 2 - meio_x * k
        pc = Pincel(t, ox, y_pose + PH - 36, k, espelho=pose.get('esp', False))
        desenha_pose(t, pc, J, modo_la=T['linha_acao'][i], alvo=T['alvo'])
    # arco da cabeça da marreta (ataques): fantasmas das chaves + um ponto por quadro
    if H_ARCO:
        kx = 3.4
        ox, oy = larg * 0.30, y_arco + H_ARCO - 50
        pc = Pincel(t, ox, oy, kx)
        pc.linha([complex(-110, 0), complex(160, 0)], (0x9a, 0x7a, 0x55, 255), 2)
        PM.alvo(pc, (0xc8, 0xa0, 0x6a, 120))
        camada = Tela(larg, altura, None, ss=2)
        for i, J in enumerate(Js):
            if poses[i][2] == 'K' and 0 < i < n - 1 and i != HITSTOP[seq][0]:
                Pincel(camada, ox, oy, kx, cor_unica=(0x4a, 0x52, 0x60, 255)).robo(J)
        a_ = camada.im.getchannel('A').point(lambda v: int(v * 0.16))
        camada.im.putalpha(a_)
        t.im.alpha_composite(camada.im)
        hi, hq = HITSTOP[seq]
        q_ct = poses[hi][1]
        ant = None
        pts = []
        for q in range(0, n_quadros(seq) + 1):
            J = monta(quadro(seq, q))
            c = J['ferr_fim']
            fase = AZUL if q < poses[hi - 1][1] else (VERM if q <= q_ct + hq else CINZA)
            pts.append((q, c, fase))
        for (q, c, fase), (q2, c2, _) in zip(pts, pts[1:]):
            pc.linha([c, c2], fase + (120,), 2)
        for q, c, fase in pts:
            pc.circulo(c, 5 if any(q == p[1] for p in poses) else 3.2, fase + (255,), px=True)
        Jc = Js[hi]
        fc = face_que_bate(Jc)
        pc.robo(Jc)
        pc.circulo(fc, 15 * 0 + 4, VERDE + (255,), px=True)
    im = t.final().convert('RGB')
    dr = ImageDraw.Draw(im, 'RGBA')
    if seq == 'pesado':
        sincronia(im, larg * 0.60, y_arco, larg - 40)
        dr = ImageDraw.Draw(im, 'RGBA')
    # cabeçalho
    dr.text((40, 26), T['titulo'], font=fonte(38, True), fill=TINTA)
    texto_quebrado(dr, (42, 78), T['sub'], fonte(19), larg - 90, cor=(0x4a, 0x50, 0x5c))
    # rótulos das poses
    for i, (nome, q, tipo, pose) in enumerate(poses):
        xx = x0 + i * PW
        dr.rectangle([xx + 4, y_pose - 4, xx + PW - 4, y_pose + PH - 4], outline=(0xc9, 0xcf, 0xd8), width=2)
        cor = VERM if tipo == 'K' else AZUL
        dr.text((xx + 12, y_pose + 6), nome, font=fonte(22, True), fill=cor)
        dr.text((xx + PW - 70, y_pose + 9), 'q%d' % q, font=fonte(18, True), fill=TINTA)
        texto_quebrado(dr, (xx + 12, y_pose + 36), T['legendas'][i], fonte(14), PW - 24, cor=(0x4a, 0x50, 0x5c), entre=2)
    for a_, b_, txt in T.get('grupos', []):
        xa_, xb_ = x0 + a_ * PW + 6, x0 + b_ * PW - 6
        dr.rectangle([xa_, y_pose - 30, xb_, y_pose - 10], fill=(0xdd, 0xe2, 0xea))
        dr.text((xa_ + 8, y_pose - 30), txt, font=fonte(16, True), fill=TINTA)
    for i, sv in enumerate(T.get('sentido', [])):
        dr.text((x0 + i * PW + 12, y_pose + PH - 30), sv, font=fonte(15, True), fill=AZUL)
    # legenda das anotações
    ly = y_pose + PH + 14
    itens = [(LARANJA, 'linha de ação'), (VERM, 'centro de massa (prumo)'), (VERDE, 'apoio no chão'),
             (VERM, 'CHAVE'), (AZUL, 'QUEBRA (intermediária)')]
    xx = 44
    for cor, txt in itens:
        dr.rectangle([xx, ly + 4, xx + 22, ly + 14], fill=cor)
        dr.text((xx + 30, ly), txt, font=fonte(16), fill=TINTA)
        xx += 50 + dr.textlength(txt, font=fonte(16))
    if H_ARCO:
        dr.text((44, y_arco - 8), 'TRAJETÓRIA DA CABEÇA DA MARRETA — um ponto por quadro (60/s)', font=fonte(22, True), fill=TINTA)
        yy = y_arco + 26
        for cor, txt in ((AZUL, 'preparo'), (VERM, 'golpe até o fim do hitstop'), (CINZA, 'recuperação'),
                         (VERDE, 'face que bate (ponto de acerto proposto)')):
            dr.rectangle([44, yy + 4, 62, yy + 16], fill=cor)
            dr.text((70, yy), txt, font=fonte(16), fill=TINTA)
            yy += 24
        texto_quebrado(dr, (44, yy + 8), 'Pontos juntos = devagar (o olho lê a pose). Pontos separados = rápido (o golpe). '
                       'Fantasmas = chaves. ' + T['arco'], fonte(16), 520)
    # silhuetas
    dr.text((44, y_sil - 8), 'SILHUETAS — a pose tem que ler sem detalhe', font=fonte(22, True), fill=TINTA)
    ks = 1.25
    sw = 150 if seq != 'loco' else 128
    ts = Tela(larg, H_SIL, FUNDO, ss=2)
    for i, (nome, q, tipo, pose) in enumerate(poses):
        pc = Pincel(ts, 44 + i * sw + sw * (0.42 if not pose.get('esp') else 0.58), H_SIL - 40, ks,
                    espelho=pose.get('esp', False))
        silhueta(ts, pc, Js[i])
    # sobreposição preparo × contato (ataques) ou corrida × freada
    if seq in ('pesado', 'rapido'):
        a_i = 2 if seq == 'pesado' else 1
        c_i = HITSTOP[seq][0]
        pa = Pincel(ts, 44 + n * sw + 230, H_SIL - 40, ks * 1.15)
        silhueta(ts, pa, Js[a_i], (0x2f, 0x7f, 0xd8, 150))
        silhueta(ts, pa, Js[c_i], (0xd9, 0x3b, 0x2f, 150))
    sil = ts.final().convert('RGB')
    im.paste(sil.crop((0, 30, larg, H_SIL)), (0, y_sil + 30))
    dr = ImageDraw.Draw(im, 'RGBA')
    for i, (nome, q, tipo, pose) in enumerate(poses):
        dr.text((52 + i * sw, y_sil + H_SIL - 6), nome.lower(), font=fonte(13), fill=(0x4a, 0x50, 0x5c))
    if seq in ('pesado', 'rapido'):
        xx = 44 + n * sw - 10
        dr.text((xx, y_sil + 30), 'preparo × contato', font=fonte(16, True), fill=TINTA)
        dr.text((xx, y_sil + 52), 'azul = %s' % poses[2 if seq == 'pesado' else 1][0].lower(), font=fonte(14), fill=AZUL)
        dr.text((xx, y_sil + 70), 'vermelho = contato', font=fonte(14), fill=VERM)
    # RC03b para comparação
    info = rc03b_info()
    xr = larg - 40 - 230 * len(T['rc03b'])
    if info:
        for j, (f, nome) in enumerate(T['rc03b']):
            r = rc03b_recorte(info, f, 300, 300)
            if r is None:
                continue
            r = r.resize((220, 220))
            im.paste(r, (xr + j * 230, y_sil + 50))
            dr.rectangle([xr + j * 230, y_sil + 50, xr + j * 230 + 220, y_sil + 270], outline=(0xb0, 0xb6, 0xc0), width=2)
            dr.text((xr + j * 230 + 4, y_sil + 28), nome, font=fonte(15, True), fill=(0x6a, 0x70, 0x7c))
    # régua de tempo
    if H_TEMPO:
        dr.text((44, y_tempo - 8), 'TEMPO (quadros a 60/s) — alinhado ao jogo (data/controller.json)', font=fonte(22, True),
                fill=TINTA)
        N = n_quadros(seq)
        xa, xb, yy = 60, larg - 60, y_tempo + 60
        esc = (xb - xa) / N
        hi, hq = HITSTOP[seq]
        q_ct = poses[hi][1]
        q_prep = poses[hi - 1][1]
        dr.rectangle([xa, yy - 6, xa + esc * poses[1][1], yy + 6], fill=AZUL + (90,))
        dr.rectangle([xa + esc * poses[1][1], yy - 6, xa + esc * q_ct, yy + 6], fill=AZUL + (170,))
        dr.rectangle([xa + esc * q_ct, yy - 6, xa + esc * (q_ct + hq), yy + 6], fill=VERM + (220,))
        dr.rectangle([xa + esc * (q_ct + hq), yy - 6, xb, yy + 6], fill=CINZA + (120,))
        for q in range(N + 1):
            h = 10 if q % 5 else 16
            dr.line([(xa + esc * q, yy + 8), (xa + esc * q, yy + 8 + h)], fill=(0x8a, 0x92, 0x9e), width=1)
            if q % 5 == 0:
                dr.text((xa + esc * q - 6, yy + 28), str(q), font=fonte(13), fill=(0x6a, 0x70, 0x7c))
        for i, (nome, q, tipo, pose) in enumerate(poses):
            xq = xa + esc * q
            cor = VERM if tipo == 'K' else AZUL
            dr.ellipse([xq - 8, yy - 8, xq + 8, yy + 8], fill=cor, outline=(255, 255, 255), width=2)
            dr.text((xq - 20, yy - 34), nome.lower(), font=fonte(13, True), fill=cor)
        jogo = {'pesado': 'jogo: preparo 0,40 s (24 q) · ativo 0,07 s · hitstop 0,085 s (5 q) · recupera 0,16 s (acerto) / 0,5 s (erro)',
                'rapido': 'jogo: preparo 0,05 s (3 q) · ativo 0,06 s · hitstop 0,035 s (2 q) · recupera 0,13 s'}[seq]
        dr.text((xa, yy + 52), jogo + '   —   RC03b: contato em %s' % ('0,41 s + carga' if seq == 'pesado' else '0,13 s (8 q): lento demais para o jogo'),
                font=fonte(15), fill=TINTA)
        dr.text((xa + esc * q_ct + 4, yy + 12), 'hitstop', font=fonte(12, True), fill=VERM)
    # notas
    dr.text((44, y_notas - 6), 'DIREÇÃO', font=fonte(22, True), fill=TINTA)
    colw = (larg - 120) // 2
    ys = [y_notas + 26, y_notas + 26]
    for j, nota in enumerate(T['notas']):
        c = j % 2
        xx = 44 + c * (colw + 30)
        dr.ellipse([xx, ys[c] + 5, xx + 9, ys[c] + 14], fill=VERM)
        ys[c] = texto_quebrado(dr, (xx + 16, ys[c]), nota, fonte(16), colw - 20) + 10
    yy_max = max(ys)
    altura_util = min(im.height, int(yy_max + 40))
    im = im.crop((0, 0, im.width, altura_util))
    out = os.path.join(SAIDA, 'direcao_%s.png' % seq)
    im.save(out)
    print(out, im.size)
    for i, J in enumerate(Js):
        if J['avisos']:
            print('  ', poses[i][0], J['avisos'])


if __name__ == '__main__':
    alvo_seqs = sys.argv[1:] or ['pesado', 'rapido', 'loco']
    for s in alvo_seqs:
        prancha(s)
