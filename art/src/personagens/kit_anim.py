"""Animação do KIT da capivara (2026-12-14): ▼ Tchibum, ► Redemoinho, ▲ Gêiser e ★ Marretão (SUPER), desenhados tick
a tick no design C, com a MESMA simulação do animatic (física, acerto, congelada, preso/lançado, proteções).

Definição (tempos, dano, recarga): docs/revisoes/especial_capivara.md. Os números moram aqui (ESP/GOLPE) até o combate
poder mudar; aí vão para data/golpes.json. Nada disto está no jogo. Não mexe em animatic.py nem em piloto.py: estende a
cena (CenaKit) e reaproveita o desenho do piloto.

Uso: python3 art/src/personagens/kit_anim.py              → art/out/personagens/kit_capivara.mp4 (as 4 cenas)
     python3 art/src/personagens/kit_anim.py 2            → só a cena 2 (vídeo art/out/personagens/kit_cena2.mp4)
     python3 art/src/personagens/kit_anim.py 2 10,20,30   → cena 2, só esses ticks em PNG (art/out/personagens/kit/)
     python3 art/src/personagens/kit_anim.py log          → só simula e imprime os eventos
"""
import math
import os
import random
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import animatic as AN  # noqa: E402
import piloto as P  # noqa: E402
import atuacao as AT  # noqa: E402
import capivara as C  # noqa: E402
import visual as V  # noqa: E402
import coreografia as CO  # noqa: E402
import anima as A  # noqa: E402
import especial as E  # noqa: E402
from svg import doc, queue, render_all  # noqa: E402

W, H = P.W, P.H
AGUA, AGUA_D, AGUA_L = E.AGUA, E.AGUA_D, E.AGUA_L
OURO = "#ffd84a"

# ---------------------------------------------------------------- números (ticks de 1/60 s)
ESP = {
    "tchibum": {"prep": 10, "max": 40, "min": 6, "vel": 5.0, "ativo": 4, "volta": 20, "recarga": 240},
    "redemoinho": {"prep": 6, "ativo": 24, "volta": 14, "vel": 10.0, "batidas": (0, 8, 16), "recarga": 150},
    "geiser": {"prep": 5, "jato": 6, "sobe": 18, "alt": 224, "recarga": 180},
    "marretao": {"prep": 24, "ativo": 4, "volta": 40, "alcance": 192, "escala": 2.4},
}
GOLPE = {   # mesmo formato de data/golpes.json (o acerto do animatic usa estes campos)
    "tchibum": dict(nome="Tchibum", botao="pesado", congela=5, atordoa=None, dano=8, angulo=85, forca=950, forca_por=10.0,
                    reacao="lancado"),
    "redemoinho": dict(nome="Redemoinho", botao="leve", congela=2, atordoa=10, dano=2, angulo=0, forca=0, forca_por=0.0,
                       reacao="encolhe", palavra="TUM!"),
    "redemoinho_fim": dict(nome="Redemoinho!", botao="pesado", congela=4, atordoa=None, dano=4, angulo=30, forca=760,
                           forca_por=8.0, reacao="lancado", palavra="PLAFT!"),
    "geiser": dict(nome="Gêiser", botao="pesado", congela=4, atordoa=None, dano=6, angulo=80, forca=900, forca_por=9.0,
                   reacao="lancado"),
    "marretao": dict(nome="Marretão", botao="pesado", congela=8, atordoa=None, dano=18, angulo=45, forca=1300,
                     forca_por=16.0, reacao="lancado"),
}
NOMES = {"tchibum": "Tchibum", "redemoinho": "Redemoinho", "geiser": "Gêiser", "marretao": "MARRETÃO (super)"}
V.ONO.update({"Tchibum": "TCHIBUM!", "Redemoinho": "TUM!", "Redemoinho!": "PLAFT!", "Gêiser": "XUÁ!", "Marretão": "KABUM!"})


# ---------------------------------------------------------------- poses-chave (tick, pose, curva)
def chaves(keys, t):
    if t <= keys[0][0]:
        return CO.lerp(keys[0][1], keys[0][1], 0.0)
    for (t0, p0, _), (t1, p1, cv) in zip(keys, keys[1:]):
        if t0 <= t <= t1:
            return CO.lerp(p0, p1, A.ease((t - t0) / (t1 - t0), cv or "io"))
    return CO.lerp(keys[-1][1], keys[-1][1], 0.0)


