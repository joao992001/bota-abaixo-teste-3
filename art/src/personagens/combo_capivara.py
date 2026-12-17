"""Coreografia encadeada dos golpes da capivara (pedido do usuário, 2026-12-17).

Cada golpe começa onde o anterior terminou, e a marreta faz um caminho contínuo:
  leve 1  de cima para baixo: sobe pela frente, passa por cima e desce; termina com a marreta embaixo, na frente.
  leve 2  de baixo, puxa para o lado (por baixo, para trás) e varre de lado na altura do peito; termina no alto, à frente.
  leve 3  vira o braço: a marreta sobe por cima da cabeça, o corpo dá um pulinho e desce batendo forte; crava no chão
          e quica.
  pesado  sai de onde a marreta parou: parado = a preparação inteira (Marretada); depois do leve 1 sobe pela frente;
          depois do leve 2 (já no alto) só puxa para trás e bate; depois do leve 3 arranca do chão por baixo e dá a
          volta por trás. Todos acabam no mesmo golpe de cima para baixo que crava no chão.
Os tempos de cada golpe são os de data/bichos/capivara.json (não mudam). Uma pose por tick (dicionário de
capivara.py: draw). O efeito do golpe é uma lua crescente no caminho da cabeça da marreta (miolo creme, borda na cor
do jogador, o rabo some primeiro) + o balão com a palavra do golpe no contato.

Uso: python3 art/src/personagens/combo_capivara.py   → art/out/arena/combo_prancha.png (prancha para aprovação)
"""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import anima as A  # noqa: E402
import capivara as C  # noqa: E402
import coreografia as CO  # noqa: E402
import especial as E  # noqa: E402
import piloto as P  # noqa: E402
import visual as V  # noqa: E402

ROOT = C.ROOT
NUM = json.load(open(os.path.join(ROOT, "data/bichos/capivara.json"), encoding="utf-8"))["golpes"]
GUARDA = {"lean": 8, "dx": 0, "dy": 0, "sq": 1.0, "curva": 0, "head": -1.3, "tool": (16, -36, 20),
          "feet": [(-10, 0, 5), (12, 0, 0)], "face": "normal", "ear": 0}
CABO = 37.0                   # da pegada ao meio da cabeça da marreta
CAB_MEIA = 11.0               # meia espessura da cabeça (ao longo do cabo)
ONO = {"leve1": "PÁ!", "leve2": "TUM!", "leve3": "PLAFT!", "pesado": "CRÁS!"}


# ---------------------------------------------------------------- montagem de uma pose
def ombro(p, lado="f"):
    """Ombro no desenho (capivara.py: draw), com o avanço do ombro (om) e a dobra do tronco."""
    sq = p.get("sq", 1.0)
    sx, sy = 1 / math.sqrt(sq), math.sqrt(sq)
    hip = (p.get("dx", 0), -C.RIG["hip_h"] + p.get("dy", 0))
    B = C.curva_fn(p.get("curva", 0)) or (lambda q: q)
    om = p.get("ombro") or (0, 0)
    ko = 1.0 if lado == "f" else 0.6
    q = B(C.add(C.RIG["sh_" + lado], (om[0] * ko, om[1] * ko)))
    return C.add(C.rot((q[0] * sx, q[1] * sy), p["lean"]), hip)


def Q(lean, dx, dy, sq, curva, hang, feet, face="esforco", ear=0.0, mao=(14, 6), a=20.0, solta=None, **kw):
    """Pose pelo ângulo final da cabeça (hang). A marreta vai na mão da frente: pegada = ombro + mao, no ângulo a
    (0 = para a frente, 90 = para baixo, −90 = para cima, 180 = para trás). solta = mão de trás solta (ombro de
    trás + solta); sem solta, as duas mãos seguram o cabo."""
    p = {"lean": lean, "dx": dx, "dy": dy, "sq": sq, "curva": curva, "head": hang - lean - curva, "feet": feet,
         "face": face, "ear": ear}
    p.update(kw)
    s = ombro(p, "f")
    p["tool"] = (round(s[0] + mao[0], 1), round(s[1] + mao[1], 1), a)
    if solta is not None:
        sb = ombro(p, "b")
        p["free"] = "b"
        p["hand_free"] = (round(sb[0] + solta[0], 1), round(sb[1] + solta[1], 1))
    return p


def altura_chao(a, lift=0.0):
    """y da pegada para a cabeça da marreta encostar no chão (lift = quanto acima do chão) no ângulo a."""
    r = math.radians(a)
    return -((CABO + CAB_MEIA) * abs(math.sin(r)) + 16.5 * abs(math.cos(r))) + 1 - lift


