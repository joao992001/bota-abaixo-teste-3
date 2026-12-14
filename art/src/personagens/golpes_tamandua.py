"""Golpes do TAMANDUÁ-BANDEIRA topógrafo (proposta, 2026-12-14): os 8 golpes da matriz da bíblia + o kit (3 especiais
+ SUPER). Um quadro por golpe (o momento do acerto, contra uma capivara rival) + a linha do tempo em ticks e as regras.
Números de partida: docs/revisoes/golpes_tamandua.md. Nada disto vai para o jogo nem para data/golpes.json.

    SVG_TIMEOUT=240000 python3 art/src/personagens/golpes_tamandua.py   → art/out/personagens/golpes_tamandua.png
    python3 art/src/personagens/golpes_tamandua.py quadros              → só os quadros soltos (conferir poses)
"""
import os
import sys
import textwrap

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import capivara as C  # noqa: E402
import visual as V  # noqa: E402
import tamandua as M  # noqa: E402
import tatu as T  # noqa: E402
import especial as E  # noqa: E402
import golpes_ariranha as GA  # noqa: E402  (linha do tempo, balão, rival e reações: os mesmos da ariranha)

INK = C.INK
AZUL, VERDE, ROSA, AMARELO = C.PLAYER
TITULO, VERDE_T = GA.TITULO, GA.VERDE_T
ELE, RIVAL = AZUL, ROSA
R_PARADO, R_APANHA, R_VOA, R_CRAVA = GA.R_PARADO, GA.R_APANHA, GA.R_VOA, GA.R_CRAVA


def tam(p, x=0, y=0, k=1.0, flip=False, op=1.0):
    sx = -k if flip else k
    o = f' opacity="{op}"' if op < 1 else ""
    return f'<g transform="translate({x},{y}) scale({sx},{k})" filter="url(#adesivo)"{o}>{M.draw(p, ELE)}</g>'


def capi(p, x, y=0, flip=True, gira=0):
    return GA.capi(p, RIVAL, x, y, flip, gira)


def P(base, **kw):
    p = dict(M.POSES[base])
    p.pop("fx", None)
    p.pop("fx_b", None)
    p.update(kw)
    return p


def seta(x0, y0, ang, n=46, cor="#d4504f"):
    import math
    x1, y1 = x0 + n * math.cos(math.radians(-ang)), y0 + n * math.sin(math.radians(-ang))
    return E.seta(x0, y0, x1, y1, cor, 3.4)


def bal(x, y, t, R=17, seed=1):
    return GA.bal(x, y, t, R, seed, ELE)


def fx(items):
    return C.fx_draw(items)


def onda_chao(x0, x1, y=0, amp=5, n=3, op=0.9):
    """Tremor no chão: linhas onduladas brancas."""
    out = ""
    for i in range(n):
        yy = y - 4 - i * 7
        d = f"M{x0},{yy}"
        x = x0
        while x < x1:
            d += f" q6,{-amp} 12,0 q6,{amp} 12,0"
            x += 24
        out += (f'<path d="{d}" stroke="#ffffff" stroke-width="{2.6 - i * 0.6:.1f}" fill="none" stroke-linecap="round" '
                f'opacity="{op - i * 0.25:.2f}"/>')
    return out


# ---------------------------------------------------------------- os quadros (mundo: chão em y=0, ele em x=0)
def lingua(x0, y0, x1, y1, curva=-10):
    """A língua comprida (rosa), da ponta do focinho até o alvo."""
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2 + curva
    return (f'<path d="M{x0},{y0} Q{mx},{my} {x1},{y1}" stroke="#b84a58" stroke-width="5.4" fill="none" stroke-linecap="round"/>'
            f'<path d="M{x0},{y0} Q{mx},{my} {x1},{y1}" stroke="{M.LINGUA}" stroke-width="3.6" fill="none" stroke-linecap="round"/>'
            f'<circle cx="{x1}" cy="{y1}" r="3.4" fill="{M.LINGUA}"/>')


