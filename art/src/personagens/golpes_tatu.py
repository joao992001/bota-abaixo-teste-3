"""Golpes do TATU-BOLA tuneleiro (proposta, 2026-12-14): os 8 golpes da matriz da bíblia + o kit (3 especiais + SUPER).

Um quadro por golpe (o momento do acerto, contra uma capivara rival) + a linha do tempo em ticks e as regras.
Números de partida: docs/revisoes/golpes_tatu.md. Nada disto vai para o jogo nem para data/golpes.json.

    python3 art/src/personagens/golpes_tatu.py          → art/out/personagens/golpes_tatu.png
    python3 art/src/personagens/golpes_tatu.py quadros  → só os quadros soltos (conferir poses)
"""
import os
import sys
import textwrap

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import capivara as C  # noqa: E402
import visual as V  # noqa: E402
import tatu as T  # noqa: E402
import especial as E  # noqa: E402
import golpes_ariranha as GA  # noqa: E402  (linha do tempo, balão, rival e reações: os mesmos da ariranha)

INK = C.INK
AZUL, VERDE, ROSA, AMARELO = C.PLAYER
TITULO, VERDE_T = GA.TITULO, GA.VERDE_T
ELE, RIVAL = AZUL, ROSA
R_PARADO, R_APANHA, R_VOA, R_CRAVA = GA.R_PARADO, GA.R_APANHA, GA.R_VOA, GA.R_CRAVA


def tatu(p, x=0, y=0, k=1.0, flip=False, op=1.0):
    sx = -k if flip else k
    o = f' opacity="{op}"' if op < 1 else ""
    return f'<g transform="translate({x},{y}) scale({sx},{k})" filter="url(#adesivo)"{o}>{T.draw(p, ELE)}</g>'


def capi(p, x, y=0, flip=True, gira=0):
    return GA.capi(p, RIVAL, x, y, flip, gira)


def P(base, **kw):
    p = dict(T.POSES[base])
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
def q_estocada():
    p = P("rapido", face="esforco", tool=(25, -44, 0))
    return (fx([("linhas", 10, -52, 3, 12)]) + capi(R_APANHA, 72) + tatu(p)
            + fx([("estrela", 68, -44, 10)]) + bal(70, -126, "TUC!", 15, 2))


def q_tranco():
    p = P("rapido", lean=22, tool=(22, -50, -58), feet=[(-13, 0, 10), (16, 0, 0)], face="grito", head=-6)
    return (fx([("arco", 10, -50, 34, -100, 10, 6)]) + capi(R_VOA, 84, -44, gira=-20) + tatu(p)
            + seta(96, -80, 35) + bal(-24, -126, "BLAM!", 17, 3))


def q_fura():
    p = P("parado", lean=-6, tool=(10, -58, -90), feet=[(-10, 0, 0), (11, 0, 0)], face="grito", head=-14, look=(1, -2))
    return (capi(R_VOA, 30, -128, gira=-30) + tatu(p) + fx([("estrela", 10, -98, 11)])
            + seta(56, -150, 85) + bal(-44, -128, "TRRR!", 15, 4))


def q_tremor():
    p = P("pesado_golpe", lean=12, sq=0.94, dy=2, tool=(24, -40, 82), face="esforco")
    return (onda_chao(-60, 110) + capi(R_VOA, 82, -18, gira=-12) + tatu(p)
            + fx([("poeira", 30, 0, 0.7), ("poeira", -40, 0, 0.6)]) + seta(100, -60, 80, 36) + bal(-40, -116, "TUM!", 14, 5))


def q_trombada():
    p = P("rapido", lean=34, dy=2, head=-12, tool=(4, -38, 180), feet=[(-16, 0, 25), (14, 0, -5)], face="grito",
          rabo=((-25, -20), (-33, -18)))
    return (fx([("linhas", -26, -52, 4, 16)]) + capi(R_VOA, 78, -30, gira=-18) + tatu(p)
            + fx([("estrela", 44, -50, 11)]) + seta(92, -64, 20) + bal(-30, -116, "TOMP!", 15, 6))


def q_rodada():
    p = P("pulo", air=-44, lean=10, tool=(20, -46, -24), feet=[(-6, -6, 35), (6, -4, 20)], face="grito")
    return (fx([("arco", 6, -92, 40, -110, 30, 7)]) + capi(R_VOA, 84, -92, gira=-24) + tatu(p)
            + seta(100, -128, 55) + bal(-50, -140, "VUSH!", 15, 7))


def q_galochada():
    p = P("queda", air=-66, lean=2, head=8, tool=(12, -58, -70), feet=[(-4, 3, 5), (8, 3, -5)], face="grito")
    return (fx([("linhas", 4, -160, 3, 0)]) + capi(R_CRAVA, 0) + tatu(p)
            + fx([("estrela", 6, -66, 12)]) + bal(-56, -128, "PLOFT!", 16, 8))


