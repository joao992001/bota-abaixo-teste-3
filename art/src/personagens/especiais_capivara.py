"""Especiais da capivara: prancha de COREOGRAFIA dos 4 (proposta para aprovação, 2026-12-17).

Pedido do usuário (docs/PASSAGEM_CAPIVARA.md §0.1): redefinir a arte, a animação e a coreografia do Tchibum, do
Redemoinho, do Gêiser e do SUPER Marretão como nos golpes normais: corpo inteiro (pé, quadril, cabeça, pulinho),
rastro de giz, balão com a palavra e efeitos em papel e giz (design C). Esta prancha é o 1º passo (como a
`corpo_prancha.png` dos golpes normais): de onde cada especial sai, como o corpo se move, como ele se liga aos outros
golpes. Depois do "sim": um especial por vez, prancha de chaves tick a tick → jogo → vídeo.

O ANTES é o desenho do vídeo do kit (kit_anim.py), que é o que o jogo mostra hoje.
Não mudam: dano, recarga, alcance, botões e tempos (data/bichos/capivara.json › golpes e regras_golpe.esp).

Uso: python3 art/src/personagens/especiais_capivara.py → art/out/arena/especiais_prancha.png
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import kit_anim as KT  # noqa: E402  (antes de tudo: troca P.corpo pelo corpo do kit, que sabe _sub e _gig)
import capivara as C  # noqa: E402
import combo_capivara as CC  # noqa: E402
import corpo_capivara as CB  # noqa: E402
import especial as E  # noqa: E402
import gancho_capivara as GC  # noqa: E402
import piloto as P  # noqa: E402
import visual as V  # noqa: E402

ROOT = C.ROOT
K = CB.K
AZUL, VERDE = C.PLAYER[0], C.PLAYER[1]
AGUA, AGUA_D, AGUA_L = E.AGUA, E.AGUA_D, E.AGUA_L
CREME, INK = V.CREME, C.INK
OURO = "#ffd84a"


def _dados():
    import json
    d = json.load(open(os.path.join(ROOT, "data/bichos/capivara.json"), encoding="utf-8"))
    return d["golpes"], d["regras_golpe"]["esp"]


GOLPES, REGRA = _dados()


# ---------------------------------------------------------------- desenho
def fig(p, x, y, k, op=1.0, col=AZUL, face=1):
    """O corpo (com _sub = só a cabeça fora d'água e _gig = marreta gigante, do kit) como adesivo de papel."""
    q = {kk: v for kk, v in p.items() if kk in ("_sub", "_gig", "_u") or not kk.startswith("_")}
    q.pop("fx", None)
    o = f' opacity="{op:.2f}"' if op < 1 else ""
    return f'<g filter="url(#adesivo)"{o}>{P.corpo(q, col, x, y, k, face)}</g>'


def rival(p, x, y, k, op=0.5):
    """O rival (verde, de frente para ela), apagado como nas pranchas dos golpes normais."""
    return fig(p, x, y, k, op=op, col=VERDE, face=-1)


def no_local(x, y, k, conteudo, face=1):
    return f'<g transform="translate({x:.1f},{y:.1f}) scale({k * face:.3f},{k:.3f})">{conteudo}</g>'


def papel(conteudo):
    """Efeito como recorte de papel colado (borda creme + sombra), o mesmo adesivo do corpo."""
    return f'<g filter="url(#adesivo)">{conteudo}</g>'


def gota(x, y, s, rot, cor=AGUA):
    return (f'<path d="M0,{-s * 1.6:.1f} Q{s:.1f},0 0,{s:.1f} Q{-s:.1f},0 0,{-s * 1.6:.1f} Z" fill="{cor}" '
            f'transform="translate({x:.1f},{y:.1f}) rotate({rot:.0f})"/>')


def gotas(cx, cy, n, r0, r1, a0, a1, seed, s0=2.2, s1=4.0, cor=AGUA):
    rnd = random.Random(seed)
    o = ""
    for i in range(n):
        a = math.radians(a0 + (a1 - a0) * (i + rnd.uniform(0.15, 0.85)) / n)
        r = rnd.uniform(r0, r1)
        o += gota(cx + math.cos(a) * r, cy + math.sin(a) * r, rnd.uniform(s0, s1), math.degrees(a) + 90, cor)
    return o


def giz(d, w=2.4, op=0.95, cor=CREME, dash=None):
    """Traço de giz (creme, ponta redonda)."""
    da = f' stroke-dasharray="{dash}"' if dash else ""
    return (f'<path d="{d}" stroke="{cor}" stroke-width="{w}" fill="none" stroke-linecap="round" '
            f'stroke-linejoin="round" opacity="{op}"{da}/>')


def poca(cx, rx, ry=None, ferve=False, seed=1):
    """A poça: elipse de papel azul com a borda escura embaixo e o brilho de giz; ferve = bolhas (Gêiser)."""
    ry = ry or rx * 0.26
    o = (f'<ellipse cx="{cx}" cy="1.5" rx="{rx}" ry="{ry}" fill="{AGUA_D}"/>'
         f'<ellipse cx="{cx}" cy="0" rx="{rx * 0.93:.1f}" ry="{ry * 0.78:.1f}" fill="{AGUA}"/>')
    o = papel(o)
    o += giz(f"M{cx - rx * 0.6:.1f},{-ry * 0.2:.1f} Q{cx - rx * 0.25:.1f},{-ry * 0.62:.1f} {cx + rx * 0.12:.1f},"
             f"{-ry * 0.34:.1f}", 2.0, 0.9)
    if ferve:
        rnd = random.Random(seed)
        for i in range(7):
            bx = cx + rnd.uniform(-0.7, 0.7) * rx
            by = -rnd.uniform(4, 26)
            r = rnd.uniform(2.2, 4.6)
            o += f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="{r:.1f}" fill="none" stroke="{CREME}" stroke-width="1.8"/>'
    return o


def coroa(cx, k=1.0, seed=3):
    """A coroa do mergulho: um respingo em forma de coroa (papel) + gotas voando."""
    pts = []
    n = 9
    for i in range(n + 1):
        u = i / n
        x = cx + (u - 0.5) * 70
        y = -(22 + 16 * math.sin(math.pi * u)) if i % 2 else -6
        pts.append((x, y))
    d = f"M{cx - 38},2 " + " ".join(f"L{x:.1f},{y:.1f}" for x, y in pts) + f" L{cx + 38},2 Z"
    o = papel(f'<path d="{d}" fill="{AGUA}"/>')
    o += gotas(cx, -26, 9, 18, 40, -160, -20, seed)
    return o


def ondas(cx, sentido=1, n=3):
    """Esteira de quem nada escondida: arcos de giz atrás da cabeça + bolhas."""
    o = ""
    for i in range(n):
        x = cx - sentido * (16 + 15 * i)
        h = 9 - 2 * i
        o += giz(f"M{x:.1f},-1 Q{x - sentido * 6:.1f},{-h:.1f} {x - sentido * 12:.1f},-1", 2.2 - 0.4 * i, 0.9 - 0.2 * i)
    for i, (bx, by, r) in enumerate([(cx - sentido * 22, -16, 3.4), (cx - sentido * 34, -24, 2.6),
                                     (cx - sentido * 12, -28, 2.2)]):
        o += f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="{r}" fill="none" stroke="{CREME}" stroke-width="1.7"/>'
    return o


def coluna(cx, base, topo, w0=30.0, w1=22.0, seed=5, quebra=0.0):
    """Coluna d'água de papel (Gêiser/estouro do Tchibum): mais larga embaixo, bordas onduladas, riscos de giz
    subindo e espuma creme em cima. quebra = parte de baixo que já virou gotas (0–1)."""
    rnd = random.Random(seed)
    y0 = base - (base - topo) * quebra
    L, R = [], []
    n = 10
    for i in range(n + 1):
        u = i / n
        y = y0 + (topo - y0) * u
        w = (w0 + (w1 - w0) * u) / 2 + 2.6 * math.sin(u * 9 + seed)
        L.append((cx - w, y))
        R.append((cx + w + 1.5 * math.sin(u * 7 + seed), y))
    d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in L) + " L" + " L".join(f"{x:.1f},{y:.1f}" for x, y in R[::-1]) + " Z"
    o = papel(f'<path d="{d}" fill="{AGUA}"/>'
              f'<path d="M{cx - w1 * 0.18:.1f},{topo + 4:.1f} L{cx - w0 * 0.2:.1f},{y0:.1f} L{cx + w0 * 0.05:.1f},{y0:.1f} '
              f'L{cx + w1 * 0.02:.1f},{topo + 4:.1f} Z" fill="{AGUA_L}" opacity="0.8"/>')
    for j in range(3):                                # riscos de giz subindo
        xx = cx + (j - 1) * w0 * 0.22
        ya = y0 - (y0 - topo) * (0.15 + 0.2 * j)
        o += giz(f"M{xx:.1f},{ya:.1f} L{xx + 1:.1f},{ya - 18:.1f}", 2.0, 0.85)
    espuma = "".join(f'<circle cx="{cx + dx:.1f}" cy="{topo + dy:.1f}" r="{r:.1f}" fill="{CREME}"/>'
                     for dx, dy, r in ((-w1 * 0.4, 2, 7), (0, -2, 8.5), (w1 * 0.42, 1, 6.5), (-w1 * 0.1, 4, 6)))
    o += papel(espuma)
    o += gotas(cx, topo, 8, 10, 30, -170, -10, seed + 1)
    if quebra > 0:
        o += gotas(cx, base - 10, 7, 4, 26, -120, -60, seed + 2, cor=AGUA)
    return o


