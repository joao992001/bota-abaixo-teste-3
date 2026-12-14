"""Piloto visual do combate (2026-12-14): a cena 1 do animatic — Azul cutuca, Rosa esquiva atravessando e pune com
Cutucão → Batida → Revés — desenhada com a CAPIVARA aprovada (papel e giz), 1 desenho por tick, nos tempos reais.

A luta é a MESMA simulação do animatic (regras de data/golpes.json, tick a tick); só o desenho muda. Efeitos seguem a
bíblia (§7 reações, §8 efeitos): traço de papel com borda na cor do jogador, estrela no acerto (Revés: maior + lascas),
clarão branco na congelada, silhueta creme enquanto preso, encolhe 2 ticks, rastro na cor do jogador quando voa.

Uso: python3 art/src/personagens/piloto.py        → art/out/personagens/piloto_sequencia.mp4
     python3 art/src/personagens/piloto.py 38,45  → só esses ticks em PNG (conferir), em art/out/personagens/piloto/
     PILOTO_CENA=3 python3 ...                    → outra das 7 cenas do animatic (padrão 1)
"""
import base64
import math
import os
import random
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import animatic as AN  # noqa: E402
import atuacao as AT  # noqa: E402
import capivara as C  # noqa: E402
import visual as V  # noqa: E402
from papel import rough  # noqa: E402
from svg import doc, queue, render_all  # noqa: E402

W, H = 1920, 1080
KS = W / AN.W                      # o animatic pensa em 1280×720
GJ = AN.GJ
CENA = int(os.environ.get("PILOTO_CENA", "1"))       # qual das 7 cenas do animatic
TMP = os.environ.get("PILOTO_TMP", f"/tmp/claude-0/piloto_quadros_{CENA}")
ATUA = os.environ.get("PILOTO_SEM_ATUACAO") != "1"   # camada de atuação (pés, molas, exagero, tremor); 1 = só a coreografia
ROTULO = os.environ.get("PILOTO_ROTULO", "")          # texto grande no alto (vídeo de comparação)
SAIDA = os.environ.get("PILOTO_SAIDA", "piloto_sequencia.mp4")
LOOK = os.environ.get("PILOTO_LOOK", "C")             # design (visual.py): C aprovado em 2026-12-14; "atual" = o de antes
V.usa(LOOK)
FONTE = base64.b64encode(open(os.path.join(C.ROOT, "game/assets/fonts/fredoka-700.woff2"), "rb").read()).decode()
CREME, CREME_B = "#f6ecd6", "#c9b48f"


CHAO = 930                          # linha do chão na tela
K_MAX = 4.0                         # capivara com ~420 px de altura quando os dois estão perto


def camera(cena, cam):
    """Câmera do piloto (mais perto que a do animatic): enquadra os lutadores e afasta se espalham. Quando todos estão
    no alto, sobe junto e o chão sai da tela (refino 4: antes ficava presa ao chão e eles viravam pontinhos no ar)."""
    xs, ys = [f.x for f in cena.L], [f.y for f in cena.L]
    x0, x1 = min(xs) - 110, max(xs) + 110
    sobe = min(min(0.0, f.vy) * AN.DT * 6 for f in cena.L)    # quem sobe rápido: olha 6 ticks à frente
    topo = min(ys) + sobe - 130                        # capacete + marreta erguida
    base = max(ys) + 30                                # pés de quem está mais baixo
    k = min(K_MAX, W * 0.8 / (x1 - x0), (CHAO - 150) / max(1.0, base - topo))
    teto = topo + (CHAO - 150) / k                     # câmera mais alta que ainda mostra o topo
    cy = min(0.0, (base + teto) / 2 + 60)              # centra; o chão fica até todos subirem ~150
    alvo = {"cx": (x0 + x1) / 2, "k": k, "cy": cy}
    a = 1.0 if not cam else 0.16
    for c in alvo:
        cam[c] = cam.get(c, alvo[c]) + (alvo[c] - cam.get(c, alvo[c])) * a
    # garantia: a suavização atrasa quando alguém sobe rápido; ninguém sai da tela (cabeça a 40 px do topo)
    t0, b0, e0, d0 = min(ys) - 120, max(ys) + 10, min(xs) - 70, max(xs) + 70
    cam["k"] = min(cam["k"], (H - 140) / max(1.0, b0 - t0), (W - 120) / max(1.0, d0 - e0))
    k = cam["k"]
    if CHAO + (t0 - cam["cy"]) * k < 40:
        cam["cy"] = t0 - (40 - CHAO) / k
    if CHAO + (b0 - cam["cy"]) * k > H - 100:
        cam["cy"] = b0 - (H - 100 - CHAO) / k
    if W / 2 + (e0 - cam["cx"]) * k < 60:
        cam["cx"] = e0 - (60 - W / 2) / k
    if W / 2 + (d0 - cam["cx"]) * k > W - 60:
        cam["cx"] = d0 - (W - 60 - W / 2) / k
    cena.cam = dict(cam)


