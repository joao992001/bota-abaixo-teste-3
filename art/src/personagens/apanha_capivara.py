"""Ação 6 do processo do movimento: a capivara APANHA e VOA (proposta para aprovação, 2026-12-17).

Hoje, quem apanha fica numa pose só ("apanha": inclinada para trás) e, se voa, vira uma bola girando ("encolhe").
Proposta, com o corpo inteiro e cartoon (como a coreografia aprovada):
  leve      APANHA DE LEVE (Cutucão, Batida): a cabeça vai para trás com o tranco, o capacete pula, o pé da frente
            sai do chão; recua, o capacete cai de volta (tum), cambaleia e no fim sacode a cabeça.
  rasteira  PERDE O PÉ (Rasteira, Roda): os pés saem pela frente, cai sentada, fica tonta e levanta apoiada na marreta.
  voa       VOA (Revés, Emenda, Marretada, Aríete, Gancho): dobra em volta da pancada; sai esticada com braços, pernas,
            marreta e capacete ficando para trás; rápida = cambalhota encolhida; devagar (no alto) = estrela com os
            braços rodando; quando volta o controle, uma pirueta e fica em pé no ar; pousa de mau jeito e se ajeita.
  amassa    AMASSA E QUICA (Meteoro, Pilão: de cima): achata como panqueca, o capacete afunda nos olhos, quica
            esticada e sobe girando.
Os ticks são de 1/60 s contados do acerto (os primeiros ficam na congelada do acerto, tremendo). Quem apanha não
estica com o ritmo dos golpes: é o tempo do jogo (atordoar e sem-controle já vêm dos números de cada golpe).

Uso: python3 art/src/personagens/apanha_capivara.py → art/out/arena/apanha_prancha.png
     python3 art/src/personagens/apanha_capivara.py rig → data/arena_teste/capivara_apanha_rig.json (o jogo;
     aprovado em 2026-12-17)
"""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import capivara as C  # noqa: E402
import combo_capivara as CC  # noqa: E402
import corpo_capivara as CB  # noqa: E402
import piloto as P  # noqa: E402
import visual as V  # noqa: E402

ROOT = C.ROOT
Q, Qc = CC.Q, CC.Qc
CENTRO = (0.0, -34.0)          # centro do giro do corpo (o mesmo da esquiva no ar)


def A(lean, dx, dy, sq, curva, hang, feet, face, ear, spin=0.0, **kw):
    """Uma pose de quem apanha: Q + o giro do corpo inteiro (spin, graus; + = horário) em volta de CENTRO."""
    p = Q(lean, dx, dy, sq, curva, hang, feet, face, ear, **kw)
    p["spin"] = spin
    p["spin_c"] = CENTRO
    return p


