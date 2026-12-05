#!/usr/bin/env python3
"""DV01 — demonstração animada curta (BLOCKING de atuação) de um conceito: guarda → corrida → freada → rápido →
pesado → esquiva → dano → recuperação → guarda. NÃO é o jogo nem o rig da Godot: é o boneco de recorte de `dv01.py`
(mesma hierarquia de peças do rig) animado por poses-chave no RELÓGIO DO MOTOR (60 quadros/s):
  rápido: aperta em N, acerta em N+2, congela 3 quadros, devolve em N+17 (rc04_f22_ataque_rapido.md §1);
  pesado: aperta em N, acerta em N+24, congela 5 quadros (hitstop 0,085 s), recupera até ~N+48;
  esquiva: 0,17 s a 1080 px/s caindo para 0,35 (controller.json `esquiva`), vira para o lado da fuga no 1º quadro;
  corrida: até 576 px/s (`max_run`).
Saída: um vídeo 1920×1080 com 3× sem efeitos | 3× com efeitos (câmera segue) e, embaixo, 1× real com e sem efeitos
sobre um quadro REAL do Canteiro (art/out/dv01/fonte/arena_oficial_1x.png, trecho sem robôs).
Uso: python3 art/src/dv01/demo.py A [B ...]  → art/out/dv01/demo_<id>.mp4 (+ quadros-chave em PNG)
"""
import io
import math
import multiprocessing
import os
import shutil
import subprocess
import sys
import tempfile

import cairosvg
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(__file__))
import dv01 as D  # noqa: E402
import pranchas as PR  # noqa: E402

FPS = 60
TOTAL = 300
X0 = 70.0                       # largada (px de jogo; = x no quadro real do Canteiro)
ESC = 3.0
PW, PH = 950, 600               # painéis ampliados
VW, VH = PW / ESC, PH / ESC     # janela em px de jogo
FAIXA = (0, 600, 680, 780)      # trecho do quadro real a 1× (x0, y0, x1, y1); chão em y = 720


# --------------------------------------------------------------------------------------------- interpolação de poses
def lerp(a, b, u):
    if isinstance(a, (int, float)) and isinstance(b, (int, float)) and not isinstance(a, bool):
        return a + (b - a) * u
    if isinstance(a, tuple) and isinstance(b, tuple) and len(a) == len(b):
        return tuple(lerp(x, y, u) for x, y in zip(a, b))
    return a if u < 0.5 else b


def mistura(pa, pb, u):
    out = {}
    for k in set(pa) | set(pb):
        a = pa.get(k, D.POSE_BASE.get(k))
        b = pb.get(k, D.POSE_BASE.get(k))
        if k == 'cabo':                                   # ângulo: caminho mais curto entre as chaves
            b = a + ((b - a + 180.0) % 360.0 - 180.0)
        elif k in ('mao', 'mao_t'):
            b = (b[0], a[1] + ((b[1] - a[1] + 180.0) % 360.0 - 180.0))
        out[k] = lerp(a, b, u)
    # expressão e flags trocam no meio; a mão de trás solta assim que a pose B pede
    out['expr'] = pa.get('expr', 'normal') if u < 0.35 else pb.get('expr', 'normal')
    return out


def suave(u):
    return u * u * (3 - 2 * u)


def sai(u):
    return 1 - (1 - u) ** 2


def entra(u):
    return u * u


def trilha(chaves, f):
    """chaves = [(quadro, pose, curva)], curva aplicada no trecho que TERMINA na chave."""
    if f <= chaves[0][0]:
        return dict(chaves[0][1])
    for (fa, pa, _), (fb, pb, cv) in zip(chaves, chaves[1:]):
        if fa <= f <= fb:
            u = 0.0 if fb == fa else (f - fa) / (fb - fa)
            return mistura(pa, pb, {'suave': suave, 'sai': sai, 'entra': entra, 'lin': lambda x: x}[cv](u))
    return dict(chaves[-1][1])


