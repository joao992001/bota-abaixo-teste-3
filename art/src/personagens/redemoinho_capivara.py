"""Especial 2 de 4: o REDEMOINHO (► ou sem direção + especial), prancha de chaves tick a tick (proposta, 2026-12-17).

Coreografia aprovada (especiais_prancha.png): torce o quadril com a marreta atrás → vira pião em cima da lâmina
d'água, deslizando (de costas a cada meia volta), com o redemoinho de giz em volta → TUM, TUM (prende e arrasta) →
PLAFT! (lança) → escorrega freando → fica tonta.

Ritmo 1× (aprovado): um desenho por tick do jogo. Muda só o desenho e os efeitos. Não mudam (data/bichos/capivara.json
› golpes.redemoinho / redemoinho_fim e regras_golpe.esp): preparo 6 · gira 24 (uma volta a cada 8 ticks; batidas nos
ticks 0, 8 e 16 do giro) · volta 14, dano 2 + 2 + 4, as duas primeiras prendem (encolhe 10 ticks) e a última lança a
30° com força 760, recarga 150, os 10 px por tick girando, a freada em 8 ticks, a caixa (4…72 × −74…0) e o preso
arrastado 80 px na frente.

Uso: python3 art/src/personagens/redemoinho_capivara.py → art/out/arena/redemoinho_prancha.png
     (--so-confere: só confere as mãos e a marreta dentro da caixa nas batidas)
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import kit_anim as KT  # noqa: E402  (antes de tudo: troca P.corpo pelo corpo do kit)
import capivara as C  # noqa: E402
import combo_capivara as CC  # noqa: E402
import corpo_capivara as CB  # noqa: E402
import especiais_capivara as ES  # noqa: E402
import marretada_capivara as MC  # noqa: E402
import piloto as P  # noqa: E402
import visual as V  # noqa: E402

ROOT = C.ROOT
K, entre = CB.K, CB.entre
R = ES.REGRA["redemoinho"]
PREP, ATIVO, VOLTA = R["prep"], R["ativo"], R["volta"]
VEL, BATIDAS = R["vel"], [int(b) for b in R["batidas"]]
FREIA = ES.REGRA["red_freia"]
CAIXA = ES.REGRA["caixa_redemoinho"]
ARRASTA = ES.REGRA["red_arrasta"]
GIRO_C = (4, -40, 58, 16)            # o redemoinho de giz: centro (x, y), raios (x, y) — em volta da cintura


def r_gira(u):
    """A raiz no tick u do giro (o jogo anda 10 px antes de mostrar a pose)."""
    return VEL * (u + 1)


def r_volta(u):
    return VEL * ATIVO + sum(VEL * max(0.0, 1 - i / FREIA) for i in range(u + 1))


def KL(r, flip, lean, dx, dy, sq, curva, hang, pt, pf, *a, **kw):
    """K com os pés em coordenadas LOCAIS (do jeito que ela está virada): no giro ela vira de costas (flip −1)."""
    def w(p):
        return (r + p[0] * flip,) + tuple(p[1:])
    return K(r, lean, dx, dy, sq, curva, hang, w(pt), w(pf), *a, flip=flip, **kw)


# ---------------------------------------------------------------- PREPARO (6): torce
def preparo():
    T, F = (-12, 0, 0), (14, 0, 0)
    return [
        # 0 pisa e a marreta desce para o lado (começa a torcer)
        K(0, 10, 1, 3, 0.94, 2, 8, T, F, "forca", 10, mao=(4, 6), a=150, tool_back=True),
        # 1 torce: o peito vira para trás, a marreta vai para trás na cintura
        K(0, -4, -1, 5, 0.9, -8, -6, (-13, 0, 0), (15, 0, 0), "forca", 18, mao=(-6, 4), a=180, tool_back=True,
          tool_sx=0.9, ombro=(-3, 0)),
        # 2 torce mais e agacha: a lâmina d'água nasce debaixo dos pés
        K(0, -12, -2, 7, 0.86, -14, -10, (-14, 0, -4), (16, 0, 0), "forca", 24, mao=(-12, 3), a=196, tool_back=True,
          tool_sx=0.85, ombro=(-5, 0), pescoco=(-2, 0)),
        # 3 enrolada como uma mola (segura)
        K(0, -15, -2, 8, 0.84, -16, -12, (-14, 0, -4), (16, 0, 0), "forca", 28, mao=(-14, 3), a=202, tool_back=True,
          tool_sx=0.85, ombro=(-6, 0), pescoco=(-2, 0)),
        # 4 o QUADRIL vira primeiro: a perna de trás sai do chão, o peito e a marreta ainda atrás
        K(0, -4, 2, 6, 0.88, -10, -4, (-12, -4, 16), (16, 0, 0), "esforco", 20, mao=(-8, 4), a=194, tool_back=True,
          tool_sx=0.7, ombro=(-3, 0)),
        # 5 SOLTA: o peito desenrola, a marreta passa por trás do corpo (curta, para longe da câmera)
        K(0, 8, 3, 3, 0.94, 2, 4, (-10, -6, 24), (14, 0, 0), "grito", -16, mao=(8, -2), a=-6, tool_back=True,
          tool_sx=0.35, ombro=(2, -1)),
    ]


# ---------------------------------------------------------------- GIRA (24): pião num pé só, deslizando
def gira(u):
    """O tick u do giro. A marreta dá uma volta a cada 8 ticks (fi = 45° por tick): 0 = na frente (batida), 90 = para
    a câmera, 180 = atrás (ela de costas), 270 = para longe. A perna solta vai sempre para o lado contrário da
    marreta; as orelhas voam para fora; ela se inclina contra a marreta."""
    v, volta = u % 8, u // 8
    fi = math.radians(45 * v)
    c, s = math.cos(fi), math.sin(fi)
    flip = 1.0 if v in (0, 1, 2, 7) else -1.0
    tsx = max(0.3, abs(c))
    atras = s < -0.05                                     # metade de longe: a marreta passa atrás do corpo
    larga = abs(c)                                        # 1 = marreta esticada de lado, 0 = de frente/de costas
    r = r_gira(u)
    # o corpo: um pouco agachada; quando a marreta estica de lado, ela se inclina contra ela e baixa o quadril
    lean = 4 + 4 * larga + [0, 2, 4][volta]
    dy = 2 + 2 * larga
    sq = 1.04 - 0.12 * larga                              # de lado fica larga; virando para a câmera, estreita
    pt = (-4 - 12 * larga, -6 - 6 * (1 - larga), 18 + 10 * (1 - larga))     # a perna solta (de trás, no ar)
    pf = (8, 0, 0)                                                          # o pé que gira, embaixo dela
    mao = (4 + 8 * larga, -2 - 2 * (1 - larga))
    face = "grito" if v in (0, 1) else "esforco"
    ear = -24 + 5 * s - 4 * volta
    hang = -2 + 4 * s
    a = -4 + 4 * s
    kw = {}
    if volta == 2 and v >= 3:                             # a última volta perde força: tonteia
        lean += 4 * math.sin(fi * 2)
        a = 8 + 4 * (v - 3)                               # a marreta vai baixando
        mao = (mao[0] - 2, mao[1] + 3)
        face = "tonto" if v >= 5 else "susto"
        ear += 6
    p = KL(r, flip, lean, 2, dy, sq, 2, hang, pt, pf, face, ear, mao=mao, a=a, tool_sx=tsx, tool_back=atras, **kw)
    return p


def batida(u, p):
    """Os ticks das batidas e o seguinte (o tranco): TUM, TUM esticada na frente; PLAFT! sobe e solta uma mão."""
    r = p["_r"]
    if u in (0, 8):
        return KL(r, 1.0, 12, 4, 4, 0.92, 6, 6, (-18, -6, 20), (10, 0, 0), "grito", -26 - 4 * (u // 8),
                  mao=(10, -2), a=-4, ombro=(5, 0), pescoco=(2, 0))
    if u in (1, 9):                                       # o tranco do impacto: o corpo passa um pouco do ponto
        return KL(r, 1.0, 16, 5, 5, 0.9, 8, 10, (-18, -8, 24), (10, 0, 0), "grito", -20 - 4 * (u // 8),
                  mao=(10, 0), a=8, tool_sx=0.8, ombro=(5, 0), pescoco=(2, 0))
    if u == 16:                                           # PLAFT!: a marreta sobe varrendo, uma mão solta
        return KL(r, 1.0, 16, 5, 3, 0.94, 8, 4, (-22, -12, 34), (10, 0, 0), "grito", -30,
                  mao=(10, -6), a=-28, solta=(-14, 2), ombro=(6, -1), pescoco=(3, 0))
    if u == 17:
        return KL(r, 1.0, 20, 6, 4, 0.92, 10, 8, (-22, -14, 40), (10, 0, 0), "grito", -22,
                  mao=(10, -10), a=-48, tool_sx=0.8, solta=(-14, -2), ombro=(6, -2), pescoco=(3, 0))
    return p


def giro():
    return [batida(u, gira(u)) for u in range(ATIVO)]


# ---------------------------------------------------------------- VOLTA (14): escorrega freando e fica tonta
def volta():
    ks = []
    for u in range(VOLTA):
        r = r_volta(u)
        if u == 0:      # para de girar de uma vez: freia arqueada para trás, o pé da frente na frente (calcanhar)
            ks.append(K(r, -14, -3, 5, 0.9, -10, -12, (r - 8, 0, 0), (r + 22, 0, -16), "susto", 28, mao=(14, 4),
                        a=34))
        elif u == 1:
            ks.append(K(r, -17, -3, 6, 0.88, -12, -15, (r - 8, 0, 0), (r + 23, 0, -18), "susto", 30, mao=(14, 5),
                        a=38))
        elif u == 2:
            ks.append(K(r, -13, -2, 5, 0.9, -9, -11, (r - 8, 0, 0), (r + 21, 0, -14), "susto", 26, mao=(14, 5),
                        a=36))
        elif u <= 9:    # ainda escorregando, tonta: o corpo balança (frente, trás), a cabeça atrasa
            k = u - 3
            bal = [-4, 10, -6, 8, -3, 6, -2][k]
            ks.append(K(r, bal, 0, 3, 0.95, bal * 0.4, -bal * 0.6, (r - 9, 0, 0), (r + 16 - k, 0, max(0, -6 + k)),
                        "tonto", 14 - k, mao=(14, 6), a=30 - k, pescoco=(0, 1)))
        else:           # 10–13: se acerta e volta para a guarda
            g = dict(CB.guarda(r), tool=(16, -36, 20))
            ini = ks[9]
            ks.append(entre(ini, g, 1 - (1 - (u - 9) / 4) ** 2))
    return ks


def poses():
    return preparo(), giro(), volta()


def trilhas():
    """As 3 trilhas do jogo (bicho_capivara.gd › mostra), nos nomes de hoje: red_prep, red_gira (24, um por tick do
    giro — hoje são 8 que repetem; o jogo passa a mostrar o tick u), red_volta."""
    pr, gi, vo = poses()
    return {"red_prep": pr, "red_gira": gi, "red_volta": vo}


# o que o jogo faz em cada tick além da pose (capivara_rig.gd › kit): borra = o arco de giz da marreta; fx = poeira
MARCAS = {
    "red_prep": {0: {"fx": [["poeira", 14.0, 0, 1, 1]]}},
    "red_gira": {},
    "red_volta": {},
}


# ---------------------------------------------------------------- conferências
def ponta(p):
    x, y = CC.ponta(p)
    return (x * p.get("flip", 1.0), y)


def confere():
    pr, gi, vo = poses()
    CC.confere("redemoinho_prep", pr)
    CC.confere("redemoinho_gira", gi)
    CC.confere("redemoinho_volta", vo)
    for u in BATIDAS:
        hx, hy = ponta(gi[u])
        ok = CAIXA[0] <= hx <= CAIXA[2] and CAIXA[1] <= hy <= CAIXA[3]
        print(f"  batida {u}: cabeça da marreta ({hx:.0f}, {hy:.0f}) caixa {CAIXA} {'ok' if ok else 'FORA'}")


# ---------------------------------------------------------------- efeitos (coordenadas do bicho, raiz = 0, chão = 0)
def fi_marreta(u):
    return 45.0 * (u % 8)


def giro_giz(fi_cab, frente, volta_=0.8, op=1.0):
    """O redemoinho de giz (rastro ARCO no giro): uma faixa oval em volta da cintura que vai da cauda (fina, apagada)
    até a cabeça da marreta (grossa). frente = só a metade da câmera (desenhada na frente do corpo) ou a de trás."""
    cx, cy, rx, ry = GIRO_C
    o = ""
    n = 28
    for j in range(n):
        u0, u1 = j / n, (j + 1) / n
        th0 = math.radians(fi_cab - 360 * volta_ * (1 - u0))
        th1 = math.radians(fi_cab - 360 * volta_ * (1 - u1))
        s = math.sin((th0 + th1) / 2)
        if (s > 0) != frente:
            continue
        x0, y0 = cx + rx * math.cos(th0), cy + ry * math.sin(th0)
        x1, y1 = cx + rx * math.cos(th1), cy + ry * math.sin(th1)
        q = u1
        o += (f'<path d="M{x0:.1f},{y0 + 2.5:.1f} L{x1:.1f},{y1 + 2.5:.1f}" stroke="{C.INK}" '
              f'stroke-width="{1.5 + 8 * q:.1f}" stroke-linecap="round" opacity="{0.12 * q * op:.2f}"/>'
              f'<path d="M{x0:.1f},{y0:.1f} L{x1:.1f},{y1:.1f}" stroke="{V.CREME}" stroke-width="{1.5 + 8 * q:.1f}" '
              f'stroke-linecap="round" opacity="{(0.15 + 0.8 * q * q) * op:.2f}"/>')
    return o


LAM_X0 = -20.0                       # a lâmina começa 20 px atrás de onde ela estava (bicho_capivara.gd)


def lamina_papel(x0, x1, some=1.0, lim=-74.0):
    x0 = max(x0, lim)                                     # na prancha, só o pedaço dentro do quadro
    if some <= 0 or x1 - x0 < 8:
        return ""
    o = ES.papel(f'<path d="M{x0},1 Q{(x0 + x1) / 2},{-6} {x1},1 Q{(x0 + x1) / 2},4 {x0},1 Z" fill="{ES.AGUA}" '
                 f'opacity="{some:.2f}"/>')
    x = x0 + 12
    while x < x1 - 22:
        o += ES.giz(f"M{x},-1 L{x + 12},-1.5", 2.0, 0.85 * some)
        x += 34
    return o


def efeitos(fase, i, p):
    """(atrás, frente) do tick i da fase, em coordenadas do bicho."""
    atras, frente = "", ""
    r = p["_r"]
    if fase == "prep":
        if i >= 2:
            atras += lamina_papel(LAM_X0 - r, 20 - r)
        if i == 2:
            frente += ES.gotas(0, -4, 8, 14, 34, -170, -10, 12, 2.0, 3.4)
        if i == 0:
            frente += ES.poeira(14, 1, 1)
    elif fase == "gira":
        atras += lamina_papel(LAM_X0 - r, 20)
        fc = fi_marreta(i)
        if i == 16 or i == 17:
            fc = fi_marreta(i)
        op = 1.0 if i < 20 else 1.0 - 0.15 * (i - 19)
        atras += giro_giz(fc, False, 0.8, op)
        frente += giro_giz(fc, True, 0.8, op)
        if i % 4 == 2:                                    # pingos que saem dos pés deslizando
            frente += ES.gotas(-14, -2, 4, 10, 22, -175, -120, 70 + i, 1.8, 2.8)
    elif fase == "volta":
        some = 1.0 if i < 8 else max(0.0, 1 - (i - 7) / 6)
        atras += lamina_papel(LAM_X0 - r, 20, some)
        if i == 0:
            frente += ES.gotas(30, -4, 10, 14, 40, -100, -10, 81, 2.2, 3.8)
        if i == 1:
            frente += ES.gotas(30, -8, 6, 24, 52, -90, -20, 82, 1.8, 3.0)
        if 3 <= i <= 12:
            frente += ES.tontura(6, -100 + (2 if i % 2 else 0))
    return atras, frente


# ---------------------------------------------------------------- prancha
ROT_PREP = ["pisa", "torce", "TORCE", "enrolada", "o quadril vira", "SOLTA"]
ROT_GIRA = ["TUM!", "tranco", "para a câmera", "vira", "de costas", "vira", "por trás", "volta",
            "TUM!", "tranco", "para a câmera", "vira", "de costas", "vira", "por trás", "volta",
            "PLAFT!", "solta", "para a câmera", "perde força", "de costas", "bambeia", "por trás", "volta"]
ROT_VOLTA = ["FREIA", "escorrega", "escorrega", "tonta", "tonta", "tonta", "tonta", "tonta", "tonta", "tonta",
             "se acerta", "guarda", "guarda", "guarda"]


def tira(b, ks, fase, idx, rotulos, x, y, cel, k, r_ref, caixas=False, rival=None, balao=None, pre=""):
    for j, i in enumerate(idx):
        cx = x + j * cel
        b.append(f'<rect x="{cx}" y="{y}" width="{cel - 6}" height="10" rx="3" fill="#d9c7a6"/>')
        p = ks[i]
        x0 = cx + (cel - 6) / 2 - 10 * k
        fx = x0                                            # cada quadro centrado nela (a lâmina mostra o caminho)
        at, fr = efeitos(fase, i, p)
        b.append(ES.no_local(fx, y, k, at))
        if rival and i in rival:
            b.append(ES.rival(rival[i][0], fx + rival[i][1] * k, y, k, op=0.55))
        if caixas:
            q = CAIXA
            b.append(f'<rect x="{fx + q[0] * k:.1f}" y="{y + q[1] * k:.1f}" width="{(q[2] - q[0]) * k:.1f}" '
                     f'height="{(q[3] - q[1]) * k:.1f}" fill="#d42035" fill-opacity="0.12" stroke="#d42035" '
                     f'stroke-width="2" stroke-dasharray="6 4"/>')
        b.append(ES.fig(p, fx, y, k))
        b.append(ES.no_local(fx, y, k, fr))
        if balao and i in balao:
            b.append(ES.balao(fx + balao[i][1] * k, y + balao[i][2] * k, balao[i][0], 26, seed=3 + i))
        rot = rotulos[i] if i < len(rotulos) else ""
        b.append(C.label(cx + (cel - 6) / 2, y + 32, f"{pre}{i} · {rot}", 15,
                         col="#d42035" if (rot.isupper() or "!" in rot) else C.INK, weight=600))


def antes_poses():
    """O que o jogo mostra hoje (kit_anim.py): red_prep, red_gira (8 que repetem) e red_volta."""
    return [("preparo 0", KT.chaves(KT.RED_PREP, 0)), ("preparo 5", KT.chaves(KT.RED_PREP, 5)),
            ("gira 0", KT.pose_gira(0)), ("gira 2", KT.pose_gira(2)), ("gira 4", KT.pose_gira(4)),
            ("gira 6", KT.pose_gira(6)), ("volta 0", KT.chaves(KT.RED_VOLTA, 0)),
            ("volta 5", KT.chaves(KT.RED_VOLTA, 5)), ("volta 13", KT.chaves(KT.RED_VOLTA, 13))]


def antes_giro(cx, y):
    """Os 3 anéis tracejados azuis do jogo de hoje (efeitos.gd › giro)."""
    o = ""
    for dy, rx, w in ((-10, 38, 4.0), (-34, 42, 3.4), (-58, 36, 2.8)):
        o += (f'<ellipse cx="{cx}" cy="{y + dy}" rx="{rx}" ry="{rx * 0.22:.1f}" fill="none" stroke="#5aa9d6" '
              f'stroke-width="{w}" stroke-dasharray="14 10" opacity="0.9"/>')
    return o


def prancha(saida=os.path.join(ROOT, "art/out/arena/redemoinho_prancha.png")):
    from svg import doc, queue, render_all
    W = 2000
    lab, tb = C.label, C.text_block
    AZ, CI, VM, GI = "#3b6fb6", "#8a7f76", "#d42035", "#2f9fb3"
    pr, gi, vo = poses()
    b = [""]
    b.append(lab(40, 62, "Capivara · REDEMOINHO, especial ► (especial 2 de 4)", 46, anchor="start"))
    b.append(lab(40, 104, "Hoje o Redemoinho repete 8 poses iguais e anéis azuis. Proposta: corpo inteiro, tick a tick "
                          "— torce, vira pião deslizando, TUM, TUM, PLAFT!, freia e fica tonta.",
                 22, anchor="start", weight=500))
    y = 130
    # ---- ANTES
    b.append(C.card(20, y, W - 40, 270))
    b.append(lab(40, y + 42, "ANTES (o que tem hoje)", 26, anchor="start", col=CI))
    b.append(tb(40, y + 80, ["o desenho do vídeo", "do kit: o mesmo", "giro de 8 poses 3", "vezes, o corpo duro,",
                             "anéis azuis e lâmina", "lisa"], 18))
    gy = y + 210
    for j, (rot, p) in enumerate(antes_poses()):
        cx = 300 + j * 186
        b.append(f'<rect x="{cx}" y="{gy}" width="180" height="10" rx="3" fill="#d9c7a6"/>')
        if "gira" in rot:
            b.append(antes_giro(cx + 88, gy))
        b.append(ES.fig(p, cx + 84, gy, 1.0, op=0.85))
        b.append(lab(cx + 90, gy + 32, rot, 15, weight=600, col=CI))
    y += 286
    # ---- AGORA
    altura = 1290
    b.append(C.card(20, y, W - 40, altura))
    b.append(lab(40, y + 42, "AGORA (tick a tick, 1 desenho por tick do jogo)", 26, anchor="start"))
    MC.faixa_tempo(b, 300, y + 64, 1180, [("preparo", PREP, AZ), ("gira (3 voltas)", ATIVO, VM),
                                           ("escorrega", VOLTA, CI)], f"= {PREP + ATIVO + VOLTA} ticks")
    k = 1.12
    tum = {0: ("TUM!", 88, -78), 8: ("TUM!", 88, -78), 16: ("PLAFT!", 84, -96)}
    # linha 1: preparo + giro 0–3
    yy = y + 320
    b.append(tb(40, yy - 200, ["PREPARO (6)", "pisa e TORCE: o", "peito vira para trás,", "a marreta atrás na",
                               "cintura; a lâmina", "d'água nasce; o", "QUADRIL vira antes", "do peito; SOLTA"], 18))
    tira(b, pr, "prep", list(range(PREP)), ROT_PREP, 280, yy, 168, k, 0)
    tira(b, gi, "gira", list(range(4)), ROT_GIRA, 280 + PREP * 168, yy, 168, k, 0, balao=tum, pre="g")
    # linha 2: giro 4–13
    yy += 290
    b.append(tb(40, yy - 200, ["GIRA (24)", "pião num pé só,", "deslizando 10 px por", "tick; uma volta a", "cada 8 ticks; de",
                               "costas na meia volta;", "o redemoinho de giz", "em volta; TUM no 0", "e no 8"], 18))
    tira(b, gi, "gira", list(range(4, 14)), ROT_GIRA, 280, yy, 168, k, gi[4]["_r"], balao=tum, pre="g")
    # linha 3: giro 14–23
    yy += 290
    b.append(tb(40, yy - 200, ["GIRA (cont.)", "PLAFT! no 16: a", "marreta sobe varren-", "do e solta uma mão;",
                               "a última volta perde", "força, a marreta", "baixa e ela começa", "a tontear"], 18))
    tira(b, gi, "gira", list(range(14, ATIVO)), ROT_GIRA, 280, yy, 168, k, gi[14]["_r"], balao=tum, pre="g")
    # linha 4: volta
    yy += 290
    b.append(tb(40, yy - 200, ["ESCORREGA (14)", "para de girar de", "uma vez e FREIA", "arqueada, o pé na", "frente; escorrega",
                               "(freia em 8 ticks);", "tonta, balança e", "volta à guarda"], 18))
    tira(b, vo, "volta", list(range(VOLTA)), ROT_VOLTA, 280, yy, 120, 0.95, vo[0]["_r"], pre="v")
    y += altura + 16
    # ---- ALCANCE
    b.append(C.card(20, y, W - 40, 400))
    b.append(lab(40, y + 42, "ALCANCE (não muda)", 26, anchor="start", col=CI))
    b.append(tb(40, y + 80, ["a caixa de hoje", "(vermelho), só nas", "batidas (0, 8 e 16):", "a cabeça da marreta",
                             "fica dentro dela;", "TUM prende e arrasta", "80 px na frente;", "PLAFT! lança a 30°"], 18))
    riv = {0: (dict(ES.RIV_ENCOLHE, flip=-1.0), ARRASTA), 8: (dict(ES.RIV_ENCOLHE, flip=-1.0), ARRASTA),
           16: (dict(ES.RIV_VOA, air=-30, spin=-20, flip=-1.0), ARRASTA + 16)}
    xs = 420
    for j, u in enumerate(BATIDAS):
        tira(b, gi, "gira", [u], ROT_GIRA, xs + j * 460, y + 330, 460, 1.5, gi[u]["_r"], caixas=True, rival=riv,
             balao=tum, pre="g")
    y += 416
    # ---- nota
    b.append(C.card(20, y, W - 40, 150))
    b.append(tb(40, y + 38, [
        "Muda (precisa do seu sim): só o desenho — 6 + 24 (um por tick, no lugar das 8 poses que repetiam) + 14; a "
        "lâmina d'água de papel, o redemoinho de giz (a metade de trás atrás dela),",
        "os pingos dos pés, os balões TUM!/PLAFT! e a tontura de giz. Não mudam: tempos (6 · 24 · 14), batidas 0, 8 e "
        "16, dano 2 + 2 + 4, prende 10 ticks, 30°, força 760, recarga 150,",
        "os 10 px por tick, a freada em 8 ticks, a caixa e o preso arrastado 80 px."], 19))
    H = y + 170
    b[0] = f'<rect width="{W}" height="{H}" fill="#a9e0e8"/>'
    defs = V.filtros(C.PLAYER) + (f'<style>@font-face{{font-family:"Fredoka";src:url(data:font/woff2;base64,'
                                  f'{P.FONTE}) format("woff2");}}</style>')
    queue(doc(W, H, "".join(b), defs), saida[:-4] + ".svg", saida, W, H, 1)
    render_all()
    print("ok:", saida)


if __name__ == "__main__":
    V.usa("C")
    confere()
    if "--so-confere" not in sys.argv:
        prancha()
