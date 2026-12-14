"""Gabarito das ROTAS GARANTIDAS para o autoteste da arena (etapa 4, 2026-12-14).

Roda as mesmas rotas que cada vídeo aprovado confere com "garantias" (distância × %), na MESMA simulação dos vídeos,
e grava o que aconteceu em cada caso: os golpes começados, os acertos (tick, golpe, % do alvo) e onde os dois
terminaram. A Godot (game/arena/autoteste.gd) repete cada caso com os mesmos botões nos mesmos ticks e compara.

Saída: data/arena_teste/rotas_<bicho>.json (gerado, não editar)
Uso:   python3 art/src/personagens/rotas_arena.py capivara
"""
import json
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
sys.path.insert(0, os.path.join(AQUI, ".."))

ROOT = os.path.abspath(os.path.join(AQUI, "../../.."))
DUR = 90
PCTS = (0, 50, 100, 150)
DISTS = range(20, 140, 2)


def _registra(Cena, G):
    """Cena que anota começos e acertos por CHAVE de golpe (o log dos vídeos só tem o nome)."""
    class CenaR(Cena):
        def comeca(s, f, g):
            Cena.comeca(s, f, g)
            s.reg.append([s.t, "comeca", f.nome, g])

        if hasattr(Cena, "comeca_tat"):
            def comeca_tat(s, f, nome):
                Cena.comeca_tat(s, f, nome)
                s.reg.append([s.t, "comeca", f.nome, nome])

        if hasattr(Cena, "comeca_ari"):
            def comeca_ari(s, f, nome):
                Cena.comeca_ari(s, f, nome)
                s.reg.append([s.t, "comeca", f.nome, nome])

        if hasattr(Cena, "comeca_esp") and not hasattr(Cena, "comeca_tat") and not hasattr(Cena, "comeca_ari"):
            def comeca_esp(s, f, nome):                 # o kit da capivara (CenaKit)
                Cena.comeca_esp(s, f, nome)
                s.reg.append([s.t, "comeca", f.nome, nome])

        def acerta(s, a, b, g, ponto, mult=1.0):
            Cena.acerta(s, a, b, g, ponto, mult)
            s.reg.append([s.t, "acerta", a.nome, b.nome, g["nome"], round(b.pct, 2)])

        def choque(s, a, b):
            s.reg.append([s.t, "choque", a.nome, b.nome])
            Cena.choque(s, a, b)
    return CenaR


def roteiro(botoes):
    """Os botões da rota como em garantias(): o 1º no tick 2; cada seguinte repetido a cada 4 ticks (10 vezes)."""
    rot = []
    for i, bt in enumerate(botoes):
        bt = tuple(bt) if isinstance(bt, (tuple, list)) else (bt,)
        rot += [(2 + i * 4 + k, "A") + bt for k in range(0, 40, 4)] if i else [(2, "A") + bt]
    return rot


def capivara():
    import animatic as AN
    CenaR = _registra(AN.Cena, AN.G)
    rotas = [("Cutucão → Batida → Revés", ["leve", "leve", "leve"], 0),
             ("Cutucão → Batida → Emenda", ["leve", "leve", "pesado"], 0),
             ("Rasteira → Gancho", [("leve", "baixo"), ("leve", "cima")], 0),
             ("Roda → Meteoro", ["leve", ("leve", "baixo")], -200)]
    out = []
    for nome, botoes, alt in rotas:
        rot = roteiro(botoes)
        casos = []
        for pct in PCTS:
            for d in DISTS:
                a, b = AN.Lutador("A", "azul", 0, 1, 0), AN.Lutador("B", "rosa", d, -1, pct)
                a.y = b.y = float(alt)
                c = CenaR("", "", [a, b], rot, DUR)
                c.reg = []
                c.L[0].pulo_hold = c.L[1].pulo_hold = 0
                if alt:
                    for f in c.L:
                        f.pulos_ar = 0
                c.roda()
                casos.append({"pct": pct, "d": d, "reg": c.reg,
                              "fim": [round(a.x, 2), round(a.y, 2), round(b.x, 2), round(b.y, 2)]})
        out.append({"nome": nome, "alt": alt, "pulos_ar": 0 if alt else None,
                    "roteiro": [[t, n] + list(x) + ([None] if len(x) == 1 else []) for t, n, *x in rot], "casos": casos})
    return out