def tela(cena, x, y, sh=(0, 0)):
    k = escala(cena)
    return (W / 2 + (x - cena.cam["cx"]) * k + sh[0], CHAO + (y - cena.cam["cy"]) * k + sh[1])


def escala(cena):
    return cena.cam["k"]


# ---------------------------------------------------------------- cenário (canteiro: céu, fábricas ao fundo, laje)
FABRICAS = [(-900, 260, 190), (-560, 200, 150), (-260, 300, 230), (120, 220, 170), (420, 280, 210), (760, 230, 160),
            (1060, 300, 220)]
NUVENS = [(-700, -380, 1.0), (-150, -430, 0.8), (380, -400, 1.2), (900, -420, 0.9)]


def fundo(cena, sh):
    k = escala(cena)
    gy = tela(cena, 0, 0, sh)[1]
    b = [f'<rect width="{W}" height="{H}" fill="#a9e4ec"/>']
    for nx, ny, s in NUVENS:                                    # nuvens (paralaxe 0,15)
        x = W / 2 + (nx - cena.cam["cx"] * 0.15) * k * 0.6
        y = CHAO - cena.cam["cy"] * k * 0.25 + sh[1] + ny * k * 0.6
        for ox, oy, r in ((-38, 4, 26), (0, -6, 34), (40, 4, 24)):
            b.append(f'<ellipse cx="{x + ox * s * k * 0.6:.1f}" cy="{y + oy * s * k * 0.6:.1f}" rx="{r * s * k * 0.75:.1f}" '
                     f'ry="{r * s * k * 0.5:.1f}" fill="#ffffff" opacity="0.85"/>')
    for fx, fw, fh in FABRICAS:                                  # fábricas de telhado serrilhado (paralaxe 0,35)
        x0 = W / 2 + (fx - cena.cam["cx"] * 0.35) * k * 0.55
        w, h = fw * k * 0.55, fh * k * 0.55
        base = gy - 4
        n = 3
        pts = [(x0, base), (x0, base - h)]
        for i in range(n):
            xa = x0 + w * i / n
            pts += [(xa + w / n, base - h - w / n * 0.45), (xa + w / n, base - h)]
        pts += [(x0 + w, base)]
        b.append('<polygon points="' + " ".join(f"{px:.1f},{py:.1f}" for px, py in pts) + '" fill="#8fd2db"/>')
        b.append(f'<rect x="{x0 + w * 0.72:.1f}" y="{base - h - w * 0.55:.1f}" width="{w * 0.09:.1f}" height="{w * 0.4:.1f}" fill="#8fd2db"/>')
    # laje do canteiro: borda creme, concreto com juntas a cada 64, tracinhos de giz e rebites
    b.append(f'<rect x="-20" y="{gy:.1f}" width="{W + 40}" height="{H - gy + 20:.1f}" fill="#d8c6a2"/>')
    b.append(f'<rect x="-20" y="{gy - 3:.1f}" width="{W + 40}" height="{9 * k:.1f}" fill="#efe4cd"/>')
    x0w = cena.cam["cx"] - W / 2 / k - 64
    bx = math.floor(x0w / 64) * 64
    while bx < cena.cam["cx"] + W / 2 / k + 64:
        px = tela(cena, bx, 0, sh)[0]
        rnd = random.Random(int(bx))
        b.append(f'<rect x="{px - 1.5:.1f}" y="{gy + 9 * k:.1f}" width="3" height="{30 * k:.1f}" fill="#bfa982"/>')
        for _ in range(4):
            hx, hy = px + rnd.uniform(6, 56) * k, gy + rnd.uniform(14, 46) * k
            b.append(f'<rect x="{hx:.1f}" y="{hy:.1f}" width="{rnd.uniform(5, 12) * k:.1f}" height="{1.6 * k:.1f}" '
                     f'rx="1" fill="#c8b48e"/>')
        b.append(f'<circle cx="{px + 32 * k:.1f}" cy="{gy + 18 * k:.1f}" r="{2.2 * k:.1f}" fill="#a88f68"/>')
        bx += 64
    return "".join(b)


