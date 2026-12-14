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
FUR, FUR_D, FUR_B = "#c08a5a", "#94613d", "#a87449"     # pelo (base, giz escuro, lado de trás)
FUR_S, FUR_BS = "#a4724a", "#8d603c"                    # sombra chapada de um lado (frente / trás)
BELLY = "#dcb487"
SNOUT = "#a87048"
NOSE = "#3f2a20"
PAW, PAW_B = "#6e4934", "#573826"
STEEL, STEEL_D, STEEL_L = "#9ba6b1", "#66727e", "#c9d1d8"
WOOD, WOOD_D = "#c98a4b", "#9c6532"
TAPE = "#3b3540"
CAST = "#4a2a18"                                        # sombra que uma peça joga na outra (recorte de papel)
LIGHT = (2.2, -1.9)                                     # a luz vem da frente-de-cima: sombra atrás-embaixo
STRIPE = "#f3efc8"
_n = [0]
ESTILO = {}       # design em teste (visual.py troca partes: olho, chapéu, colete, mão, pé, perna, marreta); vazio = a aprovada


def S(d, fill, box, k=0.7, **kw):
    """Forma de papel e giz (k pequeno: desenhada em px de jogo e ampliada na prancha)."""
    _n[0] += 1
    return shape(f"cp{_n[0]}", d, fill, _n[0] * 7 + 3, box, k=k, **kw)


def vol(pts, fill, shadow, k=0.7, off=LIGHT, dark=None, closed_d=None):
    """Forma com volume de papel: a forma inteira no tom de sombra e, recortada nela, a mesma forma no tom claro
    deslocada para a luz. Sobra uma lua de sombra atrás-embaixo."""
    d = closed_d(pts) if closed_d else smooth(pts)
    sh = [(x + off[0], y + off[1]) for x, y in pts]
    d2 = closed_d(sh) if closed_d else smooth(sh)
    _n[0] += 1
    cid = f"vc{_n[0]}"
    bx = bbox(pts + sh)
    return (S(d, shadow, bx, k=k, dark=dark) + f'<clipPath id="{cid}"><path d="{d}"/></clipPath>'
            f'<g clip-path="url(#{cid})">' + S(d2, fill, bx, k=k, dark=dark) + "</g>")


def cast(pts, clip_pts, off=(-1.4, 2.0), op=0.28, closed_d=None):
    """Sombra que a peça da frente joga na de trás (só dentro da de trás)."""
    _n[0] += 1
    cid = f"cs{_n[0]}"
    d = (closed_d or smooth)([(x + off[0], y + off[1]) for x, y in pts])
    return (f'<clipPath id="{cid}"><path d="{smooth(clip_pts)}"/></clipPath>'
            f'<path d="{d}" fill="{CAST}" opacity="{op}" clip-path="url(#{cid})"/>')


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


def tube(p0, p1, p2, w0, w1, col, shadow=None):
    pts = tube_pts(p0, p1, p2, w0, w1)
    if shadow:
        return vol(pts, col, shadow, k=0.55, off=(1.1, -1.0), closed_d=poly_d)
    return S(poly_d(pts), col, bbox(pts), k=0.55)


# ---------------------------------------------------------------- partes
# Tronco (origem no quadril, -y para cima): barril de capivara, barriga na frente.
TORSO = [(-12, 1), (-16, -9), (-15, -21), (-8, -29), (3, -31), (11, -27), (15, -17), (15, -6), (8, 2), (-2, 3)]
VEST_TOP, VEST_BOT = -27.5, -6.5          # faixa do colete (na cor do jogador)
STRIPE_Y = (-15.5, -12.5)                  # faixa refletiva

# Cabeça (origem no centro da cabeça): bloco comprido de focinho alto.
SNOUT_DX = 3.0                             # focinho comprido (capivara): nariz e boca andam junto
HEAD = [(-20, -6), (-17, -15), (-8, -19.5), (6, -19.8), (20, -18.8), (29.5, -15.8), (33.8, -9.5), (35, -1), (34.2, 7.5),
        (30.5, 13.2), (20, 15.8), (6, 16), (-6, 16), (-15, 12)]
SNOUT_RGN = (23, -16, 35, 15)              # frente do focinho, um tom mais escuro
EYE = (3.2, -6.6)
EAR = (-16.5, -10.5)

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


VEST = [(-20, -26.5), (-6, -29.5), (6.5, -28.8), (8.6, -22), (8.4, -16), (9.8, -8.6), (2, -6.2), (-8, -6.4), (-20, -8.5)]


def curva_fn(ang):
    """Dobra do tronco na cintura: o peito gira sobre o quadril (ang > 0 = curva para a frente, < 0 = arqueia para
    trás). Pontos no tronco (origem no quadril); do quadril até ~7 px não muda, do peito para cima gira inteiro."""
    if not ang:
        return None
    piv = (0.0, -9.0)

    def B(p):
        w = min(1.0, max(0.0, (-p[1] - 7) / 18))
        w = w * w * (3 - 2 * w)
        if w <= 0:
            return p
        return add(rot((p[0] - piv[0], p[1] - piv[1]), ang * w), piv)
    return B


