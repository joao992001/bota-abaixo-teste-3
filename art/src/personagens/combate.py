"""Combate da capivara — golpes desenhados quadro a quadro nos tempos do jogo (data/controller.json).

O controle manda: o impacto cai no fim do "preparo" do jogo (golpe rápido 0,05 s = 1 quadro a 24/s; pesado 0,40 s =
10 quadros). Toda a "atuação" vai nas poses: 1 quadro de antecipação forte, quadro de impacto com borrão (smear),
congelada (hitstop do jogo) e a continuação do movimento na recuperação.

Golpes (os que o robot.gd já tem): golpe 1 (2 variantes que se alternam), combo 2 (revés girando), combo 3 (tacada que
arremessa), para cima, para baixo no ar, investida correndo, marretada pesada (acerto e erro) e marreta negada.

Uso: python3 art/src/personagens/combate.py            → prancha + vídeo + tiras
     python3 art/src/personagens/combate.py folha      → só a prancha das poses
     python3 art/src/personagens/combate.py pesada,combo → só esses clipes (tiras)
"""
import math
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import anima as A  # noqa: E402
import capivara as C  # noqa: E402
from papel import rough  # noqa: E402
from svg import doc, queue, render_all  # noqa: E402

FPS = A.FPS
CTRL = A.CTRL
Q, HV, HS = CTRL["ataque_rapido"], CTRL["ataque_pesado"], CTRL["hitstop"]
P = C.POSES


def nf(sec):
    return max(1, round(sec * FPS))


Q_PREP, Q_ATIVO, Q_REC = nf(Q["preparo"]), nf(Q["ativo"]), nf(Q["recupera"])
H_PREP, H_REC_OK, H_REC_ERRO = nf(HV["preparo"]), nf(HV["recupera_acerto"]), nf(HV["recupera_erro"])
STOP_Q, STOP_H = nf(HS["rapido"]), nf(HS["pesado"] + 40 * HS["por_dano"])

# ---------------------------------------------------------------- poses-chave
GUARDA = dict(A.GUARDA, face="normal")
# golpe 1A — estocada: puxa a marreta para trás e enfia a cabeça de ferro para a frente
G1A_PREP = {"lean": -6, "dx": -2, "sq": 1.04, "head": -4, "tool": (-3, -31, -4), "feet": [(-12, 0, 0), (9, 0, 0)], "face": "esforco",
            "ear": 14}
G1A_HIT = {"lean": 24, "dx": 5, "sq": 0.94, "head": -14, "tool": (38, -29, -2), "feet": [(-13, 0, 18), (21, 0, 0)], "face": "grito",
           "ear": -24, "helmet_dy": 1}
G1A_FOLLOW = dict(G1A_HIT, lean=20, sq=0.97, tool=(35, -28, 6), face="esforco")
# golpe 1B — batida curta de cima: levanta por trás da cabeça e desce na frente
G1B_PREP = {"lean": -8, "sq": 1.07, "tool": (0, -52, -112), "tool_back": True, "feet": [(-12, 0, 0), (9, 0, 0)],
            "face": "esforco", "ear": 16}
G1B_HIT = {"lean": 22, "dx": 4, "sq": 0.88, "dy": 3, "tool": (25, -34, 40), "feet": [(-13, 0, 12), (19, 0, 0)],
           "face": "grito", "ear": -22, "helmet_dy": 1}
G1B_FOLLOW = dict(G1B_HIT, lean=18, sq=0.92, tool=(24, -31, 48), face="esforco")
# combo 2 — revés girando: puxa de lado, varre na horizontal e o corpo dá a volta inteira
G2_PREP = {"lean": -8, "dx": 2, "tool": (-3, -40, 172), "tool_back": True, "feet": [(-12, 0, -5), (12, 0, 0)],
           "face": "esforco", "ear": 8}
G2_HIT = {"lean": 16, "dx": 7, "sq": 0.96, "head": -12, "tool": (36, -32, 6), "feet": [(-14, 0, 15), (19, 0, 0)], "face": "grito",
          "ear": -20}