# ---------------------------------------------------------------- APANHA DE LEVE (preso no chão)
def leve():
    return [
        # 0 IMPACTO (na congelada, tremendo): a cabeça vai para trás, o capacete pula, o pé da frente sai do chão
        A(-20, -3, 3, 0.86, -10, -38, [(-11, 0, 0), (9, -6, 20)], "apanha", 34, mao=(-6, -12), a=-115,
          solta=(-16, -6), tool_back=True, helmet_dy=-8, ombro=(-2, 0), pescoco=(-2, 0)),
        # 1 RECUA: o tranco empurra o corpo para trás; o capacete ainda no ar; orelhas para a frente
        A(-28, -6, 1, 1.05, -14, -42, [(-14, 0, -5), (10, -11, 30)], "apanha", 40, mao=(-10, -15), a=-150,
          solta=(-18, -12), tool_back=True, helmet_dy=-11, ombro=(-3, -1), pescoco=(-2, 0)),
        # 2 o máximo para trás; a marreta passa por trás
        A(-30, -7, 2, 1.0, -16, -34, [(-15, 0, -5), (9, -8, 22)], "apanha", 24, mao=(-12, -10), a=-178,
          solta=(-16, -14), tool_back=True, helmet_dy=-6, ombro=(-3, 0)),
        # 3 o pé volta ao chão e o capacete cai de volta na cabeça (TUM): o corpo amassa
        A(-18, -5, 5, 0.88, -10, -20, [(-14, 0, 0), (6, 0, 0)], "apanha", -10, mao=(-6, 4), a=118,
          solta=(-10, 6), helmet_dy=3, pescoco=(0, 1)),
        # 4 CAMBALEIA (vai e volta enquanto está presa): a marreta pendurada, a mão solta balança
        A(-14, -4, 3, 0.95, -6, -10, [(-13, 0, 0), (7, 0, 0)], "apanha", -4, mao=(-2, 6), a=100, solta=(-8, 8)),
        A(-6, -3, 2, 0.98, -2, 4, [(-13, 0, 0), (7, 0, 0)], "apanha", 10, mao=(2, 6), a=94, solta=(-2, 10)),
        # 6–8 SACODE a cabeça (os últimos ticks presa): a cabeça vai de um lado para o outro, as orelhas batem
        A(-2, -2, 2, 1.0, 0, 16, [(-12, 0, 0), (8, 0, 0)], "fecha", 22, mao=(6, 4), a=70, solta=(-4, 8)),
        A(-2, -2, 2, 1.0, 0, -14, [(-12, 0, 0), (8, 0, 0)], "fecha", -20, mao=(6, 4), a=66, solta=(-4, 8)),
        A(0, -1, 2, 1.0, 0, 10, [(-11, 0, 0), (10, 0, 0)], "esforco", 14, mao=(8, 4), a=50, solta=(-2, 8)),
    ]


# ---------------------------------------------------------------- PERDE O PÉ (Rasteira, Roda)
def rasteira():
    return [
        # 0 IMPACTO: os pés saem pela frente, os braços sobem, olho arregalado
        A(-36, -2, -4, 1.02, -12, -40, [(10, -16, -40), (18, -22, -55)], "susto", 36, mao=(-6, -20), a=-100,
          solta=(-18, -16), tool_back=True, helmet_dy=-9, ombro=(-2, -2)),
        # 1 NO AR deitada de costas (o corpo gira para trás), pernas para cima
        A(-10, 0, -6, 1.0, -6, -16, [(12, -14, -70), (20, -18, -80)], "susto", 30, spin=-48, mao=(-8, -18),
          a=-120, solta=(-16, -18), tool_back=True, helmet_dy=-10),
        # 2 CAI SENTADA: o bumbum no chão, as pernas esticadas para a frente, o capacete torto
        A(-10, -2, 18, 0.86, -4, -6, [(16, 0, -20), (27, 0, -8)], "apanha", -24, mao=(10, 10), a=40,
          solta=(-16, 12), helmet_dy=4),
        # 3 SENTADA, TONTA (enquanto presa): a cabeça roda devagar
        A(-6, -2, 17, 0.9, -2, 8, [(16, 0, -20), (27, 0, -8)], "tonto", 6, mao=(10, 10), a=30, solta=(-14, 12)),
        A(-6, -2, 17, 0.9, -2, -8, [(16, 0, -20), (27, 0, -8)], "tonto", -8, mao=(10, 10), a=30, solta=(-14, 12)),
        # 5 LEVANTA apoiada na marreta fincada
        Qc(18, -1, 9, 0.9, 6, 12, [(-6, 0, 0), (12, 0, 0)], "esforco", 4, a=70, lift=0, frente=0.7,
           solta=(-6, 10)),
        # 6 de pé, ainda torta
        A(6, -1, 4, 0.96, 2, 6, [(-11, 0, 0), (11, 0, 0)], "esforco", 10, mao=(8, 4), a=40, solta=(-2, 8)),
    ]