def redemoinho_giz(cx, cy, rx, ry, volta=0.85, w=13.0, frente=None):
    """O rastro do giro (o "redemoinho oval" do rastro ARCO aprovado): uma faixa de giz creme em volta do corpo,
    grossa na cabeça da marreta e fina no rabo. frente = só a metade da frente (True) ou de trás (False)."""
    o = ""
    n = 30
    for j in range(n):
        u0, u1 = j / n, (j + 1) / n
        th0, th1 = math.tau * volta * u0, math.tau * volta * u1
        s = math.sin((th0 + th1) / 2)
        if frente is not None and (s > 0) != frente:
            continue
        x0, y0 = cx + rx * math.cos(th0), cy + ry * math.sin(th0)
        x1, y1 = cx + rx * math.cos(th1), cy + ry * math.sin(th1)
        q = u1
        o += (f'<path d="M{x0:.1f},{y0:.1f} L{x1:.1f},{y1:.1f}" stroke="{CREME}" stroke-width="{2 + w * q:.1f}" '
              f'stroke-linecap="round" opacity="{0.35 + 0.6 * q:.2f}"/>')
    return o


def arco_giz(cx, cy, r, a0, a1, w=16.0, n=36):
    """O rastro ARCO aprovado (rastro_prancha.png): meia-lua de giz creme do lado de fora da volta da marreta, fina no
    rabo (a0) e larga na ponta (a1), borda de fora nítida e o miolo sumindo para dentro; sombra fraca de tinta."""
    ext, mei, inn = [], [], []
    for i in range(n + 1):
        u = i / n
        a = math.radians(a0 + (a1 - a0) * u)
        prof = u ** 0.45 * (1 - 0.6 * max(0.0, (u - 0.85) / 0.15))
        for lista, rr in ((inn, r), (mei, r + w * prof * 0.35), (ext, r + w * prof)):
            lista.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    def pl(a_, b_, dx=0.0, dy=0.0):
        return " ".join(f"{x + dx:.1f},{y + dy:.1f}" for x, y in a_ + b_[::-1])
    return (f'<polygon points="{pl(ext, mei, 2, 3)}" fill="{INK}" opacity="0.16"/>'
            f'<polygon points="{pl(mei, inn)}" fill="{CREME}" opacity="0.45"/>'
            f'<polygon points="{pl(ext, mei)}" fill="{CREME}" opacity="0.95"/>')


