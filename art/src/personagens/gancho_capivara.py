"""Ação 8 do processo do movimento: o GANCHO, leve ▲ (2026-12-17).

O usuário escolheu o Gancho do chat paralelo (aprovado lá; o trabalho não chegou ao GitHub, só o vídeo dele):
o pé da frente pisa e a marreta vai para TRÁS e para baixo; agacha e se inclina com a marreta deitada no chão lá
atrás; ESTOURA para cima e a marreta passa por BAIXO do corpo; sobe pela frente — TOC! — num pulinho e passa por
cima da cabeça; no alto o capacete pula; cai, amassa no pouso e a marreta volta por cima para a guarda. (A primeira
versão desta conversa arrastava a marreta na frente; foi trocada.)

Muda só o desenho. Não mudam: tempos (preparo 4 · ativo 3 · segura 3 · volta 8 = 18 desenhos; ×2 no jogo), dano,
lançamento (80°, para cima), os 13 px que ela anda, as caixas de acerto e o TOC!. No ar usa os mesmos desenhos.

Uso: python3 art/src/personagens/gancho_capivara.py → art/out/arena/gancho_prancha.png
"""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import capivara as C  # noqa: E402
import combo_capivara as CC  # noqa: E402
import corpo_capivara as CB  # noqa: E402
import marretada_capivara as MC  # noqa: E402
import piloto as P  # noqa: E402
import visual as V  # noqa: E402

ROOT = C.ROOT
K, entre, guarda = CB.K, CB.entre, CB.guarda
NUM = CC.NUM["gancho"]
PREP, ATIVO, SEGURA, VOLTA = NUM["prep"], NUM["ativo"], NUM["segura"], NUM["volta"]
N = PREP + ATIVO + SEGURA + VOLTA
LINHA = json.load(open(os.path.join(ROOT, "data/arena_teste/golpes_capivara.json"), encoding="utf-8"))["golpes"]["gancho"]
ANDOU = []
for _t in LINHA["ticks"][:N]:
    ANDOU.append((ANDOU[-1] if ANDOU else 0) + _t.get("dx", 0))
ROT = ["pisa, marreta atrás", "agacha, marreta no chão", "agacha mais", "ESTOURA por baixo", "SOBE · TOC!", "por cima", "passa do ponto",
       "no alto", "o capacete pula", "desce", "pousa", "AMASSA", "quica", "a marreta volta", "por cima",
       "desce na frente", "assenta", "guarda"]
NO_AR = (5, 6, 7, 8, 9)            # o corpo no ar (pulinho): sombra no chão
POUSO = 11                         # poeira dos dois lados no pouso
BORRA = (4, 5, 6)                  # o arco de giz da marreta subindo (rastro aprovado; jogo: capivara_rig.gd _borra)


def caixa(t):
    """O meio da caixa de acerto do fim do tick t (a cabeça da marreta tem de estar lá)."""
    hb = LINHA["ticks"][t].get("hb", [])
    if not hb:
        return None
    r = hb[-1]
    return ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)


def mira(p, alvo, a):
    """Põe a marreta no ângulo a com a cabeça (contando o pulinho, air) no alvo."""
    air = p.get("air", 0)
    g = (alvo[0] - CC.CABO * math.cos(math.radians(a)), alvo[1] - air - CC.CABO * math.sin(math.radians(a)))
    p["tool"] = (round(g[0], 1), round(g[1], 1), a)
    return p


def mira_caixa(p, t, a_pref, linha=None):
    """Acha a cabeça da marreta dentro da caixa de acerto do tick t (encolhida 25%) e o ângulo mais perto de a_pref
    em que as duas mãos alcançam o cabo."""
    r = (linha or LINHA)["ticks"][t]["hb"][-1]
    cx, cy, mx, my = (r[0] + r[2]) / 2, (r[1] + r[3]) / 2, (r[2] - r[0]) * 0.25, (r[3] - r[1]) * 0.25
    braco = C.RIG["arm"][0] + C.RIG["arm"][1] - 1.0
    melhor = None
    for da in range(0, 60):
        for a in (a_pref - da, a_pref + da):
            for fx in (0, -1, 1):
                for fy in (0, -1, 1):
                    q = mira(dict(p), (cx + fx * mx, cy + fy * my), a)
                    g = q["tool"]
                    pb = C.add(g[:2], C.rot((-9, 0), g[2]))
                    d = max(math.dist(CC.ombro(q, "f"), g[:2]), math.dist(CC.ombro(q, "b"), pb))
                    if d <= braco and (melhor is None or abs(fx) + abs(fy) < melhor[0]):
                        melhor = (abs(fx) + abs(fy), q["tool"])
            if melhor is not None and melhor[0] == 0:
                break
        if melhor is not None:
            break
    if melhor is None:
        print("  aviso: tick %d sem pegada que alcance" % t)
        return mira(p, ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2), a_pref)
    p["tool"] = melhor[1]
    return p