G2_GIRO1 = {"flip": 0.35, "lean": 6, "dx": 8, "tool": (20, -46, -30), "feet": [(-8, 0, 0), (10, 0, 0)], "face": "esforco"}
G2_GIRO2 = {"flip": -0.75, "lean": 4, "dx": 8, "tool": (-4, -42, 190), "tool_back": True, "feet": [(-9, 0, 0), (10, 0, 0)],
            "face": "esforco", "ear": 20}
G2_GIRO3 = {"flip": 0.3, "lean": 6, "dx": 8, "tool": (6, -44, 150), "tool_back": True, "feet": [(-9, 0, 0), (10, 0, 0)],
            "face": "esforco"}
# combo 3 — tacada que arremessa: agacha com a marreta baixa atrás, varre de baixo para cima e sai do chão
G3_PREP = {"lean": -16, "sq": 0.88, "dy": 4, "dx": 4, "tool": (-8, -28, 150), "tool_back": True,
           "feet": [(-15, 0, 0), (12, 0, 0)], "face": "forca", "ear": 20}
G3_HIT = {"air": -10, "lean": -8, "sq": 1.12, "dx": 10, "head": -10, "tool": (31, -40, -28), "feet": [(-11, -3, -15), (12, -1, 5)],
          "face": "grito", "ear": -28, "look": (1.0, -1.4)}
G3_FOLLOW = {"air": -16, "lean": -14, "sq": 1.06, "dx": 12, "tool": (4, -58, -112), "tool_back": True,
             "feet": [(-10, -5, -10), (11, -7, 10)], "face": "satisfeito", "ear": -10}
# para cima — gancho: agacha com a marreta baixa na frente e estica tudo para o alto
UP_PREP = {"lean": 14, "sq": 0.84, "dy": 5, "tool": (18, -25, 62), "feet": [(-12, 0, 0), (13, 0, 0)], "face": "esforco",
           "ear": 18}
UP_HIT = {"air": -12, "lean": -10, "head": -18, "sq": 1.18, "tool": (-3, -63, -100), "tool_back": True,
          "feet": [(-7, -3, 20), (6, -1, 10)], "face": "grito", "look": (0.6, -1.8), "ear": -30, "helmet_dy": -3}
UP_FOLLOW = dict(UP_HIT, air=-14, sq=1.1, tool=(-7, -60, -122), face="esforco")
# para baixo no ar — meteoro: ergue atrás e crava a marreta embaixo dos pés
DN_PREP = {"lean": -12, "sq": 1.06, "tool": (-4, -56, -130), "tool_back": True, "feet": [(-8, -6, 10), (8, -8, -10)],
           "face": "brilho", "ear": 22}
DN_HIT = {"lean": 18, "sq": 0.92, "tool": (12, -30, 96), "feet": [(-15, -12, 45), (-5, -15, 35)], "face": "grito",
          "ear": -30, "helmet_dy": -4}
# investida correndo — aríete: marreta deitada na frente da barriga, corpo todo para a frente
RUN_HIT = {"lean": 34, "dy": 2, "dx": 6, "head": -12, "tool": (31, -29, -2), "feet": [(-19, -2, 40), (16, 0, -10)],
           "face": "grito", "ear": -34}
RUN_SLIDE = {"lean": 8, "dx": 6, "sq": 0.94, "dy": 2, "tool": (27, -29, 12), "feet": [(-7, 0, 0), (19, 0, -18)],
             "face": "esforco", "ear": 20}
# marretada pesada — a atuação: agacha, ergue, SEGURA tremendo (bochecha cheia), olho brilha, PÁ
HV_ANT = {"lean": 12, "sq": 0.86, "dy": 4, "tool": (20, -28, 52), "feet": [(-12, 0, 0), (12, 0, 0)], "face": "esforco",
          "ear": 12}
HV_UP = {"lean": -8, "sq": 1.12, "dy": -1, "tool": (-2, -60, -108), "tool_back": True, "feet": [(-12, 0, 0), (11, 0, 0)], "face": "esforco",
         "ear": -16, "helmet_dy": -2}