def riscos_sobe(cx, y0, h=60):
    """Subindo rápido: riscos de giz dos dois lados (como os da esquiva, na vertical)."""
    o = ""
    for dx, dy, l in ((-30, 0, 34), (-40, 18, 24), (30, 8, 30), (40, 26, 22)):
        o += giz(f"M{cx + dx},{y0 + dy} L{cx + dx},{y0 + dy + l}", 2.6, 0.9)
    return o


def lamina(x0, x1):
    """A lâmina d'água em que ela desliza: uma tira de papel azul rente ao chão + riscos de giz."""
    o = papel(f'<path d="M{x0},1 Q{(x0 + x1) / 2},{-7} {x1},1 Q{(x0 + x1) / 2},4 {x0},1 Z" fill="{AGUA}"/>')
    o += giz(f"M{x0 + 10},-1 L{x0 + 34},-2", 2.0, 0.9) + giz(f"M{x1 - 40},-1 L{x1 - 18},-1", 2.0, 0.7)
    return o


def zona(x0, x1):
    """A área do Marretão no chão: tira de papel com listras de giz amarelo e tinta (como fita de obra)."""
    w = x1 - x0
    o = f'<rect x="{x0}" y="-3" width="{w}" height="9" rx="2" fill="{OURO}"/>'
    i = 0
    x = x0 + 2
    while x < x1 - 6:
        o += f'<path d="M{x},6 L{x + 6},-3 L{x + 13},-3 L{x + 7},6 Z" fill="{INK}" opacity="0.85"/>'
        x += 16
        i += 1
    return papel(o) + giz(f"M{x1 + 4},-14 L{x1 + 4},4", 2.4, 0.95)


def racha(cx, seed=7):
    """KABUM: o chão racha (riscos de tinta abrindo) e lascas de papel voam."""
    rnd = random.Random(seed)
    o = ""
    for a, l in ((-170, 46), (-150, 30), (-20, 52), (-35, 34), (-95, 18)):
        r = math.radians(a)
        x1, y1 = cx + l * math.cos(r), 6 - l * 0.12 * abs(math.sin(r))
        mx = (cx + x1) / 2 + rnd.uniform(-4, 4)
        o += (f'<path d="M{cx},3 L{mx:.1f},{4 + rnd.uniform(-2, 2):.1f} L{x1:.1f},{y1 + 2:.1f}" stroke="{INK}" '
              f'stroke-width="2.4" fill="none" stroke-linecap="round" opacity="0.8"/>')
    lascas = ""
    for i in range(8):
        a = math.radians(rnd.uniform(-160, -20))
        r = rnd.uniform(26, 62)
        x, y = cx + math.cos(a) * r, -6 + math.sin(a) * r * 0.8
        s = rnd.uniform(3.5, 6.5)
        lascas += (f'<path d="M{-s},{-s * 0.6} L{s * 0.8},{-s} L{s},{s * 0.5} L{-s * 0.6},{s} Z" fill="#d9c7a6" '
                   f'transform="translate({x:.1f},{y:.1f}) rotate({rnd.uniform(0, 180):.0f})"/>')
    return o + papel(lascas)


def poeira(x, lado=1.0, n=3):
    import apanha_capivara as AP
    return AP.poeira(x, 0, 1.0, lado, n)


def suor(x, y):
    return "".join(gota(x + dx, y + dy, 2.6, r, "#ffffff") for dx, dy, r in ((0, 0, -20), (9, 6, 10), (-6, 9, -35)))


def pof(cx, cy):
    """O 'pof' da marreta desinchando: nuvenzinha de papel creme."""
    o = "".join(f'<circle cx="{cx + dx}" cy="{cy + dy}" r="{r}" fill="{CREME}"/>'
                for dx, dy, r in ((-10, 2, 9), (2, -4, 11), (13, 3, 8), (0, 8, 8)))
    return papel(o)


def tontura(cx, cy):
    """Tonta depois de girar: uma espiral de giz em cima da cabeça."""
    d = "M" + " L".join(f"{cx + (3 + 2.2 * t) * math.cos(t * 1.9):.1f},{cy + (3 + 2.2 * t) * math.sin(t * 1.9) * 0.45:.1f}"
                        for t in [i * 0.25 for i in range(24)])
    return giz(d, 2.2, 0.95)


def balao(x, y, txt, R=28, seed=1):
    return E.balao(x, y, txt, R, AZUL, seed=seed, k_txt=0.5)