# ---------------------------------------------------------------- traço do golpe (bíblia §8)
def junta_tracos(cena, rastros):
    """Depois de cada tick: o caminho da cabeça da marreta (só a fase ativa, já no tick do acerto) vira UM traço por
    golpe, em coordenadas do mundo (fica onde a marreta passou, mesmo que o lutador dê o passo)."""
    for f in cena.L:
        if f.golpe != getattr(f, "_gg", None) or f.gt < getattr(f, "_ggt", 0):
            f._gid = getattr(f, "_gid", 0) + 1          # golpe novo (ou o mesmo de novo): traço novo
        f._gg, f._ggt = f.golpe, f.gt
        if not f.golpe:
            continue
        g = AN.G[f.golpe]
        t = f.gt - 1
        prep, at = g["prep"], g["ativo"]
        chave = (f.nome, f._gid)
        if t < 1 or not (prep <= t <= prep + at - 1):   # só o golpe (do 1º tick ativo ao fim do ativo), não o preparo
            continue
        tr = rastros.setdefault(chave, {"pts": [], "cor": f.cor, "fim": cena.t, "ult": -1})
        tr["fim"] = cena.t                             # na congelada do acerto o traço fica parado, sem sumir
        if tr["ult"] == t:
            continue                                   # este quadro já entrou (a congelada repete o quadro)
        tr["ult"] = t
        fr, _, _ = AN.golpe_dados(f.golpe, f.erro)
        for i in range(1 if tr["pts"] else 0, 7):
            c = AN.CO.juntas(AN.CO.lerp(fr[t - 1], fr[t], i / 6))["ferro_c"]
            tr["pts"].append((f.x + f.face * c[0], f.y + min(c[1], -3)))   # não passa por baixo do chão