def Qc(lean, dx, dy, sq, curva, hang, feet, face="esforco", ear=0.0, a=25.0, lift=0.0, frente=0.85, solta=None, **kw):
    """Pose com a cabeça da marreta no chão (ou lift px acima): a pegada fica na altura certa para o ângulo a e a
    mão da frente estica para a frente (frente = fração do alcance do braço; negativo = para trás)."""
    p = Q(lean, dx, dy, sq, curva, hang, feet, face, ear, mao=(0, 0), a=a, solta=solta, **kw)
    s = ombro(p, "f")
    gy = altura_chao(a, lift)
    alc = C.RIG["arm"][0] + C.RIG["arm"][1] - 1.5
    gx = s[0] + frente * math.sqrt(max(0.0, alc * alc - (gy - s[1]) ** 2))
    p["tool"] = (round(gx, 1), round(gy, 1), a)
    return p


def ponta(p, extra=0.0):
    """Meio da cabeça da marreta (extra = ao longo do cabo, + para fora)."""
    g = p["tool"]
    k = p.get("tool_sx", 1.0)
    a = math.radians(g[2])
    return (g[0] + (CABO + extra) * k * math.cos(a), g[1] + (CABO + extra) * k * math.sin(a))


PE = [(-10, 0, 5), (12, 0, 0)]
PE_PASSO = [(-14, 0, 14), (20, 0, 0)]        # passo à frente no acerto
PE_ABRE = [(-14, 0, 8), (17, 0, 0)]

# ---------------------------------------------------------------- leve 1: de cima para baixo (prep 3 · ativo 2 · segura 3 · volta 4)
L1 = [
    Q(2, -1, 1, 1.04, -6, -6, PE, "esforco", 10, mao=(10, -6), a=-40),                         # 0 sobe pela frente
    Q(-6, -3, -1, 1.08, -14, -14, [(-11, 0, 0), (15, -3, -10)], "esforco", 16, mao=(5, -16), a=-95,
      ombro=(-2, -3), pescoco=(-1, -1)),                                                         # 1 marreta em pé
    Q(-11, -4, -1, 1.1, -20, -18, [(-12, 0, 0), (18, 0, 0)], "esforco", 20, mao=(-2, -17), a=-140,
      tool_back=True, ombro=(-3, -3), pescoco=(-2, -1), helmet_dy=-1),                           # 2 no alto, atrás
    Q(20, 5, 4, 0.9, 6, 8, PE_PASSO, "grito", -22, mao=(16, -3), a=18, ombro=(4, 1),
      pescoco=(2, 0), helmet_dy=1),                                                              # 3 desce: ACERTA
    Qc(28, 7, 7, 0.83, 12, 18, PE_PASSO, "grito", -14, a=32, lift=3, ombro=(5, 2), pescoco=(2, 1)),   # 4 chega ao chão
    Qc(30, 7, 8, 0.82, 14, 22, PE_PASSO, "grito", -4, a=24, ombro=(5, 2)),                       # 5 segura embaixo
    Qc(29, 7, 8, 0.83, 13, 20, PE_PASSO, "esforco", 2, a=24, ombro=(4, 2)),                      # 6
    Qc(27, 6, 7, 0.85, 11, 17, PE_PASSO, "esforco", 4, a=24, ombro=(3, 1)),                      # 7
]

# ---------------------------------------------------------------- leve 2: puxa por baixo e varre de lado (3 · 2 · 3 · 4)
L2 = [
    Q(6, 3, 1, 1.0, -2, 4, PE_PASSO, "esforco", 6, mao=(15, -7), a=72, solta=(-6, 10), ombro=(2, -1)),  # 0 levanta: pêndulo
    Q(4, 2, 4, 0.95, -8, 0, [(-14, 0, 0), (19, 0, 0)], "esforco", 10, mao=(-4, 13), a=150, tool_back=True,
      ombro=(-4, 1)),                                                                            # 1 puxa por baixo, para trás
    Q(-6, -1, 3, 1.0, -16, -6, [(-15, 0, -5), (18, 0, 0)], "esforco", 16, mao=(-11, 5), a=182, tool_back=True,
      tool_sx=0.85, ombro=(-5, 0), pescoco=(-2, 0)),                                             # 2 atrás, na cintura
    Q(16, 7, 3, 0.9, 8, 4, PE_PASSO, "grito", -18, mao=(18, 0), a=-4, solta=(-12, 6), ombro=(6, 0),
      pescoco=(2, 0)),                                                                           # 3 varre: ACERTA de lado
    Q(19, 8, 3, 0.9, 10, 8, PE_PASSO, "grito", -10, mao=(17, -5), a=-22, tool_sx=0.9, solta=(-13, 2),
      ombro=(6, -1)),                                                                            # 4
    Q(12, 8, 2, 0.95, 6, 8, PE_PASSO, "grito", -2, mao=(19, -9), a=-40, solta=(-12, -2), ombro=(5, -2)),  # 5 segura
    Q(8, 7, 2, 0.97, 4, 8, PE_PASSO, "esforco", 4, mao=(19, -11), a=-50, solta=(-8, -6), ombro=(4, -2)),  # 6
    Q(6, 6, 1, 0.98, 2, 7, PE_PASSO, "esforco", 4, mao=(17, -11), a=-56, ombro=(3, -2)),       # 7 no alto, à frente
]