HV_HOLD = {"lean": -16, "sq": 1.13, "dy": -1, "tool": (-8, -54, 215), "tool_back": True, "feet": [(-14, 0, 0), (13, 0, 0)],
           "face": "segura", "ear": -30, "head": -3}
HV_BRILHO = dict(HV_HOLD, face="brilho", sq=1.16, lean=-18, head=-6)
HV_OVER = {"lean": 8, "sq": 1.12, "dy": -3, "tool": (8, -60, 285), "feet": [(-14, 0, 5), (14, 0, 0)], "face": "grito",
           "ear": -15}
HV_DOWN = {"lean": 20, "sq": 1.0, "dy": 1, "tool": (22, -44, 352), "feet": [(-14, 0, 10), (15, 0, 0)], "face": "grito",
           "ear": 10}
HV_HIT = dict(P["pesado_golpe"], tool=(26, -28, 405), fx=[], fx_b=[])
HV_OK = {"lean": 16, "sq": 0.96, "dy": 2, "tool": (24, -30, 398), "feet": [(-14, 0, 10), (15, 0, 0)], "face": "satisfeito"}
# erro: a marreta afunda e prende; puxa, puxa, sai de uma vez e ele cambaleia
HV_PRESO = dict(HV_HIT, face="preso", sq=0.9, dy=5, lean=24)
HV_PUXA1 = {"lean": -6, "dx": 12, "tool": (28.4, -30.1, 410), "feet": [(-3, 0, -8), (22, 0, 12)], "face": "preso", "ear": 14}
HV_PUXA2 = {"lean": -14, "dx": 11, "sq": 1.04, "tool": (28.4, -30.1, 410), "feet": [(-5, 0, -12), (21, 0, 18)],
            "face": "preso", "ear": 22}
HV_SOLTA = {"lean": -22, "dx": 2, "sq": 1.08, "tool": (6, -52, 318), "feet": [(-17, -3, -15), (6, 0, 10)], "face": "susto",
            "ear": 30, "helmet_dy": -4}
HV_CAMBALEIA = {"lean": -8, "dx": -4, "sq": 0.94, "dy": 2, "tool": (16, -38, 30), "feet": [(-18, -5, -10), (2, 0, 0)],
                "face": "tonto", "ear": 18}
NEGADO = dict(GUARDA, face="negado", sq=0.97)

# alvo (outra capivara, de frente para a nossa) e reações
ALVO_BASE = dict(A.GUARDA, face="normal")
ALVO_LEVE = dict(A.APANHA)
ALVO_RODA = dict(A.RODA)


# ---------------------------------------------------------------- ferramentas de clipe
def smear(a, b, n=6, op=0.6):
    """Borrão da marreta entre duas poses: n fantasmas, do mais fraco (a) ao mais forte (perto de b)."""
    (x0, y0, a0), (x1, y1, a1) = a["tool"], b["tool"]
    return [(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, a0 + (a1 - a0) * t, op * (0.15 + 0.85 * t))
            for t in (i / n for i in range(n))]


def hold(p, n, tremor=0.0):
    out = []
    for i in range(n):
        q = dict(p)
        if tremor:
            q["dx"] = q.get("dx", 0) + (tremor if i % 2 else -tremor) * (0.6 + 0.4 * i / max(1, n - 1))
        out.append(q)
    return out


def settle(a, b, n):
    return A.build([(a, n, "out"), (b, 1, "io")])[:-1]


