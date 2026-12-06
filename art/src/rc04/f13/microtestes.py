#!/usr/bin/env python3
"""RC04 F1.3 — microtestes T01/T02/T03: fragmentos ISOLADOS de laboratório, quadro a quadro no relógio do MOTOR
(acerto em N+24, 11 quadros congelados, acerto +3 / +8 / guarda em +16). Réplica do rig; nada entra no jogo e isto
não é uma C3 funcional.

  T01  aproximação + impacto        N+20 … N+24 (+ congelamento)      C2 · P03 · P04
  T02  transferência do corpo       N+14 … N+24 (+ congelamento)      C2 · P04 passo · P04 apoios
  T03  dissipação + recuperação     contato … acerto +16 (guarda)    C2 · P03 · P04

Mesmo motor para P03 e P04 (mesmas curvas por parte, mesmos passos automáticos); a C2 é a base aprovada (réplica da
trilha do rig). Saídas:
  out/videos/rc04_f13_T0x.mp4 (60 q/s, 3 voltas) · rc04_f13_T0x_lento.mp4 (15 q/s) · rc04_f13_T0x_tecnico.mp4 (juntas,
  trajetória da face) · art/out/rc04/f13/T0x_telemetria.csv · art/out/rc04/f13/T0x_quadros.png (tira de quadros)

  python3 art/src/rc04/f13/microtestes.py [T01 T02 T03]
"""
import cmath
import csv
import math
import os
import shutil
import subprocess
import sys

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
sys.path.insert(0, os.path.join(AQUI, '..', 'f12'))
import lab13 as L  # noqa: E402
import p04 as P4  # noqa: E402
import pranchas as PR  # noqa: E402

E, T, BR = L.E, L.T, L.BR
RAIZ = os.path.normpath(os.path.join(AQUI, '..', '..', '..', '..'))
VID = os.path.join(RAIZ, 'out', 'videos')
ART = os.path.join(RAIZ, 'art', 'out', 'rc04', 'f13')
TMP = os.path.join(RAIZ, 'out', 'rc04_f13', 'quadros')
CONGELA = 11                     # quadros congelados no acerto (telemetria da C2: quadros 55–65)
GUARDA = {'bacia': [0, -41], 'tronco': 0, 'cab': 0, 'marreta': [-36, -81, -145]}
PES_GUARDA = {'t': [-9, 0, 0], 'f': [9, 0, 0]}
K10 = '+8'                       # quadro do momento 10 (P03 e C2: acerto +8)
LEVANTA = 4.0                    # altura do arco quando um pé muda de lugar entre duas chaves (px)


def tau(rot):
    """'N+q' → q; '+k' (depois do acerto) → 24 + congelamento + k."""
    return int(rot[2:]) if rot.startswith('N+') else 24 + CONGELA + int(rot[1:])


def rotulo(t):
    if t <= 24:
        return 'N+%d' % t
    if t <= 24 + CONGELA:
        return 'congelado %d' % (t - 24)
    return 'acerto +%d' % (t - 24 - CONGELA)


# ---------------------------------------------------------------- juntas a partir de P (mesma conta de estudo.junta)
def junta_P(P, pes):
    J = T.monta(P, pes)
    J['P'] = P
    J['ext'] = [abs(J['pega2'] - J['ombro_t']) / E.ALC, abs(J['pega1'] - J['ombro_f']) / E.ALC]
    com = J['ferr_piv'] + J['ferr_dir'] * E.FE['comp'] * E.COM_FERR
    J['cm'] = (J['bacia'] * 0.3 + J['peito'] * 0.28 + J['cabeca'] * 0.1 + com * (0.12 + E.MASSA_FERR * 0.3)
               + J['joelho0'] * 0.08 + J['joelho1'] * 0.08) / (0.96 + E.MASSA_FERR * 0.3)
    toca = [z.real for z in (J['calc0'], J['calc1'], J['ponta0'], J['ponta1']) if z.imag > -1.0]
    J['base'] = (min(toca), max(toca)) if toca else (0.0, 0.0)
    J['toque'] = E._toque(J)
    J['cabeca_dentro'] = min(T.dist_caixa(c, E.ALVO) for c in E._cantos(J['ferr_fim'], J['ferr_dir']))
    return J