def _qpts(p0, c, p1, n=8):
    return [((1 - u) ** 2 * p0[0] + 2 * (1 - u) * u * c[0] + u * u * p1[0],
             (1 - u) ** 2 * p0[1] + 2 * (1 - u) * u * c[1] + u * u * p1[1]) for u in (i / n for i in range(n + 1))]


def _linha(pts, fechada=False):
    return "M" + " L".join(f"{x:.2f},{y:.2f}" for x, y in pts) + ("Z" if fechada else "")


def torso_svg(col, B=None):
    _n[0] += 1
    cid = f"tc{_n[0]}"
    m = (lambda pts: [B(q) for q in pts]) if B else (lambda pts: pts)
    torso = m(TORSO)
    out = vol(torso, FUR, FUR_S, dark=FUR_D, off=(2.6, -2.2))
    out += f'<clipPath id="{cid}"><path d="{smooth(torso)}"/></clipPath><g clip-path="url(#{cid})">'
    # barriga clara só na frente
    if B:
        bel = m([(15.5 + 7.5 * math.cos(a), -12 + 15 * math.sin(a)) for a in (i * math.pi / 10 for i in range(20))])
        out += S(smooth(bel), BELLY, (7, -28, 24, 4), k=0.5)
    else:
        out += S(ellipse_d(15.5, -12, 7.5, 15), BELLY, (7, -28, 24, 4), k=0.5)
    if "colete" in ESTILO:
        return out + ESTILO["colete"](col, m, B) + "</g>"
    # colete: costas + lado, aberto na frente (mostra a barriga), barra curva, faixa refletiva acompanhando o corpo
    vest = m(VEST)
    out += vol(vest, col, shade(col, -0.2), off=(2.4, -2.0))
    _n[0] += 1
    vc = f"vv{_n[0]}"
    if B:
        faixa = _linha(m(_qpts((-22, -16.4), (-6, -14.8), (12, -15.6)) + _qpts((12, -12.4), (-6, -11.4), (-22, -13))), True)
        barra = _linha(m(_qpts((-22, -9.6), (-3, -6.2), (12, -9.4))))
        debrum = _linha(m(_qpts((6.7, -28.4), (8.9, -24), (8.4, -16)) + [(9.6, -8.8)]))
    else:
        faixa = "M-22,-16.4 Q-6,-14.8 12,-15.6 L12,-12.4 Q-6,-11.4 -22,-13 Z"
        barra = "M-22,-9.6 Q-3,-6.2 12,-9.4"
        debrum = "M6.7,-28.4 Q8.9,-24 8.4,-16 L9.6,-8.8"
    out += (f'<clipPath id="{vc}"><path d="{smooth(vest)}"/></clipPath><g clip-path="url(#{vc})">'
            f'<path d="{faixa}" fill="{STRIPE}" opacity="0.95"/>'
            f'<path d="{barra}" stroke="{shade(col, -0.4)}" stroke-width="1.5" fill="none"/></g>')
    # debrum da frente (borda do colete)
    out += (f'<path d="{debrum}" stroke="{shade(col, -0.42)}" stroke-width="1.4" '
            f'fill="none" stroke-linecap="round"/></g>')
    return out