def alvo_track(n, eventos, x0=72.0, col=C.PLAYER[1]):
    """Poses do alvo quadro a quadro. eventos = {quadro: ("leve", empurrão, congela) | ("voa", vx, vy, congela)}."""
    out, x, y, vx, vy, spin, estado, t = [], x0, 0.0, 0.0, 0.0, 0.0, "base", 0
    stop = 0
    for i in range(n):
        if i in eventos:
            ev = eventos[i]
            if ev[0] == "leve":
                estado, t, stop = "leve", 0, ev[2]
                x += ev[1]
            else:
                estado, t, stop = "voa", 0, ev[3]
                vx, vy = ev[1], ev[2]
        if estado == "leve":
            if t <= stop:
                p = dict(ALVO_LEVE, flash=0.8 if t == 0 else 0.0)
            elif t < stop + 5:
                p = A.lerp_pose(ALVO_LEVE, ALVO_BASE, (t - stop) / 5)
                x += 0.6
            else:
                p, estado = dict(ALVO_BASE), "base"
            t += 1
        elif estado == "voa":
            if t <= stop:
                p = dict(ALVO_LEVE, flash=0.85 if t == 0 else 0.3)
            else:
                for _ in range(10):
                    vy = min(vy + CTRL["gravity"] * 0.1 / FPS * (0.5 if abs(vy) < CTRL["half_grav_threshold"] else 1),
                             CTRL["max_fall"])
                    x += vx * 0.1 / FPS
                    y += vy * 0.1 / FPS
                spin -= 42
                if y >= 0:
                    y, estado, t = 0.0, "pousa", 0
                    p = dict(P["pouso"])
                else:
                    p = dict(ALVO_RODA, spin=spin)
            t += 1
        elif estado == "pousa":
            p = A.lerp_pose(P["pouso"], ALVO_BASE, min(1, t / 6))
            t += 1
        else:
            p = dict(ALVO_BASE)
        p["air"] = y
        out.append((p, col, x, -1.0))
    return out


def com_alvo(frames, eventos, x0=72.0):
    for f, o in zip(frames, alvo_track(len(frames), eventos, x0)):
        f["outros"] = [o]
    return frames


def impacto_leve(p, x, y, r=9):
    q = dict(p)
    q["fx"] = q.get("fx", []) + [("estrela", x, y, r)]
    return q


# ---------------------------------------------------------------- clipes
def golpe_simples():
    """Golpe 1 nas duas variantes (o jogo alterna): estocada e batida curta. Cada um acerta o alvo."""
    f = hold(GUARDA, 5)
    eventos = {}
    for prep, hit, fol, star in ((G1A_PREP, G1A_HIT, G1A_FOLLOW, (76, -38, 10)), (G1B_PREP, G1B_HIT, G1B_FOLLOW, (62, -14, 10))):
        f += hold(prep, Q_PREP)
        h = impacto_leve(dict(hit, ghosts=smear(prep, hit)), *star)
        h["fx_b"] = [("linhas", -8, -46, 3, 18)]
        eventos[len(f)] = ("leve", 7, STOP_Q)
        f += [h] + hold(dict(hit, fx=[("estrela", star[0], star[1], 5)]), STOP_Q)
        f += [fol] + settle(fol, GUARDA, Q_REC)
        f += hold(GUARDA, 8)
    return A.secondary(com_alvo(f, eventos))


def combo():
    """Sequência de 3 (cada um encadeia na recuperação do anterior, como no jogo): estocada → revés girando →
    tacada que arremessa."""
    f = hold(GUARDA, 5)
    ev = {}
    # 1
    f += hold(G1A_PREP, Q_PREP)
    ev[len(f)] = ("leve", 7, STOP_Q)
    f += [impacto_leve(dict(G1A_HIT, ghosts=smear(G1A_PREP, G1A_HIT)), 76, -38)] + hold(G1A_HIT, STOP_Q) + [G1A_FOLLOW]
    # 2 — revés: antecipa de lado, varre, gira o corpo na continuação
    f += hold(G2_PREP, Q_PREP)
    h2 = impacto_leve(dict(G2_HIT, ghosts=smear(G2_PREP, G2_HIT, 7), fx_b=[("elipse", 10, -44, 52, 12, 200, 370, 6)]),
                      80, -44, 11)
    ev[len(f)] = ("leve", 9, STOP_Q)
    f += [h2] + hold(dict(G2_HIT, fx_b=[("elipse", 10, -44, 52, 12, 260, 370, 4)]), STOP_Q)
    f += [dict(G2_GIRO1, fx_b=[("elipse", 8, -44, 46, 12, 300, 420, 4)]), G2_GIRO2, G2_GIRO3]
    # 3 — tacada: agacha (antecipação), varre de baixo para cima e sai do chão; alvo voa
    f += hold(G3_PREP, Q_PREP)
    mid = {"lean": 4, "dx": 8, "sq": 0.95, "dy": 2, "tool": (14, -36, 60), "feet": [(-14, 0, 5), (14, 0, 0)]}
    h3 = dict(G3_HIT, ghosts=smear(G3_PREP, mid, 4, 0.4) + smear(mid, G3_HIT, 5),
              fx_b=[("arco", 8, -40, 46, 160, 300, 9)], fx=[("estrela", 52, -78, 14), ("poeira", 20, 0, 0.8)],
              shake=5)
    ev[len(f)] = ("voa", 520, -1150, STOP_H)
    f += [h3] + [dict(G3_HIT, shake=s) for s in (-3.5, 2)][:STOP_H]
    f += A.build([(G3_FOLLOW, 3, "out"), (dict(G3_FOLLOW, air=-8), 2, "in"),
                  (dict(P["pouso"], dx=12, sq=0.85, face="satisfeito", fx=[("poeira", 0, 0, 0.7)]), 1, "lin")])
    f += settle(dict(P["pouso"], dx=12, face="satisfeito"), dict(GUARDA, dx=12, face="satisfeito"), 5)
    f += hold(dict(GUARDA, dx=12, face="satisfeito"), 10)
    return A.secondary(com_alvo(f, ev))


