"""Golpes dos bichos para a ARENA DE TESTE (etapa 4, 2026-12-14).

Nada é redesenhado nem inventado: a linha do tempo de cada golpe (o desenho de cada tick, as caixas de acerto e o
passo à frente) sai da MESMA simulação dos vídeos aprovados, e os números (dano, preso, lançamento, recarga) dos
mesmos dicionários. O jogo (game/arena/lutador.gd + golpes.gd) toca a linha do tempo e resolve os acertos com as
mesmas regras (animatic.py: colisoes, choque, acerta).

Saída, por bicho:
  game/assets/arena/bichos/<bicho>/g*.png (+ _m.png)   o desenho de cada tick (base + máscara da cor, como os quadros)
  data/arena_teste/golpes_<bicho>.json                 linha do tempo por tick de cada golpe (gerado, não editar)
  data/bichos/<bicho>.json  → "golpes", "entradas"     números de cada golpe (o "corpo" fica como está)

Uso: python3 art/src/personagens/golpes_arena.py capivara   (um bicho por processo: cada vídeo troca o desenho)
     python3 art/src/personagens/golpes_arena.py capivara --sem-imagens   (só os números e a linha do tempo)
"""
import json
import os
import shutil
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
sys.path.insert(0, os.path.join(AQUI, ".."))
import quadros_arena as QA  # noqa: E402

ROOT = QA.ROOT
OUT = os.path.join(ROOT, "art/out/game/arena/golpes")
GAME = QA.GAME
DADOS = os.path.join(ROOT, "data/arena_teste")
NUMEROS = ("nome", "botao", "prep", "ativo", "segura", "volta", "congela", "atordoa", "dano", "angulo", "forca",
           "forca_por", "reacao")


def _r(v, n=2):
    return round(float(v), n)


def _chave(p):
    return json.dumps(p, sort_keys=True, default=str)


# ---------------------------------------------------------------- capivara (animatic.py + coreografia.py)
def capivara():
    """A capivara: os golpes da C2 (data/golpes.json) com os quadros e caixas da coreografia, exatamente como o
    animatic.py os toca (Cena.atualiza): pose fr[gt], passo rdx[gt] (parado pelo rival à frente), caixas hb[gt]. O
    Pilão para no ar no preparo (sobe rdy), despenca a 1500 px/s segurando o último quadro da queda até pousar e, ao
    pousar, pula para o quadro da onda (as caixas da onda acertam com os números da onda)."""
    import animatic as AN
    import coreografia as CO
    G = AN.G
    poses, golpes = {}, {}

    def linha(nome, erro=False):
        fr, hb, (rdx, rdy) = AN.golpe_dados(nome, erro)
        g = G[nome]
        n = CO.total(nome, erro)
        ticks = []
        for t in range(n):
            q = _chave(fr[t])
            poses.setdefault(q, dict(fr[t]))
            tk = {"q": q, "f": CO.fase_do_tick(nome, t, erro), "dx": _r(rdx[t])}
            k = nome
            if nome == "pilao" and t >= g["prep"] + CO.PILAO_QUEDA:
                k = "pilao_onda"
            tk["hb"] = [[_r(r[0]), _r(r[1]), _r(r[2]), _r(r[3]), k, "a"] for r in hb[t]] if t < len(hb) else []
            if nome == "pilao":
                q0 = g["prep"]
                if t < q0:
                    tk.update(vy=0.0, g=0.0, dy=_r(rdy[t]))
                elif t < q0 + CO.PILAO_QUEDA:
                    tk.update(vy=float(g["queda_vel"]), g=0.0)
                    if t == q0 + CO.PILAO_QUEDA - 1:
                        tk["cai"] = True            # ainda no ar: segura este quadro até pousar
            ticks.append(tk)
        return ticks

    for nome in G:
        if not isinstance(G[nome], dict) or "prep" not in G[nome]:
            continue
        d = {"ticks": linha(nome)}
        if nome == "marretada":                       # errou (nada no ativo): fica presa
            d["erro"] = {"em": G[nome]["prep"] + G[nome]["ativo"], "ticks": linha(nome, True)}
        if nome == "pilao":                           # pousou na queda: vai para o quadro da onda
            d["pousa"] = {"ate": G[nome]["prep"] + CO.PILAO_QUEDA, "vai": G[nome]["prep"] + CO.PILAO_QUEDA}
        if G[nome].get("onde") == "ar" and nome != "pilao":
            d["ar_controle"] = True                  # no ar a capivara ainda freia/acelera (animatic: andar no ar)
        golpes[nome] = d
    # números (data/golpes.json, aprovados na C2)
    num = {}
    for nome, g in G.items():
        if not isinstance(g, dict) or "prep" not in g:
            continue
        e = {k: g.get(k) for k in NUMEROS}
        e["volta_erro"] = g.get("volta_erro")
        e["recarga"] = g.get("recarga")
        e["paira"] = g.get("paira")
        e["zera_vx"] = "sempre" if nome == "ariete" else ("chao" if g.get("avanco") else None)
        enc = {}
        for x in g.get("encadeia", []):
            if x == "pulo":
                e["pulo_cancela"] = True
            elif x == "batida":
                enc["leve"] = "batida"
            elif x == "reves":
                enc["leve"] = "reves"
            elif x == "emenda":
                enc["pesado"] = "emenda"
            elif x == "gancho":
                enc["leve_cima"] = "gancho"
            elif x == "meteoro":
                enc["leve_baixo"] = "meteoro"
        e["encadeia"] = enc
        num[nome] = e
    o = G["pilao"]["onda"]
    num["pilao_onda"] = dict(num["pilao"], nome="Pilão (onda)", dano=o["dano"], angulo=o["angulo"], forca=o["forca"],
                             forca_por=o.get("forca_por", o.get("por")), reacao=o["reacao"], atordoa=None,
                             congela=3)
    regras = {"janela_encadeia": ["segura", "volta"], "encadeia_so_leve": True, "pulo_cancela_qualquer": True,
              "termina_ao_pousar": False, "recarga_pesado": 54,
              "correndo": "ariete", "nota": "animatic.py: pode_encadear = acertou, segura ou volta, golpe leve; pulo "
                                             "cancela qualquer golpe que acertou na segura"}
    entradas = {"chao": {"leve": "cutucao", "leve_cima": "gancho", "leve_baixo": "rasteira", "pesado": "marretada"},
                "ar": {"leve": "roda", "leve_cima": "gancho", "leve_baixo": "meteoro", "pesado": "pilao"}}
    return poses, golpes, num, entradas, regras


