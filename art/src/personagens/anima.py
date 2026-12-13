"""Animação quadro a quadro do boneco de curvas (método D, docs/revisoes/estrategia_personagem_animacao.md).

Um CLIPE é uma lista de chaves (pose, quadros até a próxima, curva). Cada quadro é uma pose nova, desenhada do zero
(papel e giz), e o movimento secundário (capacete, orelhas) é calculado depois, com atraso, a partir do movimento do
corpo. Saída: quadros PNG, GIF/MP4 para o usuário aprovar e tira de quadros para revisar arcos e espaçamento.

Uso: python3 art/src/personagens/anima.py  → art/out/personagens/capivara_movimentos.mp4 (todos os movimentos,
com nome na tela) + tiras de revisão em art/out/personagens/tiras/
"""
import json
import math
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import capivara as C  # noqa: E402
from papel import rough  # noqa: E402
from svg import doc, queue, render_all  # noqa: E402

FPS = 24
DEF = {"lean": 0.0, "dy": 0.0, "dx": 0.0, "sq": 1.0, "head": 0.0, "ear": 0.0, "helmet_dy": 0.0, "air": 0.0,
       "look": (1.2, 0.3)}
CTRL = json.load(open(os.path.join(C.ROOT, "data/controller.json"), encoding="utf-8"))
MODOS = json.load(open(os.path.join(C.ROOT, "data/modos.json"), encoding="utf-8"))
DUPLO = float(MODOS["demolicao"]["recuperacao"]["pulo_duplo"]) if "demolicao" in MODOS else 0.82


def ease(t, kind):
    if kind == "lin":
        return t
    if kind == "in":        # sai devagar, chega rápido (queda do golpe)
        return t * t * t
    if kind == "out":       # sai rápido, chega devagar (recuperação)
        return 1 - (1 - t) ** 3
    return t * t * (3 - 2 * t)   # "io": suave nas duas pontas


def mix(a, b, t):
    if isinstance(a, bool) or isinstance(b, bool) or isinstance(a, str) or isinstance(b, str):
        return a if t < 0.5 else b
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return a + (b - a) * t
    if isinstance(a, (tuple, list)) and isinstance(b, (tuple, list)) and len(a) == len(b):
        return type(a)(mix(x, y, t) for x, y in zip(a, b))
    return a if t < 0.5 else b


def lerp_pose(a, b, t):
    out = {}
    for k in set(a) | set(b):
        if k in ("fx", "fx_b"):
            continue
        out[k] = mix(a.get(k, DEF.get(k)), b.get(k, DEF.get(k)), t)
    return out


def build(keys, loop=False):
    """keys = [(pose, quadros_ate_a_proxima, curva, extras)] → lista de poses (uma por quadro)."""
    frames = []
    n = len(keys)
    for i in range(n if loop else n - 1):
        a, cnt, kind = keys[i][0], keys[i][1], keys[i][2]
        extra = keys[i][3] if len(keys[i]) > 3 else {}
        b = keys[(i + 1) % n][0]
        for j in range(cnt):
            p = lerp_pose(a, b, ease(j / cnt, kind))
            if j == 0:
                p.update(extra)
            frames.append(p)
    if not loop:
        last = dict(keys[-1][0])
        frames.append(last)
    return frames


def secondary(frames, loop=False):
    """Movimento secundário com atraso: capacete e orelhas reagem ao sobe-e-desce do corpo um quadro depois."""
    ys = [f.get("dy", 0) + f.get("air", 0) for f in frames]
    n = len(frames)
    hel, ear = 0.0, 0.0
    for _ in range(2 if loop else 1):     # 2 voltas no laço para o atraso "assentar"
        for i in range(n):
            v = ys[i] - ys[i - 1] if (loop or i > 0) else 0.0
            hel += (-v * 0.55 - hel) * 0.5      # mola: o capacete fica para trás do movimento
            ear += (v * 3.5 - ear) * 0.45       # orelha sacode
            frames[i]["helmet_dy"] = frames[i].get("helmet_dy", 0) + max(-4, min(3, hel))
            frames[i]["ear"] = frames[i].get("ear", 0) + max(-25, min(25, ear))
    return frames


