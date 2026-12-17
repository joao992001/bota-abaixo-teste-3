"""SUPER (★ leve + pesado, barrinha cheia): o MARRETÃO, prancha de chaves tick a tick (proposta, 2026-12-17).

Coreografia aprovada (especiais_prancha.png): SUPER! planta os pés (o chão mostra a área listrada) → puxa a marreta
por trás e ela começa a INCHAR → arqueada na ponta dos pés, a marreta gigante atrás (NÃO PARA!) → pula com ela →
KABUM!: cai com o corpo todo, o chão racha, as lascas voam → presa, sua → pof: a marreta desincha.

Ritmo 1× (aprovado): um desenho por tick do jogo. Muda só o desenho e os efeitos. Não mudam (data/bichos/capivara.json
› golpes.marretao e regras_golpe.esp): preparo 24 (aguenta golpe: NÃO PARA), ativo 4 (acerta do 2º tick em diante,
na área toda), volta 40, a área (de 20 a 212 px na frente dela, de −110 a 4 de altura), a marreta 2,4× (incha no
preparo e desincha na volta, nas mesmas curvas de hoje), dano 18, 45°, força 1300, só no chão, gasta a barrinha.
O lutador não sai do lugar: o pulinho é só do desenho (air).

Uso: python3 art/src/personagens/marretao_capivara.py → art/out/arena/marretao_prancha.png
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import kit_anim as KT  # noqa: E402  (antes de tudo: troca P.corpo pelo corpo do kit, com a marreta gigante)
import capivara as C  # noqa: E402
import combo_capivara as CC  # noqa: E402
import corpo_capivara as CB  # noqa: E402
import especiais_capivara as ES  # noqa: E402
import marretada_capivara as MC  # noqa: E402
import piloto as P  # noqa: E402
import visual as V  # noqa: E402

ROOT = C.ROOT
entre = CB.entre
M = ES.REGRA["marretao"]
PREP, ATIVO, VOLTA, ALC, ESC = M["prep"], M["ativo"], M["volta"], M["alcance"], M["escala"]
ZX0 = ES.REGRA["mar_zona_x0"]
CX = ES.REGRA["caixa_marretao"]


def gig_prep(t):
    return KT.escala_marreta(t)          # a mesma curva de hoje: 1 até o 3, incha até o 8 (passa do ponto), treme


def gig_volta(u):
    return KT.desincha(u)                # 2,4 até o 10, desincha até o 18


def K(s, *a, chao=None, **kw):
    """CB.K com a marreta s×. No chão a pegada fica na altura da marreta normal: a cabeça gigante entra no chão
    (cravada, como na coreografia aprovada) e sai sozinha quando desincha."""
    if s > 1.01:
        kw["_gig"] = round(s, 3)
    return CB.K(*a, chao=chao, **kw)


def cabeca(p):
    """Meio da cabeça da marreta (gigante ou não) no desenho dela, com o pulinho."""
    g = p["tool"]
    s = p.get("_gig") or 1.0
    d = 27 + 10.4 * s
    a = math.radians(g[2])
    return (g[0] + d * math.cos(a), g[1] + d * math.sin(a) + p.get("air", 0))


T0, F0 = (-17, 0, 0), (17, 0, 0)          # os pés plantados, abertos


# ---------------------------------------------------------------- PREPARO (24): planta, puxa, INCHA, treme, pula
def preparo():
    g = gig_prep
    G0 = CB.guarda(0)
    S0 = lambda t: K(g(t), 0, 8, 2, 7, 0.86, 4, 8, T0, F0, "brilho", 10, chao=(40, 0, 0.8))          # SUPER!
    S0b = lambda t: K(g(t), 0, 10, 2, 9, 0.83, 6, 10, T0, F0, "forca", 4, chao=(40, 0, 0.8))        # concentra
    LEV = lambda t: K(g(t), 0, 0, 0, 3, 0.98, -4, -6, (-16, 0, 0), (15, 0, 0), "forca", -4, mao=(8, -12), a=-50,
                      ombro=(1, -2))
    S1 = lambda t: K(g(t), 0, -10, -3, 1, 1.08, -14, -14, (-16, 0, 0), (15, 0, 0), "forca", -12, mao=(-2, -18),
                     a=-112, tool_back=True, ombro=(-2, -3))
    S2 = lambda t, tr=0.0, face="grito": K(g(t), 0, -18, -4 + tr, -2, 1.14 + 0.012 * tr, -22, -24,
                                           (-17, -3, 12), (13, -3, -10), face, -22 + 3 * tr, mao=(-6, -18),
                                           a=-142 + 2 * tr, tool_back=True, ombro=(-3, -4), pescoco=(-2, -1),
                                           helmet_dy=-2)
    AG = lambda t: K(g(t), 0, 4, 0, 8, 0.88, -6, -8, (-16, 0, 10), (14, 0, -6), "forca", -18, mao=(-4, -16),
                     a=-150, tool_back=True, ombro=(-2, -2))
    ks = [
        entre(G0, S0(0), 0.35),                 # 0 planta: o peso desce, a marreta vai para o chão na frente
        entre(G0, S0(1), 0.75),                 # 1 abre os pés
        S0(2),                                  # 2 SUPER!: a área listrada aparece no chão
        S0b(3),                                 # 3 concentra (fecha a cara)
        entre(S0b(4), LEV(4), 0.5),             # 4 puxa: a marreta sai do chão e já começa a inchar
        LEV(5),                                 # 5 levanta pela frente
        entre(LEV(6), S1(6), 0.5),              # 6 por cima
        S1(7),                                  # 7 atrás da cabeça
    ]
    for t, u in zip(range(8, 13), (0.25, 0.5, 0.72, 0.9, 1.0)):          # 8–12 INCHA: arqueia e sobe na ponta
        ks.append(entre(S1(t), S2(t), u))
    for t in range(13, 20):                                              # 13–19 NÃO PARA!: treme segurando
        tr = 1.0 if t % 2 else -1.0
        ks.append(S2(t, tr, "grito" if (t // 2) % 2 else "esforco"))
    ks.append(entre(S2(20), AG(20), 0.6))                                # 20 agacha (carrega o pulo)
    ks.append(AG(21))                                                    # 21 o fundo
    ks.append(K(g(22), 0, -4, 0, -4, 1.14, -10, -12, (-9, -10, 30), (9, -10, 22), "grito", -30, mao=(2, -20),
                a=-112, tool_back=True, air=-14, ombro=(-1, -4)))        # 22 PULA, a marreta ainda atrás
    ks.append(K(g(23), 0, 2, 0, -3, 1.12, -4, -4, (-10, -12, 30), (10, -12, 22), "grito", -28, mao=(6, -19),
                a=-84, air=-20, ombro=(1, -3)))                          # 23 no alto: a marreta passa por cima
    return ks


# ---------------------------------------------------------------- ATIVO (4): desce e KABUM!
def ativo():
    s = ESC
    return [
        K(s, 0, 10, 0, -3, 1.1, 0, 4, (-10, -12, 30), (10, -12, 22), "grito", -26, mao=(10, -17), a=-58, air=-16,
          ombro=(2, -2)),                                                  # 0 desce: a marreta vem por cima
        K(s, 0, 30, 8, 12, 0.72, 16, 24, (-15, 0, 14), (21, 0, 0), "grito", -2, chao=(24, 0, 0.9), ombro=(5, 2),
          helmet_dy=3),                                                    # 1 KABUM!: cai com o corpo todo
        K(s, 0, 32, 9, 14, 0.69, 17, 26, (-15, 0, 14), (21, 0, 0), "grito", 8, chao=(24, 0, 0.84), ombro=(6, 3),
          helmet_dy=4),                                                    # 2 amassa (passa do ponto)
        K(s, 0, 30, 8, 12, 0.72, 16, 24, (-15, 0, 14), (21, 0, 0), "esforco", 16, chao=(24, 0, 0.9), ombro=(5, 2),
          helmet_dy=3),                                                    # 3 crava
    ]


# ---------------------------------------------------------------- VOLTA (40): presa, sua, pof, ufa, guarda
def volta():
    ks = []
    PRESA = lambda u, puxa: K(gig_volta(u), 0, 26 - 14 * puxa, 6 - 6 * puxa, 10 - 2 * puxa, 0.78 + 0.05 * puxa,
                              14 - 6 * puxa, 22 - 8 * puxa, (-15 - 2 * puxa, 0, 14 + 4 * puxa), (19, 0, 0),
                              "forca" if puxa > 0.5 else "esforco", 22 - 6 * puxa, chao=(24, 0, 0.9 + 0.08 * puxa),
                              ombro=(5 - 4 * puxa, 2 - 2 * puxa), helmet_dy=3 - 2 * puxa)
    for u in range(10):                       # 0–9 presa: dá trancos para trás para soltar a marreta, sua
        puxa = [0.0, 0.5, 1.0, 1.0, 0.4, 0.0, 0.6, 1.0, 1.0, 0.3][u]
        ks.append(PRESA(u, puxa))
    for u in range(10, 14):                   # 10–13 a marreta desincha ainda cravada; ela puxa mais
        ks.append(PRESA(u, 1.0 if u % 2 == 0 else 0.7))
    # 14 pof!: a cabeça solta e ela vai para trás; 15–18 se ajeita
    POF = K(gig_volta(14), 0, -6, -3, 0, 1.05, -8, -12, (-19, -2, 8), (15, 0, 0), "brilho", 24, chao=(36, 8, 0.75),
            ombro=(-2, -2))
    S6 = lambda u, r=0.0: K(gig_volta(u), 0, 10, 2, 4 + r, 0.92 - 0.02 * r, 6, 12, (-12, 0, 4), (14, 0, 0),
                            "satisfeito", 16 + 2 * r, chao=(36, 0, 0.7))
    ks.append(POF)
    for u, q in zip(range(15, 19), (0.3, 0.6, 0.85, 1.0)):
        ks.append(entre(POF, S6(u), q))
    for u in range(19, 29):                   # 19–28 ufa, satisfeita: respira fundo
        ks.append(S6(u, 1.0 if (u // 3) % 2 else 0.0))
    ini = ks[-1]
    fim = CB.guarda(0)
    for i in range(1, VOLTA - len(ks) + 1):   # 29–39 levanta a marreta e volta para a guarda
        q = i / (VOLTA - 28)
        ks.append(entre(ini, fim, 1 - (1 - q) ** 2))
    return ks


def _marreta(ks, fn):
    """O tamanho da marreta de cada tick vem da curva (as poses do meio do caminho não misturam)."""
    for i, p in enumerate(ks):
        s = fn(i)
        p.pop("_gig", None)
        if s > 1.01:
            p["_gig"] = round(s, 3)
    return ks


def poses():
    return (_marreta(preparo(), gig_prep), _marreta(ativo(), lambda i: ESC), _marreta(volta(), gig_volta))


def trilhas():
    """As 3 trilhas do jogo (bicho_capivara.gd › mostra): mar_prep (24), mar_ativo (4), mar_volta (40)."""
    pr, at, vo = poses()
    return {"mar_prep": pr, "mar_ativo": at, "mar_volta": vo}


# o que o jogo faz em cada tick além da pose (capivara_rig.gd › kit): borra = rastro ARCO; fx = poeira
# ["poeira", x, y, quantas, para onde]
MARCAS = {
    "mar_prep": {1: {"fx": [["poeira", -20.0, 0, 2, -1], ["poeira", 20.0, 0, 2, 1]]},
                 22: {"fx": [["poeira", -10.0, 0, 3, -1], ["poeira", 10.0, 0, 3, 1]]}, 23: {"borra": True}},
    "mar_ativo": {0: {"borra": True}, 1: {"borra": True, "fx": [["poeira", 126.0, 0, 3, 1], ["poeira", -26.0, 0, 2, -1]]}},
    "mar_volta": {},
}


def confere():
    pr, at, vo = poses()
    CC.confere("marretao_prep", pr)
    CC.confere("marretao_ativo", at)
    CC.confere("marretao_volta", vo)
    for u in range(1, ATIVO):
        x, y = cabeca(at[u])
        ok = ZX0 <= x <= ZX0 + ALC and CX[0] <= y <= CX[1]
        print(f"  ativo {u}: cabeça da marreta em ({x:.0f}, {y:.0f}) {'na área' if ok else 'FORA DA ÁREA'}")
    g = CB.guarda(0)
    d = max(abs(vo[-1][k] - g[k]) for k in ("lean", "sq", "dx", "dy"))
    print(f"  volta 39 = guarda (diferença {d:.3f})")


# ---------------------------------------------------------------- efeitos (coordenadas dela no chão, k=1)
def fendas(cx, op=0.8):
    """Só as rachaduras de tinta no chão (sem as lascas: elas já caíram)."""
    import random
    rnd = random.Random(11)
    o = ""
    for a, l in ((-170, 46), (-150, 30), (-20, 52), (-35, 34), (-95, 18)):
        r = math.radians(a)
        x1, y1 = cx + l * math.cos(r), 6 - l * 0.12 * abs(math.sin(r))
        mx = (cx + x1) / 2 + rnd.uniform(-4, 4)
        o += (f'<path d="M{cx:.1f},3 L{mx:.1f},{4 + rnd.uniform(-2, 2):.1f} L{x1:.1f},{y1 + 2:.1f}" stroke="{C.INK}" '
              f'stroke-width="2.4" fill="none" stroke-linecap="round" opacity="{op:.2f}"/>')
    return o


def tremor(x, y):
    """Riscos de giz de tremor em volta da marreta gigante."""
    o = ""
    for dx, dy, a in ((-46, -10, 100), (44, -6, 80), (-40, 22, 110), (40, 26, 70)):
        r = math.radians(a)
        o += ES.giz(f"M{x + dx:.1f},{y + dy:.1f} l{6 * math.cos(r):.1f},{6 * math.sin(r):.1f} "
                    f"l{-5 * math.cos(r + 1):.1f},{5:.1f} l{6 * math.cos(r):.1f},{6 * math.sin(r):.1f}", 2.2, 0.9)
    return o


def efeitos(fase, i, p):
    """(atrás, frente) do tick i."""
    atras, frente = "", ""
    hx, hy = cabeca(p)
    if fase == "prep":
        if i >= 2:
            atras += ES.zona(ZX0, ZX0 + ALC)
        if 13 <= i <= 19:
            frente += tremor(hx, hy)
        if i == 23:
            atras += ES.arco_giz(4, -76, 58, -150, -80, 18)
    elif fase == "ativo":
        if i == 0:
            atras += ES.zona(ZX0, ZX0 + ALC) + ES.arco_giz(8, -60, 70, -150, -40, 20)
        if i >= 1:
            atras += ES.racha(hx, seed=11)
        if i == 1:
            atras += ES.arco_giz(18, -44, 74, -150, 8, 22)
            frente += ES.poeira(hx + 40, 1.0, 4) + ES.poeira(-26, -1.0, 2)
    else:
        if i <= 2:
            atras += ES.racha(hx, seed=11)
        elif i <= 30:
            atras += fendas(hx if i < 14 else 66, 0.8 if i < 20 else 0.8 * (30 - i) / 10)
        if 3 <= i <= 12 and i % 4 in (3, 0):
            frente += ES.suor(20, -80)
        if 14 <= i <= 17:
            k = (i - 14) / 3
            frente += f'<g opacity="{1 - 0.7 * k:.2f}" transform="translate({hx:.1f},{hy:.1f}) scale({1 + 0.6 * k:.2f})">' \
                      f'{ES.pof(0, 0)}</g>'
    return atras, frente


# ---------------------------------------------------------------- prancha
ROT_PREP = ["planta", "abre os pés", "SUPER!", "concentra", "puxa", "levanta", "por cima", "atrás", "INCHA", "incha",
            "incha", "arqueia", "na ponta", "NÃO PARA!", "treme", "treme", "treme", "treme", "treme", "treme",
            "agacha", "carrega", "PULA", "no alto"]
ROT_ATIVO = ["desce", "KABUM!", "amassa", "crava"]
ROT_VOLTA = ["presa", "puxa", "puxa", "puxa", "sua", "presa", "puxa", "puxa", "sua", "presa",
             "desincha", "puxa", "desincha", "puxa", "pof!", "solta", "ajeita", "ajeita", "ajeita", "ufa",
             "ufa", "ufa", "respira", "respira", "respira", "ufa", "ufa", "ufa", "satisfeita", "levanta",
             "levanta", "levanta", "levanta", "levanta", "levanta", "levanta", "levanta", "levanta", "levanta",
             "guarda"]


def celula(b, p, fase, i, rot, cx, y, cel, k, pre="", caixas=False, rival=None, balao=False, cid=""):
    b.append(f'<rect x="{cx}" y="{y}" width="{cel - 6}" height="10" rx="3" fill="#d9c7a6"/>')
    fx = cx + (cel - 6) / 2 - 30 * k
    at, fr = efeitos(fase, i, p)
    if cid:                                           # a área listrada não passa da célula
        b.append(f'<clipPath id="{cid}"><rect x="{cx}" y="{y - 400}" width="{cel - 6}" height="420"/></clipPath>')
        b.append(f'<g clip-path="url(#{cid})">{ES.no_local(fx, y, k, at)}</g>')
    else:
        b.append(ES.no_local(fx, y, k, at))
    if caixas and fase == "ativo" and i >= 1:
        b.append(f'<rect x="{fx + ZX0 * k:.1f}" y="{y + CX[0] * k:.1f}" width="{ALC * k:.1f}" '
                 f'height="{(CX[1] - CX[0]) * k:.1f}" fill="#d42035" fill-opacity="0.1" stroke="#d42035" '
                 f'stroke-width="2" stroke-dasharray="6 4"/>')
    if rival:
        b.append(ES.rival(rival[0], fx + rival[1] * k, y, k, op=0.55))
    b.append(ES.fig(p, fx, y, k))
    b.append(ES.no_local(fx, y, k, fr))
    if balao:
        b.append(ES.balao(fx + 118 * k, y - 96 * k, "KABUM!", 34 * k / 0.78, seed=6))
    if fase == "prep" and i == 13:
        b.append(C.label(fx + 4 * k, y - 196 * k, "NÃO PARA!", 15, col="#d42035", weight=700))
    b.append(C.label(cx + (cel - 6) / 2, y + 32, f"{pre}{i} · {rot}", 15,
                     col="#d42035" if (rot.isupper() or "!" in rot) else C.INK, weight=600))


def antes_poses():
    out = []
    for t in (0, 5, 12, 23):
        p = KT.chaves(KT.MAR_PREP, t)
        p["_gig"] = KT.escala_marreta(t)
        out.append((f"preparo {t}", p))
    p = KT.chaves(KT.MAR_ATIVO, 1)
    p["_gig"] = ESC
    out.append(("ativo 1", p))
    for u in (0, 14, 39):
        p = KT.chaves(KT.MAR_VOLTA, u)
        sg = KT.desincha(u)
        p["_gig"] = sg
        if u < 20:
            p["tool"] = (20, -(16.3 * sg + 1), 4 + (46 * (u - 10) / 10 if u >= 10 else 0))
        out.append((f"volta {u}", p))
    return out


def prancha(saida=os.path.join(ROOT, "art/out/arena/marretao_prancha.png")):
    from svg import doc, queue, render_all
    W = 2000
    lab, tb = C.label, C.text_block
    AZ, CI, VM, VD = "#3b6fb6", "#8a7f76", "#d42035", "#5b8f3a"
    pr, at, vo = poses()
    seq = ([("prep", i, pr[i], ROT_PREP[i], "") for i in range(PREP)] +
           [("ativo", i, at[i], ROT_ATIVO[i], "k") for i in range(ATIVO)] +
           [("volta", i, vo[i], ROT_VOLTA[i], "v") for i in range(VOLTA)])
    b = [""]
    b.append(lab(40, 62, "Capivara · MARRETÃO, o SUPER ★ (especial 4 de 4)", 46, anchor="start"))
    b.append(lab(40, 104, "Hoje o Marretão tem 4 poses e o corpo duro. Proposta: corpo inteiro, tick a tick — planta, "
                          "puxa, a marreta INCHA (NÃO PARA!), pula, KABUM!, fica presa, pof e volta.",
                 22, anchor="start", weight=500))
    y = 130
    # ---- ANTES
    b.append(C.card(20, y, W - 40, 300))
    b.append(lab(40, y + 42, "ANTES (o que tem hoje)", 26, anchor="start", col=CI))
    b.append(tb(40, y + 80, ["o desenho do vídeo", "do kit: 4 poses, o", "corpo quase não", "muda; a marreta só",
                             "cresce"], 18))
    gy = y + 240
    for j, (rot, p) in enumerate(antes_poses()):
        cx = 290 + j * 210
        b.append(f'<rect x="{cx}" y="{gy}" width="204" height="10" rx="3" fill="#d9c7a6"/>')
        b.append(ES.fig(p, cx + 80, gy, 0.78, op=0.85))
        b.append(lab(cx + 102, gy + 32, rot, 15, weight=600, col=CI))
    y += 316
    # ---- AGORA
    POR, CEL, k = 10, 170, 0.74
    linhas = (len(seq) + POR - 1) // POR
    alt_lin = 290
    altura_card = 150 + linhas * alt_lin
    b.append(C.card(20, y, W - 40, altura_card))
    b.append(lab(40, y + 42, "AGORA (tick a tick, 1 desenho por tick do jogo; a área listrada vai até 3 blocos, aqui "
                             "cortada na célula)", 26, anchor="start"))
    MC.faixa_tempo(b, 290, y + 64, 1300, [("preparo · NÃO PARA", PREP, AZ), ("KABUM", ATIVO, VM),
                                           ("volta", VOLTA, VD)], f"= {PREP + ATIVO + VOLTA} ticks")
    textos = [["PLANTA E PUXA", "SUPER!: planta os", "pés, a área aparece", "no chão; puxa a", "marreta por cima;",
               "ela começa a inchar"],
              ["INCHA", "arqueada na ponta", "dos pés, a marreta", "gigante atrás;", "treme segurando",
               "(NÃO PARA!)"],
              ["PULA E KABUM!", "agacha, pula com", "ela; no alto a", "marreta passa por", "cima e cai com o",
               "corpo todo: KABUM!"],
              ["PRESA", "a marreta cravada;", "dá trancos para", "trás e sua"],
              ["POF!", "a marreta desincha,", "solta de repente:", "ela vai para trás"],
              ["UFA", "satisfeita, respira", "fundo"],
              ["VOLTA", "levanta a marreta", "e volta para a", "guarda"]]
    yy = y + 340
    n = 0
    for lin in range(linhas):
        if lin < len(textos):
            b.append(tb(40, yy - 220, textos[lin], 18))
        for j, (fase, i, p, rot, pre) in enumerate(seq[lin * POR:(lin + 1) * POR]):
            n += 1
            celula(b, p, fase, i, rot, 280 + j * CEL, yy, CEL, k, pre=pre,
                   balao=(fase == "ativo" and i in (1, 2)), cid=f"cz{n}")
        yy += alt_lin
    y += altura_card + 16
    # ---- ALCANCE
    b.append(C.card(20, y, W - 40, 470))
    b.append(lab(40, y + 42, "ALCANCE (não muda)", 26, anchor="start", col=CI))
    b.append(tb(40, y + 80, ["a caixa de hoje", "(vermelho): a área", "listrada inteira (3", "blocos na frente",
                             "dela), do 2º tick do", "ativo em diante;", "quem está nela é", "lançado a 45°"], 18))
    riv = {0: (dict(ES.RIV_PARADO, flip=-1.0), 150), 1: (dict(ES.RIV_VOA, air=-30, spin=-30, flip=-1.0), 160),
           3: (dict(ES.RIV_VOA, air=-90, spin=-50, flip=-1.0), 196)}
    for j, i in enumerate((0, 1, 3)):
        fase = "ativo"
        celula(b, at[i], fase, i, ROT_ATIVO[i], 330 + j * 540, y + 420, 540, 1.1, pre="k", caixas=True,
               rival=riv[i], balao=(i == 1))
    y += 486
    # ---- nota
    b.append(C.card(20, y, W - 40, 150))
    b.append(tb(40, y + 38, [
        "Muda (precisa do seu sim): só o desenho — 24 + 4 + 40 no lugar das 4 poses; a área listrada de fita de obra, "
        "o tremor de giz, o rastro de arco, a racha, as lascas, a poeira, o balão KABUM!, o suor e o pof de papel.",
        "Não mudam: tempos (24 · 4 · 40; NÃO PARA no preparo), a área (3 blocos na frente dela), o tamanho da marreta "
        "(2,4×) e quando ela incha e desincha, dano 18, 45°, força 1300, só no chão, gasta a barrinha."], 19))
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
