"""Diagnóstico do piloto: tira de ticks seguidos da Rosa + trilha de arcos + gráfico de quando cada junta se mexe.

Uso: python3 docs/revisoes/piloto_animacao/diagnostico.py [saida.png]
     T0/T1 = ticks (padrão 34–72) · SEM_ATUA=1 = só a coreografia · ROTULO = texto no título
"""
import math
import os
import sys
import tempfile

R = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../art/src/personagens"))
sys.path.insert(0, R)
sys.path.insert(0, os.path.join(R, ".."))
import animatic as AN  # noqa: E402
import atuacao as AT  # noqa: E402
import capivara as C  # noqa: E402
import piloto as P  # noqa: E402
from svg import doc, queue, render_all  # noqa: E402

T0, T1 = int(os.environ.get("T0", 34)), int(os.environ.get("T1", 72))
SAIDA = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "diagnostico.png"))
ROTULO = os.environ.get("ROTULO", "")
ATUA = os.environ.get("SEM_ATUA") != "1"


def coleta():
    cena = AN.cenas()[0]
    cena.tracos = []
    out = []
    while cena.t < T1:
        cena.passo()
        if ATUA:
            AT.atua(cena)
        f = cena.L_("Rosa")
        if cena.t >= T0:
            fase = cena.fase_(f) if f.golpe else None
            out.append({"t": cena.t, "pose": dict(getattr(f, "pose_vis", None) or f.pose), "x": f.x, "face": f.face,
                        "golpe": f.golpe, "gt": f.gt - 1, "fase": fase, "cong": f.congela})
    return out


def juntas(p):
    sq = p.get("sq", 1.0)
    sx, sy = 1 / sq ** 0.5, sq ** 0.5
    lean = p.get("lean", 0)
    hip = (p.get("dx", 0), -C.RIG["hip_h"] + p.get("dy", 0))
    B = C.curva_fn(p.get("curva", 0)) or (lambda q: q)
    T = lambda q: C.add(C.rot((B(q)[0] * sx, B(q)[1] * sy), lean), hip)  # noqa: E731
    G, A = p["tool"][:2], p["tool"][2]
    grips = [C.add(G, C.rot(g, A)) for g in C.GRIPS]
    a, b = C.RIG["arm"][:2]
    om = p.get("ombro") or (0, 0)
    sh = T(C.add(C.RIG["sh_f"], om))
    el, mao = C.ik(sh, grips[0], a, b, lambda q: q[1] - q[0] * 0.3)
    neck = T(C.add(C.RIG["neck"], p.get("pescoco") or (0, 0)))
    hang = lean + p.get("curva", 0) + p.get("head", 0)
    hc = C.add(neck, C.rot(C.RIG["head_c"], hang))
    return {"quadril": hip, "peito": T((4, -24)), "ombro": sh, "cotovelo": el, "mao": mao, "cabeca": hc,
            "ferro": C.add(G, C.rot((37, 0), A)),
            "ang": {"quadril": lean, "peito": lean + p.get("curva", 0), "cabeca": hang,
                    "braco": math.degrees(math.atan2(el[1] - sh[1], el[0] - sh[0])), "marreta": A}}


