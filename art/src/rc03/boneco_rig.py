#!/usr/bin/env python3
"""RC03c — o MESMO boneco do rig do Marretão, em Python, para pranchas de direção de animação.

Proporções lidas de data/rigs/marretao.json; peças, cores e cinemática copiadas de game/player/rig/rig_novo.gd
(_corpo2, ik2, reach loop das mãos, _draw). Uma POSE é escrita nos CANAIS do rig, então toda pose desenhada aqui é
reproduzível pelo rig (os limites que ela pede ficam registrados em `avisos`).

Convenções (iguais às do rig, olhando para a direita): x para a frente, y para BAIXO, chão em y = 0, raiz em x = 0.
Ângulos em graus; positivo = horário (tronco inclinando para a frente). Ferramenta: ângulo absoluto como no rig
(0 = frente, −90 = para cima, −180 = para trás, positivo = frente-baixo).
"""
import cmath
import json
import math
import os

from PIL import Image, ImageDraw

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..'))
D = json.load(open(os.path.join(RAIZ, 'data/rigs/marretao.json')))

C_TRAS = (0x8d, 0x97, 0xa8)
C_FRENTE = (0xc9, 0xd1, 0xdc)
C_TRONCO = (0xd7, 0xde, 0xe7)
C_JUNTA = (0x3d, 0x44, 0x50)
C_PE = (0x66, 0x70, 0x7f)
C_CABO = (0x8a, 0x5a, 0x3a)
C_FERRO = (0x9a, 0xa1, 0xac)
C_FERRO2 = (0x76, 0x7d, 0x89)


def rad(g):
    return g * math.pi / 180.0


def rot(v, a):
    return v * cmath.exp(1j * a)


def escurece(c, k):
    return tuple(int(x * (1 - k)) for x in c)


def clareia(c, k):
    return tuple(int(x + (255 - x) * k) for x in c)


def ik2(a, c, l1, l2, lado, dobra_max=150.0):
    """ik2 do rig: devolve (junta, ponta)."""
    v = c - a
    dmin = math.sqrt(max(l1 * l1 + l2 * l2 - 2 * l1 * l2 * math.cos(rad(180 - dobra_max)), 0))
    dd = min(max(abs(v), max(abs(l1 - l2), dmin) + 0.01), l1 + l2 - 0.01)
    dr = v / abs(v) if abs(v) > 0.001 else 1j
    x = (l1 * l1 - l2 * l2 + dd * dd) / (2 * dd)
    h = math.sqrt(max(l1 * l1 - x * x, 0))
    return a + dr * x + complex(-dr.imag, dr.real) * h * lado, a + dr * dd


POSE_PADRAO = {
    # pés: x da âncora no chão, rolagem (graus; >0 calcanhar sobe na ponta, <0 ponta sobe no calcanhar), altura (no ar)
    'pe_t': (-9, 0, 0), 'pe_f': (9, 0, 0),
    'bx': 0.0, 'bh': 39.0, 'bac': 0.0,      # bacia: deslocamento, altura, inclinação
    'lomb': 1.0, 'peito': 2.0, 'cab': -2.0,  # lombar (rel. bacia), peito (rel. lombar), cabeça (rel. peito)
    'omb': (0.0, 1.0), 'giro': 0.0,         # cintura escapular (desloc.) e torção ombros × quadril
    'piv': (14.0, -1.0), 'ferr': -145.0,    # pivô da ferramenta no referencial do peito; ângulo da ferramenta
}