# ---------------------------------------------------------------- VOA (lançada)
def voa():
    return {
        # 0 DOBRA em volta da pancada (na congelada): o quadril vai para trás, cabeça e pés para a frente
        "dobra": A(12, -6, 2, 0.9, 22, 40, [(6, -8, 30), (14, -12, 40)], "apanha", 44, mao=(10, -2), a=30,
                   solta=(14, -4), helmet_dy=-6, ombro=(2, 0), pescoco=(2, 0)),
        # 1–3 ESTICA: o corpo vai na frente, braços, pernas, marreta e capacete ficam para trás (para o lado da pancada)
        "estica": A(-20, 0, -4, 1.1, -14, -36, [(12, -14, 45), (18, -8, 35)], "susto", 52, spin=-25,
                    mao=(12, -20), a=-55, solta=(14, -16), helmet_dy=-12, ombro=(0, -2), esc=(0.9, 1.12)),
        # rápida: CAMBALHOTA encolhida, abraçada na marreta
        "bola": A(24, 0, -8, 0.9, 10, 34, [(-6, -18, 60), (6, -20, 50)], "apanha", 20, mao=(6, -4), a=-150,
                  tool_back=True, swap=True, helmet_dy=-2),
        # devagar (no alto): ESTRELA, braços rodando
        "estrela": A(0, 0, -6, 1.02, 0, 4, [(-18, -6, -30), (18, -6, 30)], "tonto", 30, mao=(16, -14), a=-30,
                     solta=(-18, -16), helmet_dy=-8),
        "estrela2": A(0, 0, -6, 1.02, 0, -4, [(-17, -8, -24), (17, -4, 36)], "tonto", 18, mao=(14, -2), a=10,
                      solta=(-16, -24), helmet_dy=-6),
        # o controle volta: PIRUETA encolhida e abre em pé no ar
        "pirueta": A(20, 0, -6, 0.92, 8, 26, [(-6, -14, 50), (8, -16, 40)], "esforco", 10, mao=(8, -6), a=-120,
                     tool_back=True, helmet_dy=-2),
        "queda": A(-4, 0, -4, 1.05, -3, 4, [(-9, -2, -15), (10, -3, 10)], "normal", 6, mao=(-6, -20), a=-148,
                   tool_back=True),
        # POUSA DE MAU JEITO: um joelho quase no chão, a mão solta encosta, a marreta finca; poeira
        "pousa": Qc(18, 0, 15, 0.76, 8, 14, [(-16, 0, 0), (14, 0, -5)], "esforco", -30, a=40, lift=0, frente=0.85,
                    solta=(14, 22)),
        "ajeita": A(4, 0, 4, 0.97, 2, 8, [(-12, 0, 0), (11, 0, 0)], "normal", 12, mao=(8, 4), a=40, solta=(-2, 8)),
    }


# ---------------------------------------------------------------- AMASSA E QUICA (de cima)
def amassa():
    return [
        # 0 AMASSA (na congelada): achata, o capacete afunda nos olhos, joelhos para fora
        A(4, 0, 8, 0.8, 0, 6, [(-16, 0, -10), (16, 0, 10)], "apanha", -40, mao=(10, 6), a=50, solta=(-14, 10),
          helmet_dy=7, esc=(1.3, 0.64)),
        # 1 PANQUECA no chão (o tranco para baixo)
        A(2, 0, 10, 0.7, 0, 8, [(-21, 0, -20), (21, 0, 20)], "apanha", -55, mao=(14, 10), a=20, solta=(-18, 12),
          helmet_dy=8, esc=(1.55, 0.42)),
        # 2 QUICA esticada para cima, o capacete solta da cabeça
        A(0, 0, -10, 1.15, 0, -4, [(-4, -4, 10), (4, -6, -10)], "susto", 40, mao=(-2, -22), a=-95, solta=(-6, -24),
          helmet_dy=-14, esc=(0.86, 1.2)),
        # 3 sobe girando, ainda esticada
        A(-10, 0, -8, 1.15, -4, -14, [(-2, -6, 20), (8, -4, 0)], "susto", 30, spin=-70, mao=(4, -18), a=-80,
          solta=(-10, -20), helmet_dy=-10),
    ]