def para_cima():
    f = hold(GUARDA, 5)
    f += hold(UP_PREP, Q_PREP)
    h = dict(UP_HIT, ghosts=smear(UP_PREP, UP_HIT, 7), fx_b=[("arco", 0, -60, 42, 100, -100, 8)],
             fx=[("estrela", -10, -108, 12), ("poeira", 0, 0, 0.6)])
    f += [h] + hold(dict(UP_HIT, fx=[("estrela", -10, -108, 6)]), STOP_Q)
    f += A.build([(UP_FOLLOW, 3, "out"), (dict(P["pouso"], sq=0.86), 1, "lin")])
    f += settle(P["pouso"], GUARDA, 5) + hold(GUARDA, 8)
    return A.secondary(f)


def para_baixo():
    """Pula; no alto ergue a marreta (olho brilha) e crava para baixo; cai mais rápido e acerta o chão."""
    ys, vs = A.jump_sim()
    f = hold(GUARDA, 4)
    top = min(range(len(ys)), key=lambda i: ys[i])
    for i in range(top - 1):
        p = A.air_pose(vs[i], i) if i else dict(A.SOBE, sq=1.2, fx=[("poeira", 0, 0, 0.7)])
        p["air"] = ys[i]
        f.append(p)
    y = ys[top - 1]
    f += [dict(DN_PREP, air=y - 3), dict(DN_PREP, air=y - 3)]          # antecipação no alto (Q_PREP + 1 de topo)
    f.append(dict(DN_HIT, air=y, ghosts=smear(DN_PREP, DN_HIT, 7), fx=[("estrela", 8, 14, 11)]))
    f += [dict(DN_HIT, air=y, fx=[("estrela", 8, 14, 6)])] * STOP_Q
    v = 0.0
    while y < 0:            # cai rápido (queda acelerada do jogo), marreta na frente
        v = min(v + CTRL["gravity"] / FPS, CTRL["fast_max_fall"])
        y = min(0.0, y + v / FPS)
        f.append(dict(DN_HIT, air=y, fx_b=[("linhas_v", -6, -60, 3, 22)]))
    land = dict(HV_HIT, face="grito", sq=0.82, dy=6, fx=[("poeira", 46, 0, 1.0), ("pedras", 50, 0, 0), ("estrela", 48, -2, 10)],
                shake=4)
    f += [land, dict(land, shake=-2.5, fx=[("poeira", 46, 0, 1.25, 0.7), ("pedras", 50, 0, 1)])]
    f += settle(dict(HV_OK, face="esforco"), GUARDA, 6) + hold(GUARDA, 8)
    return A.secondary(f)


