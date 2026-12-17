"""Esquiva da capivara em partes: SALTO NA MARRETA (aprovado pelo usuário em 2026-12-17, no lugar da esquiva 1).

Gera data/arena_teste/capivara_esquiva_rig.json: a pose de CADA tick de cada esquiva, nos números da capivara em
partes (game/arena/capivara_rig.gd: _pose_tick), mais os efeitos de cada tick (poeira e riscos de velocidade).

  frente  finca a marreta à frente e passa por cima dela (salto com vara); pousa agachada, derrapa e a marreta dá a
          volta por cima do ombro até a frente.
  tras    empurra a marreta fincada e salta de costas com ela na frente; pousa e freia arrastando a marreta.
  lugar   finca a marreta em pé e sobe nela encolhida (pés no ar); desce e arranca a marreta.
  ar_*    estica a marreta e o corpo gira uma volta em volta dela (a marreta fica deitada; o corpo roda nas mãos).

A cabeça da marreta fincada fica PARADA no mundo: a posição dela em cada tick sai da física da esquiva
(lutador.gd: vel × (vel_final + (1 − vel_final) × k), k = esq_t / duração), lida de data/controller.json e de
data/bichos/capivara.json › corpo.esquiva_chao. O corpo é posto pelas mãos (o ombro a uma distância que o braço alcança).

Uso: python3 art/src/personagens/esquiva_arena.py
"""
import json
import math
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
DADOS = os.path.join(ROOT, "data", "arena_teste")
CTRL = json.load(open(os.path.join(ROOT, "data", "controller.json"), encoding="utf-8"))
CORPO = json.load(open(os.path.join(ROOT, "data", "bichos", "capivara.json"), encoding="utf-8"))["corpo"]
PARTES = json.load(open(os.path.join(DADOS, "capivara_partes.json"), encoding="utf-8"))
RIG = PARTES["rig"]
PIV = PARTES["curva_piv"]
BRACO = RIG["arm"][0] + RIG["arm"][1]
CABO = 36.0                 # da pegada ao meio da cabeça da marreta
CAB_MEIA = 11.0             # meia espessura da cabeça (ao longo do cabo)
CAB_LADO = 16.5             # meia altura da cabeça (de lado no cabo)
PARADO = {"lean": 8, "dx": 0, "dy": 3, "sq": 1.0, "bend": 0, "head": -1.3, "tool": [16, -36, 20],
          "feet": [[-10, 0, 5], [12, 0, 0]], "face": "normal"}


def num(chao):
    e = dict(CTRL["esquiva"])
    if chao:
        e.update({k: v for k, v in CORPO.get("esquiva_chao", {}).items() if k != "nota"})
    return e


def percurso(chao):
    """Distância andada até o fim de cada tick desenhado (i = dur − 1 − esq_t), como lutador.gd."""
    e = num(chao)
    dur = int(round(e["duracao"] * 60))
    d, out = 0.0, []
    for esq_t in range(dur, 0, -1):
        k = esq_t / dur
        d += e["vel"] * (e["vel_final"] + (1 - e["vel_final"]) * k) / 60.0
        out.append(d)
    return out[:dur - 1]          # o último tick (esq_t = 0) já é a pose normal


def rot(v, a):
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    return (v[0] * c - v[1] * s, v[0] * s + v[1] * c)


def dobra(q, ang):
    w = min(1.0, max(0.0, (-q[1] - 7.0) / 18.0))
    w = w * w * (3 - 2 * w)
    if w <= 0 or ang == 0:
        return q
    r = rot((q[0] - PIV[0], q[1] - PIV[1]), ang * w)
    return (PIV[0] + r[0], PIV[1] + r[1])


def ombro(lean, bend, sq, lado="f"):
    """Ombro em relação ao quadril (capivara_rig.gd: _monta, T)."""
    q = dobra(RIG["sh_" + lado], bend)
    return rot((q[0] / math.sqrt(sq), q[1] * math.sqrt(sq)), lean)


def fincada(hx, a):
    """Pegada com a cabeça da marreta apoiada no chão em hx (meio da cabeça), cabo no ângulo a."""
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    gy = -((CABO + CAB_MEIA) * abs(s) + CAB_LADO * abs(c)) + 1.0
    return [hx - CABO * c, gy, a]