# ---------------------------------------------------------------- leve 3: vira o braço, pulinho e desce (4 · 3 · 4 · 8)
L3 = [
    Q(2, 4, 0, 1.06, -8, -8, PE_PASSO, "esforco", 10, mao=(6, -16), a=-100, ombro=(0, -3)),      # 0 vira o braço
    Q(-9, 2, -2, 1.1, -16, -16, [(-13, -2, -10), (16, 0, 0)], "esforco", 16, mao=(-2, -18), a=-145, tool_back=True,
      ombro=(-3, -4), pescoco=(-1, -1)),                                                         # 1 por cima da cabeça
    Q(-16, 0, -6, 1.13, -22, -22, [(-13, -6, -15), (15, -5, -5)], "esforco", 22, mao=(-6, -16), a=-178,
      tool_back=True, ombro=(-4, -4), pescoco=(-2, -1), helmet_dy=-2),                           # 2 pulinho: no alto
    Q(-4, 2, -4, 1.08, -10, -10, [(-13, -3, -5), (18, -2, 0)], "grito", 14, mao=(3, -18), a=-118,
      ombro=(-1, -3)),                                                                           # 3 começa a descer
    Q(22, 6, 4, 0.88, 8, 6, PE_PASSO, "grito", -24, mao=(16, -4), a=10, ombro=(5, 1), pescoco=(2, 0)),   # 4 ACERTA
    Qc(32, 8, 9, 0.8, 15, 18, PE_PASSO, "grito", -14, a=30, lift=2, ombro=(5, 2), pescoco=(2, 1)),     # 5
    Qc(34, 8, 11, 0.77, 17, 22, PE_PASSO, "grito", -4, a=20, ombro=(5, 2)),                      # 6 crava no chão
    Qc(33, 8, 11, 0.78, 16, 22, PE_PASSO, "esforco", 4, a=20, ombro=(4, 2)),                     # 7 segura
    Qc(26, 7, 7, 0.88, 11, 16, PE_PASSO, "esforco", 6, a=14, lift=9, ombro=(3, 1)),              # 8 quica
    Q(20, 6, 5, 0.94, 7, 14, PE_PASSO, "esforco", 4, mao=(16, -6), a=6, ombro=(2, 1)),           # 9
    Q(17, 5, 4, 0.96, 5, 12, PE_PASSO, "esforco", 2, mao=(16, -4), a=4, ombro=(2, 0)),           # 10
]


# ---------------------------------------------------------------- pesado: a pancada comum (fim do preparo em diante)
def pancada(t0):
    """Ticks t0.. do pesado: carregado atrás da cabeça (treme), desce, crava, segura satisfeito."""
    carga = []
    for i in range(t0):
        tr = 0.8 if i % 2 else -0.8
        carga.append(Q(-15 + tr, -2, -1, 1.14, -22, -20, [(-14, 0, 0), (14, 0, 0)], "segura", -28 + 2 * tr,
                       mao=(-5, -17), a=-165, tool_back=True, ombro=(-4, -4), pescoco=(-2, -1), helmet_dy=-2))
    return carga


