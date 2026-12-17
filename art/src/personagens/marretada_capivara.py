"""Ação 7 do processo do movimento: a MARRETADA parada, com FINTA (proposta para aprovação, 2026-12-17).

Hoje a Marretada parada tem 2 poses (prepara e bate). Proposta, na família do pesado aprovado (corpo_capivara.py:
PULA E CAI), saindo da guarda:
  acertou  arrasta a marreta para trás, enrola, agacha fundo, PULA com a marreta por cima da cabeça, segura no alto
           tremendo e cai junto com ela: CRÁS!; crava, quica e fica satisfeita; volta à guarda.
  errou    cai no vazio e a marreta CRAVA fundo: puxa, respira, puxa mais, PUXA — sai de uma vez, passa do ponto para
           trás, fica tonta, balança e volta. Presa = a hora de o outro punir.
  finta    ESQUIVA no preparo: a Marretada é cancelada no mesmo tick e sai a esquiva aprovada (salto na marreta). O 1º
           desenho sai da pose em que ela estava: a marreta desce pela frente como se fosse bater e finca (a pancada
           que não veio), com cara de malandra.
Tempos: os de hoje (D6, data/bichos/capivara.json › marretada), fora do ritmo 2× (1 tick do desenho = 1 tick do jogo):
preparo 16 · ativo 4 · segura 6 · volta 8 (acertou) ou 21 (errou: 47 ticks, ≤ 0,8 s).

Uso: python3 art/src/personagens/marretada_capivara.py → art/out/arena/marretada_prancha.png
"""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import capivara as C  # noqa: E402
import combo_capivara as CC  # noqa: E402
import coreografia as CO  # noqa: E402
import corpo_capivara as CB  # noqa: E402
import piloto as P  # noqa: E402
import visual as V  # noqa: E402

ROOT = C.ROOT
K, entre, guarda = CB.K, CB.entre, CB.guarda
NUM = CC.NUM["marretada"]
PREP, ATIVO, SEGURA, VOLTA, VOLTA_ERRO = NUM["prep"], NUM["ativo"], NUM["segura"], NUM["volta"], NUM["volta_erro"]
N_ACERTO = PREP + ATIVO + SEGURA + VOLTA
N_ERRO = PREP + ATIVO + SEGURA + VOLTA_ERRO


# ---------------------------------------------------------------- preparo + acerto (o pesado aprovado, saindo da guarda)
def _alto(tr, face="forca"):
    return K(12, -14 + tr, -2, -3, 1.1, -20, -20, (2, -18, 30), (20, -16, 10), face, 26 - tr, mao=(-6, -17), a=-176,
             tool_back=True, ombro=(-4, -4), pescoco=(-2, -1), helmet_dy=-2, air=-40)


def preparo():
    """Os 16 ticks do preparo."""
    puxa = K(0, -10, -3, 3, 0.95, -8, -12, (-12, 0, 0), (12, 0, 0), "esforco", 14, chao=(160, 0, -0.5),
             ombro=(-2, 0))                                          # arrasta a marreta para trás, raspando o chão
    enrola = K(0, -8, -3, 6, 0.86, -10, -10, (-12, 0, 0), (13, 0, 0), "forca", 18, mao=(-6, -6), a=-170,
               tool_back=True, ombro=(-2, -2))                         # a marreta sobe por trás
    agacha = K(0, -6, -2, 9, 0.8, -12, -8, (-13, 0, 0), (14, 0, 0), "forca", 20, mao=(-6, -12), a=-150,
               tool_back=True, ombro=(-3, -3), pescoco=(-1, 1))
    fundo = K(0, -8, -2, 11, 0.76, -14, -10, (-14, 0, 0), (15, 0, 0), "forca", 24, mao=(-6, -11), a=-146,
              tool_back=True, ombro=(-3, -3), pescoco=(-1, 1))
    fundo2 = K(0, -7, -2, 11, 0.77, -13, -9, (-14, 0, 0), (15, 0, 0), "forca", 22, mao=(-6, -11), a=-148,
               tool_back=True, ombro=(-3, -3), pescoco=(-1, 1))
    sobe = K(6, -10, -2, -4, 1.18, -16, -18, (-4, -14, 40), (16, -12, 30), "esforco", 30, mao=(-4, -18), a=-168,
             tool_back=True, ombro=(-4, -4), pescoco=(-2, -1), helmet_dy=-2, air=-26)
    desce = K(16, -4, 0, -4, 1.08, -10, -8, (8, -14, 20), (26, -12, 5), "esforco", 16, mao=(2, -19), a=-118,
              ombro=(-1, -3), air=-34)                               # desce: a marreta passa por cima da cabeça
    ks = [puxa, entre(puxa, enrola, 0.5), enrola, agacha, fundo, fundo2, sobe, entre(sobe, _alto(0.0), 0.55),
          _alto(0.0), _alto(1.0), _alto(-1.0), _alto(1.0), _alto(-1.0), _alto(0.0, "esforco"), desce,
          entre(desce, bate()[0], 0.4)]
    assert len(ks) == PREP, len(ks)
    return ks