def poses():
    r = ANDOU
    T0, F0 = -10, 12                                   # pés da guarda no mundo
    ks = [
        # 0 pisa: o pé da frente dá um passo e a marreta vai para trás e para baixo (Gancho do chat antigo, aprovado)
        K(r[0], 8, 0, 3, 0.94, 4, 8, (T0, 0, 4), (F0 + 8, -7, -14), "esforco", 10, mao=(-12, 8), a=140,
          tool_back=True, ombro=(-3, 1)),
        # 1 agacha e se inclina; a marreta lá atrás, deitada no chão; a cabeça olha para a frente
        K(r[1], 24, 2, 10, 0.8, 8, 16, (T0 - 2, 0, 4), (F0 + 10, 0, 0), "esforco", 20, chao=(152, 0, -0.95),
          tool_back=True, ombro=(-2, 2), pescoco=(1, 1)),
        # 2 agacha mais fundo, o pé de trás escorrega para trás; a marreta continua no chão atrás
        K(r[2], 30, 3, 12, 0.76, 10, 18, (T0 - 8, 0, 10), (F0 + 10, 0, 0), "esforco", 24, chao=(156, 0, -1.05),
          tool_back=True, ombro=(-2, 2), pescoco=(2, 1)),
        # 3 ESTOURA: as pernas empurram, o corpo sobe e a marreta passa por BAIXO do corpo, rente ao chão
        K(r[3], 12, 3, 2, 1.0, 8, 6, (T0 + 4, 0, 12), (F0 + 10, 0, -2), "grito", 8, chao=(96, 2, 0.25),
          ombro=(2, 1), pescoco=(1, 0)),
        # 4 SOBE · TOC!: estica para cima, a marreta sobe pela frente
        K(r[4], 8, 3, -5, 1.16, -2, -8, (T0 + 12, -4, 34), (F0 + 10, -1, 10), "grito", -24, ombro=(8, -3),
          pescoco=(1, -2), air=-4),
        # 5 por cima: no pulinho, a marreta passa por cima da cabeça
        K(r[5], -12, 0, -2, 1.24, -8, -34, (T0 + 14, -4, 30), (F0 + 9, -2, 20), "grito", -34, ombro=(0, -5),
          pescoco=(0, -3), helmet_dy=-3, air=-13),
        # 6 passa do ponto, arqueada para trás
        K(r[6], -18, 0, -1, 1.2, -14, -42, (T0 + 15, -6, 32), (F0 + 9, -3, 22), "grito", -24, ombro=(0, -4),
          helmet_dy=-4, air=-16),
        # 7 no alto: encolhe as pernas, a marreta atrás da cabeça
        K(r[7], -12, 0, 0, 1.06, -8, -28, (T0 + 15, -10, 30), (F0 + 9, -8, 20), "meio", -6, ombro=(0, -3),
          helmet_dy=-6, air=-17, tool_back=True),
        # 8 o capacete pula
        K(r[8], -8, 0, 0, 0.96, 2, -14, (T0 + 16, -14, 25), (F0 + 9, -12, 15), "meio", 8, helmet_dy=-8, air=-14,
          tool_back=True),
        # 9 desce: as pernas esticam para pousar
        K(r[9], -6, 0, 0, 1.04, 4, -8, (T0 + 15, -4, 12), (F0 + 9, -2, 6), "esforco", 16, helmet_dy=-3, air=-7,
          tool_back=True),
        # 10 pousa
        K(r[10], -2, 0, 2, 1.0, 2, -2, (T0 + 14, 0, 4), (F0 + 9, 0, 0), "esforco", 20, air=-1, tool_back=True),
        # 11 AMASSA: o capacete bate de volta
        K(r[11], 12, 0, 9, 0.76, 12, 12, (T0 + 13, 0, 0), (F0 + 10, 0, 0), "esforco", -18, helmet_dy=3,
          tool_back=True),
        # 12 quica
        K(r[12], 5, 0, 2, 1.06, 2, 4, (T0 + 13, 0, 0), (F0 + 10, 0, 0), "normal", -8, tool_back=True),
    ]
    for t, a in ((4, -30), (5, -104), (6, -122)):
        mira_caixa(ks[t], t, a)
    for t, (g, a) in {7: ((-8, -60), -124), 8: ((-8, -59), -124), 9: ((-7, -58), -123), 10: ((-6, -56), -122),
                      11: ((-1, -44), -116), 12: ((1, -50), -106)}.items():
        ks[t]["tool"] = (g[0], g[1], a)
    # volta: a marreta vem de trás, por cima da cabeça, e desce na frente; os pés vão para a guarda
    g = guarda(r[-1] + 2)
    ini = ks[-1]
    chaves = [(13, (4, -48, -82)), (14, (20, -40, -20)), (15, (14, -39, 2)), (16, (15, -38, 12))]
    for t, tl in chaves:
        u = (t - 12) / (N - 1 - 12)
        p = entre(ini, g, 1 - (1 - u) ** 2)
        p["tool"] = tl
        p["face"] = "normal"
        if tl[2] < -90:
            p["tool_back"] = True
        else:
            p.pop("tool_back", None)
        ks.append(p)
    ks.append(g)
    for p in ks:
        CC.no_chao(p)
    assert len(ks) == N, len(ks)
    return ks