# ---------------------------------------------------------------- P03 / P04: chaves + curvas por parte
def _P(pose):
    return T.para_P(E.com_golpe(pose))


def _pes(pose):
    p = dict(PES_GUARDA)
    p.update(pose.get('pes', {}))
    return {k: (list(v) + [0, 0])[:3] for k, v in p.items()}


# curvas por segmento (corpo, ferramenta): o corpo lidera a descida; a marreta atrasa e depois chicoteia
CURVAS = {('N+16', 'N+20'): ('segura', 'acelera'), ('N+20', 'N+22'): ('solta', 'acelera_leve'),
          ('+0', '+3'): ('suave', 'linear'), ('+3', '+6'): ('suave', 'suave'),
          ('+6', '+8'): ('solta', 'solta', 'acelera'), ('+3', '+8'): ('suave', 'suave'), ('+8', '+16'): ('suave', 'suave'),
          ('+8', '+12'): ('suave', 'acelera_leve'), ('+12', '+16'): ('suave', 'solta')}
# 3º item (opcional) = curva só do GIRO do cabo: na volta as mãos puxam a marreta para trás ANTES de ela girar para
# baixo (senão a cabeça atravessa o alvo)


def _curva(nome, u):
    if nome == 'acelera_leve':    # 1ª metade do chicote: a cabeça já anda, mas menos que na 2ª
        return min(max(u, 0.0), 1.0) ** 1.35
    if nome == 'atrasa':          # a ferramenta segue as mãos com um pequeno atraso
        return T.curva('suave', max(0.0, (u - 0.15) / 0.85))
    return T.curva(nome, u)


def chaves_de(seq, extras=()):
    """seq = 10 poses limpas (momentos 1–10) → [(rótulo, pose)] no relógio do motor + guarda em +16.
    extras = [(rótulo, pose)] chaves intermediárias (sem pés próprios)."""
    rot = ['N+0', 'N+3', 'N+10', 'N+16', 'N+20', 'N+22', 'N+23', 'N+24', '+3', K10]
    ch = [(r, q) for r, q in zip(rot, seq)]
    ch.insert(8, ('+0', seq[7]))                       # o impacto segura durante o congelamento
    for r, q in extras:
        ch.append((r, q))
    ch.sort(key=lambda rq: tau(rq[0]))
    g = dict(GUARDA)
    g['pes'] = PES_GUARDA
    ch.append(('+16', g))
    return ch


def _pes_chaves(ch, extra):
    """Chaves por pé: [(tau, x, rol, alt)] tiradas das poses + chaves extras (passos da volta à guarda)."""
    out = {'t': [], 'f': []}
    for r, q in ch:
        if q.get('_sem_pes'):
            continue
        p = _pes(q)
        for k in 'tf':
            out[k].append((tau(r), *p[k]))
    for k, lst in extra.items():
        out[k] += lst
    for k in out:
        out[k].sort()
    return out


def _pe_no_quadro(lst, t):
    for (t0, x0, r0, a0), (t1, x1, r1, a1) in zip(lst, lst[1:]):
        if t0 <= t <= t1:
            u = 0.0 if t1 == t0 else (t - t0) / (t1 - t0)
            e = T.curva('suave', u)
            alt = a0 + (a1 - a0) * u
            rol = r0 + (r1 - r0) * u
            if abs(x1 - x0) > 1.5 and a0 == 0 and a1 == 0:       # troca de apoio = passo com arco e ponta erguida
                # (≤ 1,5 px é tratado como deslize e aparece na telemetria)
                alt += LEVANTA * math.sin(math.pi * u)
                rol += -10.0 * math.sin(math.pi * u)
            return x0 + (x1 - x0) * e, rol, alt
    t0, x0, r0, a0 = lst[-1] if t > lst[-1][0] else lst[0]
    return x0, r0, a0


def _tornozelos(pt, pf):
    return E.pes_de({'pes': {'t': list(pt), 'f': list(pf)}})