GUARDA = dict(AN.GUARDA)
SC = (0, -36)
TCH_PREP = [
    (0, {"lean": -4, "sq": 0.86, "dy": 5, "tool": (4, -48, -112), "tool_back": True, "feet": [(-11, 0, 0), (12, 0, 0)],
         "face": "brilho", "ear": 18}, ""),
    (2, {"lean": -8, "sq": 0.8, "dy": 7, "tool": (2, -46, -118), "tool_back": True, "feet": [(-11, 0, 0), (12, 0, 0)],
         "face": "brilho", "ear": 24, "helmet_dy": 2}, "io"),
    (4, {"air": -22, "lean": 20, "sq": 1.16, "tool": (10, -56, -96), "tool_back": True, "feet": [(-9, -2, 30), (6, -1, 20)],
         "face": "esforco", "ear": -26, "spin": 20, "spin_c": SC}, "out"),
    (7, {"air": -32, "lean": 6, "sq": 1.14, "tool": (8, -56, -96), "tool_back": True, "feet": [(-6, -2, 30), (5, -1, 20)],
         "face": "esforco", "ear": -30, "spin": 80, "spin_c": SC, "look": (1.6, 1.4)}, "io"),
    (9, dict(E.MERGULHO, air=-18, spin=124, spin_c=SC), "in"),
]
TCH_EST = [
    (0, {"air": -2, "lean": 2, "sq": 1.26, "head": -12, "tool": (8, -62, -78), "feet": [(-5, -2, 24), (5, -1, 12)],
         "face": "grito", "ear": -32, "look": (0.6, -1.8), "helmet_dy": -3}, ""),
    (2, {"air": -22, "lean": -4, "sq": 1.2, "head": -16, "tool": (6, -64, -80), "feet": [(-6, -3, 22), (6, -2, 10)],
         "face": "grito", "ear": -34, "look": (0.6, -1.8), "helmet_dy": -4}, "out"),
    (3, {"air": -28, "lean": -6, "sq": 1.14, "head": -14, "tool": (4, -64, -84), "feet": [(-7, -5, 20), (6, -4, 6)],
         "face": "grito", "ear": -28, "look": (0.6, -1.8), "helmet_dy": -3}, "out"),
]
TCH_VOLTA = [
    (0, {"air": -30, "lean": -6, "sq": 1.06, "tool": (4, -62, -88), "feet": [(-7, -6, 16), (7, -8, -8)], "face": "satisfeito",
         "ear": -14}, ""),
    (3, {"air": -33, "lean": 0, "sq": 1.0, "tool": (2, -58, -104), "tool_back": True, "feet": [(-8, -8, 10), (8, -10, -10)],
         "face": "satisfeito", "ear": 12}, "out"),
    (8, {"air": -2, "lean": 4, "sq": 1.05, "tool": (8, -52, -114), "tool_back": True, "feet": [(-9, -3, -10), (10, -4, 10)],
         "face": "normal", "ear": 28}, "in"),
    (9, {"lean": 10, "sq": 0.8, "dy": 7, "tool": (14, -30, 20), "feet": [(-12, 0, 0), (13, 0, 0)], "face": "esforco",
         "ear": 22, "helmet_dy": -3}, "lin"),
    (13, {"lean": 6, "sq": 1.04, "dy": -1, "tool": (16, -36, 20), "feet": [(-10, 0, 5), (12, 0, 0)], "face": "satisfeito",
          "ear": -6}, "out"),
    (19, GUARDA, "io"),
]
RED_PREP = [
    (0, {"lean": -10, "sq": 1.04, "tool": (0, -44, 175), "tool_back": True, "feet": [(-11, 0, 0), (12, 0, 0)],
         "face": "brilho", "ear": 12}, ""),
    (3, {"lean": 14, "sq": 0.84, "dy": 6, "tool": (-10, -32, 182), "tool_back": True, "feet": [(-13, 0, 0), (14, 0, 0)],
         "face": "forca", "ear": 20}, "out"),
    (5, {"lean": 18, "sq": 0.82, "dy": 7, "tool": (-12, -30, 186), "tool_back": True, "feet": [(-13, 0, 0), (14, 0, 0)],
         "face": "forca", "ear": 24}, "io"),
]
RED_VOLTA = [
    (0, {"lean": -10, "sq": 0.92, "dy": 3, "tool": (18, -34, 20), "feet": [(-8, 0, 0), (19, 0, -12)], "face": "esforco",
         "ear": 26}, ""),
    (5, {"lean": -16, "sq": 0.88, "dy": 4, "tool": (14, -30, 30), "feet": [(-8, 0, 0), (20, 0, -12)], "face": "satisfeito",
         "ear": 30}, "out"),
    (13, GUARDA, "io"),
]
GEI_PREP = [
    (0, {"lean": 4, "sq": 0.84, "dy": 5, "tool": (14, -32, 40), "feet": [(-12, 0, 0), (13, 0, 0)], "face": "forca",
         "ear": -16}, ""),
    (4, {"lean": 2, "sq": 0.74, "dy": 9, "tool": (12, -28, 50), "feet": [(-13, 0, 0), (14, 0, 0)], "face": "forca",
         "ear": -26, "helmet_dy": 3}, "io"),
]
GEI_SOBE = [
    (0, {"lean": 0, "sq": 1.26, "tool": (4, -62, -84), "feet": [(-4, 0, 12), (4, 0, -10)], "face": "grito", "ear": -34,
         "look": (0.5, -1.8), "helmet_dy": -4}, ""),
    (6, {"lean": -2, "sq": 1.16, "tool": (2, -62, -88), "feet": [(-5, -2, 14), (5, -1, -12)], "face": "grito", "ear": -28,
         "look": (0.5, -1.8)}, "out"),
    (17, {"lean": 0, "sq": 1.02, "tool": (0, -58, -100), "tool_back": True, "feet": [(-8, -8, 10), (8, -10, -10)],
          "face": "satisfeito", "ear": 10}, "io"),
]
MAR_PREP = [
    (0, {"lean": 6, "sq": 0.88, "dy": 4, "tool": (16, -30, 62), "feet": [(-13, 0, 0), (13, 0, 0)], "face": "brilho",
         "ear": 12}, ""),
    (5, {"lean": -8, "sq": 1.08, "tool": (0, -62, -96), "tool_back": True, "feet": [(-13, 0, 0), (12, 0, 0)],
         "face": "forca", "ear": -14}, "out"),
    (12, {"lean": -14, "sq": 1.1, "tool": (-4, -60, -108), "tool_back": True, "feet": [(-14, 0, 0), (12, 0, 0)],
          "face": "brilho", "ear": -18}, "io"),
    (23, {"lean": -16, "sq": 1.12, "tool": (-6, -60, -114), "tool_back": True, "feet": [(-14, 0, 0), (12, 0, 0)],
          "face": "forca", "ear": -20}, "io"),
]
MAR_ATIVO = [
    (0, {"lean": 6, "sq": 1.02, "tool": (10, -58, -40), "feet": [(-14, 0, 0), (14, 0, 0)], "face": "grito", "ear": -10}, ""),
    (1, dict(E.CRAVA), "in"),
    (3, dict(E.CRAVA, sq=0.78, dy=7), "out"),
]
MAR_VOLTA = [
    (0, dict(E.CRAVA, sq=0.78, dy=7), ""),
    (6, dict(E.CRAVA, sq=0.86, dy=5, lean=26, face="esforco"), "out"),
    (20, {"lean": 22, "sq": 0.9, "dy": 4, "tool": (16, -30, 50), "feet": [(-15, 0, 0), (16, 0, 0)], "face": "esforco",
          "ear": 26}, "io"),
    (32, {"lean": 18, "sq": 0.94, "dy": 3, "tool": (16, -32, 46), "feet": [(-14, 0, 0), (15, 0, 0)], "face": "esforco",
          "ear": 20}, "io"),
    (39, GUARDA, "io"),
]


def pose_gira(u):
    """Pião: a marreta dá uma volta a cada 8 t em torno do corpo. Corpo sempre largo: vira de costas de uma vez (flip)
    e a marreta encurta em perspectiva (tool_sx) quando aponta para a câmera; passa atrás do corpo na meia-volta de trás."""
    th = math.radians(45 * u)                    # marreta para a frente nas batidas (u = 0, 8, 16)
    c, sn = math.cos(th), math.sin(th)
    return CO.lerp({"lean": 6, "sq": 0.94, "dy": 2, "tool": (18, -40, -4), "tool_sx": max(0.16, abs(c)), "tool_back": sn > 0.05,
                    "flip": 1.0 if c >= 0 else -1.0, "feet": [(-10, 0, 6 + 3 * sn), (12, 0, -6)], "face": "grito",
                    "ear": -26 + 6 * sn, "head": -4}, {}, 0.0)


def escala_marreta(t):
    """Marretão incha de 1 a 2,4 com um pouco de passa-do-ponto; depois treme de leve."""
    if t < 3:
        return 1.0
    u = min(1.0, (t - 3) / 11)
    c1, c3 = 1.7, 2.7
    back = 1 + c3 * (u - 1) ** 3 + c1 * (u - 1) ** 2
    return 1.0 + 1.4 * back + (0.03 * math.sin(t * 1.7) if t > 14 else 0.0)


def desincha(u):
    if u < 10:
        return 2.4
    return 1.0 + 1.4 * (1 - A.ease(min(1.0, (u - 10) / 8), "io"))