def q_britadeira():
    p = P("pesado_golpe")
    return (fx([("linhas", 22, -48, 3, 10)]) + capi(R_VOA, 88, -46, gira=-26) + tatu(p)
            + fx([("estrela", 46, -3, 13), ("pedras", 48, 0), ("poeira", 46, 0, 1.0), ("racha", 46, 0, 1.0)])
            + seta(102, -88, 45) + bal(-40, -122, "RA-TA-TÁ!", 20, 9))


def q_estaca_cai():
    p = P("queda", air=-70, lean=0, head=10, tool=(14, -34, 90), feet=[(-8, -8, 10), (6, -10, 0)], face="grito")
    return (fx([("linhas", 2, -178, 3, 0)]) + capi(R_PARADO, 76) + tatu(p) + GA.tracejado([(30, -40), (30, -6)]))


def q_estaca_crava():
    p = P("pouso", sq=0.82, dy=5, lean=6, tool=(16, -40, 90), face="grito")
    return (onda_chao(-70, 120) + capi(R_VOA, 88, -30, gira=-16) + tatu(p)
            + fx([("racha", 22, 0, 1.2), ("poeira", 22, 0, 1.1), ("poeira", -40, 0, 0.8), ("pedras", 30, 0)])
            + seta(104, -72, 80, 34) + bal(-44, -112, "BUM!", 15, 10))


def q_bola_canhao():
    p = {"bola": True, "giro": 10, "fx": [("racha", 0, 0, 1.3), ("poeira", -26, 0, 1.0), ("poeira", 26, 0, 1.0),
                                           ("pedras", 8, 0)]}
    return (onda_chao(-80, 100) + GA.tracejado([(0, -150), (0, -48)]) + capi(R_VOA, 74, -30, gira=-14)
            + tatu(p) + seta(92, -70, 80, 34) + bal(-56, -110, "CABRUM!", 18, 11))


def q_boliche():
    p = {"bola": True, "giro": 60, "fx_b": [("linhas", -30, -36, 4, 18)], "fx": [("poeira", -24, 0, 0.8)]}
    return (capi(R_VOA, 60, -44, gira=-30) + capi(R_VOA, 150, -14, gira=-16) + tatu(p)
            + seta(78, -80, 25) + bal(-30, -100, "STRIKE!", 18, 12))


def q_foguete():
    p = P("queda", air=-56, lean=0, head=-12, tool=(10, -30, 90), feet=[(-7, -12, 20), (8, -14, 0)], face="grito",
          look=(1, -2))
    trilha = GA.tracejado([(-70, -6), (-56, -40), (-44, -6), (-28, -60), (-14, -20), (0, -66)])
    return (trilha + capi(R_VOA, 40, -176, gira=-40) + tatu(p) + fx([("estrela", 10, -42, 11), ("poeira", 10, -40, 0.6)])
            + seta(60, -196, 80, 30) + bal(-66, -150, "BRRRUM!", 18, 13))


def q_terremoto():
    p = P("pesado_golpe", sq=0.84, dy=6, lean=8, tool=(24, -38, 90), face="grito")
    return (onda_chao(-160, 160, amp=7, n=3) + capi(R_VOA, 100, -54, gira=-22) + capi(R_VOA, -106, -48, flip=False, gira=22)
            + tatu(p) + fx([("racha", 26, 0, 1.4), ("poeira", 26, 0, 1.0), ("pedras", 30, 0)])
            + seta(116, -92, 80, 30) + seta(-116, -86, 100, 30) + bal(-10, -134, "TERREMOTO!", 22, 14))