def formigueiro(x, y=0, s=1.0):
    """Montinho de terra com as formigas (a armadilha do ▼)."""
    out = (f'<path d="M{x - 22 * s},{y} Q{x - 10 * s},{y - 20 * s} {x},{y - 22 * s} Q{x + 12 * s},{y - 20 * s} {x + 22 * s},{y} Z" '
           f'fill="#b07a46"/><path d="M{x - 8 * s},{y - 14 * s} Q{x},{y - 20 * s} {x + 8 * s},{y - 14 * s}" stroke="#d6a26a" '
           f'stroke-width="2" fill="none"/><ellipse cx="{x}" cy="{y - 20 * s}" rx="{3 * s}" ry="{1.6 * s}" fill="#5a3a22"/>')
    for dx, dy in ((-14, -6), (-6, -18), (6, -12), (14, -4), (0, -27), (20, -16), (-20, -14)):
        out += (f'<ellipse cx="{x + dx * s}" cy="{y + dy * s}" rx="{1.6 * s}" ry="{1.1 * s}" fill="#2b1d18"/>'
                f'<circle cx="{x + dx * s + 1.8 * s}" cy="{y + dy * s - 0.4 * s}" r="{0.9 * s}" fill="#2b1d18"/>')
    return out


def q_fisgada():
    p = P("rapido", face="esforco", tool=(26, -40, 2), pega=17)
    return (fx([("linhas", 12, -48, 3, 12)]) + capi(R_APANHA, 124) + tam(p)
            + fx([("estrela", 96, -28, 10)]) + GA.tracejado([(24, 10), (110, 10)]) + bal(60, -122, "TIC!", 14, 2))


def q_varrida():
    p = P("rapido", lean=20, tool=(22, -32, 30), feet=[(-14, 0, 10), (16, 0, 0)], face="grito", head=-4, pega=12)
    return (fx([("arco", 10, -40, 84, -20, 60, 7)]) + capi(R_VOA, 132, -40, gira=-18) + tam(p)
            + seta(144, -76, 30) + bal(-30, -122, "VAPT!", 15, 3))


def q_arco():
    p = P("pesado_prep", lean=-8, tool=(10, -60, -76), feet=[(-11, 0, 0), (12, 0, 0)], face="grito", head=-12,
          look=(1, -2))
    return (fx([("arco", 0, -60, 64, -200, -60, 7)]) + capi(R_VOA, 44, -140, gira=-30) + tam(p)
            + fx([("estrela", 26, -104, 11)]) + seta(66, -166, 80) + bal(-56, -130, "TUNC!", 15, 4))


def q_varrepe():
    p = P("pouso", lean=18, sq=0.86, dy=4, tool=(22, -24, 14), feet=[(-13, 0, 10), (14, 0, 0)], face="esforco", fx=[],
          pega=12)
    return (capi(R_VOA, 120, -20, gira=-12) + tam(p) + fx([("poeira", 86, 0, 0.8), ("poeira", 50, 0, 0.6)])
            + seta(134, -58, 70, 36) + bal(-40, -112, "ZÁS!", 14, 5))


def q_investida():
    p = P("rapido", lean=28, dy=2, head=-8, tool=(28, -40, -2), feet=[(-17, 0, 25), (15, 0, -5)], face="grito",
          rabo=((-36, -34), (-58, -38)), pega=17)
    return (fx([("linhas", -30, -50, 4, 18)]) + capi(R_VOA, 140, -30, gira=-18) + tam(p)
            + fx([("estrela", 100, -40, 11)]) + seta(152, -60, 20) + bal(-30, -118, "TCHUM!", 15, 6))


def q_moinho():
    p = P("pulo", air=-46, lean=6, tool=(16, -50, -30), feet=[(-6, -6, 35), (6, -4, 20)], face="grito")
    return (fx([("arco", 6, -96, 60, -160, 140, 7)]) + capi(R_VOA, 96, -110, gira=-24) + tam(p)
            + seta(112, -146, 50) + bal(-56, -150, "VRUM!", 15, 7))


def q_bicada():
    p = P("queda", air=-80, lean=6, head=10, tool=(18, -54, 72), feet=[(-6, -2, 10), (8, -2, -5)], face="grito",
          free=None)
    return (fx([("linhas", 10, -170, 3, 0)]) + capi(R_CRAVA, 40) + tam(p)
            + fx([("estrela", 36, -52, 12)]) + bal(-60, -150, "TOC!", 14, 8))