def eye_svg(expr, look=(1.2, 0.3)):
    x, y = EYE
    rx, ry = 5.6, 6.6
    lid_k = {"esforco": 0.6, "forca": 0.6, "esquiva": 0.78, "brilho": 0.5, "preso": 0.6, "negado": 0.52}.get(expr, 0.0)
    if expr == "satisfeito":
        expr = "vitoria"
    if expr == "segura":      # aperta os olhos com força (carregando a pancada)
        return (f'<path d="M{x - 5},{y + 1} Q{x},{y - 3.4} {x + 5},{y + 1}" stroke="{INK}" stroke-width="2.1" fill="none" '
                f'stroke-linecap="round"/><path d="M{x - 6.4},{y - 2.2} l-2.4,-1.6 M{x - 6.8},{y + 1.2} l-2.8,0.3 '
                f'M{x + 6.2},{y - 2.4} l2,-1.8" stroke="{INK}" stroke-width="1.1" stroke-linecap="round"/>')
    if expr == "tonto":
        return (f'<path d="M{x},{y} m-0.6,0 a0.8,0.8 0 1 1 1.6,0 a2,2 0 1 1 -3.4,0 a3.4,3.4 0 1 1 6.4,0 a4.4,4.4 0 1 1 -8.6,0" '
                f'stroke="{INK}" stroke-width="1.3" fill="none" stroke-linecap="round"/>')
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
    pr = 1.7 if big else (2.1 if expr == "brilho" else 2.6)
    px, py = x + look[0], y + look[1]
    out += f'<ellipse cx="{px:.2f}" cy="{py:.2f}" rx="{pr:.2f}" ry="{pr * 1.2:.2f}" fill="{INK}"/>'
    if expr == "brilho":      # brilho de estrela no olho ("agora vai!")
        out += fx_draw([("brilho", px + 0.6, py - 0.6, 3.6)])
    else:
        out += f'<circle cx="{px - pr * 0.35:.2f}" cy="{py - pr * 0.55:.2f}" r="{pr * 0.35:.2f}" fill="#ffffff"/>'
    if lid_k:
        ly = y - ry + 2 * ry * lid_k
        # pálpebra: borda CURVA (acompanha o olho) — reta lia como sobrancelha brava
        if expr in ("esforco", "forca", "brilho", "preso"):
            # determinação: pálpebra inclinada, mais baixa do lado do focinho, com risco grosso
            a0, a1 = ly - 3.4, ly + 1.2
            out += (f'<path d="M{x - rx - 1.2},{y - ry - 1.5} H{x + rx + 1.2} V{a1:.2f} L{x - rx - 1.2},{a0:.2f} Z" fill="{FUR}"/>'
                    f'<path d="M{x - rx - 0.8},{a0 - 0.4:.2f} L{x + rx + 0.8},{a1 + 0.2:.2f}" stroke="{INK}" '
                    f'stroke-width="1.7" stroke-linecap="round"/>')
        else:
            out += (f'<path d="M{x - rx - 1.2},{y - ry - 1.5} H{x + rx + 1.2} V{ly - 0.8:.2f} '
                    f'Q{x:.2f},{ly + 0.64:.2f} {x - rx - 1.2},{ly - 0.8:.2f} Z" fill="{FUR}"/>'
                    f'<path d="M{x - rx + 0.2},{ly - 0.2:.2f} Q{x:.2f},{ly + 1.24:.2f} {x + rx - 0.2},{ly - 0.2:.2f}" '
                    f'stroke="{FUR_D}" stroke-width="0.9" fill="none" stroke-linecap="round"/>')
    if expr == "grito":
        out += f'<path d="M{x - 5.5},{y - 9.5} L{x + 5.5},{y - 6.5}" stroke="{INK}" stroke-width="2" stroke-linecap="round"/>'
    return out


def mouth_svg(expr):
    # filtro (lábio partido) saindo do nariz; boca pequena na frente de baixo; dentões de roedor
    phil = f'<path d="M30.4,-4 Q30.8,-1.2 29.8,1.6" stroke="{INK}" stroke-width="1.15" fill="none" stroke-linecap="round"/>'
    teeth = (f'<path d="M26.4,2.4 h2.3 v2.9 q-1.15,0.6 -2.3,0 Z" fill="#fffaf0"/>'
             f'<path d="M28.9,2.4 h2.3 v2.9 q-1.15,0.6 -2.3,0 Z" fill="#fffaf0"/>')
    if expr in ("grito", "vitoria"):
        return phil + '<path d="M17.5,2.6 Q25,1.6 32,2.2 Q30.5,12.4 23,11.6 Z" fill="#6e2430"/>' + teeth
    if expr == "susto":
        return phil + '<path d="M23,2.4 Q27.5,1.8 31.6,2.2 Q30.6,9.6 26.4,9.2 Z" fill="#6e2430"/>' + teeth
    if expr in ("esforco", "forca", "preso", "brilho"):
        return (phil + '<path d="M18.5,2.6 Q25,1.8 31.6,2.2 L31.2,6.6 Q25,7.6 19,6.2 Z" fill="#6e2430"/>'
                '<rect x="19.6" y="2.6" width="11.4" height="2.4" rx="0.6" fill="#fffaf0"/>')
    if expr == "segura":      # boca apertada (bochecha cheia)
        return phil + f'<path d="M23,4.2 Q26.5,5.2 29.8,3.2" stroke="{INK}" stroke-width="1.5" fill="none" stroke-linecap="round"/>'
    if expr == "satisfeito":  # sorriso de canto, dentões
        return (phil + teeth + f'<path d="M29.8,1.8 Q27,6.2 20.5,2.2" stroke="{INK}" stroke-width="1.35" fill="none" '
                f'stroke-linecap="round"/>')
    if expr in ("preso", "brilho"):
        expr = "esforco"
    if expr == "negado":
        return phil + f'<path d="M22.5,4.6 H29.4" stroke="{INK}" stroke-width="1.3" stroke-linecap="round"/>'
    if expr == "tonto":
        expr = "eliminado"
    if expr == "eliminado":
        return f'<path d="M18,5 q2,-2 4,0 q2,2 4,0 q2,-2 4,0" stroke="{INK}" stroke-width="1.3" fill="none" stroke-linecap="round"/>'
    if expr == "apanha":
        return phil + teeth + f'<path d="M20.5,6.2 Q25.5,3.2 31,4.6" stroke="{INK}" stroke-width="1.4" fill="none" stroke-linecap="round"/>'
    if expr == "esquiva":
        return phil + f'<path d="M22,4.2 Q26,4.8 30.6,2.4" stroke="{INK}" stroke-width="1.3" fill="none" stroke-linecap="round"/>'
    return (phil + teeth + f'<path d="M29.8,1.8 Q27,4.4 22.6,3.2" stroke="{INK}" stroke-width="1.25" fill="none" '
            f'stroke-linecap="round"/>')