def pelas_maos(p, ofs):
    """Põe o quadril (dx, dy) para o ombro da frente ficar em pegada + ofs."""
    sh = ombro(p["lean"], p.get("bend", 0), p.get("sq", 1.0))
    g = p["tool"]
    hip = (g[0] + ofs[0] - sh[0], g[1] + ofs[1] - sh[1])
    p["dx"], p["dy"] = hip[0], hip[1] + RIG["hip_h"]
    return p


def confere(nome, i, p):
    """Os dois braços alcançam as pegadas? (senão a mão sai do cabo)."""
    hip = (p.get("dx", 0), -RIG["hip_h"] + p.get("dy", 0))
    g, a, tsx = p["tool"], p["tool"][2], p.get("tsx", 1.0)
    g2 = (g[0] + rot((-9 * tsx, 0), a)[0], g[1] + rot((-9 * tsx, 0), a)[1])
    for lado, pg in (("f", (g[0], g[1])), ("b", g2)):
        if p.get("free") == lado:
            continue
        sh = ombro(p["lean"], p.get("bend", 0), p.get("sq", 1.0), lado)
        d = math.dist((hip[0] + sh[0], hip[1] + sh[1]), pg)
        if d > BRACO - 0.5:
            print("  aviso: %s %d braço %s não alcança (%.1f > %.1f)" % (nome, i, lado, d, BRACO))


def k(lean, tool, feet, face, dx=0.0, dy=0.0, sq=1.0, bend=0.0, head=0.0, ear=0.0, **kw):
    p = {"lean": lean, "dx": dx, "dy": dy, "sq": sq, "bend": bend, "head": head, "tool": list(tool),
         "feet": [list(f) for f in feet], "face": face, "ear": ear}
    p.update(kw)
    return p


def poeira(x, y, n=4, d=0):
    return ["poeira", round(x, 1), round(y, 1), n, d]


def riscos(x, y, d):
    """d = para onde o corpo vai (1 frente, −1 trás): os traços ficam atrás dele."""
    return ["riscos", round(x, 1), round(y, 1), d]


def para_parado(p0, n):
    """n ticks saindo de p0 até a pose parado (suave no fim)."""
    out = []
    for j in range(1, n + 1):
        t = j / n
        t = t * t * (3 - 2 * t)
        q = {}
        for ch in ("lean", "dx", "dy", "sq", "bend", "head", "ear"):
            q[ch] = p0.get(ch, 0 if ch != "sq" else 1.0) * (1 - t) + PARADO.get(ch, 0 if ch != "sq" else 1.0) * t
        q["tool"] = [p0["tool"][c] * (1 - t) + PARADO["tool"][c] * t for c in range(3)]
        q["feet"] = [[p0["feet"][f][c] * (1 - t) + PARADO["feet"][f][c] * t for c in range(3)] for f in range(2)]
        q["face"] = "normal"
        out.append(q)
    return out