def q_picaretada():
    p = P("pesado_golpe", tool=(28, -34, 34), pega=14)
    return (fx([("arco", 4, -46, 100, -150, 30, 9)]) + capi(R_VOA, 146, -50, gira=-26) + tam(p)
            + fx([("estrela", 96, -4, 13), ("pedras", 98, 0), ("poeira", 96, 0, 1.0), ("racha", 96, 0, 1.0)])
            + seta(158, -90, 45) + bal(-40, -122, "CRÁC!", 18, 9))


def q_ancora_cai():
    p = P("queda", air=-96, lean=8, head=12, tool=(16, -46, 76), feet=[(-6, -6, 10), (8, -8, 0)], face="grito", free=None)
    return (capi(R_PARADO, 60) + tam(p) + GA.tracejado([(36, -54), (50, -10)]))


def q_ancora_crava():
    p = P("queda", air=-70, lean=8, head=12, tool=(16, -46, 80), feet=[(-6, -6, 10), (8, -8, 0)], face="grito", free=None)
    return (capi(R_CRAVA, 34) + tam(p) + fx([("estrela", 30, -54, 12), ("racha", 34, 0, 1.0), ("poeira", 34, 0, 0.9)])
            + bal(-60, -140, "PÁ-TUM!", 16, 10))


def q_formigueiro():
    p = P("pouso", lean=16, sq=0.86, dy=4, tool=(20, -30, 40), face="satisfeito", fx=[])
    return (capi(dict(R_APANHA, face="tonto"), 118) + formigueiro(100, s=1.1) + tam(p)
            + bal(130, -126, "PINICA!", 17, 11))


def q_linguada():
    p = P("parado", lean=10, face="grito", tool=(18, -46, 72))
    return (lingua(66, -60, 196, -50) + capi(R_APANHA, 208) + tam(p) + seta(170, -90, 180, 60)
            + bal(-40, -120, "SLURP!", 17, 12))


def q_fisgasobe():
    p = P("queda", air=-120, lean=-4, head=-10, tool=(8, -62, -72), feet=[(-7, -8, 20), (8, -10, 0)], face="esforco",
          look=(1, -2), free=None)
    bloco = '<rect x="10" y="-286" width="64" height="40" rx="4" fill="#c9a26a" stroke="#8f6434" stroke-width="3"/>'
    return (bloco + GA.tracejado([(-10, -40), (-6, -120)]) + tam(p) + seta(-30, -90, 90, 50) + bal(-74, -230, "FISGOU!", 17, 13))


def q_abraco_1():
    p = P("rapido", lean=14, tool=(-4, -40, 200), tool_back=True, free="f", hand_free=(30, -48), face="grito",
          feet=[(-12, 0, 10), (13, 0, 0)])
    return capi(R_APANHA, 46) + tam(p) + bal(40, -132, "ABRAÇO!", 17, 14)


def q_abraco_2():
    p = P("pesado_prep", lean=-24, sq=1.06, face="grito", tool=(-6, -50, 210))
    return (fx([("arco", -10, -70, 70, 10, -170, 8)]) + capi(R_VOA, -76, -100, flip=False, gira=40) + tam(p)
            + seta(-94, -136, 135, 40) + bal(40, -128, "VAI!", 16, 15))