def investida():
    """Correndo + golpe = aríete: o corpo vai junto com a marreta deitada; derrapa até parar."""
    run = A.run_cycle()
    sp = CTRL["max_run"] / FPS
    f = [dict(p, scroll=sp) for p in run[:8]]
    f += [dict(A.lerp_pose(run[8], RUN_HIT, 0.5), scroll=sp, face="esforco")] * Q_PREP
    h = dict(RUN_HIT, scroll=sp * 1.5, ghosts=smear(run[8] | {"tool": (9, -44, -150)}, RUN_HIT, 5, 0.4),
             fx_b=[("linhas", -14, -40, 4, 30)], fx=[("estrela", 76, -32, 11), ("poeira", -18, 0, 0.8)])
    f += [h] + [dict(RUN_HIT, scroll=0, fx=[("estrela", 76, -32, 6)])] * STOP_Q
    for j in range(6):      # derrapa
        p = A.lerp_pose(RUN_HIT, RUN_SLIDE, min(1, (j + 1) / 3))
        p["scroll"] = sp * 1.2 * (1 - j / 6)
        p["fx"] = [("poeira", 20, 0, 0.5 + 0.12 * j)]
        f.append(p)
    f += settle(RUN_SLIDE, GUARDA, 5) + hold(GUARDA, 8)
    return A.secondary(f)


def pesada(acerta=True):
    """Marretada pesada: 10 quadros de preparo (0,40 s) — agacha, ergue, SEGURA tremendo de bochecha cheia, o olho
    brilha (ting!) e PÁ. Acerto: congela, tela treme, alvo voa, cara de satisfeito. Erro: a marreta prende no chão."""
    f = hold(GUARDA, 5)
    pre = [HV_ANT, HV_UP] + hold(HV_HOLD, 5, tremor=1.1) + [dict(HV_BRILHO, fx=[("brilho", -38, -76, 11)])]
    pre += [dict(HV_OVER, ghosts=smear(HV_BRILHO, HV_OVER, 6)), dict(HV_DOWN, ghosts=smear(HV_OVER, HV_DOWN, 6, 0.7))]
    pre[2]["fx"] = [("brilho", -40, -74, 6)]
    assert len(pre) == H_PREP, "o impacto tem de cair no fim do preparo do jogo"
    f += pre
    i_hit = len(f)
    big = [("poeira", 54, 0, 1.1), ("pedras", 56, 0, 0), ("estrela", 54, -4, 18), ("racha", 52, 0, 1.0),
           ("onda", 54, 0, 30, 0.9)]
    hit = dict(HV_HIT, ghosts=smear(HV_DOWN, HV_HIT, 5, 0.8), fx=big, fx_b=[("arco", 4, -46, 50, -150, 45, 10)], shake=8,
               bg="#fff3c4")
    f.append(hit)
    if acerta:
        f += [dict(HV_HIT, shake=s, fx=[("poeira", 54, 0, 1.25, 0.85), ("pedras", 56, 0, 1), ("estrela", 54, -4, 11),
                                        ("racha", 52, 0, 1.0), ("onda", 54, 0, 44, 0.6)]) for s in (-6, 4)][:STOP_H]
        rest = A.build([(dict(HV_HIT, sq=0.92), 2, "out"), (HV_OK, H_REC_OK - 1, "io"), (HV_OK, 1, "lin")])
        for j, p in enumerate(rest):
            p["fx"] = [("poeira", 54, 0, 1.4 + 0.1 * j, max(0, 0.6 - 0.15 * j)), ("racha", 52, 0, 1.0, max(0.3, 1 - 0.1 * j))]
            if j < 2:
                p["fx"].append(("pedras", 56, 0, 2 + j))
        f += rest + settle(HV_OK, dict(GUARDA, face="satisfeito"), 6) + hold(dict(GUARDA, face="satisfeito"), 10)
        return A.secondary(com_alvo(f, {i_hit: ("voa", 760, -1050, STOP_H)}, x0=78))
    # erro: sem congelada (não acertou ninguém); fica preso H_REC_ERRO quadros
    seq = ([dict(HV_PRESO, fx=[("poeira", 54, 0, 1.3, 0.8), ("racha", 52, 0, 1.0)])] * 2
           + A.build([(HV_PUXA1, 2, "io"), (HV_PRESO, 1, "in"), (HV_PUXA2, 2, "io"), (dict(HV_PUXA2, lean=-19), 1, "lin")])[:-1]
           + [dict(HV_SOLTA, fx=[("pedras", 40, -6, 1), ("poeira", 50, 0, 0.9, 0.8)], ghosts=smear(HV_PUXA2, HV_SOLTA, 4, 0.5))]
           + [HV_CAMBALEIA, dict(HV_CAMBALEIA, dx=-6, lean=-5)])
    for p in seq:
        p.setdefault("fx", [("racha", 52, 0, 1.0, 0.7)])
    seq = seq[:H_REC_ERRO]
    f += seq + settle(dict(HV_CAMBALEIA, dx=-6), dict(GUARDA, dx=-6, face="negado"), 5)
    f += hold(dict(GUARDA, dx=-6, face="negado"), 10)
    return A.secondary(f)