def fita(pts, w0, w1):
    """Polígono de uma fita que engrossa do rabo (w0) à ponta (w1)."""
    if len(pts) < 2:
        return ""
    esq, dir_ = [], []
    n = len(pts)
    for i, (x, y) in enumerate(pts):
        a = pts[max(0, i - 1)]
        b = pts[min(n - 1, i + 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        L = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / L, dx / L
        w = (w0 + (w1 - w0) * i / (n - 1)) / 2
        esq.append((x + nx * w, y + ny * w))
        dir_.append((x - nx * w, y - ny * w))
    pol = esq + dir_[::-1]
    return "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pol) + "Z"


def tracos(cena, sh, rastros):
    k = escala(cena)
    n = GJ["rastro_ticks"]
    b = []
    for tr in rastros.values():
        idade = cena.t - tr["fim"]
        if not 0 <= idade <= n:
            continue
        if sum(math.dist(a, b) for a, b in zip(tr["pts"], tr["pts"][1:])) < 30:
            continue                                   # traço curto demais vira "bolinha": não desenha
        pts = [tela(cena, x, y, sh) for x, y in tr["pts"]]
        m = max(2, int(len(pts) * min(1.0, 1 - idade / (n + 1) + 0.15)))   # o rabo some primeiro
        pts = pts[len(pts) - m:]
        w = 20 * k * (1 - 0.5 * idade / (n + 1))     # da altura da cabeça da marreta: a área que ela varreu
        op = 0.92 * (1 - idade / (n + 2))
        if LOOK != "atual":
            b.append(rastro(pts, tr["cor"], w, op, k, idade))
            continue
        b.append(f'<path d="{fita(pts, 0.6 * k, w)}" fill="{tr["cor"]}" opacity="{op:.2f}"/>'
                 f'<path d="{fita(pts, 0.2 * k, w * 0.42)}" fill="#fffaf0" opacity="{op * 0.9:.2f}"/>')
    return "".join(b)


def rastro(pts, cor, w, op, k, idade):
    """Rastro do golpe nas propostas de design (visual.py)."""
    if LOOK == "A":      # fita de papel cheia na cor do jogador, miolo creme fino, 2 riscos de velocidade por fora
        out = (f'<path d="{fita(pts, 0.6 * k, w * 1.05)}" fill="{cor}" opacity="{min(1, op * 1.1):.2f}"/>'
               f'<path d="{fita(pts, 0.2 * k, w * 0.3)}" fill="{V.CREME}" opacity="{op:.2f}"/>')
        for lado in (1, -1):
            sub = pts[len(pts) // 3:]
            if len(sub) > 2:
                off = []
                for i, (x, y) in enumerate(sub):
                    a, b2 = sub[max(0, i - 1)], sub[min(len(sub) - 1, i + 1)]
                    L = math.hypot(b2[0] - a[0], b2[1] - a[1]) or 1
                    off.append((x - (b2[1] - a[1]) / L * lado * w * 0.85, y + (b2[0] - a[0]) / L * lado * w * 0.85))
                out += (f'<path d="M{" L".join(f"{x:.1f},{y:.1f}" for x, y in off)}" stroke="{V.CREME}" fill="none" '
                        f'stroke-width="{2.2 * k * 0.42:.1f}" stroke-linecap="round" opacity="{op * 0.8:.2f}"/>')
        return out
    if LOOK == "B":      # rastro de poeira: fita creme com beira na cor do jogador + bolinhas de poeira caindo do rabo
        out = (f'<path d="{fita(pts, 0.8 * k, w * 1.1)}" fill="{cor}" opacity="{op * 0.85:.2f}"/>'
               f'<path d="{fita(pts, 0.5 * k, w * 0.85)}" fill="#f1e4ca" opacity="{op:.2f}"/>')
        rnd = random.Random(len(pts))
        for i in range(0, max(1, len(pts) - 3), 3):
            x, y = pts[i]
            r = rnd.uniform(3, 6) * k * 0.42 * (1 + idade * 0.15)
            out += (f'<circle cx="{x + rnd.uniform(-4, 4) * k * 0.4:.1f}" cy="{y + idade * 2.5 * k * 0.4:.1f}" r="{r:.1f}" '
                    f'fill="#d9b58b" opacity="{op * 0.8:.2f}"/>')
        return out
    # C: borrão de desenho animado: 3 tiras paralelas na cor do jogador + miolo creme
    out = f'<path d="{fita(pts, 0.4 * k, w * 0.38)}" fill="{V.CREME}" opacity="{op:.2f}"/>'
    for lado, fr in ((1, 0.62), (-1, 0.62), (0, 0.0)):
        off = []
        for i, (x, y) in enumerate(pts):
            a, b2 = pts[max(0, i - 1)], pts[min(len(pts) - 1, i + 1)]
            L = math.hypot(b2[0] - a[0], b2[1] - a[1]) or 1
            off.append((x - (b2[1] - a[1]) / L * lado * w * fr, y + (b2[0] - a[0]) / L * lado * w * fr))
        if lado:
            out += f'<path d="{fita(off[len(off) // 4:], 0.3 * k, w * 0.26)}" fill="{cor}" opacity="{op:.2f}"/>'
    return out


# ---------------------------------------------------------------- acerto: estrela, raios e lascas
def acertos(cena, sh, golpe_em):
    k = escala(cena)
    b = []
    for e in cena.fx:
        idade = cena.t - e["t"]
        if LOOK != "atual" and e["tipo"] == "estrela":
            pesado = e.get("s", 1.0) > 1.2 or e.get("golpe") == "Revés"
            if 0 <= idade < V.vida_efeito(LOOK, pesado):
                cx, cy = tela(cena, e["x"], e["y"], sh)
                b.append(f'<g transform="translate({cx:.1f},{cy:.1f}) scale({k:.3f})">'
                         f'{V.efeito(LOOK, pesado, idade, e.get("dir", 1), e.get("cor", "#ffffff"), e["t"], e.get("golpe", ""))}</g>')
            continue
        if LOOK == "C" and e["tipo"] == "clang":                         # choque de marretas: balão de metal
            cx, cy = tela(cena, e["x"], e["y"], sh)
            b.append(f'<g transform="translate({cx:.1f},{cy:.1f}) scale({k:.3f})">{V.clang_C(e["s"] > 1.2, idade, e["t"])}</g>')
            continue
        if LOOK == "C" and e["tipo"] == "poeira" and 0 <= idade < 16:       # nuvem de desenho: creme com sombra
            for ox, r in ((-26, 7), (-12, 10), (0, 12), (13, 10), (27, 7)):
                cx, cy = tela(cena, e["x"] + ox * e["s"] * (1 + idade / 10), -r * 0.6 - idade * 0.6, sh)
                rr = r * e["s"] * k * (1 - idade / 20)
                op = 0.95 * (1 - idade / 16)
                b.append(f'<circle cx="{cx:.1f}" cy="{cy + rr * 0.18:.1f}" r="{max(0, rr):.1f}" fill="#cfc4b2" opacity="{op:.2f}"/>'
                         f'<circle cx="{cx - rr * 0.08:.1f}" cy="{cy - rr * 0.04:.1f}" r="{max(0, rr * 0.9):.1f}" fill="#fffaf0" '
                         f'opacity="{op:.2f}"/>')
            continue
        if LOOK == "B" and e["tipo"] == "poeira" and 0 <= idade < 18:       # poeira redonda marrom (ref1)
            rnd = random.Random(e["t"] * 7)
            for ox, r in ((-26, 7), (-13, 10), (0, 12), (13, 10), (26, 7)):
                cx, cy = tela(cena, e["x"] + ox * e["s"] * (1 + idade / 9), -r * 0.6 - idade * 0.7, sh)
                rr = r * e["s"] * k * (1 - idade / 22) * rnd.uniform(0.85, 1.15)
                b.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{max(0, rr):.1f}" fill="#b98d62" opacity="{1 - idade / 18:.2f}"/>'
                         f'<circle cx="{cx - rr * 0.2:.1f}" cy="{cy - rr * 0.25:.1f}" r="{max(0, rr * 0.72):.1f}" fill="#d9b58b" '
                         f'opacity="{1 - idade / 18:.2f}"/>')
            continue
        if e["tipo"] == "estrela" and 0 <= idade < 12:
            g = golpe_em.get(e["t"], "")
            big = 1.45 if g == "Revés" else 1.0
            cx, cy = tela(cena, e["x"], e["y"], sh)
            r = (24 + 8 * min(idade, 2) - 3.5 * max(0, idade - 2)) * big * k * 0.34
            if r > 2:
                pts = []
                for i in range(16):
                    rr = r if i % 2 == 0 else r * 0.42
                    a = math.radians(i * 22.5 - 90 + idade * 4)
                    pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr))
                op = 1.0 if idade < 6 else (12 - idade) / 6
                b.append(f'<polygon points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in pts)}" fill="#ffe27a" '
                         f'stroke="#fffaf0" stroke-width="{4 * k * 0.42:.1f}" stroke-linejoin="round" opacity="{op:.2f}"/>')
                b.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r * 0.36:.1f}" fill="#ffffff" opacity="{op:.2f}"/>')
            for i in range(8):                               # raios que abrem
                a = math.radians(i * 45 + 22)
                r0, r1 = (26 + idade * 9) * big * k * 0.42, (40 + idade * 12) * big * k * 0.42
                b.append(f'<path d="M{cx + math.cos(a) * r0:.1f},{cy + math.sin(a) * r0:.1f} L{cx + math.cos(a) * r1:.1f},'
                         f'{cy + math.sin(a) * r1:.1f}" stroke="#ffffff" stroke-width="{4 * k * 0.42 * (1 - idade / 12):.1f}" '
                         f'stroke-linecap="round" opacity="{1 - idade / 12:.2f}"/>')
            if g == "Revés":                                  # lascas de papel voando
                rnd = random.Random(e["t"])
                for i in range(6):
                    vx, vy = rnd.uniform(-1, 1) * 9 + 6 * e.get("dir", 1), rnd.uniform(-11, -4)
                    px, py = cx + vx * idade * k * 0.42, cy + (vy * idade + 0.9 * idade * idade) * k * 0.42
                    s = rnd.uniform(5, 9) * k * 0.42
                    b.append(f'<rect x="{px:.1f}" y="{py:.1f}" width="{s:.1f}" height="{s * 0.6:.1f}" rx="1" '
                             f'fill="{rnd.choice(["#fffaf0", "#ffe27a", "#f6ecd6"])}" '
                             f'transform="rotate({rnd.uniform(0, 360) + idade * 40:.0f} {px:.1f} {py:.1f})" '
                             f'opacity="{max(0, 1 - idade / 12):.2f}"/>')
        if e["tipo"] == "poeira" and 0 <= idade < 16:
            for ox, r in ((-26, 7), (-12, 10), (0, 12), (13, 10), (27, 7)):
                cx, cy = tela(cena, e["x"] + ox * e["s"] * (1 + idade / 10), -r * 0.6 - idade * 0.6, sh)
                rr = r * e["s"] * k * (1 - idade / 20)
                b.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{max(0, rr):.1f}" fill="#efe6d4" '
                         f'opacity="{0.92 * (1 - idade / 16):.2f}"/>')
    return "".join(b)