# ---------------------------------------------------------------- clipes
def run_cycle():
    """Corrida: 8 chaves (perna de perto e de longe) em 12 quadros a 24/s (0,5 s por ciclo). A mão de trás leva a
    marreta no ombro; a da frente balança ao contrário da perna da frente."""
    near = [  # (pose, quadros)
        ({"lean": 19, "dy": 1, "sq": 0.97, "feet": [(-13, -2, 32), (15, 0, -16)], "hand_free": (-6, -32)}, 2),  # contato
        ({"lean": 20, "dy": 4, "sq": 0.88, "feet": [(-10, -10, 55), (6, 0, 0)], "hand_free": (-3, -31)}, 1),     # desce
        ({"lean": 18, "dy": -1, "sq": 1.0, "feet": [(3, -12, 15), (-4, 0, 10)], "hand_free": (9, -32)}, 2),      # passagem
        ({"lean": 17, "dy": -6, "sq": 1.09, "feet": [(13, -6, -10), (-12, -4, 42)], "hand_free": (19, -41)}, 1),  # alto
    ]
    far = []
    for k, n in near:   # meia-volta: pernas trocadas, braço da frente no sentido oposto
        hf = {(-6, -32): (20, -43), (-3, -31): (17, -40), (9, -32): (3, -31), (19, -41): (-5, -32)}[k["hand_free"]]
        far.append((dict(k, feet=[k["feet"][1], k["feet"][0]], hand_free=hf), n))
    keys = []
    for k, n in near + far:
        p = dict(k, tool=(9, -44 + k["dy"] * 0.7, -150), tool_back=True, free="f", ear=-16)
        keys.append((p, n, "io"))
    frames = build(keys, loop=True)
    # sobreposição: a marreta e a cabeça seguem o sobe-e-desce do corpo com 1 quadro de atraso
    n = len(frames)
    for i in range(n):
        dy_prev = frames[i - 1]["dy"]
        x, y, a = frames[i]["tool"]
        frames[i]["tool"] = (x, y, a + dy_prev * 2.2)
        frames[i]["head"] = -8 + dy_prev * 0.9
    return secondary(frames, loop=True)


def heavy():
    """Marretada pesada nos tempos do controller.json: preparo → (impacto) → recuperação."""
    hp = CTRL["ataque_pesado"]
    prep = round(hp["preparo"] * FPS)            # 0,40 s = 10 quadros
    ativo = max(2, round(hp["ativo"] * FPS))     # 0,07 s ≈ 2
    rec = round(hp["recupera_acerto"] * FPS)     # 0,16 s ≈ 4
    P = C.POSES
    guard = dict(P["parado"])
    # ângulos CONTÍNUOS (55 → 110 → 165 → 200 → 285 → 405): a marreta SOBE, vai para trás, passa por cima e desce.
    # O botão é apertado no quadro 3; o impacto cai no fim do preparo (regra de ouro), 10 quadros (0,40 s) depois.
    lift = {"lean": 0, "sq": 1.05, "dy": -1, "tool": (14, -50, 112), "tool_back": False, "feet": [(-9, 0, 0), (10, 0, 0)],
            "face": "forca", "ear": -6}
    dip = {"lean": 6, "dy": 3, "sq": 0.92, "tool": (8, -40, 165), "tool_back": True, "feet": [(-11, 0, 0), (11, 0, 0)],
           "face": "forca", "ear": 10}
    wind = dict(P["pesado_prep"])                                                   # ângulo 200
    shake = dict(wind, lean=-15, sq=1.09, dy=-1, tool=(-14, -48, 212), dx=-1.0)    # continua carregando
    over = {"lean": 8, "sq": 1.12, "dy": -3, "tool": (8, -58, 285), "feet": [(-14, 0, 5), (14, 0, 0)], "face": "grito",
            "ear": -15}
    hit = dict(P["pesado_golpe"], tool=(26, -28, 405))
    hit2 = dict(hit, sq=0.9, dy=5, lean=24)
    rec1 = {"lean": 18, "sq": 0.95, "dy": 3, "tool": (22, -30, 410), "feet": [(-14, 0, 10), (15, 0, 0)], "face": "esforco"}
    rest = dict(guard, tool=(14, -35, 415))
    impact_fx = {"fx_b": [("arco", 4, -46, 50, -150, 35, 9)],
                 "fx": [("estrela", 54, -3, 14), ("pedras", 56, 0), ("poeira", 54, 0, 1.0)]}
    keys = [
        (guard, 3, "io"),                      # parado (antes do botão)
        (guard, 2, "out"),                     # botão: começa a levantar
        (lift, 2, "io"),
        (dip, 2, "io"),
        (wind, 2, "lin"),
        (shake, 1, "in"),
        (over, 1, "lin", {"fx_b": [("arco", 4, -46, 48, -170, -40, 8)]}),
        (hit, ativo + 2, "lin", impact_fx),    # ativo + congelada (hitstop)
        (hit2, rec, "out"),
        (rec1, 8, "io"),
        (rest, 1, "io"),
    ]
    assert sum(k[1] for k in keys[1:7]) == prep, "o impacto tem de cair no fim do preparo"
    frames = build(keys)
    hit_i = sum(k[1] for k in keys[:7])
    for j, amp in enumerate((7, -5, 3.5, -2, 1)):          # tremor de tela no impacto, some em 5 quadros
        frames[hit_i + j]["shake"] = amp
    # o impacto dura: estrela encolhe, poeira cresce e some, pedras voam
    for j, (r, ds, op) in enumerate(((16, 1.0, 0.92), (10, 1.25, 0.85), (5, 1.45, 0.6), (0, 1.6, 0.35))):
        fx = [("poeira", 54, 0, ds, op), ("pedras", 56, 0, j)]
        if r:
            fx.append(("estrela", 54, -3, r))
        frames[hit_i + j]["fx"] = fx
    # tremor no preparo cheio e congelada curta no impacto (hitstop do jogo)
    for i, f in enumerate(frames):
        if f.get("face") == "forca" and f.get("lean", 0) < -9:
            f["dx"] = f.get("dx", 0) + (0.8 if i % 2 else -0.8)
    # rastro: quando a marreta gira rápido, fantasmas dos 2 quadros anteriores
    for i in range(2, len(frames)):
        t0, t1, t2 = frames[i]["tool"], frames[i - 1]["tool"], frames[i - 2]["tool"]
        if abs(t0[2] - t1[2]) > 30:
            frames[i]["ghosts"] = [(*t1, 0.55), (*t2, 0.28)]
    return secondary(frames)