def head_svg(col, expr, ear=0.0, helmet_dy=0.0, look=(1.2, 0.3)):
    out = ""
    # orelha: sai por baixo da aba, atrás da cabeça
    ex, ey = EAR
    out += "" if ESTILO.get("sem_orelha") else (f'<g transform="translate({ex},{ey}) rotate({-62 + ear:.1f})">'
            + S(ellipse_d(0, -3.4, 4.4, 5.4), FUR_S, (-5, -10, 5, 3), k=0.45, dark=FUR_D)
            + f'<ellipse cx="0.9" cy="-3.2" rx="2.1" ry="3.2" fill="{shade(FUR_D, -0.3)}"/></g>')
    out += vol(HEAD, FUR, FUR_S, dark=FUR_D, off=(2.6, -2.4))
    cid = f"hc{_n[0]}"
    x0, y0, x1, y1 = SNOUT_RGN
    # focinho alto e rombudo, um tom mais escuro na frente
    out += (f'<clipPath id="{cid}"><path d="{smooth(HEAD)}"/></clipPath><g clip-path="url(#{cid})">'
            + S(ellipse_d(35 + SNOUT_DX, -1, 13, 21), SNOUT, (x0, y0 - 6, x1 + 6, y1), k=0.5, dark=FUR_D)
            + f'<path d="M-14,13.2 Q6,17.4 27,11" stroke="{FUR_S}" stroke-width="3.4" fill="none" opacity="0.7"/>'
            + "</g>")
    # bochecha (cheia quando segura a força)
    if expr == "segura":
        out += (f'<ellipse cx="13" cy="12.6" rx="10" ry="7.6" fill="{FUR_S}"/>'
                + S(ellipse_d(13.6, 11.4, 9.4, 7), FUR, (3, 3, 24, 19), k=0.5, dark=FUR_D)
                + f'<ellipse cx="14" cy="10.5" rx="6.4" ry="4.2" fill="#e5737a" opacity="0.6"/>')
    else:
        out += f'<ellipse cx="9.5" cy="4" rx="5.2" ry="3.3" fill="#e58f7a" opacity="0.45"/>'
    # nariz de capivara: almofada larga e chata no alto da frente do focinho, narina em fenda
    nose = [(23.8, -10.6), (28.4, -11.8), (31.6, -8.6), (32, -4.2), (29, -3.6), (25.2, -6.6)]
    out += f'<g transform="translate({SNOUT_DX},0)">'
    out += (S(smooth(nose), NOSE, bbox(nose), k=0.4)
            + f'<path d="M27.6,-8.8 q1.9,-0.8 3.2,0.7" stroke="#1f130d" stroke-width="1.2" fill="none" stroke-linecap="round"/>'
            + f'<ellipse cx="26.8" cy="-10" rx="1.4" ry="0.7" fill="#8c6655" opacity="0.8"/>')
    out += "</g>"
    out += f'<g clip-path="url(#{cid})"><g transform="translate({SNOUT_DX},0)">{mouth_svg(expr)}</g></g>'
    out += ESTILO["olho"](expr, look) if "olho" in ESTILO else eye_svg(expr, look)
    if "chapeu" in ESTILO:
        out += ESTILO["chapeu"](col, helmet_dy, expr, ear)
    else:   # capacete de obra na cor do jogador (sombra chapada embaixo da cúpula, aba com volume)
        hc, hcd = col, shade(col, -0.3)
        dome = [(-17, -13), (-15, -22), (-6, -28.5), (6, -28.5), (15, -22), (18, -13), (0, -12)]
        out += f'<g transform="translate(0,{helmet_dy:.2f}) rotate(-6 0 -14)">'
        out += cast([(-19, -12.5), (8, -13.2), (26, -11.8), (26, -10.4), (8, -10.6), (-19, -10.4)], HEAD, off=(0, 0.6), op=0.16)
        out += vol(dome, hc, shade(col, -0.16), dark=hcd, off=(2.2, -2.4))
        out += S(smooth([(-19, -14.5), (8, -15.5), (24.5, -13.8), (25, -11.6), (8, -11.8), (-19, -11.5)]), hcd, (-20, -17, 28, -10), k=0.45)
        out += f'<path d="M-1,-28 Q4,-21 3.5,-14" stroke="{shade(col, 0.3)}" stroke-width="2.6" fill="none" stroke-linecap="round"/>'
        out += f'<path d="M8.5,-25.5 Q13,-22 14.5,-17" stroke="#ffffff" stroke-width="1.3" fill="none" stroke-linecap="round" opacity="0.55"/>'
        out += "</g>"
    if expr in ("segura", "preso", "negado"):    # gota de suor
        out += (f'<path d="M-15,-9 q-3.4,5 0,6.6 q3.4,-1.6 0,-6.6 Z" fill="#bfe9ff"/>'
                f'<ellipse cx="-15.8" cy="-4.4" rx="0.7" ry="1.2" fill="#ffffff"/>')
    if expr == "brilho":                          # veia de raiva (desenho de mangá), fora da cabeça
        out += ''.join(f'<path d="M{-20 + dx},{-30 + dy} q{2 * sx},{-0.4} {2.4 * sx},{-2.6 * sy}" stroke="#e8463c" '
                       f'stroke-width="1.7" fill="none" stroke-linecap="round"/>'
                       for dx, dy, sx, sy in ((-1.5, -1.5, -1, 1), (1.5, -1.5, 1, 1), (-1.5, 1.5, -1, -1), (1.5, 1.5, 1, -1)))
    return out