def fx(t, p):
    """Efeitos soltos no tick t (formato do jogo: capivara_rig.gd _solta_fx)."""
    if t == 1:                                         # a marreta bate no chão lá atrás
        hx, _ = CC.ponta(p)
        return [["poeira", round(hx, 1), 0, 2, -1]]
    if t == 3:
        return [["poeira", round(p["feet"][0][0] - 4, 1), 0, 2, -1]]
    if t == POUSO:
        return [["poeira", round(p["feet"][0][0] - 4, 1), 0, 2, -1], ["poeira", round(p["feet"][1][0] + 4, 1), 0, 2, 1]]
    return []


def confere():
    ks = poses()
    CC.confere("gancho", ks)
    for t in range(PREP, PREP + ATIVO):
        hx, hy = CC.ponta(ks[t])
        hy += ks[t].get("air", 0)
        hb = LINHA["ticks"][t]["hb"][-1]
        ok = hb[0] <= hx <= hb[2] and hb[1] <= hy <= hb[3]
        print(f"  tick {t}: cabeça ({hx:.0f}, {hy:.0f}) caixa {[round(v) for v in hb[:4]]} {'ok' if ok else 'FORA'}")


# ---------------------------------------------------------------- prancha
def antes():
    rig = json.load(open(os.path.join(ROOT, "data/arena_teste/capivara_rig.json"), encoding="utf-8"))["poses"]
    out = {}
    for nome in ("parado", "gancho_prep", "gancho"):
        q = dict(rig[nome])
        q["tool"] = tuple(q.get("tool", (16, -36, 20)))
        q["feet"] = [tuple(f) for f in q.get("feet", [(-10, 0, 5), (12, 0, 0)])]
        q["curva"] = q.pop("bend", 0)
        for ch in ("gira", "gira_longe"):
            q.pop(ch, None)
        out[nome] = q
    return out