def pesado(inicio):
    """Os 26 ticks da Emenda (prep 8 · ativo 4 · segura 6 · volta 8) saindo de onde a marreta estava."""
    if inicio == "leve1":          # embaixo, na frente: sobe pela frente num arco grande
        prep = [Q(20, 6, 5, 0.92, 8, 12, PE_PASSO, "esforco", 6, mao=(15, 4), a=30),
                Q(8, 3, 2, 1.02, -2, 0, PE_PASSO, "esforco", 12, mao=(11, -8), a=-40),
                Q(-4, 0, 0, 1.08, -12, -12, [(-13, 0, 0), (16, 0, 0)], "esforco", 18, mao=(4, -16), a=-95, ombro=(-2, -3)),
                Q(-12, -2, -1, 1.12, -20, -18, [(-14, 0, 0), (15, 0, 0)], "segura", 24, mao=(-3, -17), a=-140,
                  tool_back=True, ombro=(-3, -4), pescoco=(-2, -1))]
    elif inicio == "leve2":        # já no alto: só puxa para trás da cabeça
        prep = [Q(2, 3, 0, 1.08, -10, -8, PE_PASSO, "esforco", 14, mao=(4, -17), a=-110, ombro=(-1, -3)),
                Q(-12, 0, -1, 1.12, -20, -18, [(-14, 0, 0), (15, 0, 0)], "segura", 24, mao=(-4, -17), a=-150,
                  tool_back=True, ombro=(-3, -4), pescoco=(-2, -1))]
    elif inicio == "leve3":        # cravada no chão à frente: arranca por baixo e dá a volta por trás
        prep = [Qc(12, 3, 3, 0.94, 2, 10, PE_PASSO, "forca", 4, a=50, frente=0.5, ombro=(1, 1)),
                Q(0, -2, 6, 0.92, -10, -4, [(-14, 0, 0), (17, 0, 0)], "forca", 12, mao=(0, 13), a=125, tool_back=True,
                  ombro=(-3, 1)),
                Q(-10, -3, 3, 1.02, -18, -12, [(-14, 0, 0), (16, 0, 0)], "esforco", 18, mao=(-12, 4), a=190,
                  tool_back=True, ombro=(-5, -1)),
                Q(-14, -2, 0, 1.1, -22, -18, [(-14, 0, 0), (15, 0, 0)], "segura", 24, mao=(-8, -13), a=210,
                  tool_back=True, ombro=(-4, -3), pescoco=(-2, -1))]
    else:
        raise ValueError(inicio)
    n_prep = NUM["emenda"]["prep"]
    prep = prep + pancada(n_prep - 1 - len(prep))
    prep.append(Q(-2, 2, -3, 1.1, -10, -8, [(-14, 0, 5), (16, 0, 0)], "brilho", 12, mao=(4, -18), a=-110,
                  ombro=(-1, -3)))                                           # último do preparo: olho brilha, começa
    bate = [
        Q(24, 7, 5, 0.86, 8, 6, PE_PASSO, "grito", -26, mao=(16, -4), a=12, ombro=(6, 1), pescoco=(2, 0)),  # ACERTA
        Qc(30, 9, 8, 0.82, 14, 18, PE_PASSO, "grito", -14, a=30, lift=2, ombro=(6, 2), pescoco=(2, 1)),
        Qc(35, 9, 12, 0.76, 18, 22, PE_PASSO, "grito", -4, a=18, ombro=(5, 2)),               # crava
        Qc(34, 9, 12, 0.77, 17, 24, PE_PASSO, "grito", 4, a=18, ombro=(5, 2)),
    ]
    segura = [Qc(33 - i, 9, 12 - i * 0.5, 0.78 + i * 0.02, 17 - i, 24 - i, PE_PASSO, "satisfeito", 6, a=18,
                 ombro=(4, 2)) for i in range(NUM["emenda"]["segura"])]
    return prep + bate + segura


def volta(ks, nome, para=GUARDA):
    """Completa os ticks da volta até a guarda (curva 'out': sai rápido, chega devagar)."""
    g = NUM[nome]
    n = g["prep"] + g["ativo"] + g["segura"] + g["volta"]
    ini = ks[-1]
    faltam = n - len(ks)
    out = list(ks)
    for i in range(1, faltam + 1):
        out.append(CO.lerp(ini, para, A.ease(i / faltam, "out")))
    return out


def baixo(p):
    """O ponto mais baixo da cabeça da marreta (y; o chão é 0)."""
    cx, cy = ponta(p)
    a = math.radians(p["tool"][2])
    return cy + CAB_MEIA * abs(math.sin(a)) + 16.5 * abs(math.cos(a))


def no_chao(p):
    """A marreta nunca entra no chão: se a cabeça passa do chão, a pegada sobe o que passou."""
    d = baixo(p) - 1.0
    if d > 0:
        g = p["tool"]
        p["tool"] = (g[0], round(g[1] - d, 1), g[2])
    return p


def confere(nome, ks):
    """Avisa quando uma mão não alcança a pegada (a mão sairia do cabo)."""
    braco = C.RIG["arm"][0] + C.RIG["arm"][1]
    for i, p in enumerate(ks):
        g = p["tool"]
        k = p.get("tool_sx", 1.0)
        pegs = [(g[0], g[1]), C.add(g[:2], C.rot((-9 * k, 0), g[2]))]
        for lado, pg in (("f", pegs[0]), ("b", pegs[1])):
            if p.get("free") == lado:
                continue
            d = math.dist(ombro(p, lado), pg)
            if d > braco - 0.5:
                print("  aviso: %s %d mão %s longe da pegada (%.1f > %.1f)" % (nome, i, lado, d, braco))


def golpes():
    gs = _golpes()
    for nome, ks in gs.items():
        for p in ks:
            no_chao(p)
        confere(nome, ks)
    return gs


def _golpes():
    return {"leve1": volta(L1, "cutucao"), "leve2": volta(L2, "batida"), "leve3": volta(L3, "reves"),
            "pesado_leve1": volta(pesado("leve1"), "emenda"), "pesado_leve2": volta(pesado("leve2"), "emenda"),
            "pesado_leve3": volta(pesado("leve3"), "emenda")}


# ---------------------------------------------------------------- para o jogo (golpes_arena.py: rig e capivara)
JOGO = {"cutucao": "leve1", "batida": "leve2", "reves": "leve3", "emenda": "pesado_leve2",
        "emenda_cutucao": "pesado_leve1", "emenda_batida": "pesado_leve2", "emenda_reves": "pesado_leve3"}