# ---------------------------------------------------------------- personagens
def corpo(pose, col, px, py, k, face, extra=""):
    p = dict(pose)
    sx = p.pop("_sx", 1.0)
    sy = p.pop("_sy", 1.0)
    if p.get("flip", 1.0) < 0:                   # corpo de costas no giro: espelha inteiro (nunca estreita)
        sx = -sx
    return (f'<g transform="translate({px:.1f},{py:.1f}) scale({k * face * sx:.3f},{k * sy:.3f})"{extra}>'
            f'{C.draw(p, col)}</g>')


def lutadores(cena, sh):
    k = escala(cena)
    b = []
    for f in sorted(cena.L, key=lambda f: 0 if f.silhueta() else 1):     # quem apanha atrás, quem bate na frente
        col = f.cor
        # rastro na cor do jogador quando voa rápido (3 cópias sumindo)
        for j, op in ((3, 0.12), (2, 0.22), (1, 0.34)):
            if len(f.rastro) > j * 3:
                x, y, p = f.rastro[j * 3]
                px, py = tela(cena, x, y, sh)
                b.append(f'<g opacity="{op}" filter="url(#cor_{col[1:]})">{corpo(p, col, px, py, k, f.face)}</g>')
        px, py = tela(cena, f.x, f.y, sh)
        if f.y < -4:                                       # sombra no chão
            gx, gy = tela(cena, f.x, 0, sh)
            rr = max(10, 26 + f.y * 0.08) * k
            b.append(f'<ellipse cx="{gx:.1f}" cy="{gy:.1f}" rx="{rr:.1f}" ry="{5 * k:.1f}" fill="#2a1a2e" opacity="0.16"/>')
        pose = dict(getattr(f, "pose_vis", None) or f.pose)
        idade_hit = cena.t - getattr(f, "_hit_t", -99)
        if f.silhueta():
            pose["face"] = "apanha"
            if idade_hit < 2:                              # encolhe 2 ticks
                pose["_sx"], pose["_sy"] = 1.08, 0.88
        if LOOK != "atual":                                # propostas de design: filtro de quem apanha / adesivo
            if f.silhueta():
                atac = min((g for g in cena.L if g is not f), key=lambda g: abs(g.x - f.x), default=f)
                fil = V.vitima(LOOK, f.congela > 0 and idade_hit < 3, atac.cor)    # clarão só nos 3 primeiros ticks
            else:
                fil = "adesivo" if LOOK == "C" else None
            b.append(corpo(pose, col, px, py, k, f.face, f' filter="url(#{fil})"' if fil else ""))
            continue
        b.append(corpo(pose, col, px, py, k, f.face))
        if f.silhueta():
            branco = f.congela > 0                         # clarão branco na congelada; depois papel creme
            b.append(corpo(pose, col, px, py, k, f.face, f' filter="url(#{"branco" if branco else "creme"})" '
                                                     f'opacity="{0.95 if branco else 0.86}"'))
    return "".join(b)