def tool_svg(col=None):
    """Marreta deitada: origem na pegada da frente, +x para a cabeça. Cabeça de ferro grossa, chanfrada, com as
    faces de bater escuras; cabo com fita na pegada (não pode ler como vassoura/rodo)."""
    if "marreta" in ESTILO:
        return ESTILO["marreta"](col)
    out = S("M-17,-2 H31 V2 H-17 Z", WOOD, (-18, -3, 32, 3), k=0.4, dark=WOOD_D)
    out += f'<path d="M-17,0.9 H30" stroke="{WOOD_D}" stroke-width="1.1" opacity="0.55"/>'
    out += f'<ellipse cx="-17" cy="0" rx="1.6" ry="2.4" fill="{WOOD_D}"/>'
    # fita da pegada
    out += f'<rect x="-14.5" y="-2.2" width="17" height="4.4" rx="1" fill="{TAPE}"/>'
    out += "".join(f'<path d="M{-13.5 + i * 3.2},2 l2,-4" stroke="#5c5562" stroke-width="0.9"/>' for i in range(5))
    # anel e cunha
    out += f'<rect x="26" y="-3.1" width="4" height="6.2" rx="0.8" fill="{STEEL_D}"/>'
    # cabeça: bloco 16 (ao longo do cabo) × 26 (faces), tracinhos ao longo do bloco
    blk = [(-12.4, -8), (12.4, -8), (13, -5.5), (13, 5.5), (12.4, 8), (-12.4, 8), (-13, 5.5), (-13, -5.5)]
    out += f'<g transform="translate(37,0) rotate(90)">'
    out += vol(blk, STEEL, STEEL_D, k=0.42, off=(0, 2.4), closed_d=poly_d)
    out += (f'<rect x="-13.6" y="-8.2" width="3.4" height="16.4" rx="0.8" fill="{STEEL_D}"/>'
            f'<rect x="10.2" y="-8.2" width="3.4" height="16.4" rx="0.8" fill="{STEEL_D}"/>'
            f'<path d="M-9,5.8 H9" stroke="{STEEL_L}" stroke-width="1.6" stroke-linecap="round" opacity="0.9"/>')
    out += "</g>"
    return out


GRIPS = [(0, 0), (-9, 0)]     # pegada da frente e de trás (no cabo)


def paw(p, back=False, ang=0.0):
    if "mao" in ESTILO:
        return ESTILO["mao"](p, back, ang)
    r = RIG["hand_r"]
    col = PAW_B if back else PAW
    out = S(ellipse_d(p[0], p[1], r, r * 0.95), col, (p[0] - r - 1, p[1] - r - 1, p[0] + r + 1, p[1] + r + 1), k=0.4)
    # dedinhos fechados (risquinho) e luz em cima
    a = math.radians(ang)
    c, s_ = math.cos(a), math.sin(a)
    q = lambda u, v: (p[0] + u * c - v * s_, p[1] + u * s_ + v * c)  # noqa: E731
    f0, f1, f2 = q(1.2, -2.6), q(2.4, 0), q(1.2, 2.6)
    out += (f'<path d="M{f0[0]:.2f},{f0[1]:.2f} Q{f1[0]:.2f},{f1[1]:.2f} {f2[0]:.2f},{f2[1]:.2f}" '
            f'stroke="{shade(col, -0.35)}" stroke-width="0.8" fill="none" stroke-linecap="round"/>')
    out += f'<ellipse cx="{p[0] - 0.8:.2f}" cy="{p[1] - 1.8:.2f}" rx="1.6" ry="0.9" fill="#ffffff" opacity="0.18"/>'
    return out


