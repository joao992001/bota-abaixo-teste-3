"""Ação 10 do processo do movimento: o ARÍETE, leve correndo (prancha aprovada em 2026-12-17).

Correndo, encolhe com a marreta na barriga e o quadril mergulha; se lança e CORRE QUICANDO com a marreta firme na
frente, de cabeça baixa (a marreta não balança: o corpo quica em volta dela); FREIA derrapando com os pés na frente,
arqueada para trás; para e a cabeça passa do ponto; volta à guarda.

Muda só o desenho. Não mudam: tempos (preparo 3 · ativo 6 · volta 12 = 21 desenhos; ×2 no jogo), dano, lançamento,
os 121 px andados, as caixas de acerto e o PUF!. Cortar o vento: meia-lua de giz na frente da marreta, do tamanho da
velocidade; poeira nos pés (só no chão). No jogo: golpes_arena.py rig → capivara_golpes_rig.json › ariete.

Uso: python3 art/src/personagens/ariete_capivara.py → art/out/arena/ariete_confere.png (conferência com a prancha)
"""
import json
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
NUM = CC.NUM["ariete"]
PREP, ATIVO, VOLTA = NUM["prep"], NUM["ativo"], NUM["volta"]
N = PREP + ATIVO + NUM["segura"] + VOLTA
LINHA = json.load(open(os.path.join(ROOT, "data/arena_teste/golpes_capivara.json"), encoding="utf-8"))["golpes"]["ariete"]
ANDOU = []                                   # a raiz no mundo em cada tick (o passo dx do jogo, somado)
for _t in LINHA["ticks"][:N]:
    ANDOU.append((ANDOU[-1] if ANDOU else 0) + _t.get("dx", 0))
FIRME = (31.0, -29.0, -2.0)                  # a marreta no ativo: a mesma em todos os ticks (a caixa não muda)
QUICA = (4, 6, 8)                            # os dois pés no ar: sombra no chão
PISA = (3, 5, 7)                             # um pé no chão: poeira atrás
FREIA = (9, 10)                              # derrapa: poeira grande no pé da frente
VENTO = tuple(range(PREP, PREP + ATIVO))     # meia-lua de giz na frente da marreta (cortar o vento)
ROT = ["encolhe", "o quadril mergulha", "se lança", "INVESTE · PUF!", "quica", "pisa", "quica", "pisa", "quica",
       "FREIA", "derrapa", "para", "a cabeça passa", "assenta"] + ["volta"] * 6 + ["guarda"]


def _firme(p):
    """No ativo a marreta fica parada na frente (o corpo quica em volta dela)."""
    p["tool"] = FIRME
    p.pop("tool_back", None)
    p.pop("swap", None)
    return p


def poses():
    """Os 21 desenhos (pés no mundo; a raiz anda o que o jogo anda)."""
    r = ANDOU
    ks = [
        # 0 encolhe: a marreta vem para a barriga, o corpo baixa; o pé da frente pisa
        K(r[0], 12, -1, 4, 0.9, -8, 0, (r[0] - 16, -4, 30), (r[0] + 12, 0, -5), "esforco", -8, mao=(9, 9), a=-4,
          ombro=(-1, 1)),
        # 1 o quadril mergulha (o peito fica): passa por cima do pé que pisou
        K(r[1], 6, -3, 8, 0.82, -18, -10, (r[1] + 2, -9, 10), (r[0] + 12, 0, 8), "esforco", -14, mao=(10, 9), a=-6,
          ombro=(-2, 1)),
        # 2 se lança: o pé de trás empurra, a marreta vai para a frente
        K(r[2], 26, 2, 4, 0.9, -16, -4, (r[2] + 15, -3, -8), (r[0] + 13, -2, 32), "esforco", -22, mao=(13, 3),
          a=-4, ombro=(2, 0)),
        # 3 INVESTE: cabeça baixa, o pé de trás (agora na frente) pisa, a outra perna estica atrás
        K(r[3], 38, 8, 3, 0.84, 4, 14, (r[3] + 12, 0, -8), (r[3] - 22, -3, 44), "grito", -36, ombro=(6, 1),
          pescoco=(3, 0)),
        # 4 quica: os dois pés no ar, o corpo sobe em volta da marreta
        K(r[4], 36, 7, -6, 1.02, 8, 20, (r[4] - 17, -8, 42), (r[4] + 10, -9, -18), "grito", -28, ombro=(5, 2),
          pescoco=(2, 0)),
        # 5 pisa: o pé de perto cai embaixo do corpo, a outra perna atrás
        K(r[5], 34, 6, 4, 0.86, 4, 22, (r[5] - 19, -5, 40), (r[5] + 8, 0, -6), "grito", -36, ombro=(6, 1),
          pescoco=(2, 1)),
        # 6 quica
        K(r[6], 34, 6, -6, 1.02, 8, 20, (r[6] + 10, -9, -18), (r[6] - 17, -8, 42), "grito", -28, ombro=(5, 2),
          pescoco=(2, 0)),
        # 7 pisa: agora o pé de longe
        K(r[7], 32, 6, 4, 0.86, 4, 22, (r[7] + 8, 0, -6), (r[7] - 19, -5, 40), "grito", -36, ombro=(6, 1),
          pescoco=(2, 1)),
        # 8 quica (mais baixo: já perdendo a força)
        K(r[8], 30, 6, -4, 1.0, 6, 18, (r[8] - 16, -6, 36), (r[8] + 12, -7, -16), "grito", -26, ombro=(5, 2),
          pescoco=(1, 0)),
        # 9 FREIA: os pés na frente, arqueada para trás, a marreta sobe para a frente (por cima da cabeça)
        K(r[9], -20, 4, 8, 0.84, -16, -18, (r[9] - 2, 0, 8), (r[9] + 30, 0, -24), "esforco", 26, mao=(19, -9),
          a=-46, ombro=(-1, -1)),
        # 10 derrapa: os dois pés escorregam junto
        K(r[10], -16, 4, 7, 0.86, -16, -18, (r[9] + 1, 0, 6), (r[9] + 32, 0, -22), "esforco", 30, mao=(19, -8),
          a=-42, ombro=(-1, -1)),
        # 11 para: a marreta começa a descer pela frente
        K(r[11], -2, 4, 4, 0.92, -6, -2, (r[9] + 1, 0, 4), (r[9] + 32, 0, -14), "esforco", 18, mao=(17, -4), a=-24),
        # 12 a cabeça passa do ponto (olho meio fechado); a marreta vai junto para baixo
        K(r[12], 14, 4, 2, 0.97, 6, 26, (r[9] + 1, 0, 4), (r[9] + 32, 0, -10), "meio", 4, mao=(14, 4), a=16,
          pescoco=(2, 1)),
        # 13 assenta
        K(r[13], 7, 2, 2, 0.95, 0, 8, (r[9] + 1, 0, 3), (r[9] + 32, 0, -6), "normal", 6, mao=(14, 4), a=12),
    ]
    for t in range(PREP, PREP + ATIVO):
        _firme(ks[t])
    # volta: a raiz não anda mais (dx 0); os pés vão para a guarda (o da frente dá um passinho para trás)
    ini = ks[-1]
    g = guarda(r[-1])
    falta = N - len(ks)
    for i in range(1, falta + 1):
        u = 1 - (1 - i / falta) ** 2
        p = entre(ini, g, u)
        if 0 < i < falta:
            f1 = p["feet"][1]
            p["feet"][1] = (f1[0], round(f1[1] - 5 * (1 - abs(2 * u - 1)), 1), f1[2])
        ks.append(p)
    for p in ks:
        CC.no_chao(p)
    assert len(ks) == N, len(ks)
    return ks


