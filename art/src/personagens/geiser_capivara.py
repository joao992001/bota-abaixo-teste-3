"""Especial 3 de 4: o GÊISER (▲ + especial), prancha de chaves tick a tick (proposta, 2026-12-17).

Coreografia aprovada (especiais_prancha.png): crava a marreta e agacha fundo (a poça ferve embaixo) → XUÁ!: o jato
dispara e ela sobe esticada em cima dele, a marreta para cima → o jato acerta quem está do lado → no alto encolhe,
pronta para emendar → o Meteoro (leve ▼) ou cai livre.

Ritmo 1× (aprovado): um desenho por tick do jogo. Muda só o desenho e os efeitos. Não mudam (data/bichos/capivara.json
› golpes.geiser e regras_golpe.esp): preparo 5 · sobe 18 (o jato acerta nos 6 primeiros), a altura (224 px, saindo
rápido e freando: 1 − (1 − k)²), dano 6, ângulo 80°, força 900, recarga 180, as caixas (a do pé do jato −72…72 ×
−48…4 e a coluna −30…30 dos pés dela até o chão) e a saída no ar (vy −60, livre para emendar).

Uso: python3 art/src/personagens/geiser_capivara.py → art/out/arena/geiser_prancha.png
"""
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
G = ES.REGRA["geiser"]
PREP, JATO, SOBE, ALT = G["prep"], G["jato"], G["sobe"], G["alt"]
CX_JATO, CX_TOPO = ES.REGRA["caixa_jato"], ES.REGRA["caixa_jato_topo"]
# a pose do ápice do pulo (capivara_rig.json › poses.apice): o último tick do Gêiser chega nela, para o jogo seguir no
# ar sem tranco (o ângulo da marreta −185 = 175: o rig vai pelo caminho mais curto)
APICE = {"lean": 8, "dx": 0, "dy": -10, "sq": 0.96, "curva": 4, "head": 0, "tool": (-2, -46, -185), "tool_back": True,
         "feet": [(-8, -15, 30), (7, -17, 20)], "face": "normal", "ear": 6, "_r": 0}


def altura(u):
    """Quanto ela está acima do chão no tick u do jato (bicho_capivara.gd › _geiser)."""
    k = min(1.0, (u + 1) / SOBE)
    return ALT * (1 - (1 - k) ** 2)


# ---------------------------------------------------------------- PREPARO (5): crava a marreta e agacha (a poça ferve)
def preparo():
    T, F = (-12, 0, 0), (13, 0, 0)
    return [
        # 0 levanta a marreta pela frente e dobra os joelhos (o impulso)
        K(0, -6, -1, 2, 0.96, -6, -8, T, F, "forca", -10, mao=(10, -14), a=-50, ombro=(1, -2)),
        # 1 CRAVA: a marreta desce e a cabeça dela fica no chão, na frente; agacha
        K(0, 14, 2, 6, 0.86, 8, 12, (-13, 0, 0), (14, 0, 0), "forca", -16, chao=(80, 0, 0.6), solta=(10, 4)),
        # 2 agacha fundo, apoiada na marreta; a poça ferve
        K(0, 10, 2, 10, 0.78, 10, 14, (-14, 0, 0), (14, 0, 0), "forca", -22, chao=(80, 0, 0.6), solta=(10, 4)),
        # 3 o fundo, tremendo (a água vai estourar)
        K(0, 8, 3, 11, 0.74, 12, 16, (-14, 0, 0), (14, 0, 0), "esforco", -26, chao=(80, 0, 0.6), solta=(10, 4),
          helmet_dy=3),
        # 4 já vai: os braços começam a puxar a marreta para cima, a cabeça olha para o alto
        K(0, 2, 1, 10, 0.76, 6, 2, (-14, 0, 0), (14, 0, 0), "grito", -30, chao=(80, 4, 0.4), solta=(8, 0),
          helmet_dy=2),
    ]


