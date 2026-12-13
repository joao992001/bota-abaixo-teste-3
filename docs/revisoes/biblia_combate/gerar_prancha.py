"""Prancha da bíblia de combate C1: matriz + linha do tempo em ticks + rotas de combo (com checagem das folgas).
Uso: python3 prancha_biblia.py SAIDA.png"""
import sys
from PIL import Image, ImageDraw, ImageFont

B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
R = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
I = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
fT, fH, fB, fR, fS, fI = (ImageFont.truetype(B, 40), ImageFont.truetype(B, 27), ImageFont.truetype(B, 20),
                          ImageFont.truetype(R, 20), ImageFont.truetype(B, 15), ImageFont.truetype(I, 19))
PAPEL, TINTA, CINZA, LINHA = "#f4efe6", "#262320", "#6d675f", "#d8cfbf"
COR = {"prep": "#e9a23b", "ativo": "#d9433b", "segura": "#8e44ad", "volta": "#3b7dd8"}
NOME = {"prep": "preparo", "ativo": "ativo", "segura": "segura", "volta": "volta"}

# golpe: (nome, entrada, prep, ativo, segura, volta, atordoa ou None se lança)
G = [
    ("Cutucão", "leve · chão", 3, 2, 3, 4, 14),
    ("Batida", "leve de novo", 3, 2, 3, 4, 14),
    ("Revés", "leve de novo", 4, 3, 4, 8, None),
    ("Gancho", "leve ▲", 4, 3, 3, 8, None),
    ("Rasteira", "leve ▼ chão", 3, 3, 2, 7, 16),
    ("Aríete", "leve correndo", 3, 6, 0, 12, None),
    ("Roda", "leve no ar", 3, 4, 2, 6, 14),
    ("Meteoro", "leve ▼ no ar", 5, 4, 3, 8, None),
    ("Marretada", "pesado · chão", 24, 4, 6, 8, None),
    ("Emenda", "pesado na segura da Batida", 8, 4, 6, 8, None),
]
GD = {g[0]: g for g in G}
TK = 15          # px por tick
X0 = 430         # onde começa o tick 0

W, H = 2400, 2330
im = Image.new("RGB", (W, H), PAPEL)
d = ImageDraw.Draw(im)
d.text((40, 26), "Bíblia de combate — fase 1 (proposta C1)", fill=TINTA, font=fT)
d.text((40, 80), "Matriz estilo Brawlhalla + choque de marretas (decididos em 2026-12-13). Tudo em ticks de 1/60 s. "
       "Valores de partida: calibrar jogando no Laboratório (C3).", fill=CINZA, font=fR)

# ---------- A. matriz ----------
y = 140
d.text((40, y), "A · Qual botão + direção faz qual golpe", fill=TINTA, font=fH)
y += 46
cols = ["", "LEVE · chão", "LEVE · ar", "PESADO · chão", "PESADO · ar"]
rows = [("frente / parado", ["Sequência\nCutucão→Batida→Revés", "Roda", "Marretada", "(Tacada · fase 2)\nhoje: Pilão"]),
        ("▲ cima", ["Gancho", "(Hélice · fase 2)\nhoje: Gancho", "(Erguida · fase 2)\nhoje: Marretada", "(Subida · fase 2)\nhoje: Pilão"]),
        ("▼ baixo", ["Rasteira", "Meteoro", "(Terremoto · fase 2)\nhoje: Marretada", "Pilão"]),
        ("correndo", ["Aríete", "—", "—", "—"])]
cw = [260, 520, 420, 420, 420]
ch = 70
xs = [40]
for w_ in cw[:-1]:
    xs.append(xs[-1] + w_)
for c, t in enumerate(cols):
    if t:
        d.rectangle((xs[c], y, xs[c] + cw[c] - 4, y + 40), fill=TINTA)
        d.text((xs[c] + 14, y + 8), t, fill=PAPEL, font=fB)