# ---------------------------------------------------------------- os golpes
# (nome, entrada, número curto, texto, tempo [(nome, [(fase, ticks[, nome])])], quadros [(fn, legenda)], escala, x)
MATRIZ = [
    ("FISGADA → VARRIDA", "leve, leve (chão)", "20 + 24 t · 4 + 6% · lança 30°",
     "O bico da picareta fisga lá na frente (prende) e o cabo varre (lança). 10% em 2 acertos, mas de LONGE: "
     "alcance 66–146 px. Colado nele a Fisgada passa por cima (é a fraqueza dele).",
     [("Fisgada", [("prep", 6), ("ativo", 3), ("segura", 2)]), ("Varrida", [("prep", 6), ("ativo", 4), ("segura", 3), ("volta", 11)])],
     [(q_fisgada, "1 · TIC! fisga de longe"), (q_varrida, "2 · VAPT! varre")], 0.8, 60),
    ("ARCO ALTO", "leve + ▲ (chão)", "23 t · 6% · lança 80°",
     "A picareta passa por cima da cabeça, de trás para a frente: anti-aéreo comprido, pega até 2 blocos acima "
     "e 1 à frente.",
     [("", [("prep", 7), ("ativo", 4), ("segura", 2), ("volta", 10)])],
     [(q_arco, "TUNC! por cima")], 1.0, 190),
    ("VARRE-PÉ", "leve + ▼ (chão)", "21 t · 5% · levanta",
     "O cabo varre rente ao chão, de 30 a 150 px: tira o pé de quem está longe. Levanta (preso 14 t): dá tempo "
     "do Arco alto.",
     [("", [("prep", 6), ("ativo", 3), ("segura", 2), ("volta", 10)])],
     [(q_varrepe, "ZÁS! no pé")], 1.15, 150),
    ("INVESTIDA", "leve correndo", "25 t · 6% · lança 20°",
     "Corre com a picareta deitada como uma lança e estoca lá na frente, deslizando ~1 bloco. Pega até 150 px.",
     [("", [("prep", 5), ("ativo", 6, "ativo: desliza"), ("volta", 14)])],
     [(q_investida, "TCHUM! de lança")], 1.0, 140),
    ("MOINHO", "leve no ar", "20 t · 5% · 50° (prende)",
     "Gira a picareta em volta dele no ar: pega na frente e atrás, longe. A troca no ar de quem tem só 1 pulo.",
     [("", [("prep", 4), ("ativo", 6), ("segura", 2), ("volta", 8)])],
     [(q_moinho, "VRUM! gira no ar")], 1.0, 170),
    ("BICADA", "leve + ▼ no ar", "21 t · 6% · −60° → quica",
     "O bico da picareta desce na diagonal, à frente e embaixo: pega quem está embaixo sem ele cair em cima.",
     [("", [("prep", 5), ("ativo", 4), ("segura", 2), ("volta", 10)])],
     [(q_bicada, "TOC! de cima")], 1.0, 200),
    ("PICARETADA (e a Fincada)", "pesado (chão) · Fincada: pesado na segura da Fisgada",
     "48 t · 13% · lança 45°",
     "O POW dele: a picareta desce num arco enorme e crava a 3 blocos (60–190 px). Quebra o caixote. Errou: "
     "finca no chão (volta 30). Recarga 60 t. Fincada: preparo 10, 11% = 15% garantido.",
     [("", [("prep", 28), ("ativo", 4), ("segura", 4), ("volta", 12, "volta (errou: 30)")])],
     [(q_picaretada, "CRÁC! a 3 blocos")], 0.95, 130),
    ("ÂNCORA", "pesado no ar", "10 + 5 + 16 t · 12% · −75° → quica",
     "No ar, a picareta desce comprida, à frente e embaixo, e crava quem estiver até 2 blocos abaixo. Ele não "
     "despenca: fica no ar, preso à picareta, e desce devagar. Quebra o caixote que acertar.",
     [("", [("prep", 10), ("ativo", 5), ("segura", 4), ("volta", 16, "volta (errou: 24)")])],
     [(q_ancora_cai, "1 · a picareta desce"), (q_ancora_crava, "2 · PÁ-TUM! crava")], 0.78, 80),
]
KIT = [
    ("▼ FORMIGUEIRO", "especial + ▼", "12 + 12 t · 4% · prende 40 t · recarga 5 s",
     "Cava e deixa um formigueiro no chão, 1 bloco à frente (só 1 de cada vez, dura 6 s). Quem pisa leva 4% e "
     "fica preso 40 t pulando com as formigas. Todo mundo vê o formigueiro (caos legível).",
     [("", [("prep", 12, "cava"), ("volta", 12)])],
     [(q_formigueiro, "PINICA!")], 1.15, 120),
    ("► LINGUADA", "especial + ► (ou sem direção)", "8 + 10 + 16 t · 3% · puxa · recarga 3 s",
     "A língua sai reta até 4 blocos e PUXA o primeiro que pegar para a frente dele, a ~100 px: o ponto da "
     "Fisgada. Linguada → Fisgada → Varrida é garantido (3 acertos, o limite).",
     [("", [("prep", 8), ("ativo", 10, "a língua sai"), ("volta", 16, "puxa e volta")])],
     [(q_linguada, "SLURP! puxa de longe")], 0.95, 70),
    ("▲ FISGA E SOBE", "especial + ▲", "6 + 14 t · 5% no caminho · recarga 3 s",
     "Joga a picareta para cima (até 3 blocos, um pouco à frente): se fisgar uma beirada ou um bloco, ele se "
     "puxa até lá. Se não fisgar nada, sobe só 1,5 bloco. A volta ao mapa dele; bate em quem estiver no caminho.",
     [("", [("prep", 6), ("ativo", 14, "sobe pela picareta"), ("livre", 16, "solta")])],
     [(q_fisgasobe, "FISGOU! se puxa")], 0.72, 190),
    ("★ ABRAÇO (SUPER)", "barrinha cheia · leve + pesado juntos", "3 + 3 + 12% · arremessa 135° para trás",
     "Abre os braços e corre ~2 blocos: o primeiro que encontrar leva o ABRAÇO do tamanduá-bandeira (2 apertos "
     "de 3%) e é arremessado por cima da cabeça, para trás (12%, 1100 + 13). Só pega 1, mas não tem como esquivar "
     "depois de agarrado.",
     [("", [("prep", 10, "abre"), ("ativo", 20, "corre e agarra"), ("segura", 30, "2 apertos"), ("ativo", 10, "arremessa"),
            ("volta", 20)])],
     [(q_abraco_1, "1 · ABRAÇO!"), (q_abraco_2, "2 · arremessa para trás")], 0.85, 110),
]
FASE_COR, FASE_NOME = GA.FASE_COR, GA.FASE_NOME
ATRIB = [("Força", 3), ("Rapidez", 2), ("Alcance", 5), ("Peso", 3), ("Mobilidade", 2)]
MAPA = [("leve", ["Fisgada", "Arco alto", "Varre-pé", "Investida", "Moinho", "Bicada"]),
        ("pesado", ["Picaretada", "Picaretada", "Picaretada", "—", "Âncora", "Âncora"]),
        ("especial", ["Linguada", "Fisga e sobe", "Formigueiro", "—", "os mesmos", "—"])]