def monta(pose):
    p = dict(POSE_PADRAO)
    p.update(pose)
    J = {'avisos': []}
    bac = rad(p['bac'])
    pel = complex(p['bx'], -p['bh'])
    cintura = pel + rot(-6j, bac)
    l_lomb = float(D['corpo2'].get('lombar', 6.0))
    lomb_w = bac + rad(p['lomb'])
    meio = cintura + rot(-l_lomb * 1j, lomb_w)
    peito_w = lomb_w + rad(p['peito'])
    peito = meio + rot(-(D['tronco'] - l_lomb) * 1j, peito_w)
    ox, oy = p['omb']
    omb = complex(ox, oy)
    giro = p['giro']
    o_f, o_t = D['ombro'], D['ombro_tras']
    ombro_f = meio + rot(complex(o_f[0] + giro * 0.6, o_f[1] + l_lomb), peito_w) + omb
    ombro_t = meio + rot(complex(o_t[0] - giro * 0.6, o_t[1] + l_lomb), peito_w) + omb
    dir_p = complex(math.sin(peito_w), -math.cos(peito_w))
    pescoco = peito + dir_p * 2.0
    cab_a = peito_w + rad(p['cab'])
    cabeca = pescoco + rot(complex(0, -D['pescoco']), cab_a)
    # ferramenta
    if 'piv_mundo' in p:   # pivô dado no MUNDO → canais do rig (piv_x, piv_y no referencial do peito)
        q = rot(complex(*p['piv_mundo']) - meio, -peito_w)
        p['piv'] = (round(q.real - giro * 0.5, 1), round(q.imag - l_lomb, 1))
    px, py = p['piv']
    piv = meio + rot(complex(px + giro * 0.5, py + l_lomb), peito_w)
    a = rad(p['ferr'])
    dirf = complex(math.cos(a), math.sin(a))
    fe = D['ferramenta']
    alc_b = (D['braco'] + D['antebraco']) * 0.97
    pega_min = float(D['corpo2'].get('pega_min', 6.0))
    piv0 = piv
    for _ in range(6):
        for k in range(2):
            sh = ombro_t if k == 0 else ombro_f
            pg = piv + dirf * (fe['pega2'] if k == 0 else fe['pega1'])
            dd = pg - sh
            if abs(dd) > alc_b:
                piv -= dd / abs(dd) * (abs(dd) - alc_b)
            elif abs(dd) < pega_min:
                piv += dd / abs(dd) * (pega_min - abs(dd))
    if abs(piv - piv0) > 1.5:
        J['avisos'].append('mãos: pivô corrigido %.1f px (alcance dos braços)' % abs(piv - piv0))
    pega1 = piv + dirf * fe['pega1']
    pega2 = piv + dirf * fe['pega2']
    fim = piv + dirf * fe['comp']
    cot0, mao0 = ik2(ombro_t, pega2, D['braco'], D['antebraco'], 1.0, D['cotovelo_max'])
    cot1, mao1 = ik2(ombro_f, pega1, D['braco'], D['antebraco'], 1.0, D['cotovelo_max'])
    for m, g in ((mao0, pega2), (mao1, pega1)):
        if abs(m - g) > 0.6:
            J['avisos'].append('mão fora da pega %.1f px' % abs(m - g))
    # pernas
    th = D['tornozelo_h']
    L = D['coxa'] + D['canela']
    for i, chave in enumerate(('pe_t', 'pe_f')):
        x, rol, alt = p[chave]
        base = complex(x, -alt)
        if alt > 0.01:   # pé no ar: rolagem = inclinação do pé
            tor = base + complex(0, -th)
            ang = rad(rol)
        elif rol >= 0:
            ponta0 = base + D['pe_frente']
            tor = ponta0 + rot(complex(-D['pe_frente'], -th), rad(rol))
            ang = rad(rol)
        else:
            calc0 = base - D['pe_tras']
            tor = calc0 + rot(complex(D['pe_tras'], -th), rad(rol))
            ang = rad(rol)
        hip = pel + rot(complex((-1 if i == 0 else 1) * D['quadril_dx'], 3.0), bac)
        if abs(tor - hip) > L * 0.995:
            J['avisos'].append('perna %s esticada além do comprimento (%.1f > %.1f)' % (chave, abs(tor - hip), L))
        jo, to = ik2(hip, tor, D['coxa'], D['canela'], -1.0, D['joelho_max'])
        J['quadril%d' % i] = hip
        J['joelho%d' % i] = jo
        J['tornozelo%d' % i] = to
        J['ponta%d' % i] = to + rot(complex(D['pe_frente'], th), ang)
        J['calc%d' % i] = to + rot(complex(-D['pe_tras'], th), ang)
        J['apoio%d' % i] = alt <= 0.01
    base_ferr = max(z.imag for z in _cantos(fim, dirf))
    if base_ferr > 0.5:
        J['avisos'].append('cabeça da marreta %.1f px dentro do chão' % base_ferr)
    J.update(bacia=pel, cintura=cintura, meio=meio, peito=peito, incl=peito_w, bac_rot=bac, lomb_w=lomb_w,
             ombro_f=ombro_f, ombro_t=ombro_t, cabeca=cabeca, cabeca_a=cab_a, ferr_piv=piv, ferr_dir=dirf, ferr_fim=fim,
             cot0=cot0, cot1=cot1, mao0=mao0, mao1=mao1, pose=p)
    # centro de massa como no rig (ferramenta pesa: massa_ferr)
    mf = float(D['corpo2'].get('massa_ferr', 0.1))
    com = piv + dirf * fe['comp'] * float(D['corpo2'].get('com_ferr', 0.6))
    cm = pel * 0.3 + peito * 0.28 + cabeca * 0.1 + com * (0.12 + mf * 0.3) + J['joelho0'] * 0.08 + J['joelho1'] * 0.08
    J['cm'] = cm / (0.96 + mf * 0.3)
    return J