# ---------------------------------------------------------------- física (a mesma do robot.gd)
def jump_sim(t_double=None, t_freeze=None, freeze_len=0.0, max_frames=60):
    """Pulo segurando o botão: sustain → gravidade (metade perto do topo) → chão. Devolve y (negativo = alto) por
    quadro e o quadro em que pousou. t_double = segundos até o pulo duplo; t_freeze = esquiva no ar (para a queda)."""
    g, js, vjt = CTRL["gravity"], CTRL["jump_speed"], CTRL["var_jump_time"]
    hg, mf = CTRL["half_grav_threshold"], CTRL["max_fall"]
    y, v, var, t, dt = 0.0, -js, vjt, 0.0, 1 / 240
    did, ys, vs = False, [], []
    for _ in range(max_frames):
        ys.append(y)
        vs.append(v)
        for _ in range(10):
            if t_double is not None and not did and t >= t_double:
                v, var, did = -js * DUPLO, vjt * 0.6, True
            frozen = t_freeze is not None and t_freeze <= t < t_freeze + freeze_len
            if frozen:
                v = 0.0
            elif var > 0:
                v = min(v, -js)
                var -= dt
            else:
                v = min(v + g * (0.5 if abs(v) < hg else 1.0) * dt, mf)
            y += v * dt
            t += dt
            if y >= 0 and v > 0:
                ys.append(0.0)
                vs.append(0.0)
                return ys, vs
    return ys, vs


# ---------------------------------------------------------------- poses extras (no ar, reações)
P = C.POSES
SOBE = {"lean": 4, "tool": (6, -50, -118), "tool_back": True, "feet": [(-6, -1, 40), (4, 0, 25)], "face": "esforco",
        "ear": -20}
TOPO = {"lean": 2, "sq": 0.98, "tool": (8, -48, -112), "tool_back": True, "feet": [(-8, -6, 10), (8, -8, -10)],
        "face": "normal", "look": (1.0, 1.6)}
# caindo de um pulo de propósito: rosto atento (não susto), marreta pendurada; o ângulo vai por TRÁS (−278 = 82)
CAI = {k: v for k, v in P["queda"].items() if k != "air"}   # braço da frente equilibrando, marreta para trás
ENCOLHE = {"lean": 10, "sq": 0.9, "tool": (10, -40, -150), "tool_back": True, "feet": [(-2, -14, 60), (8, -16, 40)],
           "face": "esforco", "spin_c": (2, -40)}