# --------------------------------------------------------------------------------------------- atuação por conceito
def acoes(c):
    """Poses-chave das ações (espaço visível). Cada conceito com a sua atuação."""
    G = D.pose_de(c, 'guarda')
    R = D.pose_de(c, 'corrida')
    P = {}
    if c['id'] == 'B':
        P['freada'] = dict(R, agacha=8, bx=-5, tronco=-4, cab=6, pf=(16, 0, -12), pt=(-3, 0, 0), expr='susto',
                           mao=(0.85, 100.0), cabo=160.0)
        P['rap1'] = dict(G, tronco=8, mao=(0.8, 15.0), cabo=0.0, pegas=(4.0, 12.0), expr='ataque', cab=0)
        P['rap2'] = dict(G, tronco=14, bx=3, mao=(1.0, 2.0), cabo=0.0, pegas=(4.0, 12.0), pf=(14, 0, 0), expr='ataque', cab=-4,
                         solta_t=True, mao_t=(0.7, 110.0))
        P['rap_ceder'] = dict(G, tronco=8, mao=(0.75, 30.0), cabo=20.0, pegas=(4.0, 12.0), expr='normal')
        # mãos sobem POR TRÁS da cabeça (a lente fica livre na carga); só cruzam o rosto no quadro da descida
        P['pes_ant'] = dict(G, tronco=-6, bx=-3, agacha=4, cab=-6, mao=(0.85, -150.0), cabo=-175.0, pegas=(4.0, 12.0), cot='cima', expr='ataque')
        P['pes_carga'] = dict(P['pes_ant'], tronco=-16, agacha=6, mao=(0.95, -160.0), cabo=-140.0, cab=-10)
        P['pes_topo'] = dict(P['pes_carga'], tronco=6, mao=(0.95, -110.0), cabo=-100.0, cab=-8, expr='esforco')
    else:
        P['freada'] = dict(R, agacha=8, bx=-5, tronco=-8, cab=-2, pf=(16, 0, -12), pt=(-3, 0, 0), expr='esforco',
                           cabo=R['cabo'] + 30)
        P['rap1'] = dict(G, tronco=12, mao=(0.75, 20.0), cabo=-70.0, pegas=c['pegas'], expr='ataque', cab=-2)
        P['rap2'] = dict(G, tronco=20, bx=3, mao=(0.98, 8.0), cabo=0.0, pegas=c['pegas'], pf=(14, 0, 0), expr='ataque', cab=-6)
        P['rap_ceder'] = dict(G, tronco=12, mao=(0.8, 25.0), cabo=-30.0, pegas=c['pegas'], expr='normal')
        # A tem cabeça grande e braço curto: mão acima do ombro cobre o rosto. Carga de marreta de obra: MÃOS NO
        # QUADRIL DE TRÁS e cabeça da marreta alta atrás; o arco vai por cima, as mãos passam na altura da cintura.
        # (Pêndulo por baixo testado e descartado: com cabo 44 a cabeça da marreta atravessa o chão.)
        P['pes_ant'] = dict(G, tronco=-4, bx=-3, agacha=5, cab=-6, mao=(0.6, 115.0), cabo=-135.0, pegas=c['pegas'], expr='ataque')
        P['pes_carga'] = dict(P['pes_ant'], tronco=-8, agacha=8, mao=(0.72, 135.0), cabo=-132.0, cab=-10)
        P['pes_topo'] = dict(P['pes_carga'], tronco=8, agacha=7, mao=(0.85, 25.0), cabo=-78.0, expr='esforco')
    if c['id'] == 'B':
        P['pes_meio'] = dict(P['pes_topo'], tronco=24, agacha=7, mao=(0.95, -10.0), cabo=-25.0, cot='baixo', cab=-14)
        P['pes_acerto'] = dict(D.pose_de(c, 'golpe'), solta_t=False, mao=(0.95, 25.0), cabo=14.0)
        P['pes_rebote'] = dict(P['pes_acerto'], tronco=26, mao=(0.9, 25.0), cabo=0.0, expr='esforco')
    else:
        P['pes_meio'] = dict(P['pes_topo'], tronco=24, mao=(0.95, 15.0), cabo=-38.0)
        P['pes_acerto'] = dict(D.pose_de(c, 'golpe'), solta_t=False, tronco=30, mao=(0.97, 25.0), cabo=-2.0, cab=-16)
        P['pes_rebote'] = dict(P['pes_acerto'], tronco=22, mao=(0.9, 30.0), cabo=15.0, expr='esforco')
        # volta ao ombro: respira com a marreta apoiada na frente e joga por cima (cruza o rosto só 2–3 quadros)
        P['pes_respira'] = dict(G, tronco=14, agacha=G['agacha'] + 3, cab=6, mao=(0.75, 40.0), cabo=40.0, expr='alivio')
        P['pes_ergue'] = dict(G, tronco=2, mao=(0.75, 30.0), cabo=-88.0, expr='normal')
    P['pes_volta'] = dict(G, tronco=G['tronco'] + 6, agacha=G['agacha'] + 2, expr='alivio')
    P['esquiva'] = dict(G, agacha=12, bx=6, tronco=32, cab=-14, pf=(17, 0, -15), pt=(-14, 3, 20), mao=(0.45, 125.0),
                        cabo=168.0, pegas=(4.0, 12.0), marreta_atras=True, expr='esquiva', solta_t=False)
    P['esq_saida'] = dict(P['esquiva'], agacha=6, tronco=16, pt=(-10, 0, 0), pf=(12, 0, 0), expr='normal')
    P['dano'] = dict(D.pose_de(c, 'reacao'))
    P['pouso'] = dict(G, agacha=9, tronco=18, cab=8, expr='erro', pf=(11, 0, 0), pt=(-9, 0, 0))
    P['tonto'] = dict(G, agacha=4, tronco=-6, cab=-8, expr='erro')
    return G, R, P