def textos(cena, sh):
    k = escala(cena)
    b = []
    ultimo_pct = max((t["t"] for t in cena.textos if "%" in t["txt"] and t["t"] <= cena.t), default=-1)
    for t in cena.textos:
        idade = cena.t - t["t"]
        if "%" in t["txt"] and t["t"] < ultimo_pct:
            continue                                   # o acerto novo substitui o número anterior
        if LOOK == "C" and t["txt"] == "CLANG!":
            continue                                   # no C o CLANG é o balão de metal (acertos)
        if 0 <= idade < 18:
            cx, cy = tela(cena, t["x"], t["y"] - 24 - idade * 2.4, sh)
            sz = (30 if "%" in t["txt"] else 24) * k * 0.42 * (1.25 if idade < 3 else 1.0)
            op = min(1.0, (18 - idade) / 6)
            b.append(f'<text x="{cx:.1f}" y="{cy:.1f}" text-anchor="middle" font-family="Fredoka" font-size="{sz:.1f}" '
                     f'fill="{t["cor"] if t["cor"] != "#262320" else "#2a1a2e"}" stroke="#fffaf0" stroke-width="{6 * k * 0.42:.1f}" '
                     f'paint-order="stroke" stroke-linejoin="round" opacity="{op:.2f}">{t["txt"]}</text>')
    return "".join(b)