def tatu():
    """Rotas garantidas do tatu (tatu_anim.py: garantias): o jogador perfeito aperta o próximo botão a cada tick até ele
    entrar (CenaFila); distâncias da soma das larguras a 160, % de 0 a 150."""
    import tatu_anim as TA
    CenaR = _registra(TA.CenaFila, None)
    out = []
    for nome, fila, espera in TA.ROTAS:
        casos = []
        for pct in range(0, 151, 10):
            d0 = int(TA.par(TA.L_("a", "azul", 0, 1, 0, "tatu"), TA.L_("b", "rosa", 0, 1)))
            for d in range(d0, 161, 2):
                a = TA.L_("Azul", "azul", 0, 1, 0, "tatu")
                r = TA.L_("Rosa", "rosa", d, -1, pct)
                c = CenaR("t", "", [a, r], [], 90, fila=fila)
                c.reg = []
                c.roda()
                casos.append({"pct": pct, "d": d, "reg": c.reg,
                              "fim": [round(a.x, 2), round(a.y, 2), round(r.x, 2), round(r.y, 2)]})
        out.append({"nome": nome, "alt": 0, "fila": [list(x) + [None] * (2 - len(x)) for x in fila],
                    "bichos": ["tatu", "capivara"], "casos": casos})
    return out


def ariranha():
    """Rotas garantidas da ariranha (ariranha_anim.py: garantias): o jogador perfeito (CenaFila); no ar, os dois
    começam na altura da rota (ela no topo de um pulo; o rival no chão ou no ar)."""
    import ariranha_anim as M
    CenaR = _registra(M.CenaFila, None)
    out = []
    for nome, fila, espera, y0 in M.ROTAS:
        casos = []
        for pct in range(0, 151, 10):
            d0 = 40 if y0 else int(M.par(M.L_("a", "azul", 0, 1, 0, "ariranha"), M.L_("b", "rosa", 0, 1)))
            for d in range(d0, 141, 2):
                a = M.L_("Azul", "azul", 0, 1, 0, "ariranha")
                r = M.L_("Rosa", "rosa", d, -1, pct)
                if y0:
                    a.y, r.y = y0
                c = CenaR("t", "", [a, r], [], 90, fila=fila)
                c.reg = []
                c.roda()
                casos.append({"pct": pct, "d": d, "reg": c.reg,
                              "fim": [round(a.x, 2), round(a.y, 2), round(r.x, 2), round(r.y, 2)]})
        out.append({"nome": nome, "alt": list(y0) if y0 else 0, "fila": [list(x) + [None] * (2 - len(x)) for x in fila],
                    "bichos": ["ariranha", "capivara"], "casos": casos})
    return out


def cenas(mod, Cena, lista):
    """As cenas do vídeo aprovado, inteiras: quem está onde, o roteiro de botões e o que aconteceu."""
    CenaR = _registra(Cena, None)
    out = []
    for c in lista:
        ini = [{"nome": f.nome, "x": f.x, "y": f.y, "face": f.face, "pct": f.pct,
                "bicho": getattr(f, "bicho", "capivara"), "barra": getattr(f, "barra", 0.0) / 100.0} for f in c.L]
        c.__class__ = CenaR
        c.reg = []
        quadros = []
        while c.t < c.dur:
            c.passo()
            if c.t % 10 == 0:
                quadros.append([c.t] + [[round(f.x, 2), round(f.y, 2)] for f in c.L])
        out.append({"nome": c.titulo, "dur": c.dur, "lutadores": ini,
                    "roteiro": [[t, n] + list(x) + [None] * (2 - len(x)) for t, n, *x in c.roteiro],
                    "reg": c.reg, "pos": quadros})
    return out


if __name__ == "__main__":
    bicho = sys.argv[1]
    rotas = globals()[bicho]()
    DUR_ = DUR
    if bicho == "capivara":
        import animatic as AN
        extra = cenas(AN, AN.Cena, AN.cenas())
        import kit_anim as KA
        extra += cenas(KA, KA.CenaKit, KA.cenas())
    elif bicho == "tatu":
        import tatu_anim as TA
        extra = cenas(TA, TA.CenaTatu, TA.cenas())
    elif bicho == "ariranha":
        import ariranha_anim as AR_
        extra = cenas(AR_, AR_.CenaAri, AR_.cenas())
    dest = os.path.join(ROOT, "data/arena_teste/rotas_%s.json" % bicho)
    with open(dest, "w") as fh:
        json.dump({"nota": "Gerado por art/src/personagens/rotas_arena.py: rotas garantidas do vídeo aprovado, caso a caso "
                           "(distância × %), para o autoteste da arena comparar. Não editar.",
                   "dur": DUR, "rotas": rotas, "cenas": extra}, fh, ensure_ascii=False, separators=(",", ":"))
    n = sum(len(r["casos"]) for r in rotas)
    print(dest, n, "casos", os.path.getsize(dest) // 1024, "KB")
