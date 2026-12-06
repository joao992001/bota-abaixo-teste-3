"""RC02 · M0 — PRANCHA e ANIMATIC dos dois pilotos (PROPOSTA, não implementação): MARRETÃO (amplitude e peso) ×
GUINDASTE (alcance e precisão). Usa o mesmo desenho dos robôs do jogo (art/src/robos/elenco.py) com poses NOVAS por
batida: pose inicial → preparo → arranque/contato (área ATIVA por quadro, em vermelho) → reação do alvo → continuação →
recuperação. O animatic interpola as poses quadro a quadro (60 fps) para mostrar TEMPO e DESLOCAMENTO, não só a pose.
Rodar: NODE_PATH=$(npm root -g) python3 art/src/rc02/m0_pilotos.py → art/out/rc02/m0_pilotos.png, m0_animatic.mp4 (+ _lento)
"""
import base64
import math
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(HERE, "../robos"))
import elenco as el  # noqa: E402
from papel import rough  # noqa: E402
from svg import doc, queue, render_all  # noqa: E402

ROOT = os.path.abspath(os.path.join(HERE, "../../.."))
OUT = os.path.join(ROOT, "art/out/rc02")
SRC = os.path.join(HERE, "svg")
INK = "#2a1a2e"
VERM = "#d42035"
AZUL, VERDE = el.COLORS[0], el.COLORS[1]
PAR = dict(lean=10, feet=[(-11, 0), (11, 0)], tool=(12, -34, -60))
PAR_G = dict(lean=3, feet=[(-10, 0), (10, 0)], tool=(10, -22, -60))
DOR = dict(lean=-26, dy=6, feet=[(-14, 0), (6, 0)], tool=(-6, -30, -150), face="dor")