def bate():
    """Os 4 ticks do ativo: cai junto com a marreta, de joelhos abertos — CRÁS!"""
    return [
        K(22, 24, 6, 10, 0.78, 8, 10, (6, 0, 10), (38, 0, 0), "grito", -28, mao=(16, -3), a=14, ombro=(6, 1),
          pescoco=(3, 1), air=-4),
        K(24, 30, 8, 11, 0.74, 14, 20, (6, 0, 14), (40, 0, 0), "grito", -16, chao=(28, 2, 0.7), ombro=(6, 2),
          pescoco=(3, 1), fx=[("poeira", 8, 0, 1.1), ("poeira", 42, 0, 1.1)]),
        K(24, 34, 9, 14, 0.7, 17, 24, (6, 0, 14), (40, 0, 0), "grito", -2, chao=(18, 0, 0.85), ombro=(5, 2)),
        K(24, 30, 8, 10, 0.78, 14, 20, (6, 0, 14), (40, 0, 0), "grito", 6, chao=(18, 6, 0.85), ombro=(5, 2)),
    ]


def acertou():
    segura = [K(24, 28 - 2 * i, 8, 11 - i, 0.76 + 0.02 * i, 13 - i, 20 - i, (6, 0, 14), (40, 0, 0), "meio", 4,
                chao=(18, 0, 0.85), ombro=(4, 2)) for i in range(SEGURA)]
    ks = CB.volta(preparo() + bate() + segura, "marretada")
    assert len(ks) == N_ACERTO, len(ks)
    for p in ks:
        CC.no_chao(p)
    return ks