RETO = {"leve2": (3,)}            # ticks em que a marreta chega em linha reta (varrida de lado, na frente do corpo)
BORRA = {"leve1": (3, 4), "leve2": (3, 4), "leve3": (3, 4, 5, 6)}   # ticks em que a cabeça deixa o borrão
BORRA_PESADO = (7, 8, 9, 10, 11)


def borra(nome):
    return BORRA.get(nome, BORRA_PESADO if nome.startswith("pesado") else ())


def no_jogo():
    """{golpe do jogo: [pose de cada tick]} (Emenda: uma por golpe anterior; 'emenda' = depois da Batida)."""
    G = golpes()
    return {k: G[v] for k, v in JOGO.items()}


def caixas(nome_jogo, ks):
    """Caixas de acerto de cada tick (coreografia.py: hitbox da cabeça de ferro no tick e no meio do caminho desde o
    anterior; na varrida de lado o meio do caminho é em linha reta)."""
    fr = [dict(CO.DEFP, **q) for q in ks] + [dict(CO.DEFP, **GUARDA)]
    hb = CO.hitboxes(nome_jogo.split("_")[0], fr)
    reto = RETO.get(JOGO[nome_jogo], ())
    for t in reto:
        if hb[t]:
            a, b = fr[t - 1], fr[t]
            pa, pb = ponta(a), ponta(b)
            m = ((pa[0] + pb[0]) / 2, (pa[1] + pb[1]) / 2)
            r = math.radians(b["tool"][2])
            meio = dict(b, tool=(m[0] - CABO * math.cos(r), m[1] - CABO * math.sin(r), b["tool"][2]))
            hb[t][0] = CO.hitbox(meio)
    return hb[:len(ks)]


# ---------------------------------------------------------------- prancha para aprovação
AZUL, VERDE = C.PLAYER[0], C.PLAYER[1]
CONTATO = {"leve1": NUM["cutucao"]["prep"], "leve2": NUM["batida"]["prep"], "leve3": NUM["reves"]["prep"],
           "pesado": NUM["emenda"]["prep"]}


def fig(p, x, y, k, op=1.0, col=AZUL, face=1):
    o = f' opacity="{op:.2f}"' if op < 1 else ""
    return f'<g filter="url(#adesivo)"{o}>{P.corpo(p, col, x, y, k, face)}</g>'


def alvo(x, y, k):
    """O boneco que leva o golpe (só para mostrar onde a marreta chega)."""
    return fig(GUARDA, x + 92 * k, y, k, 0.3, VERDE, -1)


def _amostras(ks, t0, t1, n=6, reto=()):
    """Entre os ticks t0 e t1: funções r → ponto a r do punho, ao longo do cabo (pegada e ângulo em linha reta entre
    ticks, como no jogo; nos ticks de reto a marreta passa de lado, na frente do corpo: cada ponto vai em linha reta)."""
    def em(p):
        g, sx = p["tool"], p.get("tool_sx", 1.0)
        r_ = math.radians(g[2])
        return lambda r: (g[0] + r * sx * math.cos(r_), g[1] + r * sx * math.sin(r_))

    fs = []
    for t in range(t0, t1):
        a, b = ks[t], ks[t + 1]
        fa, fb = em(a), em(b)
        for j in range(n):
            u = j / n
            if t in reto:
                fs.append(lambda r, fa=fa, fb=fb, u=u: tuple(pa + (pb - pa) * u for pa, pb in zip(fa(r), fb(r))))
                continue
            ga, gb = a["tool"], b["tool"]
            sx = a.get("tool_sx", 1.0) + (b.get("tool_sx", 1.0) - a.get("tool_sx", 1.0)) * u
            g = [ga[i] + (gb[i] - ga[i]) * u for i in range(3)]
            fs.append(em({"tool": g, "tool_sx": sx}))
    fs.append(em(ks[t1]))
    return fs


def caminho(ks, t0, t1, n=6, reto=()):
    """Pontos do meio da cabeça da marreta de t0 a t1."""
    return [f(CABO) for f in _amostras(ks, t0, t1, n, reto)]


_LUAS = [0]


def _angulos(ks, t0, t1, n, reto):
    """O ângulo da marreta em cada amostra (nos ticks de reto: o ângulo da chegada, a cabeça é simétrica)."""
    out = []
    for t in range(t0, t1):
        a, b = ks[t]["tool"][2], ks[t + 1]["tool"][2]
        for j in range(n):
            out.append(b if t in reto else a + (b - a) * j / n)
    out.append(ks[t1]["tool"][2])
    return out