def foot(p, ang, back=False):
    if "pe" in ESTILO:
        return ESTILO["pe"](p, ang, back)
    col = PAW_B if back else PAW
    # pé de capivara: dedos curtos (com membrana) na frente
    pts = [(-4.5, -5.5), (2, -6.2), (8, -4.6), (11, -1.6), (10.6, 0.6), (8.6, -0.2), (6.8, 0.7), (4.6, -0.2), (2.6, 0.7),
           (-4.5, 0.4)]
    pts = [add(rot(q, ang), p) for q in pts]
    return S(smooth(pts), col, bbox(pts), k=0.45)


# ---------------------------------------------------------------- montagem de uma pose
def draw(pose, col, expr=None):
    sq = pose.get("sq", 1.0)
    sx, sy = 1 / math.sqrt(sq), math.sqrt(sq) * 1.0
    sx, sy = 1 / sq ** 0.5, sq ** 0.5
    lean = pose.get("lean", 0)
    hip = (pose.get("dx", 0), -RIG["hip_h"] + pose.get("dy", 0))
    B = curva_fn(pose.get("curva", 0))
    Bp = B or (lambda p: p)  # noqa: E731
    T = lambda p: add(rot((Bp(p)[0] * sx, Bp(p)[1] * sy), lean), hip)  # noqa: E731
    e = expr or pose.get("face", "normal")
    G, A = pose["tool"][:2], pose["tool"][2]
    tsx = pose.get("tool_sx", 1.0)           # marreta apontando para a câmera: encurta ao longo do cabo
    grips = [add(G, rot((g[0] * tsx, g[1]), A)) for g in GRIPS]
    a, b, w0, w1 = RIG["arm"]
    la, lb, lw0, lw1 = RIG["leg"]
    parts = {}
    for side in ("b", "f"):
        hp = T(RIG["hp_" + side])
        fx, fy, fa = pose["feet"][0 if side == "b" else 1]
        ankle = add((fx, fy), rot((0, -3.5), fa))
        knee, end = ik(hp, ankle, la, lb, lambda q: q[0] * 1.0)
        col_leg, sh_leg = (FUR_B, FUR_BS) if side == "b" else (FUR, FUR_S)
        parts["leg_" + side] = (tube(hp, knee, end, lw0, lw1, col_leg, sh_leg)
                                + (ESTILO["perna"](hp, knee, end, col, side) if "perna" in ESTILO else "")
                                + foot(add(end, rot((0, 3.5), fa)), fa, side == "b"))
        parts["legpts_" + side] = tube_pts(hp, knee, end, lw0, lw1)
    om = pose.get("ombro") or (0, 0)          # ombro avança/recolhe/sobe (no tronco); o de trás vai 60%
    for side, gi in ((("b", 0), ("f", 1)) if pose.get("swap") else (("b", 1), ("f", 0))):
        k_om = 1.0 if side == "f" else 0.6
        sh = T(add(RIG["sh_" + side], (om[0] * k_om, om[1] * k_om)))
        target = grips[gi]
        if side == "b" and pose.get("tool2"):  # bicho de duas armas: a mão de trás segura a própria ferramenta
            target = tuple(pose["tool2"][:2])
        if pose.get("free") == side:          # mão solta (balança na corrida); longe demais = braço esticado
            target = tuple(pose["hand_free"])
            dd = math.hypot(target[0] - sh[0], target[1] - sh[1])
            if dd > a + b - 0.3:
                target = add(sh, ((target[0] - sh[0]) * (a + b - 0.3) / dd, (target[1] - sh[1]) * (a + b - 0.3) / dd))
        el, end = ik(sh, target, a, b, lambda q: q[1] - q[0] * 0.3)
        col_arm, sh_arm = (FUR_B, FUR_BS) if side == "b" else (FUR, FUR_S)
        parts["arm_" + side] = tube(sh, el, end, w0, w1, col_arm, sh_arm)
        parts["armpts_" + side] = tube_pts(sh, el, end, w0, w1)
        parts["hand_" + side] = paw(end, side == "b", math.degrees(math.atan2(end[1] - el[1], end[0] - el[0])))
        reach = math.hypot(target[0] - sh[0], target[1] - sh[1])
        if reach > a + b + 0.5:
            print(f"  aviso: mão {side} não alcança a pegada ({reach:.1f} > {a + b})")
    neck = T(add(RIG["neck"], pose.get("pescoco") or (0, 0)))     # pescoço estica/encolhe (no tronco)
    hang = lean + pose.get("curva", 0) + pose.get("head", 0)
    hcx, hcy = add(neck, rot(RIG["head_c"], hang))
    head = (f'<g transform="translate({hcx:.2f},{hcy:.2f}) rotate({hang:.2f})">'
            + head_svg(col, e, pose.get("ear", 0), pose.get("helmet_dy", 0), pose.get("look", (1.2, 0.3))) + "</g>")
    torso = (f'<g transform="translate({hip[0]:.2f},{hip[1]:.2f}) rotate({lean:.2f}) scale({sx:.3f},{sy:.3f})">'
             + torso_svg(col, B) + "</g>")
    # recorte de papel: a peça da frente joga sombra no tronco (separa braço, perna e cabeça do corpo)
    tw = [T(q) for q in TORSO]
    hw = [add(rot(q, hang), (hcx, hcy)) for q in HEAD]
    torso += (cast(hw, tw, off=(-1.0, 2.6), op=0.3) + cast(parts["armpts_f"], tw, closed_d=poly_d)
              + cast(parts["legpts_f"], tw, off=(-1.2, 1.4), op=0.22, closed_d=poly_d))
    tool = (f'<g transform="translate({G[0]:.2f},{G[1]:.2f}) rotate({A:.2f}) scale({tsx:.3f},1)">{tool_svg(col)}</g>'
            if tsx != 1.0 else f'<g transform="translate({G[0]:.2f},{G[1]:.2f}) rotate({A:.2f})">{tool_svg(col)}</g>')
    ghosts = "".join(
        f'<g transform="translate({gx:.2f},{gy:.2f}) rotate({ga:.2f})" opacity="{op:.2f}">'
        f'<rect x="-6" y="-1.8" width="38" height="3.6" fill="#ffffff"/><rect x="29" y="-13" width="16" height="26" rx="2" fill="#ffffff"/></g>'
        for gx, gy, ga, op in pose.get("ghosts", []))
    rabo = ESTILO["rabo"](pose, T, col) if "rabo" in ESTILO else ""   # bicho de rabo: atrás de tudo
    order = [ghosts, rabo, parts["arm_b"], parts["leg_b"], torso, parts["leg_f"], head]
    if pose.get("tool2"):                     # 2ª ferramenta na mão de trás: atrás do corpo (ou na frente, tool2_front)
        G2, A2 = pose["tool2"][:2], pose["tool2"][2]
        t2 = f'<g transform="translate({G2[0]:.2f},{G2[1]:.2f}) rotate({A2:.2f})">{tool_svg(col)}</g>' + parts["hand_b"]
        f2 = pose.get("tool2_front")
        order = (([tool] if pose.get("tool_back") else []) + [ghosts, rabo, parts["arm_b"]] + ([] if f2 else [t2])
                 + [parts["leg_b"], torso, parts["leg_f"], head] + ([t2] if f2 else [])
                 + ([] if pose.get("tool_back") else [tool]) + [parts["arm_f"], parts["hand_f"]])
    elif pose.get("tool_back"):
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
        elif k == "poeira":       # ("poeira", x, y, tamanho[, opacidade])
            _, x, y, s, *rest = it
            op = rest[0] if rest else 0.92
            for (ox, oy, r) in ((-9, -3, 4.5), (0, -5, 6), (9, -3, 4.5), (-16, -1, 3), (17, -1, 3)):
                out.append(f'<circle cx="{x + ox * s:.1f}" cy="{y + oy * s:.1f}" r="{r * s:.1f}" fill="#ece3d2" opacity="{op:.2f}"/>')
        elif k == "estrela":
            _, x, y, r = it[:4]
            pts = []
            for i in range(16):
                rr = r if i % 2 == 0 else r * 0.45
                a = math.radians(i * 22.5 - 90)
                pts.append((x + math.cos(a) * rr, y + math.sin(a) * rr))
            out.append(f'<path d="{poly_d(pts)}" fill="#ffe27a"/><circle cx="{x}" cy="{y}" r="{r * 0.3}" fill="#ffffff"/>')
        elif k == "pedras":       # ("pedras", x, y[, t]) — t = quadros depois do impacto (sobem e abrem)
            _, x, y, *rest = it
            t = rest[0] if rest else 0
            for (ox, oy, r) in ((-10, -12, 3), (6, -16, 2.5), (14, -8, 2), (-4, -20, 2)):
                px, py = x + ox * (1 + 0.35 * t), y + oy * (1 + 0.5 * t) + 2.2 * t * t
                out.append(f'<rect x="{px:.1f}" y="{py:.1f}" width="{r * 2}" height="{r * 1.6}" rx="0.8" fill="#a1988a" '
                           f'transform="rotate({20 + 40 * t} {px:.1f} {py:.1f})"/>')
        elif k == "gotas":   # respingos do mergulho (esquiva)
            _, x, y = it
            for (ox, oy, r) in ((-6, -6, 2.2), (-12, -11, 1.6), (-3, -13, 1.4), (-15, -4, 1.8)):
                out.append(f'<circle cx="{x + ox}" cy="{y + oy}" r="{r}" fill="#ffffff" opacity="0.85"/>')
        elif k == "brilho":       # brilho de 4 pontas ("ting!")
            _, x, y, r = it[:4]
            pts = []
            for i in range(8):
                rr = r if i % 2 == 0 else r * 0.28
                a = math.radians(i * 45 - 90)
                pts.append((x + math.cos(a) * rr, y + math.sin(a) * rr))
            out.append(f'<path d="{poly_d(pts)}" fill="#ffffff"/><circle cx="{x}" cy="{y}" r="{r * 0.22:.2f}" fill="#fff3a0"/>')
        elif k == "racha":        # rachaduras no chão (impacto pesado)
            _, x, y, s, *rest = it
            op = rest[0] if rest else 1.0
            out.append(f'<path d="M{x},{y} l{-7 * s},{4 * s} l{-4 * s},{6 * s} M{x},{y} l{6 * s},{5 * s} l{7 * s},{3 * s} '
                       f'M{x + 1},{y} l{-1 * s},{9 * s} M{x - 8 * s},{y} l{-6 * s},{2 * s}" stroke="#6b5338" '
                       f'stroke-width="{1.7:.1f}" fill="none" stroke-linecap="round" stroke-linejoin="round" opacity="{op:.2f}"/>')
        elif k == "onda":         # onda de choque no chão
            _, x, y, rx, op = it
            out.append(f'<ellipse cx="{x}" cy="{y}" rx="{rx:.1f}" ry="{rx * 0.2:.1f}" fill="none" stroke="#ffffff" '
                       f'stroke-width="2.6" opacity="{op:.2f}"/>')
        elif k == "elipse":       # rastro de giro (arco de elipse, golpe girando)
            _, cx, cy, rx, ry, a0, a1, w = it
            pts = [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / 20)),
                    cy + air + ry * math.sin(math.radians(a0 + (a1 - a0) * i / 20))) for i in range(21)]
            d = "M" + " L".join(f"{px:.1f},{py:.1f}" for px, py in pts)
            for sw, op in ((w, 0.55), (w * 0.4, 0.95)):
                out.append(f'<path d="{d}" stroke="#ffffff" stroke-opacity="{op}" stroke-width="{sw}" fill="none" '
                           f'stroke-linecap="round" stroke-linejoin="round"/>')
        elif k == "faisca":       # faísca de metal (marreta negada / raspando)
            _, x, y = it[:3]
            out.append("".join(f'<path d="M{x + math.cos(math.radians(a)) * 3:.1f},{y + math.sin(math.radians(a)) * 3:.1f} '
                               f'l{math.cos(math.radians(a)) * 6:.1f},{math.sin(math.radians(a)) * 6:.1f}" stroke="#ffe27a" '
                               f'stroke-width="1.6" stroke-linecap="round"/>' for a in (-150, -100, -50, -10)))
        elif k == "linhas_v":     # linhas de velocidade verticais (caindo de marreta)
            _, x, y, n, ln = it
            for i in range(n):
                out.append(f'<path d="M{x + i * 7},{y + air - (i % 2) * 5} v{-ln}" stroke="#ffffff" stroke-width="2" '
                           f'stroke-opacity="0.85" stroke-linecap="round"/>')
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
    "queda": {"air": -40, "lean": -6, "sq": 1.03, "head": 6, "tool": (-2, -54, -128), "tool_back": True, "free": "f",
              "hand_free": (25, -42), "feet": [(-10, -6, -20), (11, -9, 25)], "face": "normal", "look": (0.9, 2.1),
              "helmet_dy": -4, "ear": 28},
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
         label(W / 2, 62, "CAPIVARA — personagem-piloto (aprovada · refino 1)", 44),
         label(W / 2, 100, "Boneco de curvas em papel e giz, desenhado quadro a quadro por código (caminho D). "
               "Aprovada pelo usuário em 2026-12-13.", 22, "#2a4a58", weight=500)]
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
    b.append(label(60, 1852, "APROVADO", 24, "#1d6b52", "start"))
    b.append(text_block(60, 1886, [
        "• Cabeça ≈ metade da altura, olhos grandes, corpo de barril; braços e pernas curtos que DOBRAM em curva.",
        "• Pelo natural; capacete + colete na cor do jogador. Parado = apoiado na marreta (jeitão de capivara).",
        "• Corre com a marreta no ombro numa mão e o outro braço balançando; para bater, sempre as duas mãos.",
        "• Esquiva = mergulho de barriga (capivara nada). Capacete e orelhas balançam atrasados."], 19))
    b.append(label(1180, 1852, "REFINO 1 (arte)", 24, "#2a4a58", "start"))
    b.append(text_block(1180, 1886, [
        "Cabeça de capivara (bloco, focinho alto, dentões), olho calmo,",
        "marreta de ferro chanfrada, colete aberto, pés com dedos,",
        "volume de papel (sombra de um lado + sombra entre peças).",
        "Nome: a decidir."], 19))
    return doc(W, H, f'<g filter="url(#rough)">{"".join(b)}</g>', rough(seed=8, scale=0.7, freq=0.08))


if __name__ == "__main__":
    queue(prancha(), f"{SRC}/prancha.svg", f"{OUT}/capivara_prancha.png", 1920, 2010, 1)
    print("capivara:", render_all())