# ---------------------------------------------------------------- os golpes
# (nome, entrada, número curto, texto, tempo [(nome, [(fase, ticks[, nome])])], quadros [(fn, legenda)], escala, x)
MATRIZ = [
    ("ESTOCADA → TRANCO", "leve, leve (chão)", "22 + 24 t · 6 + 7% · lança 35°",
     "Só 2 golpes na sequência, mas fortes: a ponteira vai à frente (prende) e o motor bate de lado (lança). "
     "13% em 2 acertos (a capivara dá 11% em 3). Alcance 30–84 px.",
     [("Estocada", [("prep", 7), ("ativo", 3), ("segura", 2)]), ("Tranco", [("prep", 6), ("ativo", 3), ("segura", 3), ("volta", 12)])],
     [(q_estocada, "1 · TUC! prende"), (q_tranco, "2 · BLAM! lança")], 0.92, 70),
    ("FURA-TETO", "leve + ▲ (chão)", "22 t · 7% · lança 85°",
     "A britadeira aponta para cima e liga: anti-aéreo. Ele pula atrás, mas tem 1 pulo baixo: a perseguição dele é curta.",
     [("", [("prep", 6), ("ativo", 4), ("segura", 2), ("volta", 10)])],
     [(q_fura, "TRRR! para cima")], 1.25, 180),
    ("TREMOR", "leve + ▼ (chão)", "21 t · 5% · levanta",
     "A ponteira bate no chão à frente e o tremor pega 1 bloco para cada lado. Levanta o alvo (preso 16 t): "
     "dá tempo do Fura-teto.",
     [("", [("prep", 6), ("ativo", 3), ("segura", 2), ("volta", 10)])],
     [(q_tremor, "TUM! o chão treme")], 1.35, 170),
    ("TROMBADA", "leve correndo", "28 t · 7% · lança 20°",
     "Entra de casco: o ombro blindado na frente, desliza ~1,5 bloco. ARMADURA no ativo: golpe leve não para "
     "a Trombada (ele leva o dano).",
     [("", [("prep", 5), ("ativo", 8, "ativo: desliza"), ("volta", 15)])],
     [(q_trombada, "TOMP! de casco")], 1.35, 150),
    ("RODADA", "leve no ar", "18 t · 6% · 55°",
     "Gira a britadeira na frente, no ar. É o golpe de troca no ar dele (lento, mas pesado).",
     [("", [("prep", 4), ("ativo", 4), ("segura", 2), ("volta", 8)])],
     [(q_rodada, "VUSH! no ar")], 1.2, 160),
    ("GALOCHADA", "leve + ▼ no ar", "21 t · 7% · −70° → quica",
     "Desce com as duas galochas em cima de quem está embaixo: crava e o alvo quica.",
     [("", [("prep", 5), ("ativo", 5), ("segura", 2), ("volta", 9)])],
     [(q_galochada, "PLOFT! em cima")], 1.15, 190),
    ("BRITADEIRA TRIPLA (e o Arrombo)", "pesado (chão) · Arrombo: pesado na segura da Estocada",
     "54 t · 18% · lança 45°",
     "3 batidas (5 + 5 + 8%). ARMADURA no preparo: golpe leve não interrompe; pesado e especial, sim. Recarga 66 t "
     "(capivara 54). Arrombo: preparo 12, só 2 batidas (14%) = 20% garantido.",
     [("", [("prep", 30, "preparo (armadura)"), ("ativo", 8), ("segura", 4), ("volta", 12, "volta (errou: 34)")])],
     [(q_britadeira, "RA-TA-TÁ! 3 batidas")], 1.25, 150),
    ("BATE-ESTACA", "pesado no ar", "8 + queda + 18 t · 16% · onda",
     "Aponta a britadeira para baixo e cai reto. Crava quem pegar (16%) e a onda ao cravar levanta quem está a "
     "1 bloco (4%). Quebra o caixote em que cair.",
     [("", [("prep", 8), ("ativo", 30, "cai (até tocar)"), ("volta", 18, "volta (errou: 26)")])],
     [(q_estaca_cai, "1 · cai reto"), (q_estaca_crava, "2 · BUM! crava")], 0.86, 80),
]
KIT = [
    ("▼ BOLA DE CANHÃO", "especial + ▼", "8 + queda + 14 t · 8% + onda 4% · recarga 4 s",
     "Pula curto, vira bola e despenca. No ar, despenca na hora. Quem está embaixo leva 8% e quica; "
     "a onda levanta quem está a 1,5 bloco. Quebra o caixote em que cair.",
     [("", [("prep", 8, "pula e enrola"), ("ativo", 20, "despenca"), ("volta", 14)])],
     [(q_bola_canhao, "CABRUM!")], 1.25, 170),
    ("► BOLICHE", "especial + ► (ou sem direção)", "6 + 24 + 14 t · 6% cada · recarga 3 s",
     "Enrola e rola ~5 blocos para a frente. Atravessa e derruba TODO MUNDO na linha (6% cada, 25°). "
     "Armadura contra leves enquanto rola. Diferente da esquiva: vai longe e bate, mas não é invencível.",
     [("", [("prep", 6), ("ativo", 24, "rola ~5 blocos"), ("volta", 14, "desenrola")])],
     [(q_boliche, "STRIKE!")], 1.2, 90),
    ("▲ BRITADEIRA-FOGUETE", "especial + ▲", "3 quiques · 3 + 3 + 5% · lança 80° · recarga 3 s",
     "Liga a britadeira apontada para baixo e sobe quicando nela (~3,5 blocos em 3 quiques). Os 2 primeiros "
     "prendem quem está em cima; o 3º lança. É a volta ao mapa de quem tem 1 pulo baixo.",
     [("", [("prep", 4), ("ativo", 10, "1º"), ("ativo", 10, "2º"), ("ativo", 10, "3º"), ("livre", 16, "cai livre")])],
     [(q_foguete, "BRRRUM! sobe quicando")], 0.95, 200),
    ("★ TERREMOTO (SUPER)", "barrinha cheia · leve + pesado juntos", "3 + 3 + 8% · lança 80° forte",
     "Crava a britadeira e o CHÃO TODO pula: 3 ondas, uma a cada 12 t, na tela inteira. Quem está no chão "
     "apanha; quem está no ar escapa (tem que pular 3 vezes). Armadura no preparo.",
     [("", [("prep", 24, "crava (armadura)"), ("ativo", 36, "3 ondas"), ("volta", 30, "parada")])],
     [(q_terremoto, "o chão todo pula")], 0.95, 230),
]
FASE_COR, FASE_NOME = GA.FASE_COR, GA.FASE_NOME
ATRIB = [("Força", 5), ("Rapidez", 1), ("Alcance", 3), ("Peso", 5), ("Mobilidade", 1)]
MAPA = [("leve", ["Estocada", "Fura-teto", "Tremor", "Trombada", "Rodada", "Galochada"]),
        ("pesado", ["Britadeira", "Britadeira", "Britadeira", "—", "Bate-estaca", "Bate-estaca"]),
        ("especial", ["Boliche", "Foguete", "Bola canhão", "—", "os mesmos", "—"])]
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
         lb(W / 2, 62, "TATU-BOLA — os golpes (proposta)", 44),
         lb(W / 2, 100, "O PESADO: aguenta e esmaga, poucos golpes muito fortes. Mesmos botões, mesma matriz e mesma "
            "caixa 48×72 da capivara.", 22, TITULO, weight=500)]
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
    b.append(tb(470, 222, ["• Corre 7,5 blocos/s (capivara 9).", "• 1 pulo no ar, mais baixo.",
                           "• Pesado: apanhou, voa 20% menos.", "• ARMADURA: na Trombada, no preparo",
                           "  da Britadeira e no Boliche, golpe", "  leve não o para (leva o dano).",
                           "• Esquiva = vira bola e rola", "  (mesmos tempos de todos)."], 19, INK, 1.42))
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
    b.append(tb(980, 492, ["★ SUPER Terremoto: barrinha cheia + leve e pesado juntos (regras da barrinha iguais às da capivara)."],
                17, VERDE_T))
    b.append(lb(W / 2, y_m - 22, "OS 8 GOLPES DA MATRIZ (a versão dele de cada golpe da capivara)", 30, TITULO))
    for i, g in enumerate(MATRIZ):
        b.append(cartao(30 + (i % 2) * (cw + gap), y_m + (i // 2) * (ch + gap), cw, ch, g, i))
    b.append(lb(W / 2, y_k - 22, "O KIT (tema CASCO): botão ESPECIAL + direção (com recarga) e o SUPER", 30, TITULO))
    for i, g in enumerate(KIT):
        b.append(cartao(30 + (i % 2) * (cw + gap), y_k + (i // 2) * (ch + gap), cw, ch, g, 10 + i))
    b.append(card(30, y_f, 1200, 260))
    b.append(lb(60, y_f + 44, "COMBOS QUE O JOGADOR VAI DESCOBRIR", 24, VERDE_T, "start"))
    b.append(tb(60, y_f + 82, [
        "1. Estocada → Tranco: 13% em 2 acertos, garantido (capivara: 11% em 3).",
        "2. Estocada → Arrombo: 20%, garantido, gasta o pesado (capivara: 20%, mais rápido).",
        "3. Tremor → Fura-teto → pulo → Rodada / Galochada: começa garantido; no ar é leitura curta (1 pulo baixo).",
        "4. Entrar: Trombada ou Boliche com armadura; ou segurar a Britadeira e trocar golpe com quem vem.",
        "Proteções da bíblia valem igual: no máximo 3 acertos garantidos seguidos."], 19, INK, 1.48))
    b.append(card(1250, y_f, 640, 260))
    b.append(lb(1280, y_f + 44, "MUDEI DO ELENCO", 24, TITULO, "start"))
    b.append(tb(1280, y_f + 82, [
        "• Leve ► = Estocada (a prancha aprovada);",
        "  a Trombada virou o golpe correndo.",
        "• Sequência de 2, não de 3: poucos golpes,",
        "  muito fortes (13% em 2 acertos).",
        "• Números de partida: o vídeo confere tudo."], 19, INK, 1.48))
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
        t = os.environ.get("TATU_QUADROS", f"{C.OUT}/golpes_tatu_quadros")
        queue(svg, t + ".svg", t + ".png", W, H, 1)
    else:
        svg, W, H = prancha()
        queue(svg, f"{C.SRC}/golpes_tatu.svg", f"{C.OUT}/golpes_tatu.png", W, H, 1)
    print("prancha:", render_all())