# ---------------------------------------------------------------- frente: salto com vara por cima da marreta
def frente():
    D = percurso(True)
    P = 98.0                                    # onde a cabeça da marreta crava (px à frente do começo)
    h = [P - d for d in D]                      # a cabeça fincada, nas coordenadas do bicho em cada tick
    # o salto dura os ticks protegidos (0–6): crava, sobe, por cima (3–4), desce, solta; pousa no 7 (já sem proteção)
    ks = [
        # 0 crava: a marreta bate no chão bem à frente, o corpo dá o bote baixo, o pé de trás empurra
        pelas_maos(k(40, fincada(h[0], 32), [(-22, 0, 40), (22, 0, -5)], "forca", sq=0.9, bend=4, head=-22, ear=14,
                     ombro=(4, 1), fx=[poeira(h[0], 0, 4, 1), poeira(-22, 0, 2, -1)]), (-14, 5)),
        # 1 sobe: empurra no cabo, o quadril sobe, as pernas saem do chão para trás
        pelas_maos(k(50, fincada(h[1], 48), [(-30, -14, 60), (-12, -8, 30)], "grito", sq=1.08, bend=2, head=-30,
                     ear=20, ombro=(3, -2), pescoco=(2, -1)), (-14, -2)),
        pelas_maos(k(62, fincada(h[2], 64), [(-30, -40, 100), (-20, -34, 80)], "grito", sq=1.04, bend=0, head=-36,
                     ear=24, ombro=(2, -3), pescoco=(3, -1)), (-10, -8)),
        # 3–4 por cima: o corpo deitado sobre as mãos, pernas encolhidas debaixo
        pelas_maos(k(78, fincada(h[3], 78), [(-16, -50, 120), (-6, -48, 100)], "esquiva", sq=1.0, bend=-4,
                     head=-46, ear=22, ombro=(2, -3), pescoco=(3, -1)), (-3, -15)),
        pelas_maos(k(84, fincada(h[4], 92), [(-4, -50, 80), (4, -52, 60)], "esquiva", sq=1.0, bend=-4, head=-48,
                     ear=18, ombro=(1, -3), pescoco=(2, -1)), (2, -16)),
        # 5 passou: o corpo à frente da marreta, pernas vêm para a frente
        pelas_maos(k(55, fincada(h[5], 108), [(8, -30, 30), (16, -34, 20)], "esquiva", sq=1.0, bend=-2, head=-26,
                     ear=14, ombro=(-2, -2)), (8, -14)),
        # 6 solta: as mãos empurram o cabo para trás, os pés procuram o chão
        pelas_maos(k(30, fincada(h[6], 125), [(2, -12, 10), (14, -14, -10)], "esforco", sq=1.04, bend=0, head=-10,
                     ear=8, ombro=(-4, -1)), (14, -10)),
        # 7 pousa (já sem proteção): amassa, os dois pés no chão; a marreta sai do chão atrás
        k(16, (-6, -40, 165), [(-10, 0, 5), (14, 0, -10)], "esforco", dy=6, sq=0.84, bend=4, head=-6, ear=-14,
          fx=[poeira(-8, 0, 3, -1), poeira(16, 0, 2, 1), poeira(h[7], 0, 2, 0)]),
        # 8–12 derrapa: corpo para trás freando, a marreta sobe atrás, passa por cima da cabeça e desce na frente
        k(-8, (-2, -46, 215), [(-14, 0, 0), (18, 0, -15)], "esforco", dy=7, sq=0.88, bend=-4, head=8, ear=-20,
          tool_back=True, fx=[poeira(20, 0, 2, 1)]),
        k(-6, (4, -52, 260), [(-14, 0, 0), (18, 0, -15)], "esforco", dy=6, sq=0.9, bend=-4, head=6, ear=-14,
          tool_back=True),
        k(-2, (10, -52, 305), [(-13, 0, 0), (17, 0, -12)], "esforco", dy=5, sq=0.93, bend=-2, head=3, ear=-6),
        k(4, (16, -44, 350), [(-12, 0, 2), (15, 0, -6)], "esforco", dy=5, sq=0.95, head=0, ear=2),
        k(7, (17, -37, 390), [(-11, 0, 4), (13, 0, -2)], "normal", dy=4, sq=0.98, head=-1, ear=4),
    ]
    ks[-1]["tool"][2] -= 360
    ks += para_parado(ks[-1], len(D) - len(ks))
    # riscos de velocidade enquanto voa (atrás do corpo)
    for i in range(1, 7):
        ks[i].setdefault("fx", []).append(riscos(ks[i]["dx"] - 34, -38 + ks[i]["dy"] * 0.7, 1))
    return ks