# ---------------------------------------------------------------- o que tem hoje (ANTES)
def antes():
    rig = json.load(open(os.path.join(ROOT, "data/arena_teste/capivara_rig.json"), encoding="utf-8"))["poses"]
    out = {}
    for nome in ("apanha", "encolhe", "pouso", "queda"):
        q = dict(rig[nome])
        q["tool"] = tuple(q["tool"])
        q["feet"] = [tuple(f) for f in q["feet"]]
        q["curva"] = q.pop("bend", 0)
        out[nome] = q
    return out


# ---------------------------------------------------------------- desenho
def fig(p, x, y, k, op=1.0, col=CC.AZUL):
    """A figura com o giro do corpo inteiro (spin) em volta de spin_c."""
    s = p.get("spin", 0.0)
    c = p.get("spin_c", CENTRO)
    q = {kk: v for kk, v in p.items() if not kk.startswith("_") and kk not in ("spin", "spin_c", "esc")}
    if "esc" in p:                                  # escala do corpo inteiro (o rig escala o nó: amassa / estica)
        q["_sx"], q["_sy"] = p["esc"]
    o = f' opacity="{op:.2f}"' if op < 1 else ""
    g = P.corpo(q, col, x, y, k, 1)
    if abs(s) > 0.01:
        g = f'<g transform="rotate({s:.1f} {x + c[0] * k:.1f} {y + c[1] * k:.1f})">{g}</g>'
    return f'<g filter="url(#adesivo)"{o}>{g}</g>'


def chao(x, y, w):
    return f'<rect x="{x}" y="{y}" width="{w}" height="10" rx="3" fill="#d9c7a6"/>'


def poeira(x, y, k, lado=1.0, n=3):
    b = ""
    for i in range(n):
        r = (7 + 3 * i) * k
        b += (f'<circle cx="{x + lado * (8 + 13 * i) * k:.1f}" cy="{y - r * 0.6:.1f}" r="{r:.1f}" fill="#fffaf0" '
              f'opacity="{0.85 - 0.2 * i:.2f}"/>')
    return b


def estrelinhas(x, y, k):
    """Estrelinhas rodando em volta da cabeça (tonta)."""
    b = ""
    for i, a in enumerate((0, 120, 240)):
        r = math.radians(a + 20)
        cx, cy = x + 20 * k * math.cos(r), y + 6 * k * math.sin(r)
        s = 5 * k
        pts = " ".join(f"{cx + s * (1 if j % 2 == 0 else 0.45) * math.cos(math.radians(j * 36 - 90)):.1f},"
                       f"{cy + s * (1 if j % 2 == 0 else 0.45) * math.sin(math.radians(j * 36 - 90)):.1f}" for j in range(10))
        b += f'<polygon points="{pts}" fill="#ffd23f" stroke="#2a1a2e" stroke-width="1.2"/>'
    return b


def tum(x, y, k):
    """O capacete batendo de volta na cabeça: 3 riscos curtos em cima."""
    b = ""
    for a in (-60, -90, -120):
        r = math.radians(a)
        x0, y0 = x + 14 * k * math.cos(r), y + 14 * k * math.sin(r)
        x1, y1 = x + 24 * k * math.cos(r), y + 24 * k * math.sin(r)
        b += (f'<line x1="{x0:.1f}" y1="{y0:.1f}" x2="{x1:.1f}" y2="{y1:.1f}" stroke="#2a1a2e" stroke-width="{2.4 * k:.1f}" '
              f'stroke-linecap="round"/>')
    return b


def tira(b, poses, rotulos, x, y, cel, k, xs=None, ys=None, extra=None):
    for j, p in enumerate(poses):
        cx = x + j * cel
        b.append(chao(cx, y, cel - 6))
        fx = cx + 34 * k + (xs[j] if xs else 0) * k
        fy = y + (ys[j] if ys else 0) * k
        b.append(fig(p, fx, fy, k))
        if extra and extra.get(j):
            b.append(extra[j](fx, fy, k))
        rot = rotulos[j]
        b.append(C.label(cx + (cel - 6) / 2, y + 30, rot, 15, col="#d42035" if rot.isupper() and len(rot) > 2 else C.INK,
                         weight=600))