class Proposta:
    def __init__(self, nome, seq, extra_pes=None, extras=()):
        self.nome = nome
        self.ch = chaves_de(seq, extras)
        self.Ps = [(tau(r), r, _P(q)) for r, q in self.ch]
        # volta à guarda: o pé de trás passa (+8 → +12) e só depois o da frente (+12 → +16) — nunca os dois no ar
        xf10 = float(_pes(seq[9])['f'][0])
        extra = extra_pes if extra_pes is not None else {'t': [(tau('+12'), -9.0, 0.0, 0.0)],
                                                         'f': [(tau('+12'), xf10, 0.0, 0.0)]}
        self.pes = _pes_chaves(self.ch, extra)

    def quadro(self, t):
        t = min(max(t, 0), tau('+16'))
        if 24 <= t <= 24 + CONGELA:
            t_eff = 24
        else:
            t_eff = t
        for (t0, r0, A), (t1, r1, B) in zip(self.Ps, self.Ps[1:]):
            if t0 <= t_eff <= t1 and t1 > t0:
                u = (t_eff - t0) / (t1 - t0)
                cv = CURVAS.get((r0, r1), ('suave', 'suave'))
                cb, cf = cv[:2]
                P = T.mistura(A, B, _curva(cb, u))
                Pf = T.mistura(A, B, _curva(cf, u))
                P['piv'], P['ang'] = Pf['piv'], Pf['ang']
                if len(cv) > 2:
                    P['ang'] = T.mistura(A, B, _curva(cv[2], u))['ang']
                break
        else:
            P = self.Ps[-1][2]
        tf = t if not (24 <= t <= 24 + CONGELA) else 24
        pt, pf = _pe_no_quadro(self.pes['t'], tf), _pe_no_quadro(self.pes['f'], tf)
        return junta_P(P, _tornozelos(pt, pf))


class C2:
    """Base aprovada (F1.1) — réplica da trilha do rig, mesmos quadros do motor."""
    nome = 'C2'

    def __init__(self):
        self.guarda = T.para_P(GUARDA)
        self.ik = T.ik_contato(E._P_c2('contato'), E.ALVO)
        self.p6 = 1.2 + (2.5 - 1.2) * (6 - 2) / 4.0

    def quadro(self, t):
        C = E.C2
        if t <= 18:
            a, b, e = T.segmento(C['preparo'], t)
            A = self.guarda if a == 'guarda' else E._P_c2(a)
            B = self.guarda if b == 'guarda' else E._P_c2(b)
            P, q = T.mistura(A, B, e), t
        elif t < 24:
            sd = ((t - 18) / 6.0) ** self.p6
            P, q = T.aplica_ik(E._descida_c2(sd), self.ik, sd), t
        elif t <= 24 + CONGELA:
            P, q = T.aplica_ik(E._P_c2('contato'), self.ik), 24
        else:
            k = t - 24 - CONGELA
            a, b, e = T.segmento(C['acerto'], k)
            A = T.aplica_ik(E._P_c2(a), self.ik) if a == 'contato' else (self.guarda if a == 'guarda' else E._P_c2(a))
            B = self.guarda if b == 'guarda' else E._P_c2(b)
            P, q = T.mistura(A, B, e), 24 + k
        pes = T.pes_quadro('preparo', q) if q <= 24 else T.pes_quadro('acerto', q - 24)
        return junta_P(P, pes)


def propostas():
    p03 = [dict(q) for q in P4._F12['P03']['poses']]
    for q in p03:
        q.pop('_medidas', None)
    p03 = [E.resolve(E.resolve(q)[0])[0] for q in p03]
    out = {'C2': C2(), 'P03': Proposta('P03', p03)}
    for v in ('passo', 'apoios'):
        seq, _ = P4.chaves(v)
        pux, _ = E.resolve(P4.puxada(seq[8], seq[9]))
        pux['_sem_pes'] = True
        xf = float(seq[9]['pes']['f'][0])
        pes = {'f': [(tau('+11'), xf, 0.0, 0.0), (tau('+15'), 9.0, 0.0, 0.0)]}
        g12, _ = E.resolve(P4.passagem_guarda(seq[9]))
        g12['_sem_pes'] = True
        out['P04 ' + v] = Proposta('P04 ' + v, seq, extra_pes=pes, extras=[('+12', g12)])
        if v == 'passo':     # alternativa de volta medida no T03: desliza no topo e só então cai (chave +6)
            out['P04 desliza'] = Proposta('P04 desliza', seq, extra_pes=pes, extras=[('+6', pux), ('+12', g12)])
    out['P04'] = out['P04 passo']
    return out