# ---------------------------------------------------------------- SOBE (18): XUÁ!, esticada no jato, encolhe no alto
def sobe():
    ks = []
    for u in range(SOBE):
        if u <= 11:
            # esticada em cima do jato: estica tudo no XUÁ e vai amolecendo enquanto o jato freia
            q = u / 11
            sq = 1.26 - 0.22 * q
            joelho = 14 * q                                   # as pernas dobram aos poucos
            pt = (-4 - 3 * q, -joelho * 0.6, 12 + 12 * q)
            pf = (4 + 4 * q, -joelho * 0.8, -10 - 4 * q)
            ear = -34 + 2 * (u % 2) + 10 * q                  # as orelhas batem para baixo (o vento de subir)
            face = "grito" if u < 6 else "esforco"
            a = -92 + 8 * q
            mao = (4 + 3 * q, -20 + 4 * q)
            ks.append(K(0, -2 + 3 * q, 0, -4 + 2 * q, sq, -4 + 4 * q, -14 + 10 * q, pt, pf, face, ear, mao=mao, a=a,
                        ombro=(0, -4 + 2 * q), pescoco=(0, -2 + q), helmet_dy=-4 + 2 * q))
        elif u <= 13:
            # NO ALTO, ENCOLHE: os joelhos sobem, a marreta vem para a frente, olha para baixo (pronta para emendar)
            k = (u - 11) / 2
            ks.append(K(0, -2 + 2 * k, 0, -2, 1.04 - 0.04 * k, 2, -2 + 2 * k, (-7, -10 - 2 * k, 22 + 2 * k),
                        (10, -12 - 2 * k, -12), "brilho", 6 + 2 * k, mao=(10, -12 + 2 * k), a=-62 - 12 * k,
                        ombro=(1, -2), pescoco=(0, 0)))
        else:
            # 14–17: a marreta passa por cima da cabeça para trás e o corpo chega na pose do ápice do pulo
            ini = ks[13]
            ks.append(entre(ini, APICE, (u - 13) / 4))
    return ks


def poses():
    return preparo(), sobe()


def trilhas():
    """As 2 trilhas do jogo (bicho_capivara.gd › mostra): gei_prep (5) e gei_sobe (18). O corpo não sobe no desenho:
    quem sobe é o lutador (o jogo põe ele na altura do jato)."""
    pr, so = poses()
    return {"gei_prep": pr, "gei_sobe": so}


# o que o jogo faz em cada tick além da pose (capivara_rig.gd › kit): fx = poeira
MARCAS = {
    "gei_prep": {1: {"fx": [["poeira", 30.0, 0, 1, 1], ["poeira", -12.0, 0, 0.6, -1]]}},
    "gei_sobe": {},
}


def confere():
    pr, so = poses()
    CC.confere("geiser_prep", pr)
    CC.confere("geiser_sobe", so)
    for u in (0, JATO - 1, SOBE - 1):
        print(f"  sobe {u}: {altura(u):.0f} px acima do chão")


# ---------------------------------------------------------------- efeitos (coordenadas do bicho no chão, k=1)
COLA = ES.REGRA.get("gei_cola", 7)                          # até este tick o jato vai junto dos pés; depois ela solta e a coluna afunda


def topo_jato(u):
    if u <= COLA:
        return altura(u)
    return max(0.0, altura(COLA) - ES.REGRA.get("gei_afunda", 14.0) * (u - COLA))


def espuma(y, i, n=6):
    o = "".join(f'<circle cx="{dx}" cy="{y + dy:.1f}" r="{r}" fill="{V.CREME}"/>'
                for dx, dy, r in ((-14, 2, 7), (-4, 4, 8.5), (8, 3, 8), (16, 1, 6)))
    return ES.papel(o) + ES.gotas(0, y, n, 12, 30, -200, 20, 60 + i, 2.0, 3.2)


def efeitos(fase, i, p):
    """(atrás, frente) do tick i: o chão em y = 0; ela está em y = −altura."""
    atras, frente = "", ""
    if fase == "prep":
        rx = [24, 34, 42, 42, 42][i]
        atras += ES.poca(0, rx, ferve=i >= 2, seed=3 + i)
        if i == 1:
            frente += ES.gotas(28, -4, 8, 14, 34, -170, -10, 21, 2.0, 3.4)
        if i >= 3:
            frente += ES.gotas(0, -6, 3 + i, 8, 18, -150, -30, 30 + i, 1.8, 2.8)
    else:
        h, tj = altura(i), topo_jato(i)
        atras += ES.poca(0, 42 if i < 14 else 42 - 4 * (i - 13), ferve=i < 4)
        if tj > 4:
            atras += ES.coluna(0, 0, -tj + 4, 46, 34, seed=5 + i, quebra=0.0 if i <= COLA else min(0.8, 0.12 * (i - COLA)))
        if i <= COLA:
            frente += espuma(-h, i)
        else:
            frente += ES.gotas(0, -tj - 8, 8, 10, 26, -200, 20, 80 + i, 2.0, 3.2)      # a água que sobra cai
            frente += ES.gotas(0, -h + 6, 4, 4, 14, 40, 140, 90 + i, 1.8, 2.6)
        if i <= 9:
            frente += ES.riscos_sobe(0, -h - 40, 50)
    return atras, frente