def trajetoria(forca=1520.0, ang=40.0, ticks=46):
    """O voo de quem apanha (para trás e para cima), na gravidade de quem está sem controle (golpes.json)."""
    ctrl = json.load(open(os.path.join(ROOT, "data/controller.json"), encoding="utf-8"))
    arr = json.load(open(os.path.join(ROOT, "data/golpes.json"), encoding="utf-8"))["arremesso"]
    g = float(ctrl["gravity"]) * float(arr["gravidade_mult"])
    vx, vy = -forca * math.cos(math.radians(ang)), -forca * math.sin(math.radians(ang))
    x = y = 0.0
    pts = []
    for t in range(ticks):
        pts.append((x, y, vx, vy))
        gg = g * (float(arr["boia_mult"]) if abs(vy) < float(arr["boia_vel"]) else 1.0)
        vy += gg / 60.0
        x += vx / 60.0
        y += vy / 60.0
        if y > 0:
            y = 0.0
            vy = 0.0
            vx = 0.0
    return pts


def prancha(saida=os.path.join(ROOT, "art/out/arena/apanha_prancha.png")):
    from svg import doc, queue, render_all
    W = 2000
    lab, tb = C.label, C.text_block
    b = [""]
    b.append(lab(40, 62, "Capivara · APANHAR e VOAR (ação 6)", 46, anchor="start"))
    b.append(lab(40, 104, "Hoje quem apanha fica numa pose só e, se voa, vira uma bola girando. Proposta: o corpo "
                          "inteiro reage, cartoon — o tranco, o capacete que pula, o voo esticado, a estrela no alto.",
                 22, anchor="start", weight=500))
    y = 130
    # ---- ANTES
    an = antes()
    b.append(C.card(20, y, W - 40, 250))
    b.append(lab(40, y + 42, "ANTES (o que tem hoje)", 26, anchor="start", col="#8a7f76"))
    b.append(tb(40, y + 80, ["uma pose só quando", "apanha; no voo, a", "bola girando; pousa", "normal"], 18))
    k = 1.3
    xs0 = 300
    gy = y + 200
    seq = [(an["apanha"], "apanha (sempre igual)", 0, 0), (an["apanha"], "apanha", 0, 0),
           (dict(an["encolhe"], spin=-90), "voa: bola", -40, -40), (dict(an["encolhe"], spin=-200), "bola", -40, -40),
           (dict(an["encolhe"], spin=-310), "bola", -40, -40), (an["queda"], "cai", 0, -30), (an["pouso"], "pousa", 0, 0)]
    for j, (p, rot, dx, dy) in enumerate(seq):
        cx = xs0 + j * 230
        b.append(chao(cx, gy, 224))
        b.append(fig(p, cx + 80 + dx, gy + dy * k, k))
        b.append(lab(cx + 112, gy + 30, rot, 15, weight=600, col="#8a7f76"))
    y += 266
    # ---- APANHA DE LEVE
    L = leve()
    b.append(C.card(20, y, W - 40, 290))
    b.append(lab(40, y + 42, "1 · APANHA DE LEVE", 26, anchor="start"))
    b.append(tb(40, y + 80, ["Cutucão, Batida:", "a cabeça vai para trás,", "o capacete pula, o pé", "da frente sobe; recua,",
                             "o capacete cai (tum),", "cambaleia e sacode", "a cabeça"], 18))
    tira(b, L, ["IMPACTO", "recua", "o máximo", "TUM", "cambaleia", "e volta", "sacode", "sacode", "pronta"],
         300, y + 240, 186, 1.3, xs=[-3, -6, -7, -5, -4, -3, -2, -2, -1],
         extra={3: lambda x, yy, kk: tum(x + 2 * kk, yy - 78 * kk, kk)})
    y += 306
    # ---- PERDE O PÉ
    R = rasteira()
    b.append(C.card(20, y, W - 40, 290))
    b.append(lab(40, y + 42, "2 · PERDE O PÉ", 26, anchor="start"))
    b.append(tb(40, y + 80, ["Rasteira, Roda: os pés", "saem pela frente, cai", "sentada, fica tonta e", "levanta apoiada",
                             "na marreta"], 18))
    tira(b, R, ["IMPACTO", "no ar", "SENTA", "tonta", "tonta", "levanta", "pronta"], 300, y + 240, 230, 1.3,
         ys=[0, -26, 0, 0, 0, 0, 0],
         extra={3: lambda x, yy, kk: estrelinhas(x + 4 * kk, yy - 74 * kk, kk),
                4: lambda x, yy, kk: estrelinhas(x + 4 * kk, yy - 74 * kk, kk),
                2: lambda x, yy, kk: poeira(x - 10 * kk, yy, kk, -1)})
    y += 306
    # ---- VOA
    Vv = voa()
    alto = 470
    b.append(C.card(20, y, W - 40, alto))
    b.append(lab(40, y + 42, "3 · VOA", 26, anchor="start"))
    b.append(tb(40, y + 80, ["Revés, Emenda, Marretada,", "Aríete, Gancho: dobra em", "volta da pancada; sai",
                             "esticada (tudo fica para", "trás); rápida = cambalhota;", "no alto = estrela com os",
                             "braços rodando; o controle", "volta: pirueta e fica em", "pé; pousa de mau jeito",
                             "e se ajeita"], 18))
    tr = trajetoria()
    kk = 1.1
    gx0, gy0 = 1860, y + alto - 40
    sx = 1.6                                         # a trajetória ampliada (para as figuras não se encostarem)
    b.append(chao(300, gy0, W - 340))
    d = " ".join(f"{'M' if i == 0 else 'L'}{gx0 + px * sx:.0f},{gy0 + py * sx:.0f}" for i, (px, py, _, _) in enumerate(tr))
    b.append(f'<path d="{d}" fill="none" stroke="#2a1a2e" stroke-width="2.5" stroke-dasharray="7 6" opacity="0.4"/>')
    marcos = [(0, "dobra", "IMPACTO"), (4, "estica", "estica"), (9, "bola", "cambalhota"),
              (14, "bola", "cambalhota"), (19, "estrela", "ESTRELA"), (24, "estrela2", "braços rodam"),
              (29, "pirueta", "pirueta"), (34, "queda", "em pé no ar")]
    giros = {4: -25, 9: -150, 14: -280, 19: -350, 24: -370, 29: -420, 34: 0}
    for t, nome, rot in marcos:
        px, py, vx, vy = tr[t]
        p = dict(Vv[nome])
        if t in giros:
            p["spin"] = giros[t]
        fx, fy = gx0 + px * sx, gy0 + py * sx
        b.append(fig(p, fx, fy, kk))
        b.append(lab(fx, fy + 24 if fy < gy0 - 30 else fy + 30, rot, 15, weight=600,
                     col="#d42035" if rot.isupper() else C.INK))
        if nome.startswith("estrela"):
            b.append(estrelinhas(fx, fy - 70 * kk, kk))
    # pousa e ajeita (à esquerda, no chão)
    px = tr[-1][0]
    fx = gx0 + px * sx - 80
    b.append(fig(Vv["pousa"], fx, gy0, kk))
    b.append(poeira(fx - 14, gy0, kk, -1))
    b.append(poeira(fx + 14, gy0, kk, 1))
    b.append(lab(fx, gy0 + 30, "POUSA", 15, weight=600, col="#d42035"))
    b.append(fig(Vv["ajeita"], fx - 120, gy0, kk))
    b.append(lab(fx - 120, gy0 + 30, "se ajeita", 15, weight=600))
    y += alto + 16
    # ---- AMASSA
    M = amassa()
    b.append(C.card(20, y, W - 40, 300))
    b.append(lab(40, y + 42, "4 · AMASSA E QUICA", 26, anchor="start"))
    b.append(tb(40, y + 80, ["Meteoro, Pilão (de cima):", "achata como panqueca,", "o capacete afunda nos",
                             "olhos, quica esticada e", "sobe girando (aí é o voo)"], 18))
    tira(b, M, ["AMASSA", "PANQUECA", "QUICA", "sobe girando"], 300, y + 250, 260, 1.4, ys=[0, 0, -34, -70],
         extra={1: lambda x, yy, k_: poeira(x - 26 * k_, yy, k_, -1) + poeira(x + 26 * k_, yy, k_, 1)})
    y += 316
    # ---- nota
    b.append(C.card(20, y, W - 40, 150))
    b.append(tb(40, y + 38, [
        "Tempos: os do jogo (1 tick = 1/60 s, contados do acerto). Os primeiros ticks ficam na congelada do acerto, "
        "tremendo, com a tinta escura e depois desbotada (como hoje).",
        "Quanto tempo presa ou voando continua vindo de cada golpe (atordoar, força, ângulo) — só o DESENHO muda; "
        "caixas, controle e tempos não mudam.",
        "O voo escolhe o desenho pela velocidade: rápida = cambalhota; devagar = estrela. Pousa de mau jeito só "
        "depois de voar."], 19))
    y += 166
    H = int(y)
    b[0] = f'<rect width="{W}" height="{H}" fill="#a9e0e8"/>'
    defs = V.filtros(C.PLAYER) + (f'<style>@font-face{{font-family:"Fredoka";src:url(data:font/woff2;base64,'
                                  f'{P.FONTE}) format("woff2");}}</style>')
    svg_path = saida[:-4] + ".svg"
    queue(doc(W, H, "".join(b), defs), svg_path, saida, W, H, 1)
    render_all()
    os.remove(svg_path)
    print("ok:", saida, W, H)