TESTES = {
    'T01': ('aproximação + impacto', ['C2', 'P03', 'P04'], 20, 24 + CONGELA),
    'T02': ('transferência do corpo', ['C2', 'P04 passo', 'P04 apoios'], 14, 24 + CONGELA),
    'T03': ('dissipação + recuperação', ['C2', 'P03', 'P04', 'P04 desliza'], 24, tau('+16')),
}


# ---------------------------------------------------------------- medidas por quadro
def _cot_ang(J, i):
    o = J['ombro_t'] if i == 0 else J['ombro_f']
    c, m = J['cot%d' % i], J['mao%d' % i]
    return math.degrees(abs(cmath.phase((o - c) / (m - c))))


def _apoio(J):
    t = [J['calc0'].imag > -1.0, J['ponta0'].imag > -1.0]
    f = [J['calc1'].imag > -1.0, J['ponta1'].imag > -1.0]
    if any(t) and any(f):
        return 'dois pés'
    if any(t):
        return 'só trás (passagem)'
    if any(f):
        return 'só frente'
    return 'no ar'


def _contatos(J):
    return {'calc0': J['calc0'], 'ponta0': J['ponta0'], 'calc1': J['calc1'], 'ponta1': J['ponta1']}


def mede(quadros):
    """[(t, J)] → linhas da telemetria."""
    linhas = []
    ant = None
    for t, J in quadros:
        face = J['ferr_fim'] + J['normal'] * E.FE['cabeca'][1] / 2
        ang = math.degrees(cmath.phase(J['ferr_dir']))
        lin = {'quadro': rotulo(t), 'tau': t, 'face_x': round(face.real, 2), 'face_y': round(face.imag, 2),
               'cabo_graus': round(ang, 1)}
        if ant:
            fa, aa, Ja = ant
            d = face - fa
            lin['face_desloc_px'] = round(abs(d), 2)
            lin['face_dir_graus'] = round(math.degrees(cmath.phase(d)), 1) if abs(d) > 0.05 else ''
            lin['cabo_giro_graus'] = round((ang - aa + 180) % 360 - 180, 1)
            lin['salto_cotovelo_graus'] = round(max(abs(_cot_ang(J, i) - _cot_ang(Ja, i)) for i in (0, 1)), 1)
            ca, cb = _contatos(Ja), _contatos(J)
            lin['deslize_pe_px'] = round(max([abs(cb[k].real - ca[k].real) for k in cb
                                              if ca[k].imag > -0.5 and cb[k].imag > -0.5] or [0.0]), 2)
        else:
            for k in ('face_desloc_px', 'face_dir_graus', 'cabo_giro_graus', 'salto_cotovelo_graus', 'deslize_pe_px'):
                lin[k] = ''
        lin['erro_mao_pega_px'] = round(max(abs(J['mao1'] - J['pega1']), abs(J['mao0'] - J['pega2'])), 2)
        lin['pivo_corrigido_px'] = round(J['corr'], 2)
        lin['bracos_tras'], lin['bracos_frente'] = round(J['ext'][0], 2), round(J['ext'][1], 2)
        b0, b1 = J['base']
        lin['margem_cm_px'] = round(min(J['cm'].real - b0, b1 - J['cm'].real), 1)
        lin['apoio'] = _apoio(J)
        lin['face_alvo_px'] = round(J['toque'], 2)
        lin['marreta_dentro_alvo_px'] = round(max(0.0, -J['cabeca_dentro']), 2)
        lin['marreta_abaixo_chao_px'] = round(max(0.0, max(c.imag for c in E._cantos(J['ferr_fim'], J['ferr_dir']))),
                                             2)
        lin['viseira'] = round(L.viseira_visivel(J), 2)
        linhas.append(lin)
        ant = (face, ang, J)
    return linhas


def mascara(J, k=1.0):
    tela = BR.Tela(300, 220, fundo=(255, 255, 255), ss=1)   # largo: a marreta à frente não pode ser cortada
    BR.Pincel(tela, 130, 200, k, cor_unica=(0, 0, 0, 255)).robo(J)
    return np.array(tela.im.convert('L')) < 128


def iou(a, b):
    return float((a & b).sum()) / max(float((a | b).sum()), 1.0)