def seta(x0, y0, x1, y1, cor=INK, w=3.0, op=0.6, dash=None):
    a = math.atan2(y1 - y0, x1 - x0)
    h = 10
    da = f' stroke-dasharray="{dash}"' if dash else ""
    return (f'<path d="M{x0:.1f},{y0:.1f} L{x1:.1f},{y1:.1f}" stroke="{cor}" stroke-width="{w}" fill="none" '
            f'stroke-linecap="round" opacity="{op}"{da}/>'
            f'<path d="M{x1 + h * math.cos(a + 2.6):.1f},{y1 + h * math.sin(a + 2.6):.1f} L{x1:.1f},{y1:.1f} '
            f'L{x1 + h * math.cos(a - 2.6):.1f},{y1 + h * math.sin(a - 2.6):.1f}" stroke="{cor}" stroke-width="{w}" '
            f'fill="none" stroke-linecap="round" stroke-linejoin="round" opacity="{op}"/>')


# ---------------------------------------------------------------- os rivais
RIV_PARADO = dict(C.POSES["parado"])
RIV_VOA = dict(C.POSES["queda"], face="apanha", air=0)
RIV_ENCOLHE = dict(C.POSES["parado"], face="apanha", lean=-12, sq=0.9, dy=3)


# ---------------------------------------------------------------- AGORA: as chaves de cada especial
def tchibum():
    """▼ TCHIBUM: agacha de mergulhador → pula de cabeça → TCHIBUM na poça → nada escondida (só o capacete) →
    ESTOURA por baixo do rival em cima da coluna d'água → no alto sacode a água → pousa."""
    ks = []
    # 0 agacha de mergulhador: o peso vai para trás, a marreta vai para trás e para baixo, as orelhas grudam
    ks.append(("agacha", K(0, 26, 4, 10, 0.78, 14, 22, (-14, 0, 10), (13, 0, 0), "brilho", 24, mao=(-12, 0), a=206,
                         tool_back=True), []))
    # 1 pula de cabeça: o corpo inteiro gira para a frente, a marreta vai na frente como a ponta de um mergulho
    ks.append(("pula de cabeça", K(0, 6, 0, -2, 1.16, 0, -6, (-18, -12, 70), (-8, -18, 80), "grito", -30, mao=(10, -16),
                                   a=-70, air=-52, spin=58, spin_c=(0, -36)), ["arco_mergulho"]))
    # 2 TCHIBUM: entra de cabeça na poça (metade de baixo some)
    ks.append(("TCHIBUM!", K(0, 4, 0, -2, 1.18, 0, -4, (-6, -10, 60), (4, -16, 70), "grito", -34, mao=(8, -16), a=-82,
                             air=-30, spin=150, spin_c=(0, -36)), ["clip", "coroa"]))
    # 3 nada escondida: só o capacete e os olhos fora d'água; a poça anda
    ks.append(("nada escondida", {"_sub": True, "_u": 3, "face": "brilho"}, ["poca_anda"]))
    # 4 ESTOURA: sobe esticada em cima da coluna, marreta para cima, por baixo do rival
    ks.append(("ESTOURA", K(0, -2, 0, -4, 1.24, -4, -12, (-4, -2, 14), (4, -2, -12), "grito", -34, mao=(4, -20),
                            a=-92, air=-70, ombro=(0, -4), pescoco=(0, -2), helmet_dy=-4), ["coluna_est", "riscos_sobe", "rival_alto"]))
    # 5 no alto sacode a água: encolhe, a marreta passa por trás da cabeça
    ks.append(("sacode", K(0, 4, 0, -2, 0.94, 6, 8, (-6, -12, 20), (8, -14, -10), "satisfeito", 30, mao=(-4, -16),
                           a=-128, air=-56, tool_back=True), ["sacode"]))
    # 6 pousa amassando
    ks.append(("pousa", K(0, 12, 2, 7, 0.82, 6, 12, (-14, 0, 0), (14, 0, 0), "satisfeito", 20, mao=(15, 4), a=22),
               ["poeira", "pingos"]))
    return ks


def redemoinho():
    """► REDEMOINHO: torce o quadril com a marreta atrás → pião em cima da lâmina d'água (vira de costas a cada meia
    volta) → TUM, TUM (prende e arrasta) → PLAFT! (lança) → escorrega freando → tonta, se acerta."""
    ks = []
    ks.append(("torce", K(0, -10, -3, 6, 0.88, -14, -8, (-15, 0, 0), (17, 0, 0), "forca", 22, mao=(-10, 4), a=192,
                        tool_back=True), []))
    ks.append(("pião", K(0, 6, 0, 2, 0.98, 2, 4, (-8, -12, 26), (12, 0, -6), "grito", -24, mao=(18, -2), a=-4,
                       solta=(-12, 2)), ["giro", "lamina"]))
    ks.append(("de costas", K(0, 8, 0, 1, 1.02, 2, 6, (-6, -10, 16), (10, 0, 4), "grito", 20, mao=(16, -4), a=-6,
                            flip=-1, tool_sx=0.4), ["giro", "lamina"]))
    ks.append(("TUM! TUM!", K(0, 14, 4, 3, 0.92, 6, 8, (-10, -8, 18), (16, 0, 0), "grito", -20, mao=(18, -2), a=-2,
                            solta=(-14, 2)), ["giro", "lamina", "rival_preso", "tum"]))
    ks.append(("PLAFT!", K(0, 22, 6, 2, 0.9, 10, 14, (-14, -16, 44), (18, 0, 0), "grito", -16, mao=(17, -8), a=-34,
                         solta=(-14, -2)), ["giro_meio", "lamina", "rival_voa30", "plaft"]))
    ks.append(("escorrega", K(0, -14, -3, 5, 0.9, -10, -12, (-8, 0, 0), (24, 0, -16), "susto", 28, mao=(14, 4), a=34),
               ["spray", "lamina_fim"]))
    ks.append(("tonta", K(0, 4, 0, 2, 0.96, 2, 10, (-10, 0, 4), (12, 0, 0), "tonto", 10, mao=(14, 6), a=24),
               ["tontura"]))
    return ks