def ciclo_corrida(c, R, fase, vel):
    """Pernas procedurais: apoio (o pé recua na velocidade do chão) e balanço com arco; corpo quica 2× por ciclo."""
    alc = (c['coxa'] + c['canela']) * 0.62
    s = 0.42
    p = dict(R)
    for chave, desl in (('pf', 0.0), ('pt', 0.5)):
        q = (fase + desl) % 1.0
        if q < s:
            x = alc - 2 * alc * (q / s)
            h, a = 0.0, 0.0
        else:
            u = (q - s) / (1 - s)
            x = -alc + 2 * alc * suave(u)
            h = 7.0 * math.sin(math.pi * u) * min(1.0, vel / 6.0)
            a = 25 * math.cos(math.pi * u)
        p[chave] = (x + 2.0, h, a)
    p['agacha'] = R['agacha'] + 1.6 * math.cos(4 * math.pi * fase) * min(1.0, vel / 6.0)
    p['tronco'] = R['tronco'] * min(1.0, 0.35 + vel / 9.6)
    p['cabo'] = R['cabo'] + 5 * math.sin(4 * math.pi * fase + 0.8)
    p['cab'] = R['cab'] + 2.0 * math.sin(4 * math.pi * fase + 1.6)
    return p


# --------------------------------------------------------------------------------------------- roteiro (relógio do motor)
F_CORRE, F_ACEL, F_CRUZ, F_FREIA = 40, 12, 27, 14
F_PARA = F_CORRE + F_ACEL + F_CRUZ + F_FREIA          # 93
N_RAP = 104
N_PES = 128
F_ESQ = 186
F_DANO = 210
F_POUSO = F_DANO + 16
F_VIRA = 250
VMAX = 9.6                                             # 576 px/s ÷ 60


