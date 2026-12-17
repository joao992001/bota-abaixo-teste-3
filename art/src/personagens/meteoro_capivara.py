"""Ação 11 do processo do movimento: o METEORO, leve ▼ no ar (proposta para aprovação, 2026-12-17).

Família do corpo inteiro aprovado (corpo_capivara.py) e da bíblia do piloto: no ar ela ENCOLHE as pernas e a marreta
sobe pela frente; ESTICA para cima com a marreta no alto; passa do ponto, arqueada, a marreta atrás da cabeça; o
QUADRIL VIRA antes do peito; o peito vira e a marreta vem por cima; ela MERGULHA de cabeça, as pernas esticam para
trás e a marreta desce pela frente até embaixo dos pés: BLAM!; CRAVA com as pernas esticadas; passa do ponto
ENROLADA em bola em cima da marreta; desenrola e volta à guarda.

Muda só o desenho. Não mudam: tempos (preparo 5 · ativo 4 · segura 3 · volta 8 = 20 desenhos; ×2 no jogo), dano,
cravado (−75°), os 22 px que ela anda no preparo, as caixas de acerto (da frente até embaixo dos pés) e o BLAM!.

Uso: python3 art/src/personagens/meteoro_capivara.py → art/out/arena/meteoro_prancha.png
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import capivara as C  # noqa: E402
import combo_capivara as CC  # noqa: E402
import corpo_capivara as CB  # noqa: E402
import gancho_capivara as GA  # noqa: E402
import marretada_capivara as MC  # noqa: E402
import piloto as P  # noqa: E402
import visual as V  # noqa: E402

ROOT = C.ROOT
K, entre, guarda = CB.K, CB.entre, CB.guarda
NUM = CC.NUM["meteoro"]
PREP, ATIVO, SEGURA, VOLTA = NUM["prep"], NUM["ativo"], NUM["segura"], NUM["volta"]
N = PREP + ATIVO + SEGURA + VOLTA
LINHA = json.load(open(os.path.join(ROOT, "data/arena_teste/golpes_capivara.json"), encoding="utf-8"))["golpes"]["meteoro"]
ANDOU = []
for _t in LINHA["ticks"][:N]:
    ANDOU.append((ANDOU[-1] if ANDOU else 0) + _t.get("dx", 0))
ROT = ["encolhe", "ESTICA", "passa do ponto", "o quadril vira", "o peito vira", "MERGULHA", "BLAM!", "CRAVA",
       "crava", "ENROLA", "bola", "bola", "desenrola", "abre", "solta", "assenta", "quase", "guarda", "guarda",
       "guarda"]
BORRA = (5, 6, 7)                  # o arco de giz da marreta descendo (rastro aprovado)


def KA(rr, lean, dx, dy, sq, curva, hang, pt, pf, *a, **kw):
    """K no ar: os pés andam junto com o corpo (pt/pf medidos da raiz deste tick, não do mundo)."""
    return K(rr, lean, dx, dy, sq, curva, hang, (rr + pt[0],) + tuple(pt[1:]), (rr + pf[0],) + tuple(pf[1:]), *a, **kw)


def poses():
    r = ANDOU
    T0, F0 = -10, 12                                   # pés da guarda (no ar: onde os pés ficariam)
    ks = [
        # 0 encolhe as pernas; a marreta sobe pela frente
        KA(r[0], -2, 0, -2, 1.0, 2, -2, (T0 + 3, -12, 24), (F0 - 2, -14, -12), "esforco", 8),
        # 1 ESTICA para cima, as pernas encolhidas; a marreta no alto
        KA(r[1], -8, 0, -6, 1.12, -4, -14, (T0 + 4, -16, 30), (F0 - 3, -18, -16), "grito", -14, ombro=(0, -4),
          pescoco=(0, -2), helmet_dy=-2),
        # 2 passa do ponto: arqueada para trás, a marreta atrás da cabeça
        KA(r[2], -18, -1, -6, 1.1, -12, -26, (T0 + 5, -14, 34), (F0 - 2, -16, -6), "esforco", -22, ombro=(-2, -4),
          pescoco=(-1, -2), helmet_dy=-3, tool_back=True),
        # 3 o QUADRIL VIRA antes do peito: os joelhos vêm para a frente, o peito ainda arqueado
        KA(r[3], -10, 3, -4, 1.04, -16, -22, (T0 + 10, -18, 4), (F0 + 4, -20, -20), "esforco", -18, ombro=(-2, -3),
          helmet_dy=-2, tool_back=True),
        # 4 o peito vira; a marreta passa por cima da cabeça
        KA(r[4], 16, 3, -2, 1.02, 4, 4, (T0 + 4, -16, 20), (F0 + 2, -14, -14), "grito", -6, ombro=(4, -2),
          pescoco=(2, -1)),
        # 5 MERGULHA: o corpo inclina para a frente, os joelhos dobram para trás, a marreta desce pela frente
        KA(r[5], 30, 4, 0, 1.0, 8, 16, (T0 - 6, -12, 34), (F0 - 4, -8, 14), "grito", 12, ombro=(5, 0),
          pescoco=(3, 0)),
        # 6 BLAM!: o corpo por cima da marreta, as pernas esticam para trás e para cima; a marreta embaixo dos pés
        KA(r[6], 18, 3, 0, 1.06, 4, 18, (T0 - 10, -12, 58), (F0 - 18, -8, 56), "grito", 20, ombro=(4, 1),
          pescoco=(2, 1), helmet_dy=1),
        # 7 CRAVA: as pernas esticadas para trás como o rabo de um cometa, as pontas dos pés esticadas
        KA(r[7], 16, 3, 0, 1.08, 2, 16, (T0 - 14, -16, 66), (F0 - 22, -12, 62), "grito", 24, ombro=(4, 1),
          pescoco=(2, 1), helmet_dy=2),
        # 8 crava
        KA(r[8], 16, 3, 0, 1.06, 2, 16, (T0 - 14, -16, 66), (F0 - 22, -12, 62), "esforco", 26, ombro=(4, 1),
          pescoco=(2, 1), helmet_dy=2),
        # 9 passa do ponto: ENROLA, os joelhos sobem para o peito
        KA(r[9], 22, 3, -4, 0.86, 18, 18, (T0 + 10, -14, 0), (F0 + 2, -16, -10), "esforco", 18, ombro=(3, 2),
          pescoco=(2, 2)),
        # 10 bola em cima da marreta
        KA(r[10], 30, 3, -6, 0.8, 26, 22, (T0 + 14, -16, -6), (F0 + 6, -18, -14), "esforco", 14, ombro=(3, 2),
          pescoco=(2, 2)),
        # 11 bola
        KA(r[11], 28, 3, -6, 0.8, 24, 20, (T0 + 14, -16, -6), (F0 + 6, -18, -14), "meio", 12, ombro=(3, 2),
          pescoco=(2, 2)),
        # 12 desenrola: as pernas descem, a marreta sai de baixo
        KA(r[12], 14, 2, 0, 0.94, 10, 12, (T0 + 2, -10, 10), (F0 + 2, -8, 0), "esforco", 8, ombro=(2, 1)),
        # 13 abre as pernas para pousar
        KA(r[13], 10, 1, 1, 1.0, 4, 8, (T0, -4, 6), (F0 + 2, -3, 0), "normal", 6),
    ]
    for t, a in ((5, 40), (6, 80), (7, 92), (8, 92)):
        GA.mira_caixa(ks[t], t, a, LINHA)
    for t, (g, a) in {0: ((16, -40), -50), 1: ((4, -60), -92), 2: ((-6, -58), -128), 3: ((-8, -56), -138),
                      4: ((6, -60), -86)}.items():
        ks[t]["tool"] = (g[0], g[1], a)
    for t in (9, 10, 11):                              # a marreta fica embaixo; o corpo enrola em cima dela
        g = ks[8]["tool"]
        ks[t]["tool"] = (g[0] + 1, g[1] - 3 * (t - 8), g[2] - 4 * (t - 8))
    ks[12]["tool"] = (14, -34, 50)
    ks[13]["tool"] = (16, -36, 30)
    g = guarda(r[-1] + 2)
    ini = ks[-1]
    falta = N - len(ks)
    for i in range(1, falta + 1):
        u = i / falta
        ks.append(entre(ini, g, 1 - (1 - u) ** 2))
    assert len(ks) == N, len(ks)
    return ks


def fx(t, p):
    """Sem poeira: tudo acontece no ar (a poeira do pouso é do pulo)."""
    return []


def confere():
    ks = poses()
    CC.confere("meteoro", ks)
    for t in range(PREP, PREP + ATIVO):
        hx, hy = CC.ponta(ks[t])
        hb = LINHA["ticks"][t]["hb"][-1]
        ok = hb[0] <= hx <= hb[2] and hb[1] <= hy <= hb[3]
        print(f"  tick {t}: cabeça ({hx:.0f}, {hy:.0f}) caixa {[round(v) for v in hb[:4]]} {'ok' if ok else 'FORA'}")


# ---------------------------------------------------------------- prancha
CHAO = 46                          # na prancha: o chão fica este tanto abaixo dos pés (ela está no ar)


def tira_ar(b, ks, ticks, x, y, cel, k, hit=None, ono="", caixas=False):
    """Uma tira no ar: linha tracejada na altura dos pés, chão lá embaixo com a sombra, rótulo embaixo."""
    r0 = ks[0]["_r"]
    for j, t in enumerate(ticks):
        cx = x + j * cel
        x0 = cx + 40 * k
        gy = y + CHAO * k
        b.append(f'<rect x="{cx}" y="{gy:.1f}" width="{cel - 6}" height="10" rx="3" fill="#d9c7a6"/>')
        b.append(f'<line x1="{cx + 4}" y1="{y:.1f}" x2="{cx + cel - 10}" y2="{y:.1f}" stroke="#2a1a2e" '
                 f'stroke-width="1.2" stroke-dasharray="3 5" opacity="0.3"/>')
        p = ks[t]
        fx_ = x0 + (p["_r"] - r0) * k
        b.append(f'<ellipse cx="{fx_ + 2 * k:.1f}" cy="{gy + 2:.1f}" rx="{20 * k:.1f}" ry="{3.5 * k:.1f}" '
                 f'fill="#2a1a2e" opacity="0.14"/>')
        if caixas:
            for rr in LINHA["ticks"][t].get("hb", []):
                b.append(f'<rect x="{fx_ + rr[0] * k:.1f}" y="{y + rr[1] * k:.1f}" width="{(rr[2] - rr[0]) * k:.1f}" '
                         f'height="{(rr[3] - rr[1]) * k:.1f}" fill="#d42035" fill-opacity="0.12" stroke="#d42035" '
                         f'stroke-width="2" stroke-dasharray="6 4"/>')
        b.append(MC.fig(p, fx_, y, k))
        if hit is not None and t == hit:
            b.append(CB.efeito(ks, t, fx_, y, k, ono, t + len(ono)))
        rot = ROT[t]
        b.append(C.label(cx + (cel - 6) / 2, gy + 34, f"{t} · {rot}", 15,
                         col="#d42035" if (rot.isupper() or "!" in rot) else C.INK, weight=600))


def prancha(saida=os.path.join(ROOT, "art/out/arena/meteoro_prancha.png")):
    from svg import doc, queue, render_all
    W = 2000
    lab, tb = C.label, C.text_block
    AZ, LA, CI = "#3b6fb6", "#d98a1c", "#8a7f76"
    ks = poses()
    b = [""]
    b.append(lab(40, 62, "Capivara · METEORO, leve ▼ no ar (ação 11)", 46, anchor="start"))
    b.append(lab(40, 104, "Hoje o Meteoro tem 2 poses. Proposta: corpo inteiro — encolhe, estica, o quadril vira "
                          "antes do peito, mergulha e crava embaixo dos pés; muda só o desenho.",
                 22, anchor="start", weight=500))
    y = 130
    # ---- ANTES
    an = MC.antes()
    b.append(C.card(20, y, W - 40, 250))
    b.append(lab(40, y + 42, "ANTES (o que tem hoje)", 26, anchor="start", col=CI))
    b.append(tb(40, y + 80, ["2 poses (as do", "pesado): marreta", "atrás e golpe na", "frente; a mola vai",
                             "de uma para a outra"], 18))
    gy = y + 190
    for j, (nome, rot) in enumerate([("parado", "guarda"), ("pesado_prep", "prepara"), ("pesado_golpe", "golpe · BLAM!"),
                                     ("parado", "volta")]):
        cx = 300 + j * 300
        b.append(f'<rect x="{cx}" y="{gy + 14}" width="290" height="10" rx="3" fill="#d9c7a6"/>')
        b.append(MC.fig(an[nome], cx + 120, gy + 14, 1.3))
        b.append(lab(cx + 145, gy + 46, rot, 15, weight=600, col=CI))
    y += 266
    # ---- AGORA: tick a tick
    b.append(C.card(20, y, W - 40, 760))
    b.append(lab(40, y + 42, "AGORA (tick a tick)", 26, anchor="start"))
    b.append(tb(40, y + 80, ["no ar: encolhe as", "pernas, a marreta", "sobe pela frente;", "ESTICA com a marreta",
                             "no alto; passa do", "ponto, arqueada;", "o QUADRIL vira antes", "do peito; o peito vira",
                             "e a marreta vem por", "cima; MERGULHA de", "cabeça e a marreta", "desce até embaixo",
                             "dos pés: BLAM!;", "CRAVA com as pernas", "esticadas; ENROLA em", "bola; desenrola e",
                             "assenta"], 18))
    MC.faixa_tempo(b, 430, y + 22, 1120, [("preparo", PREP, AZ), ("ativo", ATIVO, "#d42035"), ("segura", SEGURA, LA),
                                          ("volta", VOLTA, CI)],
                   f"= {N} desenhos; no jogo ×2 = {2 * N} ticks ({2 * N / 60:.1f} s)".replace(".", ","))
    tira_ar(b, ks, list(range(0, 10)), 300, y + 300, 166, 1.2, hit=6, ono="BLAM!")
    tira_ar(b, ks, list(range(10, N)), 300, y + 630, 166, 1.2)
    y += 776
    # ---- ALCANCE
    b.append(C.card(20, y, W - 40, 360))
    b.append(lab(40, y + 42, "ALCANCE (não muda)", 26, anchor="start", col=CI))
    b.append(tb(40, y + 80, ["as caixas de acerto", "de hoje (vermelho);", "a cabeça da marreta", "passa dentro delas",
                             "nos 4 ticks do ativo:", "da frente até", "embaixo dos pés"], 18))
    tira_ar(b, ks, [4, 5, 6, 7, 8], 420, y + 250, 300, 1.7, caixas=True)
    y += 376
    # ---- nota
    b.append(C.card(20, y, W - 40, 120))
    b.append(tb(40, y + 38, [
        "Muda (precisa do seu sim): só o desenho do Meteoro — 20 desenhos no lugar de 2 poses; arco de giz na descida "
        "(5–7).",
        "Não mudam: tempos (5 · 4 · 3 · 8, ×2 no jogo), dano, cravado (−75°), os 22 px que ela anda, as caixas de "
        "acerto e o BLAM!."], 19))
    H = y + 140
    b[0] = f'<rect width="{W}" height="{H}" fill="#a9e0e8"/>'
    defs = V.filtros(C.PLAYER) + (f'<style>@font-face{{font-family:"Fredoka";src:url(data:font/woff2;base64,'
                                  f'{P.FONTE}) format("woff2");}}</style>')
    queue(doc(W, H, "".join(b), defs), saida[:-4] + ".svg", saida, W, H, 1)
    render_all()
    print("ok:", saida)


if __name__ == "__main__":
    V.usa("C")
    confere()
    prancha()