# ---------------------------------------------------------------- trás: empurra a marreta e salta de costas
def tras():
    D = percurso(True)
    h0, h1 = 30.0, 30.0 + (D[1] - D[0])         # a cabeça fincada (o corpo vai para trás: ela fica mais à frente)
    ks = [
        # 0 crava à frente e encolhe para o empurrão
        pelas_maos(k(-4, fincada(h0, 56), [(-12, 0, 0), (10, 0, -5)], "forca", sq=0.88, bend=-4, head=-4, ear=10,
                     ombro=(2, 0), fx=[poeira(h0, 0, 4, 1)]), (-13, 4)),
        # 1 empurra: braços esticados no cabo, o corpo sai do chão de costas
        pelas_maos(k(-22, fincada(h1, 38), [(-12, -6, -20), (4, -4, -30)], "grito", sq=1.08, bend=-6, head=6,
                     ear=20, ombro=(5, 0), pescoco=(2, 0), fx=[poeira(-6, 0, 3, -1)]), (-19, 2)),
        # 2-6 voa de costas com a marreta na frente (escudo), encolhido
        pelas_maos(k(-28, (18, -56, 24), [(0, -16, -10), (12, -12, -20)], "grito", sq=1.0, bend=-6, head=8,
                     ear=22, ombro=(4, 0)), (-15, 2)),
        pelas_maos(k(-30, (16, -62, 12), [(2, -18, -10), (12, -18, -20)], "esquiva", sq=0.98, bend=-6, head=10,
                     ear=20, ombro=(3, -1)), (-14, 0)),
        pelas_maos(k(-26, (16, -60, 16), [(0, -16, -5), (12, -16, -15)], "esquiva", sq=0.98, bend=-5, head=10,
                     ear=16, ombro=(2, -1)), (-14, 1)),
        pelas_maos(k(-18, (17, -52, 22), [(-12, -9, 10), (6, -11, -5)], "esquiva", sq=1.0, bend=-4, head=8,
                     ear=10), (-14, 3)),
        pelas_maos(k(-12, (18, -46, 30), [(-15, -2, 10), (6, -5, 0)], "esforco", sq=1.02, bend=-2, head=6,
                     ear=4), (-14, 4)),
        # 7 pousa (último protegido): amassa, a marreta desce na frente com o peso
        k(10, (18, -36, 44), [(-16, 0, 5), (10, 0, 0)], "esforco", dy=7, sq=0.84, bend=4, head=-4, ear=-14,
          fx=[poeira(-16, 0, 4, -1)]),
        # 8-9 freia arrastando a marreta no chão
        k(14, fincada(42, 55), [(-16, 0, 5), (10, 0, 0)], "esforco", dy=8, sq=0.86, bend=6, head=-6, ear=-18,
          fx=[poeira(42, 0, 3, -1), poeira(-16, 0, 2, -1)]),
        k(12, fincada(40, 52), [(-14, 0, 5), (11, 0, 0)], "esforco", dy=7, sq=0.9, bend=4, head=-4, ear=-10,
          fx=[poeira(40, 0, 2, -1)]),
        k(9, (20, -36, 34), [(-12, 0, 5), (12, 0, 0)], "normal", dy=5, sq=0.95, bend=2, head=-2, ear=-2),
    ]
    ks[8] = pelas_maos(ks[8], (-14, 7))
    ks[9] = pelas_maos(ks[9], (-14, 7))
    ks += para_parado(ks[-1], len(D) - len(ks))
    for i in range(1, 7):
        ks[i].setdefault("fx", []).append(riscos(ks[i]["dx"] + 30, -38 + ks[i]["dy"] * 0.7, -1))
    return ks


# ---------------------------------------------------------------- no lugar: sobe na marreta em pé
def lugar():
    n = len(percurso(True))
    g = fincada(24, 90)
    ks = [
        pelas_maos(k(22, g, [(-12, 0, 0), (10, 0, 0)], "forca", sq=0.86, bend=4, head=-14, ear=10,
                     fx=[poeira(24, 0, 3, 0)]), (-10, 7)),
        pelas_maos(k(20, g, [(-10, -10, -30), (2, -12, -40)], "grito", sq=1.1, bend=-2, head=-10, ear=22,
                     ombro=(0, -3), pescoco=(1, -2)), (-8, -6)),
        pelas_maos(k(26, g, [(-6, -26, 40), (4, -28, 30)], "esquiva", sq=0.96, bend=2, head=-16, ear=18,
                     ombro=(1, -2)), (-5, -14)),
        pelas_maos(k(28, g, [(-4, -30, 50), (6, -32, 40)], "esquiva", sq=0.95, bend=3, head=-18, ear=14,
                     ombro=(1, -2)), (-4, -16)),
        pelas_maos(k(28, g, [(-4, -30, 50), (6, -32, 40)], "esquiva", sq=0.96, bend=3, head=-16, ear=10,
                     ombro=(1, -2)), (-4, -15)),
        pelas_maos(k(24, g, [(-6, -24, 30), (4, -26, 25)], "esquiva", sq=0.98, bend=2, head=-12, ear=6), (-5, -12)),
        pelas_maos(k(18, g, [(-10, -10, 10), (6, -12, 5)], "esforco", sq=1.04, bend=0, head=-6, ear=0), (-7, -6)),
        # 7 desce (último protegido): amassa no chão
        pelas_maos(k(18, g, [(-12, 0, 0), (10, 0, 0)], "esforco", sq=0.84, bend=4, head=-8, ear=-16,
                     fx=[poeira(-12, 0, 3, -1), poeira(12, 0, 3, 1)]), (-10, 8)),
        # 8-10 arranca a marreta do chão e ela sobe na frente
        pelas_maos(k(4, (20, -50, 70), [(-12, 0, 0), (12, 0, 0)], "esforco", sq=0.92, bend=-2, head=-2, ear=-10,
                     fx=[poeira(24, 0, 3, 0)]), (-12, 6)),
        k(2, (20, -50, 40), [(-12, 0, 0), (12, 0, 0)], "esforco", dy=4, sq=0.96, bend=-2, head=0, ear=-4),
        k(6, (18, -40, 26), [(-11, 0, 2), (12, 0, 0)], "normal", dy=4, sq=0.98, head=0, ear=2),
    ]
    ks += para_parado(ks[-1], n - len(ks))
    return ks