def roteiro(c):
    """Para cada quadro: x do mundo, lado (fx), altura de voo, pose, rótulo, eventos de efeito."""
    G, R, P = acoes(c)
    # velocidade da corrida e da freada
    xs, x, v, fase = [], X0, 0.0, 0.0
    alc = (c['coxa'] + c['canela']) * 0.62
    for f in range(TOTAL):
        if F_CORRE <= f < F_CORRE + F_ACEL:
            v = VMAX * (f - F_CORRE + 1) / F_ACEL
        elif F_CORRE + F_ACEL <= f < F_CORRE + F_ACEL + F_CRUZ:
            v = VMAX
        elif F_CORRE + F_ACEL + F_CRUZ <= f < F_PARA:
            v = VMAX * (F_PARA - f - 1) / F_FREIA
        else:
            v = 0.0
        x += v
        fase += v * 0.42 / (2 * alc)
        xs.append((x, v, fase))
    x_parada = xs[F_PARA][0]
    # alvo: face esquerda onde a cabeça da marreta encosta no acerto pesado (com um passo curto de ajuste)
    Jp = D.resolve(c, P['pes_acerto'])
    meia = 8.0
    alvo_face = x_parada + Jp['cabeca_marreta'][0] + meia
    # passo do rápido: quanto a raiz anda para a face da marreta encostar no mesmo alvo
    Jr = D.resolve(c, P['rap2'])
    passo_rap = max(-14.0, min(14.0, alvo_face - (x_parada + Jr['cabeca_marreta'][0] + meia)))

    chaves = [
        (0, G, 'suave'), (F_CORRE, G, 'suave'),
        (N_RAP - 4, G, 'suave'),
        (N_RAP, G, 'lin'), (N_RAP + 1, P['rap1'], 'lin'), (N_RAP + 2, P['rap2'], 'sai'),
        (N_RAP + 5, P['rap2'], 'lin'), (N_RAP + 10, P['rap_ceder'], 'sai'), (N_RAP + 17, G, 'suave'),
        (N_PES, G, 'lin'), (N_PES + 8, P['pes_ant'], 'sai'), (N_PES + 18, P['pes_carga'], 'suave'),
        (N_PES + 20, P['pes_carga'], 'lin'), (N_PES + 22, P['pes_topo'], 'entra'), (N_PES + 23, P['pes_meio'], 'lin'),
        (N_PES + 24, P['pes_acerto'], 'lin'), (N_PES + 29, P['pes_acerto'], 'lin'),
        (N_PES + 33, P['pes_rebote'], 'sai'),
    ] + ([(N_PES + 40, P['pes_respira'], 'suave'), (N_PES + 44, P['pes_ergue'], 'lin')] if 'pes_ergue' in P else []) + [
        (N_PES + 48, P['pes_volta'], 'suave'),
        (F_ESQ - 2, P['pes_volta'], 'suave'), (F_ESQ, dict(G, expr='susto'), 'lin'),
        (F_ESQ + 2, P['esquiva'], 'sai'), (F_ESQ + 10, P['esquiva'], 'lin'), (F_ESQ + 18, P['esq_saida'], 'suave'),
        (F_DANO - 2, dict(G, expr='normal'), 'suave'), (F_DANO, dict(G, expr='susto'), 'lin'),
        (F_DANO + 3, P['dano'], 'sai'), (F_POUSO, P['dano'], 'lin'), (F_POUSO + 4, P['pouso'], 'sai'),
        (F_POUSO + 12, P['tonto'], 'suave'), (F_POUSO + 20, dict(G, expr='erro'), 'suave'),
        (F_VIRA - 2, dict(G, expr='normal'), 'suave'), (F_VIRA, dict(G, agacha=G['agacha'] + 3, expr='piscar'), 'lin'),
        (F_VIRA + 4, dict(G, expr='alivio'), 'sai'), (F_VIRA + 25, dict(G, expr='alivio'), 'lin'),
        (TOTAL - 1, G, 'suave'),
    ]
    quadros = []
    xd, voo, fx = 0.0, 0.0, 1.0
    vd = 0.0
    for f in range(TOTAL):
        xw, v, fase = xs[f]
        pose = trilha(chaves, f)
        ev = []
        rot = 'GUARDA'
        if F_CORRE <= f < F_PARA - F_FREIA:
            pose = ciclo_corrida(c, R, fase, v)
            rot = 'CORRIDA (até 576 px/s)'
            if f == F_CORRE:
                ev.append(('poeira', -6, 1.2))
        elif F_PARA - F_FREIA <= f < F_PARA + 6:
            u = min(1.0, (f - (F_PARA - F_FREIA)) / 4.0)
            base = ciclo_corrida(c, R, fase, v)
            pose = mistura(base, P['freada'], suave(u))
            if f > F_PARA:
                pose = mistura(P['freada'], G, suave((f - F_PARA) / 6.0))
            rot = 'FREADA'
            if f % 3 == 0 and f < F_PARA:
                ev.append(('poeira', 16, 0.8))
        elif N_RAP <= f < N_RAP + 17:
            rot = f'RÁPIDO  N+{f - N_RAP}' + ('  · ACERTO' if f == N_RAP + 2 else (' · congela' if N_RAP + 2 < f <= N_RAP + 5 else ''))
        elif N_PES <= f < N_PES + 48:
            rot = f'PESADO  N+{f - N_PES}' + ('  · ACERTO' if f == N_PES + 24 else (' · congela' if N_PES + 24 < f <= N_PES + 29 else ''))
        elif F_ESQ <= f < F_ESQ + 18:
            rot = 'ESQUIVA (0,17 s)'
        elif F_DANO <= f < F_POUSO + 20:
            rot = 'DANO → ARREMESSO → RECUPERA'
        elif F_VIRA - 2 <= f < F_VIRA + 6:
            rot = 'VIRA'
        # passo do rápido (a raiz anda junto com o golpe e volta)
        dx_rap = 0.0
        if N_RAP <= f <= N_RAP + 17:
            u = (f - N_RAP)
            dx_rap = passo_rap * (min(u, 2) / 2.0 if u <= 5 else max(0.0, 1 - (u - 5) / 12.0))
        # esquiva: vira para trás no 1º quadro; 1080 px/s caindo até 0,35
        if f == F_ESQ:
            fx = -1.0
            vd = 18.0
            ev.append(('poeira', 0, 1.0))
        if F_ESQ <= f < F_ESQ + 10:
            k = (f - F_ESQ) / 10.0
            xd -= vd * (1 - 0.65 * k)
            if f < F_ESQ + 8:
                ev.append(('anel', 0, 1.0))
            ev.append(('fantasma', 0, 1.0))
        elif F_ESQ + 10 <= f < F_ESQ + 16:
            xd -= 18.0 * 0.35 * (1 - (f - F_ESQ - 10) / 6.0)
        # dano: acerto pela frente (o robô olha para a esquerda) → arremesso para trás (+x) com voo curto
        if f == F_DANO:
            ev.append(('dano', 0, 1.0))
        if F_DANO + 1 <= f <= F_POUSO:
            u = (f - F_DANO) / (F_POUSO - F_DANO)
            xd += 4.2 * (1 - 0.6 * u)
            voo = 16.0 * math.sin(math.pi * u)
        else:
            voo = 0.0
        if f == F_POUSO:
            ev.append(('poeira', 0, 1.1))
        if F_POUSO < f < F_POUSO + 6:
            xd += 1.2 * (1 - (f - F_POUSO) / 6.0)
        if f == F_VIRA:
            fx = 1.0
        if f == N_RAP + 2:
            ev.append(('estrela', 0, 0.8))
        if f == N_PES + 24:
            ev.append(('estrela', 0, 1.6))
            ev.append(('anel_impacto', 0, 1.0))
        congela = (N_RAP + 2 <= f <= N_RAP + 5) or (N_PES + 24 <= f <= N_PES + 29)
        quadros.append({'f': f, 'x': xw + dx_rap + xd, 'fx': fx, 'voo': voo, 'pose': pose, 'rot': rot, 'ev': ev,
                        'v': v if f < F_PARA else 0.0, 'congela': congela})
    return quadros, alvo_face


