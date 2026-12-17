"""Especial 1 de 4: o TCHIBUM (▼ + especial), prancha de chaves tick a tick (proposta para aprovação, 2026-12-17).

Coreografia aprovada (especiais_prancha.png): agacha de mergulhador → pula de cabeça (a marreta vai na frente, como
a ponta de um mergulho) → TCHIBUM! na poça → nada escondida (só o capacete e os olhos fora d'água) → ESTOURA para
cima em cima da coluna d'água, a marreta para cima → no alto sacode a água → a marreta volta por cima da cabeça e ela
pousa amassando na poça.

Ritmo 1× (aprovado): um desenho por tick do jogo. Muda só o desenho e os efeitos. Não mudam (data/bichos/capivara.json
› golpes.tchibum e regras_golpe.esp): preparo 10 · nada 6 a 40 (enquanto segura) · estouro 4 · volta 20, dano 8,
ângulo 85°, força 950, recarga 240, os 3 px por tick do preparo, os 5 px por tick nadando, a caixa da coluna
(−30…30 × −124…4) e o rival levantado 80 px.

Uso: python3 art/src/personagens/tchibum_capivara.py → art/out/arena/tchibum_prancha.png
     (--so-confere: só confere as mãos e a marreta dentro da caixa)
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import kit_anim as KT  # noqa: E402  (antes de tudo: troca P.corpo pelo corpo do kit, que sabe _sub)
import capivara as C  # noqa: E402
import combo_capivara as CC  # noqa: E402
import corpo_capivara as CB  # noqa: E402
import especiais_capivara as ES  # noqa: E402
import marretada_capivara as MC  # noqa: E402
import piloto as P  # noqa: E402
import visual as V  # noqa: E402

ROOT = C.ROOT
K, entre = CB.K, CB.entre
Q = ES.REGRA["tchibum"]
PREP, ATIVO, VOLTA = Q["prep"], Q["ativo"], Q["volta"]
NMIN, NMAX = Q["min"], Q["max"]
PASSO, VEL = ES.REGRA["tch_prep_passo"], Q["vel"]
CAIXA = ES.REGRA["caixa_tchibum"]
SC = (0, -36)                       # centro do giro do corpo no mergulho (o mesmo do kit)
NADA_VOLTA = 8                      # a volta do nado (boia, orelhas) repete a cada 8 ticks
POCA_X = 2 * PASSO + 24             # a poça aparece no tick 2, 24 px na frente (bicho_capivara.gd)


def r_prep(t):
    return PASSO * (t + 1)


def KA(rr, lean, dx, dy, sq, curva, hang, pt, pf, *a, **kw):
    """K no ar: os pés andam junto com o corpo (medidos da raiz deste tick)."""
    return K(rr, lean, dx, dy, sq, curva, hang, (rr + pt[0],) + tuple(pt[1:]), (rr + pf[0],) + tuple(pf[1:]), *a, **kw)


# ---------------------------------------------------------------- PREPARO (10): agacha de mergulhador e pula de cabeça
def preparo():
    r = [r_prep(t) for t in range(PREP)]
    T, F = -10, 12                                           # pés da guarda (mundo, raiz 0)
    ks = [
        # 0 começa a agachar: o peso vai para trás, a marreta desce para trás
        K(r[0], 12, 1, 4, 0.9, 6, 10, (T, 0, 5), (F + 3, 0, 0), "brilho", 12, mao=(2, 2), a=176, tool_back=True),
        # 1 agacha fundo, o pé da frente abre; a marreta atrás, as orelhas grudam
        K(r[1], 24, 3, 9, 0.8, 12, 20, (T - 2, 0, 10), (F + 6, 0, 0), "brilho", 24, mao=(-10, 0), a=200, tool_back=True),
        # 2 no fundo, de olho na poça que abre na frente
        K(r[2], 28, 4, 10, 0.77, 15, 24, (T - 2, 0, 12), (F + 6, 0, 0), "brilho", 28, mao=(-13, 1), a=208,
          tool_back=True),
        # 3 EMPURRA: as pernas esticam, ela fica na ponta dos pés; os braços sobem por trás
        K(r[3], 30, 4, -3, 1.08, 4, 6, (T - 4, -4, 40), (F + 6, -2, 24), "esforco", -12, mao=(2, -14), a=246,
          tool_back=True, ombro=(2, -3), pescoco=(1, -1)),
        # 4 sai do chão: a marreta passa por cima da cabeça, as pernas ficam para trás
        KA(r[4], 14, 2, -2, 1.14, -4, -4, (-16, -10, 52), (-4, -12, 40), "grito", -26, mao=(8, -18), a=276,
           air=-18, spin=18, spin_c=SC, ombro=(2, -4), pescoco=(1, -2), helmet_dy=-2),
        # 5 VOA DE CABEÇA: esticada como uma flecha, a marreta na frente
        KA(r[5], 8, 1, -2, 1.18, -6, -10, (-18, -12, 70), (-8, -16, 78), "grito", -32, mao=(10, -18), a=288,
           air=-34, spin=46, spin_c=SC, ombro=(2, -4), pescoco=(1, -2), helmet_dy=-3),
        # 6 no alto do arco
        KA(r[6], 6, 1, -2, 1.18, -6, -10, (-18, -12, 74), (-8, -16, 82), "grito", -34, mao=(10, -18), a=290,
           air=-38, spin=76, spin_c=SC, ombro=(2, -4), pescoco=(1, -2), helmet_dy=-3),
        # 7 vira para baixo
        KA(r[7], 6, 1, -2, 1.2, -6, -10, (-18, -12, 76), (-8, -16, 84), "esforco", -34, mao=(10, -18), a=290,
           air=-30, spin=106, spin_c=SC, ombro=(2, -4), pescoco=(1, -2), helmet_dy=-3),
        # 8 mergulha: a marreta já aponta para a água
        KA(r[8], 4, 1, -2, 1.22, -6, -10, (-16, -12, 78), (-6, -16, 86), "esforco", -36, mao=(10, -18), a=290,
           air=-16, spin=134, spin_c=SC, ombro=(2, -4), pescoco=(1, -2), helmet_dy=-3),
        # 9 TCHIBUM!: entra de cabeça (o que passa da água some); as pernas para cima
        KA(r[9], 2, 0, -2, 1.24, -4, -8, (-14, -12, 80), (-4, -16, 88), "grito", -36, mao=(10, -18), a=290,
           air=2, spin=158, spin_c=SC, ombro=(2, -4), pescoco=(1, -2), helmet_dy=-3),
    ]
    return ks


# ---------------------------------------------------------------- NADA (6 a 40): só o capacete e os olhos fora d'água
def nado(u, r0=None):
    """O tick u do nado: a cabeça boia (desce e sobe 1,5 px), as orelhas abanam, o olho espia."""
    r0 = r_prep(PREP - 1) if r0 is None else r0
    w = 2 * math.pi * u / NADA_VOLTA
    suby = 5.0 + 1.5 * math.sin(w)                           # o centro da cabeça abaixo da linha d'água
    if u == 0:
        suby = 12.0                                          # ainda afundando
    elif u == 1:
        suby = 7.5
    p = {"_sub": True, "_u": u, "_suby": round(suby, 2), "_ear": round(-20 + 8 * math.sin(w + 1.0), 1),
         "_rot": round(-6 + 3 * math.sin(w + 0.6), 1), "face": "brilho", "_r": r0 + VEL * (u + 1)}
    p.update(dict(CB.guarda(0), _sub=True))
    p["face"] = "brilho"
    return p


# ---------------------------------------------------------------- ESTOURO (4, ativo) e VOLTA (20)
AIR_EST = [-4, -12, -18, -22]
AIR_VOLTA = [-28, -33, -36, -37, -35, -30, -22, -12, -3]
# a coluna d'água (efeitos.gd › "coluna": nasce 1 tick antes do estouro, cresce em 3 ticks até 126, fica até o 7º e
# some até o 16º): a altura em cada tick do estouro (0–3) e da volta (4–23)
COLUNA = [42, 84, 124, 124, 124, 124, 124, 124] + [round(124 * (1 - i / 9)) for i in range(1, 10)] + [0] * 7


def estouro_volta(r):
    ks = []
    # ESTOURO: sobe esticada em cima da coluna, a marreta para cima (pés juntos apontando para baixo)
    for u, air in enumerate(AIR_EST):
        sq, mao, a = [(1.26, (6, -12), 284), (1.24, (6, -10), 284), (1.2, (6, -8), 286), (1.18, (8, -6), 288)][u]
        ks.append(KA(r, -4, 0, -4, sq, -6, -12, (-4, -3, 14), (4, -3, -10), "grito", -36 + 2 * u, mao=mao,
                     a=a, air=air, ombro=(0, -4), pescoco=(0, -2), helmet_dy=-4))
    # VOLTA 0–3: no alto sacode a água (encolhe, a marreta vai para trás da cabeça, as orelhas sacodem)
    ks.append(KA(r, -2, 0, -3, 1.1, -2, -8, (-6, -6, 16), (6, -8, -12), "grito", -30, mao=(4, -12), a=276,
                 air=AIR_VOLTA[0], ombro=(0, -3), pescoco=(0, -1), helmet_dy=-3))
    ks.append(KA(r, 6, 1, -2, 0.96, 6, 10, (-8, -12, 20), (8, -14, -12), "satisfeito", 30, mao=(-2, -16), a=238,
                 air=AIR_VOLTA[1], tool_back=True, helmet_dy=1))
    ks.append(KA(r, -4, 0, -2, 0.94, 4, -10, (-8, -12, 18), (8, -14, -10), "satisfeito", -26, mao=(-4, -16), a=226,
                 air=AIR_VOLTA[2], tool_back=True, helmet_dy=-1))
    ks.append(KA(r, 6, 1, -2, 0.95, 5, 10, (-8, -11, 16), (8, -13, -8), "satisfeito", 24, mao=(-4, -16), a=232,
                 air=AIR_VOLTA[3], tool_back=True, helmet_dy=1))
    # VOLTA 4–8: cai; a marreta volta por cima da cabeça para a frente; as pernas abrem para o pouso
    ks.append(KA(r, 4, 1, -2, 1.0, 2, 4, (-8, -9, 12), (8, -10, -6), "normal", 6, mao=(2, -18), a=262,
                 air=AIR_VOLTA[4], tool_back=True))
    ks.append(KA(r, 8, 1, -1, 1.02, 0, 4, (-9, -7, 10), (9, -8, -4), "normal", -8, mao=(8, -16), a=296,
                 air=AIR_VOLTA[5]))
    ks.append(KA(r, 10, 1, 0, 1.04, -2, 2, (-10, -5, 8), (10, -6, -2), "esforco", -18, mao=(14, -10), a=330,
                 air=AIR_VOLTA[6]))
    ks.append(KA(r, 12, 2, 1, 1.06, -2, 0, (-11, -3, 6), (12, -4, 0), "esforco", -24, mao=(16, -4), a=356,
                 air=AIR_VOLTA[7]))
    ks.append(KA(r, 12, 2, 1, 1.06, -2, 0, (-12, -1, 4), (13, -1, 0), "esforco", -26, mao=(16, 0), a=368,
                 air=AIR_VOLTA[8]))
    # VOLTA 9: POUSA amassando na poça
    ks.append(K(r, 14, 2, 8, 0.8, 8, 14, (r - 13, 0, 0), (r + 14, 0, 0), "esforco", 22, mao=(15, 4), a=382,
                helmet_dy=-3))
    # 10 passa do ponto (estica um pouco)
    ks.append(K(r, 6, 1, -1, 1.05, 0, 4, (r - 12, 0, 4), (r + 13, 0, 0), "satisfeito", -8, mao=(15, 6), a=380))
    # 11–12 assenta
    ks.append(K(r, 9, 1, 2, 0.95, 2, 6, (r - 11, 0, 5), (r + 13, 0, 0), "satisfeito", 8, mao=(14, 6), a=380))
    ks.append(K(r, 8, 0, 0, 1.0, 0, 4, (r - 11, 0, 5), (r + 12, 0, 0), "satisfeito", 2, mao=(14, 6), a=380))
    g = dict(CB.guarda(r), tool=(16, -36, 380))              # a guarda com o ângulo contínuo (GUARDA_380)
    ini = ks[-1]
    falta = ATIVO + VOLTA - len(ks)
    for i in range(1, falta + 1):
        u = i / falta
        ks.append(entre(ini, g, 1 - (1 - u) ** 2))
    assert len(ks) == ATIVO + VOLTA, len(ks)
    return ks


def poses(n_nado=8):
    """Linha do tempo de uma vez: preparo + n_nado ticks nadando + estouro + volta (cada pose com _r no mundo)."""
    ks = preparo()
    nd = [nado(u) for u in range(n_nado)]
    r_fim = nd[-1]["_r"]
    return ks, nd, estouro_volta(r_fim)


def trilhas():
    """As 4 trilhas do jogo (bicho_capivara.gd › mostra), nos nomes de hoje: tch_prep, tch_sub, tch_est, tch_volta."""
    pr, _, ev = poses(1)
    return {"tch_prep": pr, "tch_sub": [nado(u) for u in range(NMAX)], "tch_est": ev[:ATIVO], "tch_volta": ev[ATIVO:]}


# o que o jogo faz em cada tick além da pose (capivara_rig.gd › kit): borra = o arco de giz da marreta; corte = o
# corpo some da linha d'água (y nos pés) para baixo; fx = poeira; espuma = o colchão de espuma debaixo dos pés
MARCAS = {
    "tch_prep": {3: {"fx": [["poeira", -24.0, 0, 2, -1]]}, 5: {"borra": True}, 6: {"borra": True}, 7: {"borra": True},
                 8: {"corte": 0.0}, 9: {"corte": 0.0}},
    "tch_sub": {u: {"corte": 0.0} for u in range(NMAX)},
    "tch_est": {0: {"corte": 0.0, "espuma": True}, 1: {"espuma": True}, 2: {"espuma": True}, 3: {"espuma": True}},
    "tch_volta": {0: {"espuma": True}, 1: {"espuma": True}, 2: {"espuma": True}, 3: {"espuma": True}},
}


# ---------------------------------------------------------------- conferências
def mundo(p, q):
    """Um ponto do corpo (local, antes do giro) no lugar em que ele aparece (giro em volta de spin_c e o pulinho)."""
    s = math.radians(p.get("spin", 0.0))
    c = p.get("spin_c", SC)
    x, y = q[0] - c[0], q[1] - c[1]
    return (c[0] + x * math.cos(s) - y * math.sin(s), c[1] + x * math.sin(s) + y * math.cos(s) + p.get("air", 0))


def ponta(p):
    return mundo(p, CC.ponta(p))


def confere():
    pr, nd, ev = poses()
    CC.confere("tchibum_prep", pr)
    CC.confere("tchibum_volta", ev)
    for u in range(ATIVO):
        hx, hy = ponta(ev[u])
        ok = CAIXA[0] <= hx <= CAIXA[2] and CAIXA[1] <= hy <= CAIXA[3]
        print(f"  estouro {u}: cabeça da marreta ({hx:.0f}, {hy:.0f}) caixa {CAIXA} {'ok' if ok else 'FORA'}")


# ---------------------------------------------------------------- efeitos (coordenadas do bicho no mundo, k=1)
def arco_mergulho(ks, t0, t1, r_ref):
    """O rastro ARCO no caminho da cabeça da marreta (com o giro e o pulinho): fino no rabo, largo na ponta."""
    pts = []
    for t in range(t0, t1 + 1):
        a, b = ks[t], ks[min(t + 1, t1)]
        for j in range(4 if t < t1 else 1):
            u = j / 4
            p = entre(a, b, u)
            p["spin"] = a.get("spin", 0) + (b.get("spin", 0) - a.get("spin", 0)) * u
            p["air"] = a.get("air", 0) + (b.get("air", 0) - a.get("air", 0)) * u
            p["spin_c"] = SC
            x, y = ponta(p)
            pts.append((x + p["_r"] - r_ref, y))
    n = len(pts)
    ext, inn = [], []
    for i, (x, y) in enumerate(pts):
        x0, y0 = pts[max(0, i - 1)]
        x1, y1 = pts[min(n - 1, i + 1)]
        nx, ny = -(y1 - y0), (x1 - x0)
        ln = math.hypot(nx, ny) or 1.0
        nx, ny = nx / ln, ny / ln
        if ny > 0:                                            # a borda de fora fica do lado de cima do caminho
            nx, ny = -nx, -ny
        u = i / (n - 1)
        w = 3 + 15 * u ** 0.6
        ext.append((x + nx * w, y + ny * w))
        inn.append((x - nx * w * 0.35, y - ny * w * 0.35))
    meio = [((a[0] + b[0]) / 2, (a[1] + b[1]) / 2) for a, b in zip(ext, inn)]

    def pl(a_, b_, dx=0.0, dy=0.0):
        return " ".join(f"{x + dx:.1f},{y + dy:.1f}" for x, y in a_ + b_[::-1])
    return (f'<polygon points="{pl(ext, meio, 2, 3)}" fill="{C.INK}" opacity="0.14"/>'
            f'<polygon points="{pl(meio, inn)}" fill="{V.CREME}" opacity="0.45"/>'
            f'<polygon points="{pl(ext, meio)}" fill="{V.CREME}" opacity="0.95"/>')


def coluna_sob(air, quebra=0.0, seed=5):
    """A coluna d'água de papel debaixo dos pés (da poça até os pés) + a capa de água em volta das pernas."""
    if air > -4:
        return ""
    return ES.coluna(0, 0, air + 6, 40, 26, seed=seed, quebra=quebra)