def geiser():
    """▲ GÊISER: crava a marreta e agacha fundo (a poça ferve) → XUÁ!: o jato dispara e ela sobe esticada em cima
    dele, a marreta para cima → sobe → no alto encolhe (pronta para emendar) → o Meteoro (leve ▼) ou cai livre."""
    ks = []
    ks.append(("agacha · ferve", K(0, 14, 3, 11, 0.74, 8, 14, (-14, 0, 0), (14, 0, 0), "forca", -22,
                                   chao=(80, 0, 0.6), solta=(10, 4)), ["poca_ferve"]))
    ks.append(("XUÁ!", K(0, -2, 0, -4, 1.26, -4, -14, (-4, -2, 12), (4, -2, -12), "grito", -34, mao=(4, -20), a=-92,
                         air=-60, ombro=(0, -4), pescoco=(0, -2), helmet_dy=-4), ["jato", "rival_voa80", "xua", "riscos_sobe"]))
    ks.append(("sobe", K(0, 2, 0, -3, 1.18, 0, -8, (-5, -4, 16), (4, -4, -10), "grito", -26, mao=(6, -19), a=-88,
                         air=-112), ["jato_quebra"]))
    ks.append(("no alto · encolhe", K(0, -2, 0, -2, 1.0, 2, -2, (-7, -12, 24), (10, -14, -12), "esforco", 8,
                                      mao=(10, -10), a=-50, air=-132), ["riscos_sobe"]))
    import meteoro_capivara as MT
    ks.append(("METEORO (leve ▼)", dict(MT.poses()[6], air=-70), ["arco_meteoro"]))
    ks.append(("ou cai livre", dict(C.POSES["queda"], air=-40), []))
    return ks


def marretao():
    """★ MARRETÃO: SUPER! planta os pés (o chão mostra a área) → puxa a marreta por trás (ela começa a inchar) →
    INCHA: arqueada na ponta dos pés, a marreta gigante atrás (NÃO PARA!) → pula com ela → KABUM!: cai com o corpo
    todo, o chão racha → presa, sua → pof: a marreta desincha."""
    ks = []
    ks.append(("SUPER!", K(0, 8, 2, 7, 0.86, 4, 8, (-17, 0, 0), (17, 0, 0), "brilho", 10, chao=(40, 0, 0.8)),
               ["zona"]))
    ks.append(("puxa", K(0, -10, -3, 1, 1.08, -14, -14, (-16, 0, 0), (15, 0, 0), "forca", -12, mao=(-2, -18), a=-112,
                         tool_back=True, _gig=1.5), ["zona"]))
    ks.append(("INCHA", K(0, -18, -4, -2, 1.14, -22, -24, (-17, -3, 12), (13, -3, -10), "grito", -22, mao=(-6, -18),
                          a=-142, tool_back=True, _gig=2.4), ["zona", "nao_para"]))
    ks.append(("pula", K(0, 10, 0, -3, 1.1, 0, 4, (-10, -12, 30), (10, -12, 22), "grito", -26, mao=(10, -17), a=-58,
                         air=-20, _gig=2.4), ["zona"]))
    ks.append(("KABUM!", K(0, 30, 8, 12, 0.72, 16, 24, (-15, 0, 14), (21, 0, 0), "grito", -2, chao=(24, 0, 0.9),
                           _gig=2.4), ["arco_kabum", "racha", "rival_voa45", "kabum"]))
    ks.append(("presa · sua", K(0, 26, 6, 10, 0.78, 14, 22, (-15, 0, 14), (19, 0, 0), "esforco", 22,
                                chao=(24, 0, 0.9), _gig=2.2), ["racha_fica", "suor"]))
    ks.append(("pof!", K(0, 10, 2, 4, 0.92, 6, 12, (-12, 0, 4), (14, 0, 0), "satisfeito", 16, chao=(36, 0, 0.7)),
               ["pof"]))
    return ks


# ---------------------------------------------------------------- ANTES: o desenho do vídeo do kit (o jogo hoje)
def antes(nome):
    if nome == "tchibum":
        return [dict(KT.chaves(KT.TCH_PREP, 9)), {"_sub": True, "_u": 3, "face": "brilho"}, dict(KT.chaves(KT.TCH_EST, 3))]
    if nome == "redemoinho":
        return [dict(KT.chaves(KT.RED_PREP, 5)), dict(KT.pose_gira(2)), dict(KT.pose_gira(4))]
    if nome == "geiser":
        return [dict(KT.chaves(KT.GEI_PREP, 4)), dict(KT.chaves(KT.GEI_SOBE, 0), air=-40)]
    return [dict(KT.chaves(KT.MAR_PREP, 23), _gig=2.4), dict(KT.chaves(KT.MAR_ATIVO, 3), _gig=2.4)]