# ---------------------------------------------------------------- errou: a marreta crava e fica presa
def errou():
    pr, bt = preparo(), bate()
    crava = bt[2]
    g = crava["tool"]
    gx, gy, ga = crava["_r"] + g[0], g[1] + 4.0, 22.0       # pegada no mundo: a marreta afundou 4 px e entortou

    def presa(p):
        p = dict(p)
        p["tool"] = (round(gx - p["_r"], 1), gy, ga)
        p.pop("free", None)
        p.pop("hand_free", None)
        return p

    chaves = [
        (18, K(24, 36, 10, 15, 0.68, 18, 26, (6, 0, 14), (40, 0, 0), "susto", 4, ombro=(5, 2))),       # CRAVA fundo
        (20, K(26, 26, 6, 13, 0.76, 12, 12, (8, 0, 6), (42, 0, 4), "esforco", 10, ombro=(4, 2))),      # tenta levantar
        (22, K(29, 20, 4, 12, 0.8, 0, -8, (10, 0, -6), (44, 0, 12), "forca", 22, ombro=(2, 1))),        # puxa
        (24, K(29, 28, 7, 13, 0.74, 12, 16, (10, 0, 0), (44, 0, 6), "esforco", 8, ombro=(3, 1))),      # respira
        (26, K(30, 18, 3, 13, 0.78, -4, -16, (10, 0, -10), (44, 0, 16), "forca", 26, ombro=(3, 1),
               helmet_dy=-1)),                                                                       # puxa mais
        (28, K(30, 28, 7, 13, 0.74, 12, 14, (10, 0, 0), (44, 0, 6), "esforco", 8, ombro=(3, 1))),      # respira
        (30, K(32, 18, 2, 14, 0.76, -8, -26, (12, 0, -12), (45, 0, 18), "forca", 30, helmet_dy=-2,
               ombro=(2, 0))),                                                                       # PUXA!
        (31, K(32, -26, -10, 2, 1.1, -18, -34, (12, -4, -15), (40, 0, 10), "susto", 34, mao=(6, -10), a=-60,
               helmet_dy=-5)),                                                                       # SAI!
        (33, K(32, -28, -14, 2, 1.06, -14, -36, (10, -4, -15), (36, 0, 8), "susto", 28, mao=(2, -16), a=-100,
               tool_back=True, helmet_dy=-3)),                                                       # passa do ponto
        (36, K(32, -8, -10, 3, 0.95, 0, -6, (14, 0, -10), (40, 0, 0), "tonto", 18, mao=(6, 4), a=84,
               helmet_dy=1, solta=(-8, 8))),                                                         # tonta
        (39, K(32, 6, -8, 2, 0.97, 2, 8, (18, 0, -4), (42, 0, 0), "tonto", 8, mao=(10, 4), a=62, solta=(-4, 10))),
        (42, K(32, 4, -2, 1, 0.98, 0, 4, (22, 0, 0), (44, 0, 0), "esforco", 6, mao=(12, 4), a=40)),
    ]
    ks = pr + bt[:2]
    ant_t, ant = 17, bt[1]
    for t, p in chaves:
        for i in range(ant_t + 1, t):
            ks.append(entre(ant, p, (i - ant_t) / (t - ant_t)))
        ks.append(p)
        ant_t, ant = t, p
    # volta à guarda até o fim do erro (sem patinar: a raiz chega ao meio dos pés)
    fim = ks[-1]
    pw = [fim["_r"] + f[0] for f in fim["feet"]]
    g_fim = guarda((pw[0] + pw[1]) / 2 - 1)
    falta = N_ERRO - len(ks)
    for i in range(1, falta + 1):
        ks.append(entre(fim, g_fim, 1 - (1 - i / falta) ** 2))
    for t in range(len(ks)):
        if PRESA[0] <= t <= PRESA[1]:              # presa: a marreta parada no mundo, afundada no chão
            ks[t] = presa(ks[t])
        else:
            CC.no_chao(ks[t])
    assert len(ks) == N_ERRO, len(ks)
    return ks


PRESA = (18, 30)          # ticks em que a marreta está presa no chão (a hora de punir)
TONTA = (35, 41)          # ticks do erro com estrelinhas rodando na cabeça (jogo: capivara_rig.gd _topo)
BORRA = (15, 16, 17)      # ticks em que a cabeça da marreta deixa o arco chegando (jogo: rastro)


# ---------------------------------------------------------------- finta: a esquiva aprovada, começando da pose do preparo
ESQ = json.load(open(os.path.join(ROOT, "data/arena_teste/capivara_esquiva_rig.json"), encoding="utf-8"))["esquiva"]
FINTA_MISTURA = 1          # desenhos da esquiva que saem misturados com a pose da Marretada
FINTA_U = 0.55             # quanto da esquiva no desenho misturado


def de_rig(k):
    """Uma pose do rig (capivara_esquiva_rig.json) no formato Q do desenho."""
    q = {"lean": k["lean"], "dx": k["dx"], "dy": k["dy"], "sq": k["sq"], "curva": k["bend"], "head": k["head"],
         "tool": tuple(k["tool"]), "tool_sx": k["tsx"], "feet": [tuple(f) for f in k["feet"]], "face": k["face"],
         "ear": k["ear"], "ombro": tuple(k["om"]), "pescoco": tuple(k["pe"]), "helmet_dy": k["hdy"],
         "spin": k.get("spin", 0.0), "spin_c": tuple(k.get("spin_c", (0, -34)))}
    if k.get("flip", 1.0) < 0:
        q["flip"] = -1.0
    for ch in ("tool_back", "swap", "free"):
        if ch in k:
            q[ch] = k[ch]
    if "hand_free" in k:
        q["hand_free"] = tuple(k["hand_free"])
    return q