# ---------------------------------------------------------------- prancha
ROT_PREP = ["impulso", "CRAVA", "agacha fundo", "ferve", "já vai"]
ROT_SOBE = ["XUÁ!", "sobe", "sobe", "sobe", "sobe", "sobe", "solta o jato", "freia", "freia", "freia", "freia",
            "freia", "NO ALTO", "encolhe", "a marreta", "por cima", "para trás", "ápice"]


def tira(b, ks, fase, idx, rotulos, x, y, cel, k, caixas=False, rival=None, balao=None, pre=""):
    for j, i in enumerate(idx):
        cx = x + j * cel
        b.append(f'<rect x="{cx}" y="{y}" width="{cel - 6}" height="10" rx="3" fill="#d9c7a6"/>')
        p = dict(ks[i])
        h = altura(i) if fase == "sobe" else 0.0
        p["air"] = -h
        fx = cx + (cel - 6) / 2 - 4 * k
        at, fr = efeitos(fase, i, p)
        b.append(ES.no_local(fx, y, k, at))
        if rival and i in rival:
            b.append(ES.rival(rival[i][0], fx + rival[i][1] * k, y, k, op=0.55))
        if caixas:
            for q, top in ((CX_JATO, None), (CX_TOPO, -h)):
                y0 = (q[1] if top is None else top + q[1])
                y1 = q[3]
                b.append(f'<rect x="{fx + q[0] * k:.1f}" y="{y + y0 * k:.1f}" width="{(q[2] - q[0]) * k:.1f}" '
                         f'height="{(y1 - y0) * k:.1f}" fill="#d42035" fill-opacity="0.1" stroke="#d42035" '
                         f'stroke-width="2" stroke-dasharray="6 4"/>')
        b.append(ES.fig(p, fx, y, k))
        b.append(ES.no_local(fx, y, k, fr))
        if balao and i in balao:
            b.append(ES.balao(fx + balao[i][1] * k, y + balao[i][2] * k, balao[i][0], 28, seed=5))
        rot = rotulos[i] if i < len(rotulos) else ""
        b.append(C.label(cx + (cel - 6) / 2, y + 32, f"{pre}{i} · {rot}", 15,
                         col="#d42035" if (rot.isupper() or "!" in rot) else C.INK, weight=600))


def antes_poses():
    return [("preparo 0", KT.chaves(KT.GEI_PREP, 0), 0), ("preparo 4", KT.chaves(KT.GEI_PREP, 4), 0),
            ("sobe 0", KT.chaves(KT.GEI_SOBE, 0), 0), ("sobe 3", KT.chaves(KT.GEI_SOBE, 3), 0),
            ("sobe 6", KT.chaves(KT.GEI_SOBE, 6), 0), ("sobe 10", KT.chaves(KT.GEI_SOBE, 10), 0),
            ("sobe 14", KT.chaves(KT.GEI_SOBE, 14), 0), ("sobe 17", KT.chaves(KT.GEI_SOBE, 17), 0)]