def fx(t, p):
    """Efeitos soltos no tick t (no formato do jogo: capivara_rig.gd _solta_fx, px do bicho, x para a frente)."""
    pe = p["feet"]
    if t in PISA:                                # atrás do pé que pisa (o que está no chão)
        x = max(f[0] for f in pe if f[1] >= 0)
        return [["poeira", round(x - 6, 1), 0, 2, -1]]
    if t in FREIA:
        return [["poeira", round(pe[1][0] + 8, 1), 0, 4 if t == 9 else 2, 1]]
    return []


# ---------------------------------------------------------------- conferência (lado a lado com a prancha aprovada)
def confere():
    CC.confere("ariete", poses())


def prancha(saida=os.path.join(ROOT, "art/out/arena/ariete_confere.png")):
    from svg import doc, queue, render_all
    ks = poses()
    W, k, cel = 2000, 1.9, 240
    b = [C.label(40, 60, "Aríete (ação 10) — conferência das poses do jogo com a prancha aprovada", 36,
                 anchor="start")]
    for linha, ticks in enumerate((range(0, 7), range(7, 14), range(14, N))):
        y = 330 + linha * 330
        for j, t in enumerate(ticks):
            cx = 40 + j * (cel + 40)
            p = ks[t]
            x = cx + 70
            b.append(f'<rect x="{cx}" y="{y}" width="{cel + 30}" height="10" rx="3" fill="#d9c7a6"/>')
            if t in QUICA:
                b.append(f'<ellipse cx="{x + p["dx"] * k:.1f}" cy="{y + 2}" rx="{24 * k:.1f}" ry="{4 * k:.1f}" '
                         f'fill="#2a1a2e" opacity="0.18"/>')
            b.append(MC.fig(p, x, y, k))
            for e in fx(t, p):
                b.append(MC.poeira(x + e[1] * k, y, k * (1.2 if e[3] > 2 else 0.8), e[4], e[3]))
            if t in VENTO:
                hx, hy = CC.ponta(p)
                vel = LINHA["ticks"][t].get("dx", 0)
                rr = (8 + vel) * k
                b.append(f'<path d="M{x + (hx + 12) * k:.1f},{y + hy * k - rr:.1f} q{rr * 0.9:.1f},{rr:.1f} 0,'
                         f'{2 * rr:.1f}" stroke="#fffaf0" stroke-width="{4 * k:.1f}" fill="none" '
                         f'stroke-linecap="round"/>')
            b.append(C.label(cx + (cel + 30) / 2, y + 32, f"{t} · {ROT[t]}", 15, weight=600,
                             col="#d42035" if ROT[t].isupper() or "!" in ROT[t] else C.INK))
            b.append(C.label(cx + (cel + 30) / 2, y + 52, f"andou {ANDOU[t]}", 13, col="#8a7f76"))
    H = 1100
    b.insert(0, f'<rect width="{W}" height="{H}" fill="#a9e0e8"/>')
    defs = V.filtros(C.PLAYER) + (f'<style>@font-face{{font-family:"Fredoka";src:url(data:font/woff2;base64,'
                                  f'{P.FONTE}) format("woff2");}}</style>')
    queue(doc(W, H, "".join(b), defs), saida[:-4] + ".svg", saida, W, H, 1)
    render_all()
    print("ok:", saida)


if __name__ == "__main__":
    V.usa("C")
    confere()
    prancha()