# ------------------------------------------------------------------ golpes: quadros-chave (q a 60 fps)
# cada chave: (q, pose do atacante, dx do atacante, alvo (x, y, giro, pose), área ativa ou None, rótulo da batida)
# área: ("arco", cx, cy, r, a0, a1) ou ("ret", x, y, w, h) em coordenadas do atacante (pé = 0,0; frente = +x)
GOLPES = {
    "marretao_pesado": dict(cid="marretao", alvo_cid="picareta", alvo_cor=VERDE, titulo="MARRETÃO · PESADO = ARCO POR CIMA",
        nota="varre de trás-alto até a frente-baixo (pega quem pula em cima); passo à frente; errar = cravada, aberto", chaves=[
        (0, PAR, 0, (74, 0, 0, PAR_G), None, "1 pose"),
        (14, dict(lean=-22, dy=9, feet=[(-18, 0), (12, 0)], tool=(-10, -48, -170), face="forca", head=12), -4, (74, 0, 0, PAR_G), None, "2 preparo (pode segurar)"),
        (20, dict(lean=0, dy=4, feet=[(-14, 0), (26, 0)], tool=(4, -62, -100), face="grito"), 8, (74, 0, 0, PAR_G), ("arco", 6, -58, 46, -150, -60), "3 arranque: ativo q20–25"),
        (24, dict(lean=32, dy=10, feet=[(-10, 0), (30, 0)], tool=(26, -32, 40), face="grito"), 14, (82, -4, -8, DOR), ("arco", 6, -58, 46, -60, 70), "4 contato (hitstop 6 q)"),
        (34, dict(lean=36, dy=10, feet=[(-8, 0), (30, 0)], tool=(30, -14, 98), face="grito"), 16, (118, -92, -40, DOR), None, "5 alvo voa ↗ (gira)"),
        (52, dict(lean=14, dy=5, feet=[(-2, 0), (26, 0)], tool=(26, -20, 60)), 16, (162, -46, -110, DOR), None, "6 recupera (q52 livre)"),
    ]),
    "marretao_leve": dict(cid="marretao", alvo_cid="picareta", alvo_cor=VERDE, titulo="MARRETÃO · LEVE = EMPURRÃO COM O CABO",
        nota="sem avanço automático; afasta o rival 60 px e cria espaço para o arco; corta o preparo do rival", chaves=[
        (0, PAR, 0, (70, 0, 0, PAR_G), None, "1 pose"),
        (3, dict(lean=-6, dy=3, feet=[(-12, 0), (12, 0)], tool=(2, -38, -90)), 0, (70, 0, 0, PAR_G), None, "2 preparo (3 q)"),
        (6, dict(lean=26, dy=4, feet=[(-12, 0), (20, 0)], tool=(30, -38, -8), face="ataque"), 4, (74, 0, -6, DOR), ("ret", 24, -50, 52, 26), "3 contato: ativo q4–7"),
        (12, dict(lean=22, dy=3, feet=[(-10, 0), (20, 0)], tool=(28, -36, -10)), 4, (132, 0, -10, DOR), None, "4 alvo empurrado →"),
        (18, PAR, 4, (136, 0, 0, PAR_G), None, "5 recupera (q16)"),
    ]),
    "guindaste_leve": dict(cid="picareta", alvo_cid="marretao", alvo_cor=AZUL, titulo="GUINDASTE · LEVE = ESTOCADA LONGA",
        nota="área fina na PONTA (ponto doce: mais empurrão na ponta); colado ao rival, quase não pega", chaves=[
        (0, PAR_G, 0, (128, 0, 0, PAR), None, "1 pose"),
        (4, dict(lean=-8, dy=2, feet=[(-14, 0), (10, 0)], tool=(-4, -26, -6)), -2, (128, 0, 0, PAR), None, "2 recolhe a lança"),
        (8, dict(lean=22, dy=4, feet=[(-17, 0), (24, 0)], tool=(28, -26, -2), face="ataque"), 6, (128, 0, 0, PAR), ("ret", 96, -40, 46, 22), "3 ativo q7–10 (ponta)"),
        (12, dict(lean=22, dy=4, feet=[(-17, 0), (24, 0)], tool=(28, -26, -2)), 6, (170, -6, -14, DOR), None, "4 alvo empurrado →"),
        (24, PAR_G, 6, (180, 0, 0, PAR), None, "5 recupera (q22)"),
    ]),
    "guindaste_pesado": dict(cid="picareta", alvo_cid="marretao", alvo_cor=AZUL, titulo="GUINDASTE · PESADO = GANCHO QUE PUXA",
        nota="lança o gancho longe; enganchou → PUXA o rival para perto/para fora da plataforma; errou → recolhe devagar", chaves=[
        (0, PAR_G, 0, (230, 0, 0, PAR), None, "1 pose"),
        (12, dict(lean=-12, dy=4, feet=[(-14, 0), (10, 0)], tool=(2, -44, -120), face="forca", head=-10), 0, (230, 0, 0, PAR), None, "2 preparo (gira o gancho)"),
        (18, dict(lean=18, dy=4, feet=[(-16, 0), (20, 0)], tool=(24, -30, -10), face="grito", gancho=(226, -40)), 4, (230, 0, 0, PAR), ("ret", 200, -60, 50, 50), "3 gancho voa: ativo q16–21"),
        (24, dict(lean=18, dy=4, feet=[(-16, 0), (20, 0)], tool=(24, -30, -10), face="grito", gancho=(224, -44)), 4, (226, -4, -8, DOR), None, "4 enganchou!"),
        (36, dict(lean=-18, dy=6, feet=[(-24, 0), (8, 0)], tool=(0, -34, -40), face="forca", gancho=(90, -40)), -6, (90, -10, 12, DOR), None, "5 PUXA ← (para perto)"),
        (50, PAR_G, -6, (70, 0, 0, PAR), None, "6 recupera; rival colado e aberto"),
    ]),
}


def _lerp(a, b, k):
    return a + (b - a) * k


def _pose_mix(p0, p1, k):
    """Mistura duas poses (pés, inclinação, quadril, ferramenta, gancho); expressão da mais próxima."""
    out = {}
    for key in ("lean", "dy", "dx", "head"):
        out[key] = _lerp(p0.get(key, 0), p1.get(key, 0), k)
    out["feet"] = [(_lerp(p0["feet"][i][0], p1["feet"][i][0], k), _lerp(p0["feet"][i][1], p1["feet"][i][1], k)) for i in range(2)]
    t0, t1 = p0["tool"], p1["tool"]
    da = ((t1[2] - t0[2] + 180) % 360) - 180   # caminho curto do ângulo
    if p1["tool"][2] - p0["tool"][2] > 150:      # arco por cima: força o caminho longo (de trás para a frente)
        da = t1[2] - t0[2]
    out["tool"] = (_lerp(t0[0], t1[0], k), _lerp(t0[1], t1[1], k), t0[2] + da * k)
    g0, g1 = p0.get("gancho"), p1.get("gancho")
    if g0 or g1:
        g0 = g0 or (t0[0] + 70, t0[1] + 10)
        g1 = g1 or (t1[0] + 70, t1[1] + 10)
        out["gancho"] = (_lerp(g0[0], g1[0], k), _lerp(g0[1], g1[1], k))
    out["face"] = (p0 if k < 0.5 else p1).get("face", "")
    return out


def _ease(k):
    return k * k * (3 - 2 * k)