y += 44
for lab, cells in rows:
    d.rectangle((xs[0], y, xs[0] + cw[0] - 4, y + ch - 4), fill="#e6dccb")
    d.text((xs[0] + 14, y + 22), lab, fill=TINTA, font=fB)
    for c, t in enumerate(cells, start=1):
        fase2 = "fase 2" in t
        vazio = t == "—"
        d.rectangle((xs[c], y, xs[c] + cw[c] - 4, y + ch - 4),
                    fill="#ebe5da" if (fase2 or vazio) else "white", outline=LINHA, width=2)
        ls = t.split("\n")
        yy = y + (22 if len(ls) == 1 else 8)
        for k, ln in enumerate(ls):
            fnt = fI if fase2 and k == 0 else (fR if (fase2 or k) else fB)
            d.text((xs[c] + 14, yy), ln, fill=CINZA if (fase2 or vazio) else TINTA, font=fnt)
            yy += 26
    y += ch
y += 30

# ---------- B. linhas do tempo ----------
d.text((40, y), "B · Linha do tempo de cada golpe (1 quadradinho = 1 tick = 1/60 s)", fill=TINTA, font=fH)
y += 44
lx = 40
for k in ["prep", "ativo", "segura", "volta"]:
    d.rounded_rectangle((lx, y + 2, lx + 26, y + 24), 4, fill=COR[k])
    d.text((lx + 34, y), NOME[k], fill=TINTA, font=fR)
    lx += 34 + d.textlength(NOME[k], font=fR) + 34
d.polygon([(lx, y + 24), (lx + 10, y + 4), (lx + 20, y + 24)], fill=TINTA)
d.text((lx + 28, y), "contato (1º tick ativo)", fill=TINTA, font=fR)
lx += 28 + d.textlength("contato (1º tick ativo)", font=fR) + 34
d.text((lx, y), "segura = de onde se encadeia, só se acertou", fill=CINZA, font=fI)
y += 40
# régua
for t in range(0, 66, 5):
    x = X0 + t * TK
    d.line((x, y, x, y + 8), fill=CINZA, width=2)
    d.text((x - 6, y + 10), str(t), fill=CINZA, font=fS)
y += 34


def barra(x0t, yb, fases, h=30, rot=True, fade=None):
    """fases: lista de (chave, ticks). Desenha um quadradinho por tick com 2 px de vão."""
    t = x0t
    for i, (k, n) in enumerate(fases):
        for j in range(n):
            x = X0 + (t + j) * TK
            cor = COR[k]
            if fade and i == len(fases) - 1:
                cor = fade
            d.rounded_rectangle((x, yb, x + TK - 2, yb + h), 3, fill=cor)
        if rot and n * TK >= 26:
            txt = str(n)
            tw = d.textlength(txt, font=fS)
            d.text((X0 + t * TK + (n * TK - tw) / 2, yb + (h - 17) / 2), txt, fill="white", font=fS)
        t += n
    return t


for nome, ent, p, a, s, v, at in G:
    d.text((40, y + 2), nome, fill=TINTA, font=fB)
    d.text((40 + d.textlength(nome, font=fB) + 10, y + 4), ent, fill=CINZA, font=fR)
    fim = barra(0, y, [("prep", p), ("ativo", a), ("segura", s), ("volta", v)])
    cx = X0 + p * TK
    d.polygon([(cx, y + 42), (cx + 6, y + 32), (cx + 12, y + 42)], fill=TINTA)
    info = f"{fim} t" + (f"  ·  prende {at} t" if at else "  ·  lança")
    if nome == "Marretada":
        barra(fim, y, [("volta", 22)], rot=False, fade="#a9c4ea")
        d.text((X0 + (fim + 22) * TK + 14, y + 4), "errou: +22 t exposto (64 t)", fill=CINZA, font=fR)
        info = "acertou 42 t"
        d.text((X0 + fim * TK - 140, y - 22), info, fill=TINTA, font=fS)
    else:
        d.text((X0 + fim * TK + 14, y + 4), info, fill=TINTA, font=fR)
    y += 54
d.text((40, y), "Pilão (pesado no ar): para no ar 8 t → cai até pousar (máx 40 t) → onda 4 t → volta 14 (acertou) / 24 (errou).",
       fill=TINTA, font=fR)
y += 30
d.text((40, y), "Hoje no jogo: golpe leve = 15 t sem 'segura' e janela de combo de 24 t. A fase 1 encurta o leve para 12 t e "
       "encadeia pela segura.", fill=CINZA, font=fI)
y += 50

