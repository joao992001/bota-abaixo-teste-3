"""Capivara — personagem-piloto do método novo (docs/revisoes/estrategia_personagem_animacao.md, caminho D).

Boneco de curvas: esqueleto simples + "pele" redesenhada a cada pose (braços e pernas em curva que dobram como
mangueira, corpo que amassa e estica mantendo o volume, cabeça grande com rosto trocável). O mesmo código vai gerar
os quadros da animação. Unidades = px de jogo, pés na origem, virado para +x, y para baixo.

Uso: python3 art/src/personagens/capivara.py  → art/out/personagens/capivara_prancha.png
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from papel import ellipse_d, rough, shape  # noqa: E402
from svg import doc, queue, render_all, shade  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
SRC = os.path.join(ROOT, "art/src/personagens/svg")
OUT = os.path.join(ROOT, "art/out/personagens")

INK = "#2a1a2e"
PLAYER = ["#4f86d9", "#5cc45c", "#f06aa8", "#f2c84b"]   # mesmas cores de jogador do elenco atual
FUR, FUR_D, FUR_B = "#c08a5a", "#94613d", "#a87449"     # pelo (base, sombra, lado de trás)
BELLY = "#ddb184"
SNOUT = "#a36d45"
NOSE = "#4a2f22"
PAW, PAW_B = "#7a5038", "#5f3d2c"
STEEL, STEEL_D = "#9aa4ae", "#6b7783"
WOOD = "#c98a4b"
STRIPE = "#f3efc8"
_n = [0]


def S(d, fill, box, k=0.7, **kw):
    """Forma de papel e giz (k pequeno: desenhada em px de jogo e ampliada na prancha)."""
    _n[0] += 1
    return shape(f"cp{_n[0]}", d, fill, _n[0] * 7 + 3, box, k=k, **kw)


# ---------------------------------------------------------------- geometria
def rot(p, a):
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    return (p[0] * c - p[1] * s, p[0] * s + p[1] * c)


def add(a, b):
    return (a[0] + b[0], a[1] + b[1])


def bbox(pts, m=2):
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    return (min(xs) - m, min(ys) - m, max(xs) + m, max(ys) + m)


def smooth(pts, closed=True):
    """Curva suave passando por todos os pontos (Catmull-Rom → Bézier)."""
    n = len(pts)
    d = f"M{pts[0][0]:.2f},{pts[0][1]:.2f}"
    for i in range(n if closed else n - 1):
        p0 = pts[(i - 1) % n] if (closed or i > 0) else pts[i]
        p1, p2 = pts[i], pts[(i + 1) % n]
        p3 = pts[(i + 2) % n] if (closed or i + 2 < n) else p2
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d += f" C{c1[0]:.2f},{c1[1]:.2f} {c2[0]:.2f},{c2[1]:.2f} {p2[0]:.2f},{p2[1]:.2f}"
    return d + (" Z" if closed else "")


def ik(root, target, a, b, bend):
    """Junta do meio (cotovelo/joelho). bend(cand) -> pontuação; vence a maior."""
    dx, dy = target[0] - root[0], target[1] - root[1]
    d = max(min(math.hypot(dx, dy), a + b - 0.01), abs(a - b) + 0.01)
    th = math.atan2(dy, dx)
    al = math.acos(max(-1.0, min(1.0, (a * a + d * d - b * b) / (2 * a * d))))
    c1 = (root[0] + math.cos(th + al) * a, root[1] + math.sin(th + al) * a)
    c2 = (root[0] + math.cos(th - al) * a, root[1] + math.sin(th - al) * a)
    end = (root[0] + math.cos(th) * d, root[1] + math.sin(th) * d)
    return (c1 if bend(c1) >= bend(c2) else c2), end


def tube_pts(p0, p1, p2, w0, w1, n=16):
    """Contorno de um membro em curva: Bézier que passa pela junta p1, afinando de w0 para w1."""
    c = (2 * p1[0] - (p0[0] + p2[0]) / 2, 2 * p1[1] - (p0[1] + p2[1]) / 2)
    L, R = [], []
    tan = []
    for i in range(n + 1):
        t = i / n
        x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * c[0] + t * t * p2[0]
        y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * c[1] + t * t * p2[1]
        dx = 2 * (1 - t) * (c[0] - p0[0]) + 2 * t * (p2[0] - c[0])
        dy = 2 * (1 - t) * (c[1] - p0[1]) + 2 * t * (p2[1] - c[1])
        ln = math.hypot(dx, dy) or 1e-6
        tx, ty = dx / ln, dy / ln
        w = (w0 + (w1 - w0) * t) / 2
        L.append((x - ty * w, y + tx * w))
        R.append((x + ty * w, y - tx * w))
        tan.append((tx, ty))
    cap1, cap0 = [], []
    for j in range(1, 6):   # pontas arredondadas
        a = math.pi * j / 6
        tx, ty = tan[-1]
        w = w1 / 2
        cap1.append((p2[0] + (-ty * math.cos(a) + tx * math.sin(a)) * w, p2[1] + (tx * math.cos(a) + ty * math.sin(a)) * w))
        tx, ty = tan[0]
        w = w0 / 2
        cap0.append((p0[0] + (ty * math.cos(a) - tx * math.sin(a)) * w, p0[1] + (-tx * math.cos(a) - ty * math.sin(a)) * w))
    return L + cap1 + R[::-1] + cap0


def poly_d(pts):
    return "M" + " L".join(f"{x:.2f},{y:.2f}" for x, y in pts) + " Z"


def tube(p0, p1, p2, w0, w1, col):
    pts = tube_pts(p0, p1, p2, w0, w1)
    return S(poly_d(pts), col, bbox(pts), k=0.55)


# ---------------------------------------------------------------- partes
# Tronco (origem no quadril, -y para cima): barril de capivara, barriga na frente.
TORSO = [(-12, 1), (-16, -9), (-15, -21), (-8, -29), (3, -31), (11, -27), (15, -17), (15, -6), (8, 2), (-2, 3)]
VEST_TOP, VEST_BOT = -27.5, -6.5          # faixa do colete (na cor do jogador)
STRIPE_Y = (-15.5, -12.5)                  # faixa refletiva

# Cabeça (origem no centro da cabeça): bloco comprido de focinho alto.
HEAD = [(-21, -4), (-17, -15), (-6, -20), (8, -19), (19, -14), (27, -6), (29, 4), (25, 11), (12, 15), (-4, 16), (-16, 10)]
SNOUT_RGN = (17, -16, 31, 15)              # frente do focinho, um tom mais escuro
EYE = (2.5, -6.8)
EAR = (-12.5, -15.5)

RIG = {
    "hip_h": 22,
    "sh_f": (6, -23), "sh_b": (-3, -24),   # ombros (no tronco)
    "hp_f": (4, -3), "hp_b": (-6, -3),     # quadris (no tronco)
    "arm": (12.0, 11.0, 7.0, 5.4),         # braço, antebraço, largura no ombro, no punho
    "leg": (11.0, 10.5, 9.5, 7.5),
    "neck": (4, -30),                      # onde a cabeça encaixa (no tronco)
    "head_c": (8, -12),                    # centro da cabeça a partir do pescoço
    "hand_r": 4.0,
}


def torso_svg(col):
    out = S(smooth(TORSO), FUR, bbox(TORSO), dark=FUR_D)
    # barriga clara
    out += S(ellipse_d(9, -12, 6.5, 11), BELLY, (2, -24, 16, 0), k=0.5)
    # colete
    cid = f"tc{_n[0]}"
    out += (f'<clipPath id="{cid}"><path d="{smooth(TORSO)}"/></clipPath><g clip-path="url(#{cid})">'
            + S(f"M-20,{VEST_TOP} H20 V{VEST_BOT} H-20 Z", col, (-20, VEST_TOP, 20, VEST_BOT))
            + f'<rect x="-20" y="{STRIPE_Y[0]}" width="40" height="{STRIPE_Y[1] - STRIPE_Y[0]}" fill="{STRIPE}" opacity="0.92"/>'
            + f'<path d="M7,{VEST_TOP} L9,{VEST_BOT}" stroke="{shade(col, -0.35)}" stroke-width="1.1"/></g>')
    return out


def eye_svg(expr, look=(1.2, 0.3)):
    x, y = EYE
    rx, ry = 5.6, 6.6
    lid_k = {"normal": 0.26, "esforco": 0.6, "forca": 0.6, "esquiva": 0.78}.get(expr, 0.0)
    if expr == "piscar" or expr == "vitoria":
        if expr == "piscar":
            return f'<path d="M{x - 4.5},{y + 1} q4.5,2.2 9,0" stroke="{INK}" stroke-width="1.6" fill="none" stroke-linecap="round"/>'
        return f'<path d="M{x - 4.5},{y + 1.5} q4.5,-6 9,0" stroke="{INK}" stroke-width="1.8" fill="none" stroke-linecap="round"/>'
    if expr == "eliminado":
        return (f'<path d="M{x - 3.5},{y - 3.5} l7,7 M{x + 3.5},{y - 3.5} l-7,7" stroke="{INK}" stroke-width="1.8" '
                f'stroke-linecap="round"/>')
    if expr == "apanha":
        return f'<path d="M{x - 4},{y - 3} l7,3 l-7,3" stroke="{INK}" stroke-width="1.8" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
    big = expr in ("susto",)
    if big:
        rx, ry = 6.2, 7.4
    out = f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="#ffffff"/>'
    pr = 1.7 if big else 2.6
    px, py = x + look[0], y + look[1]
    out += f'<ellipse cx="{px:.2f}" cy="{py:.2f}" rx="{pr:.2f}" ry="{pr * 1.2:.2f}" fill="{INK}"/>'
    out += f'<circle cx="{px - pr * 0.35:.2f}" cy="{py - pr * 0.55:.2f}" r="{pr * 0.35:.2f}" fill="#ffffff"/>'
    if lid_k:
        ly = y - ry + 2 * ry * lid_k
        out += (f'<path d="M{x - rx - 1.2},{y - ry - 1.5} H{x + rx + 1.2} V{ly:.2f} H{x - rx - 1.2} Z" '
                f'fill="{FUR}"/><path d="M{x - rx - 0.6},{ly:.2f} H{x + rx + 0.6}" '
                f'stroke="{FUR_D}" stroke-width="1.1" fill="none" stroke-linecap="round"/>')
    if expr in ("esforco", "forca", "grito"):
        out += f'<path d="M{x - 5.5},{y - 9.5} L{x + 5.5},{y - 6.5}" stroke="{INK}" stroke-width="2" stroke-linecap="round"/>'
    return out


def mouth_svg(expr):
    # boca embaixo do focinho; dentões de roedor aparecem quando abre
    teeth = (f'<rect x="20.6" y="6.8" width="2.5" height="3.4" rx="0.5" fill="#fffaf0"/>'
             f'<rect x="23.4" y="6.8" width="2.5" height="3.4" rx="0.5" fill="#fffaf0"/>')
    if expr in ("grito", "vitoria"):
        return '<path d="M13.5,7 Q20.5,6 27,6.6 Q25.5,14.6 18.5,13.6 Z" fill="#6e2430"/>' + teeth
    if expr == "susto":
        return '<path d="M18.5,7 Q23,6.4 26.5,7 Q25.6,13 21.5,12.6 Z" fill="#6e2430"/>' + teeth
    if expr in ("esforco", "forca"):
        return ('<path d="M14.5,7.6 Q21,6.6 27,7 L26.6,10.6 Q21,11.4 15,10.4 Z" fill="#6e2430"/>'
                '<rect x="15.6" y="7.5" width="10.6" height="2.3" rx="0.6" fill="#fffaf0"/>')
    if expr == "eliminado":
        return f'<path d="M14,9 q2,-2 4,0 q2,2 4,0 q2,-2 4,0" stroke="{INK}" stroke-width="1.3" fill="none" stroke-linecap="round"/>'
    if expr == "apanha":
        return f'<path d="M14.5,9.5 Q20.5,6.8 26.5,9" stroke="{INK}" stroke-width="1.4" fill="none" stroke-linecap="round"/>' + teeth
    if expr == "esquiva":
        return f'<path d="M15.5,8.6 h9.5" stroke="{INK}" stroke-width="1.4" stroke-linecap="round"/>'
    return f'<path d="M14.5,7.6 Q20,11.6 26,7.4" stroke="{INK}" stroke-width="1.35" fill="none" stroke-linecap="round"/>'


def head_svg(col, expr, ear=0.0, helmet_dy=0.0, look=(1.2, 0.3)):
    out = ""
    # orelha (atrás do capacete)
    ex, ey = EAR
    out += (f'<g transform="translate({ex},{ey}) rotate({-25 + ear:.1f})">'
            + S(ellipse_d(0, -3, 4.2, 5.2), FUR_D, (-5, -9, 5, 3), k=0.45)
            + f'<ellipse cx="0.6" cy="-3" rx="2" ry="3" fill="{shade(FUR_D, -0.25)}"/></g>')
    out += S(smooth(HEAD), FUR, bbox(HEAD), dark=FUR_D)
    cid = f"hc{_n[0]}"
    x0, y0, x1, y1 = SNOUT_RGN
    out += (f'<clipPath id="{cid}"><path d="{smooth(HEAD)}"/></clipPath><g clip-path="url(#{cid})">'
            + S(ellipse_d(31, 0, 14, 20), SNOUT, (x0, y0, x1 + 6, y1), k=0.5) + "</g>")
    # bochecha
    out += f'<ellipse cx="7" cy="5.5" rx="5.5" ry="3.6" fill="#e58f7a" opacity="0.45"/>'
    # nariz
    out += (S(smooth([(22.5, -6.5), (27, -8), (29.5, -3), (28.5, 2.5), (24.5, 2), (22.3, -1.5)]), NOSE, (21, -9, 30, 3), k=0.4)
            + f'<path d="M25.2,-3.6 q1.6,-0.6 2.6,0.4" stroke="#7a5442" stroke-width="0.9" fill="none" stroke-linecap="round"/>')
    out += f'<g clip-path="url(#{cid})">{mouth_svg(expr)}</g>' + eye_svg(expr, look)
    # capacete de obra na cor do jogador
    hc, hcd = col, shade(col, -0.3)
    dome = [(-17, -13), (-15, -22), (-6, -28.5), (6, -28.5), (15, -22), (18, -13)]
    out += f'<g transform="translate(0,{helmet_dy:.2f}) rotate(-6 0 -14)">'
    out += S(smooth(dome + [(0, -12)]), hc, (-18, -30, 19, -11), dark=hcd)
    out += S(smooth([(-19, -14.5), (8, -15.5), (26, -13.8), (26.5, -11.5), (8, -11.8), (-19, -11.5)]), hcd, (-20, -17, 28, -10), k=0.45)
    out += f'<path d="M-1,-28 Q4,-21 3.5,-14" stroke="{shade(col, 0.3)}" stroke-width="2.6" fill="none" stroke-linecap="round"/>'
    out += "</g>"
    return out


def tool_svg():
    """Marreta deitada: origem na pegada da frente, +x para a cabeça."""
    out = S("M-17,-1.9 H33 V1.9 H-17 Z", WOOD, (-18, -3, 34, 3), k=0.4)
    out += S("M30,-11.5 H43 V11.5 H30 Z", STEEL, (29, -12, 44, 12), dark=STEEL_D)
    out += f'<rect x="29" y="-12" width="3.2" height="24" fill="{STEEL_D}"/>'
    out += f'<rect x="39.5" y="-12" width="3.5" height="24" fill="{shade(STEEL, 0.25)}" opacity="0.8"/>'
    return out


GRIPS = [(0, 0), (-9, 0)]     # pegada da frente e de trás (no cabo)


def paw(p, back=False):
    r = RIG["hand_r"]
    col = PAW_B if back else PAW
    return S(ellipse_d(p[0], p[1], r, r * 0.95), col, (p[0] - r - 1, p[1] - r - 1, p[0] + r + 1, p[1] + r + 1), k=0.4)


def foot(p, ang, back=False):
    col = PAW_B if back else PAW
    pts = [(-4.5, -5.5), (2, -6.2), (8.5, -4), (11, -0.5), (8, 0.6), (5.5, -0.6), (3, 0.6), (-4.5, 0.4)]
    pts = [add(rot(q, ang), p) for q in pts]
    return S(smooth(pts), col, bbox(pts), k=0.45)


# ---------------------------------------------------------------- montagem de uma pose
def draw(pose, col, expr=None):
    sq = pose.get("sq", 1.0)
    sx, sy = 1 / math.sqrt(sq), math.sqrt(sq) * 1.0
    sx, sy = 1 / sq ** 0.5, sq ** 0.5
    lean = pose.get("lean", 0)
    hip = (pose.get("dx", 0), -RIG["hip_h"] + pose.get("dy", 0))
    T = lambda p: add(rot((p[0] * sx, p[1] * sy), lean), hip)  # noqa: E731
    e = expr or pose.get("face", "normal")
    G, A = pose["tool"][:2], pose["tool"][2]
    grips = [add(G, rot(g, A)) for g in GRIPS]
    a, b, w0, w1 = RIG["arm"]
    la, lb, lw0, lw1 = RIG["leg"]
    parts = {}
    for side in ("b", "f"):
        hp = T(RIG["hp_" + side])
        fx, fy, fa = pose["feet"][0 if side == "b" else 1]
        ankle = add((fx, fy), rot((0, -3.5), fa))
        knee, end = ik(hp, ankle, la, lb, lambda q: q[0] * 1.0)
        col_leg = FUR_B if side == "b" else FUR
        parts["leg_" + side] = tube(hp, knee, end, lw0, lw1, col_leg) + foot(add(end, rot((0, 3.5), fa)), fa, side == "b")
    for side, gi in ((("b", 0), ("f", 1)) if pose.get("swap") else (("b", 1), ("f", 0))):
        sh = T(RIG["sh_" + side])
        target = grips[gi]
        if pose.get("free") == side:          # mão solta (balança na corrida)
            target = tuple(pose["hand_free"])
        el, end = ik(sh, target, a, b, lambda q: q[1] - q[0] * 0.3)
        col_arm = FUR_B if side == "b" else FUR
        parts["arm_" + side] = tube(sh, el, end, w0, w1, col_arm)
        parts["hand_" + side] = paw(end, side == "b")
        reach = math.hypot(target[0] - sh[0], target[1] - sh[1])
        if reach > a + b + 0.5:
            print(f"  aviso: mão {side} não alcança a pegada ({reach:.1f} > {a + b})")
    neck = T(RIG["neck"])
    hang = lean + pose.get("head", 0)
    hcx, hcy = add(neck, rot(RIG["head_c"], hang))
    head = (f'<g transform="translate({hcx:.2f},{hcy:.2f}) rotate({hang:.2f})">'
            + head_svg(col, e, pose.get("ear", 0), pose.get("helmet_dy", 0), pose.get("look", (1.2, 0.3))) + "</g>")
    torso = (f'<g transform="translate({hip[0]:.2f},{hip[1]:.2f}) rotate({lean:.2f}) scale({sx:.3f},{sy:.3f})">'
             + torso_svg(col) + "</g>")
    tool = f'<g transform="translate({G[0]:.2f},{G[1]:.2f}) rotate({A:.2f})">{tool_svg()}</g>'
    ghosts = "".join(
        f'<g transform="translate({gx:.2f},{gy:.2f}) rotate({ga:.2f})" opacity="{op:.2f}">'
        f'<rect x="-6" y="-1.8" width="38" height="3.6" fill="#ffffff"/><rect x="29" y="-12" width="15" height="24" rx="3" fill="#ffffff"/></g>'
        for gx, gy, ga, op in pose.get("ghosts", []))
    order = [ghosts, parts["arm_b"], parts["leg_b"], torso, parts["leg_f"], head]
    if pose.get("tool_back"):
        order = [tool, parts["hand_b"]] + order + [parts["arm_f"], parts["hand_f"]]
    else:
        order += [tool, parts["hand_b"], parts["arm_f"], parts["hand_f"]]
    body = "".join(order)
    if pose.get("spin"):
        cx, cy = pose.get("spin_c", (0, -35))
        body = f'<g transform="rotate({pose["spin"]} {cx} {cy})">{body}</g>'
    air = pose.get("air", 0)
    out = ""
    if air:
        out += f'<ellipse cx="2" cy="0" rx="{max(8, 20 + air * 0.2):.1f}" ry="3" fill="{INK}" opacity="0.16"/>'
    out += fx_draw(pose.get("fx_b", []), air)
    out += f'<g transform="translate(0,{air})">{body}</g>'
    out += fx_draw(pose.get("fx", []), air)
    return out


def fx_draw(items, air=0):
    out = []
    for it in items:
        k = it[0]
        if k == "arco":
            _, cx, cy, r, a0, a1, w = it
            p0 = (cx + r * math.cos(math.radians(a0)), cy + air + r * math.sin(math.radians(a0)))
            p1 = (cx + r * math.cos(math.radians(a1)), cy + air + r * math.sin(math.radians(a1)))
            large = 1 if abs(a1 - a0) > 180 else 0
            sweep = 1 if a1 > a0 else 0
            for sw, op in ((w, 0.55), (w * 0.4, 0.95)):
                out.append(f'<path d="M{p0[0]:.1f},{p0[1]:.1f} A{r},{r} 0 {large} {sweep} {p1[0]:.1f},{p1[1]:.1f}" '
                           f'stroke="#ffffff" stroke-opacity="{op}" stroke-width="{sw}" fill="none" stroke-linecap="round"/>')
        elif k == "linhas":
            _, x, y, n, ln = it
            for i in range(n):
                out.append(f'<path d="M{x + (i % 2) * 5},{y + air + i * 6} h{-ln}" stroke="#ffffff" stroke-width="2" '
                           f'stroke-opacity="0.85" stroke-linecap="round"/>')
        elif k == "poeira":
            _, x, y, s = it
            for (ox, oy, r) in ((-9, -3, 4.5), (0, -5, 6), (9, -3, 4.5), (-16, -1, 3), (17, -1, 3)):
                out.append(f'<circle cx="{x + ox * s:.1f}" cy="{y + oy * s:.1f}" r="{r * s:.1f}" fill="#ece3d2" opacity="0.92"/>')
        elif k == "estrela":
            _, x, y, r = it
            pts = []
            for i in range(16):
                rr = r if i % 2 == 0 else r * 0.45
                a = math.radians(i * 22.5 - 90)
                pts.append((x + math.cos(a) * rr, y + math.sin(a) * rr))
            out.append(f'<path d="{poly_d(pts)}" fill="#ffe27a"/><circle cx="{x}" cy="{y}" r="{r * 0.3}" fill="#ffffff"/>')
        elif k == "pedras":
            _, x, y = it
            for (ox, oy, r) in ((-10, -12, 3), (6, -16, 2.5), (14, -8, 2), (-4, -20, 2)):
                out.append(f'<rect x="{x + ox}" y="{y + oy}" width="{r * 2}" height="{r * 1.6}" rx="0.8" fill="#a1988a" '
                           f'transform="rotate(20 {x + ox} {y + oy})"/>')
        elif k == "gotas":   # respingos do mergulho (esquiva)
            _, x, y = it
            for (ox, oy, r) in ((-6, -6, 2.2), (-12, -11, 1.6), (-3, -13, 1.4), (-15, -4, 1.8)):
                out.append(f'<circle cx="{x + ox}" cy="{y + oy}" r="{r}" fill="#ffffff" opacity="0.85"/>')
    return "".join(out)


# ---------------------------------------------------------------- poses da prancha
POSES = {
    "parado": {"lean": 4, "tool": (14, -35, 55), "feet": [(-7, 0, 0), (7, 0, 0)], "face": "normal"},
    "corre_contato": {"lean": 14, "dy": 1, "tool": (14, -38, -145), "swap": True, "tool_back": True, "ear": -18,
                      "feet": [(-15, -1, 28), (17, 0, -14)], "head": -6},
    "corre_passagem": {"lean": 12, "dy": -3, "tool": (14, -41, -145), "swap": True, "tool_back": True, "ear": -10,
                       "feet": [(-8, -13, 55), (2, 0, 0)], "head": -6},
    "pulo": {"air": -30, "sq": 1.12, "lean": 6, "tool": (6, -50, -118), "tool_back": True, "feet": [(-6, -1, 40), (4, 0, 25)],
             "face": "esforco", "ear": -22},
    "queda": {"air": -40, "sq": 0.96, "lean": -2, "tool": (17, -33, 82), "helmet_dy": -5, "head": -8,
              "feet": [(-11, -5, -25), (11, -7, 25)], "face": "susto", "ear": 32},
    "pouso": {"sq": 0.78, "dy": 7, "lean": 8, "tool": (16, -24, 35), "feet": [(-12, 0, 0), (13, 0, 0)],
              "face": "esforco", "helmet_dy": -3, "ear": 20, "fx": [("poeira", -12, 0, 0.8), ("poeira", 14, 0, 0.8)]},
    "rapido": {"lean": 16, "tool": (24, -38, 5), "feet": [(-12, 0, 10), (14, 0, 0)], "face": "esforco",
               "fx_b": [("arco", 6, -44, 42, -60, 8, 7)]},
    "pesado_prep": {"lean": -10, "sq": 1.06, "tool": (-12, -46, 200), "tool_back": True,
                    "feet": [(-13, 0, 0), (12, 0, 0)], "face": "forca", "ear": -12},
    "pesado_golpe": {"lean": 26, "sq": 0.85, "dy": 6, "tool": (26, -28, 45), "feet": [(-14, 0, 15), (15, 0, 0)],
                     "face": "grito", "ear": 18, "helmet_dy": -2,
                     "fx_b": [("arco", 4, -46, 50, -150, 35, 9)],
                     "fx": [("estrela", 54, -3, 14), ("pedras", 56, 0), ("poeira", 54, 0, 1.0)]},
    "esquiva": {"lean": 62, "dy": 8, "sq": 1.1, "head": -40, "tool": (44, -14, 15),
                "feet": [(-24, -8, 70), (-18, -3, 60)], "face": "esquiva", "ear": -35,
                "fx_b": [("linhas", -28, -42, 4, 22)], "fx": [("gotas", -20, -6)]},
}
POSE_NAMES = [("parado", "parado"), ("corre_contato", "corre (contato)"), ("corre_passagem", "corre (passagem)"),
              ("pulo", "pulo"), ("queda", "queda"), ("pouso", "pouso"), ("rapido", "golpe rápido"),
              ("pesado_prep", "pesado: preparo"), ("pesado_golpe", "pesado: impacto"), ("esquiva", "esquiva: mergulho")]


def label(x, y, t, size=26, col=INK, anchor="middle", weight=700):
    return (f'<text x="{x}" y="{y}" font-family="Fredoka, Arial" font-weight="{weight}" font-size="{size}" '
            f'fill="{col}" text-anchor="{anchor}">{t}</text>')


def card(x, y, w, h):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="22" fill="#ffffff" opacity="0.38"/>'


def text_block(x, y, lines, size=21, col=INK, lh=1.45, weight=500):
    out = []
    for i, t in enumerate(lines):
        out.append(label(x, y + i * size * lh, t, size, col, "start", weight))
    return "".join(out)


def crate(x, y, s=64):
    d = f"M{x},{y - s} h{s} v{s} h{-s} Z"
    out = S(d, "#d9a066", (x, y - s, x + s, y), k=0.9, dark="#a8733f")
    out += (f'<path d="M{x + 6},{y - s + 6} L{x + s - 6},{y - 6} M{x + s - 6},{y - s + 6} L{x + 6},{y - 6}" '
            f'stroke="#a8733f" stroke-width="6" stroke-linecap="round"/>')
    return out


def prancha():
    W, H = 1920, 2010
    b = [f'<rect width="{W}" height="{H}" fill="#a9e4ec"/>',
         label(W / 2, 62, "CAPIVARA — personagem-piloto (um só, até ficar perfeito)", 44),
         label(W / 2, 100, "Boneco de curvas em papel e giz, desenhado quadro a quadro por código (caminho D). "
               "Para aprovar ANTES de ir para o jogo.", 22, "#2a4a58", weight=500)]
    # A. herói + medidas
    b.append(card(30, 130, 700, 620))
    b.append(label(380, 172, "PARADO (apoiado na marreta)", 26, "#2a4a58"))
    gx, gy, k = 300, 700, 5.0
    b.append(f'<path d="M60,{gy} H700" stroke="#7fb8c4" stroke-width="6" stroke-linecap="round"/>')
    b.append(f'<g transform="translate({gx},{gy}) scale({k})">{draw(POSES["parado"], PLAYER[0])}</g>')
    top, chin = gy - 92 * k, gy - 47 * k
    b.append(f'<path d="M640,{gy} V{top}" stroke="{INK}" stroke-width="3"/><path d="M628,{gy} h24 M628,{top} h24" stroke="{INK}" stroke-width="3"/>')
    b.append(label(660, (gy + top) / 2 + 60, "≈ 92 px", 22, INK, "start"))
    b.append(label(660, (gy + top) / 2 + 88, "no jogo", 18, INK, "start", 500))
    b.append(f'<path d="M66,{top} H104 M66,{chin} H104 M85,{top} V{chin}" stroke="#c0392b" stroke-width="3"/>')
    b.append(label(112, (top + chin) / 2 - 10, "cabeça", 20, "#c0392b", "start"))
    b.append(label(112, (top + chin) / 2 + 16, "≈ metade", 20, "#c0392b", "start"))
    # B. rostos
    b.append(card(750, 130, 1140, 620))
    b.append(label(1320, 172, "ROSTOS (trocam com a ação)", 26, "#2a4a58"))
    exprs = [("normal", "normal"), ("piscar", "piscar"), ("esforco", "esforço"), ("susto", "susto"),
             ("vitoria", "vitória"), ("apanha", "apanhou"), ("eliminado", "eliminado")]
    for i, (e, nm) in enumerate(exprs):
        x, y = 870 + (i % 4) * 270, 330 + (i // 4) * 270
        b.append(f'<g transform="translate({x},{y}) scale(3.4)">{head_svg(PLAYER[0], e)}</g>')
        b.append(label(x + 25, y + 95, nm, 24))
    # C. poses
    b.append(card(30, 770, 1860, 700))
    b.append(label(W / 2, 812, "POSES-CHAVE (base das animações)", 26, "#2a4a58"))
    for i, (key, nm) in enumerate(POSE_NAMES):
        cx, gy = 150 + (i % 5) * 380, 1120 + (i // 5) * 290
        b.append(f'<path d="M{cx - 120},{gy} H{cx + 170}" stroke="#7fb8c4" stroke-width="5" stroke-linecap="round"/>')
        b.append(f'<g transform="translate({cx},{gy}) scale(2.25)">{draw(POSES[key], PLAYER[0])}</g>')
        b.append(label(cx + 25, gy + 36, nm, 23))
    # D. cores e tamanho de jogo
    b.append(card(30, 1490, 860, 300))
    b.append(label(460, 1532, "4 JOGADORES (capacete + colete na cor)", 26, "#2a4a58"))
    for i in range(4):
        cx = 140 + i * 200
        b.append(f'<path d="M{cx - 80},1760 H{cx + 100}" stroke="#7fb8c4" stroke-width="5" stroke-linecap="round"/>')
        b.append(f'<g transform="translate({cx},1760) scale(2.05)">{draw(POSES["parado"], PLAYER[i])}</g>')
    b.append(card(910, 1490, 980, 300))
    b.append(label(1400, 1532, "TAMANHO DE JOGO (1x): caixote 64 px · tracejado = hitbox 48×72", 24, "#2a4a58"))
    b.append(f'<rect x="940" y="1700" width="920" height="60" fill="#d9c7a6"/>')
    b.append(crate(990, 1700))
    for i in range(4):
        cx = 1150 + i * 110
        b.append(f'<g transform="translate({cx},1700)">{draw(POSES["parado"], PLAYER[i])}</g>')
    b.append(f'<rect x="{1150 - 24}" y="{1700 - 72}" width="48" height="72" fill="none" stroke="{INK}" stroke-width="2" stroke-dasharray="5 4"/>')
    b.append(f'<g transform="translate(1700,1700)">{draw(POSES["corre_contato"], PLAYER[1])}</g>')
    b.append(f'<g transform="translate(1760,1700)">{draw(POSES["pesado_golpe"], PLAYER[2])}</g>')
    # E. notas
    b.append(card(30, 1810, 1860, 180))
    b.append(label(60, 1852, "PROPOSTA", 24, "#1d6b52", "start"))
    b.append(text_block(60, 1886, [
        "• Cabeça ≈ metade da altura, olhos grandes, corpo de barril; braços e pernas curtos que DOBRAM em curva.",
        "• Pelo natural; capacete + colete na cor do jogador. Parado = apoiado na marreta (jeitão de capivara).",
        "• Corre com a marreta no ombro numa mão e o outro braço balançando; para bater, sempre as duas mãos.",
        "• Esquiva = mergulho de barriga (capivara nada). Capacete e orelhas balançam atrasados."], 19))
    b.append(label(1180, 1852, "DECIDIR (você)", 24, "#a33a2a", "start"))
    b.append(text_block(1180, 1886, [
        "1. Aprova a capivara como o 1º personagem?",
        "2. Capacete + colete na cor do jogador: ok?",
        "3. Correr com a marreta numa mão só: pode?",
        "4. Nome: \"Capivara\" ou outro?"], 19))
    return doc(W, H, f'<g filter="url(#rough)">{"".join(b)}</g>', rough(seed=8, scale=0.7, freq=0.08))


if __name__ == "__main__":
    queue(prancha(), f"{SRC}/prancha.svg", f"{OUT}/capivara_prancha.png", 1920, 2010, 1)
    print("capivara:", render_all())