BICHOS = {"capivara": capivara}


def gera(bicho, imagens=True):
    poses, golpes, num, entradas, regras = BICHOS[bicho]()
    nomes = {}
    for i, k in enumerate(poses):
        nomes[k] = f"g{i:03d}"
    for d in golpes.values():
        for lst in [d["ticks"]] + ([d["erro"]["ticks"]] if "erro" in d else []):
            for tk in lst:
                tk["q"] = nomes[tk["q"]]
    print(f"{bicho}: {len(golpes)} golpes, {len(poses)} desenhos")
    quadros = None
    dest = os.path.join(OUT, bicho)
    if imagens:
        M = QA._modulo(bicho)
        cores = M[3]
        import capivara as C
        if cores is not None:
            cores.update({QA.BRANCO, QA.PRETO, *C.PLAYER})
        shutil.rmtree(dest, ignore_errors=True)
        quadros, erro, fora = QA.renderiza(bicho, {nomes[k]: p for k, p in poses.items()}, dest, tag_tmp="_golpes")
        g = os.path.join(GAME, bicho)
        os.makedirs(g, exist_ok=True)
        for f in os.listdir(g):
            if f.startswith("g") and f[1:4].isdigit():
                os.remove(os.path.join(g, f))
        for f in os.listdir(dest):
            shutil.copy(os.path.join(dest, f), g)
    else:
        ant = os.path.join(DADOS, f"golpes_{bicho}.json")
        quadros = json.load(open(ant))["quadros"] if os.path.exists(ant) else {}
    with open(os.path.join(DADOS, f"golpes_{bicho}.json"), "w") as fh:
        json.dump({"nota": f"Gerado por art/src/personagens/golpes_arena.py {bicho} (não editar à mão): linha do tempo "
                           "por tick de cada golpe, tirada da simulação do vídeo aprovado. q = desenho (quadros: canto "
                           "de cima à esquerda em px de jogo, imagens em 'escala'×); hb = caixas de acerto [x0, y0, x1, "
                           "y1, golpe, grupo] em px a partir dos pés, olhando para a direita; dx = passo à frente; f = "
                           "fase; vy/g/dy/cai = física do golpe naquele tick.",
                   "escala": QA.ESC, "quadros": quadros, "golpes": golpes}, fh, ensure_ascii=False)
    p = os.path.join(ROOT, "data/bichos", f"{bicho}.json")
    d = json.load(open(p))
    d["golpes"] = num
    d["entradas"] = entradas
    d["regras_golpe"] = regras
    with open(p, "w") as fh:
        json.dump(d, fh, ensure_ascii=False, indent=2)
    print("ok:", os.path.join(DADOS, f"golpes_{bicho}.json"), "e", p)


if __name__ == "__main__":
    gera(sys.argv[1], "--sem-imagens" not in sys.argv)