# ---------------------------------------------------------------- efeitos de cada chave (coordenadas do bicho, k=1)
def fx_atras(tags, p):
    o = ""
    air = p.get("air", 0) if isinstance(p, dict) else 0
    if "coroa" in tags:
        o += poca(0, 46)
    if "poca_anda" in tags:
        o += poca(0, 40) + seta(28, -36, 62, -36, op=0.5, w=2.6)
    if "poca_ferve" in tags:
        o += poca(4, 44, ferve=True)
    if "coluna_est" in tags:
        o += poca(0, 40) + coluna(0, 0, air + 4, 34, 24, seed=5)
    if "jato" in tags:
        o += poca(0, 42) + coluna(0, 0, air + 4, 40, 26, seed=8)
        o += gotas(0, -10, 10, 20, 52, -175, -5, 21)
    if "jato_quebra" in tags:
        o += poca(0, 34) + coluna(0, 0, air + 4, 30, 20, seed=9, quebra=0.55)
    if "giro" in tags:
        o += redemoinho_giz(4, -40, 58, 16, 0.85, frente=False)
    if "giro_meio" in tags:
        o += redemoinho_giz(4, -40, 58, 16, 0.55, frente=False)
    if "lamina" in tags:
        o += lamina(-70, 60)
    if "lamina_fim" in tags:
        o += lamina(-80, 30)
    if "arco_mergulho" in tags:
        o += arco_giz(4, -92, 48, -200, -10, 16)
    if "arco_kabum" in tags:
        o += arco_giz(18, -44, 74, -150, 8, 22)
    if "arco_meteoro" in tags:
        o += arco_giz(10, air - 40, 46, -160, 60, 16)
    if "zona" in tags:
        o += zona(22, 22 + REGRA["marretao"]["alcance"] * 0.55)
    if "racha" in tags or "racha_fica" in tags:
        o += racha(70 if "racha" in tags else 66, seed=11)
    return o


def fx_frente(tags, p, x, y, k):
    """Efeitos por cima do corpo (no espaço da prancha)."""
    o = ""
    loc = []
    if "coroa" in tags:
        loc.append(coroa(0))
    if "poca_anda" in tags:
        loc.append(ondas(-8))
    if "giro" in tags:
        loc.append(redemoinho_giz(4, -40, 58, 16, 0.85, frente=True))
    if "giro_meio" in tags:
        loc.append(redemoinho_giz(4, -40, 58, 16, 0.55, frente=True))
    if "sacode" in tags:
        loc.append(gotas(2, -90, 12, 26, 46, -200, 20, 31))
    if "pingos" in tags:
        loc.append(gotas(0, -50, 5, 22, 34, -150, -30, 41, 1.8, 3.0))
    if "poeira" in tags:
        loc.append(poeira(-16, -1, 2) + poeira(18, 1, 2))
    if "spray" in tags:
        loc.append(gotas(36, -6, 10, 6, 30, -170, -100, 51) + poeira(30, 1, 2))
    if "riscos_sobe" in tags:
        loc.append(riscos_sobe(0, air - 70 if (air := p.get("air", 0)) else -70))
    if "tontura" in tags:
        loc.append(tontura(8, -98))
    if "suor" in tags:
        loc.append(suor(24, -76))
    if "pof" in tags:
        loc.append(pof(62, -20))
    if "nao_para" in tags:
        loc.append(E.txt(4, -132, "NÃO PARA!", 11, "#d42035"))
    o += no_local(x, y, k, "".join(loc))
    if "tum" in tags:
        o += balao(x + 92 * k, y - 82 * k, "TUM!", 24, seed=3)
    if "plaft" in tags:
        o += balao(x + 86 * k, y - 96 * k, "PLAFT!", 26, seed=4)
    if "xua" in tags:
        o += balao(x + 58 * k, y - 150 * k, "XUÁ!", 26, seed=5)
    if "kabum" in tags:
        o += balao(x + 112 * k, y - 70 * k, "KABUM!", 34, seed=6)
    if "coroa" in tags:
        o += balao(x + 50 * k, y - 66 * k, "TCHIBUM!", 30, seed=7)
    return o


def rivais(tags, x, y, k):
    o = ""
    if "rival_preso" in tags:
        o += rival(RIV_ENCOLHE, x + 70 * k, y, k)
    if "rival_voa30" in tags:
        o += rival(dict(RIV_VOA, air=-30, spin=-20), x + 104 * k, y, k)
    if "rival_voa80" in tags:
        o += rival(dict(RIV_VOA, air=-96, spin=-16), x + 84 * k, y, k)
    if "rival_alto" in tags:
        o += rival(dict(RIV_VOA, air=-160, spin=-14), x + 34 * k, y, k)
    if "rival_voa45" in tags:
        o += rival(dict(RIV_VOA, air=-60, spin=-30), x + 150 * k, y, k)
    return o


def chave(nome, p, tags, x, y, k, cid):
    """Uma chave: efeitos de trás, rival, o corpo, efeitos da frente."""
    o = no_local(x, y, k, fx_atras(tags, p))
    o += rivais(tags, x, y, k)
    corpo = fig(p, x, y, k)
    if "clip" in tags:                       # entrando na poça: some do chão para baixo
        corpo = f'<g clip-path="url(#{cid})">{corpo}</g>'
    o += corpo
    if nome == "estoura":
        pass
    o += fx_frente(tags, p, x, y, k)
    return o