# ---------------------------------------------------------------- cena com o kit
class CenaKit(AN.Cena):
    def __init__(s, *a, barra=None, **kw):
        super().__init__(*a, **kw)
        for f in s.L:
            f.esp = None
            f.cd = {k: 0 for k in ESP}
            f.barra = float((barra or {}).get(f.nome, 0.0))
            f.esp_ar = True

    # ----- botões
    def tenta_(s, f, acao):
        tipo = acao[0]
        if tipo == "solta":
            if f.esp and f.esp["nome"] == "tchibum":
                f.esp["solta"] = True
                return True
            return False
        if f.esp:
            return False
        if tipo == "especial":
            if f.congela or f.travado or f.preso or f.semctrl or f.pouso or not f.livre():
                return False
            nome = {"baixo": "tchibum", "cima": "geiser"}.get(acao[1] if len(acao) > 1 else None, "redemoinho")
            if f.cd[nome] > 0:
                s.texto(f, "recarregando")
                return True
            if not f.no_chao():
                if not f.esp_ar or nome == "tchibum":
                    return False
                f.esp_ar = False
            s.comeca_esp(f, nome)
            return True
        if tipo == "super":
            if f.congela or f.preso or f.semctrl or not f.livre() or not f.no_chao():
                return False
            if f.barra < 100:
                s.texto(f, "barra vazia")
                return True
            f.barra = 0.0
            s.textos.append({"t": s.t, "x": f.x, "y": f.y - 130, "txt": "SUPER!", "cor": "#c98a00"})
            s.comeca_esp(f, "marretao")
            return True
        return super().tenta_(f, acao)

    def comeca_esp(s, f, nome):
        f.esp = {"nome": nome, "t": 0, "fase": "prep", "x0": f.x, "alvos": set(), "hb": [], "arrasta": set()}
        f.golpe, f.estado, f.vx, f.anda, f.inicio = None, "esp", 0.0, 0, None
        if nome != "marretao":
            f.cd[nome] = ESP[nome]["recarga"]
        s.log.append(f"t{s.t:4d} {f.nome}: {NOMES[nome]}")

    def fim_esp(s, f, ar=False):
        e = f.esp
        for k in ("poca", "lam", "zona", "jato", "giro"):
            if k in e and e[k].get("fim") is None:
                e[k]["fim"] = s.t
        f.esp = None
        f.estado = "livre"
        f.inicio = None
        if ar:
            f.esp_ar = False
        else:
            f.vx = 0.0

    # ----- um tick
    def atualiza(s, f):
        for k in f.cd:
            f.cd[k] = max(0, f.cd[k] - 1)
        if f.no_chao() and not f.esp:
            f.esp_ar = True
        if not f.esp:
            return super().atualiza(f)
        if f.congela > 0:
            f.congela -= 1
            return
        e = f.esp
        e["hb"] = []
        getattr(s, "_" + e["nome"])(f, e)
        if f.esp is e:
            e["t"] += 1

    def empurra(s):
        """Quem está no especial não é empurrado: nada por baixo (Tchibum), gira e arrasta (Redemoinho), sobe no jato
        (Gêiser). O Marretão é uma parede: quem encosta nele é afastado na hora."""
        guardados = [f for f in s.L if f.esp]
        for f in guardados:
            f._esq, f.esq_t = f.esq_t, 99
        super().empurra()
        for f in guardados:
            f.esq_t = f._esq
        for a in guardados:
            if a.esp["nome"] != "marretao" or not a.no_chao():
                continue
            for b in s.L:
                if b is a or b.esp or not b.no_chao() or b.esq_t > 0:
                    continue
                d = b.x - a.x
                falta = CO.G_ENCOSTA - abs(d)
                if falta > 0:
                    b.x += ((1 if d > 0 else -1) if d else a.face) * falta

    # ----- os 4 golpes
    def _tchibum(s, f, e):
        Q, t = ESP["tchibum"], e["t"]
        if e["fase"] == "prep":
            f.pose = chaves(TCH_PREP, t)
            f.x += f.face * 3.0
            if t == 2:
                e["poca"] = {"tipo": "poca", "t": s.t, "x": f.x + f.face * 24, "cor": f.cor, "fim": None}
                s.fx.append(e["poca"])
            if t == Q["prep"] - 1:
                e["fase"], e["t0"] = "sub", t + 1
                s.fx.append({"tipo": "espirra", "t": s.t, "x": f.x + f.face * 18, "n": 12, "seed": s.t})
        elif e["fase"] == "sub":
            u = t - e["t0"]
            f.x += f.face * Q["vel"]
            e["poca"]["x"] = f.x
            f.pose = dict(GUARDA, _sub=True, _u=u, face="normal")
            if u % 6 == 0:
                s.fx.append({"tipo": "anel", "t": s.t, "x": f.x})
            if (e.get("solta") and u >= Q["min"]) or u >= Q["max"] - 1:
                e["fase"], e["t1"] = "estouro", t + 1
                s.fx.append({"tipo": "coluna", "t": s.t + 1, "x": f.x, "seed": s.t})
                s.tremor = 4
        elif e["fase"] == "estouro":
            u = t - e["t1"]
            f.pose = chaves(TCH_EST, u)
            if u < Q["ativo"]:
                e["hb"] = [(f.x - 30, -124, f.x + 30, 4)]
                e["g"] = "tchibum"
            if u == Q["ativo"] - 1:
                e["fase"], e["t2"] = "volta", t + 1
        else:
            u = t - e["t2"]
            f.pose = chaves(TCH_VOLTA, u)
            if u == 9:
                s.fx.append({"tipo": "espirra", "t": s.t, "x": f.x, "n": 8, "seed": s.t})
            if u >= Q["volta"] - 1:
                s.fim_esp(f)

    def _redemoinho(s, f, e):
        R, t = ESP["redemoinho"], e["t"]
        if t < R["prep"]:
            f.pose = chaves(RED_PREP, t)
            if t == 2:
                e["lam"] = {"tipo": "lamina", "t": s.t, "x0": f.x - f.face * 20, "x1": f.x + f.face * 20, "fim": None, "seed": s.t}
                s.fx.append(e["lam"])
                s.fx.append({"tipo": "espirra", "t": s.t, "x": f.x, "n": 8, "seed": s.t})
            return
        if t < R["prep"] + R["ativo"]:
            u = t - R["prep"]
            if u == 0:
                e["giro"] = {"tipo": "giro", "t": s.t, "dono": f.nome, "fim": None}
                s.fx.append(e["giro"])
            f.x += f.face * R["vel"]
            e["lam"]["x1"] = f.x + f.face * 20
            f.pose = pose_gira(u)
            if u in R["batidas"]:
                e["alvos"] = set()
                e["hb"] = [s.ret_mundo(f, (4, -74, 72, 0))]
                e["g"] = "redemoinho_fim" if u == R["batidas"][-1] else "redemoinho"
            for o in s.L:
                if o.nome in e["arrasta"] and o.preso > 0 and o.no_chao():
                    o.x = f.x + f.face * 80               # preso no redemoinho: vai junto na frente
                    o.vx = f.face * R["vel"] * 60
            return
        u = t - R["prep"] - R["ativo"]
        if u == 0 and e.get("giro"):
            e["giro"]["fim"] = s.t
        f.x += f.face * R["vel"] * max(0.0, 1 - u / 8)
        e["lam"]["x1"] = f.x + f.face * 20
        f.pose = chaves(RED_VOLTA, u)
        if u == 0:
            s.fx.append({"tipo": "espirra", "t": s.t, "x": f.x + f.face * 24, "n": 10, "seed": s.t, "frente": f.face})
        if u >= R["volta"] - 1:
            s.fim_esp(f)

    def _geiser(s, f, e):
        Gz, t = ESP["geiser"], e["t"]
        if t < Gz["prep"]:
            f.pose = chaves(GEI_PREP, t)
            if t == 0:
                e["poca"] = {"tipo": "poca", "t": s.t, "x": f.x, "cor": f.cor, "fim": None, "bolhas": True}
                s.fx.append(e["poca"])
            return
        u = t - Gz["prep"]
        if u == 0:
            e["jato"] = {"tipo": "jato", "t": s.t, "x": f.x, "dono": f.nome, "fim": None, "topo": 0.0}
            s.fx.append(e["jato"])
            s.tremor = 3
        yy = -Gz["alt"] * (1 - (1 - min(1.0, (u + 1) / Gz["sobe"])) ** 2)
        f.vy = (yy - f.y) * 60
        f.y = yy
        e["jato"]["topo"] = f.y
        f.pose = chaves(GEI_SOBE, u)
        if u < Gz["jato"]:
            x0 = e["x0"]
            e["hb"] = [(x0 - 72, -48, x0 + 72, 4), (x0 - 30, f.y - 10, x0 + 30, 0)]
            e["g"] = "geiser"
        if u >= Gz["sobe"] - 1:
            f.vy = -60.0
            s.fim_esp(f, ar=True)

    def _marretao(s, f, e):
        M, t = ESP["marretao"], e["t"]
        e["armadura"] = t < M["prep"]
        if t < M["prep"]:
            f.pose = chaves(MAR_PREP, t)
            f.pose["_gig"] = escala_marreta(t)
            if t >= 14:
                f.pose["dx"] = f.pose.get("dx", 0) + (0.8 if t % 2 else -0.8)
            if t == 2:
                e["zona"] = {"tipo": "zona", "t": s.t, "x0": f.x + f.face * 20, "x1": f.x + f.face * (20 + M["alcance"]),
                             "cor": f.cor, "fim": None}
                s.fx.append(e["zona"])
            return
        if t < M["prep"] + M["ativo"]:
            u = t - M["prep"]
            f.pose = chaves(MAR_ATIVO, u)
            f.pose["_gig"] = M["escala"]
            x0, x1 = sorted((e["zona"]["x0"], e["zona"]["x1"]))
            if u == 1:
                s.tremor = 14
                e["zona"]["fim"] = s.t
                s.fx.append({"tipo": "racha", "t": s.t, "x0": x0, "x1": x1, "seed": s.t})
                s.fx.append({"tipo": "kabum", "t": s.t, "x": x0 + (x1 - x0) * (0.78 if f.face > 0 else 0.22), "y": -150,
                             "cor": f.cor})
                s.fx.append({"tipo": "poeira", "t": s.t, "x": (x0 + x1) / 2 - f.face * 50, "y": 0, "s": 2.4})
                s.fx.append({"tipo": "lascas", "t": s.t, "x": (x0 + x1) / 2, "seed": s.t})
            if u >= 1:
                e["hb"] = [(x0, -110, x1, 4)]
                e["g"] = "marretao"
            return
        u = t - M["prep"] - M["ativo"]
        f.pose = chaves(MAR_VOLTA, u)
        sg = desincha(u)
        f.pose["_gig"] = sg
        if u < 20:                                      # a cabeça gigante fica no chão enquanto desincha
            f.pose["tool"] = (20, -(16.3 * sg + 1), 4 + (46 * (u - 10) / 10 if u >= 10 else 0))
        if u == 14:
            s.fx.append({"tipo": "pof", "t": s.t, "x": f.x + f.face * 60, "y": -20})
        if u in (18, 30):
            s.fx.append({"tipo": "suor", "t": s.t, "dono": f.nome})
        if u >= M["volta"] - 1:
            s.fim_esp(f)

    # ----- colisões (as do animatic + especiais + intangível)
    def intangivel(s, b):
        return bool(b.esp) and b.esp["nome"] == "tchibum" and b.esp["fase"] == "sub"

    def colisoes(s):
        caixas = {f.nome: s.hitboxes_de(f) for f in s.L}
        golpe = {f.nome: f.golpe for f in s.L}
        chocou, acertos = set(), []
        for a in s.L:
            for b in s.L:
                if a is b or not caixas[a.nome] or not caixas[b.nome] or b.nome in a.alvos:
                    continue
                if any(s.toca(p, q) for p in caixas[a.nome] for q in caixas[b.nome]):
                    par = tuple(sorted((a.nome, b.nome)))
                    if par not in chocou:
                        chocou.add(par)
                        s.choque(a, b)
        presos = {n for par in chocou for n in par}
        esq0 = round((AN.ESQ["duracao"] - AN.ESQ["protecao"]) * 60)
        for a in s.L:
            if a.nome in presos:
                continue
            for b in s.L:
                if a is b or not caixas[a.nome] or b.nome in a.alvos:
                    continue
                corpo = (b.x - 24, b.y - 72, b.x + 24, b.y)
                hit = [p for p in caixas[a.nome] if s.toca(p, corpo)]
                if not hit:
                    continue
                a.alvos.add(b.nome)
                if s.intangivel(b):
                    s.textos.append({"t": s.t, "x": b.x, "y": b.y - 66, "txt": "não pega!", "cor": "#2f7a4f"})
                    s.log.append(f"t{s.t:4d} {AN.G[golpe[a.nome]]['nome']} de {a.nome} passa por cima de {b.nome} (debaixo d'água)")
                    continue
                if b.esq_t > esq0:
                    s.texto(b, "esquivou!", "#2f7a4f")
                    continue
                p = hit[0]
                acertos.append((a, b, s.golpe_efetivo(a, golpe[a.nome]),
                                ((max(p[0], corpo[0]) + min(p[2], corpo[2])) / 2, (max(p[1], corpo[1]) + min(p[3], corpo[3])) / 2)))
        for a in s.L:
            e = a.esp
            if not e or not e["hb"] or a.congela:
                continue
            for b in s.L:
                if a is b or b.nome in e["alvos"] or s.intangivel(b):
                    continue
                corpo = (b.x - 24, b.y - 72, b.x + 24, b.y)
                hit = [p for p in e["hb"] if s.toca(p, corpo)]
                if not hit:
                    continue
                e["alvos"].add(b.nome)
                if b.esq_t > esq0:
                    s.texto(b, "esquivou!", "#2f7a4f")
                    continue
                p = hit[0]
                acertos.append((a, b, dict(GOLPE[e["g"]]),
                                ((max(p[0], corpo[0]) + min(p[2], corpo[2])) / 2, (max(p[1], corpo[1]) + min(p[3], corpo[3])) / 2)))
        for a, b, g, ponto in acertos:
            s.acerta(a, b, g, ponto)

    def acerta(s, a, b, g, ponto, mult=1.0):
        esp_a = a.esp["nome"] if a.esp else None
        if b.esp and b.esp.get("armadura"):                 # Marretão: leva o dano e NÃO para
            dano = g["dano"] * mult
            b.pct += dano
            a.acertou = True
            a.congela = max(a.congela, g["congela"])
            b.congela = max(b.congela, 2)
            s.fx.append({"tipo": "estrela", "t": s.t, "x": ponto[0], "y": ponto[1], "s": 1.0, "vida": 4})
            s.textos.append({"t": s.t, "x": b.x - 46 * b.face, "y": b.y - 70, "txt": f"+{dano:.0f}%", "cor": "#b3261e"})
            s.textos.append({"t": s.t + 2, "x": b.x - 70 * b.face, "y": b.y - 96, "txt": "NÃO PARA!", "cor": "#c98a00"})
            s.log.append(f"t{s.t:4d} {a.nome} acerta {g['nome']} em {b.nome} ({b.pct:.0f}%) — Marretão aguenta e não para")
            a.barra = min(100.0, a.barra + (20 if g["botao"] == "pesado" else 10))
            b.barra = min(100.0, b.barra + 5)
            return
        if b.esp:
            s.texto(b, "INTERROMPIDO!", "#c98a00")
            s.log.append(f"t{s.t:4d} {b.nome}: {NOMES[b.esp['nome']]} INTERROMPIDO")
            s.fim_esp(b)
        n_fx = len(s.fx)
        super().acerta(a, b, g, ponto, mult)
        if esp_a == "tchibum":
            b.y = min(b.y, -80.0)                       # o estouro levanta quem estava em cima da poça
        if esp_a:
            if not a.esp.get("encheu"):
                a.barra = min(100.0, a.barra + 10)
                a.esp["encheu"] = True
            if esp_a == "redemoinho" and g["nome"] == "Redemoinho":
                a.esp["arrasta"].add(b.nome)
            if esp_a == "marretao":
                for e in s.fx[n_fx:]:
                    if e["tipo"] == "estrela":
                        e["tipo"] = "nada"             # o balão KABUM! do impacto já está na tela
        else:
            a.barra = min(100.0, a.barra + (20 if g["botao"] == "pesado" else 10))
        b.barra = min(100.0, b.barra + 5)