# ---------------------------------------------------------------- desenho e vídeo
def _painel(tela, x0, J, nome, t, tecnico, rastro, k, cw):
    ox, oy = x0 + 60 * k, 40 + 150 * k - 12 * k
    E.celula(tela, ox, oy, k, J)
    if tecnico:
        pc = BR.Pincel(tela, ox, oy, k)
        pc.esqueleto(J)
        if len(rastro) > 1:
            pc.linha(rastro, (0x25, 0x7d, 0xe0, 255), 2)
        for z in rastro:
            pc.circulo(z, 2.5, (0x25, 0x7d, 0xe0, 255), px=True)
        b0, b1 = J['base']
        pc.linha([complex(b0, 1.5), complex(b1, 1.5)], (0x00, 0x9e, 0x73, 255), 4)
        cm = J['cm']
        pc.circulo(cm, 4, (0xe0, 0x4a, 0x2c, 255), contorno=(255, 255, 255, 255), larg=1.5, px=True)
    PR._texto(tela, x0 + cw * k / 2, 8, nome, 17, negrito=True, ancora='ma')


def video(teste, props):
    titulo, nomes, t0, t1 = TESTES[teste]
    k, cw = 2.6, 145
    W = int(cw * k)
    H = 40 + int(150 * k) + 30
    seqs = {n: [(t, props[n].quadro(t)) for t in range(t0, t1 + 1)] for n in nomes}
    for tecnico in (False, True):
        d = os.path.join(TMP, teste + ('_tec' if tecnico else ''))
        shutil.rmtree(d, ignore_errors=True)
        os.makedirs(d)
        rastros = {n: [] for n in nomes}
        for i in range(t1 - t0 + 1):
            tela = BR.Tela(W * len(nomes), H, fundo=E.FUNDO, ss=2)
            for c, n in enumerate(nomes):
                t, J = seqs[n][i]
                face = J['ferr_fim'] + J['normal'] * E.FE['cabeca'][1] / 2
                rastros[n].append(face)
                _painel(tela, c * W, J, n, t, tecnico, rastros[n][-8:], k, cw)
            PR._texto(tela, 12, H - 24, '%s · %s' % (teste, rotulo(seqs[nomes[0]][i][0])), 13, cor=(0x8a, 0x91, 0x9c))
            tela.final().convert('RGB').save(os.path.join(d, '%03d.png' % i))
        n_q = t1 - t0 + 1
        # 60 q/s: o fragmento + 30 quadros parados no fim, 3 voltas; lento: 15 q/s, 1 volta
        lista = os.path.join(d, 'lista.txt')
        with open(lista, 'w') as f:
            for _ in range(3):
                for i in range(n_q):
                    f.write("file '%03d.png'\nduration %.6f\n" % (i, 1 / 60))
                f.write("file '%03d.png'\nduration %.6f\n" % (n_q - 1, 0.5))
            f.write("file '%03d.png'\n" % (n_q - 1))
        suf = '_tecnico' if tecnico else ''
        _ff(['-f', 'concat', '-safe', '0', '-i', lista, '-vsync', 'cfr', '-r', '60'],
            os.path.join(VID, 'rc04_f13_%s%s.mp4' % (teste, suf)))
        if not tecnico:
            _ff(['-framerate', '15', '-i', os.path.join(d, '%03d.png')],
                os.path.join(VID, 'rc04_f13_%s_lento.mp4' % teste))
    return seqs


def _ff(entrada, saida):
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error'] + entrada +
                   ['-vf', 'pad=ceil(iw/2)*2:ceil(ih/2)*2', '-pix_fmt', 'yuv420p', '-c:v', 'libx264', '-crf', '18',
                    saida], check=True)


def tira(teste, seqs, saida, passo=1):
    """Tira de quadros (limpa): uma linha por proposta, um quadro por coluna."""
    titulo, nomes, t0, t1 = TESTES[teste]
    ts = [t for t in range(t0, t1 + 1) if t <= 25 or t > 24 + CONGELA]
    ts = ts[::passo]
    k, cw, ch = 1.5, 140, 150
    W, H = int(cw * k), int(ch * k)
    tela = BR.Tela(90 + W * len(ts), 30 + H * len(nomes), fundo=E.FUNDO)
    for c, t in enumerate(ts):
        PR._texto(tela, 90 + c * W + W / 2, 8, rotulo(t).replace('acerto ', ''), 12, cor=(0x8a, 0x91, 0x9c), ancora='ma')
    for r, n in enumerate(nomes):
        dic = dict(seqs[n])
        PR._texto(tela, 8, 30 + r * H + H / 2, n, 15, negrito=True, ancora='lm')
        for c, t in enumerate(ts):
            E.celula(tela, 90 + c * W + 58 * k, 30 + (r + 1) * H - 12 * k, k, dic[t])
    tela.final().save(saida)


