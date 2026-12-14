"""Quadros de movimento dos 4 bichos para a ARENA DE TESTE (etapa 3, 2026-12-14).

Nada é redesenhado: cada pose sai da MESMA função que escolhe a pose nos vídeos aprovados (`pose_livre` da cena de
cada bicho: kit_anim, ariranha_anim, tatu_anim, tamandua_anim), desenhada pela mesma função de corpo dos vídeos, com o
filtro "adesivo" e o papel ("rough") por cima. Estados: parado (com a respiração da camada de atuação), corre, no ar
(pela velocidade vertical), pouso, esquiva (chão para a frente, chão para trás, no ar) e, na ariranha, a cambalhota
dos pulos no ar.

A cor do jogador é pintada na hora pelo jogo: cada pose é desenhada 2 vezes (cor branca e cor preta). Como o desenho
é linear na cor do jogador (svg.shade mistura linear), qualquer cor = base + máscara × cor, onde base = quadro com cor
preta e máscara = quadro branco − quadro preto. 1 imagem + 1 máscara por pose servem os 4 jogadores (o shader do jogo
é game/arena/bicho.gdshader). O script confere essa conta com as cores de verdade.

Uso: python3 art/src/personagens/quadros_arena.py            → os 4 bichos (um processo para cada)
     python3 art/src/personagens/quadros_arena.py tatu       → só um
Saída: art/out/game/arena/bichos/<bicho>/*.png (copiadas para game/assets/arena/bichos/) e
       data/arena_teste/quadros.json (o que o jogo lê: quadros de cada estado, posição de cada imagem, passo da corrida).
"""
import json
import math
import os
import shutil
import subprocess
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
sys.path.insert(0, os.path.join(AQUI, ".."))
ROOT = os.path.abspath(os.path.join(AQUI, "../../.."))
OUT = os.path.join(ROOT, "art/out/game/arena/bichos")
GAME = os.path.join(ROOT, "game/assets/arena/bichos")
DADOS = os.path.join(ROOT, "data/arena_teste/quadros.json")
TMP = "/tmp/claude-0/quadros_arena"
BICHOS = ["capivara", "ariranha", "tatu", "tamandua"]
ESC = 2                                  # imagens em 2× (como o resto do jogo)
CAIXA = (-160, -210, 160, 50)            # mundo desenhado (px de jogo, pés na origem), cortado depois pelo alfa
VYS = [-1000, -700, -450, -250, -80, 80, 250, 450, 700, 1000]     # amostras da pose no ar (px/s, + = caindo)
RESPIRA = 46                             # ticks de uma respiração (atuacao.py, passo 5)
N_RESPIRA = 6
BRANCO, PRETO = "#ffffff", "#000000"


def _modulo(bicho):
    import kit_anim as KA
    import animatic as AN
    if bicho == "capivara":
        return KA, KA.CenaKit, (lambda: AN.Lutador("Azul", "azul", 0, 1, 0)), None
    if bicho == "ariranha":
        import ariranha_anim as M
        return M, M.CenaAri, (lambda: M.L_("Azul", "azul", 0, 1, 0, "ariranha")), M._CORES_ARI
    if bicho == "tatu":
        import tatu_anim as M
        return M, M.CenaTatu, (lambda: M.L_("Azul", "azul", 0, 1, 0, "tatu")), M._CORES_TATU
    import tamandua_anim as M
    return M, M.CenaTam, (lambda: M.L_("Azul", "azul", 0, 1, 0, "tamandua")), M._CORES_TAM


def _respira(p, t):
    """A respiração da guarda (atuacao.py, passo 5), no tick t."""
    p = dict(p)
    r = math.sin(2 * math.pi * t / RESPIRA)
    p["sq"] = p.get("sq", 1.0) * (1 + 0.022 * r)
    p["head"] = p.get("head", 0) + 1.6 * math.sin(2 * math.pi * t / RESPIRA - 1.0)
    p["curva"] = p.get("curva", 0) + 1.5 * math.sin(2 * math.pi * t / RESPIRA - 0.5)
    return p