def estado(g, q):
    """Estado interpolado do golpe no quadro q: pose, dx do atacante, alvo e área ativa."""
    ch = g["chaves"]
    if q <= ch[0][0]:
        c = ch[0]
        return c[1], c[2], c[3], c[4]
    for a, b in zip(ch, ch[1:]):
        if a[0] <= q <= b[0]:
            k = _ease((q - a[0]) / max(b[0] - a[0], 1))
            ta, tb = a[3], b[3]
            alvo = (_lerp(ta[0], tb[0], k), _lerp(ta[1], tb[1], k), _lerp(ta[2], tb[2], k), ta[3] if k < 0.5 else tb[3])
            area = b[4] if q == b[0] else a[4]   # na batida exata vale a área dela; entre batidas, a da anterior
            return _pose_mix(a[1], b[1], k), _lerp(a[2], b[2], k), alvo, area
    c = ch[-1]
    return c[1], c[2], c[3], c[4]


def area_svg(area, x0, y0, s):
    if not area:
        return ""
    if area[0] == "arco":
        _, cx, cy, r, a0, a1 = area
        cx, cy = x0 + cx * s, y0 + cy * s
        pts = [(cx, cy)] + [(cx + math.cos(math.radians(a0 + (a1 - a0) * i / 12)) * r * s * 1.25,
                             cy + math.sin(math.radians(a0 + (a1 - a0) * i / 12)) * r * s * 1.25) for i in range(13)]
        d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts) + " Z"
        return f'<path d="{d}" fill="{VERM}" fill-opacity="0.28" stroke="{VERM}" stroke-width="3"/>'
    _, x, y, w, h = area
    return f'<rect x="{x0 + x * s}" y="{y0 + y * s}" width="{w * s}" height="{h * s}" fill="{VERM}" fill-opacity="0.28" stroke="{VERM}" stroke-width="3"/>'


def robo(cid, pose, cor, x, y, s, rot=0, flip=False):
    p = {k: v for k, v in pose.items() if k != "gancho"}
    sx = -s if flip else s
    o = f'<g transform="translate({x:.1f},{y:.1f}) rotate({rot:.1f} 0 -30) scale({sx},{s})">{el.draw(cid, p, cor)}</g>'
    if pose.get("gancho"):   # gancho do Guindaste lançado: cabo da ponta da lança até o gancho
        tx, ty, ta = pose["tool"]
        ponta = (tx + math.cos(math.radians(ta)) * 58, ty + math.sin(math.radians(ta)) * 58)
        gx, gy = pose["gancho"]
        o += f'<path d="M{x + ponta[0] * s:.1f},{y + ponta[1] * s:.1f} L{x + gx * s:.1f},{y + gy * s:.1f}" stroke="#5a5f6a" stroke-width="{2.2 * s:.1f}" stroke-dasharray="{5 * s:.0f} {3 * s:.0f}"/>'
        o += f'<path d="M{x + gx * s:.1f},{y + gy * s:.1f} q0,{9 * s:.1f} {7 * s:.1f},{9 * s:.1f} q6,0 6,{-6 * s:.1f}" stroke="#6b7280" stroke-width="{3.2 * s:.1f}" fill="none" stroke-linecap="round"/>'
    return o


_CLIP = [0]


def escala(g, w):
    """Escala do quadro para caber atacante + alvo (o gancho do Guindaste vai longe)."""
    ch = g["chaves"][:3]   # só até o contato: depois o alvo pode sair voando do quadro
    mx = max(max(c[3][0] for c in ch), max(c[1].get("gancho", (0, 0))[0] for c in ch))
    return max(0.8, min(1.3, (w - 90) / (mx + 60)))


def quadro_golpe(g, q, x0, y0, s, w, h, rot_alvo=True, mostra_area=True):
    pose, dx, alvo, area = estado(g, q)
    s = min(s, escala(g, w))
    _CLIP[0] += 1
    cid = f"cq{_CLIP[0]}"
    o = f'<clipPath id="{cid}"><rect x="{x0}" y="{y0}" width="{w}" height="{h}" rx="10"/></clipPath><g clip-path="url(#{cid})">'
    o += f'<rect x="{x0}" y="{y0}" width="{w}" height="{h}" rx="10" fill="#cfeaf0"/>'
    chao = y0 + h - 26
    o += f'<rect x="{x0}" y="{chao}" width="{w}" height="26" fill="#d8c8a8"/>'
    ax = x0 + 50 + dx * s
    if mostra_area:
        o += area_svg(area, ax, chao, s)
    o += robo(g["alvo_cid"], alvo[3], g["alvo_cor"], ax + alvo[0] * s, chao + alvo[1] * s, s, alvo[2] if rot_alvo else 0, flip=True)
    o += robo(g["cid"], pose, AZUL if g["cid"] == "marretao" else VERDE, ax, chao, s)
    return o + "</g>"