# --------------------------------------------------------------------------------------------- desenho
def alvo_svg(face_x, incl):
    """Boneco de treino (alvo): bloco acolchoado num pé com base; gira no pé quando apanha."""
    x = face_x + 13
    corpo = (f'<g transform="translate({x:.2f},-6) rotate({incl:.2f})">'
             f'<rect x="-2" y="-22" width="4" height="22" fill="#6b7783"/>'
             + D.R(-13, -68, 26, 48, 4, '#e0b67a') + D.R(-13, -50, 26, 5, 1, '#c0392b', k=0.35) + '</g>'
             f'<rect x="{x - 14:.2f}" y="-6" width="28" height="6" rx="2" fill="#4a5260"/>')
    return corpo


def robo_svg(c, q, cor=D.AZUL, opac=1.0, branco=0.0):
    corpo, J = D.desenha(c, q['pose'], cor)
    t = f'translate({q["x"]:.2f},{-q["voo"]:.2f}) scale({q["fx"]:.0f},1)'
    s = f'<g transform="{t}" opacity="{opac:.2f}">{corpo}</g>'
    if branco > 0:
        s += (f'<g transform="{t}" opacity="{branco:.2f}" filter="url(#branco)">{corpo}</g>')
    return s, J


DEFS = ('<filter id="branco"><feColorMatrix type="matrix" values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 0 0 1 0"/></filter>')


def estrela_svg(x, y, r, n=8, cor='#fff6c8', rot=0.0, op=1.0):
    pts = []
    for i in range(n * 2):
        a = rot + math.pi * i / n
        rr = r if i % 2 == 0 else r * 0.42
        pts.append(f'{x + math.cos(a) * rr:.2f},{y + math.sin(a) * rr:.2f}')
    return f'<polygon points="{" ".join(pts)}" fill="{cor}" opacity="{op:.2f}" stroke="#ffcf5a" stroke-width="1"/>'


def poeira_svg(x, y, k, idade):
    u = idade / 14.0
    op = max(0.0, 0.75 * (1 - u))
    out = []
    for i, (dx, dy, r) in enumerate(((-6, -2, 4), (0, -4, 5), (7, -2, 3.6), (-11, -1, 2.8))):
        rr = r * k * (0.6 + u * 0.9)
        out.append(f'<circle cx="{x + dx * k * (1 + u):.2f}" cy="{y + dy * (1 + u * 1.5):.2f}" r="{rr:.2f}" '
                   f'fill="#e9dcc3" opacity="{op:.2f}"/>')
    return ''.join(out)