def capa(air, seed=6):
    """A água que sobe junto, em volta do corpo até a cintura (meia-lua de papel) + os pingos até a ponta da marreta."""
    y = air
    o = ES.papel(f'<path d="M-24,{y + 4} Q-30,{y - 26} -12,{y - 40} Q-18,{y - 18} -8,{y + 2} Z" fill="{ES.AGUA}" opacity="0.92"/>'
                 f'<path d="M24,{y + 4} Q30,{y - 26} 12,{y - 40} Q18,{y - 18} 8,{y + 2} Z" fill="{ES.AGUA}" opacity="0.92"/>')
    o += ES.gotas(0, y - 70, 10, 26, 58, -175, -5, seed, 2.4, 4.2)
    return o


def escala(cx, k, conteudo):
    return f'<g transform="translate({cx:.1f},0) scale({k}) translate({-cx:.1f},0)">{conteudo}</g>'


def espuma(air, i):
    """Debaixo dos pés de quem vai em cima da coluna: um colchão de espuma de papel creme + pingos para os lados."""
    o = "".join(f'<circle cx="{dx}" cy="{air + dy:.1f}" r="{r}" fill="{V.CREME}"/>'
                for dx, dy, r in ((-14, 2, 7), (-4, 4, 8.5), (8, 3, 8), (16, 1, 6)))
    return ES.papel(o) + ES.gotas(0, air, 6, 12, 30, -200, 20, 60 + i, 2.0, 3.2)


