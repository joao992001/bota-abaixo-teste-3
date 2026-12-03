"""RC02 · M0b — CONCEITO NOVO DE ARTE dos robôs (reconstrução radical pedida pelo usuário em 2026-12-03: "a mudança é
mais radical… conceito de arte do personagem, que vai culminar na movimentação e combate mais fluido e articulado").
Direção: ref7_usuario_robo_blindado.jpg (robô BLINDADO de demolição) em papel e giz, com o boneco novo `rig_v2.py`
(segmentos + juntas de verdade + pernas e braços por cinemática inversa). Prancha: atual × proposto, juntas, 5 poses por
piloto, 4 cores; teste de movimento (corrida + marretada) a 60 fps e ¼.
Rodar: NODE_PATH=$(npm root -g) python3 art/src/rc02/m0b_conceito.py → art/out/rc02/m0b_conceito.png, m0b_movimento(_lento).mp4
"""
import math
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(__file__)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(HERE, "../robos"))
sys.path.insert(0, os.path.join(HERE, "../cenarios"))
import rig_v2 as rv  # noqa: E402
import elenco as el  # noqa: E402
import f2_prancha as fp  # noqa: E402
from papel import rough  # noqa: E402
from svg import doc, queue, render_all  # noqa: E402

ROOT = os.path.abspath(os.path.join(HERE, "../../.."))
OUT = os.path.join(ROOT, "art/out/rc02")
SRC = os.path.join(HERE, "svg")
INK = "#2a1a2e"
CORES = ["#4f86d9", "#5cc45c", "#f06aa8", "#f2c84b"]

# ------------------------------------------------------------------ poses-chave (chão em y=0, frente = +x)
POSES = {
    "marretao": {
        "parado": dict(bacia=(0, -64), incl=8, peito=4, cabeca=-4, pes=[(-16, 0), (16, 0)], ferr=(26, -84, -66)),
        "corrida": dict(bacia=(4, -62), incl=22, peito=4, cabeca=-14, pes=[(-30, -14), (28, 0)], pe_ang=[-30, 0], ferr=(30, -82, -40), expr="raiva"),
        "salto": dict(bacia=(0, -84), incl=4, peito=-4, cabeca=-6, pes=[(-14, -30), (18, -40)], pe_ang=[20, 10], ferr=(0, -110, -120)),
        "pesado_preparo": dict(bacia=(-6, -56), incl=-14, peito=-10, cabeca=10, pes=[(-26, 0), (18, 0)], ferr=(-12, -112, -150), expr="raiva"),
        "pesado_contato": dict(bacia=(14, -52), incl=34, peito=10, cabeca=-16, pes=[(-22, 0), (40, 0)], ferr=(44, -60, 50), expr="raiva"),
        "arremessado": dict(bacia=(0, -70), incl=-30, peito=-14, cabeca=18, pes=[(-30, -24), (6, -34)], pe_ang=[-30, -40], ferr=(-20, -90, -200), expr="dor", giro=-35),
    },
    "guindaste": {
        "parado": dict(bacia=(0, -82), incl=4, peito=0, cabeca=0, pes=[(-12, 0), (12, 0)], ferr=(22, -96, -70)),
        "corrida": dict(bacia=(6, -78), incl=18, peito=0, cabeca=-10, pes=[(-34, -12), (30, 0)], pe_ang=[-30, 0], ferr=(24, -92, -40), expr="raiva"),
        "salto": dict(bacia=(0, -100), incl=0, peito=-4, cabeca=-4, pes=[(-12, -34), (16, -44)], pe_ang=[20, 10], ferr=(10, -120, -80)),
        "estocada": dict(bacia=(18, -72), incl=26, peito=6, cabeca=-8, pes=[(-26, 0), (46, 0)], ferr=(52, -92, -4), expr="raiva"),
        "gancho_puxa": dict(bacia=(-10, -74), incl=-20, peito=-8, cabeca=8, pes=[(-38, 0), (10, 0)], pe_ang=[0, -10], ferr=(8, -100, -24), expr="raiva"),
        "arremessado": dict(bacia=(0, -84), incl=-30, peito=-10, cabeca=16, pes=[(-30, -30), (6, -40)], pe_ang=[-30, -40], ferr=(-10, -110, -160), expr="dor", giro=-35),
    },
}


def robo(cid, pose, cor, x, y, s):
    g = pose.get("giro", 0)
    by = pose["bacia"][1]
    return f'<g transform="translate({x:.1f},{y:.1f}) scale({s}) rotate({g} 0 {by})">{rv.desenha(cid, pose, cor)}</g>'


