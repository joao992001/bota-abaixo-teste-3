"""Ação 9 do processo do movimento: a RASTEIRA, leve ▼ (aprovada num chat paralelo; refeita em 2026-12-17 pelos
quadros do vídeo daquele chat, que o usuário mandou).

Da guarda a marreta vai para trás e para baixo, raspa o chão atrás (poeira) enquanto ela agacha e se inclina; ela
DISPARA num bote comprido e baixo — a perna de trás esticada, o peito quase deitado — e a marreta varre rente ao
chão de trás para a frente: ZÁS!; segura deitada; levanta o tronco aos poucos, o pé de trás volta e assenta na guarda.

Muda só o desenho. Não mudam: tempos (preparo 3 · ativo 3 · segura 2 · volta 7 = 15 desenhos; ×2 no jogo), dano,
levantado (85°) e tontura, os 5 px que ela anda, as caixas de acerto, o ZÁS! e o encadeamento ▼ → ▲ (Gancho).

Uso: python3 art/src/personagens/rasteira_capivara.py → art/out/arena/rasteira_confere.png (conferência)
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
NUM = CC.NUM["rasteira"]
PREP, ATIVO, SEGURA, VOLTA = NUM["prep"], NUM["ativo"], NUM["segura"], NUM["volta"]
N = PREP + ATIVO + SEGURA + VOLTA
LINHA = json.load(open(os.path.join(ROOT, "data/arena_teste/golpes_capivara.json"), encoding="utf-8"))["golpes"]["rasteira"]
ANDOU = []
for _t in LINHA["ticks"][:N]:
    ANDOU.append((ANDOU[-1] if ANDOU else 0) + _t.get("dx", 0))
ROT = ["marreta para trás", "raspa o chão", "agacha e inclina", "DISPARA", "ZÁS!", "varre", "segura deitada",
       "segura", "levanta o peito", "o pé volta", "sobe", "assenta", "quase", "guarda", "guarda"]
BORRA = (3, 4, 5)                  # o arco de giz da marreta varrendo (rastro aprovado)
RETO = (3,)                        # a marreta chega em linha reta, rente ao chão (varrida)


def poses():
    r = ANDOU
    T0, F0 = -10, 12                                   # pés da guarda no mundo
    TL, FL = -26, 22                                   # pés no bote (mundo): a perna de trás estica, a da frente avança
    ks = [
        # 0 a marreta vai para trás e para baixo; o corpo fica em pé, um pouco para trás
        K(r[0], -4, -1, 1, 1.04, -4, -6, (T0, 0, 4), (F0, 0, 0), "esforco", 8, mao=(-14, 8), a=150, tool_back=True,
          ombro=(-3, 0)),
        # 1 raspa o chão atrás: agacha, a cabeça da marreta arrasta (poeira)
        K(r[1], 8, -1, 6, 0.88, 4, 8, (T0 - 2, 0, 2), (F0, 0, 0), "esforco", 16, chao=(150, 0, -0.9),
          tool_back=True, ombro=(-3, 1)),
        # 2 agacha mais e se inclina para a frente; a marreta continua lá atrás, no chão
        K(r[2], 22, 2, 10, 0.8, 8, 18, (T0 - 4, 0, 6), (F0 + 2, -3, -8), "esforco", 22, chao=(138, 0, -0.7),
          tool_back=True, ombro=(-2, 2), pescoco=(1, 1)),
        # 3 DISPARA: bote comprido e baixo, a cabeça olha para a frente; a marreta varre rente ao chão
        K(r[3], 44, 8, 11, 0.8, 6, 8, (TL, -2, 30), (FL, 0, -10), "grito", -26, ombro=(7, 2), pescoco=(4, 0)),
        # 4 ZÁS!
        K(r[4], 46, 9, 12, 0.78, 8, 12, (TL, -1, 34), (FL, 0, -10), "grito", -18, ombro=(7, 2), pescoco=(4, 0)),
        # 5 varre
        K(r[5], 46, 9, 12, 0.78, 8, 14, (TL, -1, 34), (FL, 0, -10), "grito", -8, ombro=(6, 2), pescoco=(3, 1)),
        # 6 segura deitada (a cabeça baixa mais um pouco)
        K(r[6], 45, 9, 12, 0.79, 8, 18, (TL, 0, 30), (FL, 0, -10), "esforco", 2, ombro=(6, 2), pescoco=(3, 1)),
        # 7 segura
        K(r[7], 44, 8, 12, 0.8, 8, 16, (TL, 0, 28), (FL, 0, -10), "esforco", 6, ombro=(5, 2), pescoco=(2, 1)),
        # 8 levanta o peito primeiro
        K(r[8], 40, 8, 11, 0.8, 6, 22, (TL, 0, 26), (FL, 0, -8), "esforco", 8, chao=(28, 0, 0.95), ombro=(4, 2)),
        # 9 o pé de trás volta (no ar)
        K(r[9], 32, 6, 9, 0.85, 4, 18, (TL + 10, -6, 18), (FL, 0, -6), "esforco", 8, chao=(32, 0, 0.9),
          ombro=(3, 1)),
        # 10 sobe
        K(r[10], 24, 4, 6, 0.9, 2, 14, (T0 + 1, 0, 8), (FL, 0, -4), "esforco", 6, chao=(36, 1, 0.85), ombro=(2, 1)),
        # 11 assenta; o pé da frente recolhe
        K(r[11], 16, 2, 3, 0.95, 1, 11, (T0 + 3, 0, 6), (FL - 4, -4, -2), "normal", 4, chao=(38, 3, 0.8)),
    ]
    for t, a in ((3, 14), (4, 10), (5, 10)):
        GA.mira_caixa(ks[t], t, a, LINHA)
    for t in (6, 7):                                  # segura: a marreta fica onde varreu
        ks[t]["tool"] = ks[5]["tool"]
    g = guarda(r[-1] + 2)
    ini = ks[-1]
    falta = N - len(ks)
    for i in range(1, falta + 1):
        u = i / falta
        p = entre(ini, g, 1 - (1 - u) ** 2)
        ks.append(p)
    for p in ks:
        CC.no_chao(p)
    assert len(ks) == N, len(ks)
    return ks


def fx(t, p):
    """Poeira (formato do jogo: capivara_rig.gd _solta_fx): a marreta raspando atrás, o bote e a varrida."""
    if t in (1, 2):
        hx, _ = CC.ponta(p)
        return [["poeira", round(hx, 1), 0, 2 if t == 1 else 1, -1]]
    if t == 3:
        return [["poeira", round(p["feet"][0][0] - 4, 1), 0, 3, -1]]
    if t == 4:
        hx, _ = CC.ponta(p)
        return [["poeira", round(hx + 8, 1), 0, 2, 1]]
    return []


def confere():
    ks = poses()
    CC.confere("rasteira", ks)
    for t in range(PREP, PREP + ATIVO):
        hx, hy = CC.ponta(ks[t])
        hb = LINHA["ticks"][t]["hb"][-1]
        ok = hb[0] <= hx <= hb[2] and hb[1] <= hy <= hb[3]
        print(f"  tick {t}: cabeça ({hx:.0f}, {hy:.0f}) caixa {[round(v) for v in hb[:4]]} {'ok' if ok else 'FORA'}")


def prancha(saida=os.path.join(ROOT, "art/out/arena/rasteira_confere.png")):
    """Conferência: os 15 desenhos (para olhar ao lado dos quadros do vídeo do chat antigo)."""
    from svg import doc, queue, render_all
    ks = poses()
    W = 2000
    b = [""]
    b.append(C.label(40, 60, "Rasteira (ação 9) — os 15 desenhos do jogo (conferir com o vídeo aprovado)", 34,
                     anchor="start"))
    ext = {t: (lambda tt: (lambda x, yy, k: "".join(MC.poeira(x + e[1] * k, yy, k, e[4], e[3]) for e in fx(tt, ks[tt]))))(t)
           for t in range(N) if fx(t, ks[t])}
    MC.tira_ks(b, ks, list(range(0, 8)), ROT[0:8], 60, 330, 235, 1.5, hit=4, ono="ZÁS!", extra=ext)
    MC.tira_ks(b, ks, list(range(8, N)), ROT[8:N], 60, 640, 235, 1.5, extra=ext)
    H = 700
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