# ---------------------------------------------------------------- prancha
CARTAS = [
    ("tchibum", "▼ TCHIBUM · especial ▼", "PULA DE CABEÇA, NADA ESCONDIDA E ESTOURA POR BAIXO", tchibum,
     ["agacha como mergulhador e pula", "de cabeça: o corpo inteiro gira", "e a marreta vai na frente;",
      "TCHIBUM na poça; nada só com o", "capacete de fora; estoura por", "baixo em cima da coluna d'água;",
      "sacode a água no alto e pousa"],
     "hoje: pula 10 · escondida até 40 (anda 5 px/t) · estoura 4 · volta 20 · 8% · lança 85° · recarga 4 s", 430),
    ("redemoinho", "► REDEMOINHO · especial ► ou sem direção", "TORCE E GIRA DESLIZANDO NA ÁGUA", redemoinho,
     ["torce o quadril com a marreta", "atrás; vira pião num pé só em", "cima da lâmina d'água (de costas",
      "a cada meia volta), o redemoinho", "de giz em volta; TUM, TUM prende;", "PLAFT! lança; escorrega freando",
      "e fica tonta"],
     "hoje: prepara 6 · gira 24 (10 px/t, ~4 blocos; batidas 0, 8, 16) · escorrega 14 · 2+2+4% · recarga 2,5 s", 430),
    ("geiser", "▲ GÊISER · especial ▲", "CRAVA, AGACHA E SOBE NO JATO", geiser,
     ["crava a marreta e agacha fundo:", "a poça ferve embaixo; XUÁ! o jato", "dispara e ela sobe esticada em",
      "cima dele, marreta para cima;", "o jato acerta quem está do lado;", "no alto encolhe, pronta para",
      "emendar (Meteoro) ou cair livre"],
     "hoje: prepara 5 · jato 6 · sobe 18 (~3,5 blocos) · 6% · lança 80° · recarga 3 s", 500),
    ("marretao", "★ MARRETÃO · SUPER (leve + pesado, barrinha cheia)", "PUXA, INCHA E ESMAGA", marretao,
     ["planta os pés: o chão mostra a", "área (3 blocos); puxa a marreta", "por trás e ela INCHA; arqueada",
      "na ponta dos pés (NÃO PARA!);", "pula com ela e cai com o corpo", "todo: KABUM!, o chão racha;",
      "presa, sua; a marreta desincha: pof"],
     "hoje: incha 24 · área 4 · volta 40 · 18% · lança 45° · gasta a barrinha", 450),
]