def lua(ks, t0, t1, x, y, k, cor=AZUL, reto=(), folga=20.0, n=40):
    """O efeito novo: a cabeça da marreta borrada no caminho que ela fez (lua crescente nos arcos, faixa reta na
    varrida de lado): pequena e apagada no rabo, do tamanho da cabeça na ponta; na cor do jogador com miolo creme.
    Fica por cima do corpo só onde a cabeça passou. Termina antes da cabeça (folga) para ela continuar à vista."""
    fs = _amostras(ks, t0, t1, n, reto)
    angs = _angulos(ks, t0, t1, n, reto)
    fim = fs[-1](CABO)
    while len(fs) > 3 and math.dist(fs[-1](CABO), fim) < folga:
        fs.pop()
    m = len(fs)
    ret_c, ret_m = [], []
    for i, f in enumerate(fs):
        u = i / (m - 1)
        sc = 0.2 + 0.8 * u ** 0.8
        cx_, cy_ = f(CABO + CAB_MEIA * (1 - sc))          # a borda de fora fica no lugar (a parte que bate)
        X, Y = x + cx_ * k, y + cy_ * k
        for lista, kk in ((ret_c, 1.12), (ret_m, 0.55)):
            hw, hh = CAB_MEIA * sc * kk * k, 16.5 * sc * kk * k
            ret_c_ = (f'<rect x="{-hw:.1f}" y="{-hh:.1f}" width="{2 * hw:.1f}" height="{2 * hh:.1f}" rx="{hw * 0.5:.1f}" '
                      f'transform="translate({X:.1f},{Y:.1f}) rotate({angs[i]:.1f})"/>')
            lista.append(ret_c_)
    _LUAS[0] += 1
    gid = "lua%d" % _LUAS[0]
    (x0, y0), (x1, y1) = fs[0](CABO), fs[-1](CABO)
    gr = (f'<linearGradient id="{gid}" gradientUnits="userSpaceOnUse" x1="{x + x0 * k:.1f}" y1="{y + y0 * k:.1f}" '
          f'x2="{x + x1 * k:.1f}" y2="{y + y1 * k:.1f}"><stop offset="0" stop-color="#fff" stop-opacity="0.1"/>'
          f'<stop offset="0.5" stop-color="#fff" stop-opacity="0.75"/><stop offset="1" stop-color="#fff" '
          f'stop-opacity="1"/></linearGradient>'
          f'<mask id="m{gid}"><rect x="-9999" y="-9999" width="99999" height="99999" fill="url(#{gid})"/></mask>')
    return (f'<defs>{gr}</defs><g mask="url(#m{gid})"><g fill="{cor}">{"".join(ret_c)}</g>'
            f'<g fill="{V.CREME}">{"".join(ret_m)}</g></g>')


def tracejado(pts, x, y, k, cor=C.INK):
    sp = [(x + px * k, y + py * k) for px, py in pts]
    d = "M" + " L".join(f"{a:.1f},{b:.1f}" for a, b in sp)
    (x1, y1), (x0, y0) = sp[-1], sp[-3]
    an = math.atan2(y1 - y0, x1 - x0)
    pon = [(x1 + 9 * math.cos(an + s * 2.5), y1 + 9 * math.sin(an + s * 2.5)) for s in (1, -1)]
    return (f'<path d="{d}" fill="none" stroke="{cor}" stroke-width="2.4" stroke-dasharray="6 6" opacity="0.55"/>'
            f'<path d="M{pon[0][0]:.1f},{pon[0][1]:.1f} L{x1:.1f},{y1:.1f} L{pon[1][0]:.1f},{pon[1][1]:.1f}" '
            f'fill="none" stroke="{cor}" stroke-width="2.4" opacity="0.55"/>')


def chao(x, y, w):
    return f'<rect x="{x}" y="{y}" width="{w}" height="16" rx="4" fill="#d9c7a6"/>'


def balao(p, x, y, k, txt, R=30, seed=1):
    hx, hy = ponta(p)
    return E.balao(x + (hx + 26) * k, y + (hy - 34) * k, txt, R, AZUL, seed=seed, k_txt=0.5)


LEVES = [
    ("leve1", "LEVE 1 · de cima para baixo", "cutucao", ["sobe pela frente, passa por", "cima e desce; termina com a",
                                                         "marreta no chão, na frente"],
     [(0, "sobe"), (1, "em pé"), (2, "no alto"), (3, "PÁ!"), (5, "embaixo")], (2, 4), ()),
    ("leve2", "LEVE 2 · puxa e bate de lado", "batida", ["sai de baixo, puxa para trás", "pela cintura e varre de lado;",
                                                         "termina no alto, na frente"],
     [(0, "de baixo"), (1, "puxa"), (2, "atrás"), (3, "TUM!"), (6, "no alto")], (2, 4), (2,)),
    ("leve3", "LEVE 3 · vira o braço e desce", "reves", ["vira o braço por cima, dá", "um pulinho e desce forte;",
                                                         "crava no chão e quica"],
     [(0, "vira"), (2, "pulinho"), (4, "PLAFT!"), (6, "crava"), (8, "quica")], (2, 5), ()),
]