# ---------- C. rotas ----------
d.text((40, y), "C · Rotas de combo: o próximo golpe chega antes de o alvo se soltar?", fill=TINTA, font=fH)
y += 50
ROTAS = [("1 · Cutucão → Batida → Revés  (11%)", ["Cutucão", "Batida", "Revés"]),
         ("2 · Cutucão → Batida → EMENDA  (20%)", ["Cutucão", "Batida", "Emenda"]),
         ("3 · Rasteira → Gancho → pulo… (9% + perseguição)", ["Rasteira", "Gancho"])]
erros = []
for titulo, seq in ROTAS:
    d.text((40, y), titulo, fill=TINTA, font=fB)
    y += 58
    d.text((40, y + 4), "atacante", fill=CINZA, font=fR)
    d.text((40 + 110, y + 50), "(silhueta creme = preso)", fill=CINZA, font=fS)
    d.text((40, y + 50), "alvo", fill=CINZA, font=fR)
    t = 0
    contatos, preso_ate = [], None
    for i, nm in enumerate(seq):
        _, _, p, a, s, v, at = GD[nm]
        ultimo = i == len(seq) - 1
        fases = [("prep", p), ("ativo", a)] + ([("segura", s), ("volta", v)] if ultimo else [])
        barra(t, y, fases, h=28)
        c = t + p
        if i:
            if preso_ate is None or c >= preso_ate:
                erros.append((titulo, nm, c, preso_ate))
            folga = preso_ate - c
            d.text((X0 + c * TK - 10, y - 24), f"folga {folga} t", fill="#2f7a4f", font=fS)
        contatos.append(c)
        d.polygon([(X0 + c * TK, y + 40), (X0 + c * TK + 6, y + 30), (X0 + c * TK + 12, y + 40)], fill=TINTA)
        if at:
            preso_ate = c + at
        else:
            preso_ate = None
        if not ultimo:
            t = t + p + a   # cancela no 1º tick da segura
    # faixa do alvo: preso (creme) do 1º contato até soltar/lançar, depois "voa"
    ya = y + 46
    lanc = contatos[-1]
    x1 = X0 + contatos[0] * TK
    x2 = X0 + lanc * TK
    d.rounded_rectangle((x1, ya, x2, ya + 26), 4, fill="#fbf3dc", outline="#b9a77f", width=2)
    d.text((x1 + 8, ya + 3), "preso", fill=TINTA, font=fS)
    lt = "lançado → pode esquivar (esquiva devolvida)"
    d.rounded_rectangle((x2 + 2, ya, x2 + 22 + d.textlength(lt, font=fS), ya + 26), 4, fill="#dfe8f4", outline="#7f9cc4", width=2)
    d.text((x2 + 12, ya + 3), lt, fill=TINTA, font=fS)
    y += 96
assert not erros, erros
d.text((40, y), "Regras de saída: no máximo 3 acertos garantidos (do 3º em diante o alvo fica só 4 t preso); ser lançado devolve a "
       "esquiva aérea;", fill=TINTA, font=fR)
y += 28
d.text((40, y), "golpe no vazio nunca encadeia. Depois de lançar é LEITURA (perseguição), nunca combo garantido.",
       fill=TINTA, font=fR)
y += 50

# ---------- D. choque ----------
d.text((40, y), "D · Choque de marretas (hitboxes ativos se tocam no mesmo tick)", fill=TINTA, font=fH)
y += 46
for lab, txt in [("leve × leve", "congela 6 t · os dois recuam 240 px/s · travados 12 t · CLANG · sem dano · voltam no mesmo tick"),
                 ("pesado × pesado", "congela 10 t · recuo 520 px/s · travados 20 t · tela treme · os dois pagam a recarga"),
                 ("pesado × leve", "o pesado atropela: acerta com metade do dano e do arremesso")]:
    d.rounded_rectangle((40, y, 300, y + 34), 6, fill=TINTA)
    d.text((54, y + 6), lab, fill=PAPEL, font=fB)
    d.text((320, y + 6), txt, fill=TINTA, font=fR)
    y += 44
print("altura usada", y)
im = im.crop((0, 0, W, y + 30))
im.save(sys.argv[1], optimize=True)
print(sys.argv[1], im.size)