MERGULHO_AR = {"lean": 80, "head": -55, "sq": 1.12, "tool": (44, -30, 5), "feet": [(-26, -14, 80), (-20, -10, 70)],
               "face": "esquiva", "ear": -35}
APANHA = {"lean": -18, "head": -15, "sq": 0.88, "tool": (2, -40, 200), "tool_back": True,
          "feet": [(-10, 0, 0), (8, -2, 10)], "face": "apanha", "ear": 30, "helmet_dy": -4}
RODA = {"lean": -10, "tool": (-6, -50, 220), "tool_back": True, "feet": [(-14, -6, -30), (12, -10, 30)],
        "face": "susto", "ear": 25, "spin_c": (0, -44)}
RECUPERA = {"lean": 2, "sq": 1.02, "tool": (2, -50, -125), "tool_back": True, "free": "f", "hand_free": (25, -41), "feet": [(-12, -4, 20), (10, -2, -10)], "face": "esforco",
            "ear": -10, "spin_c": (0, -44)}
LEVANTA = {"lean": 30, "dy": 4, "sq": 0.92, "tool": (30, -20, 10), "feet": [(-14, -2, 30), (6, 0, 0)], "face": "normal"}
GUARDA = {"lean": 8, "tool": (16, -36, 20), "feet": [(-10, 0, 5), (12, 0, 0)], "face": "esforco"}


def air_pose(v, age=0):
    """Pose no ar pela velocidade vertical (subindo estica, topo flutua, caindo abre). age = quadros desde o impulso:
    subindo, as pernas vão encolhendo aos poucos (a pose nunca fica parada)."""
    if v < -300:
        p = lerp_pose(SOBE, TOPO, min(0.55, age / 10))
        p["sq"] = 1 + min(0.16, -v / 6000)
    elif v < 250:
        p = lerp_pose(SOBE, TOPO, (v + 300) / 550) if v < 0 else lerp_pose(TOPO, CAI, v / 250 * 0.5)
    else:
        p = lerp_pose(TOPO, CAI, min(1.0, 0.5 + v / 1200))
        p["sq"] = 1.0 + min(0.06, v / 12000)
        p["ear"] = p.get("ear", 0) + (6 if age % 2 else -4)      # orelhas tremulando na queda
    return p


def landing(wx=0.0):
    """Pouso: amassa forte, devolve um pouquinho esticado (sobra) e assenta no parado."""
    land = dict(P["pouso"], wx=wx)
    out = [land, dict(land, sq=0.8, fx=[("poeira", -16, 0, 1.0), ("poeira", 18, 0, 1.0)])]
    out += build([(dict(land, fx=[], sq=0.86), 2, "out"), (dict(P["parado"], sq=1.05, dy=-1, wx=wx), 2, "io"),
                  (dict(P["parado"], wx=wx), 1, "io")])
    return out + [dict(P["parado"], wx=wx) for _ in range(6)]


# ---------------------------------------------------------------- clipes novos
def idle():
    """Parado: respira, balança de leve, pisca e mexe a orelha (2 voltas de 2 s)."""
    out = []
    for i in range(72):
        ph = 2 * math.pi * (i % 48) / 48
        p = dict(P["parado"])
        p.update(sq=1 + 0.022 * math.sin(ph), dy=-0.6 * math.sin(ph), head=1.5 * math.sin(ph - 0.6),
                 lean=4 + 0.8 * math.sin(ph))
        if i % 48 in (30, 31):
            p["face"] = "piscar"
        if 52 <= i <= 66:
            p["look"] = (0.1, 0.9)
            p["head"] = p["head"] + 3
        if 38 <= i % 48 <= 43:
            p["ear"] = 18 * (1 - ((i % 48) - 38) / 6) * (1 if i % 2 else -0.4)
        out.append(p)
    return out