def prancha(saida=os.path.join(ROOT, "art/out/arena/gancho_prancha.png")):
    from svg import doc, queue, render_all
    W = 2000
    lab, tb = C.label, C.text_block
    AZ, LA, CI = "#3b6fb6", "#d98a1c", "#8a7f76"
    ks = poses()
    b = [""]
    b.append(lab(40, 62, "Capivara · GANCHO, leve ▲ (ação 8)", 46, anchor="start"))
    b.append(lab(40, 104, "Hoje o Gancho tem 2 poses. Proposta: corpo inteiro, como os leves aprovados — pisa, "
                          "agacha, o quadril sobe primeiro e ESTOURA para cima num pulinho; muda só o desenho.",
                 22, anchor="start", weight=500))
    y = 130
    # ---- ANTES
    an = antes()
    b.append(C.card(20, y, W - 40, 250))
    b.append(lab(40, y + 42, "ANTES (o que tem hoje)", 26, anchor="start", col=CI))
    b.append(tb(40, y + 80, ["2 poses: agacha", "(marreta atrás) e", "estica para cima; a", "mola vai de uma",
                             "para a outra"], 18))
    gy = y + 205
    for j, (nome, rot) in enumerate([("parado", "guarda"), ("gancho_prep", "agacha"), ("gancho", "estica · TOC!"),
                                     ("parado", "volta")]):
        cx = 300 + j * 300
        b.append(f'<rect x="{cx}" y="{gy}" width="290" height="10" rx="3" fill="#d9c7a6"/>')
        b.append(MC.fig(an[nome], cx + 120, gy, 1.3))
        b.append(lab(cx + 145, gy + 30, rot, 15, weight=600, col=CI))
    y += 266
    # ---- AGORA: tick a tick
    b.append(C.card(20, y, W - 40, 700))
    b.append(lab(40, y + 42, "AGORA (tick a tick)", 26, anchor="start"))
    b.append(tb(40, y + 80, ["o pé da frente pisa;", "agacha fundo e arrasta", "a marreta rente ao chão;",
                             "o quadril sobe primeiro", "(peito e cabeça ficam);", "ESTOURA para cima num", "pulinho:",
                             "a marreta sobe pela", "frente — TOC! — e passa", "por cima da cabeça; no", "alto, esticada e",
                             "arqueada, o capacete", "pula; cai, AMASSA no", "pouso e a marreta volta", "por cima para a",
                             "guarda"], 18))
    MC.faixa_tempo(b, 430, y + 22, 1120, [("preparo", PREP, AZ), ("ativo", ATIVO, "#d42035"), ("segura", SEGURA, LA),
                                          ("volta", VOLTA, CI)],
                   f"= {N} desenhos; no jogo ×2 = {2 * N} ticks ({2 * N / 60:.1f} s)".replace(".", ","))
    pou = lambda x, yy, k: MC.poeira(x - 6 * k, yy, k, -1) + MC.poeira(x + 22 * k, yy, k, 1)            # noqa: E731
    ext = {}
    ext[POUSO] = pou
    ext[3] = lambda x, yy, k: MC.poeira(x - 8 * k, yy, k, -1, 2)                                     # noqa: E731
    MC.tira_ks(b, ks, list(range(0, 9)), ROT[0:9], 300, y + 360, 185, 1.25, hit=4, ono="TOC!", extra=ext)
    MC.tira_ks(b, ks, list(range(9, N)), ROT[9:N], 300, y + 660, 185, 1.25, extra=ext)
    y += 716
    # ---- ALCANCE
    b.append(C.card(20, y, W - 40, 330))
    b.append(lab(40, y + 42, "ALCANCE (não muda)", 26, anchor="start", col=CI))
    b.append(tb(40, y + 80, ["as caixas de acerto", "de hoje (vermelho);", "a cabeça da marreta", "passa dentro delas",
                             "nos 3 ticks do ativo"], 18))
    k = 1.7
    for j, t in enumerate((3, 4, 5, 6)):
        cx = 420 + j * 360
        gy = y + 290
        x0 = cx + 120
        b.append(f'<rect x="{cx}" y="{gy}" width="330" height="10" rx="3" fill="#d9c7a6"/>')
        b.append(MC.fig(ks[t], x0, gy, k))
        for r in LINHA["ticks"][t].get("hb", []):
            b.append(f'<rect x="{x0 + r[0] * k:.1f}" y="{gy + r[1] * k:.1f}" width="{(r[2] - r[0]) * k:.1f}" '
                     f'height="{(r[3] - r[1]) * k:.1f}" fill="#d42035" fill-opacity="0.12" stroke="#d42035" '
                     f'stroke-width="2" stroke-dasharray="6 4"/>')
        b.append(lab(cx + 165, gy + 30, f"{t} · {ROT[t]}", 15, weight=600))
    y += 346
    # ---- nota
    b.append(C.card(20, y, W - 40, 150))
    b.append(tb(40, y + 38, [
        "Muda (precisa do seu sim): só o desenho do Gancho — 18 desenhos no lugar de 2 poses; sombra no chão no pulinho; "
        "poeira no ESTOURA e no pouso.",
        "Não mudam: tempos (4 · 3 · 3 · 8, ×2 no jogo), dano, lançamento (80°, para cima), os 13 px que ela anda, "
        "as caixas de acerto e o TOC!.",
        "No ar (leve ▲ pulando) usa os mesmos desenhos."], 19))
    y += 166
    H = int(y)
    b[0] = f'<rect width="{W}" height="{H}" fill="#a9e0e8"/>'
    defs = V.filtros(C.PLAYER) + (f'<style>@font-face{{font-family:"Fredoka";src:url(data:font/woff2;base64,'
                                  f'{P.FONTE}) format("woff2");}}</style>')
    queue(doc(W, H, "".join(b), defs), saida[:-4] + ".svg", saida, W, H, 1)
    render_all()
    print("ok:", saida, W, H)


if __name__ == "__main__":
    V.usa("C")
    confere()
    prancha()