# ---------------------------------------------------------------- no ar: cambalhota encolhida abraçada na marreta
def ar(sentido):
    """O corpo se fecha em volta da marreta (cabo junto da barriga, cabeça da marreta nos joelhos) e a bola dá uma
    volta inteira para o lado em que ela anda; no fim abre de novo para a pose do ar."""
    n = len(percurso(False))
    giro = [50, 125, 195, 260, 310, 345, 360]
    c = (2.0, -34.0)                             # centro do giro: o meio do corpo encolhido
    ks = []
    for i in range(n):
        if i < len(giro):
            s_ = giro[i] * sentido
            p = k(30, (14, -34, 72), [(-4, -14, 60), (6, -16, 50)], "esquiva" if i > 0 else "grito", dy=-6,
                  sq=0.9, bend=8, head=-8, ear=20 if i < 3 else 10, spin=s_, spin_c=[c[0], c[1]], ombro=(3, 2),
                  pescoco=(1, 2))
            if 1 <= i <= 5:
                p["fx"] = [riscos(c[0] - 40 * sentido, c[1], sentido)]
        else:
            t = (i - len(giro) + 1) / (n - len(giro) + 1)
            p = k(30 * (1 - t) + 8 * t, (14 * (1 - t) - 2 * t, -34 * (1 - t) - 46 * t, 72 * (1 - t) + 175 * t),
                  [(-4 * (1 - t) - 8 * t, -14 * (1 - t) - 15 * t, 40), (6 * (1 - t) + 7 * t, -16 * (1 - t) - 17 * t, 30)],
                  "normal", dy=-6 * (1 - t) - 10 * t, sq=0.9 * (1 - t) + 0.96 * t, bend=8 * (1 - t) + 4 * t, head=-4,
                  ear=6)
            if t > 0.5:
                p["tool_back"] = True
        ks.append(p)
    return ks


def formata(p, nome, i):
    confere(nome, i, p)
    r = lambda v, n=1: round(float(v), n)       # noqa: E731
    o = {"lean": r(p["lean"]), "dx": r(p.get("dx", 0)), "dy": r(p.get("dy", 0)), "sq": r(p.get("sq", 1), 3),
         "bend": r(p.get("bend", 0)), "head": r(p.get("head", 0)), "tool": [r(c) for c in p["tool"]],
         "tsx": 1.0, "feet": [[r(c) for c in f] for f in p["feet"]], "face": p["face"], "ear": r(p.get("ear", 0)),
         "om": [r(c) for c in p.get("ombro", (0, 0))], "pe": [r(c) for c in p.get("pescoco", (0, 0))],
         "hdy": r(p.get("helmet_dy", 0)), "flip": 1.0, "spin": r(p.get("spin", 0)),
         "spin_c": [r(c) for c in p.get("spin_c", (0, -34))]}
    for ch in ("tool_back", "swap", "free", "hand_free", "fx"):
        if p.get(ch):
            o[ch] = p[ch]
    return o


def main():
    tipos = {"frente": frente(), "tras": tras(), "lugar": lugar(), "ar_frente": ar(1), "ar_tras": ar(-1)}
    out = {nome: [formata(p, nome, i) for i, p in enumerate(ks)] for nome, ks in tipos.items()}
    caminho = os.path.join(DADOS, "capivara_esquiva_rig.json")
    with open(caminho, "w", encoding="utf-8") as fh:
        json.dump({"nota": "Gerado por art/src/personagens/esquiva_arena.py (não editar à mão): a esquiva 'salto na "
                           "marreta' da capivara, uma pose por tick (i = duração − 1 − esq_t), nos números da capivara "
                           "em partes. fx = efeitos soltos naquele tick: poeira [x, y, quantas, para onde] e riscos de "
                           "velocidade [x, y, para onde], em px do bicho (x para a frente).",
                   "esquiva": out}, fh, ensure_ascii=False, separators=(",", ":"))
    print("ok:", caminho, {k_: len(v) for k_, v in out.items()})


if __name__ == "__main__":
    main()