def turn():
    """Correndo para a direita → derrapa (3 quadros, o mesmo tempo da frenagem do controle) → vira (2) → corre."""
    run = run_cycle()
    stop_t = CTRL["max_run"] / CTRL["decel_ground"]            # 576 / 4800 = 0,12 s
    nskid = max(2, round(stop_t * FPS))
    skid = {"lean": -14, "sq": 0.92, "dy": 2, "tool": (7, -44, -145), "tool_back": True, "free": "f",
            "hand_free": (18, -38), "feet": [(-4, 0, 0), (16, 0, -22)], "face": "esforco", "ear": 22, "helmet_dy": 1}
    frames = [dict(f, scroll=CTRL["max_run"] / FPS) for f in run]
    last = run[-1]
    for j in range(nskid):
        t = (j + 1) / nskid
        p = lerp_pose(last, skid, min(1, t * 1.6))
        p["scroll"] = CTRL["max_run"] / FPS * (1 - t)
        p["fx"] = [("poeira", 18, 0, 0.6 + 0.3 * j)]
        frames.append(p)
    for flip in (0.25, -0.6):
        p = dict(skid, flip=flip, lean=4, feet=[(-6, 0, 0), (6, 0, 0)])
        p["scroll"] = 0
        frames.append(p)
    for f in run:
        frames.append(dict(f, flip=-1, scroll=-CTRL["max_run"] / FPS))
    return frames


def jumps():
    """Pulo segurando o botão + pulo duplo (cambalhota encolhida) no topo; pousa e volta a ficar parado."""
    ys, vs = jump_sim(t_double=0.34)
    frames = [dict(P["parado"]) for _ in range(4)]
    dj = round(0.34 * FPS)
    for i, (y, v) in enumerate(zip(ys[:-1], vs[:-1])):
        p = air_pose(v, i if i < dj else i - dj)
        if i == 0:
            p = dict(SOBE, sq=1.22, fx=[("poeira", 0, 0, 0.7)])
        if dj <= i < dj + 9:   # cambalhota de 360° encolhido, rápida no começo
            t = (i - dj) / 9
            p = lerp_pose(ENCOLHE, p, max(0, (t - 0.7) / 0.3))
            p["spin"] = 360 * (1 - (1 - t) ** 2)
            p["spin_c"] = (2, -40)
        p["air"] = y
        frames.append(p)
    frames += landing(0.0)
    return secondary(frames)


def quick_combo():
    """3 golpes rápidos (estocada, de baixo para cima, golpe curto por cima) nos tempos do controller.json."""
    q = CTRL["ataque_rapido"]
    act = max(1, round(q["ativo"] * FPS))
    rec = max(1, round(q["recupera"] * FPS))
    r1p = {"lean": 4, "tool": (2, -37, 0), "feet": [(-9, 0, 0), (10, 0, 0)], "face": "esforco"}
    r1 = {"lean": 18, "tool": (26, -38, -4), "feet": [(-11, 0, 15), (16, 0, 0)], "face": "esforco", "dx": 3,
          "fx": [("estrela", 72, -38, 7)], "fx_b": [("linhas", -6, -44, 3, 16)]}
    r2p = {"lean": 10, "tool": (14, -26, 40), "feet": [(-10, 0, 5), (14, 0, 0)], "face": "esforco", "dx": 4}
    r2 = {"lean": 6, "sq": 1.07, "dy": -2, "tool": (20, -48, -55), "feet": [(-10, 0, 10), (14, 0, 0)],
          "face": "grito", "dx": 6, "fx_b": [("arco", 10, -40, 40, 60, -60, 6)], "fx": [("estrela", 44, -84, 7)]}
    r3p = {"lean": -4, "sq": 1.08, "tool": (6, -56, -100), "feet": [(-12, 0, 0), (13, 0, 0)], "face": "forca", "dx": 6}
    r3 = {"lean": 22, "sq": 0.9, "dy": 3, "tool": (26, -34, 25), "feet": [(-14, 0, 15), (17, 0, 0)], "face": "grito",
          "dx": 9, "fx_b": [("arco", 8, -44, 44, -120, 20, 8)], "fx": [("estrela", 64, -16, 10)]}
    g1, g3 = dict(GUARDA, dx=4), dict(GUARDA, dx=9)
    keys = [(dict(P["parado"]), 3, "io"), (dict(P["parado"]), 1, "lin"),
            (r1p, 1, "in"), (r1, act + 1, "lin"), (dict(GUARDA, dx=3), 1, "out"),
            (r2p, 1, "in"), (r2, act + 1, "lin"), (g1, 1, "out"),
            (r3p, 2, "in"), (r3, act + 1, "lin"), (g3, rec + 1, "out"),
            (dict(P["parado"], dx=9), 6, "io"), (dict(P["parado"], dx=9), 4, "io"), (dict(P["parado"], dx=9), 1, "io")]
    frames = build(keys)
    for i in range(1, len(frames)):
        if frames[i].get("fx") and frames[i]["fx"][0][0] == "estrela" and not frames[i - 1].get("fx"):
            _, x, y, r = frames[i]["fx"][0]
            for j, amp in enumerate((2.5, -1.5)):
                if i + j < len(frames):
                    frames[i + j]["shake"] = amp
            if i + 1 < len(frames) and not frames[i + 1].get("fx"):
                frames[i + 1]["fx"] = [("estrela", x, y, r * 0.55)]
    for i in range(1, len(frames)):   # rastro curto nos golpes
        a, b = frames[i]["tool"], frames[i - 1]["tool"]
        if abs(a[2] - b[2]) > 30 or math.hypot(a[0] - b[0], a[1] - b[1]) > 12:
            frames[i]["ghosts"] = [(*b, 0.45)]
    return secondary(frames)


