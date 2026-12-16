"""Conferência do movimento (processo do movimento, passo 5: docs/revisoes/processo_movimento.md).

Junta o vídeo gravado pelo jogo e a folha de partes (--folha=ARQ: uma linha JSON por tick, capivara_rig.gd: _grava)
numa prancha: chaves grandes, folha de ticks, o caminho de cada parte (arcos) e quantas partes mexem a cada tick.

Gravar (1 quadro do vídeo = 1 tick):
  xvfb-run -a godot --path game --resolution 1920x1080 --write-movie V.avi --fixed-fps 60 --quit-after 610 \\
      res://arena/arena.tscn -- --arena-demo=parado --partes --folha=F.jsonl
Prancha:
  python3 tools/folha_movimento.py --video V.avi --folha F.jsonl --chaves "140:peito cheio,188:ar solto" \\
      --faixa 120:216:4 --titulo "..." --saida art/out/arena/x.png
"""
import argparse
import json
import math
import os
import subprocess
import tempfile

from PIL import Image, ImageDraw, ImageFont

TINTA = "#2a1a2e"
TINTA2 = "#5a4a5e"
FUNDO = "#f3efe6"
PARADA = 0.05          # px de jogo por tick: abaixo disso a parte conta como parada naquele tick
CAMINHOS = [("cabeca", "#d1495b"), ("focinho", "#edae49"), ("orelha_f", "#00798c"), ("mao_f", "#30638e"),
            ("marreta", "#66a182"), ("quadril", "#8d6a9f")]
ROTULO = {"cabeca": "cabeça", "orelha_f": "orelha da frente", "mao_f": "mão da frente", "marreta": "ponta da marreta"}


def fonte(negrito, t):
    return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf" % ("-Bold" if negrito else ""), t)


def quebra(d, texto, fonte_, largura):
    """Quebra o texto em linhas que cabem na largura."""
    linhas, atual = [], ""
    for p in texto.split():
        t = (atual + " " + p).strip()
        if d.textlength(t, font=fonte_) > largura and atual:
            linhas.append(atual)
            atual = p
        else:
            atual = t
    return linhas + ([atual] if atual else [])


def le_folha(arq):
    linhas = [json.loads(x) for x in open(arq) if x.strip()]
    return {l["t"]: l for l in linhas}


def quadros(video, ns, pasta):
    """Tira do vídeo só os quadros pedidos (índice a partir de 0) → {n: Image}."""
    ns = sorted(set(ns))
    sel = "+".join(f"eq(n\\,{n})" for n in ns)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", video, "-vf", f"select='{sel}'", "-vsync", "0",
                    os.path.join(pasta, "q%05d.png")], check=True)
    return {n: Image.open(os.path.join(pasta, "q%05d.png" % (i + 1))).convert("RGB") for i, n in enumerate(ns)}


