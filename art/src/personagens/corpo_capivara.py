"""Coreografia de CORPO INTEIRO dos golpes da capivara (pedido do usuário, 2026-12-17, depois do vídeo do ritmo).

O usuário: "quando você ataca, você fica parado? Não: movimenta pé, braço, cabeça." Cada golpe agora anda para a
frente (a raiz avança e os pés dão passo de verdade, sem patinar), o tronco torce e estica, a cabeça e as orelhas vão
atrás com atraso, a mão solta equilibra, e cada toque tem um jeito próprio, bagunçado e organizado:
  leve 1  PISA E BATE: levanta o joelho com a marreta no alto e pisa forte batendo de cima para baixo.
  leve 2  TORCE E VARRE: arrasta a marreta para trás, torce o quadril e varre de lado num passo largo; a perna de
          trás sobe no fim (o peso vai todo para a frente).
  leve 3  GIRO: agacha, dá um pulinho girando o corpo inteiro (de costas no meio) com a marreta esticada e acerta na
          volta; pousa meio tonto, balança e se acerta.
  pesado  PULA E CAI: de onde a marreta parou, agacha fundo, pula alto com a marreta por cima da cabeça e cai junto
          com ela, de joelhos abertos, CRÁS!; quica e levanta.
Os ticks são os da bíblia (capivara.json); no jogo cada tick vale 2 (ritmo 2×, controller.json › ritmo_golpes) e o
rig mistura as poses no meio. Pés e raiz são escritos no MUNDO (x a partir de onde o golpe começou) e viram
locais aqui; com flip = −1 (de costas, no giro) o local é espelhado.

Uso: python3 art/src/personagens/corpo_capivara.py   → art/out/arena/corpo_prancha.png (prancha para aprovação)
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import capivara as C  # noqa: E402
import combo_capivara as CC  # noqa: E402
import coreografia as CO  # noqa: E402
import piloto as P  # noqa: E402
import visual as V  # noqa: E402

ROOT = C.ROOT
NUM = CC.NUM
Q, Qc = CC.Q, CC.Qc
GUARDA = CC.GUARDA


def K(r, lean, dx, dy, sq, curva, hang, pt, pf, face, ear, mao=(14, 6), a=20.0, chao=None, solta=None, flip=1.0,
      **kw):
    """Uma pose com a raiz em r (mundo) e os pés no mundo: pt = pé de trás, pf = pé da frente, (x, y, ângulo).
    chao = (a, lift, frente): a cabeça da marreta no chão (Qc). flip −1 = de costas (tudo espelhado)."""
    def loc(p):
        x = (p[0] - r) * flip
        return (round(x, 1), p[1], p[2])
    feet = [loc(pt), loc(pf)]
    if flip < 0:
        kw["flip"] = -1.0
    if chao is not None:
        ca, lift, fr = chao
        p = Qc(lean, dx, dy, sq, curva, hang, feet, face, ear, a=ca, lift=lift, frente=fr, solta=solta, **kw)
    else:
        p = Q(lean, dx, dy, sq, curva, hang, feet, face, ear, mao=mao, a=a, solta=solta, **kw)
    p["_r"] = r
    return p


def entre(a, b, u):
    """Pose no meio do caminho (u de 0 a 1), raiz junto."""
    p = CO.lerp(a, b, u)
    p["_r"] = a["_r"] + (b["_r"] - a["_r"]) * u
    for k in ("face", "tool_back", "free", "flip"):
        if k in (a if u < 0.5 else b):
            p[k] = (a if u < 0.5 else b)[k]
    return p


def guarda(r):
    """A guarda com a raiz em r (pés onde a guarda pede)."""
    g = dict(GUARDA)
    g["feet"] = [tuple(f) for f in GUARDA["feet"]]
    g["_r"] = r
    return g


def volta(ks, nome):
    """Completa a volta até a guarda, sem patinar: a raiz chega até o meio dos pés e os pés vão para a guarda."""
    g = NUM[nome]
    n = g["prep"] + g["ativo"] + g["segura"] + g["volta"]
    ini = ks[-1]
    r0 = ini["_r"]
    fl = ini.get("flip", 1.0)
    pw = [r0 + f[0] * fl for f in ini["feet"]]
    r1 = (pw[0] + pw[1]) / 2 - 1          # a guarda tem os pés em −10 e +12 da raiz
    fim = guarda(r1)
    out = list(ks)
    faltam = n - len(ks)
    for i in range(1, faltam + 1):
        u = 1 - (1 - i / faltam) ** 2
        p = entre(ini, fim, u)
        out.append(p)
    return out


PD = (0, 0, 0)          # (só para ler: pés no mundo)


# ---------------------------------------------------------------- leve 1: PISA E BATE (prep 3 · ativo 2 · segura 3 · volta 4)
def leve1():
    T, F = -10, 12                                     # pés da guarda no mundo (raiz em 0)
    ks = [
        # 0 o peso vai para trás: levanta o joelho da frente, a marreta sobe pela frente, olha para cima
        K(-1, -6, -3, 0, 1.06, -8, -12, (T, 0, 0), (6, -9, -25), "esforco", 16, mao=(8, -10), a=-62,
          ombro=(-1, -2)),
        # 1 a marreta passa por cima; o joelho sobe mais; o corpo estica para cima
        K(-2, -12, -4, -2, 1.12, -16, -20, (T, 0, 8), (5, -15, -30), "esforco", 22, mao=(-1, -17), a=-128,
          tool_back=True, ombro=(-3, -4), pescoco=(-2, -1), helmet_dy=-1),
        # 2 no alto, atrás da cabeça; o pé da frente já vai para a frente no ar; na ponta do pé de trás
        K(0, -16, -3, -3, 1.14, -20, -24, (T, -1, 22), (14, -13, -15), "grito", 26, mao=(-5, -17), a=-160,
          tool_back=True, ombro=(-4, -4), pescoco=(-2, -1), helmet_dy=-2),
        # 3 PISA e bate: pé da frente crava à frente, corpo avança e amassa, cabeça desce junto, orelhas voam
        K(8, 24, 5, 6, 0.85, 8, 14, (T, 0, 18), (32, 0, 0), "grito", -26, mao=(16, -3), a=16, ombro=(5, 1),
          pescoco=(3, 1), helmet_dy=1, fx=[("poeira", 24, 0, 0.9)]),
        # 4 a marreta chega ao chão; o calcanhar de trás sobe
        K(10, 30, 6, 8, 0.82, 13, 20, (T + 1, -1, 30), (32, 0, 0), "grito", -14, chao=(32, 3, 0.85), ombro=(5, 2),
          pescoco=(3, 1)),
        # 5 segura: amassado no chão, a cabeça quica, orelhas voltam
        K(10, 28, 6, 8, 0.84, 12, 22, (T + 1, -1, 30), (32, 0, 0), "grito", -2, chao=(24, 0, 0.85), ombro=(5, 2),
          pescoco=(2, 1)),
        # 6 o pé de trás sai do chão e vem para a frente
        K(12, 25, 5, 6, 0.88, 10, 17, (0, -7, 12), (32, 0, 0), "esforco", 6, chao=(24, 0, 0.85), ombro=(4, 2)),
        # 7 o pé de trás chega; o corpo começa a subir
        K(14, 20, 4, 5, 0.9, 8, 14, (8, -3, 4), (32, 0, 0), "esforco", 4, chao=(24, 2, 0.85), ombro=(3, 1)),
    ]
    return volta(ks, "cutucao")


# ---------------------------------------------------------------- leve 2: TORCE E VARRE (3 · 2 · 3 · 4)
def leve2():
    # começa onde o leve 1 deixou: raiz 0 = a raiz do fim do leve 1 (pés −10 e +12, marreta no chão à frente)
    T, F = -10, 12
    ks = [
        # 0 arrasta a marreta para trás por baixo; o pé de trás recua; agacha
        K(-2, 4, 0, 4, 0.94, -4, 6, (-16, -4, 0), (F, 0, 0), "esforco", 8, mao=(2, 12), a=112, tool_back=True,
          ombro=(-2, 1)),
        # 1 a marreta passa atrás, na altura do joelho; torce para trás, a cabeça olha para trás
        K(-4, -4, -2, 5, 0.92, -10, -6, (-20, 0, -5), (F, 0, 0), "esforco", 14, mao=(-8, 9), a=158, tool_back=True,
          tool_sx=0.9, ombro=(-4, 1), pescoco=(-2, 0)),
        # 2 enrola tudo: marreta atrás na cintura (vista de lado, encurtada); o pé da frente sai do chão
        K(-4, -12, -2, 4, 0.9, -18, -12, (-20, 0, -8), (F + 4, -6, -12), "esforco", 22, mao=(-12, 4), a=186,
          tool_back=True, tool_sx=0.8, ombro=(-5, 0), pescoco=(-2, 0)),
        # 3 desenrola: passo largo, varre de lado na altura do peito; a mão solta vai para trás; orelhas voam
        K(8, 18, 6, 3, 0.86, 8, 8, (-20, 0, 18), (34, 0, 0), "grito", -22, mao=(18, 0), a=-4, solta=(-14, 4),
          ombro=(6, 0), pescoco=(3, 0), fx=[("poeira", 26, 0, 0.7)]),
        # 4 continua subindo; a perna de trás sai do chão (o peso foi todo para a frente)
        K(11, 22, 7, 2, 0.88, 10, 12, (-12, -8, 34), (34, 0, 0), "grito", -14, mao=(17, -5), a=-24, tool_sx=0.92,
          solta=(-15, 0), ombro=(6, -1)),
        # 5 segura: a perna de trás lá em cima, atrás; corpo inclinado sobre a perna da frente
        K(12, 24, 7, 2, 0.9, 11, 14, (-10, -15, 52), (34, 0, 0), "grito", -4, mao=(18, -9), a=-40, solta=(-14, -3),
          ombro=(5, -2)),
        # 6 a perna desce
        K(13, 16, 6, 2, 0.94, 7, 10, (0, -8, 22), (34, 0, 0), "esforco", 4, mao=(21, -6), a=-38, solta=(-9, -6),
          ombro=(4, -2)),
        # 7 o pé de trás pousa perto; marreta no alto, à frente
        K(16, 8, 5, 1, 0.97, 3, 8, (10, 0, 5), (34, 0, 0), "esforco", 4, mao=(20, -8), a=-44, solta=(-8, -4),
          ombro=(3, -2)),
    ]
    return volta(ks, "batida")


# ---------------------------------------------------------------- leve 3: GIRO (4 · 3 · 4 · 8)
def leve3():
    # começa onde o leve 2 deixou (marreta no alto, à frente)
    ks = [
        # 0 agacha: a marreta desce para o lado, na cintura, apontando para trás
        K(0, 6, 0, 6, 0.88, -4, 8, (-12, 0, 0), (13, 0, 0), "esforco", 10, mao=(-4, 6), a=168, tool_back=True,
          ombro=(-2, 1)),
        # 1 enrola mais: marreta lá atrás; pulinho começa (pés na ponta)
        K(2, -4, -1, 4, 0.92, -12, -6, (-10, -2, 20), (14, 0, 10), "esforco", 18, mao=(-10, 3), a=192,
          tool_back=True, tool_sx=0.85, ombro=(-4, 0)),
        # 2 ¼ de volta: a marreta vem pela frente, apontando para a câmera (curta); sai do chão
        K(6, 6, 0, -2, 1.08, 0, 4, (-4, -8, 30), (16, -6, 10), "grito", 22, mao=(16, -6), a=8, tool_sx=0.3, solta=(-8, 2),
          ombro=(4, -1), air=-10),
        # 3 meia volta: DE COSTAS, a marreta esticada para trás (no mundo)
        K(10, 10, 0, -2, 1.1, 2, 6, (2, -10, 20), (20, -8, 10), "grito", 24, mao=(16, -4), a=-6, flip=-1,
          solta=(-10, 2), ombro=(5, -1), air=-16),
        # 4 ¾: ainda de costas, a marreta passa por trás do corpo (curta, para longe da câmera); ACERTA na volta?
        #   não: o acerto é no fim da volta (tick 5), na frente.
        K(13, 6, 0, -2, 1.08, 0, 4, (8, -8, 10), (26, -6, 0), "grito", 22, mao=(14, -4), a=4, flip=-1,
          tool_back=True, tool_sx=0.3, ombro=(4, -1), air=-14),
        # 5 volta inteira: de frente de novo, a marreta esticada na altura do peito: ACERTA (lança)
        K(16, 16, 5, 1, 0.9, 6, 8, (8, -4, 10), (32, 0, 0), "grito", -22, mao=(18, -2), a=-6, solta=(-14, 4),
          ombro=(6, 0), pescoco=(3, 0), air=-6),
        # 6 a marreta continua e sobe; pousa
        K(18, 20, 6, 3, 0.86, 9, 12, (10, 0, 12), (32, 0, 0), "grito", -10, mao=(17, -8), a=-34, solta=(-14, 0),
          ombro=(6, -1), fx=[("poeira", 14, 0, 0.8), ("poeira", 32, 0, 0.6)]),
        # 7 segura: tonto — o corpo passa do ponto e balança para a frente; pés cruzados
        K(19, 26, 6, 4, 0.9, 12, 22, (22, -2, 20), (30, 0, 0), "meio", 10, mao=(21, -4), a=-30, solta=(-12, -6),
          ombro=(5, -2)),
        # 8 balança para trás
        K(19, -8, -2, 2, 1.04, -8, -14, (22, 0, 0), (30, -3, -10), "meio", 26, mao=(18, -12), a=-58, solta=(-8, -12),
          ombro=(-1, -3)),
        # 9 balança para a frente, menos
        K(19, 12, 2, 2, 0.96, 6, 12, (22, 0, 0), (30, 0, 0), "meio", 6, mao=(20, -7), a=-42, solta=(-12, -6),
          ombro=(3, -2)),
        # 10 se acerta (o pé de trás volta para trás)
        K(20, 4, 0, 1, 1.0, 0, 4, (10, -4, 5), (31, 0, 0), "esforco", 8, mao=(19, -8), a=-44, ombro=(2, -2)),
    ]
    return volta(ks, "reves")


# ---------------------------------------------------------------- pesado: PULA E CAI (prep 8 · ativo 4 · segura 6 · volta 8)
def pesado(inicio):
    """Os 26 ticks da Emenda saindo de onde a marreta estava (fim da segura de cada leve)."""
    if inicio == "leve1":          # marreta no chão, à frente: arranca para cima pela frente
        ent = [K(0, 18, 4, 6, 0.86, 8, 12, (-10, -1, 20), (12, 0, 0), "esforco", 6, mao=(15, 2), a=24),
               K(0, 0, 0, 7, 0.86, -6, -6, (-10, 0, 0), (12, 0, 0), "esforco", 14, mao=(2, -16), a=-100,
                 ombro=(-1, -3))]
    elif inicio == "leve2":        # já no alto, à frente: só desce para trás
        ent = [K(0, 2, 1, 4, 0.92, -6, -4, (-10, 0, 0), (12, 0, 0), "esforco", 14, mao=(4, -16), a=-112,
                 ombro=(-1, -3))]
    elif inicio == "leve3":        # tonto, marreta no alto: sacode a cabeça e desce a marreta para trás
        ent = [K(0, 10, 2, 3, 0.94, 4, 14, (-10, 0, 0), (12, 0, 0), "meio", 20, mao=(20, -6), a=-46, solta=(-10, -4),
                 ombro=(2, -2)),
               K(0, -2, 0, 5, 0.9, -6, -10, (-10, 0, 0), (12, 0, 0), "forca", -10, mao=(6, -15), a=-110,
                 ombro=(-1, -3))]
    else:
        raise ValueError(inicio)
    # comum: agacha fundo com a marreta atrás → pula (estica) → no alto (marreta atrás da cabeça, treme) → olho brilha
    agacha = K(0, -6, -2, 9, 0.8, -12, -8, (-13, 0, 0), (14, 0, 0), "forca", 20, mao=(-6, -12), a=-150,
               tool_back=True, ombro=(-3, -3), pescoco=(-1, 1))
    sobe = K(6, -10, -2, -4, 1.18, -16, -18, (-4, -14, 40), (16, -12, 30), "esforco", 30, mao=(-4, -18), a=-168,
             tool_back=True, ombro=(-4, -4), pescoco=(-2, -1), helmet_dy=-2, air=-26)
    alto = [K(12, -14 + tr, -2, -3, 1.1, -20, -20, (2, -18, 30), (20, -16, 10), "segura", 26 - tr, mao=(-6, -17),
              a=-176, tool_back=True, ombro=(-4, -4), pescoco=(-2, -1), helmet_dy=-2, air=-40)
            for tr in (0.0, 1.0, -1.0, 1.0)]
    n_prep = NUM["emenda"]["prep"]
    prep = ent + [agacha, sobe] + alto
    prep = prep[:n_prep - 1]
    prep.append(K(16, -4, 0, -4, 1.08, -10, -8, (8, -14, 20), (26, -12, 5), "brilho", 16, mao=(2, -19), a=-118,
                  ombro=(-1, -3), air=-34))                                       # último do preparo: desce, olho brilha
    bate = [
        # ACERTA: cai junto com a marreta, de joelhos abertos
        K(22, 24, 6, 10, 0.78, 8, 10, (6, 0, 10), (38, 0, 0), "grito", -28, mao=(16, -3), a=14, ombro=(6, 1),
          pescoco=(3, 1), air=-4),
        K(24, 30, 8, 11, 0.74, 14, 20, (6, 0, 14), (40, 0, 0), "grito", -16, chao=(28, 2, 0.7), ombro=(6, 2),
          pescoco=(3, 1), fx=[("poeira", 8, 0, 1.1), ("poeira", 42, 0, 1.1)]),
        K(24, 34, 9, 14, 0.7, 17, 24, (6, 0, 14), (40, 0, 0), "grito", -2, chao=(18, 0, 0.85), ombro=(5, 2)),   # crava
        K(24, 30, 8, 10, 0.78, 14, 20, (6, 0, 14), (40, 0, 0), "grito", 6, chao=(18, 6, 0.85), ombro=(5, 2)),    # quica
    ]
    segura = [K(24, 28 - 2 * i, 8, 11 - i, 0.76 + 0.02 * i, 13 - i, 20 - i, (6, 0, 14), (40, 0, 0),
                "satisfeito", 4, chao=(18, 0, 0.85), ombro=(4, 2)) for i in range(NUM["emenda"]["segura"])]
    return volta(prep + bate + segura, "emenda")


def golpes():
    gs = {"leve1": leve1(), "leve2": leve2(), "leve3": leve3(),
          "pesado_leve1": pesado("leve1"), "pesado_leve2": pesado("leve2"), "pesado_leve3": pesado("leve3")}
    for nome, ks in gs.items():
        for p in ks:
            CC.no_chao(p)
        CC.confere(nome, ks)
    return gs


# ---------------------------------------------------------------- para o jogo (golpes_arena.py: rig e capivara)
JOGO = {"cutucao": "leve1", "batida": "leve2", "reves": "leve3", "emenda": "pesado_leve2",
        "emenda_cutucao": "pesado_leve1", "emenda_batida": "pesado_leve2", "emenda_reves": "pesado_leve3"}
RETO = {"leve2": (3,)}            # varrida de lado: a marreta chega em linha reta
BORRA = {"leve1": (2, 3, 4), "leve2": (3, 4), "leve3": (2, 3, 4, 5, 6)}
BORRA_PESADO = (7, 8, 9, 10)


def borra(nome):
    return BORRA.get(nome, BORRA_PESADO if nome.startswith("pesado") else ())


def no_jogo():
    """{golpe do jogo: [pose de cada tick]} (Emenda: uma por golpe anterior; 'emenda' = depois da Batida)."""
    G = golpes()
    return {k: G[v] for k, v in JOGO.items()}


def passos(ks):
    """O passo da raiz em cada tick (px para a frente): o jogo anda isto no tick em que mostra a pose."""
    out, r = [], 0.0
    for p in ks:
        out.append(round(p["_r"] - r, 2))
        r = p["_r"]
    return out


def caixas(nome_jogo, ks):
    """Caixas de acerto de cada tick (a cabeça de ferro no tick e no meio do caminho desde o anterior; na varrida de
    lado o meio é em linha reta). De costas (giro) não acerta; o tick que volta de costas não tem o meio."""
    fr = [dict(CO.DEFP, **{k: v for k, v in q.items() if not k.startswith("_")}) for q in ks] + [dict(CO.DEFP, **GUARDA)]
    hb = CO.hitboxes(nome_jogo.split("_")[0], fr)
    reto = RETO.get(JOGO.get(nome_jogo, ""), ())
    for t in range(len(ks)):
        if not hb[t]:
            continue
        if fr[t].get("flip", 1.0) < 0:
            hb[t] = []
            continue
        if t > 0 and fr[t - 1].get("flip", 1.0) < 0:
            hb[t] = [CO.hitbox(fr[t])]
            continue
        if t in reto:
            a, b = fr[t - 1], fr[t]
            pa, pb = CC.ponta(a), CC.ponta(b)
            m = ((pa[0] + pb[0]) / 2, (pa[1] + pb[1]) / 2)
            r = math.radians(b["tool"][2])
            meio = dict(b, tool=(m[0] - CC.CABO * math.cos(r), m[1] - CC.CABO * math.sin(r), b["tool"][2]))
            hb[t][0] = CO.hitbox(meio)
    return hb[:len(ks)]


# ---------------------------------------------------------------- folha de conferência (tick a tick, no mundo)
def fig(p, x, y, k, op=1.0, col=CC.AZUL):
    o = f' opacity="{op:.2f}"' if op < 1 else ""
    q = {kk: v for kk, v in p.items() if not kk.startswith("_")}
    return f'<g filter="url(#adesivo)"{o}>{P.corpo(q, col, x, y, k, 1)}</g>'


def folha(saida=os.path.join(ROOT, "art/out/arena/corpo_folha.png"), k=1.1, cel=118):
    from svg import doc, queue, render_all
    G = golpes()
    b = []
    W = 60 + cel * 26
    y = 20
    for nome, ks in G.items():
        b.append(C.label(20, y + 30, nome, 24, anchor="start"))
        y += 40
        for t, p in enumerate(ks):
            x = 20 + t * cel
            gy = y + int(115 * k)
            b.append(f'<rect x="{x}" y="{gy}" width="{cel - 4}" height="8" fill="#d9c7a6"/>')
            x0 = x + 36 * k
            b.append(f'<line x1="{x0}" y1="{gy - 100 * k}" x2="{x0}" y2="{gy}" stroke="#2a1a2e" stroke-width="1" '
                     f'stroke-dasharray="3 3" opacity="0.4"/>')
            b.append(C.label(x + cel / 2, y + 4, str(t), 14))
            b.append(fig(p, x0 + p["_r"] * k, gy, k))
        y += int(115 * k) + 30
    H = y + 20
    b.insert(0, f'<rect width="{W}" height="{H}" fill="#a9e0e8"/>')
    defs = V.filtros(C.PLAYER) + (f'<style>@font-face{{font-family:"Fredoka";src:url(data:font/woff2;base64,'
                                  f'{P.FONTE}) format("woff2");}}</style>')
    svg_path = saida[:-4] + ".svg"
    queue(doc(W, H, "".join(b), defs), svg_path, saida, W, H, 1)
    render_all()
    os.remove(svg_path)
    print("ok:", saida, W, H)


# ---------------------------------------------------------------- prancha para aprovação
ONO = {"leve1": "PÁ!", "leve2": "TUM!", "leve3": "PLAFT!", "pesado": "CRÁS!"}
CONTATO = {"leve1": 3, "leve2": 3, "leve3": 5, "pesado": 8}


def no_quadro(ks, t_ref):
    """As poses levadas para a raiz do tick t_ref (para desenhar o caminho da marreta de vários ticks juntos)."""
    r0 = ks[t_ref]["_r"]
    out = []
    for p in ks:
        q = dict(p)
        g = p["tool"]
        q["tool"] = (g[0] + p["_r"] - r0, g[1] + p.get("air", 0) - ks[t_ref].get("air", 0), g[2])
        out.append(q)
    return out


def giro(x, y, k, cor=CC.AZUL):
    """Marca do giro: uma volta tracejada na cor do jogador em volta da cintura, com a ponta da seta."""
    cx, cy, rx, ry = x + 4 * k, y - 34 * k, 44 * k, 13 * k
    return (f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="none" stroke="{cor}" '
            f'stroke-width="{4 * k:.1f}" stroke-dasharray="{9 * k:.1f} {6 * k:.1f}" opacity="0.8"/>'
            f'<path d="M{cx + rx - 9 * k:.1f},{cy - 9 * k:.1f} L{cx + rx + 1 * k:.1f},{cy + 1 * k:.1f} '
            f'L{cx + rx + 9 * k:.1f},{cy - 8 * k:.1f}" fill="none" stroke="{cor}" stroke-width="{4 * k:.1f}" '
            f'stroke-linecap="round" opacity="0.8"/>')


def efeito(ks, t, x, y, k, ono, seed, cor=CC.AZUL):
    """No tick do acerto: o caminho da marreta (ou a marca do giro, se ela veio de costas) + o balão."""
    ref = no_quadro(ks, t)
    t0 = max(0, t - 2)
    vira = any(ks[i].get("flip", 1.0) < 0 for i in range(t0, t + 1))
    tr = giro(x, y, k, cor) if vira else CC.lua(ref, t0, t, x, y, k, cor=cor)
    return tr + CC.balao(ref[t], x, y, k, ono, 24 if k < 1.5 else 26, seed=seed)


def tira(b, ks, ticks, rotulos, x, y, cel, k, ini=None, hit=None, ono="", cor=CC.AZUL, marca=True):
    """Uma tira de ticks: cada figura no x do mundo (a linha tracejada é onde o golpe começou)."""
    r0 = ks[0]["_r"] if ini is None else ini
    for j, t in enumerate(ticks):
        cx = x + j * cel
        gy = y
        b.append(f'<rect x="{cx}" y="{gy}" width="{cel - 6}" height="10" rx="3" fill="#d9c7a6"/>')
        x0 = cx + 34 * k
        if marca:
            b.append(f'<line x1="{x0:.1f}" y1="{gy - 96 * k:.1f}" x2="{x0:.1f}" y2="{gy}" stroke="#2a1a2e" '
                     f'stroke-width="1.5" stroke-dasharray="4 4" opacity="0.35"/>')
        p = ks[t]
        fx = x0 + (p["_r"] - r0) * k
        if hit is not None and t == hit:
            b.append(fig(p, fx, gy, k, col=cor))
            b.append(efeito(ks, t, fx, gy, k, ono, t + len(ono), cor))
        else:
            b.append(fig(p, fx, gy, k, col=cor))
        rot = rotulos[j]
        b.append(C.label(cx + (cel - 6) / 2, gy + 30, f"{t} · {rot}", 15,
                         col="#d42035" if "!" in rot else C.INK, weight=600))


def prancha(saida=os.path.join(ROOT, "art/out/arena/corpo_prancha.png")):
    from svg import doc, queue, render_all
    G = golpes()
    antes = CC.golpes()["leve1"]
    for q in antes:
        q["_r"] = 0.0
    W = 2000
    lab, tb = C.label, C.text_block
    b = [""]
    b.append(lab(40, 62, "Capivara · golpes com o CORPO INTEIRO", 46, anchor="start"))
    b.append(lab(40, 104, "Cada golpe anda para a frente com passo de verdade, o tronco torce e estica, a cabeça e as "
                          "orelhas vão atrás, a mão solta equilibra — e cada toque do combo é um movimento diferente.",
                 22, anchor="start", weight=500))
    y = 130
    # ---- antes × agora
    b.append(C.card(20, y, W - 40, 480))
    b.append(lab(40, y + 42, "LEVE 1 · ANTES × AGORA (mesmos ticks)", 28, anchor="start"))
    b.append(lab(40, y + 112, "ANTES", 24, anchor="start", col="#8a7f76"))
    b.append(tb(40, y + 140, ["só braço e marreta;", "pés parados,", "corpo no lugar"], 18))
    tira(b, antes, list(range(8)), ["", "", "", "PÁ!", "", "", "", ""], 300, y + 220, 208, 1.35, marca=True)
    b.append(lab(40, y + 312, "AGORA · PISA E BATE", 24, anchor="start"))
    b.append(tb(40, y + 340, ["joelho sobe e o peso", "vai para trás; pisa", "forte, o corpo avança",
                              "e amassa; a cabeça", "desce junto; as orelhas", "voam; o pé de trás vem"], 18))
    tira(b, G["leve1"], list(range(8)), ["joelho sobe", "marreta passa", "no alto", "PISA · PÁ!", "no chão",
                                         "a cabeça quica", "pé de trás vem", "chega"], 300, y + 440, 208, 1.35,
         hit=3, ono="PÁ!")
    y += 500
    # ---- leve 2, leve 3, pesado
    cards = [
        ("LEVE 2 · TORCE E VARRE", ["arrasta a marreta para", "trás, torce o quadril e", "varre de lado num passo",
                                    "largo; a perna de trás", "sobe no fim (todo o peso", "foi para a frente)"],
         "leve2", [0, 1, 2, 3, 4, 5, 7], ["arrasta", "torce", "enrola", "VARRE · TUM!", "a perna sai",
                                          "perna no alto", "pousa"], 3, "TUM!"),
        ("LEVE 3 · GIRO", ["agacha, dá um pulinho", "girando o corpo inteiro", "(de costas no meio) e",
                           "acerta na volta; pousa", "meio tonto, balança", "e se acerta (lança)"],
         "leve3", [0, 1, 2, 3, 4, 5, 6, 7, 8], ["agacha", "enrola", "¼ · pula", "de costas", "¾", "PLAFT!",
                                                "pousa", "tonto", "balança"], 5, "PLAFT!"),
        ("PESADO · PULA E CAI", ["sai de onde a marreta", "parou, agacha fundo,", "pula com a marreta por",
                                 "cima da cabeça e cai", "junto com ela: CRÁS!;", "quica e levanta"],
         "pesado_leve2", [0, 1, 2, 4, 7, 8, 10, 13], ["puxa", "agacha", "PULA", "no alto", "desce",
                                                       "CAI · CRÁS!", "crava", "satisfeita"], 8, "CRÁS!"),
    ]
    for tit, desc, nome, ticks, rots, hit, ono in cards:
        n = len(ticks)
        cel = min(190, (W - 360) // n)
        alto = 300 if nome.startswith("pesado") else 260
        b.append(C.card(20, y, W - 40, alto))
        b.append(lab(40, y + 42, tit, 26, anchor="start"))
        b.append(tb(40, y + 80, desc, 18))
        tira(b, G[nome], ticks, rots, 300, y + alto - 50, cel, 1.3, hit=hit, ono=ono)
        y += alto + 16
    # ---- o combo andando
    b.append(C.card(20, y, W - 40, 300))
    b.append(lab(40, y + 42, "COMBO 1 → 2 → 3 → PESADO: a capivara avança pela arena a cada toque", 26, anchor="start"))
    gy, k = y + 250, 1.25
    x0 = 230
    b.append(f'<rect x="60" y="{gy}" width="{W - 120}" height="12" rx="4" fill="#d9c7a6"/>')
    r = 0.0
    seq = [("leve1", "PÁ!", 3), ("leve2", "TUM!", 3), ("leve3", "PLAFT!", 5), ("pesado_leve3", "CRÁS!", 8)]
    passos = []
    xs = x0
    for nome, ono, t in seq:
        ks = G[nome]
        px = xs + (ks[t]["_r"] - ks[0]["_r"]) * k * 6
        passos.append((nome, ono, t, px))
        xs = px + 300
    for j, (nome, ono, t, px) in enumerate(passos):
        ks = G[nome]
        b.append(fig(ks[t], px, gy, k * 1.3))
        b.append(efeito(ks, t, px, gy, k * 1.3, ono, j + 3))
        if j < len(passos) - 1:
            nx = passos[j + 1][3]
            b.append(f'<path d="M{px + 90:.0f},{gy - 150} Q{(px + nx) / 2 + 40:.0f},{gy - 205} {nx - 40:.0f},{gy - 150}" '
                     f'fill="none" stroke="#2a1a2e" stroke-width="2.5" stroke-dasharray="7 6" opacity="0.5"/>')
    y += 316
    # ---- nota
    b.append(C.card(20, y, W - 40, 150))
    b.append(tb(40, y + 38, [
        "Tempos: os da bíblia, no ritmo C que você escolheu (cada tick do desenho vale 2 no jogo; o jogo mistura as "
        "poses no meio).",
        "Muda (precisa do seu sim): os golpes andam para a frente — leve 1 ~20 px, leve 2 ~20 px, giro ~20 px, pesado "
        "~25 px (antes ~4 px); o giro e o pesado saem do chão.",
        "Junto com o ritmo 2×: a Marretada no vazio continua presa no máximo 0,8 s (hoje a regra D6 é 48 ticks; "
        "esticando, viraria 1,6 s).",
        "Não mudam: dano, quem lança, as caixas de acerto (seguem a marreta), a Marretada parada (fica para a ação 7)."],
        19))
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


if __name__ == "__main__":
    V.usa("C")
    if len(sys.argv) > 1 and sys.argv[1] == "folha":
        folha(sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, "art/out/arena/corpo_folha.png"))
    else:
        prancha()