def prancha(saida=os.path.join(ROOT, "art/out/arena/geiser_prancha.png")):
    from svg import doc, queue, render_all
    W = 2000
    lab, tb = C.label, C.text_block
    AZ, CI, VM, GI = "#3b6fb6", "#8a7f76", "#d42035", "#2f9fb3"
    pr, so = poses()
    b = [""]
    b.append(lab(40, 62, "Capivara · GÊISER, especial ▲ (especial 3 de 4)", 46, anchor="start"))
    b.append(lab(40, 104, "Hoje o Gêiser tem 3 poses e o corpo duro. Proposta: corpo inteiro, tick a tick — crava a "
                          "marreta, agacha, XUÁ!, sobe esticada no jato, encolhe no alto e fica pronta para emendar.",
                 22, anchor="start", weight=500))
    y = 130
    # ---- ANTES
    b.append(C.card(20, y, W - 40, 270))
    b.append(lab(40, y + 42, "ANTES (o que tem hoje)", 26, anchor="start", col=CI))
    b.append(tb(40, y + 80, ["o desenho do vídeo", "do kit: 3 poses, o", "corpo quase não", "muda; jato azul liso"], 18))
    gy = y + 210
    for j, (rot, p, _) in enumerate(antes_poses()):
        cx = 300 + j * 206
        b.append(f'<rect x="{cx}" y="{gy}" width="200" height="10" rx="3" fill="#d9c7a6"/>')
        b.append(ES.fig(p, cx + 96, gy, 0.9, op=0.85))
        b.append(lab(cx + 100, gy + 32, rot, 15, weight=600, col=CI))
    y += 286
    # ---- AGORA
    altura_card = 1250
    b.append(C.card(20, y, W - 40, altura_card))
    b.append(lab(40, y + 42, "AGORA (tick a tick, 1 desenho por tick do jogo; ela aparece na altura do jato)", 26,
                 anchor="start"))
    MC.faixa_tempo(b, 300, y + 64, 1180, [("preparo", PREP, AZ), ("jato acerta", JATO, VM),
                                           ("sobe", SOBE - JATO, GI)], f"= {PREP + SOBE} ticks · depois livre no ar")
    k = 0.92
    xua = {0: ("XUÁ!", 46, -36)}
    # linha 1: preparo + sobe 0–4
    yy = y + 340
    b.append(tb(40, yy - 220, ["PREPARO (5)", "levanta a marreta e", "CRAVA na frente;", "agacha fundo apoiada",
                               "nela; a poça ferve;", "treme; já vai"], 18))
    tira(b, pr, "prep", list(range(PREP)), ROT_PREP, 280, yy, 168, k)
    tira(b, so, "sobe", list(range(5)), ROT_SOBE, 280 + PREP * 168, yy, 168, k, balao=xua, pre="s")
    # linha 2: sobe 5–11
    yy += 400
    b.append(tb(40, yy - 300, ["SOBE (18)", "XUÁ!: esticada em", "cima do jato, a", "marreta para cima,",
                               "as orelhas batendo;", "o jato acerta nos", "6 primeiros; depois",
                               "ela solta o jato e", "freia subindo"], 18))
    tira(b, so, "sobe", list(range(5, 12)), ROT_SOBE, 280, yy, 168, k, pre="s")
    # linha 3: sobe 12–17 + depois
    yy += 400
    b.append(tb(40, yy - 300, ["NO ALTO", "encolhe as pernas,", "a marreta na frente,", "olha para baixo;",
                               "a marreta passa por", "cima da cabeça e o", "corpo chega na pose", "do ápice do pulo:",
                               "o jogo segue sem", "tranco"], 18))
    tira(b, so, "sobe", list(range(12, SOBE)), ROT_SOBE, 280, yy, 168, k, pre="s")
    # depois: Meteoro ou cai livre (desenhos que já existem)
    import meteoro_capivara as MT
    xd = 280 + 6 * 168 + 30
    b.append(lab(xd + 160, yy - 330, "depois (já aprovados):", 18, col=CI, weight=600))
    for j, (rot, p) in enumerate((("Meteoro (leve ▼)", dict(MT.poses()[6], air=-200)),
                                  ("ou cai livre", dict(C.POSES["queda"], air=-170)))):
        cx = xd + j * 170
        b.append(f'<rect x="{cx}" y="{yy}" width="164" height="10" rx="3" fill="#d9c7a6"/>')
        b.append(ES.fig(p, cx + 78, yy, k, op=0.7))
        b.append(lab(cx + 82, yy + 32, rot, 15, weight=600, col=CI))
    b.append(ES.seta(xd - 22, yy - 230, xd - 4, yy - 230, cor=CI))
    y += altura_card + 16
    # ---- ALCANCE
    b.append(C.card(20, y, W - 40, 470))
    b.append(lab(40, y + 42, "ALCANCE (não muda)", 26, anchor="start", col=CI))
    b.append(tb(40, y + 80, ["as caixas de hoje", "(vermelho), nos 6", "primeiros ticks: o", "pé do jato (3 blocos",
                             "de largura) e a", "coluna dos pés dela", "até o chão; quem", "está do lado é",
                             "lançado a 80°"], 18))
    riv = {0: (dict(ES.RIV_PARADO, flip=-1.0), 52), 2: (dict(ES.RIV_VOA, air=-60, spin=-30, flip=-1.0), 58),
           5: (dict(ES.RIV_VOA, air=-150, spin=-50, flip=-1.0), 66)}
    for j, u in enumerate((0, 2, 5)):
        tira(b, so, "sobe", [u], ROT_SOBE, 420 + j * 500, y + 420, 500, 1.2, caixas=True, rival=riv, balao=xua,
             pre="s")
    y += 486
    # ---- nota
    b.append(C.card(20, y, W - 40, 150))
    b.append(tb(40, y + 38, [
        "Muda (precisa do seu sim): só o desenho — 5 + 18 no lugar das 3 poses; a poça que ferve, o jato de papel que "
        "solta dos pés e afunda, a espuma, os riscos de giz de subida, o balão XUÁ! e os pingos.",
        "Não mudam: tempos (5 · 18, o jato acerta nos 6 primeiros), a altura (224 px), dano 6, 80°, força 900, "
        "recarga 180, as duas caixas e a saída livre no ar (pode emendar o Meteoro)."], 19))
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