def negado():
    """Aperta o pesado ainda recarregando: a marreta treme, faísca ('clanc') e ele faz cara de '-_-'."""
    f = hold(GUARDA, 5)
    for j, dx in enumerate((1.6, -1.6, 1.2, -0.8)):
        q = dict(NEGADO, tool=(16 + dx, -36, 20 + dx * 3))
        if j < 2:
            q["fx"] = [("faisca", 52, -26)]
        f.append(q)
    f += hold(NEGADO, 12) + settle(NEGADO, GUARDA, 4) + hold(GUARDA, 4)
    return A.secondary(f)


# ---------------------------------------------------------------- prancha das poses
FOLHA = [
    ("GOLPE 1 · A estocada", [("prep", G1A_PREP), ("impacto", G1A_HIT)]),
    ("GOLPE 1 · B batida curta", [("prep", G1B_PREP), ("impacto", G1B_HIT)]),
    ("COMBO 2 · revés girando", [("prep", G2_PREP), ("impacto", G2_HIT), ("gira", G2_GIRO2)]),
    ("COMBO 3 · tacada (arremessa)", [("prep", G3_PREP), ("impacto", G3_HIT), ("depois", G3_FOLLOW)]),
    ("PARA CIMA · gancho", [("prep", UP_PREP), ("impacto", UP_HIT)]),
    ("NO AR PARA BAIXO · meteoro", [("prep", DN_PREP), ("impacto", DN_HIT)]),
    ("CORRENDO · aríete", [("impacto", RUN_HIT), ("derrapa", RUN_SLIDE)]),
    ("PESADA · atuação", [("agacha", HV_ANT), ("ergue", HV_UP), ("SEGURA", HV_HOLD), ("brilha", HV_BRILHO),
                          ("PÁ", dict(HV_HIT, fx=[("estrela", 54, -4, 16), ("racha", 52, 0, 1.0)])), ("acertou", HV_OK)]),
    ("PESADA · errou", [("presa", HV_PRESO), ("puxa", HV_PUXA2), ("solta", HV_SOLTA), ("tonta", HV_CAMBALEIA)]),
]


def folha():
    W, k, sp, rh = 1920, 1.65, 205, 300
    rows = [FOLHA[0:2] + FOLHA[4:5], FOLHA[2:4], FOLHA[5:7] + [FOLHA[8]], [FOLHA[7]]]
    H = 140 + len(rows) * rh + 20
    b = [f'<rect width="{W}" height="{H}" fill="#a9e4ec"/>',
         C.label(W / 2, 58, "CAPIVARA — GOLPES (poses-chave do combate)", 40),
         C.label(W / 2, 94, "cada golpe tem antecipação própria, quadro de impacto com borrão e continuação; "
                 "o impacto cai no tempo do jogo", 21, "#2a4a58", weight=500)]
    for r, row in enumerate(rows):
        y0 = 125 + r * rh
        tot = sum(50 + len(ps) * sp for _, ps in row) + 20 * (len(row) - 1)
        x = (W - tot) / 2
        for title, poses in row:
            w = 50 + len(poses) * sp
            b.append(C.card(x, y0, w, rh - 20))
            b.append(C.label(x + w / 2, y0 + 34, title, 22, "#2a4a58"))
            for i, (nm, p) in enumerate(poses):
                cx, gy = x + 95 + i * sp, y0 + rh - 62
                body = C.draw(p, C.PLAYER[0])
                fl = p.get("flip", 1.0)
                b.append(f'<path d="M{cx - 80},{gy} H{cx + 95}" stroke="#7fb8c4" stroke-width="4" stroke-linecap="round"/>')
                b.append(f'<g transform="translate({cx},{gy}) scale({k * fl:.3f},{k})">{body}</g>')
                b.append(C.label(cx + 10, gy + 30, nm, 19))
            x += w + 20
    return doc(W, H, f'<g filter="url(#rough)">{"".join(b)}</g>', rough(seed=8, scale=0.7, freq=0.08)), W, H