def prancha(saida=os.path.join(ROOT, "art/out/arena/especiais_prancha.png")):
    from svg import doc, queue, render_all
    W = 2000
    lab, tb = C.label, C.text_block
    b = [""]
    clips = ""
    b.append(lab(40, 62, "Capivara · ESPECIAIS com o corpo inteiro (coreografia dos 4)", 46, anchor="start"))
    b.append(lab(40, 104, "Como nos golpes normais: o corpo inteiro se mexe (pé, quadril, cabeça, pulinho), rastro de "
                          "giz, balão com a palavra e a água em papel e giz. Os números não mudam.", 22, anchor="start",
                 weight=500))
    y = 130
    CI = "#8a7f76"
    for nome, titulo, sub, fn, texto, hoje, h in CARTAS:
        b.append(C.card(20, y, W - 40, h))
        b.append(lab(40, y + 42, titulo, 26, anchor="start"))
        b.append(lab(40 + 14 * len(titulo) + 40, y + 42, sub, 22, anchor="start", col="#d42035"))
        b.append(tb(40, y + 82, texto, 17))
        # ANTES (pequeno, embaixo do texto)
        ga = y + h - 46
        b.append(lab(40, ga - 118, "ANTES (o jogo hoje)", 15, anchor="start", col=CI))
        an = antes(nome)
        for j, p in enumerate(an):
            ax = 70 + j * 86
            b.append(f'<rect x="{ax - 34}" y="{ga}" width="76" height="6" rx="3" fill="#d9c7a6"/>')
            extra = ""
            if p.get("_sub"):
                extra = no_local(ax, ga, 0.62, poca(0, 40))
            b.append(extra + fig(p, ax, ga, 0.62, op=0.85))
        # AGORA: as chaves
        ks = fn()
        n = len(ks)
        x0, x1 = 360, W - 60
        cel = (x1 - x0) / max(n, 6)
        gy = y + h - 64
        kk = 1.18
        cid = f"clip_{nome}"
        clips += (f'<clipPath id="{cid}" clipPathUnits="userSpaceOnUse"><rect x="0" y="0" width="{W}" '
                  f'height="{gy - 1}"/></clipPath>')
        b.append(f'<rect x="{x0}" y="{gy}" width="{x1 - x0}" height="10" rx="3" fill="#d9c7a6"/>')
        for j, (rot, p, tags) in enumerate(ks):
            cx = x0 + cel * (j + 0.42)
            b.append(chave(rot, p, tags, cx, gy, kk, cid))
            b.append(lab(cx, gy + 36, f"{j} · {rot}", 16,
                         col="#d42035" if (rot.isupper() or "!" in rot) else INK, weight=600))
        b.append(lab(x0, y + h - 8, hoje, 14, anchor="start", col=CI, weight=500))
        y += h + 16
    # ---- COMO SE LIGA
    hl = 500
    b.append(C.card(20, y, W - 40, hl))
    b.append(lab(40, y + 42, "COMO SE LIGA (de onde sai · para onde vai)", 26, anchor="start"))
    col1 = ["HOJE, já vale (não muda):",
            "• os 4 saem com ela livre no chão; o Tchibum também correndo;",
            "• Gêiser → no ar ela emenda o que quiser: Meteoro (leve ▼), Roda, Pilão ou esquiva;",
            "• no ar o Redemoinho vai reto para o lado (volta ao mapa pelo lado) e o Gêiser sobe",
            "  (volta por baixo); o Tchibum no ar mergulha na diagonal até o chão;",
            "• no ar, 1 especial por pulo (volta ao pousar, como a esquiva aérea);",
            "• o Marretão só no chão; o preparo não para quando ela apanha (NÃO PARA!)."]
    b.append(tb(40, y + 82, col1, 18))
    col2 = ["PROPOSTA (precisa do seu sim):",
            "• o especial também sai do ACERTO de um leve, como o pesado",
            "  de fechamento (na segura e na volta, só se acertou); errou o",
            "  leve, não emenda. Ex.: Cutucão → Batida → Redemoinho;",
            "  Rasteira → Gêiser; Batida → Tchibum.",
            "• o SUPER continua só com ela livre."]
    b.append(tb(1180, y + 82, col2, 18, col="#d42035"))
    ly = y + hl - 34
    k2 = 0.72
    b.append(f'<rect x="40" y="{ly}" width="{W - 80}" height="8" rx="3" fill="#d9c7a6"/>')
    G = geiser()
    T = tchibum()
    R = redemoinho()
    # 1) Gêiser → Meteoro
    xs = 120
    b.append(no_local(xs, ly, k2, poca(0, 40) + coluna(0, 0, -64, 30, 20, seed=8)))
    b.append(fig(G[1][1], xs, ly, k2))
    b.append(seta(xs + 34, ly - 170, xs + 110, ly - 170, op=0.5, w=2.4))
    b.append(no_local(xs + 170, ly, k2, arco_giz(10, -110, 46, -160, 60, 14)))
    b.append(fig(G[4][1], xs + 170, ly, k2))
    b.append(lab(xs + 90, ly + 30, "Gêiser → Meteoro (já vale)", 16, weight=600))
    # 2) Redemoinho → PLAFT → corre atrás
    xr = 560
    b.append(fig(R[4][1], xr, ly, k2))
    b.append(rival(dict(RIV_VOA, air=-30, spin=-20), xr + 74, ly, k2))
    b.append(seta(xr + 120, ly - 40, xr + 190, ly - 40, op=0.5, w=2.4))
    b.append(lab(xr + 90, ly + 30, "PLAFT! → corre atrás (Aríete)", 16, weight=600))
    # 3) Tchibum → o rival sobe → pula atrás
    xt = 960
    b.append(no_local(xt, ly, k2, poca(0, 40) + coluna(0, 0, -66, 30, 22, seed=5)))
    b.append(fig(T[4][1], xt, ly, k2))
    b.append(rival(dict(RIV_VOA, air=-150), xt + 14, ly, k2))
    b.append(seta(xt + 50, ly - 150, xt + 130, ly - 190, op=0.5, w=2.4))
    b.append(lab(xt + 60, ly + 30, "Tchibum → pula atrás (Gancho)", 16, weight=600))
    # 4) proposta: Cutucão → Batida → Redemoinho (em vermelho)
    xp = 1380
    ex = [("Cutucão", None), ("Batida", None), ("Redemoinho", R[3][1])]
    gs = CB.golpes()
    for j, (nm, key) in enumerate((("Cutucão", "leve1"), ("Batida", "leve2"))):
        pz = dict(gs[key][CB.CONTATO[key]])
        pz["_r"] = 0
        ex[j] = (nm, pz)
    for j, (nm, pz) in enumerate(ex):
        xx = xp + j * 170
        if pz is None:
            continue
        if nm == "Redemoinho":
            b.append(no_local(xx, ly, k2, lamina(-60, 50) + redemoinho_giz(4, -40, 58, 16, 0.85, frente=False)))
        b.append(fig(pz, xx, ly, k2))
        if nm == "Redemoinho":
            b.append(no_local(xx, ly, k2, redemoinho_giz(4, -40, 58, 16, 0.85, frente=True)))
        if j < 2:
            b.append(seta(xx + 52, ly - 40, xx + 112, ly - 40, cor="#d42035", op=0.7, w=2.4))
        b.append(lab(xx, ly + 30, nm, 16, weight=600, col="#d42035" if j == 2 else INK))
    b.append(lab(xp + 170, ly - 132, "proposta: emenda do acerto", 16, weight=600, col="#d42035"))
    y += hl + 16
    # ---- notas
    b.append(C.card(20, y, W - 40, 170))
    b.append(tb(40, y + 40, [
        "Muda (precisa do seu sim): o desenho dos 4 (corpo inteiro, como nas chaves acima), os efeitos (poça, coroa, "
        "coluna d'água, lâmina, redemoinho de giz, área listrada, racha, lascas) e as palavras TCHIBUM! · TUM! · PLAFT! · "
        "XUÁ! · KABUM!.",
        "Não mudam: dano, recarga, alcance, botões e tempos (os de hoje, em cima de cada linha). Ritmo: proponho deixar os "
        "especiais no tempo de hoje (1×): o preparo deles (5 a 24 ticks)",
        "já fica no ritmo dos golpes normais esticados (leves 6, Marretada 32), e esticar 2× dobraria o giro e a subida.",
        "Depois do sim: um especial por vez (Tchibum → Redemoinho → Gêiser → Marretão), cada um com a prancha tick a tick, "
        "o jogo e o vídeo com o ANTES no canto."], 18))
    y += 186
    H = int(y)
    b[0] = f'<rect width="{W}" height="{H}" fill="#a9e0e8"/>'
    defs = V.filtros(C.PLAYER) + clips + (
        '<clipPath id="sob_agua" clipPathUnits="userSpaceOnUse"><rect x="-300" y="-300" width="600" height="299.2"/>'
        '</clipPath>'
        f'<style>@font-face{{font-family:"Fredoka";src:url(data:font/woff2;base64,{P.FONTE}) format("woff2");}}</style>')
    queue(doc(W, H, "".join(b), defs), saida[:-4] + ".svg", saida, W, H, 1)
    render_all()
    print("ok:", saida, W, H)


if __name__ == "__main__":
    prancha()