def ground_dodge():
    """Esquiva no chão = mergulho de barriga: 0,17 s deslizando (velocidade do controller.json) e levanta."""
    e = CTRL["esquiva"]
    n = max(3, round(e["duracao"] * FPS))
    frames = [dict(P["parado"]) for _ in range(4)]
    wx = 0.0
    for j in range(n):
        v = e["vel"] * (1 - (1 - e["vel_final"]) * j / n)
        wx += v / FPS
        p = dict(P["esquiva"]) if j else dict(P["esquiva"], lean=40, sq=1.16, dy=2, head=-20, tool=(34, -24, 8))
        p["wx"] = wx
        p["fx_b"] = [("linhas", -28, -42, 4, 22 + 8 * (n - j))]
        p["fx"] = [("gotas", -20, -6)] if j < 2 else []
        frames.append(p)
    rest = build([(dict(P["esquiva"]), 2, "out"), (LEVANTA, 4, "io"), (dict(P["parado"]), 1, "io")])
    for j, p in enumerate(rest):
        wx += e["vel"] * e["vel_final"] / FPS * max(0, 1 - j / 3)
        p["wx"] = wx
    frames += rest + [dict(P["parado"], wx=wx) for _ in range(6)]
    return secondary(frames)


def air_dodge():
    """Pulo e, subindo, esquiva no ar (mergulho reto para a frente); depois cai e pousa."""
    e = CTRL["esquiva"]
    t0 = 0.12
    ys, vs = jump_sim(t_freeze=t0, freeze_len=e["duracao"])
    frames = [dict(P["parado"]) for _ in range(4)]
    wx = 0.0
    f0, n = round(t0 * FPS), max(3, round(e["duracao"] * FPS))
    for i, (y, v) in enumerate(zip(ys[:-1], vs[:-1])):
        p = air_pose(v, i if i < f0 else i - f0 - n + 6) if i else dict(SOBE, sq=1.2, fx=[("poeira", 0, 0, 0.7)])
        if f0 + n <= i < f0 + n + 3:     # sai do mergulho girando de volta (não "pula" para a pose em pé)
            p = lerp_pose(MERGULHO_AR, p, (i - f0 - n + 1) / 4)
        if f0 <= i < f0 + n:
            j = i - f0
            wx += e["vel"] * (1 - (1 - e["vel_final"]) * j / n) / FPS
            p = dict(MERGULHO_AR, fx_b=[("linhas", -30, -44, 4, 30)])
        elif i >= f0 + n:
            wx += e["vel"] * e["vel_final"] * 0.4 / FPS
        p["air"], p["wx"] = y, wx
        frames.append(p)
    frames += landing(wx)
    return secondary(frames)


def knocked():
    """Apanha de frente: clarão + congela (hitstop) → arremessado girando sem controle → recupera no ar → pousa."""
    a = CTRL["arremesso"]
    stop = 2
    frames = [dict(GUARDA) for _ in range(4)]
    for j in range(stop):
        frames.append(dict(APANHA, flash=0.75 - 0.3 * j, fx=[("estrela", 34, -66, 12)]))
    vx, vy, g = -620.0, -1250.0, CTRL["gravity"]
    x = y = 0.0
    no_ctrl = a["sem_controle_base"] + 60 * a["sem_controle_por"]      # ex.: 60% de amassado
    t, spin = 0.0, 0.0
    while True:
        t += 1 / FPS
        for _ in range(10):
            vy = min(vy + g * 0.1 / FPS * (0.5 if abs(vy) < CTRL["half_grav_threshold"] else 1), CTRL["max_fall"])
            x += vx * 0.1 / FPS
            y += vy * 0.1 / FPS
            vx *= 0.995
        if y >= 0:
            break
        if t < no_ctrl + 0.12:
            spin -= 48 * (1 - t / (no_ctrl + 0.3))
            p = dict(RODA, spin=spin)
        else:   # recuperou o controle: desgira até ficar em pé e abre os braços
            spin *= 0.45
            p = dict(RECUPERA, spin=spin)
        p["air"], p["wx"] = y, x
        frames.append(p)
    frames += landing(x)
    return secondary(frames)