# ---------------------------------------------------------------- para o jogo
# efeitos de cada pose (no tick em que a pose começa): poeira [x, y, quantas, para onde] (px do bicho; 1 frente,
# −1 trás, 0 os dois lados); estrelas = estrelinhas rodando na cabeça; tum = o capacete batendo de volta
FX = {("leve", 3): {"tum": True},
      ("rasteira", 2): {"poeira": [-10, 0, 4, -1]}, ("rasteira", 3): {"estrelas": True},
      ("rasteira", 4): {"estrelas": True},
      ("voa", "estrela"): {"estrelas": True}, ("voa", "estrela2"): {"estrelas": True},
      ("voa", "pousa"): {"poeira": [0, 0, 5, 0]},
      ("amassa", 1): {"poeira": [0, 0, 6, 0]}}


def rig():
    import golpes_arena as GA

    def k(grupo, chave, p):
        q = GA.pose_rig({kk: v for kk, v in p.items() if kk != "esc"})
        e = p.get("esc", (1.0, 1.0))
        q["esc"] = [round(e[0], 3), round(e[1], 3)]
        q.update(FX.get((grupo, chave), {}))
        return q

    out = {"leve": [k("leve", i, p) for i, p in enumerate(leve())],
           "rasteira": [k("rasteira", i, p) for i, p in enumerate(rasteira())],
           "voa": {n: k("voa", n, p) for n, p in voa().items()},
           "amassa": [k("amassa", i, p) for i, p in enumerate(amassa())]}
    caminho = os.path.join(ROOT, "data/arena_teste/capivara_apanha_rig.json")
    with open(caminho, "w", encoding="utf-8") as fh:
        json.dump({"nota": "Gerado por art/src/personagens/apanha_capivara.py rig (não editar à mão): as chaves de "
                           "APANHAR e VOAR aprovadas em 2026-12-17, nos números da capivara em partes (como "
                           "capivara_golpes_rig.json) + esc = escala do corpo inteiro (amassa/estica) e os efeitos "
                           "(poeira, estrelas, tum). Quando cada chave entra: capivara_rig.json › apanhar.",
                   "apanha": out}, fh, ensure_ascii=False, separators=(",", ":"))
    print("ok:", caminho, {n: len(v) for n, v in out.items()})


if __name__ == "__main__":
    V.usa("C")
    if len(sys.argv) > 1 and sys.argv[1] == "rig":
        rig()
    else:
        prancha()