def main():
    dados = coleta()
    for d in dados:
        d["J"] = juntas(d["pose"])
    n = len(dados)
    cols = 13
    cw, ch = 146, 176
    k = 1.45
    W = cols * cw + 40
    linhas = (n + cols - 1) // cols
    top = 70
    body = [f'<rect width="{W}" height="2000" fill="#f4efe6"/>',
            f'<text x="20" y="44" font-family="Fredoka" font-size="34" fill="#2a1a2e">Rosa, ticks {T0}–{T1} '
            f'({"com" if ATUA else "sem"} atuação): Cutucão → Batida → Revés, um desenho por tick {ROTULO}</text>']
    corf = {"prep": "#e9a23b", "ativo": "#d9433b", "segura": "#8e44ad", "volta": "#3b7dd8", None: "#b9b0a2"}
    for i, d in enumerate(dados):
        cx, cy = 20 + (i % cols) * cw, top + (i // cols) * ch
        body.append(f'<rect x="{cx + 2}" y="{cy}" width="{cw - 4}" height="{ch - 8}" fill="#ffffff" stroke="#ddd3c3"/>')
        body.append(f'<rect x="{cx + 2}" y="{cy + ch - 14}" width="{cw - 4}" height="6" fill="{corf[d["fase"]]}"/>')
        nome = (AN.G[d["golpe"]]["nome"][:6] + f' {d["gt"]}') if d["golpe"] else ""
        body.append(f'<text x="{cx + 8}" y="{cy + 18}" font-family="Fredoka" font-size="15" fill="#2a1a2e">t{d["t"]}'
                    f'{" ❄" if d["cong"] else ""}</text><text x="{cx + cw - 8}" y="{cy + 18}" text-anchor="end" '
                    f'font-family="Fredoka" font-size="13" fill="#6d675f">{nome}</text>')
        gy = cy + ch - 26
        body.append(f'<line x1="{cx + 6}" y1="{gy}" x2="{cx + cw - 6}" y2="{gy}" stroke="#c9b48f" stroke-width="2"/>')
        body.append(P.corpo(d["pose"], C.PLAYER[2], cx + cw * 0.42, gy, k, 1))
    # trilha de arcos: todos os ticks sobrepostos (posição no mundo, relativa ao início)
    ay = top + linhas * ch + 30
    aw, ah = W * 0.5 - 30, 520
    body.append(f'<rect x="20" y="{ay}" width="{aw}" height="{ah}" fill="#ffffff" stroke="#ddd3c3"/>')
    body.append(f'<text x="34" y="{ay + 30}" font-family="Fredoka" font-size="20" fill="#2a1a2e">Trilha (1 ponto por tick, '
                f'mundo): marreta · mão · cabeça · peito · quadril</text>')
    ka = 2.6
    x0 = dados[0]["x"]
    ox, oy = 20 + aw * 0.3, ay + ah - 40
    body.append(f'<line x1="30" y1="{oy}" x2="{20 + aw - 10}" y2="{oy}" stroke="#c9b48f" stroke-width="2"/>')
    trilhas = [("ferro", "#5d6470"), ("mao", "#a4724a"), ("cabeca", "#f06aa8"), ("peito", "#8e44ad"), ("quadril", "#3b7dd8")]
    for nome, cor in trilhas:
        pts = []
        for d in dados:
            jx, jy = d["J"][nome]
            fl = d["pose"].get("flip", 1.0)                       # corpo virando: o desenho estreita/espelha
            jx *= math.copysign(max(0.55, abs(fl)), fl)
            wx = d["x"] - x0 + d["face"] * jx
            pts.append((ox + wx * ka, oy + jy * ka))
        body.append('<polyline points="' + " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
                    + f'" fill="none" stroke="{cor}" stroke-width="2" opacity="0.7"/>')
        for (x, y), d in zip(pts, dados):
            body.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.6" fill="{corf[d["fase"]]}" stroke="{cor}" stroke-width="1.2"/>')
    # gráfico: quanto cada junta gira por tick
    gx0 = 20 + aw + 30
    gw = W - gx0 - 20
    body.append(f'<rect x="{gx0}" y="{ay}" width="{gw}" height="{ah}" fill="#ffffff" stroke="#ddd3c3"/>')
    body.append(f'<text x="{gx0 + 14}" y="{ay + 30}" font-family="Fredoka" font-size="20" fill="#2a1a2e">Quanto cada junta '
                f'gira por tick (graus) — quebra em sequência = picos em ticks diferentes</text>')
    partes = ["quadril", "peito", "cabeca", "braco", "marreta"]
    rh = (ah - 60) / len(partes)
    sx_ = (gw - 120) / (n - 1)
    for j, pt in enumerate(partes):
        by = ay + 50 + (j + 1) * rh - 10
        body.append(f'<text x="{gx0 + 10}" y="{by - 6}" font-family="Fredoka" font-size="15" fill="#2a1a2e">{pt}</text>')
        body.append(f'<line x1="{gx0 + 100}" y1="{by}" x2="{gx0 + gw - 10}" y2="{by}" stroke="#ddd3c3"/>')
        vals = [0.0]
        for i in range(1, n):
            a0, a1 = dados[i - 1]["J"]["ang"][pt], dados[i]["J"]["ang"][pt]
            dlt = (a1 - a0 + 180) % 360 - 180
            vals.append(abs(dlt))
        mx = 60.0 if pt == "marreta" or pt == "braco" else 20.0
        for i, v in enumerate(vals):
            x = gx0 + 100 + i * sx_
            hgt = min(1.0, v / mx) * (rh - 22)
            body.append(f'<rect x="{x - 3:.1f}" y="{by - hgt:.1f}" width="6" height="{hgt:.1f}" fill="{corf[dados[i]["fase"]]}"/>')
        body.append(f'<text x="{gx0 + gw - 12}" y="{by - rh + 30}" text-anchor="end" font-family="Fredoka" font-size="11" '
                    f'fill="#6d675f">escala {mx:.0f}°</text>')
    for i, d in enumerate(dados):
        if i % 2 == 0:
            body.append(f'<text x="{gx0 + 100 + i * sx_:.1f}" y="{ay + ah - 6}" text-anchor="middle" font-family="Fredoka" '
                        f'font-size="10" fill="#6d675f">{d["t"]}</text>')
    H = ay + ah + 20
    svg = doc(W, H, "".join(body), P.defs())
    queue(svg, os.path.join(tempfile.gettempdir(), "diagnostico_piloto.svg"), SAIDA, W, H, 1)   # o SVG (~25 MB) não fica no repo
    render_all()
    print(SAIDA, W, H)
    # números para o relatório
    for d in dados:
        a = d["J"]["ang"]
        print(d["t"], (AN.G[d["golpe"]]["nome"][:6] + str(d["gt"])) if d["golpe"] else "-", d["fase"],
              " ".join(f"{k}={a[k]:6.1f}" for k in ("quadril", "peito", "cabeca", "braco", "marreta")),
              f'pes={[(round(q[0]), round(q[1])) for q in d["pose"]["feet"]]}')


main()