# ---------------------------------------------------------------- saída (câmera, quadros, vídeo)
VW, VH = 720, 560


def frame_svg(pose, col, cam, title="", sub=""):
    k, x0, gy = cam["k"], cam["x0"], cam["gy"] + cam.get("shift", 0.0)
    sc = cam.get("scroll", 0.0)
    sk = cam.get("shake", 0.0)
    b = [f'<rect width="{VW}" height="{VH}" fill="{pose.get("bg", "#a9e4ec")}"/>', f'<g transform="translate({sk * 0.6:.1f},{sk:.1f})">',
         f'<rect x="-20" y="{gy}" width="{VW + 40}" height="{max(0, VH - gy) + 20}" fill="#d9c7a6"/>']
    step = 64 * k
    off = (-sc * k) % step
    xx = off - step
    while xx < VW + step:
        b.append(f'<rect x="{xx:.1f}" y="{gy + 10}" width="{18 * k:.1f}" height="{4 * k:.1f}" rx="2" fill="#bfa982"/>')
        xx += step
    for op, ocol, owx, ofl in pose.get("outros", []):     # outros personagens (alvo do golpe), atrás
        if owx * k > VW + 200:
            continue
        ob = C.draw(op, ocol)
        otr = f'translate({x0 + owx * k:.1f},{gy}) scale({k * ofl * op.get("flip", 1.0):.3f},{k})'
        b.append(f'<g transform="{otr}">{ob}</g>')
        if op.get("flash"):
            b.append(f'<g transform="{otr}" filter="url(#branco)" opacity="{op["flash"]:.2f}">{ob}</g>')
    body = C.draw(pose, col)
    fl = pose.get("flip", 1.0)
    tr = f'translate({x0 + pose.get("wx", 0) * k:.1f},{gy}) scale({k * fl:.3f},{k})'
    b.append(f'<g transform="{tr}">{body}</g>')
    if pose.get("flash"):
        b.append(f'<g transform="{tr}" filter="url(#branco)" opacity="{pose["flash"]:.2f}">{body}</g>')
    b.append("</g>")
    ui = (f'<text x="24" y="44" font-family="Fredoka, Arial" font-weight="700" font-size="30" fill="#2a1a2e">{title}</text>'
          f'<text x="24" y="72" font-family="Fredoka, Arial" font-weight="500" font-size="18" fill="#2a4a58">{sub}</text>')
    defs = rough(seed=8, scale=0.6, freq=0.08) + ('<filter id="branco"><feFlood flood-color="#ffffff"/>'
                                                   '<feComposite in2="SourceAlpha" operator="in"/></filter>')
    return doc(VW, VH, f'<g filter="url(#rough)">{"".join(b)}</g>{ui}', defs)


def render(name, frames, col, cam, title, sub):
    d = os.path.join(C.OUT, "quadros", name)
    os.makedirs(d, exist_ok=True)
    for f in os.listdir(d):
        os.remove(os.path.join(d, f))
    scroll, shift, boxes = 0.0, 0.0, []
    for i, p in enumerate(frames):
        scroll += p.get("scroll", cam.get("speed", 0.0))
        k = cam["k"]
        top = cam["gy"] + (p.get("air", 0) - 105) * k          # topo do capacete na tela, sem câmera
        want = max(0.0, 100 - top)                              # não passa por cima do título
        shift += (want - shift) * (0.55 if want > shift else 0.3)
        c = dict(cam, scroll=scroll, shift=shift)
        cx = cam["x0"] + p.get("wx", 0) * k * 1 + 8 * k * p.get("flip", 1)
        c["shake"] = p.get("shake", 0.0)
        cy = cam["gy"] + shift + p.get("air", 0) * k
        boxes.append((cx - 80 * k, cy - 125 * k, cx + 80 * k, cy + 35 * k))
        queue(frame_svg(p, col, c, title, sub), f"{d}/{i:03d}.svg", f"{d}/{i:03d}.png", VW, VH, 1)
    render_all()
    return [f"{d}/{i:03d}.png" for i in range(len(frames))], boxes