def efeitos(fase, i, p, total=None):
    """(atrás, frente) do tick i da fase, em coordenadas do bicho (raiz = 0, chão = 0)."""
    atras, frente = "", ""
    if fase == "prep":
        if i >= 2:
            rx = {2: 20, 3: 32}.get(i, 42)
            atras += ES.poca(POCA_X - p["_r"], rx)
        if i == 3:
            frente += ES.poeira(-24, -1, 2)
        if i >= 5 and i != 9:
            frente += ""
        if i == 9:                                            # a coroa fica atrás: as pernas aparecem por cima
            atras += escala(POCA_X - p["_r"] - 2, 0.9, ES.coroa(POCA_X - p["_r"] - 2))
            frente += ES.gotas(POCA_X - p["_r"], -20, 7, 26, 48, -170, -10, 13, 2.2, 3.6)
    elif fase == "nado":
        atras += ES.poca(0, 42)
        if i == 0:
            atras += escala(0, 0.6, ES.coroa(0, seed=4))
        frente += ES.ondas(-6, 1, 3)
        if i % 6 == 0:
            frente += ES.giz("M-30,2 Q0,-10 30,2", 2.0, 0.8)
    elif fase == "est":
        atras += ES.poca(0, 42) + ES.coluna(0, 0, -COLUNA[i], 60, 44, seed=5 + i)
        frente += espuma(p.get("air", 0), i)
        if i >= 1:
            frente += ES.riscos_sobe(0, p.get("air", 0) - 40, 50)
    elif fase == "volta":
        air = p.get("air", 0)
        h = COLUNA[ATIVO + i]
        atras += ES.poca(0, 42 if i < 14 else 42 - 3 * (i - 13))
        if h > 6:
            atras += ES.coluna(0, 0, -h, 46 - 10 * (i > 3), 30 - 8 * (i > 3), seed=20 + i,
                               quebra=0.0 if i <= 3 else min(0.8, 0.15 * (i - 3)))
        if i <= 3:
            frente += espuma(air, 3 + i)
        if 1 <= i <= 3:
            frente += ES.gotas(2, air - 52, 12, 26, 46, -200 + 30 * i, 20 + 30 * i, 31 + i)
        if i == 9:
            frente += ES.gotas(0, -4, 10, 10, 36, -170, -10, 41, 2.2, 3.8)
        if i == 10:
            frente += ES.gotas(0, -14, 6, 20, 44, -160, -20, 42, 1.8, 3.0)
    return atras, frente