COLS = ["frente", "▲", "▼", "correndo", "no ar", "▼ no ar"]
FW, FH = 440, 300


def cartao(x, y, w, h, g, i):
    nome, entrada, num, texto, grupos, quadros_, k, ox = g
    lb = C.label
    b = [C.card(x, y, w, h)]
    if nome.startswith("★"):
        b.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="22" fill="none" stroke="{E.OURO}" stroke-width="6"/>')
    b.append(lb(x + 26, y + 46, nome, 28, INK, "start"))
    b.append(lb(x + 26, y + 76, entrada, 18, VERDE_T, "start"))
    n = len(quadros_)
    fw, fy = (FW - 10 * (n - 1)) / n, y + 94
    for j, (fn, leg) in enumerate(quadros_):
        fx_ = x + 26 + j * (fw + 10)
        cid = f"q{i}{j}"
        b.append(f'<rect x="{fx_:.0f}" y="{fy}" width="{fw:.0f}" height="{FH}" rx="14" fill="#ffffff" opacity="0.45"/>')
        b.append(f'<clipPath id="{cid}"><rect x="{fx_:.0f}" y="{fy}" width="{fw:.0f}" height="{FH}" rx="14"/></clipPath>')
        gy = fy + FH - 36
        ox_ = ox if n == 1 else (70 if j == 0 else 92)
        b.append(f'<g clip-path="url(#{cid})"><path d="M{fx_:.0f},{gy} h{fw:.0f}" stroke="#7fb8c4" stroke-width="4"/>'
                 f'<g transform="translate({fx_ + ox_:.0f},{gy}) scale({k})">{fn()}</g></g>')
        b.append(lb(fx_ + fw / 2, fy + FH - 10, leg, 17))
    rx = x + 26 + FW + 24
    rw = w - (rx - x) - 26
    b.append(lb(rx, y + 120, num, 19, TITULO, "start"))
    tot = sum(f[1] for _, fs in grupos for f in fs)
    b.append(GA.linha(rx, y + 168, grupos, min(16.0, (rw - 70) / tot)))
    b.append(C.text_block(rx, y + 250, textwrap.wrap(texto, 44), 17, INK, 1.42))
    return "".join(b)