PESADOS = [
    ("marretada", "parado → Marretada", "(já aprovada, igual)", "carrega atrás da cabeça", (0, 9, 22), (22, 25)),
    ("pesado_leve1", "depois do leve 1", "marreta embaixo, na frente", "sobe pela frente (arco grande)", (0, 2, 6),
     (6, 10)),
    ("pesado_leve2", "depois do leve 2", "marreta no alto, na frente", "só puxa para trás e bate", (0, 1, 6), (6, 10)),
    ("pesado_leve3", "depois do leve 3", "marreta cravada no chão", "arranca por baixo, volta por trás", (0, 2, 6),
     (6, 10)),
]

COMBOS = [("1", ["leve1"]), ("1 → 2", ["leve1", "leve2"]), ("1 → 2 → 3", ["leve1", "leve2", "leve3"]),
          ("P", ["marretada"]), ("1 → P", ["leve1", "pesado_leve1"]), ("1 → 2 → P", ["leve1", "leve2", "pesado_leve2"]),
          ("1 → 2 → 3 → P", ["leve1", "leve2", "leve3", "pesado_leve3"])]


def _marretada():
    import animatic as AN
    fr = AN.golpe_dados("marretada")[0][:CO.total("marretada")]
    return [dict(CO.DEFP, **q) for q in fr]