def strip(paths, out, boxes, cols=10):
    """Tira de quadros numerados, recortada em volta do personagem (revisão de espaçamento e arcos)."""
    from PIL import Image, ImageDraw
    def cut(p, bx):
        im = Image.open(p).convert("RGB")
        pad = Image.new("RGB", (im.width + 800, im.height + 800), im.getpixel((2, 2)))
        pad.paste(im, (400, 400))
        return pad.crop(tuple(int(v) + 400 for v in bx)).resize((200, 200))
    ims = [cut(p, bx) for p, bx in zip(paths, boxes)]
    w, h = ims[0].size
    sheet = Image.new("RGB", (w * cols, h * math.ceil(len(ims) / cols)), "white")
    for i, im in enumerate(ims):
        ImageDraw.Draw(im).text((4, h - 14), str(i), fill="black")
        sheet.paste(im, ((i % cols) * w, (i // cols) * h))
    sheet.save(out)


def mp4(paths, out, fps=FPS):
    lst = out + "_lista.txt"
    with open(lst, "w") as f:
        for p in paths:
            f.write(f"file '{p}'\nduration {1 / fps:.5f}\n")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-vf",
                    f"fps={fps},format=yuv420p", out], check=True)
    os.remove(lst)


CLOSE = {"k": 2.3, "x0": 300, "gy": 470}
MID = {"k": 1.6, "x0": 170, "gy": 490}
WIDE = {"k": 1.3, "x0": 330, "gy": 500}

if __name__ == "__main__":
    col = C.PLAYER[0]
    pr, ph = CTRL["ataque_rapido"], CTRL["ataque_pesado"]
    clips = [
        ("parado", idle(), CLOSE, "1. PARADO", "respira, pisca, mexe a orelha (apoiado na marreta)", 1),
        ("corrida", run_cycle(), dict(CLOSE, speed=CTRL["max_run"] / FPS), "2. CORRIDA",
         "marreta no ombro, braço balança · 12 quadros por passo duplo", 4),
        ("virada", turn(), dict(CLOSE, x0=330), "3. VIRADA",
         f"derrapa {round(CTRL['max_run'] / CTRL['decel_ground'], 2)} s (frenagem do controle) e vira", 1),
        ("pulo", jumps(), WIDE, "4. PULO + PULO DUPLO",
         f"altura e tempo da física do jogo · duplo = {int(DUPLO * 100)}% com cambalhota", 1),
        ("rapido", quick_combo(), CLOSE, "5. GOLPE RÁPIDO x3",
         f"estocada · de baixo · por cima — preparo {pr['preparo']} s, ativo {pr['ativo']} s", 1),
        ("pesado", heavy(), CLOSE, "6. MARRETADA PESADA", f"impacto {ph['preparo']} s depois do botão · arco por cima", 1),
        ("esquiva", ground_dodge(), MID, "7. ESQUIVA NO CHÃO", f"mergulho de barriga · {CTRL['esquiva']['duracao']} s", 1),
        ("esquiva_ar", air_dodge(), dict(WIDE, x0=150), "8. ESQUIVA NO AR", "mergulho reto, 1 vez por pulo", 1),
        ("apanha", knocked(), dict(WIDE, x0=560), "9. APANHA + ARREMESSADO",
         "clarão, gira sem controle, recupera no ar e pousa", 1),
    ]
    os.makedirs(os.path.join(C.OUT, "tiras"), exist_ok=True)
    so = sys.argv[1].split(",") if len(sys.argv) > 1 else None
    seq = []
    for name, frames, cam, title, sub, reps in clips:
        if so and name not in so:
            continue
        paths, boxes = render(name, frames, col, cam, title, sub)
        strip(paths, os.path.join(C.OUT, "tiras", f"{name}.png"), boxes)
        seq += paths * reps + paths[-1:] * 10
        print(f"{name}: {len(frames)} quadros")
    if so:
        sys.exit(0)
    mp4(seq, os.path.join(C.OUT, "capivara_movimentos.mp4"))
    print("vídeo:", len(seq), "quadros =", round(len(seq) / FPS, 1), "s")