# ---------------------------------------------------------------- prancha
def fig(p, x, y, k, clip=None):
    """O corpo (adesivo de papel); _sub = só a cabeça fora d'água (kit_anim.corpo_kit); clip = corta da água para baixo."""
    g = ES.fig(p, x, y, k)
    return f'<g clip-path="url(#{clip})">{g}</g>' if clip else g


ROT_PREP = ["agacha", "agacha fundo", "mira a poça", "EMPURRA", "sai do chão", "VOA DE CABEÇA", "no alto", "vira",
            "mergulha", "TCHIBUM!"]
ROT_NADO = ["afunda", "boia", "nada", "nada", "nada", "nada", "nada", "nada"]
ROT_EV = ["ESTOURA", "sobe", "sobe", "sobe", "no alto", "SACODE", "sacode", "sacode", "cai", "a marreta vem",
          "por cima", "abre as pernas", "quase", "POUSA", "passa do ponto", "assenta", "assenta", "guarda", "guarda",
          "guarda", "guarda", "guarda", "guarda", "guarda"]


def tira(b, clips, ks, fase, idx, rotulos, x, y, cel, k, r_ref, caixas=False, rival=None, arco=None, balao=None):
    for j, i in enumerate(idx):
        cx = x + j * cel
        b.append(f'<rect x="{cx}" y="{y}" width="{cel - 6}" height="10" rx="3" fill="#d9c7a6"/>')
        p = ks[i]
        x0 = cx + (cel - 6) / 2 - 6 * k
        fx = x0 + (p["_r"] - r_ref) * k
        cid = f"cl{len(clips)}"
        clips.append(f'<clipPath id="{cid}" clipPathUnits="userSpaceOnUse"><rect x="{cx - 40}" y="{y - 400}" '
                     f'width="{cel + 80}" height="{400 - 0.8}"/></clipPath>')
        at, fr = efeitos(fase, i, p)
        b.append(ES.no_local(fx, y, k, at))
        if arco and i in arco:
            b.append(f'<g clip-path="url(#{cid})">'
                     f'{ES.no_local(fx, y, k, arco_mergulho(ks, arco[i][0], arco[i][1], p["_r"]))}</g>')
        if rival and i in rival:
            b.append(ES.rival(rival[i][0], fx + rival[i][1] * k, y, k, op=0.55))
        if caixas:
            r = CAIXA
            b.append(f'<rect x="{fx + r[0] * k:.1f}" y="{y + r[1] * k:.1f}" width="{(r[2] - r[0]) * k:.1f}" '
                     f'height="{(r[3] - r[1]) * k:.1f}" fill="#d42035" fill-opacity="0.12" stroke="#d42035" '
                     f'stroke-width="2" stroke-dasharray="6 4"/>')
        corta = fase == "prep" and i >= 8 or fase == "est" and i == 0
        b.append(fig(p, fx, y, k, clip=cid if corta else None))
        b.append(ES.no_local(fx, y, k, fr))
        if balao and i in balao:
            b.append(ES.balao(fx + balao[i][1] * k, y + balao[i][2] * k, balao[i][0], 30, seed=7))
        rot = rotulos[i] if i < len(rotulos) else ""
        pre = {"prep": "", "nado": "n", "est": "e", "volta": "v"}[fase]
        b.append(C.label(cx + (cel - 6) / 2, y + 32, f"{pre}{i} · {rot}", 15,
                         col="#d42035" if (rot.isupper() or "!" in rot) else C.INK, weight=600))