def tag(x, y, txt, size=16, cor=INK, anchor="middle"):
    return f'<text x="{x}" y="{y}" font-family="Fredoka" font-weight="700" font-size="{size}" fill="{cor}" text-anchor="{anchor}">{txt}</text>'


def seta(x0, y0, x1, y1, txt, lado="start"):
    return (f'<path d="M{x0},{y0} L{x1},{y1}" stroke="{INK}" stroke-width="2.5"/><circle cx="{x1}" cy="{y1}" r="4" fill="{INK}"/>'
            + tag(x0 + (6 if lado == "start" else -6), y0 + 5, txt, 15, INK, lado))


_CP = [0]


def painel(x, y, w, h, fundo="#cfeaf0"):
    """Fundo do quadro e ABRE o recorte (feche com fecha())."""
    _CP[0] += 1
    return (f'<clipPath id="pn{_CP[0]}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14"/></clipPath><g clip-path="url(#pn{_CP[0]})">'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="{fundo}"/><rect x="{x}" y="{y + h - 30}" width="{w}" height="30" fill="#d8c8a8"/>')


def fecha():
    return "</g>"


def juntas_explodidas(x, y, s):
    """Marretão desmontado: cada segmento separado e as juntas numeradas (o que gira no jogo)."""
    m = rv.MODELOS["marretao"]
    cor = CORES[0]
    o = ""
    # coluna central: cabeça, peito, bacia; à esquerda braço; à direita perna — tudo afastado
    o += f'<g transform="translate({x + 150},{y + 70}) scale({s})">{rv._cabeca(m, cor, 0, (0, 0), "normal")}</g>'
    o += f'<g transform="translate({x + 150},{y + 210}) scale({s})">{rv._peito(m, cor, (0, 0), 0)}</g>'
    o += f'<g transform="translate({x + 150},{y + 250}) scale({s})">' + rv._quad((-20, 0), (20, 0), 20, 20, "#3d4250", sombra=False) + "</g>"
    braco = rv._quad((0, 0), (0, 30), 19, 16, cor) + rv._junta((0, 0), 8) + rv._quad((0, 40), (0, 70), 19, 22, cor) + rv._junta((0, 40), 7) + rv._punho((0, 80), 90, m)
    o += f'<g transform="translate({x + 30},{y + 120}) scale({s})">{braco}{rv.ombreira(m, cor, (0, -6), 0, "01")}</g>'
    perna = rv._junta((0, 0), 9) + rv._quad((0, 0), (0, 30), 24, 19, cor) + rv._junta((0, 42), 8) + rv._quad((0, 42), (0, 72), 20, 17, cor) + rv._bota((0, 84), 0, m, cor)
    o += f'<g transform="translate({x + 280},{y + 120}) scale({s})">{perna}</g>'
    nums = [(x + 150, y + 112, "1 pescoço"), (x + 30, y + 112, "2 ombro"), (x + 30, y + 192, "3 cotovelo"), (x + 30, y + 250, "4 punho"),
            (x + 150, y + 262, "5 cintura"), (x + 280, y + 112, "6 quadril"), (x + 280, y + 186, "7 joelho"), (x + 280, y + 240, "8 tornozelo")]
    for i, (nx, ny, nome) in enumerate(nums):
        o += f'<circle cx="{nx + 30}" cy="{ny}" r="13" fill="#d42035"/>' + tag(nx + 30, ny + 5, str(i + 1), 14, "#ffffff") + tag(nx + 48, ny + 5, nome.split(" ", 1)[1], 13, INK, "start")
    return o


def prancha():
    PW, PH = 2400, 1980
    o = f'<rect width="{PW}" height="{PH}" fill="#f4ecdc"/>'
    o += f'<rect x="300" y="14" width="1800" height="70" rx="20" fill="#f2c84b" stroke="{INK}" stroke-width="5"/>' + tag(PW / 2, 62, "RC02 · CONCEITO NOVO DOS ROBÔS — BLINDADOS ARTICULADOS (PROPOSTA, A VALIDAR)", 32)
    o += tag(PW / 2, 112, "direção: ref7 (robô blindado de demolição) em papel e giz · corpo em segmentos com juntas de verdade · pernas e braços por cinemática inversa (pé planta, as duas mãos na ferramenta)", 17, "#5a4a5a")
    # 1 — ATUAL × PROPOSTO
    o += painel(40, 140, 1100, 560) + tag(300, 180, "ATUAL (no jogo)", 22, "#d42035") + tag(840, 180, "PROPOSTO", 22, "#2e9e4f")
    # mesma ALTURA DE JOGO para os dois (≈ 360 px aqui = ~95 px no jogo)
    o += f'<g transform="translate(190,670) scale(3.7)">{el.draw("marretao", el.POSES["marretao"]["parado"], CORES[0])}</g>'
    o += f'<g transform="translate(420,670) scale(3.7)">{el.draw("picareta", el.POSES["picareta"]["parado"], CORES[1])}</g>'
    o += f'<path d="M560,200 V680" stroke="{INK}" stroke-width="3" stroke-dasharray="10 8"/>'
    o += robo("marretao", POSES["marretao"]["parado"], CORES[0], 720, 670, 1.75)
    o += robo("guindaste", POSES["guindaste"]["parado"], CORES[1], 960, 670, 1.75)
    o += fecha()
    o += tag(40, 730, "Mesma altura no jogo. Atual: cabeça ≈ 60% da altura, membros finos, a pose é só mão + ângulo da ferramenta + inclinação.", 15, INK, "start")
    # 2 — juntas
    o += f'<rect x="1160" y="140" width="1200" height="560" rx="14" fill="#ffffff"/>' + tag(1760, 180, "O QUE MUDA POR DENTRO: 8 JUNTAS QUE GIRAM (e o dobro com o lado de trás)", 20)
    o += juntas_explodidas(1180, 200, 2.0)
    o += f'<g transform="translate(1600,200)">'
    lin = ["• Cada segmento é uma peça separada (placa na cor do jogador",
           "   sobre chassi cinza): nada de membro de borracha.",
           "• Pernas por cinemática inversa: o PÉ PLANTA no chão e o",
           "   quadril transfere o peso de uma perna para a outra.",
           "• Coluna, peito e cabeça giram separados (torção do golpe).",
           "• As DUAS mãos seguram a ferramenta (cotovelos dobram sozinhos).",
           "• Proporção heroica: cabeça ≈ 1/5 da altura (era ≈ 60%);",
           "   silhueta diferente por robô: Marretão largo e baixo,",
           "   Guindaste alto e magro com cabine e olhão-lente.",
           "• Papel e giz mantido: sem contorno, sombra de um lado,",
           "   textura de giz; perigo/faixas e olhos acesos legíveis."]
    for i, ln in enumerate(lin):
        o += tag(0, 40 + i * 30, ln, 17, INK, "start")
    o += "</g>"
    # 3 — 5 poses de cada piloto
    y = 740
    for cid, nome, lista in (("marretao", "MARRETÃO — amplitude e peso (largo, baixo, marreta enorme)", ["parado", "corrida", "salto", "pesado_preparo", "pesado_contato", "arremessado"]),
                             ("guindaste", "GUINDASTE — alcance e precisão (alto, magro, lança treliçada com gancho)", ["parado", "corrida", "salto", "estocada", "gancho_puxa", "arremessado"])):
        o += tag(40, y + 26, nome, 22, INK, "start")
        for i, pn in enumerate(lista):
            px = 40 + i * 385
            o += painel(px, y + 44, 370, 520 - 140)
            dxp = 60 if pn == "arremessado" else 0   # o corpo girado ocupa mais para a esquerda
            o += robo(cid, POSES[cid][pn], CORES[0] if cid == "marretao" else CORES[1], px + 170 + dxp, y + 44 + 380 - 50 - (40 if pn == "arremessado" else 0), 1.35) + fecha()
            o += tag(px + 185, y + 44 + 380 + 26, pn.replace("_", " "), 17)
        y += 480
    # 4 — 4 cores
    o += tag(40, y + 20, "4 JOGADORES (placas na cor; chassi, juntas e ferramenta iguais)", 20, INK, "start")
    for i, cor in enumerate(CORES):
        o += robo("marretao", POSES["marretao"]["parado"], cor, 120 + i * 200, y + 250, 0.95)
        o += robo("guindaste", POSES["guindaste"]["parado"], cor, 1100 + i * 200, y + 250, 0.95)
    svg = doc(PW, PH, f'<g filter="url(#rough)">{o}</g>', fp.fonte() + rough(seed=91, scale=0.5, freq=0.05))
    queue(svg, os.path.join(SRC, "m0b_conceito.svg"), os.path.join(OUT, "m0b_conceito.png"), PW, PH, 1)


# ------------------------------------------------------------------ teste de movimento (interpolação de poses do boneco novo)
def _mix(a, b, k):
    o = {}
    for key in ("incl", "peito", "cabeca", "giro"):
        o[key] = a.get(key, 0) + (b.get(key, 0) - a.get(key, 0)) * k
    o["bacia"] = tuple(a["bacia"][i] + (b["bacia"][i] - a["bacia"][i]) * k for i in range(2))
    o["pes"] = [tuple(a["pes"][j][i] + (b["pes"][j][i] - a["pes"][j][i]) * k for i in range(2)) for j in range(2)]
    pa, pb = a.get("pe_ang", [0, 0]), b.get("pe_ang", [0, 0])
    o["pe_ang"] = [pa[j] + (pb[j] - pa[j]) * k for j in range(2)]
    fa, fb = a["ferr"], b["ferr"]
    da = fb[2] - fa[2]
    o["ferr"] = (fa[0] + (fb[0] - fa[0]) * k, fa[1] + (fb[1] - fa[1]) * k, fa[2] + da * k)
    o["expr"] = (a if k < 0.5 else b).get("expr", "normal")
    return o


def _suave(k):
    return k * k * (3 - 2 * k)


def corrida(q, cid):
    """Ciclo de corrida por fase: pés em órbita (um apoia e empurra, o outro sobe e vem), bacia sobe/desce, braços balançam."""
    base = POSES[cid]["corrida"]
    ph = (q % 24) / 24 * 2 * math.pi
    pes = []
    for j in range(2):
        a = ph + (0 if j else math.pi)
        x = math.cos(a) * 30
        y = min(0.0, math.sin(a) * 22)
        pes.append((x + (4 if j else 0), y))
    p = dict(base)
    p["pes"] = pes
    p["pe_ang"] = [math.degrees(math.sin(ph)) * 0.4, math.degrees(math.sin(ph + math.pi)) * 0.4]
    p["bacia"] = (base["bacia"][0], base["bacia"][1] - abs(math.sin(ph)) * 6)
    f = base["ferr"]
    p["ferr"] = (f[0] + math.sin(ph) * 6, f[1] + abs(math.cos(ph)) * 4, f[2] + math.sin(ph) * 8)
    return p


SEQ_M = [(0, "parado"), (16, "pesado_preparo"), (24, "pesado_preparo"), (28, "pesado_contato"), (44, "pesado_contato"), (64, "parado")]
SEQ_G = [(0, "parado"), (6, "parado"), (12, "estocada"), (22, "estocada"), (30, "parado"), (40, "gancho_puxa"), (54, "parado")]


def golpe(q, cid, seq):
    for a, b in zip(seq, seq[1:]):
        if a[0] <= q <= b[0]:
            k = _suave((q - a[0]) / max(b[0] - a[0], 1))
            return _mix(POSES[cid][a[1]], POSES[cid][b[1]], k)
    return POSES[cid][seq[-1][1]]


def movimento():
    tmp = os.path.join(OUT, "_mov")
    if os.path.isdir(tmp):
        shutil.rmtree(tmp)
    os.makedirs(tmp)
    W, H = 960, 420
    n = 0
    trechos = [("MARRETÃO · CORRIDA (pé planta, peso troca de perna)", "marretao", lambda q: corrida(q, "marretao"), 48),
               ("MARRETÃO · MARRETADA (preparo · arranque · contato · volta)", "marretao", lambda q: golpe(q, "marretao", SEQ_M), 72),
               ("GUINDASTE · CORRIDA", "guindaste", lambda q: corrida(q, "guindaste"), 48),
               ("GUINDASTE · ESTOCADA + PUXÃO DO GANCHO", "guindaste", lambda q: golpe(q, "guindaste", SEQ_G), 64)]
    for titulo, cid, fn, qn in trechos:
        for q in range(qn):
            o = f'<rect width="{W}" height="{H}" fill="#f4ecdc"/>' + tag(W / 2, 36, titulo, 22) + tag(W / 2, 62, f"quadro {q} · 60 fps · boneco novo", 15, "#5a4a5a")
            o += painel(30, 80, W - 60, H - 100)
            o += robo(cid, fn(q), CORES[0] if cid == "marretao" else CORES[1], W / 2 - 40, H - 50, 1.2) + fecha()
            queue(doc(W, H, f'<g filter="url(#rough)">{o}</g>', fp.fonte() + rough(seed=91, scale=0.5, freq=0.05)),
                  os.path.join(tmp, f"f_{n:04d}.svg"), os.path.join(tmp, f"f_{n:04d}.png"), W, H, 1)
            n += 1
    return tmp


def main():
    os.makedirs(OUT, exist_ok=True)
    prancha()
    if os.environ.get("SO_PRANCHA"):
        print("rc02 m0b (só prancha):", render_all())
        return
    tmp = movimento()
    print("rc02 m0b:", render_all())
    for nome, fps in (("m0b_movimento.mp4", 60), ("m0b_movimento_lento.mp4", 15)):
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(fps), "-i", os.path.join(tmp, "f_%04d.png"),
                        "-pix_fmt", "yuv420p", os.path.join(OUT, nome)], check=True)
    shutil.rmtree(tmp)
    print("ok", os.path.join(OUT, "m0b_conceito.png"))


if __name__ == "__main__":
    main()