# ---------------------------------------------------------------- desenho: corpo debaixo d'água e marreta gigante
_corpo0 = P.corpo


def corpo_kit(pose, col, px, py, k, face, extra=""):
    if pose.get("_sub"):
        u = pose.get("_u", 0)
        bob = math.sin(u * 0.55) * 1.2
        ear = pose.get("_ear", -14 + 6 * math.sin(u * 0.4))       # _suby/_ear/_rot: o nado novo (tchibum_capivara.py)
        head = C.head_svg(col, pose.get("face", "normal"), ear, 0, (2.0, 0.2))
        dy = pose.get("_suby", -2 + bob)
        return (f'<g transform="translate({px:.1f},{py:.1f}) scale({k * face:.3f},{k:.3f})"><g clip-path="url(#sob_agua)">'
                f'<g transform="translate(0,{dy:.1f}) rotate({pose.get("_rot", -4)})"{extra}>{head}</g></g></g>')
    sg = pose.get("_gig")
    if sg and sg > 1.01:
        C.ESTILO["marreta"] = E.marreta_gigante(sg)
        try:
            return _corpo0(pose, col, px, py, k, face, extra)
        finally:
            C.ESTILO["marreta"] = V.marreta_C
    return _corpo0(pose, col, px, py, k, face, extra)


