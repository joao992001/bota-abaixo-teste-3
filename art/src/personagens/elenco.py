"""Prancha do ELENCO (proposta, 2026-12-14): 4 bichos, 4 jeitos de jogar (estilo de variedade do Brawlhalla, sem copiar).

Teste de silhueta (cada bicho reconhecível só pela sombra) + a MESMA caixa de corpo 48×72 para todos + o alcance do golpe
leve ► medido em blocos, atributos com o mesmo orçamento (15 pontos), tempos do leve e do pesado na mesma escala, ideia de
kit (3 especiais + SUPER) e quem ganha de quem. Os desenhos dos 3 bichos novos são silhuetas para aprovar tamanho e
alcance; o desenho final de cada um vem depois, como foi com a capivara. Números: docs/revisoes/elenco_bichos.md.

Uso: python3 art/src/personagens/elenco.py → art/out/personagens/elenco_bichos.png
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import capivara as C  # noqa: E402
import visual as V  # noqa: E402
import coreografia as CO  # noqa: E402

INK, TITULO, FUNDO = "#2a1a2e", "#2a4a58", "#a9e4ec"
PREP_C, ATIVO_C, SEGURA_C, VOLTA_C = "#f2c84b", "#d9534f", "#f0a35e", "#9aa7b0"
K = 2.0          # escala das silhuetas (px de prancha por px de jogo)
TICK = 6.2       # px por tick nas linhas do tempo (mesma escala para todos)

# ---------------------------------------------------------------- os 4 bichos (números: elenco_bichos.md)
ELENCO = [
    dict(id="capivara", nome="CAPI<tspan dx=\"4\">V</tspan>ARA", papel="EQUILIBRADA", cor="#2f8a63", ferramenta="marreta",
         attr=(3, 3, 3, 3, 3), alcance=(42, 91),
         leve=("Cutucão", 3, 2, 3, 4, "3%"), pesado=("Marretada", 24, 4, 6, 8, "14%"),
         mov="corre 9 blocos/s · 1 pulo no ar · peso normal",
         joga=["Boa em tudo: combos garantidos e", "controla o chão com água. É a RÉGUA:", "os outros são medidos contra ela."],
         vence="empata com todos",
         kit=["▼ Tchibum · ► Redemoinho", "▲ Gêiser · ★ Marretão", "(tema ÁGUA · aprovado)"]),
    dict(id="ariranha", nome="ARIRANHA", papel="RÁPIDA", cor="#e0801e", ferramenta="2 chaves inglesas",
         attr=(2, 5, 1, 2, 5), alcance=(24, 60),
         leve=("Beliscão ×4", 2, 1, 2, 3, "2%"), pesado=("Chave dupla", 16, 3, 4, 7, "10%"),
         mov="corre 11 blocos/s · 2 pulos no ar · LEVE (voa +15%)",
         joga=["Entra e sai: sequências longas de", "golpes fracos, persegue no ar.", "Mas é leve: apanhou, voa longe."],
         vence="ganha do Tamanduá · perde do Tatu",
         kit=["▼ Escorregão de barriga · ► Zigue-zague", "▲ Cambalhota dupla · ★ O BANDO", "(tema RIO · a família atravessa a tela)"]),
    dict(id="tamandua", nome="TAMANDUÁ", papel="LONGO ALCANCE", cor="#5462c9", ferramenta="picareta de cabo comprido",
         attr=(3, 2, 5, 3, 2), alcance=(66, 146),
         leve=("Fisgada", 6, 3, 2, 9, "4%"), pesado=("Picaretada", 28, 4, 4, 12, "13%"),
         mov="corre 8,5 blocos/s · 1 pulo no ar · peso normal",
         joga=["Joga de longe: golpes compridos", "e lentos, puxa quem foge. Colado", "nele, não tem golpe bom."],
         vence="ganha do Tatu · perde da Ariranha",
         kit=["▼ Formigueiro (armadilha) · ► Linguada", "▲ Fisga a beirada · ★ ABRAÇO", "(tema LÍNGUA E GARRA · agarra e joga)"]),
    dict(id="tatu", nome="TATU-BOLA", papel="PESADO", cor="#b0482f", ferramenta="britadeira",
         attr=(5, 1, 3, 5, 1), alcance=(30, 84),
         leve=("Trombada", 7, 3, 2, 10, "6%"), pesado=("Britadeira ×3", 30, 8, 4, 12, "18%"),
         mov="corre 7,5 blocos/s · 1 pulo baixo · PESADO (voa −20%)",
         joga=["Aguenta e esmaga: poucos golpes,", "muito fortes; armadura no preparo", "do pesado. Lento e previsível."],
         vence="ganha da Ariranha · perde do Tamanduá",
         kit=["▼ Bola de canhão · ► Boliche (rola)", "▲ Britadeira-foguete · ★ TERREMOTO", "(tema CASCO · vira bola)"]),
]
ATTR = ("Força", "Rapidez", "Alcance", "Peso", "Mobilidade")


# ---------------------------------------------------------------- silhuetas (px de jogo: pés na origem, olhando para +x)
def chave(x, y, ang, L=22):
    """Chave inglesa: cabo + boca aberta."""
    return (f'<g transform="translate({x},{y}) rotate({ang})"><rect x="0" y="-2.6" width="{L}" height="5.2" rx="2.6"/>'
            f'<path d="M{L + 7},-8 A8,8 0 1,0 {L + 7},8 L{L + 7},3.4 A3.6,3.6 0 1,1 {L + 7},-3.4 Z"/></g>')


def ariranha():
    return ('<path d="M-6,-24 C-20,-18 -34,-9 -44,-1 L-35,1.5 C-24,-5 -13,-10 -2,-14 Z"/>'          # rabo chato no chão
            '<ellipse cx="0" cy="-30" rx="12.5" ry="24" transform="rotate(9 0 -30)"/>'                  # corpo comprido
            '<circle cx="8" cy="-57" r="11.5"/><ellipse cx="19" cy="-54" rx="8.5" ry="6.5"/>'          # cabeça + focinho
            '<circle cx="0" cy="-66" r="3.6"/><circle cx="7.5" cy="-68.5" r="3.2"/>'                    # orelhinhas
            '<ellipse cx="-5" cy="-3.5" rx="8" ry="4.6"/><ellipse cx="10" cy="-3.5" rx="8" ry="4.6"/>'  # pés
            '<path d="M5,-40 L22,-36" stroke="#2a1a2e" stroke-width="6.5" stroke-linecap="round"/>'
            '<path d="M2,-32 L18,-24" stroke="#2a1a2e" stroke-width="6.5" stroke-linecap="round"/>'
            + chave(21, -37, -32) + chave(17, -25, 4))


def tamandua():
    return ('<path d="M-8,-32 C-34,-74 -70,-52 -64,-14 C-58,-4 -36,0 -10,-8 Z"/>'                    # rabo-bandeira enorme
            '<ellipse cx="0" cy="-37" rx="16.5" ry="29" transform="rotate(8 0 -37)"/>'                  # corpo
            '<ellipse cx="11" cy="-66" rx="10.5" ry="8"/>'                                              # cabeça
            '<path d="M15,-72 L52,-63 Q56,-61 52,-58.5 L15,-60 Z"/>'                                    # focinho-tubo comprido
            '<circle cx="4" cy="-73" r="3.2"/>'
            '<ellipse cx="-6" cy="-4.5" rx="9" ry="5"/><ellipse cx="11" cy="-4.5" rx="9" ry="5"/>'
            '<path d="M8,-44 L22,-42 M6,-36 L20,-38" stroke="#2a1a2e" stroke-width="6.5" stroke-linecap="round"/>'
            '<path d="M16,-41 L124,-50" stroke="#2a1a2e" stroke-width="5" stroke-linecap="round"/>'     # cabo comprido
            '<rect x="116" y="-57" width="12" height="13" rx="3"/>'                                     # olho da picareta
            '<path d="M104,-82 Q124,-74 124,-50 Q124,-26 104,-16 Q132,-24 133,-50 Q132,-76 104,-82 Z"/>')  # cabeça curva com 2 pontas


def tatu():
    return ('<path d="M-22,-10 L-38,-3 L-22,-5 Z"/>'                                                    # rabinho
            '<ellipse cx="2" cy="-31" rx="22" ry="29"/>'                                                # corpo largo
            '<path d="M-2,-64 C-34,-62 -42,-30 -26,-6 L-6,-8 C-14,-28 -10,-50 4,-58 Z"/>'              # casco nas costas
            '<path d="M-27,-44 L-11,-49 M-31,-30 L-13,-34 M-28,-16 L-12,-20" stroke="' + FUNDO + '" stroke-width="2.2" '
            'opacity="0.55" stroke-linecap="round"/>'                                                   # cintas do casco
            '<ellipse cx="14" cy="-64" rx="11" ry="9"/><path d="M22,-68 L36,-61 L22,-58 Z"/>'          # cabeça + focinho
            '<path d="M6,-70 L4,-86 L12,-72 Z M12,-71 L13,-86 L18,-71 Z"/>'                             # orelhas pontudas
            '<ellipse cx="-8" cy="-4.5" rx="10" ry="5.5"/><ellipse cx="14" cy="-4.5" rx="10" ry="5.5"/>'
            '<path d="M14,-42 L28,-50 M12,-34 L28,-42" stroke="#2a1a2e" stroke-width="7" stroke-linecap="round"/>'
            '<rect x="24" y="-60" width="22" height="5" rx="2.5"/>'                                     # alça da britadeira
            '<rect x="29" y="-56" width="12" height="40" rx="4"/>'                                       # corpo da britadeira
            '<path d="M33,-16 L37,-16 L35.5,-1 Z"/>')                                                    # ponteira


def capivara_silh():
    return f'<g filter="url(#silh)">{C.draw(dict(CO.GUARDA), C.PLAYER[0])}</g>'


DESENHO = {"capivara": capivara_silh, "ariranha": ariranha, "tamandua": tamandua, "tatu": tatu}


# ---------------------------------------------------------------- peças da prancha
def lb(x, y, t, size=20, col=INK, anchor="middle", weight=700):
    return C.label(x, y, t, size, col, anchor, weight)


def pontos(x, y, val, cor):
    return "".join(f'<circle cx="{x + i * 24}" cy="{y}" r="8.5" fill="{cor if i < val else "#ffffff"}" '
                   f'opacity="{1 if i < val else 0.6}"/>' for i in range(5))


def linha_tempo(x, y, nome, prep, ativo, segura, volta, dano, cor):
    o = lb(x, y - 8, f"{nome} · {prep + ativo + segura + volta} t · {dano}", 17, INK, "start", 600)
    cx = x
    for n, c in ((prep, PREP_C), (ativo, ATIVO_C), (segura, SEGURA_C), (volta, VOLTA_C)):
        if n:
            o += f'<rect x="{cx:.1f}" y="{y}" width="{n * TICK - 1.5:.1f}" height="16" rx="4" fill="{c}"/>'
            cx += n * TICK
    return o


def regua(x0, y, alc, cor):
    """Régua em blocos de 64 px a partir do centro do corpo + a faixa do golpe leve ►."""
    a0, a1 = alc
    o = f'<rect x="{x0 + a0 * K:.1f}" y="{y - 30}" width="{(a1 - a0) * K:.1f}" height="22" rx="6" fill="{cor}" opacity="0.85"/>'
    o += lb(x0 + (a0 + a1) / 2 * K, y - 14, "leve ►", 15, "#ffffff")
    o += f'<path d="M{x0},{y} H{x0 + 138 * K:.0f}" stroke="{INK}" stroke-width="2.4"/>'
    for i in range(3):
        xx = x0 + i * 64 * K
        o += f'<path d="M{xx:.0f},{y - 6} V{y + 6}" stroke="{INK}" stroke-width="2.4"/>'
        if i:
            o += lb(xx, y + 24, f"{i} bloco{'s' if i > 1 else ''}", 15, INK, "middle", 500)
    return o


def cartao(i, b):
    x, y, w, h = 30 + i * 472, 150, 448, 1150
    cor = b["cor"]
    o = C.card(x, y, w, h)
    o += f'<rect x="{x}" y="{y}" width="{w}" height="54" rx="22" fill="{cor}"/><rect x="{x}" y="{y + 30}" width="{w}" height="24" fill="{cor}"/>'
    o += lb(x + w / 2, y + 38, b["papel"], 28, "#ffffff")
    o += lb(x + w / 2, y + 102, b["nome"], 38) + lb(x + w / 2, y + 132, b["ferramenta"], 19, TITULO, "middle", 500)
    # palco: silhueta + caixa do corpo igual para todos + régua de alcance
    gx, gy = x + 150, y + 420
    o += f'<rect x="{x + 14}" y="{y + 150}" width="{w - 28}" height="386" rx="16" fill="#ffffff" opacity="0.45"/>'
    o += f'<path d="M{x + 24},{gy} H{x + w - 24}" stroke="#c9b48e" stroke-width="10" stroke-linecap="round"/>'
    o += f'<g transform="translate({gx},{gy}) scale({K})" fill="{INK}">{DESENHO[b["id"]]()}</g>'
    o += (f'<rect x="{gx - 24 * K:.1f}" y="{gy - 72 * K:.1f}" width="{48 * K:.1f}" height="{72 * K:.1f}" fill="none" '
          f'stroke="{cor}" stroke-width="2.6" stroke-dasharray="9 6"/>')
    o += regua(gx, gy + 58, b["alcance"], cor)
    # atributos
    ya = y + 560
    for j, (nome, v) in enumerate(zip(ATTR, b["attr"])):
        o += lb(x + 40, ya + j * 34 + 6, nome, 19, INK, "start", 600) + pontos(x + 210, ya + j * 34, v, cor)
    o += lb(x + w / 2, ya + 186, b["mov"], 16, TITULO, "middle", 500)
    # como joga
    o += C.text_block(x + 30, y + 790, b["joga"], 19, INK, 1.4, 500)
    o += lb(x + w / 2, y + 885, b["vence"], 18, cor, "middle", 700)
    # tempos (mesma escala)
    o += linha_tempo(x + 30, y + 930, *b["leve"], cor) + linha_tempo(x + 30, y + 985, *b["pesado"], cor)
    # kit
    o += lb(x + 30, y + 1040, "ideia de kit (especial + direção · SUPER)", 16, TITULO, "start", 600)
    o += C.text_block(x + 30, y + 1068, b["kit"], 17, INK, 1.4, 500)
    return o


def ciclo(cx, cy):
    """Quem ganha de quem: ariranha → tamanduá → tatu → ariranha; capivara no meio."""
    pts = {"ariranha": (cx, cy - 74), "tamandua": (cx + 104, cy + 62), "tatu": (cx - 104, cy + 62)}
    cores = {b["id"]: b["cor"] for b in ELENCO}
    nomes = {"ariranha": "Ariranha", "tamandua": "Tamanduá", "tatu": "Tatu"}
    o = ""
    for a, bb in (("ariranha", "tamandua"), ("tamandua", "tatu"), ("tatu", "ariranha")):
        (x0, y0), (x1, y1) = pts[a], pts[bb]
        dx, dy = x1 - x0, y1 - y0
        n = (dx * dx + dy * dy) ** 0.5
        ux, uy = dx / n, dy / n
        sx, sy, ex, ey = x0 + ux * 46, y0 + uy * 46, x1 - ux * 52, y1 - uy * 52
        o += (f'<path d="M{sx:.0f},{sy:.0f} L{ex:.0f},{ey:.0f}" stroke="{INK}" stroke-width="4"/>'
              f'<path d="M{ex + uy * 9:.0f},{ey - ux * 9:.0f} L{ex + ux * 16:.0f},{ey + uy * 16:.0f} L{ex - uy * 9:.0f},{ey + ux * 9:.0f} Z" fill="{INK}"/>')
    for k_, (px, py) in pts.items():
        o += f'<circle cx="{px}" cy="{py}" r="42" fill="{cores[k_]}"/>' + lb(px, py + 7, nomes[k_], 17, "#ffffff")
    o += f'<circle cx="{cx}" cy="{cy + 14}" r="36" fill="{cores["capivara"]}"/>' + lb(cx, cy + 10, "Capivara", 15, "#ffffff")
    o += lb(cx, cy + 29, "empata", 13, "#ffffff", "middle", 500)
    return o


def prancha():
    from papel import rough
    from svg import doc
    import piloto as P
    V.usa("C")
    W, H = 1920, 1640
    titulo = lb(W / 2, 64, "ELENCO — 4 bichos, 4 jeitos de jogar (proposta)", 46)
    b = [f'<rect width="{W}" height="{H}" fill="{FUNDO}"/>',
         lb(W / 2, 108, "Mesmo processo e mesmos botões para todos; o que muda são os NÚMEROS e os golpes. Mesmo orçamento: "
            "15 pontos em 5 atributos.", 22, TITULO, weight=500)]
    for i, bicho in enumerate(ELENCO):
        b.append(cartao(i, bicho))
    # rodapé
    y = 1320
    b.append(C.card(30, y, 1860, 300))
    b.append(lb(250, y + 36, "QUEM GANHA DE QUEM", 22, TITULO) + lb(250, y + 58, "seta = ganha de", 15, TITULO, "middle", 500)
             + ciclo(250, y + 178))
    b.append(lb(500, y + 40, "IGUAL PARA TODOS", 22, TITULO, "start"))
    b.append(C.text_block(500, y + 78, [
        "• mesmos botões: leve/pesado + direção, especial + direção, SUPER",
        "• mesma caixa de corpo 48×72 (tracejado): o desenho muda, a caixa não",
        "• mesmas proteções da bíblia: no máx. 3 acertos garantidos, esquiva volta",
        "• régua: alcance do leve ► em blocos de 64 px, a partir do centro do corpo",
        f'• tempos na mesma escala: <tspan fill="{PREP_C}">■</tspan> preparo <tspan fill="{ATIVO_C}">■</tspan> ativo '
        f'<tspan fill="{SEGURA_C}">■</tspan> segura <tspan fill="{VOLTA_C}">■</tspan> volta'], 18, INK, 1.42, 500))
    b.append(lb(1250, y + 40, "PROCESSO DE CADA BICHO (o mesmo da capivara)", 22, TITULO, "start"))
    b.append(C.text_block(1250, y + 78, [
        "1. desenho do bicho (prancha de design)",
        "2. definição: 8 golpes da matriz + kit, em ticks",
        "3. vídeo tick a tick lutando contra a capivara",
        "4. fichas  ·  5. números + garantias",
        "6. jogo: só quando você liberar",
        "5º bicho depois (opcional): lobo-guará com pá, arremessa de longe"], 18, INK, 1.42, 500))
    b.append(lb(W - 40, H - 12, "silhuetas = tamanho e alcance para aprovar; o desenho final de cada bicho vem depois", 15,
                TITULO, "end", 500))
    defs = rough(seed=8, scale=0.7, freq=0.08) + V.filtros(C.PLAYER) + (
        f'<filter id="silh"><feFlood flood-color="{INK}"/><feComposite in2="SourceAlpha" operator="in"/></filter>'
        f'<style>@font-face{{font-family:"Fredoka";src:url(data:font/woff2;base64,{P.FONTE}) format("woff2");}}</style>')
    nomes = "".join(lb(30 + i * 472 + 224, 150 + 102, bb["nome"], 38) for i, bb in enumerate(ELENCO))
    corpo = "".join(b)
    for i, bb in enumerate(ELENCO):                     # nomes fora do filtro rough (o "IV" da Fredoka)
        corpo = corpo.replace(lb(30 + i * 472 + 224, 150 + 102, bb["nome"], 38), "")
    return doc(W, H, f'<g filter="url(#rough)">{corpo}</g>{titulo}{nomes}', defs), W, H


if __name__ == "__main__":
    from svg import queue, render_all
    svg, W, H = prancha()
    queue(svg, f"{C.SRC}/elenco.svg", f"{C.OUT}/elenco_bichos.png", W, H, 1)
    print("prancha:", render_all())