def hud(cena, lento):
    b = []
    x = 40
    for f in cena.L:
        b.append(f'<rect x="{x}" y="{H - 78}" width="250" height="50" rx="14" fill="#2a1a2e" opacity="0.82"/>'
                 f'<circle cx="{x + 28}" cy="{H - 53}" r="13" fill="{f.cor}"/>'
                 f'<text x="{x + 52}" y="{H - 43}" font-family="Fredoka" font-size="26" fill="#fffaf0">{f.nome}</text>'
                 f'<text x="{x + 232}" y="{H - 43}" text-anchor="end" font-family="Fredoka" font-size="28" '
                 f'fill="{f.cor}">{f.pct:.0f}%</text>')
        x += 270
    b.append(f'<text x="{W - 40}" y="{H - 44}" text-anchor="end" font-family="Fredoka" font-size="24" fill="#2a1a2e" '
             f'opacity="0.7">tick {cena.t} · {cena.t / 60:.2f} s</text>')
    if ROTULO:
        b.append(f'<text x="40" y="78" font-family="Fredoka" font-size="64" fill="#2a1a2e" '
                 f'stroke="#fffaf0" stroke-width="10" paint-order="stroke">{ROTULO}</text>')
    if lento:
        b.append(f'<text x="{W - 40}" y="64" text-anchor="end" font-family="Fredoka" font-size="44" fill="#d9433b" '
                 f'stroke="#fffaf0" stroke-width="8" paint-order="stroke">CÂMERA LENTA ¼</text>')
    else:
        b.append(f'<text x="{W - 40}" y="64" text-anchor="end" font-family="Fredoka" font-size="36" fill="#2a1a2e" '
                 f'stroke="#fffaf0" stroke-width="7" paint-order="stroke" opacity="0.8">TEMPO REAL</text>')
    return "".join(b)


def defs():
    cores = "".join(f'<filter id="cor_{c[1:]}"><feFlood flood-color="{c}"/><feComposite in2="SourceAlpha" operator="in"/></filter>'
                    for c in C.PLAYER)
    return (rough(seed=8, scale=1.4, freq=0.05)
            + '<filter id="branco"><feFlood flood-color="#ffffff"/><feComposite in2="SourceAlpha" operator="in"/></filter>'
            + f'<filter id="creme" x="-10%" y="-10%" width="120%" height="120%">'
              f'<feMorphology in="SourceAlpha" operator="dilate" radius="2" result="d"/>'
              f'<feFlood flood-color="{CREME_B}"/><feComposite in2="d" operator="in" result="borda"/>'
              f'<feFlood flood-color="{CREME}"/><feComposite in2="SourceAlpha" operator="in" result="miolo"/>'
              f'<feMerge><feMergeNode in="borda"/><feMergeNode in="miolo"/></feMerge></filter>'
            + cores + (V.filtros(C.PLAYER) if LOOK != "atual" else "")
            + f'<style>@font-face{{font-family:"Fredoka";src:url(data:font/woff2;base64,{FONTE}) format("woff2");}}</style>')


def quadro_svg(cena, golpe_em, rastros, lento=False):
    sh = (((cena.tremor % 2) * 2 - 1) * cena.tremor * 1.4, 0) if cena.tremor else (0, 0)
    mundo = fundo(cena, sh) + tracos(cena, sh, rastros) + lutadores(cena, sh) + acertos(cena, sh, golpe_em)
    return doc(W, H, f'<g filter="url(#rough)">{mundo}</g>{textos(cena, sh)}{hud(cena, lento)}', defs())


def cartao_svg(cena):
    titulo = f"PILOTO · {cena.titulo[4:].upper()}"
    tam = min(84, 1680 / (0.6 * len(titulo)))          # título longo encolhe para caber
    return doc(W, H, f'<rect width="{W}" height="{H}" fill="#a9e4ec"/>'
               f'<text x="120" y="430" font-family="Fredoka" font-size="{tam:.0f}" fill="#2a1a2e">{titulo}</text>'
               f'<text x="124" y="510" font-family="Fredoka" font-size="36" fill="#2a4a58">{cena.sub}</text>'
               f'<text x="124" y="600" font-family="Fredoka" font-size="30" fill="#2a4a58" opacity="0.8">'
               f'capivara desenhada · 1 desenho por tick · tempos reais (60 por segundo) · depois em câmera lenta ¼</text>',
               defs())