def mistura_finta(p0, q, u):
    """O desenho da finta: a pose do preparo indo para a da esquiva (u de 0 a 1). A marreta vai pela frente, por
    cima da cabeça (como se fosse bater), e as mãos não largam o cabo."""
    m = CO.lerp(dict(p0, air=p0.get("air", 0)), dict(q, air=0.0), u)
    a0, a1 = p0["tool"][2], q["tool"][2]
    while a1 < a0:
        a1 += 360.0
    while a1 - a0 >= 360.0:
        a1 -= 360.0
    m["tool"] = (m["tool"][0], m["tool"][1], a0 + (a1 - a0) * u)
    m["face"] = "meio"                           # cara de malandra: a pancada que não veio
    m["tool_back"] = False
    m.pop("free", None)
    return alcanca(m)


def alcanca(p, braco=21.5):
    """Leva a pegada da marreta para onde as duas mãos alcançam (a mistura de duas poses pode separar mão e cabo)."""
    g = list(p["tool"])
    for _ in range(12):
        sf = CC.ombro(p, "f")
        d = math.dist(sf, g[:2])
        if d > braco:
            g[0], g[1] = sf[0] + (g[0] - sf[0]) * braco / d, sf[1] + (g[1] - sf[1]) * braco / d
        pb = C.add(g[:2], C.rot((-9, 0), g[2]))
        sb = CC.ombro(p, "b")
        d = math.dist(sb, pb)
        if d > braco:
            k = 1 - braco / d
            g[0] -= (pb[0] - sb[0]) * k
            g[1] -= (pb[1] - sb[1]) * k
    p["tool"] = (round(g[0], 1), round(g[1], 1), g[2])
    return p


def percurso():
    import esquiva_arena as EA
    return EA.percurso(True)


def finta(t_cancela, tipo="frente"):
    """[(pose, x no mundo)]: o tick em que aperta ESQUIVA (a pose do preparo) e os ticks da esquiva depois."""
    pr = preparo()
    p0 = CC.no_chao({k: v for k, v in pr[t_cancela].items() if k != "fx"})
    r0 = p0["_r"]
    pc = percurso()
    out = [(p0, r0)]
    for i, kk in enumerate(ESQ[tipo]):
        q = de_rig(kk)
        x = r0 + (pc[i] if i < len(pc) else pc[-1]) * (1 if tipo != "tras" else -1)
        if i < FINTA_MISTURA:
            q = mistura_finta(p0, q, FINTA_U)
        out.append((q, x))
    return out


# ---------------------------------------------------------------- desenho
def fig(p, x, y, k, op=1.0, col=CC.AZUL):
    s = p.get("spin", 0.0)
    c = p.get("spin_c", (0, -34))
    q = {kk: v for kk, v in p.items() if not kk.startswith("_") and kk not in ("spin", "spin_c", "fx")}
    o = f' opacity="{op:.2f}"' if op < 1 else ""
    g = P.corpo(q, col, x, y, k, 1)
    if abs(s) > 0.01:
        g = f'<g transform="rotate({s:.1f} {x + c[0] * k:.1f} {y + c[1] * k:.1f})">{g}</g>'
    return f'<g filter="url(#adesivo)"{o}>{g}</g>'


def estrelinhas(x, y, k):
    import apanha_capivara as AP
    return AP.estrelinhas(x, y, k)


def poeira(x, y, k, lado=1.0, n=3):
    import apanha_capivara as AP
    return AP.poeira(x, y, k, lado, n)