def efeitos_svg(c, quadros, f, J_atual):
    """Efeitos do quadro f (rastro, poeira, estrelas, anel, linhas de velocidade, clarão)."""
    o = []
    q = quadros[f]
    # fantasmas da esquiva (corpo do próprio robô, cor clara, a cada 2 quadros)
    for k in (2, 4, 6):
        g = f - k
        if g >= 0 and any(e[0] == 'fantasma' for e in quadros[g]['ev']):
            s, _ = robo_svg(c, quadros[g], D.shade(D.AZUL, 0.55), opac=0.22 + 0.1 * (6 - k) / 2)
            o.append(s)
    # linhas de velocidade na corrida e na esquiva
    vel = q['v'] if q['v'] > 5 else (14 if any(e[0] == 'fantasma' for e in q['ev']) else 0)
    if vel:
        sgn = -q['fx']
        for i, (dy, ln) in enumerate(((-58, 22), (-40, 30), (-24, 18), (-70, 14))):
            x0 = q['x'] + sgn * (18 + (f * 7 + i * 13) % 9)
            o.append(f'<path d="M{x0:.1f},{dy:.1f} h{sgn * ln:.1f}" stroke="#ffffff" stroke-width="2.2" stroke-linecap="round" opacity="0.8"/>')
    # eventos com duração (olha para trás)
    for g in range(max(0, f - 16), f + 1):
        for (tipo, dx, k) in quadros[g]['ev']:
            idade = f - g
            qg = quadros[g]
            if tipo == 'poeira':
                o.append(poeira_svg(qg['x'] + dx * qg['fx'], 0, k, idade))
            elif tipo == 'estrela' and idade <= (5 if k > 1 else 3):
                hx, hy = qg['_cabeca']
                o.append(estrela_svg(hx + 8, hy, 9 * k * (1 + idade * 0.08), rot=idade * 0.2, op=1 - idade / 8))
            elif tipo == 'anel_impacto' and idade <= 10:
                hx, hy = qg['_cabeca']
                r = 10 + idade * 5
                o.append(f'<circle cx="{hx + 8:.1f}" cy="{hy:.1f}" r="{r:.1f}" fill="none" stroke="#ffffff" '
                         f'stroke-width="{max(0.5, 3 - idade * 0.3):.1f}" opacity="{1 - idade / 10:.2f}"/>')
            elif tipo == 'dano' and idade <= 6:
                o.append(estrela_svg(qg['x'] - 10 * qg['fx'], -55, 12 * (1 + idade * 0.1), n=7, cor='#ffffff', rot=0.3, op=1 - idade / 7))
    if any(e[0] == 'anel' for e in q['ev']):
        o.append(f'<ellipse cx="{q["x"]:.1f}" cy="{-40 - q["voo"]:.1f}" rx="34" ry="46" fill="none" stroke="#bfe8ff" stroke-width="2" opacity="0.7"/>')
    return ''.join(o)