def _cantos(fim, dirf):
    """4 cantos da cabeça da marreta (centrada na ponta do cabo, atravessada ao cabo)."""
    cx, cy = D['ferramenta']['cabeca']
    ort = dirf * 1j
    return [fim + dirf * sx * cx / 2 + ort * sy * cy / 2 for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]


class Tela:
    """Desenho com superamostragem. k = px por unidade do rig; (ox, oy) = pixel da raiz (pé do robô, chão)."""

    def __init__(self, w, h, fundo=(255, 255, 255), ss=3):
        self.ss = ss
        self.im = Image.new('RGBA', (w * ss, h * ss), (fundo + (255,)) if fundo is not None else (0, 0, 0, 0))
        self.dr = ImageDraw.Draw(self.im, 'RGBA')

    def final(self):
        return self.im.resize((self.im.width // self.ss, self.im.height // self.ss), Image.LANCZOS)


class Pincel:
    def __init__(self, tela, ox, oy, k, espelho=False, cor_unica=None):
        self.t, self.ox, self.oy, self.k, self.esp, self.cu = tela, ox, oy, k, espelho, cor_unica

    def P(self, z):
        s = self.t.ss
        x = -z.real if self.esp else z.real
        return ((self.ox + x * self.k) * s, (self.oy + z.imag * self.k) * s)

    def cor(self, c):
        return self.cu if self.cu is not None else c

    def capsula(self, a, b, w, c):
        s, r = self.t.ss, w * self.k * self.t.ss / 2
        c = self.cor(c)
        self.t.dr.line([self.P(a), self.P(b)], fill=c, width=max(1, int(round(w * self.k * s))))
        for z in (a, b):
            x, y = self.P(z)
            self.t.dr.ellipse([x - r, y - r, x + r, y + r], fill=c)

    def poligono(self, pts, c, contorno=None, larg=1.0):
        self.t.dr.polygon([self.P(z) for z in pts], fill=self.cor(c) if c is not None else None,
                          outline=contorno, width=int(larg * self.t.ss) if contorno else 0)

    def circulo(self, z, r, c, contorno=None, larg=1.0, px=False):
        x, y = self.P(z)
        rr = r * self.t.ss if px else r * self.k * self.t.ss
        self.t.dr.ellipse([x - rr, y - rr, x + rr, y + rr], fill=self.cor(c) if c is not None else None,
                          outline=contorno, width=int(larg * self.t.ss) if contorno else 0)

    def linha(self, pts, c, larg=1.0, tracejada=0):
        s = self.t.ss
        q = [self.P(z) for z in pts]
        if not tracejada:
            self.t.dr.line(q, fill=c, width=max(1, int(larg * s)), joint='curve')
            return
        for (x0, y0), (x1, y1) in zip(q, q[1:]):
            n = max(1, int(math.hypot(x1 - x0, y1 - y0) / (tracejada * s)))
            for i in range(0, n, 2):
                a, b = i / n, min(1, (i + 1) / n)
                self.t.dr.line([(x0 + (x1 - x0) * a, y0 + (y1 - y0) * a), (x0 + (x1 - x0) * b, y0 + (y1 - y0) * b)],
                               fill=c, width=max(1, int(larg * s)))

    def ret_rot(self, centro, ang, x0, y0, w, h, c):
        pts = [centro + rot(complex(x, y), ang) for x, y in ((x0, y0), (x0 + w, y0), (x0 + w, y0 + h), (x0, y0 + h))]
        self.poligono(pts, c)

    # ---------------------------------------------------------------- o robô, na ordem do _draw do rig
    def robo(self, J, juntas=False):
        self._perna(J, 0, C_TRAS)
        self.capsula(J['ombro_t'], J['cot0'], 8.5, C_TRAS)
        self.capsula(J['cot0'], J['mao0'], 7.5, C_TRAS)
        bac, pel = J['bac_rot'], J['bacia']
        bw = D['cintura_w'] * 0.36
        self.capsula(pel + rot(complex(-bw, 1), bac), pel + rot(complex(bw, 1), bac), D['cintura_w'] * 0.55,
                     escurece(C_TRONCO, 0.2))
        self.capsula(J['cintura'], J['meio'], D['cintura_w'] * 0.42, clareia(C_JUNTA, 0.35))
        pw = D['peito_w']
        lp = abs(J['peito'] - J['cintura']) - abs(J['meio'] - J['cintura'])
        m, inc = J['meio'], J['incl']
        self.ret_rot(m, inc, -pw * 0.42, -lp - 3, pw * 0.84, lp + 5, C_TRONCO)
        self.ret_rot(m, inc, -pw * 0.42, -lp - 3, pw * 0.84, 4, clareia(C_TRONCO, 0.25))
        self.ret_rot(m, inc, -pw * 0.42 + pw * 0.84 - 7, -lp + 1, 7, lp * 0.7, escurece(C_TRONCO, 0.08))
        self.capsula(J['ombro_t'], J['ombro_f'], 7.0, escurece(C_FRENTE, 0.12))
        cs = D['cabeca']
        ca, cab = J['cabeca_a'], J['cabeca']
        self.ret_rot(cab, ca, -cs[0] * 0.5, -cs[1], cs[0], cs[1], clareia(C_FRENTE, 0.2))
        vx = -cs[0] * 0.5 if J['pose'].get('cab_esp') else cs[0] * 0.05   # cabeça já virou: viseira do outro lado
        self.ret_rot(cab, ca, vx, -cs[1] * 0.72, cs[0] * 0.45, cs[1] * 0.28, (0x26, 0x2b, 0x35))
        self._perna(J, 1, C_FRENTE)
        self.ferramenta(J)
        self.capsula(J['ombro_f'], J['cot1'], 8.5, C_FRENTE)
        self.capsula(J['cot1'], J['mao1'], 7.5, C_FRENTE)
        cj = clareia(C_JUNTA, 0.25)
        for k in ('cot0', 'cot1'):
            self.circulo(J[k], 1.8, cj)
        self.circulo(J['mao0'], 3.4, C_JUNTA)
        self.circulo(J['mao1'], 3.4, C_JUNTA)
        if juntas:
            self.esqueleto(J)

    def _perna(self, J, i, c):
        hip, jo, to = J['quadril%d' % i], J['joelho%d' % i], J['tornozelo%d' % i]
        self.capsula(hip, jo, 10.5, c)
        self.capsula(jo, to, 9.0, c)
        cj = clareia(C_JUNTA, 0.25)
        self.circulo(hip, 1.8, cj)
        self.circulo(jo, 1.8, cj)
        ponta, calc = J['ponta%d' % i], J['calc%d' % i]
        cp = C_PE if i == 0 else clareia(C_PE, 0.25)
        self.poligono([to + (calc - to) * 0.2, to + (ponta - to) * 0.45, ponta, calc], cp)
        self.capsula(calc, ponta, 4.5, cp)
        self.circulo(to, 2.4, C_JUNTA)

    def cabeca_ferramenta(self, J, c):
        cx, cy = D['ferramenta']['cabeca']
        self.ret_rot(J['ferr_fim'], cmath.phase(J['ferr_dir']), -cx * 0.5, -cy * 0.5, cx, cy, c)

    def ferramenta(self, J):
        piv, dirf, fim = J['ferr_piv'], J['ferr_dir'], J['ferr_fim']
        self.capsula(piv - dirf * 4, fim, 4.5, C_CABO)
        cx, cy = D['ferramenta']['cabeca']
        ang = cmath.phase(dirf)
        self.ret_rot(fim, ang, -cx * 0.5, -cy * 0.5, cx, cy, C_FERRO)
        self.ret_rot(fim, ang, -cx * 0.5, -cy * 0.5, cx * 0.28, cy, C_FERRO2)

    def esqueleto(self, J):
        az, la = (0x2f, 0x9c, 0xd8, 255), (0xf0, 0x8a, 0x24, 255)
        self.linha([J['bacia'], J['cintura'], J['meio'], J['peito'], J['cabeca']], az, 2)
        self.linha([J['ombro_t'], J['ombro_f']], la, 2)
        for z in (J['bacia'], J['cintura'], J['meio'], J['peito']):
            self.circulo(z, 3, (255, 255, 255, 255), contorno=az, larg=1.5, px=True)