def racha(p, x, y, k):
    """A marreta cravada: rachaduras e torrões de terra em volta da cabeça dela, no chão."""
    hx = x + CC.ponta(p)[0] * k
    b = ""
    for a, l in ((-160, 16), (-120, 12), (-60, 12), (-20, 16)):
        r = math.radians(a)
        b += (f'<path d="M{hx + 8 * k * math.cos(r):.1f},{y + 2:.1f} l{l * k * math.cos(r):.1f},'
              f'{-l * k * math.sin(r) * 0.35 + 3:.1f}" stroke="#2a1a2e" stroke-width="{2 * k:.1f}" '
              f'stroke-linecap="round" opacity="0.7"/>')
    for dx, r in ((-14, 4.5), (13, 5), (20, 3.5)):
        b += f'<circle cx="{hx + dx * k:.1f}" cy="{y - r * k * 0.6:.1f}" r="{r * k:.1f}" fill="#b89a6e"/>'
    return b


def faixa_tempo(b, x, y, w, partes, total_txt):
    """Barra dos tempos: [(nome, ticks, cor)]."""
    tot = sum(t for _, t, _ in partes)
    cx = x
    for nome, t, cor in partes:  # noqa: B007
        ww = w * t / tot
        b.append(f'<rect x="{cx:.1f}" y="{y}" width="{ww - 3:.1f}" height="26" rx="5" fill="{cor}"/>')
        b.append(C.label(cx + ww / 2, y + 19, f"{nome} {t}", 15, col="#fffaf0", weight=600))
        cx += ww
    b.append(C.label(x + w + 16, y + 19, total_txt, 17, anchor="start", weight=600))


def tira_ks(b, ks, ticks, rotulos, x, y, cel, k, hit=None, ono="", extra=None, presa=None):
    r0 = ks[0]["_r"]
    for j, t in enumerate(ticks):
        cx = x + j * cel
        b.append(f'<rect x="{cx}" y="{y}" width="{cel - 6}" height="10" rx="3" fill="#d9c7a6"/>')
        x0 = cx + 30 * k
        b.append(f'<line x1="{x0:.1f}" y1="{y - 96 * k:.1f}" x2="{x0:.1f}" y2="{y}" stroke="#2a1a2e" '
                 f'stroke-width="1.5" stroke-dasharray="4 4" opacity="0.35"/>')
        p = ks[t]
        fx = x0 + (p["_r"] - r0) * k
        if presa and presa[0] <= t <= presa[1]:
            b.append(f'<rect x="{cx}" y="{y - 150 * k:.0f}" width="{cel - 6}" height="{150 * k + 10:.0f}" rx="8" '
                     f'fill="#f3b9c0" opacity="0.55"/>')
        b.append(fig(p, fx, y, k))
        if presa and presa[0] <= t <= presa[1]:
            b.append(racha(p, fx, y, k))
        if hit is not None and t == hit:
            b.append(CB.efeito(ks, t, fx, y, k, ono, t + len(ono)))
        if extra and t in extra:
            b.append(extra[t](fx, y, k))
        rot = rotulos[j]
        b.append(C.label(cx + (cel - 6) / 2, y + 30, f"{t} · {rot}", 15,
                         col="#d42035" if (rot.isupper() or "!" in rot) else C.INK, weight=600))


def antes():
    rig = json.load(open(os.path.join(ROOT, "data/arena_teste/capivara_rig.json"), encoding="utf-8"))["poses"]
    out = {}
    for nome in ("parado", "pesado_prep", "pesado_golpe"):
        q = dict(rig[nome])
        q["tool"] = tuple(q.get("tool", (16, -36, 20)))
        q["feet"] = [tuple(f) for f in q.get("feet", [(-10, 0, 5), (12, 0, 0)])]
        q["curva"] = q.pop("bend", 0)
        for ch in ("gira", "gira_longe"):
            q.pop(ch, None)
        out[nome] = q
    return out