def prancha():
    from papel import rough
    from svg import doc
    import piloto as P_
    V.usa("C")
    lb, card, tb = C.label, C.card, C.text_block
    W, cw, ch, gap = 1920, 920, 420, 20
    y_m = 590
    y_k = y_m + 4 * (ch + gap) + 70
    y_f = y_k + 2 * (ch + gap)
    H = y_f + 290
    b = [f'<rect width="{W}" height="{H}" fill="#a9e4ec"/>',
         lb(W / 2, 62, "TAMANDUÁ-BANDEIRA — os golpes (proposta)", 44),
         lb(W / 2, 100, "O LONGO ALCANCE: bate de longe e puxa quem foge; colado nele, perde. Mesmos botões, mesma "
            "matriz e mesma caixa 48×72 da capivara.", 22, TITULO, weight=500)]
    b.append(card(30, 130, 900, 400))
    b.append(lb(60, 174, "COMO ELE JOGA", 26, TITULO, "start"))
    for r, (nm, v) in enumerate(ATRIB):
        yy = 222 + r * 46
        b.append(lb(60, yy + 8, nm, 21, INK, "start"))
        for q in range(5):
            cx = 230 + q * 40
            b.append(f'<rect x="{cx}" y="{yy - 12}" width="32" height="24" rx="7" fill="{ELE if q < v else "#ffffff"}" '
                     f'opacity="{1 if q < v else 0.7}"/>')
        b.append(f'<rect x="{230 + 2 * 40 - 3}" y="{yy - 15}" width="38" height="30" rx="9" fill="none" stroke="{ROSA}" '
                 f'stroke-width="3" stroke-dasharray="5 3"/>')
    b.append(lb(60, 470, "rosa tracejado = capivara (3 em tudo)", 16, TITULO, "start", 500))
    b.append(tb(470, 222, ["• Corre 8,5 blocos/s (capivara 9).", "• 1 pulo no ar (igual à capivara).",
                           "• Peso normal: voa como a capivara.", "• ALCANCE: os golpes pegam de 66 a",
                           "  190 px; colado (< 60 px) quase", "  nada pega (só o Moinho e o Arco).",
                           "• Esquiva = se cobre com o rabo", "  (mesmos tempos de todos)."], 19, INK, 1.42))
    b.append(card(950, 130, 940, 400))
    b.append(lb(980, 174, "QUAL BOTÃO SOLTA O QUÊ", 26, TITULO, "start"))
    for c, nm in enumerate(COLS):
        b.append(lb(1110 + c * 128 + 60, 222, nm, 19, TITULO))
    for r, (bt, nomes) in enumerate(MAPA):
        yy = 262 + r * 74
        b.append(lb(980, yy + 30, bt, 21, INK, "start"))
        for c, nm in enumerate(nomes):
            cx = 1110 + c * 128
            esp = bt == "especial"
            b.append(f'<rect x="{cx}" y="{yy}" width="120" height="46" rx="12" fill="{"#fff3c4" if esp else "#ffffff"}" '
                     f'opacity="{0.5 if nm in ("—",) else 0.95}"/>')
            b.append(lb(cx + 60, yy + 29, nm, 15 if len(nm) > 9 else 17))
    b.append(tb(980, 492, ["★ SUPER Abraço: barrinha cheia + leve e pesado juntos (regras da barrinha iguais às da capivara)."],
                17, VERDE_T))
    b.append(lb(W / 2, y_m - 22, "OS 8 GOLPES DA MATRIZ (a versão dele de cada golpe da capivara)", 30, TITULO))
    for i, g in enumerate(MATRIZ):
        b.append(cartao(30 + (i % 2) * (cw + gap), y_m + (i // 2) * (ch + gap), cw, ch, g, i))
    b.append(lb(W / 2, y_k - 22, "O KIT (tema LÍNGUA E GARRA): botão ESPECIAL + direção (com recarga) e o SUPER", 30, TITULO))
    for i, g in enumerate(KIT):
        b.append(cartao(30 + (i % 2) * (cw + gap), y_k + (i // 2) * (ch + gap), cw, ch, g, 10 + i))
    b.append(card(30, y_f, 1200, 260))
    b.append(lb(60, y_f + 44, "COMBOS QUE O JOGADOR VAI DESCOBRIR", 24, VERDE_T, "start"))
    b.append(tb(60, y_f + 82, [
        "1. Fisgada → Varrida: 10% em 2 acertos, garantido, de longe (capivara: 11% em 3, de perto).",
        "2. Fisgada → Fincada: 15%, garantido, gasta o pesado.",
        "3. Linguada → Fisgada → Varrida: puxa quem foge e emenda (3 acertos garantidos, o limite).",
        "4. Varre-pé → Arco alto → pulo → Moinho: começa garantido; no ar é leitura.",
        "Proteções da bíblia valem igual: no máximo 3 acertos garantidos seguidos."], 19, INK, 1.48))
    b.append(card(1250, y_f, 640, 260))
    b.append(lb(1280, y_f + 44, "MUDEI DO ELENCO", 24, TITULO, "start"))
    b.append(tb(1280, y_f + 82, [
        "• Fisgada 6/3/2/9 e Picaretada 28/4/4/12",
        "  · 13% · 3 blocos: iguais ao elenco.",
        "• Sequência de 2 (Fisgada → Varrida).",
        "• Kit = as ideias do elenco (Formigueiro,",
        "  Linguada, fisga a beirada, Abraço)."], 19, INK, 1.48))
    V.usa("atual")
    defs = rough(seed=8, scale=0.7, freq=0.08) + V.filtros(C.PLAYER) + (
        f'<style>@font-face{{font-family:"Fredoka";src:url(data:font/woff2;base64,{P_.FONTE}) format("woff2");}}</style>')
    return doc(W, H, f'<g filter="url(#rough)">{"".join(b)}</g>', defs), W, H


def quadros():
    from papel import rough
    from svg import doc
    import piloto as P_
    V.usa("C")
    todos = [q for g in MATRIZ + KIT for q in g[5]]
    cols, cw, ch = 5, 380, 340
    W, H = cols * cw, ((len(todos) + cols - 1) // cols) * ch
    b = [f'<rect width="{W}" height="{H}" fill="#a9e4ec"/>']
    for i, (fn, leg) in enumerate(todos):
        x, y = (i % cols) * cw, (i // cols) * ch
        b.append(f'<path d="M{x + 10},{y + 290} H{x + cw - 10}" stroke="#7fb8c4" stroke-width="3"/>')
        b.append(f'<g transform="translate({x + 170},{y + 290}) scale(1.2)">{fn()}</g>')
        b.append(C.label(x + cw / 2, y + 325, leg, 16))
    V.usa("atual")
    defs = rough(seed=8, scale=0.7, freq=0.08) + V.filtros(C.PLAYER) + (
        f'<style>@font-face{{font-family:"Fredoka";src:url(data:font/woff2;base64,{P_.FONTE}) format("woff2");}}</style>')
    return doc(W, H, "".join(b), defs), W, H


if __name__ == "__main__":
    from svg import queue, render_all
    if "quadros" in sys.argv[1:]:
        svg, W, H = quadros()
        t = os.environ.get("TAMANDUA_QUADROS", f"{C.OUT}/golpes_tamandua_quadros")
        queue(svg, t + ".svg", t + ".png", W, H, 1)
    else:
        svg, W, H = prancha()
        queue(svg, f"{C.SRC}/golpes_tamandua.svg", f"{C.OUT}/golpes_tamandua.png", W, H, 1)
    print("prancha:", render_all())