def sequencias(bicho):
    """Estado → lista de poses (dicts), tiradas da pose_livre do vídeo do bicho."""
    M, Cena, novo, _ = _modulo(bicho)
    import animatic as AN
    f, rival = novo(), AN.Lutador("Rosa", "rosa", 4000, -1, 0)
    cena = Cena("quadros", "", [f, rival], [], 1)
    f._salto = -999
    pl = cena.pose_livre
    out = {}

    def reset(**kw):
        f.x, f.y, f.vx, f.vy, f.face = 0.0, 0.0, 0.0, 0.0, 1
        f.esq_t, f.esq_dir, f.pouso, f.lancado, f.travado = 0, 0, 0, False, 0
        f.estado, f.golpe, f.preso, f.semctrl, f.congela = "livre", None, 0, 0, 0
        for k, v in kw.items():
            setattr(f, k, v)

    reset()
    guarda = pl(f)
    out["parado"] = [_respira(guarda, round(i * RESPIRA / N_RESPIRA)) for i in range(N_RESPIRA)]
    # corrida: o ciclo CORRE do vídeo; o passo (px andados por quadro) é medido andando 1 px por chamada
    corre = getattr(M, "CORRE", None) or AN.CORRE
    reset(vx=60.0001)                              # 1 px por tick (DT = 1/60), acima do limiar de 60 px/s
    f.dist = 0.0
    corridas = []
    for _ in range(200):
        k = json.dumps(pl(f), sort_keys=True, default=str)
        if corridas and corridas[-1][0] == k:
            corridas[-1][1] += 1
        else:
            corridas.append([k, 1])
    passo = corridas[1][1]
    out["corre"] = [dict(p) for p in corre]
    # no ar, pela velocidade vertical
    out["ar"] = []
    for vy in VYS:
        reset(y=-60.0, vy=float(vy))
        out["ar"].append(pl(f))
    reset()
    f.pouso = 3
    out["pouso"] = [pl(f)]
    # esquiva: um quadro por tick, do 1º ao último
    n = round(AN.ESQ["duracao"] * 60)
    for nome, kw in (("esquiva", dict(esq_dir=1)), ("esquiva_tras", dict(esq_dir=-1)),
                     ("esquiva_ar", dict(esq_dir=1, y=-60.0))):
        seq = []
        for t in range(n, 0, -1):
            reset(esq_t=t, **kw)
            seq.append(pl(f))
        out[nome] = seq
    # quem apanha (etapa 4): preso no chão (tremendo: 2 quadros), travado (choque) e rodando (lançado: o jogo gira
    # a imagem em volta de spin_c, como o "spin" do desenho)
    out["apanha"] = []
    for t in (0, 1):
        reset(preso=10, estado="preso")
        cena.t = t
        out["apanha"].append(pl(f))
    cena.t = 0
    reset(travado=5, estado="travado")
    out["travado"] = [pl(f)]
    reset(semctrl=10, estado="lancado", y=-60.0, vx=100.0, vy=-100.0)
    roda = dict(pl(f))
    roda["spin"] = 0.0
    out["roda"] = [roda]
    if bicho == "ariranha":                        # 2º e 3º pulo: cambalhota (14 ticks), na subida
        seq = []
        for u in range(14):
            reset(y=-60.0, vy=-600.0)
            cena.t, f._salto = 100, 100 - u
            seq.append(pl(f))
        cena.t = 0
        out["salto"] = seq
    return out, passo, n


def _svg(bicho, pose, col):
    import piloto as P
    from svg import doc
    x0, y0, x1, y1 = CAIXA
    w, h = (x1 - x0) * ESC, (y1 - y0) * ESC
    import capivara as C
    C._n[0] = 0                                  # o giz é sorteado por um contador: zerado, as 2 cores saem iguais
    corpo = P.corpo(pose, col, 0, 0, 1, 1, ' filter="url(#adesivo)"')
    body = f'<g filter="url(#rough)"><g transform="scale({ESC}) translate({-x0},{-y0})">{corpo}</g></g>'
    defs = P.defs()
    if pose.get("_sub"):                         # Tchibum: só a cabeça fora d'água (kit_anim.defs: sob_agua)
        defs += ('<clipPath id="sob_agua" clipPathUnits="userSpaceOnUse"><rect x="-300" y="-300" width="600" '
                 'height="299.2"/></clipPath>')
    return doc(w, h, body, defs), w, h


def gera(bicho):
    """Roda num processo só deste bicho (cada vídeo troca a função de corpo do piloto ao ser importado)."""
    import numpy as np
    from PIL import Image
    import capivara as C
    from svg import queue, render_all
    M, _, _, cores = _modulo(bicho)
    if cores is not None:
        cores.update({BRANCO, PRETO, *C.PLAYER})
    seqs, passo, n_esq = sequencias(bicho)
    unicas, mapa = {}, {}
    for est, lst in seqs.items():
        mapa[est] = []
        for p in lst:
            k = json.dumps(p, sort_keys=True, default=str)
            if k not in unicas:
                unicas[k] = (f"q{len(unicas):02d}", p)
            mapa[est].append(unicas[k][0])
    prova = [unicas[json.dumps(seqs[e][0], sort_keys=True, default=str)][0] for e in ("parado", "corre")]
    dest = os.path.join(OUT, bicho)
    shutil.rmtree(dest, ignore_errors=True)
    quadros, erro, fora = renderiza(bicho, {n: p for n, p in unicas.values()}, dest, prova)
    spin_c = list(seqs["roda"][0].get("spin_c", (0, -38)))
    man = {"escala": ESC, "passo_corre": passo, "spin_c": spin_c, "respira": RESPIRA, "esquiva_ticks": n_esq, "vys": VYS,
           "quadros": quadros, "estados": mapa}
    with open(f"{dest}/quadros.json", "w") as fh:
        json.dump(man, fh)
    print(f"{bicho}: {len(quadros)} imagens · passo da corrida {passo} px · corre {len(mapa['corre'])} quadros · "
          f"conferência da cor: erro médio {max(erro):.2f}/255, {100 * fora[0] / max(1, fora[1]):.2f}% dos pixels "
          f"com mais de 10/255", flush=True)