def mexe(a, b, chao):
    """Partes que andaram mais que PARADA entre dois ticks (pé apoiado no chão não conta: ele deve ficar)."""
    out = []
    for k in a["pts"]:
        if chao and k.startswith("pe_"):
            continue
        (x0, y0), (x1, y1) = a["pts"][k][:2], b["pts"][k][:2]
        if math.hypot(x1 - x0, y1 - y0) >= PARADA:
            out.append(k)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--video", required=True)
    ap.add_argument("--folha", required=True)
    ap.add_argument("--chaves", default="", help="tick:rótulo,tick:rótulo")
    ap.add_argument("--faixa", required=True, action="append",
                    help="[rótulo=]início:fim:passo de uma folha de ticks (pode repetir; a 1ª dá os caminhos)")
    ap.add_argument("--medir", default="", help="início:fim dos ticks medidos (padrão: a folha inteira menos 60)")
    ap.add_argument("--desloca", type=int, default=1, help="quadro do vídeo = tick + desloca")
    ap.add_argument("--titulo", default="Conferência do movimento")
    ap.add_argument("--nota", default="")
    ap.add_argument("--antes", default="", help="texto da comparação com antes (vai abaixo dos números)")
    ap.add_argument("--saida", required=True)
    a = ap.parse_args()

    F = le_folha(a.folha)
    faixas = []
    for fx in a.faixa:
        rot, _, nums = fx.rpartition("=")
        f0, f1, fp = (int(x) for x in nums.split(":"))
        faixas.append((rot, f0, f1, fp, list(range(f0, f1, fp))))
    t0, t1, passo, faixa = faixas[0][1], faixas[0][2], faixas[0][3], faixas[0][4]
    todos = [t for fx in faixas for t in fx[4]]
    chaves = [(int(c.split(":")[0]), c.split(":", 1)[1]) for c in a.chaves.split(",") if c]
    ts = sorted(F)
    m0, m1 = (int(x) for x in a.medir.split(":")) if a.medir else (ts[0] + 60, ts[-1])

    # recorte: a caixa de todas as partes nos ticks mostrados, com folga (coordenadas da tela 1920×1080)
    usados = [t for t in todos + [c[0] for c in chaves] if t in F]
    xs = [p[0] for t in usados for p in F[t]["tela"].values()]
    ys = [p[1] for t in usados for p in F[t]["tela"].values()]
    h = max(ys) - min(ys)
    cx, cy = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
    lado_y = h * 1.35
    lado_x = max(lado_y * 0.9, (max(xs) - min(xs)) * 1.25)

    with tempfile.TemporaryDirectory() as tmp:
        Q = quadros(a.video, [t + a.desloca for t in usados], tmp)
        esc = Q[usados[0] + a.desloca].width / 1920.0
        caixa = tuple(int(v * esc) for v in (cx - lado_x / 2, cy - lado_y / 2, cx + lado_x / 2, cy + lado_y / 2))
        corte = lambda t: Q[t + a.desloca].crop(caixa)                                  # noqa: E731

        TW = 150
        TH = int(TW * lado_y / lado_x)
        KW = 300
        KH = int(KW * lado_y / lado_x)
        por_linha = min(max(len(fx[4]) for fx in faixas), 16)
        linhas = sum((len(fx[4]) + por_linha - 1) // por_linha for fx in faixas)
        W = max(40 + por_linha * (TW + 6), 40 + max(1, len(chaves)) * (KW + 14), 1700)
        H = 130 + (KH + 70 if chaves else 0) + linhas * (TH + 30) + len(faixas) * 50 + 900
        img = Image.new("RGB", (W, H), FUNDO)
        d = ImageDraw.Draw(img)
        d.text((20, 14), a.titulo, font=fonte(True, 32), fill=TINTA)
        y = 56
        for ln in quebra(d, a.nota or "Tirado do jogo (1 quadro = 1 tick = 1/60 s).", fonte(False, 18), W - 40):
            d.text((20, y), ln, font=fonte(False, 18), fill=TINTA2)
            y += 24
        y += 20
        if chaves:
            d.text((20, y), "CHAVES", font=fonte(True, 20), fill=TINTA)
            y += 28
            for i, (t, rot) in enumerate(chaves):
                x = 20 + i * (KW + 14)
                img.paste(corte(t).resize((KW, KH), Image.LANCZOS), (x, y))
                d.text((x, y + KH + 4), f"{rot}  (t{t})", font=fonte(True, 15), fill=TINTA)
            y += KH + 40
        for rot, f0, f1, fp, fx in faixas:
            cab = f"FOLHA DE TICKS{': ' + rot if rot else ''} (t{f0} a t{fx[-1]}, " + \
                ("todos os ticks)" if fp == 1 else f"um a cada {fp} ticks)")
            d.text((20, y), cab, font=fonte(True, 20), fill=TINTA)
            y += 28
            for i, t in enumerate(fx):
                x = 20 + (i % por_linha) * (TW + 6)
                yy = y + (i // por_linha) * (TH + 30)
                img.paste(corte(t).resize((TW, TH), Image.LANCZOS), (x, yy))
                extra = F[t].get("pose", "") if F[t].get("pose", "") not in ("", "parado") else ""
                if F[t]["cara"] not in ("normal", "esforco"):
                    extra = (extra + " " + F[t]["cara"]).strip()
                d.text((x + 3, yy + 2), f"t{t} {extra}".strip(), font=fonte(True, 13), fill=TINTA)
            y += ((len(fx) + por_linha - 1) // por_linha) * (TH + 30) + 20

        # caminhos (arcos) por cima do quadro do meio, apagado; e as 2 primeiras chaves sobrepostas
        AW = 400
        AH = int(AW * lado_y / lado_x)
        meio = corte(faixa[len(faixa) // 2]).resize((AW, AH), Image.LANCZOS)
        meio = Image.blend(meio, Image.new("RGB", meio.size, FUNDO), 0.6)
        img.paste(meio, (20, y + 28))
        d.text((20, y), f"CAMINHOS t{t0}–t{t1 - 1}", font=fonte(True, 20), fill=TINTA)
        k = AW / (caixa[2] - caixa[0])
        for nome, cor in CAMINHOS:
            pts = [((F[t]["tela"][nome][0] * esc - caixa[0]) * k + 20, (F[t]["tela"][nome][1] * esc - caixa[1]) * k + y + 28)
                   for t in range(t0, t1) if t in F]
            if len(pts) > 1:
                d.line(pts, fill=cor, width=3, joint="curve")
                d.ellipse((pts[0][0] - 4, pts[0][1] - 4, pts[0][0] + 4, pts[0][1] + 4), fill=cor)
        lx, ly = 20, y + 34 + AH
        for nome, cor in CAMINHOS:
            rot = ROTULO.get(nome, nome)
            larg = 26 + int(d.textlength(rot, font=fonte(False, 14)))
            if lx + larg > 20 + AW:
                lx, ly = 20, ly + 20
            d.rectangle((lx, ly + 2, lx + 14, ly + 16), fill=cor)
            d.text((lx + 18, ly), rot, font=fonte(False, 14), fill=TINTA)
            lx += larg
        fim_esq = ly + 30
        ox = 20 + AW + 30
        if len(chaves) >= 2:
            (ta, ra), (tb, rb) = chaves[0], chaves[1]
            sob = Image.blend(corte(ta), corte(tb), 0.5).resize((AW, AH), Image.LANCZOS)
            img.paste(sob, (ox, y + 28))
            d.text((ox, y), f"CHAVES {ra.split()[0]} + {rb.split()[0]} SOMADAS", font=fonte(True, 20), fill=TINTA)
            d.text((ox, y + 34 + AH), "o que ficou borrado é o que mexeu", font=fonte(False, 14), fill=TINTA)
            ox += AW + 30

        # quantas partes mexem a cada tick (faixa medida)
        gx, gy, gw, gh = ox + 10, y + 40, W - ox - 40, 210
        med = [t for t in range(m0, m1) if t in F and t + 1 in F]
        cont = [len(mexe(F[t], F[t + 1], F[t]["chao"])) for t in med]
        total = max(cont + [len([k for k in F[med[0]]["pts"] if not k.startswith("pe_")])])   # no ar os pés contam
        d.text((gx, y), f"PARTES QUE MEXEM A CADA TICK, t{med[0]}–t{med[-1]} (de até {total}; mexer = andar {PARADA} px "
               "ou mais)", font=fonte(True, 18), fill=TINTA)
        d.line((gx, gy + gh, gx + gw, gy + gh), fill=TINTA2, width=1)
        bw = gw / max(1, len(cont))
        for i, c in enumerate(cont):
            hh = gh * c / total
            d.rectangle((gx + i * bw, gy + gh - hh, gx + (i + 1) * bw - (1 if bw > 3 else 0), gy + gh), fill="#30638e")
        d.text((gx, gy + gh + 4), f"t{med[0]}", font=fonte(False, 13), fill=TINTA2)
        d.text((gx + gw - 40, gy + gh + 4), f"t{med[-1]}", font=fonte(False, 13), fill=TINTA2)
        # números
        corrida = maior = 0
        for c in cont:
            corrida = corrida + 1 if c == 0 else 0
            maior = max(maior, corrida)
        def amp(nome):                       # no trecho da 1ª folha de ticks
            vs = [F[t]["pts"][nome] for t in range(t0, t1) if t in F]
            return max(v[1] for v in vs) - min(v[1] for v in vs), max(v[0] for v in vs) - min(v[0] for v in vs)
        ay, ax = amp("cabeca")
        piscadas = sum(1 for t in med if F[t]["cara"] == "meio" and F.get(t - 1, F[t])["cara"] not in ("meio", "fecha"))
        textos = [f"maior trecho com NADA mexendo: {maior} tick(s)",
                  f"partes mexendo por tick: mínimo {min(cont)}, média {sum(cont) / len(cont):.1f}",
                  f"cabeça sobe e desce {ay:.1f} px em t{t0}–t{t1 - 1}" + (f" e vai {ax:.1f} px para os lados" if ax < 40 else "")
                  + " (px de jogo; o bicho tem ~80)",
                  f"piscadas: {piscadas} em {len(med) / 60:.0f} s"]
        if a.antes:
            textos += quebra(d, a.antes, fonte(False, 17), W - gx - 30)
        for i, tx in enumerate(textos):
            d.text((gx, gy + gh + 30 + i * 26), tx, font=fonte(i == 0, 17), fill=TINTA)
        img = img.crop((0, 0, W, max(fim_esq, gy + gh + 30 + len(textos) * 26 + 20)))
        os.makedirs(os.path.dirname(os.path.abspath(a.saida)), exist_ok=True)
        img.save(a.saida)
        print(a.saida, img.size, "| nada mexendo no máximo", maior, "ticks")


if __name__ == "__main__":
    main()
