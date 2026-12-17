"""Capivara EM PARTES para o teste de animação por código na arena (2026-12-16, pedido do usuário: "o teste da
capivara em partes, cut-out, animada por código").

Nada é redesenhado: cada peça sai das MESMAS funções do desenho aprovado (capivara.py com o design C do visual.py,
o mesmo que o piloto e os quadros da arena usam), mas solta: tronco (com colete; reto e dobrado), cabeça (uma por
cara, sem capacete), capacete, 2 orelhas, marreta, luva e bota (frente e trás). Processo aprovado em 2026-12-16
(docs/revisoes/processo_movimento.md §5, passo 2: esqueleto mais rico). Braços e pernas não viram imagem: o jogo desenha os tubos de pelo com a mesma conta
(capivara.tube_pts + ik), na hora, para dobrar cotovelo e joelho.

Cada peça é desenhada nas 4 cores de jogador (são poucas e pequenas). A borda de adesivo do design C é feita no
jogo por cima do bicho inteiro (um contorno só, não um por peça).

Uso: python3 art/src/personagens/capivara_partes.py
Saída: game/assets/arena/bichos/capivara_partes/<peça>_<cor>.png e data/arena_teste/capivara_partes.json
       (onde fica a origem de cada peça, as medidas do esqueleto e as cores do pelo).
"""
import json
import os
import shutil
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
sys.path.insert(0, os.path.join(AQUI, ".."))
ROOT = os.path.abspath(os.path.join(AQUI, "../../.."))
GAME = os.path.join(ROOT, "game/assets/arena/bichos/capivara_partes")
DADOS = os.path.join(ROOT, "data/arena_teste/capivara_partes.json")
TMP = "/tmp/claude-0/capivara_partes"
ESC = 3                                   # 3× (a câmera perto amplia; a peça gira sem borrar)
CAIXA = (-70, -70, 90, 50)                # em px de jogo em volta da origem da peça; cortada depois pelo alfa
CARAS = ["normal", "meio", "fecha", "esforco", "forca", "grito", "esquiva", "susto", "apanha"]   # meio/fecha: piscada
CARAS_FIM = ["tonto"]      # desenhadas depois das outras peças (o rabisco do giz das outras não muda)
CURVAS = list(range(-40, 21, 4))   # dobra do tronco (capivara.curva_fn), em graus: o jogo usa a mais perto


def pecas(col):
    import capivara as C
    import visual as V
    out = {"tronco": C.torso_svg(col), "marreta": C.tool_svg(col)}
    for i, ang in enumerate(CURVAS):
        out[f"tronco_{i}"] = C.torso_svg(col, C.curva_fn(ang))
    chapeu = C.ESTILO["chapeu"]                       # a cabeça sai sem capacete e sem orelhas (peças à parte)
    C.ESTILO["chapeu"] = lambda *a, **k: ""
    for e in CARAS:
        out["cabeca_" + e] = C.head_svg(col, e, 0.0, 0.0, (1.2, 0.3))
    C.ESTILO["chapeu"] = chapeu
    out["capacete"] = V.chapeu_C(col, 0.0, "normal", 0.0, orelhas=False)    # origem: o centro da cabeça
    out["orelha_b"] = V.orelha_C(True)                # origem: o furo do capacete
    out["orelha_f"] = V.orelha_C(False)
    out["luva_f"] = C.paw((0, 0), False, 0.0)
    out["luva_b"] = C.paw((0, 0), True, 0.0)
    out["bota_f"] = C.foot((0, 3.5), 0.0, False)          # origem no tornozelo (o desenho põe o pé 3,5 abaixo)
    out["bota_b"] = C.foot((0, 3.5), 0.0, True)
    C.ESTILO["chapeu"] = lambda *a, **k: ""
    for e in CARAS_FIM:                               # tonto (apanhar, 2026-12-17): olho em espiral
        out["cabeca_" + e] = C.head_svg(col, e, 0.0, 0.0, (1.2, 0.3))
    C.ESTILO["chapeu"] = chapeu
    out["marreta_cab"] = cabeca_marreta(col)          # kit (Marretão): só a cabeça da marreta, para inchar sem o cabo
    return out                                        # (peças novas sempre no fim: o giz das outras não muda)