def prancha(saida=os.path.join(ROOT, "art/out/arena/marretada_prancha.png")):
    from svg import doc, queue, render_all
    W = 2000
    lab, tb = C.label, C.text_block
    b = [""]
    b.append(lab(40, 62, "Capivara · MARRETADA com FINTA (ação 7)", 46, anchor="start"))
    b.append(lab(40, 104, "Hoje a Marretada parada tem 2 poses. Proposta: a mesma família do pesado aprovado (pula e "
                          "cai), saindo da guarda; errar deixa a marreta presa; a finta vira o salto da esquiva.",
                 22, anchor="start", weight=500))
    y = 130
    AZ, LA, VE, CI = "#3b6fb6", "#d98a1c", "#2f7a4f", "#8a7f76"
    # ---- ANTES
    an = antes()
    b.append(C.card(20, y, W - 40, 250))
    b.append(lab(40, y + 42, "ANTES (o que tem hoje)", 26, anchor="start", col=CI))
    b.append(tb(40, y + 80, ["2 poses: prepara", "(marreta atrás) e bate;", "a mola vai de uma", "para a outra"], 18))
    gy = y + 205
    for j, (nome, rot) in enumerate([("parado", "guarda"), ("pesado_prep", "prepara (16 ticks parada)"),
                                     ("pesado_golpe", "bate"), ("parado", "volta")]):
        cx = 300 + j * 300
        b.append(f'<rect x="{cx}" y="{gy}" width="290" height="10" rx="3" fill="#d9c7a6"/>')
        b.append(fig(an[nome], cx + 120, gy, 1.3))
        b.append(lab(cx + 145, gy + 30, rot, 15, weight=600, col=CI))
    y += 266
    # ---- 1 ACERTOU
    A = acertou()
    b.append(C.card(20, y, W - 40, 340))
    b.append(lab(40, y + 42, "1 · MARRETADA (acertou)", 26, anchor="start"))
    b.append(tb(40, y + 80, ["arrasta a marreta para", "trás, enrola, agacha", "fundo, PULA com ela por",
                             "cima da cabeça, treme", "no alto e cai junto:", "CRÁS!; crava, quica e", "volta à guarda"],
                18))
    faixa_tempo(b, 430, y + 22, 1120, [("preparo", PREP, AZ), ("ativo", ATIVO, "#d42035"), ("segura", SEGURA, LA),
                                       ("volta", VOLTA, CI)], f"= {N_ACERTO} ticks ({N_ACERTO / 60:.2f} s)".replace(".", ","))
    tira_ks(b, A, [0, 2, 4, 6, 9, 14, 16, 18, 22, 30],
            ["arrasta", "enrola", "agacha", "PULA", "no alto, treme", "desce", "CAI · CRÁS!", "crava", "satisfeita",
             "volta"], 300, y + 300, 166, 1.2, hit=16, ono="CRÁS!",
            extra={18: lambda x, yy, k: poeira(x - 10 * k, yy, k, -1) + poeira(x + 60 * k, yy, k, 1)})
    y += 356
    # ---- 2 ERROU
    E = errou()
    b.append(C.card(20, y, W - 40, 340))
    b.append(lab(40, y + 42, "2 · ERROU", 26, anchor="start", col="#d42035"))
    b.append(tb(40, y + 80, ["cai no vazio e a", "marreta CRAVA fundo:", "puxa, respira, puxa,", "PUXA — sai de uma vez,",
                             "passa do ponto, fica", "tonta e volta. Presa =", "a hora de punir"], 18))
    faixa_tempo(b, 430, y + 22, 1120, [("preparo", PREP, AZ), ("ativo", ATIVO, "#d42035"), ("segura", SEGURA, LA),
                                       ("volta do erro", VOLTA_ERRO, CI)],
                f"= {N_ERRO} ticks ({N_ERRO / 60:.2f} s ≤ 0,8 s)".replace(".", ","))
    est = lambda x, yy, k: estrelinhas(x + 4 * k, yy - 76 * k, k)     # noqa: E731
    tira_ks(b, E, [16, 18, 22, 24, 26, 30, 31, 33, 36, 39, 46],
            ["CAI no vazio", "CRAVA", "puxa", "respira", "puxa mais", "PUXA!", "SAI!", "passa do ponto", "tonta",
             "balança", "guarda"], 300, y + 300, 150, 1.2, presa=PRESA,
            extra={18: lambda x, yy, k: poeira(x + 40 * k, yy, k, 1), 36: est, 39: est})
    b.append(lab(300 + 150 * 1 + 4, y + 112, "PRESA no chão (ticks 18–30): a hora de o outro punir", 17,
                 anchor="start", col="#d42035", weight=600))
    y += 356
    # ---- 3 FINTA
    b.append(C.card(20, y, W - 40, 620))
    b.append(lab(40, y + 42, "3 · FINTA", 26, anchor="start", col=VE))
    b.append(tb(40, y + 80, ["ESQUIVA no preparo:", "a Marretada é cancelada", "no mesmo tick e sai a",
                             "esquiva aprovada (salto", "na marreta). O 1º", "desenho sai da pose em", "que ela estava: a",
                             "marreta desce pela frente", "como se fosse bater e", "finca — a pancada que",
                             "não veio (cara de", "malandra). Aparece", "\"finta\" e paga metade", "da recarga (já é a regra)"],
                18))
    linhas = [(4, "finta agachada (tick 4 do preparo)"), (10, "finta no alto (tick 10 do preparo)")]
    for li, (tc, tit) in enumerate(linhas):
        gy = y + 290 + li * 290
        b.append(lab(300, gy - 220, tit, 19, anchor="start", weight=600, col=VE))
        seq = finta(tc)
        mostra = [0, 1, 2, 4, 7, 10, 14]
        rots = ["ESQUIVA!", "a marreta desce (finta)", "finca e salta", "por cima", "no alto", "pousa", "pronta"]
        cel = 205
        xr = seq[0][1]
        for j, i in enumerate(mostra):
            p, x = seq[i]
            cx = 300 + j * cel
            b.append(f'<rect x="{cx}" y="{gy}" width="{cel - 6}" height="10" rx="3" fill="#d9c7a6"/>')
            fx = cx + 50 + (x - xr) * 0.55            # o caminho da esquiva encolhido para caber (só na prancha)
            b.append(fig(p, fx, gy, 1.15))
            if j == 0:
                b.append(f'<rect x="{cx + 4}" y="{gy - 200}" width="{cel - 14}" height="26" rx="13" fill="{VE}"/>')
                b.append(lab(cx + (cel - 6) / 2, gy - 181, "aperta ESQUIVA", 15, col="#fffaf0", weight=600))
            rot = rots[j]
            b.append(lab(cx + (cel - 6) / 2, gy + 30, rot + ("" if j == 0 else f" (+{i})"), 15,
                         col=VE if rot.isupper() or "!" in rot else C.INK, weight=600))
    y += 636
    # ---- nota
    b.append(C.card(20, y, W - 40, 150))
    b.append(tb(40, y + 38, [
        "Tempos: os de hoje (D6), fora do ritmo 2×: 1 tick do desenho = 1 tick do jogo (acertou 34 ticks; errou 47, "
        "≤ 0,8 s). A esquiva da finta sai no mesmo tick do botão.",
        "Muda (precisa do seu sim): o desenho da Marretada parada, do erro e da finta; ela anda ~24 px como o pesado "
        "aprovado; as caixas de acerto seguem a marreta nova, nos mesmos ticks.",
        "Não mudam: dano, lançamento, recarga, a regra da finta (cancela e paga metade da recarga), a Emenda."], 19))
    y += 166
    H = int(y)
    b[0] = f'<rect width="{W}" height="{H}" fill="#a9e0e8"/>'
    defs = V.filtros(C.PLAYER) + (f'<style>@font-face{{font-family:"Fredoka";src:url(data:font/woff2;base64,'
                                  f'{P.FONTE}) format("woff2");}}</style>')
    svg_path = saida[:-4] + ".svg"
    queue(doc(W, H, "".join(b), defs), svg_path, saida, W, H, 1)
    render_all()
    os.remove(svg_path)
    print("ok:", saida, W, H)


def confere():
    for nome, ks in (("marretada", acertou()), ("marretada_erro", errou())):
        CC.confere(nome, ks)


if __name__ == "__main__":
    V.usa("C")
    confere()
    prancha()