def tag(x, y, txt, size=15, cor=INK, anchor="middle"):
    return f'<text x="{x}" y="{y}" font-family="Fredoka" font-weight="700" font-size="{size}" fill="{cor}" text-anchor="{anchor}">{txt}</text>'


def atual_png(base):
    """Recorta 4 quadros da folha da linha de base (2 linhas de 2) para caber maior na prancha."""
    from PIL import Image
    im = Image.open(os.path.join(OUT, base)).convert("RGB")
    fw = 268
    idx = [0, 2, 3, 4] if "pesado" in base else [0, 1, 2, 5]
    fh = min(im.height, 162)   # só a imagem (sem a faixa do rótulo)
    out = Image.new("RGB", (2 * fw, 2 * fh), (255, 255, 255))
    for i, k in enumerate(idx):
        out.paste(im.crop((k * fw, 0, k * fw + 260, fh)), ((i % 2) * fw, (i // 2) * fh))
    path = os.path.join(OUT, "_atual_" + base)
    out.save(path)
    return path


def img_b64(path, x, y, w, h):
    with open(path, "rb") as f:
        b = base64.b64encode(f.read()).decode()
    return f'<image x="{x}" y="{y}" width="{w}" height="{h}" preserveAspectRatio="xMidYMid meet" href="data:image/png;base64,{b}"/>'


def linha_tempo(g, x, y, w):
    """Barra de quadros: preparo (amarelo) · ativo (vermelho) · recuperação (cinza)."""
    ch = g["chaves"]
    fim = ch[-1][0]
    ativos = [c[0] for c in ch if c[4]]
    a0 = min(ativos) - 2 if ativos else 0
    a1 = max(ativos) + 2 if ativos else 0
    k = w / fim
    o = f'<rect x="{x}" y="{y}" width="{a0 * k:.1f}" height="14" fill="#f2c84b"/>'
    o += f'<rect x="{x + a0 * k:.1f}" y="{y}" width="{(a1 - a0) * k:.1f}" height="14" fill="{VERM}"/>'
    o += f'<rect x="{x + a1 * k:.1f}" y="{y}" width="{(fim - a1) * k:.1f}" height="14" fill="#9aa3ad"/>'
    o += tag(x, y + 32, f"preparo q0–{a0}", 13, INK, "start") + tag(x + (a0 + a1) / 2 * k, y + 32, f"ATIVO q{a0}–{a1}", 13, VERM)
    o += tag(x + w, y + 32, f"livre q{fim}", 13, INK, "end")
    return o


PILOTOS = [
    ("MARRETÃO — AMPLITUDE E PESO", "“Controla o espaço com arcos largos e arremessa.” Forte: borda, antiaéreo, punir aproximação. Fraco: quem cutuca de longe e espera o erro.",
     ["marretao_pesado", "marretao_leve"], "base_pesado.png"),
    ("GUINDASTE — ALCANCE E PRECISÃO", "“Ganha na distância certa e puxa o rival para o erro.” Forte: interceptar salto, negar aproximação, tirar da borda. Fraco: briga colada.",
     ["guindaste_leve", "guindaste_pesado"], "base_guindaste.png"),
]


def prancha():
    PW, PH = 2400, 2140
    o = f'<rect width="{PW}" height="{PH}" fill="#f4ecdc"/>'
    o += f'<rect x="300" y="14" width="1800" height="70" rx="20" fill="#f2c84b" stroke="{INK}" stroke-width="5"/>' + tag(PW / 2, 62, "RC02 · M0 — PILOTOS: MARRETÃO × GUINDASTE (PROPOSTA, A VALIDAR)", 34)
    y = 110
    for nome, frase, golpes, base in PILOTOS:
        o += tag(40, y + 30, nome, 28, INK, "start")
        meio = frase.find(" Forte:")
        o += tag(40, y + 54, frase[:meio], 16, "#5a4a5a", "start") + tag(40, y + 74, frase[meio + 1:], 15, "#5a4a5a", "start")
        # silhueta + 5 poses-chave (parado, corrida, salto, esquiva, dano) e o ATUAL do jogo
        cid = golpes[0].split("_")[0]
        cidm = "picareta" if cid == "guindaste" else "marretao"
        cor = AZUL if cidm == "marretao" else VERDE
        base_p = el.POSES[cidm]
        poses5 = [("parado", base_p["parado"]),
                  ("corrida", dict(lean=22, dy=3, feet=[(-20, -6), (16, 0)], tool=base_p["parado"]["tool"])),
                  ("salto", dict(lean=6, dy=-10, feet=[(-10, -14), (12, -18)], tool=base_p["parado"]["tool"])),
                  ("esquiva", base_p["esquiva"]), ("dano", DOR)]
        for i, (nm, pz) in enumerate(poses5):
            px = 60 + i * 150
            o += f'<rect x="{px - 60}" y="{y + 76}" width="140" height="170" rx="10" fill="#ffffff"/>'
            o += robo(cidm, pz, cor if nm != "dano" else cor, px + 10, y + 226, 1.35)
            o += tag(px + 10, y + 268, nm, 14)
        o += f'<rect x="20" y="{y + 290}" width="760" height="330" rx="12" fill="#ffffff"/>' + tag(400, y + 316, "ATUAL NO JOGO (quadros reais, mesmos números para os dois)", 16, VERM)
        o += img_b64(atual_png(base), 30, y + 330, 740, 280)
        # storyboards dos 2 golpes
        for j, gk in enumerate(golpes):
            g = GOLPES[gk]
            gx, gy = 800, y + 70 + j * 470
            o += tag(gx, gy, g["titulo"], 20, INK, "start") + tag(gx, gy + 24, g["nota"], 14, "#5a4a5a", "start")
            for i, c in enumerate(g["chaves"]):
                qx = gx + i * 262
                o += quadro_golpe(g, c[0], qx, gy + 40, 1.25, 250, 300)
                o += tag(qx + 125, gy + 362, f"q{c[0]} · {c[5]}", 13)
            o += linha_tempo(g, gx, gy + 386, min(len(g["chaves"]) * 262 - 12, 1560))
        y += 1010
    o += tag(PW / 2, PH - 16, "Vermelho = área de acerto ATIVA (varre o arco/ponta desenhados, vários quadros). Animatic: art/out/rc02/m0_animatic.mp4 (60 fps) e _lento (¼).", 17, "#5a4a5a")
    svg = doc(PW, PH, f'<g filter="url(#rough)">{o}</g>', el_fonte() + rough(seed=81, scale=0.6, freq=0.05))
    queue(svg, os.path.join(SRC, "m0_pilotos.svg"), os.path.join(OUT, "m0_pilotos.png"), PW, PH, 1)


def el_fonte():
    sys.path.insert(0, os.path.join(HERE, "../cenarios"))
    import f2_prancha as fp
    return fp.fonte()


def animatic():
    """Cada golpe quadro a quadro (60 fps), com a área ativa; depois junta em vídeo normal e ¼ da velocidade."""
    tmp = os.path.join(OUT, "_anim")
    if os.path.isdir(tmp):
        shutil.rmtree(tmp)
    os.makedirs(tmp)
    W, H = 960, 400
    n = 0
    for gk in ["marretao_pesado", "marretao_leve", "guindaste_leve", "guindaste_pesado"]:
        g = GOLPES[gk]
        fim = g["chaves"][-1][0] + 16
        for q in range(fim):
            o = f'<rect width="{W}" height="{H}" fill="#f4ecdc"/>' + tag(W / 2, 40, g["titulo"], 24) + tag(W / 2, 70, f"quadro {q} (60 fps)", 16, "#5a4a5a")
            o += quadro_golpe(g, min(q, g["chaves"][-1][0]), 40, 90, 1.7, W - 80, 290)
            svg = doc(W, H, f'<g filter="url(#rough)">{o}</g>', el_fonte() + rough(seed=81, scale=0.6, freq=0.05))
            queue(svg, os.path.join(tmp, f"f_{n:04d}.svg"), os.path.join(tmp, f"f_{n:04d}.png"), W, H, 1)
            n += 1
        for _ in range(20):   # pausa entre golpes
            queue(svg, os.path.join(tmp, f"f_{n:04d}.svg"), os.path.join(tmp, f"f_{n:04d}.png"), W, H, 1)
            n += 1
    return tmp


def main():
    os.makedirs(OUT, exist_ok=True)
    prancha()
    tmp = animatic()
    print("rc02 m0:", render_all())
    for nome, fps in (("m0_animatic.mp4", 60), ("m0_animatic_lento.mp4", 15)):
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(fps), "-i", os.path.join(tmp, "f_%04d.png"),
                        "-pix_fmt", "yuv420p", "-vf", "scale=960:400", os.path.join(OUT, nome)], check=True)
    shutil.rmtree(tmp)
    print("ok", os.path.join(OUT, "m0_pilotos.png"))


if __name__ == "__main__":
    main()