def cabeca_marreta(col):
    """Só a cabeça da marreta do design C (origem: o meio da cabeça; deitada como na marreta, +x = para fora)."""
    import capivara as C
    m = C.tool_svg(col)
    ini = '<g transform="translate(37.5,0) rotate(90)">'
    assert ini in m, "a marreta mudou: ache a cabeça de novo"
    return '<g transform="rotate(90)">' + m[m.index(ini) + len(ini):]


def main():
    import numpy as np
    from PIL import Image
    import piloto as P                                  # liga o design C (visual.usa) e dá os filtros de papel
    import capivara as C
    import visual as V
    from svg import doc, queue, render_all
    shutil.rmtree(TMP, ignore_errors=True)
    os.makedirs(TMP)
    x0, y0, x1, y1 = CAIXA
    w, h = (x1 - x0) * ESC, (y1 - y0) * ESC
    nomes = []
    for i, col in enumerate(C.PLAYER):
        C._n[0] = 0
        for nome, corpo in pecas(col).items():
            body = f'<g filter="url(#rough)"><g transform="scale({ESC}) translate({-x0},{-y0})">{corpo}</g></g>'
            queue(doc(w, h, body, P.defs()), f"{TMP}/{nome}_{i}.svg", f"{TMP}/{nome}_{i}.png", w, h, 1)
            if i == 0:
                nomes.append(nome)
    render_all()
    shutil.rmtree(GAME, ignore_errors=True)
    os.makedirs(GAME)
    origem = {}
    for nome in nomes:
        # o mesmo recorte nas 4 cores (a origem da peça não pode mudar com a cor)
        als = [np.asarray(Image.open(f"{TMP}/{nome}_{i}.png").convert("RGBA"))[..., 3] for i in range(4)]
        ys, xs = np.nonzero(np.maximum.reduce(als) > 0)
        l, t, r, b = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
        for i in range(4):
            Image.open(f"{TMP}/{nome}_{i}.png").convert("RGBA").crop((l, t, r, b)).save(f"{GAME}/{nome}_{i}.png", optimize=True)
        origem[nome] = [round(x0 + l / ESC, 2), round(y0 + t / ESC, 2)]
    man = {
        "nota": "Gerado por art/src/personagens/capivara_partes.py. origem = canto de cima à esquerda da imagem em px "
                "de jogo, a partir da origem da peça (tronco e tronco_<i>: quadril; cabeça e capacete: centro da cabeça; "
                "orelha: furo do capacete; marreta: pegada da frente; marreta_cab: meio da cabeça da marreta; luva: punho; bota: tornozelo). tronco_<i> = tronco "
                "dobrado curvas[i] graus (capivara.curva_fn, giro sobre curva_piv). Orelhas: [x, y, ângulo, de trás] no "
                "capacete, que gira giro_chapeu = [graus, x, y] na cabeça. Imagens em 'escala'×. Medidas do esqueleto e pelo: capivara.py.",
        "escala": ESC, "origem": origem, "caras": CARAS + CARAS_FIM,
        "rig": {k: list(v) if isinstance(v, tuple) else v for k, v in C.RIG.items()},
        "pegadas": [list(g) for g in C.GRIPS],
        "curvas": CURVAS, "curva_piv": [0.0, -9.0],
        "orelhas": [list(o) for o in V.ORELHAS_C], "giro_chapeu": list(V.GIRO_CHAPEU_C),
        "tronco": [list(p) for p in C.TORSO], "cabeca": [list(p) for p in C.HEAD],
        "pelo": {"f": C.FUR, "f_sombra": C.FUR_S, "b": C.FUR_B, "b_sombra": C.FUR_BS, "recorte": C.CAST},
    }
    with open(DADOS, "w") as fh:
        json.dump(man, fh, ensure_ascii=False, indent=1)
    print(f"capivara em partes: {len(nomes)} peças × 4 cores → {os.path.relpath(GAME, ROOT)}")


if __name__ == "__main__":
    main()