# ---------------------------------------------------------------- simulação → quadros
def simula(sel=None):
    """Roda a cena tick a tick e põe cada quadro na fila (tempo real e, nos ticks dos trechos lentos, a versão ¼)."""
    cena = AN.cenas()[CENA - 1]
    cena.tracos = []
    for f in cena.L:
        f._sil = False
    golpe_em = {}
    rastros = {}
    cam = {}
    feitos = {}
    os.makedirs(TMP, exist_ok=True)
    faixas = lentas(cena)
    while cena.t < cena.dur:
        antes = {f.nome: (f.preso, f.semctrl) for f in cena.L}
        n_log = len(cena.log)
        cena.passo()
        if ATUA:
            AT.atua(cena)
        camera(cena, cam)
        junta_tracos(cena, rastros)
        for ln in cena.log[n_log:]:
            if " acerta " in ln:
                golpe_em[cena.t] = ln.split(" acerta ")[1].split(" em ")[0]
                if LOOK != "atual":                    # propostas: o efeito sabe o golpe, a cor e o lado de quem bateu
                    t_ln, quem = int(ln.split()[1]), ln.split()[2]
                    atac = next(f for f in cena.L if f.nome == quem)
                    for e in cena.fx:
                        if e["tipo"] == "estrela" and e["t"] == t_ln:
                            e["golpe"], e["cor"], e["dir"] = golpe_em[cena.t], atac.cor, atac.face
        for e in cena.fx:
            if e["t"] == cena.t and e["tipo"] == "estrela":
                atac = min(cena.L, key=lambda f: abs(f.x - e["x"]) if not f.silhueta() else 9e9)
                e["dir"] = atac.face
                e["cor"] = atac.cor
        for f in cena.L:
            p0, s0 = antes[f.nome]
            if f.preso > p0 or f.semctrl > s0:
                f._hit_t = cena.t
        if sel and cena.t not in sel:
            continue
        for lento in ((False, True) if any(a <= cena.t < b for a, b in faixas) and not sel else (False,)):
            nome = f"{cena.t:04d}{'l' if lento else ''}"
            queue(quadro_svg(cena, golpe_em, rastros, lento), f"{TMP}/{nome}.svg", f"{TMP}/{nome}.png", W, H, 1)
            feitos[nome] = f"{TMP}/{nome}.png"
    queue(cartao_svg(AN.cenas()[CENA - 1]), f"{TMP}/cartao.svg", f"{TMP}/cartao.png", W, H, 1)
    feitos["cartao"] = f"{TMP}/cartao.png"
    render_all()
    return cena, feitos


def lentas(cena):
    """Trechos em câmera lenta da cena: (a, b) ou lista de (a, b)."""
    return [tuple(x) for x in cena.lento] if isinstance(cena.lento, list) else [tuple(cena.lento)]


def video():
    shutil.rmtree(TMP, ignore_errors=True)
    cena, q = simula()
    reais = [q[f"{t:04d}"] for t in range(1, cena.dur + 1)]
    seq = [q["cartao"]] * 100 + reais + [reais[-1]] * 30
    for i, (a, b) in enumerate(lentas(cena)):
        lentos = [q[f"{t:04d}l"] for t in range(max(a, 1), b)]
        for p in lentos:
            seq += [p] * 4
        seq += [lentos[-1]] * (40 if i == len(lentas(cena)) - 1 else 20)
    seq += reais + [reais[-1]] * 40
    lst = os.path.join(TMP, "lista")
    os.makedirs(lst)
    for j, p in enumerate(seq):
        os.link(p, os.path.join(lst, f"{j:06d}.png"))
    saida = os.path.join(C.OUT, SAIDA) if not os.path.isabs(SAIDA) else SAIDA
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "60", "-i", os.path.join(lst, "%06d.png"),
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", saida], check=True)
    print(saida, f"{len(seq) / 60:.1f} s")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        sel = {int(x) for x in sys.argv[1].split(",")}
        shutil.rmtree(TMP, ignore_errors=True)
        _, q = simula(sel)
        d = os.path.join(C.OUT, "piloto")
        os.makedirs(d, exist_ok=True)
        for nome, p in q.items():
            shutil.copy(p, os.path.join(d, f"{nome}.png"))
        print(d, sorted(q))
    else:
        video()