def renderiza(bicho, poses, dest, prova=(), tag_tmp=""):
    """Desenha cada pose ({nome: pose}) 2 vezes (cor branca e preta) e grava base + máscara em dest/. Devolve
    ({nome: [x, y] do canto}, erros da conferência de cor, [pixels fora, pixels]). prova = nomes conferidos com a
    cor de verdade."""
    import numpy as np
    from PIL import Image
    import capivara as C
    from svg import queue, render_all
    tmp = os.path.join(TMP, bicho + tag_tmp)
    shutil.rmtree(tmp, ignore_errors=True)
    os.makedirs(tmp)
    unicas = {k: (k, v) for k, v in poses.items()}
    for nome, p in unicas.values():
        for tag, col in (("b", BRANCO), ("p", PRETO)):
            svg, w, h = _svg(bicho, p, col)
            queue(svg, f"{tmp}/{nome}_{tag}.svg", f"{tmp}/{nome}_{tag}.png", w, h, 1)
    for i, nome in enumerate(prova):                # conferência: cor de verdade × base + máscara × cor
        p = next(q for nm, q in unicas.values() if nm == nome)
        svg, w, h = _svg(bicho, p, C.PLAYER[i * 2])
        queue(svg, f"{tmp}/{nome}_cor.svg", f"{tmp}/{nome}_cor.png", w, h, 1)
    print(f"{bicho}: {len(unicas)} poses, renderizando…", flush=True)
    render_all()
    os.makedirs(dest, exist_ok=True)
    x0, y0 = CAIXA[0], CAIXA[1]
    quadros, erro, fora = {}, [], [0, 0]
    for nome, _p in unicas.values():
        b = np.asarray(Image.open(f"{tmp}/{nome}_b.png").convert("RGBA")).astype(np.float32)
        p = np.asarray(Image.open(f"{tmp}/{nome}_p.png").convert("RGBA")).astype(np.float32)
        a = np.maximum(b[..., 3], p[..., 3])
        ys, xs = np.nonzero(a > 0)
        if len(xs) == 0:
            continue
        l, t, r, bo = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
        base = p[t:bo, l:r]
        masc = np.clip(b[t:bo, l:r, :3] - p[t:bo, l:r, :3], 0, 255)
        Image.fromarray(base.round().astype(np.uint8), "RGBA").save(f"{dest}/{nome}.png", optimize=True)
        Image.fromarray(masc.round().astype(np.uint8), "RGB").save(f"{dest}/{nome}_m.png", optimize=True)
        quadros[nome] = [round(x0 + l / ESC, 2), round(y0 + t / ESC, 2)]
        if nome in prova:
            i = prova.index(nome)
            cor = np.array([int(C.PLAYER[i * 2][k:k + 2], 16) for k in (1, 3, 5)], np.float32) / 255.0
            real = np.asarray(Image.open(f"{tmp}/{nome}_cor.png").convert("RGBA")).astype(np.float32)[t:bo, l:r]
            rec = base[..., :3] + masc * cor
            vis = real[..., 3] > 200
            e = np.abs(rec - real[..., :3]).max(-1)[vis]
            erro.append(float(e.mean()))
            fora[0] += int((e > 10).sum())
            fora[1] += int(vis.sum())
    return quadros, erro or [0.0], fora


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] in BICHOS:
        gera(sys.argv[1])
        sys.exit(0)
    todos = {}
    for bicho in BICHOS:                            # um de cada vez: os renders não podem rodar em paralelo
        subprocess.run([sys.executable, __file__, bicho], check=True)
        with open(os.path.join(OUT, bicho, "quadros.json")) as fh:
            todos[bicho] = json.load(fh)
        g = os.path.join(GAME, bicho)
        os.makedirs(g, exist_ok=True)
        for f in os.listdir(g):                     # só os quadros de movimento (q*); os golpes (g*) ficam
            if f.startswith("q") and f[1:3].isdigit():
                os.remove(os.path.join(g, f))
        shutil.copytree(os.path.join(OUT, bicho), g, ignore=shutil.ignore_patterns("*.json"), dirs_exist_ok=True)
    with open(DADOS, "w") as fh:
        json.dump({"nota": "Gerado por art/src/personagens/quadros_arena.py (não editar à mão): quadros de movimento "
                           "de cada bicho, tirados das poses dos vídeos aprovados. quadros = canto de cima à esquerda "
                           "de cada imagem em px de jogo (pés na origem, olhando para a direita); imagens em 'escala'×.",
                   **{b: todos[b] for b in BICHOS}}, fh, ensure_ascii=False, indent=1)
    print("ok:", DADOS)
