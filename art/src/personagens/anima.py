"""Animação quadro a quadro do boneco de curvas (método D, docs/revisoes/estrategia_personagem_animacao.md).

Um CLIPE é uma lista de chaves (pose, quadros até a próxima, curva). Cada quadro é uma pose nova, desenhada do zero
(papel e giz), e o movimento secundário (capacete, orelhas) é calculado depois, com atraso, a partir do movimento do
corpo. Saída: quadros PNG, GIF/MP4 para o usuário aprovar e tira de quadros para revisar arcos e espaçamento.

Uso: python3 art/src/personagens/anima.py  → art/out/personagens/capivara_previa.gif (+ .mp4 e tiras)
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
        ({"lean": 19, "dy": 1, "sq": 0.98, "head": -8, "feet": [(-13, -2, 32), (15, 0, -16)], "hand_free": (-9, -33)}, 2),  # contato
        ({"lean": 20, "dy": 4, "sq": 0.88, "head": -4, "feet": [(-10, -10, 55), (6, 0, 0)], "hand_free": (-4, -31)}, 1),    # desce
        ({"lean": 18, "dy": -1, "sq": 1.0, "head": -8, "feet": [(3, -12, 15), (-4, 0, 10)], "hand_free": (8, -34)}, 2),     # passagem
        ({"lean": 17, "dy": -6, "sq": 1.08, "head": -10, "feet": [(13, -6, -10), (-12, -4, 42)], "hand_free": (16, -40)}, 1),  # alto
    ]
    far = []
    for k, n in near:   # meia-volta: pernas trocadas, braço da frente no sentido oposto
        hf = {(-9, -33): (17, -40), (-4, -31): (13, -37), (8, -34): (4, -32), (16, -40): (-7, -34)}[k["hand_free"]]
        far.append((dict(k, feet=[k["feet"][1], k["feet"][0]], hand_free=hf), n))
    keys = []
    for k, n in near + far:
        p = dict(k, tool=(9, -44 + k["dy"] * 0.7, -150 + k["dy"] * 1.2), tool_back=True, free="f", ear=-16)
        keys.append((p, n, "io"))
    return secondary(build(keys, loop=True), loop=True)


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


# ---------------------------------------------------------------- saída
W, H, SC = 240, 190, 2.0


def frame_svg(pose, col, scroll=None):
    b = [f'<rect width="{W}" height="{H}" fill="#a9e4ec"/>',
         f'<rect y="{H - 34}" width="{W}" height="34" fill="#d9c7a6"/>']
    if scroll is not None:   # marcas no chão andando para trás = velocidade
        for x in range(-40, W + 40, 40):
            xx = (x - scroll) % (W + 40) - 20
            b.append(f'<rect x="{xx:.1f}" y="{H - 30}" width="14" height="4" rx="2" fill="#bfa982"/>')
    b.append(f'<g transform="translate({W / 2 - 14},{H - 34})">{C.draw(pose, col)}</g>')
    return doc(W, H, f'<g filter="url(#rough)">{"".join(b)}</g>', rough(seed=8, scale=0.6, freq=0.08))


def render(name, frames, col, scroll_speed=0.0):
    d = os.path.join(C.OUT, "quadros", name)
    os.makedirs(d, exist_ok=True)
    for f in os.listdir(d):
        os.remove(os.path.join(d, f))
    for i, p in enumerate(frames):
        sc = (i * scroll_speed) if scroll_speed else None
        queue(frame_svg(p, col, sc), f"{d}/{i:03d}.svg", f"{d}/{i:03d}.png", W, H, SC)
    render_all()
    return [f"{d}/{i:03d}.png" for i in range(len(frames))]


def strip(paths, out, cols=8, crop=(92, 60, 412, 330)):
    """Tira de quadros numerados (revisão de espaçamento e arcos)."""
    from PIL import Image, ImageDraw
    ims = [Image.open(p).convert("RGB").crop(crop) for p in paths]
    w, h = ims[0].size
    sheet = Image.new("RGB", (w * cols, h * math.ceil(len(ims) / cols)), "white")
    for i, im in enumerate(ims):
        ImageDraw.Draw(im).text((6, 6), str(i), fill="black")
        sheet.paste(im, ((i % cols) * w, (i // cols) * h))
    sheet.save(out)


def gif_mp4(paths, out_base, fps=FPS):
    from PIL import Image
    ims = [Image.open(p).convert("RGB") for p in paths]
    ims[0].save(out_base + ".gif", save_all=True, append_images=ims[1:], duration=round(1000 / fps), loop=0)
    lst = out_base + "_lista.txt"
    with open(lst, "w") as f:
        for p in paths:
            f.write(f"file '{p}'\nduration {1 / fps:.5f}\n")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-vf",
                    f"fps={fps},scale=720:-2:flags=lanczos,format=yuv420p", out_base + ".mp4"], check=True)
    os.remove(lst)


if __name__ == "__main__":
    col = C.PLAYER[0]
    run = run_cycle()
    hv = heavy()
    rp = render("corrida", run, col, scroll_speed=12)
    hp = render("pesado", hv, col)
    strip(rp, os.path.join(C.OUT, "tira_corrida.png"), cols=6)
    strip(hp, os.path.join(C.OUT, "tira_pesado.png"))
    seq = rp * 5 + hp + hp[-1:] * 6
    gif_mp4(seq, os.path.join(C.OUT, "capivara_previa"))
    print("quadros:", len(run), "corrida +", len(hv), "pesado")