def tremor(quadros, f):
    q = quadros[f]
    if N_PES + 24 <= f <= N_PES + 29:
        return ((-1) ** f) * 2.5, ((-1) ** (f // 2)) * 1.5
    if F_DANO <= f <= F_DANO + 3:
        return ((-1) ** f) * 1.5, 0.0
    return 0.0, 0.0


def incl_alvo(f):
    """O alvo balança depois de apanhar (mola), parado durante o congelamento."""
    a = 0.0
    for n, amp in ((N_RAP + 2, 10.0), (N_PES + 24, 26.0)):
        hold = 3 if amp < 20 else 5
        if f >= n:
            t = max(0, f - n - hold)
            a += amp * math.exp(-t / 12.0) * math.cos(t / 3.2) if f > n + hold else amp * 0.15
    return a


def render_svg(svg, w, h):
    return Image.open(io.BytesIO(cairosvg.svg2png(bytestring=svg.encode(), output_width=w, output_height=h))).convert('RGBA')


def cena(c, quadros, f, alvo_face, vb, w, h, com_fx, chao=True, fundo=True):
    q = quadros[f]
    x0, y0, vw, vh = vb
    tx, ty = tremor(quadros, f) if com_fx else (0.0, 0.0)
    corpo = []
    if fundo:
        corpo.append(f'<rect x="{x0}" y="{y0}" width="{vw}" height="{vh}" fill="#eef2f6"/>')
        gx = math.floor(x0 / 32) * 32
        while gx < x0 + vw:
            corpo.append(f'<path d="M{gx},{y0} V0" stroke="#dde3ea" stroke-width="0.6"/>')
            gx += 32
        for gy in range(-32, int(y0) - 1, -32):
            corpo.append(f'<path d="M{x0},{gy} H{x0 + vw}" stroke="#dde3ea" stroke-width="0.6"/>')
    if chao:
        corpo.append(f'<rect x="{x0}" y="0" width="{vw}" height="{vh}" fill="#d8cbb2"/>')
        corpo.append(f'<rect x="{x0}" y="0" width="{vw}" height="3" fill="#bfae8e"/>')
        gx = math.floor(x0 / 64) * 64
        while gx < x0 + vw:
            corpo.append(f'<circle cx="{gx + 20}" cy="12" r="1.6" fill="#a8977a"/>')
            gx += 64
    corpo.append(f'<g transform="translate({tx:.2f},{ty:.2f})">')
    corpo.append(alvo_svg(alvo_face, incl_alvo(f)))
    if com_fx:
        corpo.append(efeitos_svg(c, quadros, f, None))
    branco = 0.55 if (com_fx and F_DANO <= f <= F_DANO + 1) else 0.0
    s, J = robo_svg(c, q, branco=branco)
    corpo.append(s)
    corpo.append('</g>')
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="{x0:.3f} {y0:.3f} {vw:.3f} {vh:.3f}">'
           f'<defs>{DEFS}</defs>{"".join(corpo)}</svg>')
    return render_svg(svg, w, h)


def prepara(c):
    quadros, alvo_face = roteiro(c)
    for q in quadros:                                  # posição da cabeça da marreta (mundo) para os efeitos
        q['pose'], q['_piso'] = D.no_piso(c, q['pose'], q['voo'])
        J = D.resolve(c, q['pose'])
        hx, hy = J['cabeca_marreta']
        q['_cabeca'] = (q['x'] + hx * q['fx'], hy - q['voo'])
    return quadros, alvo_face


_G = {}


def _quadro(f):
    """Um quadro do vídeo (roda num processo filho; o estado vem de _G pelo fork)."""
    c, quadros, alvo_face, tmp, arena = _G['c'], _G['quadros'], _G['alvo_face'], _G['tmp'], _G['arena']
    chao_1x = 720 - FAIXA[1]
    fonte_g, fonte_p = PR.fonte(30), PR.fonte(20, False)
    q = quadros[f]
    cam = _G['cams'][f]
    vb = (cam - VW / 2, -VH + 40, VW, VH)
    sem = cena(c, quadros, f, alvo_face, vb, PW, PH, False)
    com = cena(c, quadros, f, alvo_face, vb, PW, PH, True)
    # 1× sobre o quadro real (sem fundo próprio; só robô, alvo e efeitos)
    vb1 = (FAIXA[0], -chao_1x, FAIXA[2] - FAIXA[0], FAIXA[3] - FAIXA[1])
    r1s = cena(c, quadros, f, alvo_face, vb1, vb1[2], vb1[3], False, chao=False, fundo=False)
    r1c = cena(c, quadros, f, alvo_face, vb1, vb1[2], vb1[3], True, chao=False, fundo=False)
    a1s, a1c = arena.copy(), arena.copy()
    a1s.alpha_composite(r1s)
    a1c.alpha_composite(r1c)
    tela = Image.new('RGBA', (1920, 1080), (24, 28, 36, 255))
    tela.alpha_composite(sem, (5, 60))
    tela.alpha_composite(com, (965, 60))
    tela.alpha_composite(a1s, (40, 720))
    tela.alpha_composite(a1c, (760, 720))
    d = ImageDraw.Draw(tela)
    d.text((12, 12), f'DV01 · {c["nome"]} · blocking de atuação (não é o jogo)', font=fonte_g, fill=(244, 240, 230))
    d.text((20, 668), '3× SEM EFEITOS', font=PR.fonte(20), fill=(200, 205, 215))
    d.text((980, 668), '3× COM EFEITOS', font=PR.fonte(20), fill=(200, 205, 215))
    d.text((40, 692), '1× real, sem efeitos (quadro do Canteiro)', font=fonte_p, fill=(200, 205, 215))
    d.text((760, 692), '1× real, com efeitos', font=fonte_p, fill=(200, 205, 215))
    d.text((1480, 730), q['rot'], font=PR.fonte(26), fill=(255, 214, 102))
    d.text((1480, 770), f'quadro {f:3d}  ({f / FPS:4.2f} s, 60/s)', font=fonte_p, fill=(200, 205, 215))
    d.text((1480, 800), 'relógio do motor:', font=fonte_p, fill=(200, 205, 215))
    for k, t in enumerate(['rápido acerta em N+2', 'pesado acerta em N+24', 'esquiva 0,17 s · corrida 576 px/s',
                           'mecânica oficial sem mudança']):
        d.text((1480, 828 + k * 26), '· ' + t, font=fonte_p, fill=(170, 176, 188))
    # barra do tempo
    d.rectangle((40, 1040, 1880, 1048), fill=(60, 66, 78))
    d.rectangle((40, 1040, 40 + int(1840 * f / (TOTAL - 1)), 1048), fill=(255, 214, 102))
    for n, lab in ((F_CORRE, 'corre'), (N_RAP, 'rápido'), (N_PES, 'pesado'), (F_ESQ, 'esquiva'), (F_DANO, 'dano'), (F_VIRA, 'vira')):
        xx = 40 + int(1840 * n / (TOTAL - 1))
        d.line((xx, 1034, xx, 1052), fill=(230, 230, 230), width=2)
        d.text((xx + 4, 1012), lab, font=PR.fonte(16, False), fill=(200, 205, 215))
    tela.convert('RGB').save(os.path.join(tmp, f'q_{f:04d}.png'))
    return f


def video(c, saida_dir=None):
    quadros, alvo_face = prepara(c)
    arena = Image.open(os.path.join(PR.FONTE, 'arena_oficial_1x.png')).convert('RGBA').crop(FAIXA)
    tmp = tempfile.mkdtemp(prefix='dv01_')
    cams, cam = [], quadros[0]['x'] + 40
    for q in quadros:
        alvo_cam = q['x'] + 55 * (1 if q['x'] < alvo_face - 80 else 0.5)
        cam += (alvo_cam - cam) * 0.18
        cams.append(cam)
    _G.update(c=c, quadros=quadros, alvo_face=alvo_face, cams=cams, tmp=tmp, arena=arena)
    with multiprocessing.get_context('fork').Pool(4) as pool:
        list(pool.imap_unordered(_quadro, range(len(quadros)), chunksize=6))
    out = os.path.join(D.OUT, f'demo_{c["id"]}.mp4')
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-framerate', str(FPS), '-i', os.path.join(tmp, 'q_%04d.png'),
                    '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '20', out], check=True)
    # versão em câmera lenta (¼) só dos golpes
    lento = os.path.join(D.OUT, f'demo_{c["id"]}_golpes_lento.mp4')
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-framerate', '15', '-start_number', str(N_RAP - 6),
                    '-i', os.path.join(tmp, 'q_%04d.png'), '-frames:v', str(N_PES + 50 - (N_RAP - 6)),
                    '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '20', lento], check=True)
    folha_quadros(c, quadros, alvo_face)
    shutil.rmtree(tmp)
    return out


def folha_quadros(c, quadros=None, alvo_face=None):
    """Folha de quadros-chave com efeitos, câmera centrada no robô em cada quadro (3×)."""
    if quadros is None:
        quadros, alvo_face = prepara(c)
    nomes = {20: 'guarda', 70: 'corrida', F_PARA - 6: 'freada', N_RAP + 2: 'rápido N+2 (acerto)', N_PES + 18: 'pesado N+18 (carga)',
             N_PES + 24: 'pesado N+24 (acerto)', F_ESQ + 4: 'esquiva', F_DANO + 8: 'dano (arremesso)', F_POUSO + 4: 'pouso'}
    folha = Image.new('RGBA', (3 * 640, 3 * 420), (24, 28, 36, 255))
    dd = ImageDraw.Draw(folha)
    for i, k in enumerate(sorted(nomes)):
        q = quadros[k]
        cx = q['x'] + 25 * q['fx']
        vb = (cx - 640 / 6, -125, 640 / 3, 140)
        im = cena(c, quadros, k, alvo_face, vb, 640, 420, True)
        folha.alpha_composite(im, ((i % 3) * 640, (i // 3) * 420))
        dd.text(((i % 3) * 640 + 12, (i // 3) * 420 + 8), f'{nomes[k]} · q{k}', font=PR.fonte(22), fill=(30, 30, 40))
    folha.convert('RGB').save(os.path.join(D.OUT, f'demo_{c["id"]}_quadros.png'))


if __name__ == '__main__':
    so_folhas = '--folhas' in sys.argv
    ids = [a for a in sys.argv[1:] if not a.startswith('--')] or ['A', 'B']
    for c in D.CONCEITOS:
        if c['id'] in ids:
            if so_folhas:
                folha_quadros(c)
                print('ok folha', c['id'])
            else:
                print('ok', video(c))