def antes_poses():
    """O que o jogo mostra hoje (kit_anim.py), nas trilhas tch_prep, tch_sub, tch_est e tch_volta."""
    return [("preparo 0", KT.chaves(KT.TCH_PREP, 0)), ("preparo 4", KT.chaves(KT.TCH_PREP, 4)),
            ("preparo 9", KT.chaves(KT.TCH_PREP, 9)), ("nada", {"_sub": True, "_u": 3, "face": "normal"}),
            ("estouro 0", KT.chaves(KT.TCH_EST, 0)), ("estouro 3", KT.chaves(KT.TCH_EST, 3)),
            ("volta 3", KT.chaves(KT.TCH_VOLTA, 3)), ("volta 9", KT.chaves(KT.TCH_VOLTA, 9)),
            ("volta 19", KT.chaves(KT.TCH_VOLTA, 19))]


def prancha(saida=os.path.join(ROOT, "art/out/arena/tchibum_prancha.png")):
    from svg import doc, queue, render_all
    W = 2000
    lab, tb = C.label, C.text_block
    AZ, LA, CI, VM = "#3b6fb6", "#d98a1c", "#8a7f76", "#d42035"
    pr, nd, ev = poses()
    b, clips = [""], []
    b.append(lab(40, 62, "Capivara · TCHIBUM, especial ▼ (especial 1 de 4)", 46, anchor="start"))
    b.append(lab(40, 104, "Hoje o Tchibum tem poses soltas e um corpo duro. Proposta: corpo inteiro, tick a tick — "
                          "agacha, pula de cabeça, nada escondida, estoura em cima da coluna, sacode e pousa.",
                 22, anchor="start", weight=500))
    y = 130
    # ---- ANTES
    b.append(C.card(20, y, W - 40, 270))
    b.append(lab(40, y + 42, "ANTES (o que tem hoje)", 26, anchor="start", col=CI))
    b.append(tb(40, y + 80, ["o desenho do vídeo", "do kit: poucas poses,", "o corpo quase não", "dobra; poça lisa e",
                             "estrelas azuis"], 18))
    gy = y + 210
    for j, (rot, p) in enumerate(antes_poses()):
        cx = 300 + j * 186
        b.append(f'<rect x="{cx}" y="{gy}" width="180" height="10" rx="3" fill="#d9c7a6"/>')
        if "nada" in rot:
            b.append(ES.no_local(cx + 84, gy, 1.0, ES.poca(0, 36)))
        b.append(ES.fig(p, cx + 84, gy, 1.0, op=0.85))
        b.append(lab(cx + 90, gy + 32, rot, 15, weight=600, col=CI))
    y += 286
    # ---- AGORA
    altura = 1330
    b.append(C.card(20, y, W - 40, altura))
    b.append(lab(40, y + 42, "AGORA (tick a tick, 1 desenho por tick do jogo)", 26, anchor="start"))
    MC.faixa_tempo(b, 300, y + 64, 1180, [("preparo", PREP, AZ), ("nada", 8, "#2f9fb3"),
                                           ("acerta", ATIVO, VM), ("volta", VOLTA, CI)],
                   f"= {PREP + ATIVO + VOLTA} + o nado ({NMIN} a {NMAX})")
    k = 1.15
    # linha 1: preparo
    yy = y + 330
    b.append(tb(40, yy - 190, ["PREPARO (10)", "agacha de mergulha-", "dor; a poça abre na", "frente; EMPURRA; voa",
                               "de cabeça, a marreta", "na frente como a", "ponta do mergulho;", "TCHIBUM!"], 18))
    tira(b, clips, pr, "prep", list(range(PREP)), ROT_PREP, 280, yy, 168, k, pr[0]["_r"],
         arco={6: (4, 6), 8: (6, 8)}, balao={9: ("TCHIBUM!", -6, -118)})
    # linha 2: nado
    yy += 300
    b.append(tb(40, yy - 150, ["NADA (6 a 40)", "enquanto segura ▼:", "só o capacete e os", "olhos fora d'água;",
                               "a poça anda junto", "(5 px por tick);", "a cada 8 ticks a", "volta repete"], 18))
    tira(b, clips, nd, "nado", list(range(8)), ROT_NADO, 280, yy, 168, k, nd[0]["_r"])
    b.append(lab(280 + 8 * 168 + 20, yy - 60, "↻ repete", 24, anchor="start", col="#2f9fb3"))
    # linha 3: estouro + volta 0–5
    yy += 340
    b.append(tb(40, yy - 230, ["ESTOURO (4) e VOLTA", "sai da água esticada", "em cima da coluna,", "a marreta para",
                               "cima; no alto SACODE", "a água; a marreta", "vai para trás da", "cabeça"], 18))
    tira(b, clips, ev, "est", list(range(ATIVO)), ROT_EV, 280, yy, 168, k, ev[0]["_r"])
    tira(b, clips, ev[ATIVO:], "volta", list(range(6)), ROT_EV[ATIVO:], 280 + ATIVO * 168, yy, 168, k, ev[0]["_r"])
    # linha 4: volta 6–19
    yy += 300
    b.append(tb(40, yy - 150, ["VOLTA (cont.)", "cai; a marreta volta", "por cima da cabeça", "para a frente; POUSA",
                               "amassando na poça", "(pingos), passa do", "ponto e assenta"], 18))
    tira(b, clips, ev[ATIVO:], "volta", list(range(6, VOLTA)), ROT_EV[ATIVO:], 280, yy, 120, 0.95, ev[0]["_r"])
    y += altura + 16
    # ---- ALCANCE
    b.append(C.card(20, y, W - 40, 400))
    b.append(lab(40, y + 42, "ALCANCE (não muda)", 26, anchor="start", col=CI))
    b.append(tb(40, y + 80, ["a caixa de hoje", "(vermelho): a coluna", "inteira, da poça até", "124 px de altura;",
                             "a cabeça da marreta", "fica dentro dela nos", "4 ticks; quem está", "em cima é levantado",
                             "80 px e lançado a 85°"], 18))
    riv = {1: (dict(ES.RIV_VOA, air=-72, spin=-10), 26), 2: (dict(ES.RIV_VOA, air=-96, spin=-14), 30),
           3: (dict(ES.RIV_VOA, air=-116, spin=-18), 34)}
    tira(b, clips, ev, "est", list(range(ATIVO)), ROT_EV, 420, y + 330, 330, 1.5, ev[0]["_r"], caixas=True, rival=riv)
    y += 416
    # ---- nota
    b.append(C.card(20, y, W - 40, 150))
    b.append(tb(40, y + 38, [
        "Muda (precisa do seu sim): só o desenho — 10 + o nado (8 desenhos que repetem) + 24 no lugar das poses soltas;",
        "a poça que abre, o rastro de giz do mergulho, a coroa e o balão TCHIBUM!, a esteira do nado, a coluna d'água de "
        "papel (da altura da caixa) e os pingos.",
        "Não mudam: tempos (10 · 6 a 40 · 4 · 20, 1 por tick), dano 8, 85°, força 950, recarga 240, os 3 e 5 px por "
        "tick, a caixa da coluna e o rival levantado 80 px."], 19))
    H = y + 170
    b[0] = f'<rect width="{W}" height="{H}" fill="#a9e0e8"/>'
    defs = V.filtros(C.PLAYER) + "".join(clips) + (
        '<clipPath id="sob_agua" clipPathUnits="userSpaceOnUse"><rect x="-300" y="-300" width="600" height="299.2"/>'
        '</clipPath>' f'<style>@font-face{{font-family:"Fredoka";src:url(data:font/woff2;base64,'
        f'{P.FONTE}) format("woff2");}}</style>')
    queue(doc(W, H, "".join(b), defs), saida[:-4] + ".svg", saida, W, H, 1)
    render_all()
    print("ok:", saida)


if __name__ == "__main__":
    V.usa("C")
    confere()
    if "--so-confere" not in sys.argv:
        prancha()