def prancha(saida=os.path.join(ROOT, "art/out/arena/combo_prancha.png")):
    import base64
    from svg import doc, queue, render_all
    G = golpes()
    G["marretada"] = _marretada()
    cont = dict(CONTATO, marretada=24)
    W, b = 2000, []
    lab, tb = C.label, C.text_block
    y = 0
    b.append(f'<rect width="{W}" height="99999" fill="#a9e0e8"/>')
    b.append(lab(40, 62, "Capivara · coreografia dos golpes: cada golpe sai de onde o outro parou", 44, anchor="start"))
    b.append(lab(40, 104, "A marreta faz um caminho só: leve 1 de cima para baixo → leve 2 puxa e bate de lado → leve 3 "
                          "vira o braço e desce → o pesado sai de onde a marreta parou.  Os tempos não mudam.", 23,
                 anchor="start", weight=500))
    y = 130
    # ---- os 3 leves
    for nome, tit, num, desc, chaves, (c0, c1), reto in LEVES:
        ks = G[nome]
        g = NUM[num]
        b.append(C.card(20, y, W - 40, 262))
        b.append(lab(40, y + 44, tit, 27, anchor="start"))
        b.append(tb(40, y + 84, desc, 20))
        b.append(lab(40, y + 186, f"prep {g['prep']} · ativo {g['ativo']} · segura {g['segura']} · volta {g['volta']}",
                     18, anchor="start", weight=500))
        tot = g["prep"] + g["ativo"] + g["segura"] + g["volta"]
        b.append(lab(40, y + 212, f"= {tot} ticks ({tot / 60:.2f} s), igual a hoje", 18, anchor="start", weight=500))
        k, gy = 1.25, y + 222
        for i, (t, rot) in enumerate(chaves):
            x = 400 + i * 168
            b.append(chao(x - 6, gy, 158))
            b.append(lab(x + 75, y + 36, f"tick {t} · {rot}", 17, col="#d42035" if "!" in rot else C.INK))
            b.append(fig(ks[t], x + 58, gy, k))
        # caminho
        x0, k2 = 1290, 1.6
        cx, gy2 = x0 + 150, y + 228
        b.append(chao(x0, gy2, 670))
        b.append(lab(x0 + 335, y + 36, "o caminho da marreta (efeito novo + balão)", 18))
        b.append(alvo(cx, gy2, k2))
        b.append(fig(ks[c0], cx, gy2, k2, 0.2))
        b.append(fig(ks[cont[nome]], cx, gy2, k2))
        b.append(lua(ks, c0, cont[nome], cx, gy2, k2, reto=reto))
        b.append(balao(ks[cont[nome]], cx, gy2, k2, ONO[nome], 32, seed=len(nome)))
        y += 280
    # ---- o pesado
    b.append(lab(40, y + 40, "PESADO · sai de onde a marreta parou e todos acabam no mesmo golpe de cima para baixo, "
                             "que crava no chão (CRÁS!)", 27, anchor="start"))
    b.append(lab(40, y + 72, "tracejado = o caminho da preparação · lua = a pancada.  Parado: Marretada de hoje "
                             "(prep 16).  Depois de um leve: Emenda de hoje (prep 8, 26 ticks).", 20, anchor="start",
                 weight=500))
    y += 90
    for i, (nome, tit, sub, como, fant, (c0, c1)) in enumerate(PESADOS):
        ks = G[nome]
        x0 = 20 + i * 492
        b.append(C.card(x0, y, 480, 330))
        b.append(lab(x0 + 240, y + 36, tit, 24))
        b.append(lab(x0 + 240, y + 62, sub, 18, weight=500))
        k, gy, cx = 1.45, y + 270, x0 + 150
        b.append(chao(x0 + 10, gy, 460))
        b.append(alvo(cx, gy, k))
        for t in fant[:-1]:
            b.append(fig(ks[t], cx, gy, k, 0.22))
        cc = cont.get(nome, cont["pesado"])
        b.append(tracejado(caminho(ks, fant[0], fant[-1]), cx, gy, k))
        b.append(fig(ks[cc], cx, gy, k))
        b.append(lua(ks, c0, cc, cx, gy, k))
        b.append(balao(ks[cc], cx, gy, k, "CRÁS!", 30, seed=7 + i))
        b.append(lab(x0 + 240, y + 314, como, 18, weight=500))
    y += 350
    # ---- combinações
    b.append(lab(40, y + 40, "COMBINAÇÕES (cada toque só emenda se o anterior acertou)", 27, anchor="start"))
    y += 58
    larg = [180, 260, 330, 180, 260, 330, 410]
    TRILHA = {"leve1": (2, ()), "leve2": (2, (2,)), "leve3": (2, ()), "marretada": (22, ()), "pesado_leve1": (6, ()),
              "pesado_leve2": (6, ()), "pesado_leve3": (6, ())}
    x = 20
    for (rot, seq), wl in zip(COMBOS, larg):
        b.append(C.card(x, y, wl - 10, 190))
        b.append(lab(x + (wl - 10) / 2, y + 34, rot, 24))
        k = 0.7
        n = len(seq)
        passo = 84 if n < 4 else 86
        for j, nm in enumerate(seq):
            ks = G[nm]
            cc = cont.get(nm, cont["pesado"])
            px = x + (wl - 10) / 2 + (j - (n - 1) / 2) * passo - 14
            b.append(chao(px - 30, y + 150, 78))
            t0_, re_ = TRILHA[nm]
            b.append(fig(ks[cc], px, y + 150, k))
            b.append(lua(ks, t0_, cc, px, y + 150, k, reto=re_))
            o = ONO["pesado"] if nm.startswith("pesado") or nm == "marretada" else ONO[nm]
            b.append(lab(px + 8, y + 180, o, 15, col="#d42035"))
        x += wl
    y += 210
    # ---- efeito antes × agora
    b.append(lab(40, y + 40, "EFEITO DO GOLPE · antes × agora", 27, anchor="start"))
    y += 58
    b.append(C.card(20, y, 1110, 300))
    b.append(lab(40, y + 34, "ANTES: estrela azul, riscos fracos, retângulo quebrado na Roda — não mostra o golpe",
                 19, anchor="start"))
    img = base64.b64encode(open(os.path.join(ROOT, "art/out/arena/combo_antes.png"), "rb").read()).decode()
    b.append(f'<image x="45" y="{y + 60}" width="1060" height="210" href="data:image/png;base64,{img}"/>')
    b.append(C.card(1140, y, 840, 300))
    b.append(lab(1160, y + 34, "AGORA: a cabeça da marreta borrada no caminho que fez + balão", 19, anchor="start"))
    b.append(tb(1160, y + 66, ["lua nos golpes de cima, faixa reta", "na varrida de lado; cor do jogador",
                               "com miolo creme; pequena e apagada", "no rabo, do tamanho da cabeça na",
                               "ponta; some do rabo para a ponta.", "Balão: PÁ! · TUM! · PLAFT! · CRÁS!"], 18))
    ks = G["leve3"]
    cx, gy, k = 1640, y + 280, 1.6
    b.append(chao(1500, gy, 470))
    b.append(alvo(cx, gy, k))
    b.append(fig(ks[4], cx, gy, k))
    b.append(lua(ks, 2, 4, cx, gy, k))
    b.append(balao(ks[4], cx, gy, k, "PLAFT!", 32, seed=3))
    y += 320
    # ---- nota
    b.append(C.card(20, y, W - 40, 96))
    b.append(tb(40, y + 36, ["Muda uma regra (precisa do seu sim): hoje o pesado só emenda depois do leve 2 (Batida → "
                             "Emenda). Proposta: emendar o pesado depois de qualquer leve (1, 2 ou 3).",
                             "Não mudam: os tempos de cada golpe, o dano, quem lança (o leve 3 continua lançando) e o "
                             "pesado parado (Marretada)."], 20))
    y += 116
    H = int(y)
    b[0] = f'<rect width="{W}" height="{H}" fill="#a9e0e8"/>'
    defs = V.filtros(C.PLAYER) + (f'<style>@font-face{{font-family:"Fredoka";src:url(data:font/woff2;base64,'
                                  f'{P.FONTE}) format("woff2");}}</style>')
    svg_path = os.path.join(ROOT, "art/out/arena/combo_prancha.svg")
    queue(doc(W, H, "".join(b), defs), svg_path, saida, W, H, 1)
    render_all()
    os.remove(svg_path)
    print("ok:", saida, W, H)


if __name__ == "__main__":
    V.usa("C")
    prancha()
