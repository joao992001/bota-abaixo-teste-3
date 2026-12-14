"""Fichas dos golpes do TATU-BOLA (2026-12-14): um desenho por tick, a caixa de acerto, a fase e um painel com o
caminho da ponta da britadeira, como as fichas da capivara (coreografia.py).

Cada tick sai da MESMA simulação do vídeo aprovado (tatu_anim.py): poses, passos, física e caixas. Nada no jogo.

    python3 art/src/personagens/fichas_tatu.py        → art/out/personagens/fichas_tatu/1_…png … 5_…png
    python3 art/src/personagens/fichas_tatu.py 3      → só a página 3
    python3 art/src/personagens/fichas_tatu.py tabela → imprime a tabela de números (confere com golpes_tatu.md)
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import tatu_anim as TA  # noqa: E402
import tatu as T  # noqa: E402
import capivara as C  # noqa: E402
import visual as V  # noqa: E402
import piloto as P_  # noqa: E402
import hashlib  # noqa: E402
import multiprocessing  # noqa: E402
import cairosvg  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

AN = TA.AN
ELE = C.PLAYER[0]
INK = C.INK
CINZA = "#6d675f"
PAPEL = "#f4efe6"
FUNDO = "#e8e0d2"
COR = {"prep": "#e9a23b", "ativo": "#d9433b", "segura": "#8e44ad", "volta": "#3b7dd8"}
NOME_FASE = {"prep": "preparo", "ativo": "ativo", "segura": "segura", "volta": "volta"}
OUT = os.path.join(C.OUT, "fichas_tatu")
TMP = "/tmp/claude-0/fichas_tatu_desenhos"

# ---------------------------------------------------------------- o que cada ficha mostra
# cenário: onde ele começa (no chão, correndo, no ar) e onde está o rival (para os golpes que mudam se acertam)
FICHAS = {
    "estocada": dict(entrada="leve · chão · frente", papel="abre a sequência",
                     intencao="a ponteira vai reta à frente, curta e rápida: prende para o Tranco ou o Arrombo"),
    "tranco": dict(entrada="leve de novo (na segura da Estocada que acertou)", papel="fecha a sequência e lança",
                   intencao="ergue a britadeira e desce o motor de lado, com o corpo inteiro atrás"),
    "arrombo": dict(entrada="pesado na segura da Estocada que acertou", papel="fecha o combo com o pesado (20%)",
                    intencao="encaixa a britadeira no ombro e dá 2 batidas: a 1ª prende, a 2ª lança"),
    "fura_teto": dict(entrada="leve · chão · cima", papel="anti-aéreo",
                      intencao="agacha e enfia a ponteira para cima, na diagonal para a frente"),
    "tremor": dict(entrada="leve · chão · baixo", papel="levanta quem está no chão perto",
                   intencao="crava a ponteira no chão: a onda pega até 1 bloco à frente e meio atrás"),
    "trombada": dict(entrada="leve correndo", papel="entrar com armadura", rival=160, correndo=True,
                     intencao="abaixa a cabeça e entra de casco, deslizando ~1,5 bloco; leve não o para"),
    "rodada": dict(entrada="leve · no ar", papel="a troca no ar", ar=-220, rival=None,
                   intencao="a britadeira dá meia volta na frente dele; acertando, ele paira 10 ticks"),
    "galochada": dict(entrada="leve · no ar · baixo", papel="crava e faz quicar", ar=-200, rival=None,
                      intencao="para no ar, encolhe as pernas e desce de galocha em cima"),
    "bate_estaca": dict(entrada="pesado · no ar", papel="o pesado no ar; quebra caixote", ar=-140, rival=30,
                        intencao="para no ar, aponta a britadeira para baixo e despenca reto; a onda no pouso"),
    "britadeira": dict(entrada="pesado · chão", papel="o POW dele (18%)",
                       intencao="liga o motor no ombro (armadura no preparo) e dá 3 batidas: 2 prendem, a 3ª lança"),
    "bola": dict(entrada="especial · baixo (aqui no ar)", papel="cai em cima; a onda pega do lado", kit=True, ar=-160,
                 rival=30, intencao="no ar: enrola e despenca reto (no chão: pula curto antes, preparo 8)"),
    "boliche": dict(entrada="especial · frente (ou sem direção)", papel="atravessa e derruba a fila", kit=True, rival=160,
                    intencao="enrola e rola ~5 blocos atravessando todo mundo; armadura contra leves"),
    "foguete": dict(entrada="especial · cima", papel="a volta ao mapa", kit=True,
                    intencao="pula na britadeira como num pula-pula: 3 quiques, sobe ~3,5 blocos"),
    "terremoto": dict(entrada="SUPER (barrinha cheia · leve + pesado)", papel="a tela toda, só no chão", kit=True,
                      rival=220, intencao="ergue a britadeira (armadura) e bate 3 vezes: 3 ondas no chão da tela toda"),
}
NOTAS = {   # efeitos, som e câmera (o que o vídeo já faz)
    "estocada": ["balão TUC! · estrela pequena", "segura: aperte leve (Tranco) ou pesado (Arrombo)"],
    "tranco": ["balão TRANC! grande · traço da ponta", "lança 35°: 750 + 8 × %"],
    "arrombo": ["cada batida: poeira na ponta + tremor 3", "errou: a ponteira entra no chão, preso 34 t"],
    "fura_teto": ["balão PÁ! grande", "acertou: pode cancelar a volta com pulo"],
    "tremor": ["ondas brancas no chão + rachadura + poeira", "tremor da tela 4"],
    "trombada": ["linhas de velocidade atrás · poeira na largada", "leve do rival: ARMADURA! + anel dourado"],
    "rodada": ["traço da ponta em meia volta", "encadeia: leve ▼ = Galochada"],
    "galochada": ["acerta na descida · balão PLOFT!", "pousa: poeira + tremor 3"],
    "bate_estaca": ["queda: linhas de velocidade", "pouso: onda 3 t (quem levou a queda não leva) · rachadura · tremor 7",
                    "errou: preso 26 t, sacudindo"],
    "britadeira": ["preparo: o motor treme (armadura)", "cada batida: poeira + tremor 3 · TRA! · TRA-TRAC!",
                   "errou: preso 34 t"],
    "bola": ["pouso: onda 96 px para cada lado (3 t) · rachadura · tremor 8", "quem levou a bola não leva a onda"],
    "boliche": ["rolando: atravessa (sem empurrão) · poeira a cada 6 t", "pega cada rival 1 vez"],
    "foguete": ["cada quique: anel branco embaixo · tremor 2", "os 2 primeiros levam o rival junto para cima"],
    "terremoto": ["cada onda: ondas brancas na tela toda + rachadura + poeira", "tremor 8 / 11 / 14",
                  "quem está no ar escapa da onda"],
}
PAGINAS = [
    ("1_sequencia", "Sequência e Arrombo", [("estocada", False), ("tranco", False), ("arrombo", False)]),
    ("2_chao", "Fura-teto, Tremor e Trombada", [("fura_teto", False), ("tremor", False), ("trombada", False)]),
    ("3_ar", "No ar: Rodada, Galochada e Bate-estaca", [("rodada", False), ("galochada", False), ("bate_estaca", False),
                                                        ("bate_estaca", True)]),
    ("4_pesado", "Pesado: Britadeira tripla", [("britadeira", False), ("britadeira", True)]),
    ("5_kit", "O kit: Bola de canhão, Boliche, Britadeira-foguete e Terremoto",
     [("bola", False), ("boliche", False), ("foguete", False), ("terremoto", False)]),
]


# ---------------------------------------------------------------- grava cada tick da simulação
def grava(nome, erro=False):
    fi = FICHAS[nome]
    ar = fi.get("ar")
    rx = fi.get("rival", 92)
    if erro:
        rx = 700
    a = TA.L_("Azul", "azul", 0, 1, 30, "tatu")
    L = [a]
    if rx is not None:
        r = TA.L_("Rosa", "rosa", rx, -1, 30)
        if nome == "fura_teto":
            r.y = -40.0
        L.append(r)
    else:
        L.append(TA.L_("Rosa", "rosa", 900, -1, 30))
    if ar:
        a.y = float(ar) if not isinstance(ar, bool) else -120.0
    cena = TA.CenaTatu("ficha", "", L, [], 400, barra={"Azul": 100})
    if fi.get("correndo"):
        a.vx = TA.RUN_TATU
    cena.comeca_tat(a, nome)
    rec, ticks = {}, []
    x0, guarda = a.x, 0
    while cena.t < 400 and a.esp:
        e = a.esp
        cena.passo()
        e2 = a.esp
        if e2 is None:
            break
        t = e2["t"] - 1
        if t in rec:
            continue
        hbs = [((r_[0] - a.x), (r_[1] - a.y), (r_[2] - a.x), (r_[3] - a.y), gk) for r_, gk, _ in e2.get("hbs", [])]
        rec[t] = dict(t=t, fase=e2["fase"], pose=dict(a.pose), x=a.x - x0, y=a.y, hbs=hbs,
                      armadura=bool(e2.get("armadura")), erro=e2.get("erro", False))
        ticks.append(rec[t])
        guarda += 1
    eventos = [ln for ln in cena.log if "Azul" in ln]
    return ticks, eventos


def numeros(nome):
    g = TA.MOV.get(nome) or TA.KIT[nome]
    return g


# ---------------------------------------------------------------- desenho (cada tatu vira um PNG; a página é montada com PIL)
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
F = {n: ImageFont.truetype(FB if b else FR, s) for n, b, s in
     (("T", 1, 40), ("H", 1, 34), ("I", 1, 19), ("R", 0, 19), ("B", 1, 18), ("r", 0, 16), ("S", 1, 14))}
CAIXA = (-70.0, -165.0, 140.0, 35.0)           # o recorte de cada desenho (unidades do corpo)
_SPR = {}


def _sprite_png(args):
    chave, pose, k = args
    caminho = os.path.join(TMP, chave + ".png")
    if not os.path.exists(caminho):
        x0, y0, x1, y1 = CAIXA
        V.usa("C")
        corpo = T.draw(pose, ELE)
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{(x1 - x0) * k:.0f}" height="{(y1 - y0) * k:.0f}" '
               f'viewBox="{x0} {y0} {x1 - x0} {y1 - y0}">{corpo}</svg>')
        cairosvg.svg2png(bytestring=svg.encode(), write_to=caminho)
    return caminho


def _chave(pose, k):
    return hashlib.md5((repr(sorted((a, repr(b)) for a, b in pose.items())) + f"{k:.3f}").encode()).hexdigest()


def prepara(pedidos):
    """pedidos = [(pose, k)] → desenha todos em paralelo (4 processos) e guarda no cache."""
    os.makedirs(TMP, exist_ok=True)
    falta = {}
    for pose, k in pedidos:
        c = _chave(pose, k)
        if c not in _SPR:
            falta[c] = (c, pose, k)
    with multiprocessing.Pool(4) as pool:
        for c, cam in zip(falta, pool.map(_sprite_png, list(falta.values()))):
            _SPR[c] = cam


def sprite(pose, k):
    return Image.open(_SPR[_chave(pose, k)]).convert("RGBA")


def cola(im, pose, k, x, y, op=1.0):
    """Cola o tatu com o chão sob ele em (x, y) da página."""
    s = sprite(pose, k)
    if op < 1:
        a = s.getchannel("A").point(lambda v: int(v * op))
        s.putalpha(a)
    im.alpha_composite(s, (int(round(x + CAIXA[0] * k)), int(round(y + CAIXA[1] * k))))


def rgba(h, a=255):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (a,)


CW, CH, KC, COLS = 150, 168, 0.95, 20
PW, PH = 700, 430


def pedidos_de(ticks):
    out = [(tk["pose"], KC) for tk in ticks]
    k = k_painel(ticks)
    passo = max(1, len(ticks) // 9)
    out += [(tk["pose"], k) for tk in ticks[::passo]]
    out += [(chave_tk(ticks)["pose"], k)]
    return out


def chave_tk(ticks):
    return ([tk for tk in ticks if tk["hbs"]][:1] or [ticks[len(ticks) // 2]])[0]


def k_painel(ticks):
    xs = [tk["x"] for tk in ticks]
    ys = [tk["y"] for tk in ticks]
    x_min, x_max = min(xs) - 60, max(xs) + 130
    y_min, y_max = min(ys) - 130, 30
    return round(min(2.2, (PW - 40) / (x_max - x_min), (PH - 70) / (y_max - y_min)), 3)


def celula(im, d, x, y, tk):
    """Um tick: o tatu (a câmera segue: ele fica no mesmo ponto), o chão, o rival encostado (tracejado) e a caixa."""
    cel = Image.new("RGBA", (CW, CH), (255, 255, 255, 255))
    dc = ImageDraw.Draw(cel)
    ox, oy = 46, CH - 28
    gy = oy - tk["y"] * KC
    if gy < CH:
        dc.line((0, gy, CW, gy), fill=rgba("#bfa982"), width=3)
    rx0, ry0 = ox + 68 * KC, oy - 72 * KC
    for yy in range(int(ry0), int(oy), 7):                  # rival encostado (tracejado)
        dc.line((rx0, yy, rx0, yy + 3), fill=rgba("#b9ae9c"), width=1)
        dc.line((rx0 + 48 * KC, yy, rx0 + 48 * KC, yy + 3), fill=rgba("#b9ae9c"), width=1)
    if tk["armadura"]:
        dc.ellipse((ox - 2 - 44 * KC, oy - 44 * KC - 54 * KC, ox - 2 + 44 * KC, oy - 44 * KC + 54 * KC),
                   outline=rgba(TA.OURO), width=3)
    cola(cel, tk["pose"], KC, ox, oy)
    over = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    do = ImageDraw.Draw(over)
    for r in tk["hbs"]:
        a, b, c, e = max(r[0], -60), r[1], min(r[2], 160), r[3]
        do.rectangle((ox + a * KC, oy + b * KC, ox + c * KC, oy + e * KC), fill=rgba("#d9433b", 30),
                     outline=rgba("#d9433b"), width=2)
    cel.alpha_composite(over)
    dc = ImageDraw.Draw(cel)
    dc.rectangle((0, 0, CW - 1, CH - 1), outline=rgba("#d8cfbf"))
    dc.text((5, 3), f"t{tk['t']}", fill=rgba("#b3261e" if tk["hbs"] else INK), font=F["S"])
    im.alpha_composite(cel, (x, y))
    d.rectangle((x, y + CH + 3, x + CW, y + CH + 14), fill=rgba(COR.get(tk["fase"], "#cccccc")))


def painel(im, x, y, ticks):
    """Os ticks sobrepostos no lugar real (o corpo anda), o caminho da ponta (cor = fase) e as caixas."""
    pan = Image.new("RGBA", (PW, PH), (255, 255, 255, 255))
    xs = [tk["x"] for tk in ticks]
    ys = [tk["y"] for tk in ticks]
    k = k_painel(ticks)
    ox = 20 - (min(xs) - 60) * k
    oy = PH - 40 - max(0, max(ys)) * k
    dp = ImageDraw.Draw(pan)
    dp.line((0, oy, PW, oy), fill=rgba("#bfa982"), width=3)
    passo = max(1, len(ticks) // 9)
    for tk in ticks[::passo]:
        cola(pan, tk["pose"], k, ox + tk["x"] * k, oy + tk["y"] * k, 0.25)
    tk = chave_tk(ticks)
    cola(pan, tk["pose"], k, ox + tk["x"] * k, oy + tk["y"] * k, 0.95)
    over = Image.new("RGBA", (PW, PH), (0, 0, 0, 0))
    do = ImageDraw.Draw(over)
    for tk in ticks:
        for r in tk["hbs"]:
            a, b, c, e = max(r[0], -60), r[1], min(r[2], 200), r[3]
            X, Y = ox + tk["x"] * k, oy + tk["y"] * k
            do.rectangle((X + a * k, Y + b * k, X + c * k, Y + e * k), outline=rgba("#d9433b", 110), width=1)
    ant = None
    for tk in ticks:
        if tk["pose"].get("bola") or "tool" not in tk["pose"]:
            ant = None
            continue
        px, py = TA.na_britadeira(tk["pose"], TA.PONTA)
        p = (ox + (tk["x"] + px) * k, oy + (tk["y"] + py) * k)
        cor = rgba(COR.get(tk["fase"], "#999999"))
        if ant:
            do.line((ant, p), fill=cor, width=3)
        do.ellipse((p[0] - 3.5, p[1] - 3.5, p[0] + 3.5, p[1] + 3.5), fill=cor)
        ant = p
    pan.alpha_composite(over)
    dp = ImageDraw.Draw(pan)
    dp.rectangle((0, 0, PW - 1, PH - 1), outline=rgba("#d8cfbf"))
    dp.text((12, 8), "ponta da britadeira tick a tick (cor = fase) · vermelho = caixa de acerto", fill=rgba(CINZA), font=F["S"])
    txt = []
    anda = xs[-1] - xs[0]
    if abs(anda) > 2:
        txt.append(f"o corpo anda {anda:.0f} px para a frente")
    if min(ys) < -2:
        txt.append(f"altura máxima {-min(ys):.0f} px")
    if txt:
        dp.text((12, 26), " · ".join(txt), fill=rgba(CINZA), font=F["S"])
    im.alpha_composite(pan, (x, y))


def resumo(nome, ticks):
    """Linha dos números: fases (como rodaram), dano, ângulo, força e reação (dos golpes que acertam)."""
    seq, ult = [], None
    for tk in ticks:
        if tk["fase"] != ult:
            seq.append([tk["fase"], 0])
            ult = tk["fase"]
        seq[-1][1] += 1
    fases = " · ".join(f"{NOME_FASE.get(f, f)} {n}" for f, n in seq)
    golpes, vistos = [], set()
    for tk in ticks:
        for r in tk["hbs"]:
            if r[4] not in vistos:
                vistos.add(r[4])
                golpes.append(TA.KA.GOLPE[r[4]])
    linhas = [f"{len(ticks)} ticks: {fases}"]
    for g in golpes:
        reac = {"encolhe": "prende", "levanta": "levanta", "lancado": "lança", "cravado": "crava (quica)"}[g["reacao"]]
        pr = f" · preso {g['atordoa']} t" if g.get("atordoa") else ""
        por = f"{g['forca_por']:g}".replace(".", ",")
        linhas.append(f"{g['nome']}: {g['dano']}% · {g['angulo']}° · {g['forca']} + {por}×% · {reac}{pr}")
    return linhas


def bloco(nome, erro, ticks):
    fi = FICHAS[nome]
    g = TA.MOV.get(nome) or TA.KIT[nome]
    rows = (len(ticks) + COLS - 1) // COLS
    num, notas = resumo(nome, ticks), NOTAS[nome]
    W = 30 + COLS * (CW + 6) + 24 + PW + 30
    H = max(110 + rows * (CH + 22) + 10, 110 + PH + 40 + 26 * (len(num) + len(notas)) + 60)
    im = Image.new("RGBA", (W, H), rgba(PAPEL))
    d = ImageDraw.Draw(im)
    tit = g["nome"] + ("  (errou)" if erro else "")
    d.text((30, 18), tit, fill=rgba(INK), font=F["H"])
    w = d.textlength(tit, font=F["H"])
    d.text((30 + w + 24, 30), f"{fi['entrada']}   ·   {fi['papel']}", fill=rgba(CINZA), font=F["R"])
    d.text((30, 66), "Intenção: " + fi["intencao"], fill=rgba(INK), font=F["I"])
    for i, tk in enumerate(ticks):
        r_, c_ = divmod(i, COLS)
        celula(im, d, 30 + c_ * (CW + 6), 104 + r_ * (CH + 22), tk)
    px = 30 + COLS * (CW + 6) + 24
    painel(im, px, 104, ticks)
    yy = 104 + PH + 20
    d.text((px, yy), "Números (como rodam no vídeo)", fill=rgba(INK), font=F["B"])
    for ln in num:
        yy += 26
        d.text((px, yy), ln, fill=rgba(INK), font=F["r"])
    yy += 36
    d.text((px, yy), "Efeitos · som · câmera", fill=rgba(INK), font=F["B"])
    for ln in notas:
        yy += 26
        d.text((px, yy), "• " + ln, fill=rgba(INK), font=F["r"])
    return im


LEGENDA = ("1 desenho por tick (a câmera segue o tatu) · barra = fase: laranja preparo, vermelho ativo, roxo segura, "
           "azul volta · tracejado = rival encostado (92 px) · vermelho = caixa de acerto · anel dourado = armadura")


def pagina(arq, titulo, itens):
    dados = [(nome, erro, grava(nome, erro)[0]) for nome, erro in itens]
    pedidos = [p for _, _, ticks in dados for p in pedidos_de(ticks)]
    prepara(pedidos)
    blocos = [bloco(nome, erro, ticks) for nome, erro, ticks in dados]
    W = max(b.width for b in blocos) + 32
    H = 130 + sum(b.height + 18 for b in blocos)
    im = Image.new("RGBA", (W, H), rgba(FUNDO))
    d = ImageDraw.Draw(im)
    d.text((30, 22), f"Fichas do TATU-BOLA · {titulo}", fill=rgba(INK), font=F["T"])
    d.text((30, 80), LEGENDA, fill=rgba(CINZA), font=F["R"])
    y = 120
    for b in blocos:
        im.alpha_composite(b, (16, y))
        y += b.height + 18
    os.makedirs(OUT, exist_ok=True)
    caminho = os.path.join(OUT, f"{arq}.png")
    im.convert("RGB").save(caminho, optimize=True)
    print(caminho, im.size)


def tabela():
    for _, _, itens in PAGINAS:
        for nome, erro in itens:
            ticks, ev = grava(nome, erro)
            print(f"{nome}{' (errou)' if erro else ''}: " + " | ".join(resumo(nome, ticks)))
            for ln in ev:
                print("     ", ln)


if __name__ == "__main__":
    args = sys.argv[1:]
    if args and args[0] == "tabela":
        tabela()
        sys.exit(0)
    sel = {int(a) for a in args} if args else None
    for i, (arq, tit, itens) in enumerate(PAGINAS, 1):
        if sel is None or i in sel:
            pagina(arq, tit, itens)