P.corpo = corpo_kit


def grupo(cena, x, y, sh, conteudo, face=1, op=1.0):
    px, py = P.tela(cena, x, y, sh)
    k = P.escala(cena)
    o = f' opacity="{op:.2f}"' if op < 1 else ""
    return f'<g transform="translate({px:.1f},{py:.1f}) scale({k * face:.3f},{k:.3f})"{o}>{conteudo}</g>'


def gota(x, y, s, rot, cor=AGUA):
    return (f'<path d="M0,{-s * 1.6:.1f} Q{s:.1f},0 0,{s:.1f} Q{-s:.1f},0 0,{-s * 1.6:.1f} Z" fill="{cor}" '
            f'transform="translate({x:.1f},{y:.1f}) rotate({rot:.0f})"/>')


def gotas_voo(seed, n, idade, vmin, vmax, a0, a1, g=0.75, vida=22):
    rnd = random.Random(seed)
    out = ""
    for _ in range(n):
        a = math.radians(rnd.uniform(a0, a1))
        v = rnd.uniform(vmin, vmax)
        vx, vy = math.cos(a) * v, math.sin(a) * v
        x, y = vx * idade, vy * idade + 0.5 * g * idade * idade
        if y > 1 or idade > vida:
            continue
        s = rnd.uniform(1.8, 3.2) * (1 - 0.5 * idade / vida)
        out += gota(x, y, s, math.degrees(math.atan2(vy + g * idade, vx)) + 90)
    return out


def anel_agua(rx, ry, w, frente, desloc):
    sweep = "0,1" if frente else "0,0"
    return (f'<path d="M{-rx},0 A{rx},{ry} 0 {sweep} {rx},0" stroke="{AGUA if frente else AGUA_D}" stroke-width="{w}" '
            f'fill="none" stroke-linecap="round" stroke-dasharray="22 9" stroke-dashoffset="{desloc:.0f}" '
            f'opacity="{0.95 if frente else 0.6}"/>')


def rastro_giro(f, frente):
    """Rastro da marreta no pião: um arco creme que afina atrás da cabeça da marreta (perspectiva de cima: o lado de trás
    fica mais alto). Metade de trás desenhada atrás do corpo, metade da frente na frente."""
    u = f.esp["t"] - ESP["redemoinho"]["prep"]
    if u < 0 or u >= ESP["redemoinho"]["ativo"]:
        return ""
    R, n, o = 56, 12, ""
    for j in range(n):
        th0, th1 = math.radians(45 * (u - j * 0.28)), math.radians(45 * (u - (j + 1) * 0.28))
        if (math.sin((th0 + th1) / 2) <= 0.05) != frente:
            continue
        q = 1 - j / n
        o += (f'<path d="M{R * math.cos(th0):.1f},{-40 - 10 * math.sin(th0):.1f} L{R * math.cos(th1):.1f},{-40 - 10 * math.sin(th1):.1f}" '
              f'stroke="#fffaf0" stroke-width="{2 + 12 * q:.1f}" stroke-linecap="round" opacity="{0.85 * q:.2f}"/>')
    return o