# ---------------------------------------------------------------- vídeo
def lento(paths, out_dir, k=4):
    """Câmera lenta: cada quadro repetido k vezes, com o carimbo 'câmera lenta'."""
    from PIL import Image, ImageDraw, ImageFont
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 22)
    except OSError:
        font = ImageFont.load_default()
    os.makedirs(out_dir, exist_ok=True)
    res = []
    for i, p in enumerate(paths):
        im = Image.open(p).convert("RGB")
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((A.VW - 236, 18, A.VW - 18, 56), 10, fill="#2a1a2e")
        d.text((A.VW - 222, 24), f"CÂMERA LENTA ×{k}", fill="#ffe27a", font=font)
        q = os.path.join(out_dir, f"{i:03d}.png")
        im.save(q)
        res += [q] * k
    return res


if __name__ == "__main__":
    col = C.PLAYER[0]
    arg = sys.argv[1] if len(sys.argv) > 1 else ""
    svg, W, H = folha()
    queue(svg, f"{C.SRC}/golpes.svg", f"{C.OUT}/capivara_golpes.png", W, H, 1)
    render_all()
    if arg == "folha":
        sys.exit(0)
    so = arg.split(",") if arg else None
    CL = dict(A.CLOSE, x0=250)
    clips = [
        ("simples", golpe_simples(), CL, "GOLPE SIMPLES (2 variantes)", "estocada · batida curta — o jogo alterna"),
        ("combo", combo(), CL, "COMBO 1-2-3", "estocada → revés girando → tacada que arremessa"),
        ("cima", para_cima(), dict(A.CLOSE, x0=320), "GOLPE PARA CIMA", "gancho: agacha e estica tudo"),
        ("baixo", para_baixo(), dict(A.WIDE, x0=320), "NO AR, PARA BAIXO", "meteoro: crava a marreta e desce rápido"),
        ("investida", investida(), dict(A.CLOSE, x0=230), "INVESTIDA (correndo)", "aríete: o corpo vai junto"),
        ("pesada", pesada(True), CL, "MARRETADA PESADA — ACERTO",
         f"ergue, SEGURA, olho brilha, PÁ — impacto em {HV['preparo']} s"),
        ("pesada_erro", pesada(False), dict(A.CLOSE, x0=300), "MARRETADA PESADA — ERRO",
         f"a marreta prende: {HV['recupera_erro']} s vulnerável"),
        ("negado", negado(), dict(A.CLOSE, x0=300), "PESADA RECARREGANDO", "a marreta treme, 'clanc', cara de -_-"),
    ]
    os.makedirs(os.path.join(C.OUT, "tiras"), exist_ok=True)
    seq = []
    for name, frames, cam, title, sub in clips:
        if so and name not in so:
            continue
        paths, boxes = A.render("c_" + name, frames, col, cam, title, sub)
        A.strip(paths, os.path.join(C.OUT, "tiras", f"c_{name}.png"), boxes)
        seq += paths + paths[-1:] * 8
        seq += lento(paths, os.path.join(C.OUT, "quadros", "c_" + name + "_lento"), 4) + paths[-1:] * 8
        print(f"{name}: {len(frames)} quadros")
    if so:
        sys.exit(0)
    A.mp4(seq, os.path.join(C.OUT, "capivara_combate.mp4"))
    print("vídeo:", len(seq), "quadros =", round(len(seq) / FPS, 1), "s")