def main(testes):
    os.makedirs(VID, exist_ok=True)
    os.makedirs(ART, exist_ok=True)
    props = propostas()
    resumo = []
    for teste in testes:
        seqs = video(teste, props)
        titulo, nomes, t0, t1 = TESTES[teste]
        campos = None
        with open(os.path.join(ART, '%s_telemetria.csv' % teste), 'w', newline='') as f:
            w = None
            for n in nomes:
                for lin in mede(seqs[n]):
                    lin = dict({'proposta': n}, **lin)
                    if w is None:
                        campos = list(lin)
                        w = csv.DictWriter(f, fieldnames=campos)
                        w.writeheader()
                    w.writerow(lin)
        tira(teste, seqs, os.path.join(ART, '%s_quadros.png' % teste), passo=1 if teste != 'T03' else 2)
        resumo.append((teste, nomes, seqs))
    return props, resumo


# ---------------------------------------------------------------- volta × antecipação (silhueta)
ANTECIPA = {'N+10': 10, 'N+16': 16, 'N+18': 18}


def iou_volta(props, nomes=('C2', 'P03', 'P04')):
    """Para cada quadro da volta (+1..+16), a maior IoU com as silhuetas de antecipação (N+10/16/18)."""
    res = {}
    for n in nomes:
        pr = props[n]
        ant = {r: mascara(pr.quadro(t)) for r, t in ANTECIPA.items()}
        lin = []
        for k in range(1, 17):
            mk = mascara(pr.quadro(tau('+%d' % k)))
            r, v = max(((r, iou(mk, a)) for r, a in ant.items()), key=lambda x: x[1])
            lin.append((k, r, v))
        res[n] = lin
    return res


def prancha_iou(props, caminho):
    """TÉCNICA: para cada proposta, o quadro da volta mais parecido com a antecipação, sobreposto."""
    from PIL import Image, ImageDraw
    res = iou_volta(props)
    azul, laranja, cinza = (0x25, 0x7d, 0xe0), (0xf4, 0x72, 0x30), (0x44, 0x44, 0x44)
    cw, ch = 420, 310
    im = Image.new('RGB', (cw * len(res), ch + 70), (255, 255, 255))
    d = ImageDraw.Draw(im)
    fonte = E.fonte(17)
    for i, (n, lin) in enumerate(res.items()):
        k, r, v = max(lin, key=lambda x: x[2])
        pr = props[n]
        ma = mascara(pr.quadro(ANTECIPA[r]))
        mb = mascara(pr.quadro(tau('+%d' % k)))
        rgb = np.full(ma.shape + (3,), 255, np.uint8)
        rgb[ma & ~mb] = azul
        rgb[mb & ~ma] = laranja
        rgb[ma & mb] = cinza
        cel = Image.fromarray(rgb).resize((cw - 20, (cw - 20) * 220 // 300), Image.NEAREST)
        im.paste(cel, (i * cw + 10, 10))
        d.text((i * cw + 14, ch + 4), '%s: volta +%d x antecipação %s' % (n, k, r), fill=(20, 20, 20), font=fonte)
        d.text((i * cw + 14, ch + 30), 'IoU %.2f (máx. da volta +1..+16)' % v, fill=(20, 20, 20), font=fonte)
    d.text((10, ch + 52), 'azul = só antecipação · laranja = só volta · cinza = as duas', fill=(90, 90, 90), font=fonte)
    im.save(caminho)
    return res


if __name__ == '__main__':
    if sys.argv[1:2] == ['iou']:
        for n, lin in prancha_iou(propostas(), os.path.join(ART, 'volta_x_antecipacao.png')).items():
            print(n, ' '.join('+%d:%s=%.2f' % x for x in lin))
    else:
        main(sys.argv[1:] or list(TESTES))