def fx_atras(cena, sh):
    b = []
    L = {f.nome: f for f in cena.L}
    for f in cena.L:
        if f.esp and f.esp["nome"] == "redemoinho":
            b.append(grupo(cena, f.x, f.y, sh, rastro_giro(f, False), f.face))
    for e in cena.fx:
        idade = cena.t - e["t"]
        fim = e.get("fim")
        if idade < 0:
            continue
        tp = e["tipo"]
        if tp == "poca":
            s = min(1.0, 0.35 + idade / 4)
            if fim is not None:
                s *= max(0.0, 1 - (cena.t - fim) / 10)
            if s > 0.05:
                o = E.poca(0, 30 * s, e["cor"])
                if e.get("bolhas") and fim is None:
                    rnd = random.Random(idade // 2)
                    o += "".join(f'<circle cx="{rnd.uniform(-24, 24):.1f}" cy="{-4 - (idade * 3 + i * 7) % 22:.1f}" r="{rnd.uniform(1.4, 2.8):.1f}" '
                                 f'fill="none" stroke="{AGUA_D}" stroke-width="1.3"/>' for i in range(5))
                b.append(grupo(cena, e["x"], 0, sh, o))
        elif tp == "anel" and idade < 16:
            u = idade / 16
            b.append(grupo(cena, e["x"], 0, sh, f'<ellipse cx="0" cy="0.5" rx="{26 + 26 * u:.1f}" ry="{6 + 5 * u:.1f}" fill="none" '
                                                 f'stroke="{AGUA_D}" stroke-width="{2.2 * (1 - u):.2f}" opacity="{1 - u:.2f}"/>'))
        elif tp == "lamina":
            op = 1.0 if fim is None else max(0.0, 1 - (cena.t - fim) / 20)
            if op > 0:
                x0, x1 = sorted((e["x0"], e["x1"]))
                b.append(grupo(cena, 0, 0, sh, E.lamina(x0, x1, e["seed"]), op=op))
        elif tp == "zona" and fim is None:
            pulsa = 0.7 + 0.3 * math.sin(idade * 0.9)
            x0, x1 = sorted((e["x0"], e["x1"]))
            setas = "".join(E.seta(x, -54 + 4 * math.sin(idade * 0.6), x, -16, e["cor"], 3.0) for x in (x0 + (x1 - x0) * q for q in (0.3, 0.7)))
            b.append(grupo(cena, 0, 0, sh, E.zona(x0, x1, e["cor"]) + setas, op=pulsa))
        elif tp == "racha" and idade < 60:
            rnd = random.Random(e["seed"])
            op = 1.0 if idade < 40 else (60 - idade) / 20
            o = "".join(f'<path d="M{x:.0f},3 l{rnd.uniform(-7, 7):.1f},6 l{rnd.uniform(-7, 7):.1f},7" stroke="#2a1a2e" '
                        f'stroke-width="2" fill="none" opacity="0.7"/>' for x in range(int(e["x0"]) + 4, int(e["x1"]), 12))
            b.append(grupo(cena, 0, 0, sh, o, op=op))
        elif tp == "jato":
            topo = e["topo"]
            if fim is not None:
                q = (cena.t - fim) / 12
                if q >= 1:
                    continue
                topo = topo * (1 - q)
            b.append(grupo(cena, e["x"], 0, sh, E.coluna(0, min(-6.0, topo), 16 if fim is None else 16 * (1 - 0.4 * (cena.t - fim) / 12))))
        elif tp == "coluna" and idade < 16:
            h = 126 * min(1.0, (idade + 1) / 3) if idade < 7 else 126 * max(0.0, 1 - (idade - 7) / 9)
            if h > 4:
                b.append(grupo(cena, e["x"], 0, sh, E.coluna(0, -h, 18)))
        elif tp == "giro" and (fim is None or cena.t - fim < 4):
            f = L[e["dono"]]
            o = "".join(f'<g transform="translate(0,{dy})">{anel_agua(rx, ry, w, False, -idade * 9 + i * 7)}</g>'
                        for i, (dy, rx, ry, w) in enumerate(((-10, 38, 8, 4.0), (-34, 42, 9, 3.4), (-58, 36, 8, 2.8))))
            b.append(grupo(cena, f.x, f.y, sh, o, f.face))
    return "".join(b)


def fx_frente(cena, sh):
    b = []
    L = {f.nome: f for f in cena.L}
    for f in cena.L:                                    # nadando: onda na frente do focinho, esteira atrás, bolhas
        if f.esp and f.esp["nome"] == "tchibum" and f.esp["fase"] == "sub":
            u = f.esp["t"] - f.esp["t0"]
            o = (f'<path d="M-30,-1 Q0,-5 30,-1 Q0,3 -30,-1 Z" fill="{AGUA_L}" opacity="0.9"/>'
                 f'<path d="M26,-2 Q34,-9 40,-2" stroke="{AGUA_L}" stroke-width="2.2" fill="none" stroke-linecap="round"/>'
                 + E.linhas_vel([(-30, -3, -64, -8), (-30, 2, -70, 5), (-26, -6, -52, -14)], AGUA_D, 0.9, 1.8)
                 + "".join(f'<circle cx="{-34 - (u * 3 + i * 9) % 26:.0f}" cy="{-8 - (u * 2 + i * 5) % 14:.0f}" r="{1.2 + i * 0.5:.1f}" '
                           f'fill="none" stroke="{AGUA_D}" stroke-width="1.2"/>' for i in range(3)))
            b.append(grupo(cena, f.x, 0, sh, o, f.face))
        if f.esp and f.esp["nome"] == "redemoinho" and f.esp["t"] >= ESP["redemoinho"]["prep"]:
            b.append(grupo(cena, f.x, f.y, sh, rastro_giro(f, True), f.face))
            t = f.esp["t"]
            o = "".join(gota(-16 - ((t + i * 3) % 9) * 4.5, -2 - ((t + i * 3) % 9) * 2.4 + 0.22 * ((t + i * 3) % 9) ** 2, 2.2, 200)
                        for i in range(5))
            b.append(grupo(cena, f.x, 0, sh, o, f.face))
    for e in cena.fx:
        idade = cena.t - e["t"]
        fim = e.get("fim")
        if idade < 0:
            continue
        tp = e["tipo"]
        if tp == "espirra" and idade < 22:
            fr = e.get("frente", 0)
            a0, a1 = (-170, -10) if not fr else ((-80, -20) if fr > 0 else (-160, -100))
            b.append(grupo(cena, e["x"], 0, sh, gotas_voo(e["seed"], e["n"], idade, 4, 9, a0, a1)))
        elif tp == "coluna" and idade < 26:
            b.append(grupo(cena, e["x"], 0, sh, gotas_voo(e["seed"], 16, idade, 5, 11, -165, -15) +
                           gotas_voo(e["seed"] + 1, 8, idade, 3, 6, -170, -120) + gotas_voo(e["seed"] + 2, 8, idade, 3, 6, -60, -10)))
        elif tp == "jato" and idade < 30:
            b.append(grupo(cena, e["x"], 0, sh, gotas_voo(e["t"], 14, idade, 4, 8, -175, -5, vida=26)))
        elif tp == "giro" and (fim is None or cena.t - fim < 4):
            f = L[e["dono"]]
            o = "".join(f'<g transform="translate(0,{dy})">{anel_agua(rx, ry, w, True, idade * 9 + i * 7)}</g>'
                        for i, (dy, rx, ry, w) in enumerate(((-10, 38, 8, 4.0), (-34, 42, 9, 3.4), (-58, 36, 8, 2.8))))
            b.append(grupo(cena, f.x, f.y, sh, o, f.face))
        elif tp == "kabum" and idade < 16:
            s = V._escala_pop(idade, 16)
            px, py = P.tela(cena, e["x"], e["y"], sh)
            k = P.escala(cena)
            b.append(f'<g transform="translate({px:.1f},{py:.1f}) scale({k * s:.3f})">{E.balao(0, 0, "KABUM!", 30, e["cor"], seed=e["t"], k_txt=0.42)}</g>')
        elif tp == "lascas" and idade < 24:
            rnd = random.Random(e["seed"])
            o = ""
            for _ in range(9):
                vx, vy = rnd.uniform(-5, 5), rnd.uniform(-11, -5)
                x, y = vx * idade, vy * idade + 0.45 * idade * idade
                if y > 2:
                    continue
                a = rnd.uniform(0, 180) + idade * 25
                o += (f'<g transform="translate({x:.0f},{y:.0f}) rotate({a:.0f})"><rect x="-5" y="-3" width="10" height="6" '
                      f'fill="#d9c7a6"/><rect x="-5" y="1" width="10" height="2" fill="#a88f68"/></g>')
            b.append(grupo(cena, e["x"], 0, sh, o))
        elif tp == "pof" and idade < 14:
            u = idade / 14
            o = "".join(f'<circle cx="{dx * (1 + 2 * u):.1f}" cy="{dy * (1 + 2 * u):.1f}" r="{r * (1 + u):.1f}" fill="{V.CREME}" '
                        f'opacity="{0.95 * (1 - u):.2f}"/>' for dx, dy, r in ((0, 0, 7), (9, -5, 5), (-8, -6, 5), (4, 8, 4)))
            o += (f'<text x="14" y="-14" font-family="Fredoka" font-size="11" fill="#2a1a2e" opacity="{1 - u:.2f}">pof</text>')
            b.append(grupo(cena, e["x"], e["y"], sh, o))
        elif tp == "suor" and idade < 14:
            f = L[e["dono"]]
            o = "".join(gota(x + 2 * idade * (1 if x > 0 else -1), y + 0.5 * idade * idade * 0.3, 2.4, 180, "#bfe9f2")
                        for x, y in ((-6, -84), (10, -88)))
            b.append(grupo(cena, f.x, f.y, sh, o, f.face))
    return "".join(b)


def hud_kit(cena):
    """Barrinha do SUPER e os 3 especiais (apagados enquanto recarregam) acima do cartão de cada jogador."""
    b = []
    x = 40
    for f in cena.L:
        y = H - 106
        cheia = f.barra >= 100
        b.append(f'<rect x="{x}" y="{y}" width="250" height="20" rx="10" fill="#fffaf0"/>'
                 f'<rect x="{x + 3}" y="{y + 3}" width="244" height="14" rx="7" fill="#2a1a2e" opacity="0.6"/>')
        if f.barra > 0:
            b.append(f'<rect x="{x + 3}" y="{y + 3}" width="{244 * f.barra / 100:.1f}" height="14" rx="7" '
                     f'fill="{OURO if cheia else f.cor}"/>')
        b.append("".join(f'<rect x="{x + 3 + 244 * q / 4 - 1:.1f}" y="{y + 3}" width="2" height="14" fill="#fffaf0" opacity="0.7"/>'
                         for q in (1, 2, 3)))
        rot = "SUPER: MARRETÃO!" if cheia else "super"
        b.append(f'<text x="{x + 4}" y="{y - 8}" font-family="Fredoka" font-size="{20 if cheia else 17}" '
                 f'fill="{"#c98a00" if cheia else "#2a1a2e"}" stroke="#fffaf0" stroke-width="5" paint-order="stroke">{rot}</text>')
        for i, (nome, sim) in enumerate((("tchibum", "▼"), ("redemoinho", "►"), ("geiser", "▲"))):
            cx, cy = x + 158 + i * 32, y - 16
            cd = f.cd[nome] / ESP[nome]["recarga"]
            ativo = bool(f.esp) and f.esp["nome"] == nome
            b.append(f'<circle cx="{cx}" cy="{cy}" r="14" fill="{f.cor if cd <= 0 else "#9aa3ab"}" stroke="#fffaf0" stroke-width="3"/>')
            if cd > 0:
                a = 2 * math.pi * cd
                x1, y1 = cx + 14 * math.sin(a), cy - 14 * math.cos(a)
                b.append(f'<path d="M{cx},{cy} L{cx},{cy - 14} A14,14 0 {1 if cd > 0.5 else 0},1 {x1:.1f},{y1:.1f} Z" '
                         f'fill="#2a1a2e" opacity="0.35"/>')
            if ativo:
                b.append(f'<circle cx="{cx}" cy="{cy}" r="17" fill="none" stroke="{OURO}" stroke-width="3"/>')
            b.append(f'<text x="{cx}" y="{cy + 6}" text-anchor="middle" font-size="15" fill="#fffaf0">{sim}</text>')
        x += 270
    return "".join(b)


def defs():
    clip = '<clipPath id="sob_agua" clipPathUnits="userSpaceOnUse"><rect x="-300" y="-300" width="600" height="299.2"/></clipPath>'
    return P.defs() + clip


def quadro_svg(cena, golpe_em, rastros, lento=False):
    sh = (((cena.tremor % 2) * 2 - 1) * cena.tremor * 1.4, 0) if cena.tremor else (0, 0)
    mundo = (P.fundo(cena, sh) + fx_atras(cena, sh) + P.tracos(cena, sh, rastros) + P.lutadores(cena, sh)
             + fx_frente(cena, sh) + P.acertos(cena, sh, golpe_em))
    return doc(W, H, f'<g filter="url(#rough)">{mundo}</g>{P.textos(cena, sh)}{hud_kit(cena)}{P.hud(cena, lento)}', defs())


def cartao_svg(cena, n):
    return doc(W, H, f'<rect width="{W}" height="{H}" fill="#a9e4ec"/>'
               f'<text x="120" y="360" font-family="Fredoka" font-size="40" fill="#2a4a58">KIT DA CAPI<tspan dx="3">V</tspan>ARA · {n} de 4</text>'
               f'<text x="120" y="460" font-family="Fredoka" font-size="96" fill="#2a1a2e">{cena.titulo}</text>'
               f'<text x="124" y="540" font-family="Fredoka" font-size="36" fill="#2a4a58">{cena.sub}</text>'
               f'<text x="124" y="630" font-family="Fredoka" font-size="30" fill="#2a4a58" opacity="0.8">'
               f'1 desenho por tick · tempos reais (60 por segundo) · depois em câmera lenta ¼</text>', defs())


# ---------------------------------------------------------------- cenas
def cenas():
    L = AN.Lutador
    out = []
    out.append(CenaKit("▼ TCHIBUM", "especial + baixo: mergulha, nada escondida (golpe não pega) e estoura para cima",
                       [L("Azul", "azul", -120, 1, 30), L("Rosa", "rosa", 120, -1, 30)],
                       [(12, "Azul", "especial", "baixo"), (24, "Rosa", "anda", -1), (30, "Rosa", "anda", 0),
                        (34, "Rosa", "leve"), (49, "Azul", "solta"), (66, "Rosa", "anda", 1), (80, "Rosa", "anda", 0), (114, "Rosa", "anda", -1), (115, "Rosa", "anda", 0)],
                       125, lento=(8, 92)))
    out.append(CenaKit("► REDEMOINHO", "especial + lado: gira deslizando na água; 2 batidas prendem e arrastam, a 3ª lança",
                       [L("Azul", "azul", -60, 1, 30), L("Rosa", "rosa", 30, -1, 30)],
                       [(12, "Azul", "especial", "frente")], 95, lento=(8, 70)))
    out.append(CenaKit("▲ GÊISER", "especial + cima: o jato lança quem está do lado e leva a capivara para o alto",
                       [L("Azul", "azul", -40, 1, 30), L("Rosa", "rosa", 52, -1, 30)],
                       [(12, "Azul", "especial", "cima"), (37, "Azul", "leve", "baixo")], 115, lento=(8, 75)))
    out.append(CenaKit("★ MARRETÃO", "SUPER (barrinha cheia · leve + pesado): a marreta incha, aguenta golpe e faz KABUM!",
                       [L("Azul", "azul", -60, 1, 30), L("Rosa", "rosa", 100, -1, 30)],
                       [(10, "Azul", "super"), (12, "Rosa", "anda", -1), (17, "Rosa", "anda", 0), (18, "Rosa", "leve")],
                       125, lento=(8, 62), barra={"Azul": 100}))
    return out


# ---------------------------------------------------------------- simulação → quadros → vídeo
def simula(n, sel=None):
    cena = cenas()[n - 1]
    tmp = f"/tmp/claude-0/kit_quadros_{n}"
    cena.tracos = []
    for f in cena.L:
        f._sil = False
    golpe_em, rastros, cam, feitos = {}, {}, {}, {}
    os.makedirs(tmp, exist_ok=True)
    faixas = P.lentas(cena)
    P.ROTULO = ""
    while cena.t < cena.dur:
        antes = {f.nome: (f.preso, f.semctrl) for f in cena.L}
        n_log = len(cena.log)
        cena.passo()
        AT.atua(cena)
        for f in cena.L:
            if f.esp:
                f.pose_vis = dict(f.pose)
        P.camera(cena, cam)
        P.junta_tracos(cena, rastros)
        for ln in cena.log[n_log:]:
            if " acerta " in ln:
                golpe_em[cena.t] = ln.split(" acerta ")[1].split(" em ")[0]
                t_ln = int(ln[1:5])
                quem = ln.split(" acerta ")[0].split()[-1]
                atac = next(f for f in cena.L if f.nome == quem)
                for e in cena.fx:
                    if e["tipo"] == "estrela" and e["t"] == t_ln:
                        e["golpe"], e["cor"], e["dir"] = golpe_em[cena.t], atac.cor, atac.face
        for f in cena.L:
            p0, s0 = antes[f.nome]
            if f.preso > p0 or f.semctrl > s0:
                f._hit_t = cena.t
        if sel is not None and cena.t not in sel:
            continue
        for lento in ((False, True) if any(a <= cena.t < b for a, b in faixas) and sel is None else (False,)):
            nome = f"{cena.t:04d}{'l' if lento else ''}"
            queue(quadro_svg(cena, golpe_em, rastros, lento), f"{tmp}/{nome}.svg", f"{tmp}/{nome}.png", W, H, 1)
            feitos[nome] = f"{tmp}/{nome}.png"
    if sel is None:
        queue(cartao_svg(cenas()[n - 1], n), f"{tmp}/cartao.svg", f"{tmp}/cartao.png", W, H, 1)
        feitos["cartao"] = f"{tmp}/cartao.png"
    render_all()
    return cena, feitos


def sequencia(n):
    cena, q = simula(n)
    reais = [q[f"{t:04d}"] for t in range(1, cena.dur + 1)]
    seq = [q["cartao"]] * 100 + reais + [reais[-1]] * 30
    for a, b in P.lentas(cena):
        lentos = [q[f"{t:04d}l"] for t in range(max(a, 1), b)]
        for p in lentos:
            seq += [p] * 4
        seq += [lentos[-1]] * 30
    seq += reais + [reais[-1]] * 40
    return cena, seq


def video(ns, saida):
    seq = []
    for n in ns:
        seq += sequencia(n)[1]
    lst = "/tmp/claude-0/kit_lista_" + "_".join(map(str, ns))
    shutil.rmtree(lst, ignore_errors=True)
    os.makedirs(lst)
    for j, p in enumerate(seq):
        os.link(p, os.path.join(lst, f"{j:06d}.png"))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "60", "-i", os.path.join(lst, "%06d.png"),
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", saida], check=True)
    print(saida, f"{len(seq) / 60:.1f} s")


if __name__ == "__main__":
    args = sys.argv[1:]
    if args and args[0] == "log":
        for i, c in enumerate(cenas(), 1):
            print(f"== {i} {c.titulo}")
            for ln in c.roda():
                print("  ", ln)
    elif len(args) == 2:
        n, sel = int(args[0]), {int(x) for x in args[1].split(",")}
        shutil.rmtree(f"/tmp/claude-0/kit_quadros_{n}", ignore_errors=True)
        _, q = simula(n, sel)
        d = os.path.join(C.OUT, "kit")
        os.makedirs(d, exist_ok=True)
        for nome, p in q.items():
            shutil.copy(p, os.path.join(d, f"{n}_{nome}.png"))
        print(d, sorted(q))
    elif len(args) == 1:
        n = int(args[0])
        shutil.rmtree(f"/tmp/claude-0/kit_quadros_{n}", ignore_errors=True)
        video([n], os.path.join(C.OUT, f"kit_cena{n}.mp4"))
    else:
        for n in range(1, 5):
            shutil.rmtree(f"/tmp/claude-0/kit_quadros_{n}", ignore_errors=True)
        video([1, 2, 3, 4], os.path.join(C.OUT, "kit_capivara.mp4"))
