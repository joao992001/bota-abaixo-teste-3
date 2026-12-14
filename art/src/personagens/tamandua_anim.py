"""Vídeo demonstrativo do TAMANDUÁ-BANDEIRA topógrafo (2026-12-14): os 8 golpes da matriz, a Fincada, a esquiva
"se cobre com o rabo" e o kit (▼ Formigueiro, ► Linguada, ▲ Fisga e sobe, ★ Abraço), desenhados tick a tick, contra a
capivara, com a MESMA simulação do animatic, do kit, da ariranha e do tatu (física, acerto, congelada, preso/lançado,
proteções).

Definição: docs/revisoes/golpes_tamandua.md (aprovada, cabo 52). Os números moram aqui (MOV, KIT) até as fichas; nada
disto está no jogo nem em data/golpes.json. Não mexe em animatic.py, piloto.py, kit_anim.py nem tatu_anim.py: estende a
CenaKit (como o tatu_anim.py).

As caixas de acerto seguem o DESENHO da picareta (cabeça, bico e pá, com a "pega"): o alcance medido sai em
`python3 tamandua_anim.py alcance` e é comparado com o da definição no doc (§5).

Uso: python3 art/src/personagens/tamandua_anim.py             → art/out/personagens/tamandua_demo.mp4 (as cenas todas)
     python3 art/src/personagens/tamandua_anim.py 3           → só a cena 3 (art/out/personagens/tamandua_cena3.mp4)
     python3 art/src/personagens/tamandua_anim.py 3 10,20,30  → cena 3, só esses ticks em PNG (art/out/personagens/tamandua_demo/)
     python3 art/src/personagens/tamandua_anim.py log [1,2]   → só simula e imprime os eventos
     python3 art/src/personagens/tamandua_anim.py garantias   → confere as rotas garantidas (distâncias × %)
     python3 art/src/personagens/tamandua_anim.py alcance     → mede até onde cada golpe de chão pega (centro a centro)
"""
import math
import os
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import animatic as AN  # noqa: E402
import piloto as P  # noqa: E402
import atuacao as AT  # noqa: E402
import capivara as C  # noqa: E402
import visual as V  # noqa: E402
import coreografia as CO  # noqa: E402
import kit_anim as KA  # noqa: E402
import tamandua as M  # noqa: E402
import golpes_tamandua as GM  # noqa: E402
from svg import doc, queue, render_all  # noqa: E402

W, H = P.W, P.H
DT = AN.DT
OURO = KA.OURO
INK = C.INK

# ---------------------------------------------------------------- quem ele é (golpes_tamandua.md §1)
RUN_TAM = 544.0                  # 8,5 blocos/s (capivara 9 = 576)
RUN_CAPI = AN.RUN
PULOS_AR = 1                     # peso normal, 1 pulo no ar (igual à capivara)
LARG = {"capivara": 44.0, "tamandua": 60.0}   # caixa de empurrão = soma das duas larguras (o focinho dele vai ~66 px à frente)
PERNA_TAM = sum(M.RIG["leg"][:2]) - 0.4
SPC = (0, -40)                   # centro do giro do corpo dele
L_PIC = M.PONTA_PIC              # da pegada da frente ao olho da picareta (52)
RECARGA = {"formigueiro": 300, "linguada": 180, "fisga": 180, "pesado": 60}
FOCINHO = (60.0, -60.0)          # ponta do focinho na guarda (de onde sai a língua)


def tam(f):
    return getattr(f, "bicho", "capivara") == "tamandua"


def par(a, b):
    return LARG[getattr(a, "bicho", "capivara")] + LARG[getattr(b, "bicho", "capivara")]


# ---------------------------------------------------------------- poses (tool = pegada da frente: x, y, ângulo)
def Q(base="parado", **kw):
    p = dict(M.POSES[base])
    for k in ("fx", "fx_b", "free", "hand_free", "rabo_frente"):
        p.pop(k, None)
    if "air" not in kw:
        p.pop("air", None)
    p.setdefault("pega", 0.0)
    p["tool_back"] = False
    p.update(kw)
    return p


def K(t, p, cv="io"):
    return (t, p, cv)


RABO_G = ((-34, -22), (-50, -12))
GUARDA = Q(lean=6, tool=(14, -50, -66), feet=[(-10, 0, 5), (12, 0, 0)], face="esforco", rabo=RABO_G, ear=4)
APANHA = Q(lean=-18, head=-12, sq=0.9, tool=(4, -50, -130), tool_back=True, feet=[(-11, 0, -10), (10, -2, 15)],
           face="apanha", rabo=((-30, -4), (-44, 6)), ear=20)
RODA = Q("queda", lean=-10, tool=(4, -52, -150), tool_back=True, feet=[(-12, -6, -30), (10, -10, 30)], face="apanha",
         spin_c=SPC)
TRAVADO = Q(lean=-14, head=-10, tool=(4, -54, -100), face="susto", feet=[(-12, 0, -5), (10, 0, 5)])
POUSO = Q("pouso", pega=0.0)
SOBE = Q("pulo", lean=4, face="esforco", ear=-14, tool_back=True)
TOPO = Q("pulo", lean=0, sq=1.02, tool=(18, -52, -60), face="normal", feet=[(-8, -6, 30), (6, -4, 20)], ear=0)
CAI = Q("queda", lean=-6, ear=26, tool_back=True)
ESQUIVA = dict(M.POSES["esquiva"], pega=0.0)


def pose_ar(vy):
    if vy < -300:
        return CO.lerp(SOBE, TOPO, max(0.0, min(1.0, (vy + 900) / 600)) * 0.5)
    if vy < 250:
        return CO.lerp(SOBE, TOPO, (vy + 300) / 550) if vy < 0 else CO.lerp(TOPO, CAI, vy / 250 * 0.5)
    return CO.lerp(TOPO, CAI, min(1.0, 0.5 + vy / 1200))


def _ciclo_corrida():
    """Corrida dele: passos compridos, a picareta deitada atrás no ombro, o rabo-bandeira balançando."""
    import anima as AM
    near = [(Q("corre_contato", tool_back=True), 3),
            (Q("corre_contato", tool_back=True, dy=3, sq=0.94, feet=[(-12, -5, 45), (12, 0, 0)]), 2),
            (Q("corre_passagem", tool_back=True), 3),
            (Q("corre_passagem", tool_back=True, dy=-4, sq=1.04, feet=[(9, -6, -5), (-8, -3, 35)]), 2)]
    keys = []
    for lado in (0, 1):
        for k, n in near:
            kk = dict(k, face="esforco")
            if lado:
                kk["feet"] = [k["feet"][1], k["feet"][0]]
            keys.append((kk, n, "io"))
    return AM.secondary(AM.build(keys, loop=True), loop=True)


CORRE = _ciclo_corrida()
CORRE_LANCA = Q("rapido", lean=24, tool=(36, -44, -2), pega=17, feet=[(-16, 0, 25), (15, 0, -5)], face="esforco",
                rabo=((-36, -34), (-58, -38)), ear=-10)


# ---------------------------------------------------------------- a matriz (golpes_tamandua.md §2)
def _fisgada():
    return [K(0, Q(lean=2, tool=(20, -46, -10), face="forca", feet=[(-11, 0, 5), (12, 0, 0)], rabo=RABO_G)),
            K(5, Q(lean=-6, sq=1.03, tool=(12, -48, -14), face="forca", head=-4, feet=[(-12, 0, 5), (12, 0, 0)],
                   ear=-10, rabo=((-30, -30), (-44, -26)))),
            K(6, Q(dx=3, lean=16, tool=(34, -46, 0), pega=12, face="grito", head=4, feet=[(-13, 0, 10), (14, 0, 0)],
                   ear=10, rabo=((-36, -24), (-54, -20))), "in"),
            K(8, Q(dx=4, lean=20, tool=(40, -46, 4), pega=17, face="grito", head=6, feet=[(-14, 0, 10), (15, 0, 0)],
                   ear=14, rabo=((-38, -22), (-56, -18)))),
            K(10, Q(dx=4, lean=19, tool=(39, -46, 6), pega=17, face="satisfeito", head=4, feet=[(-14, 0, 10), (15, 0, 0)],
                    ear=10)),
            K(20, GUARDA, "out")]


def _varrida():
    return [K(0, Q(dx=4, lean=18, tool=(36, -48, 0), pega=14, face="forca", feet=[(-14, 0, 10), (15, 0, 0)])),
            K(5, Q(dx=2, lean=-4, sq=1.04, tool=(20, -58, -52), pega=6, face="forca", head=-6, ear=-12,
                   feet=[(-13, 0, 5), (13, 0, 0)], rabo=((-30, -30), (-44, -30)))),
            K(6, Q(dx=4, lean=12, tool=(32, -56, -30), pega=12, face="grito", head=0, ear=4,
                   feet=[(-14, 0, 10), (15, 0, 0)]), "in"),
            K(8, Q(dx=6, lean=22, sq=0.95, dy=2, tool=(38, -46, 10), pega=16, face="grito", head=6, ear=16,
                   feet=[(-15, 0, 10), (16, 0, 0)], rabo=((-38, -26), (-56, -26))), "lin"),
            K(9, Q(dx=6, lean=24, sq=0.93, dy=3, tool=(36, -40, 30), pega=16, face="grito", head=8, ear=20,
                   feet=[(-15, 0, 10), (16, 0, 0)])),
            K(13, Q(dx=5, lean=20, sq=0.95, dy=2, tool=(32, -38, 40), pega=12, face="satisfeito",
                    feet=[(-15, 0, 10), (16, 0, 0)])),
            K(24, GUARDA, "out")]


def _arco():
    """Anti-aéreo: a picareta sai de trás, passa por cima da cabeça e varre a frente, do alto para a altura do peito."""
    return [K(0, Q(lean=0, tool=(16, -40, 60), face="forca", feet=[(-11, 0, 0), (12, 0, 0)])),
            K(6, Q(lean=-8, sq=0.9, dy=4, tool=(-6, -36, 160), tool_back=True, face="forca", head=-4, ear=-12,
                   feet=[(-12, 0, 0), (12, 0, 0)], rabo=((-30, -8), (-46, 0)))),
            K(7, Q(dx=2, lean=-6, sq=1.04, tool=(6, -58, -140), pega=4, face="grito", head=-10, ear=-14, look=(1, -2),
                   feet=[(-11, 0, 0), (12, 0, 0)]), "in"),
            K(8, Q(dx=3, lean=4, sq=1.08, tool=(16, -62, -90), pega=10, face="grito", head=-12, ear=-18, look=(1, -2),
                   feet=[(-10, 0, 5), (12, 0, 0)], rabo=((-32, -20), (-48, -16))), "lin"),
            K(9, Q(dx=4, lean=14, sq=1.04, tool=(28, -58, -48), pega=16, face="grito", head=-6, ear=-10, look=(1, -1),
                   feet=[(-12, 0, 10), (14, 0, 0)]), "lin"),
            K(10, Q(dx=4, lean=18, sq=1.0, tool=(34, -54, -24), pega=17, face="grito", head=-2, ear=-4,
                    feet=[(-13, 0, 10), (15, 0, 0)])),
            K(13, Q(dx=4, lean=14, sq=1.0, tool=(32, -54, -20), pega=14, face="satisfeito", feet=[(-13, 0, 10), (15, 0, 0)])),
            K(23, GUARDA, "out")]


def _varrepe():
    return [K(0, Q(lean=4, sq=0.94, dy=2, tool=(18, -40, 0), face="forca", feet=[(-12, 0, 0), (12, 0, 0)])),
            K(5, Q(lean=-4, sq=0.88, dy=5, tool=(8, -36, -18), face="forca", head=-4, ear=-12,
                   feet=[(-13, 0, 0), (13, 0, 0)], rabo=((-32, -16), (-48, -8)))),
            K(6, Q(dx=3, lean=16, sq=0.86, dy=5, tool=(30, -26, 6), pega=10, face="esforco", ear=14,
                   feet=[(-14, 0, 10), (15, 0, 0)]), "in"),
            K(8, Q(dx=4, lean=20, sq=0.84, dy=6, tool=(34, -22, 12), pega=14, face="esforco", ear=18,
                   feet=[(-14, 0, 10), (15, 0, 0)], rabo=((-36, -14), (-54, -8)))),
            K(10, Q(dx=4, lean=18, sq=0.86, dy=5, tool=(33, -23, 12), pega=14, face="satisfeito",
                    feet=[(-14, 0, 10), (15, 0, 0)])),
            K(21, GUARDA, "out")]


def _investida():
    return [K(0, CORRE_LANCA),
            K(4, Q("rapido", lean=10, tool=(20, -46, -6), pega=4, face="forca", feet=[(-15, 0, 15), (14, 0, -5)],
                   rabo=((-36, -30), (-56, -30)), ear=-14)),
            K(5, Q("rapido", lean=28, dy=2, head=-8, tool=(38, -42, -2), pega=17, feet=[(-17, 0, 25), (15, 0, -5)],
                   face="grito", rabo=((-36, -34), (-58, -38)), ear=10), "in"),
            K(10, Q("rapido", lean=30, dy=2, head=-8, tool=(40, -41, 0), pega=17, feet=[(-17, 0, 25), (15, 0, -5)],
                    face="grito", rabo=((-36, -36), (-58, -40)), ear=12)),
            K(13, Q("rapido", lean=20, dy=1, tool=(34, -42, 4), pega=12, feet=[(-15, 0, 15), (15, 0, 0)],
                    face="satisfeito", ear=8)),
            K(25, GUARDA, "out")]


def _moinho():
    base = dict(lean=6, feet=[(-6, -6, 35), (6, -4, 20)], ear=-10, rabo=((-32, -14), (-46, -2)))
    giro = [(-60, False), (-10, False), (40, False), (100, False), (160, True), (220, True), (280, True)]
    keys = [K(0, Q("pulo", tool=(14, -50, -100), face="forca", **base)),
            K(3, Q("pulo", tool=(10, -52, -130), face="forca", **dict(base, lean=-4)))]
    for i, (ang, atras) in enumerate(giro):
        keys.append(K(4 + i, Q("pulo", tool=(16, -48, ang), tool_back=atras, face="grito", **base),
                      "in" if i == 0 else "lin"))
    keys += [K(12, Q("pulo", tool=(18, -50, -40), face="satisfeito", **base)), K(20, TOPO, "out")]
    return keys


def _bicada():
    pe = [(-6, -2, 10), (8, -2, -5)]
    return [K(0, Q("queda", lean=-6, tool=(10, -56, -70), face="forca", ear=-12, feet=pe)),
            K(4, Q("queda", lean=-10, sq=1.04, tool=(6, -60, -110), face="forca", ear=-16, head=-6, feet=pe)),
            K(5, Q("queda", lean=4, head=6, tool=(16, -56, 40), pega=8, face="grito", ear=24, feet=pe), "in"),
            K(7, Q("queda", lean=6, head=10, tool=(18, -54, 72), pega=12, face="grito", ear=28, feet=pe)),
            K(10, Q("queda", lean=4, head=6, tool=(18, -54, 76), pega=12, face="satisfeito", ear=20, feet=pe)),
            K(21, CAI, "out")]


def _picaretada(prep, erro=False):
    """Pesado: a picareta sobe por trás da cabeça (prep), desce num arco enorme e crava lá na frente."""
    keys = [K(0, Q(lean=2, tool=(18, -48, -20), face="forca", feet=[(-12, 0, 5), (12, 0, 0)]))]
    if prep > 14:
        keys += [K(prep // 3, Q("pesado_prep", lean=-8, sq=1.02, tool=(-4, -52, 220), tool_back=True, face="forca",
                                pega=0.0, head=2)),
                 K(prep - 1, Q("pesado_prep", lean=-16, sq=1.08, dy=-1, tool=(-8, -54, 236), tool_back=True,
                               face="forca", pega=0.0, head=6, ear=-16, rabo=((-30, -24), (-44, -18))))]
    else:
        keys += [K(prep - 1, Q("pesado_prep", lean=-14, sq=1.06, tool=(-8, -54, 232), tool_back=True, face="forca",
                               pega=0.0, head=4, ear=-14))]
    bate = dict(dx=6, lean=24, sq=0.88, dy=4, head=-4, face="grito", feet=[(-14, 0, 15), (16, 0, 0)], ear=20,
                rabo=((-38, -32), (-56, -36)))
    keys += [K(prep, Q(tool=(10, -70, -80), pega=4, **dict(bate, lean=6, sq=1.02, dy=0)), "in"),
             K(prep + 1, Q(tool=(26, -58, -24), pega=10, **dict(bate, lean=16, sq=0.94, dy=2)), "lin"),
             K(prep + 2, Q(tool=(32, -40, 26), pega=14, **bate), "lin"),
             K(prep + 3, Q(tool=(32, -36, 34), pega=14, **dict(bate, sq=0.86, dy=5)))]
    fim = prep + 3
    if not erro:
        keys += [K(fim + 4, Q(tool=(31, -36, 36), pega=14, **dict(bate, face="satisfeito", lean=20))),
                 K(fim + 4 + 12, GUARDA, "out")]
    else:      # errou: a picareta finca no chão e ele puxa, puxa (30 ticks)
        keys += [K(fim + 4, Q(tool=(30, -34, 40), pega=14, **dict(bate, face="susto", lean=26, sq=0.84, dy=6))),
                 K(fim + 4 + 16, Q(tool=(26, -38, 40), pega=10, **dict(bate, face="esforco", lean=-6, sq=1.04, dy=0,
                                                                     dx=0))),
                 K(fim + 4 + 22, Q(tool=(30, -34, 40), pega=14, **dict(bate, face="tonto", lean=20, sq=0.9, dy=3))),
                 K(fim + 4 + 30, GUARDA, "out")]
    return keys


def _ancora():
    return [K(0, Q("queda", lean=-6, tool=(8, -58, -90), face="forca", ear=-12, feet=[(-6, -6, 20), (8, -8, 10)])),
            K(9, Q("pesado_prep", air=0, lean=-14, sq=1.06, tool=(-6, -54, 228), tool_back=True, face="forca",
                   ear=-18, feet=[(-6, -6, 20), (8, -8, 10)])),
            K(10, Q("queda", lean=4, head=8, tool=(14, -58, 20), pega=8, face="grito", ear=24,
                    feet=[(-6, -6, 10), (8, -8, 0)]), "in"),
            K(12, Q("queda", lean=8, head=12, tool=(16, -46, 76), pega=12, face="grito", ear=28,
                    feet=[(-6, -6, 10), (8, -8, 0)])),
            K(19, Q("queda", lean=8, head=10, tool=(16, -46, 78), pega=12, face="satisfeito", ear=22,
                    feet=[(-6, -6, 10), (8, -8, 0)])),
            K(35, CAI, "out")]


def _g(nome, botao, prep, ativo, segura, volta, congela, atordoa, dano, ang, forca, por, reacao, **kw):
    return dict(nome=nome, botao=botao, prep=prep, ativo=ativo, segura=segura, volta=volta, congela=congela,
                atordoa=atordoa, dano=dano, angulo=ang, forca=forca, forca_por=por, reacao=reacao, **kw)


# acerta: pontos da picareta (u ao longo do cabo a partir da pegada da frente, v para o lado do bico, raio)
CAB = ((L_PIC, 0, 13), (L_PIC - 1, 12, 11), (L_PIC - 2, 22, 10))          # cabeça + bico
CAB_PA = CAB + ((L_PIC + 1, -10, 10),)                                     # + a pá (golpes que passam por cima)
CAB_CABO = CAB + ((30, 0, 8), (12, 0, 8))                                  # + o cabo (varre)
MOV = {
    "fisgada": _g("Fisgada", "leve", 6, 3, 2, 9, 2, 18, 4, 10, 150, 0.3, "encolhe", chaves=_fisgada(),
                  passo={5: 3, 6: 4, 7: 3}, acerta=CAB, encadeia={"fisgada": "varrida", "picaretada": "fincada"}),
    "varrida": _g("Varrida", "leve", 6, 4, 3, 11, 3, None, 6, 30, 700, 7.0, "lancado", chaves=_varrida(),
                  passo={0: 4, 1: 5, 2: 5, 3: 5, 4: 5, 5: 4, 6: 4, 7: 3, 8: 3}, acerta=CAB_CABO, grande=True),
    "arco": _g("Arco alto", "leve", 7, 4, 2, 10, 3, None, 6, 80, 750, 7.0, "lancado", chaves=_arco(),
               passo={0: 4, 1: 5, 2: 5, 3: 5, 4: 4, 5: 4, 6: 4, 7: 4, 8: 3}, acerta=CAB_PA + ((30, 0, 9),), grande=True,
               pulo_cancela=True),
    "varrepe": _g("Varre-pé", "leve", 6, 3, 2, 10, 2, 14, 5, 70, 450, 2.0, "levanta", chaves=_varrepe(),
                  passo={5: 3, 6: 3}, acerta=CAB_CABO, encadeia={"arco": "arco"}),
    "investida": _g("Investida", "leve", 5, 6, 0, 14, 3, None, 6, 20, 800, 8.0, "lancado", chaves=_investida(),
                    acerta=CAB, grande=True),
    "moinho": _g("Moinho", "leve", 4, 6, 2, 8, 2, 12, 5, 50, 350, 1.0, "encolhe", chaves=_moinho(), ar=True, paira=10,
                 acerta=CAB_PA, encadeia={"bicada": "bicada"}, pulo_cancela=True),
    "bicada": _g("Bicada", "leve", 5, 4, 2, 10, 3, None, 6, -60, 650, 6.0, "cravado", chaves=_bicada(), ar=True,
                 acerta=CAB_PA, grande=True),
    "picaretada": _g("Picaretada", "pesado", 28, 4, 4, 12, 5, None, 13, 45, 1100, 13.0, "lancado",
                     chaves=_picaretada(28), chaves_erro=_picaretada(28, True), volta_erro=30,
                     passo={27: 4, 28: 5, 29: 5, 30: 3}, acerta=CAB_PA),
    "fincada": _g("Fincada", "pesado", 10, 4, 4, 12, 5, None, 11, 45, 1050, 12.0, "lancado",
                  chaves=_picaretada(10), chaves_erro=_picaretada(10, True), volta_erro=30,
                  passo={0: 4, 1: 4, 2: 5, 3: 5, 4: 5, 5: 4, 6: 3, 7: 3, 8: 3, 9: 3, 10: 4, 11: 4, 12: 3}, acerta=CAB_PA),
    "ancora": _g("Âncora", "pesado", 10, 5, 4, 16, 5, None, 12, -75, 1000, 10.0, "cravado", chaves=_ancora(), ar=True,
                 volta_erro=24),
}
for _n in ("picaretada", "fincada", "ancora"):
    MOV[_n]["grande"] = True
GOLPE_DE = {"Picaretada": "picaretada", "Fincada": "fincada"}

# ---------------------------------------------------------------- o kit (golpes_tamandua.md §3)
KIT = {
    "formigueiro": _g("Formigueiro", "leve", 12, 0, 0, 12, 2, 40, 4, 0, 0, 0.0, "encolhe"),
    "linguada": _g("Linguada", "leve", 8, 10, 0, 16, 2, 30, 3, 0, 0, 0.0, "encolhe"),
    "fisga": _g("Fisga e sobe", "leve", 6, 14, 0, 16, 2, None, 5, 80, 600, 4.0, "lancado"),
    "abraco": _g("Abraço", "leve", 10, 20, 30, 10, 3, 60, 3, 0, 0, 0.0, "encolhe"),
    "abraco3": _g("Abraço!", "pesado", 0, 0, 0, 0, 6, None, 12, 135, 1100, 13.0, "lancado"),
}
FORMIGA_DUR = 360                # 6 s no chão
FORMIGA_DX = 64.0                # 1 bloco à frente
LINGUA_MAX = 256.0               # 4 blocos
LINGUA_PARA = 100.0              # puxa para ~100 px dele (o ponto da Fisgada)
FISGA_ALCANCE = 192.0            # fisga beirada até 3 blocos
FISGA_SOBE = 96.0                # sem beirada: sobe 1,5 bloco
ABRACO_VEL = 6.4                 # px por tick: 20 ticks ≈ 2 blocos

for _k, _v in list(MOV.items()) + list(KIT.items()):
    KA.GOLPE["tam_" + _k] = {c: _v[c] for c in ("nome", "botao", "congela", "atordoa", "dano", "angulo", "forca",
                                                 "forca_por", "reacao")}
    if _v.get("paira"):
        KA.GOLPE["tam_" + _k]["paira"] = _v["paira"]
V.ONO.update({"Fisgada": "TIC!", "Varrida": "VAPT!", "Arco alto": "TUNC!", "Varre-pé": "ZÁS!", "Investida": "TCHUM!",
              "Moinho": "VRUM!", "Bicada": "TOC!", "Picaretada": "CRÁC!", "Fincada": "CRÁC!", "Âncora": "PÁ-TUM!",
              "Formigueiro": "PINICA!", "Linguada": "SLURP!", "Fisga e sobe": "FISGOU!", "Abraço": "APERTA!",
              "Abraço!": "VAI!"})
GRANDES = {"Varrida", "Arco alto", "Investida", "Bicada", "Picaretada", "Fincada", "Âncora", "Abraço!"}


def fases(g, erro=False):
    v = g.get("volta_erro", g["volta"]) if erro else g["volta"]
    return [("prep", g["prep"]), ("ativo", g["ativo"]), ("segura", g["segura"]), ("volta", v)]


def fase_de(g, t, erro=False):
    acc = 0
    for nome, n in fases(g, erro):
        if t < acc + n:
            return nome
        acc += n
    return None


def total(g, erro=False):
    return sum(n for _, n in fases(g, erro))


# ---------------------------------------------------------------- caixas de acerto pela picareta (com a pega)
def _tf(pose, p):
    sp = pose.get("spin", 0.0)
    if sp:
        cx, cy = pose.get("spin_c", SPC)
        p = C.add(C.rot((p[0] - cx, p[1] - cy), sp), (cx, cy))
    return (p[0], p[1] + pose.get("air", 0.0))


def na_picareta(pose, u, v=0.0):
    x, y, ang = pose["tool"]
    return _tf(pose, C.add((x, y), C.rot((u + pose.get("pega", 0.0), v), ang)))


def caixas_picareta(pose, acerta):
    out = []
    for u, v, pad in acerta:
        cx, cy = na_picareta(pose, u, v)
        out.append((cx - pad, cy - pad, cx + pad, cy + pad))
    return out


# ---------------------------------------------------------------- lutador com piso (a viga do "Fisga e sobe")
class Lut(AN.Lutador):
    piso = 0.0

    def no_chao(s):
        return s.y >= s.piso - 0.01


# ---------------------------------------------------------------- a cena
class CenaTam(KA.CenaKit):
    def __init__(s, *a, vigas=(), **kw):
        super().__init__(*a, **kw)
        s.vigas = list(vigas)                    # (x0, x1, topo): viga pendurada no guindaste
        s.formigas = []                          # armadilhas no chão: {dono, x, t, fim, presos}
        for f in s.L:
            if tam(f):
                f.cd = {k: 0 for k in RECARGA}
                f.pulos_ar = PULOS_AR

    # ----- números dele (corrida) só enquanto age
    def _dele(s, f, fn, *a):
        if not tam(f):
            return fn(*a)
        AN.RUN = RUN_TAM
        try:
            return fn(*a)
        finally:
            AN.RUN = RUN_CAPI

    # ----- botões
    def resolve_tam(s, f, botao, dirx):
        chao = f.no_chao()
        if botao == "leve":
            if chao:
                if dirx == "cima":
                    return "arco"
                if dirx == "baixo":
                    return "varrepe"
                if abs(f.vx) > RUN_TAM * AN.CTRL["combo"]["corrida_vel"] and not f.esp:
                    return "investida"
                return "fisgada"
            return "bicada" if dirx == "baixo" else "moinho"
        return "picaretada" if chao else "ancora"

    def tenta_(s, f, acao):
        if not tam(f):
            return super().tenta_(f, acao)
        tipo, arg = acao[0], acao[1] if len(acao) > 1 else None
        e = f.esp
        if f.congela or f.travado or f.preso or f.semctrl or f.pouso:
            return False
        if tipo in ("leve", "pesado"):
            nome = s.resolve_tam(f, tipo, arg)
            if e:
                g = MOV.get(e["golpe"])
                if not (g and e.get("acertou") and e["fase"] == "segura" and nome in g.get("encadeia", {})):
                    return False
                nome = g["encadeia"][nome]
            elif not f.livre():
                return False
            if MOV[nome]["botao"] == "pesado" and f.cd["pesado"] > 0:
                s.texto(f, "recarregando")
                return True
            s.comeca_tam(f, nome)
            return True
        if tipo == "pulo" and e:
            g = MOV.get(e["golpe"], {})
            if not (g.get("pulo_cancela") and e.get("acertou") and e["fase"] in ("segura", "volta")):
                return False
            s.fim_tam(f)
            e = None
        if tipo == "especial":
            if e or not f.livre():
                return False
            nome = {"baixo": "formigueiro", "cima": "fisga"}.get(arg, "linguada")
            if f.cd[nome] > 0:
                s.texto(f, "recarregando")
                return True
            if not f.no_chao():
                if not f.esp_ar or nome == "formigueiro":
                    return False
                f.esp_ar = False
            f.cd[nome] = RECARGA[nome]
            s.comeca_tam(f, nome)
            return True
        if tipo == "super":
            if e or not f.livre() or not f.no_chao():
                return False
            if f.barra < 100:
                s.texto(f, "barra vazia")
                return True
            f.barra = 0.0
            s.textos.append({"t": s.t, "x": f.x, "y": f.y - 130, "txt": "SUPER!", "cor": "#c98a00"})
            s.comeca_tam(f, "abraco")
            return True
        if e:
            return False
        return s._dele(f, AN.Cena.tenta_, s, f, acao)

    def comeca_tam(s, f, nome):
        p0 = dict(getattr(f, "pose", GUARDA))
        s.n_golpes = getattr(s, "n_golpes", 0) + 1
        f.esp = {"uid": s.n_golpes, "nome": "tam", "golpe": nome, "t": 0, "fase": "prep", "x0": f.x, "alvos": set(),
                 "hb": [], "hbs": [], "alvos_g": {}, "p0": p0, "acertou": False, "erro": False, "no_ar": not f.no_chao()}
        f.golpe, f.estado, f.anda, f.inicio = None, "esp", 0, None
        g = MOV.get(nome)
        if g and g["botao"] == "pesado":
            f.cd["pesado"] = RECARGA["pesado"]
        if g and not g.get("ar") and nome != "investida":
            f.vx = 0.0
        if nome == "moinho":
            f.vy = min(f.vy, 0.0) * 0.35
        if nome in ("bicada", "ancora"):
            f.paira = 0
        s.log.append(f"t{s.t:4d} {f.nome}: {(g or KIT[nome])['nome']}")

    def fim_tam(s, f):
        f.esp = None
        f.estado = "livre"
        f.inicio = None
        if f.no_chao():
            f.vx = 0.0

    # ----- um tick
    def passo(s):
        for f in s.L:
            f._y0 = f.y
        super().passo()
        s.formigueiros()

    def atualiza(s, f):
        if not tam(f):
            super().atualiza(f)
        elif not f.esp:
            s._dele(f, super().atualiza, f)
        else:
            super().atualiza(f)                    # CenaKit: recargas, congelada e o _tam abaixo
        s.piso(f)
        if tam(f):
            if f.no_chao():
                f.pulos_ar = PULOS_AR
            f.pose = dict(f.pose)

    def piso(s, f):
        """A viga: quem cai em cima dela fica de pé nela (só pelo alto; por baixo passa)."""
        y0 = getattr(f, "_y0", f.y)
        f.piso = 0.0
        for x0, x1, topo in s.vigas:
            if x0 - 10 <= f.x <= x1 + 10 and y0 <= topo + 0.5:
                if f.y >= topo:
                    if f.vy > 200 and not f.esp:
                        f.pouso = 4
                        s.fx.append({"tipo": "poeira", "t": s.t, "x": f.x, "y": topo, "s": 0.8})
                    f.y, f.vy = topo, 0.0
                    f.pulos_ar, f.esq_ar = PULOS_AR, True
                    if not f.golpe and not f.esp and not f.silhueta():
                        f.pose = s.pose_livre(f)
                f.piso = topo
                return

    def _tam(s, f, e):
        e["hbs"] = []
        nome = e["golpe"]
        if nome in KIT:
            return getattr(s, "_k_" + nome)(f, e)
        g, t = MOV[nome], e["t"]
        if t == g["prep"] + g["ativo"] and not e["acertou"] and g.get("volta_erro") and nome != "ancora":
            e["erro"] = True
            s.log.append(f"t{s.t:4d} {f.nome}: errou a {g['nome']} → presa {g['volta_erro']} t")
        if t >= total(g, e["erro"]):
            s.fim_tam(f)
            f.pose = s.pose_livre(f)
            return
        e["fase"] = fase_de(g, t, e["erro"])
        keys = g["chaves_erro"] if e["erro"] and "chaves_erro" in g else g["chaves"]
        p = KA.chaves(keys, t)
        if t == 0 and e.get("p0"):
            p = CO.lerp(e["p0"], p, 0.5)
        # física do golpe
        g_mult, vmax = 1.0, None
        if nome == "ancora":
            if e["fase"] == "prep":
                f.vy, g_mult = 0.0, 0.0                 # para no ar e levanta a picareta
                f.vx *= 0.8
            else:
                f.vy, g_mult, vmax = 300.0, 0.0, 300.0  # NÃO despenca: desce devagar, preso à picareta
                f.vx = 0.0
        elif g.get("ar"):
            if f.paira > 0:
                f.paira -= 1
                g_mult, f.vy = 0.0, min(f.vy, 0.0) * 0.5
            elif nome in ("moinho", "bicada") and e["fase"] in ("prep", "ativo"):
                g_mult = 0.5
        elif nome == "investida":
            u = t - g["prep"]
            if e["fase"] == "prep":
                f.vx = f.face * max(abs(f.vx) * 0.85, 200.0)
            elif e["fase"] == "ativo":
                f.vx = f.face * (640.0 - 40.0 * u)     # desliza ~1 bloco
            else:
                f.vx -= f.vx / 4
        else:
            f.vx += max(-AN.CTRL["decel_ground"] * DT, min(AN.CTRL["decel_ground"] * DT, -f.vx))
        estava_ar = not f.no_chao()
        s.fisica(f, g_mult, vmax)
        if estava_ar and f.no_chao():
            if nome == "ancora":
                e["erro"] = e["erro"] or not e["acertou"]
            s.fim_tam(f)
            f.pouso = 4
            s.fx.append({"tipo": "poeira", "t": s.t, "x": f.x, "y": f.piso, "s": 1.0})
            f.pose = s.pose_livre(f)
            return
        dx = g.get("passo", {}).get(t, 0.0)
        if dx:
            f.x += f.face * s.passo_livre(f, dx)
        u = t - g["prep"]
        if e["fase"] == "ativo":
            if nome == "ancora":                         # crava quem estiver até 2 blocos abaixo, na frente
                e["hbs"] = [(s.ret_mundo(f, (4, -20, 56, 128)), "tam_ancora", "a")]
            else:
                ant = e.get("pose_ant") or p
                cx = caixas_picareta(p, g["acerta"]) + caixas_picareta(CO.lerp(ant, p, 0.5), g["acerta"])
                e["hbs"] = [(s.ret_mundo(f, r), "tam_" + nome, "a") for r in cx]
        if nome in ("picaretada", "fincada") and u == 2:             # a picareta crava no chão
            ponta = na_picareta(p, L_PIC, 12)
            x = f.x + f.face * ponta[0]
            s.fx.append({"tipo": "racha", "t": s.t, "x0": x - 30, "x1": x + 30, "seed": s.t})
            s.fx.append({"tipo": "poeira", "t": s.t, "x": x, "y": f.piso, "s": 1.2})
            s.fx.append({"tipo": "pedras", "t": s.t, "x": x})
            s.tremor = max(s.tremor, 5)
        if nome == "varrepe" and u == 0:
            ponta = na_picareta(p, L_PIC, 12)
            s.fx.append({"tipo": "poeira", "t": s.t, "x": f.x + f.face * ponta[0], "y": f.piso, "s": 0.8})
        if nome == "investida" and e["fase"] == "ativo":
            p["fx_b"] = [("linhas", -50, -46, 5, 30)]
            if u == 0:
                s.fx.append({"tipo": "poeira", "t": s.t, "x": f.x - f.face * 24, "y": f.piso, "s": 1.0})
        if nome == "ancora" and e["fase"] != "prep":
            p["fx_b"] = [("linhas", 6, -70, 3, 18)]
        if e["erro"] and e["fase"] == "volta" and t < total(g, True) - 10:
            p["dx"] = p.get("dx", 0) + (1.0 if t % 2 else -1.0)
        e["pose_ant"] = p
        f.pose = p

    def fisica(s, f, g_mult=1.0, vmax=None):
        f.vy = min(f.vy + AN.GRAV * g_mult * DT, vmax or AN.MAXF)
        f.x += f.vx * DT
        f.y += f.vy * DT
        if f.y >= 0:
            f.y, f.vy = 0.0, 0.0

    # ----- o kit
    def _k_formigueiro(s, f, e):
        g, t = KIT["formigueiro"], e["t"]
        if t >= g["prep"] + g["volta"]:
            return s.fim_tam(f)
        if t < g["prep"]:
            e["fase"] = "prep"
            f.pose = KA.chaves(FORM_CAVA, t)
            if t == 0 and e.get("p0"):
                f.pose = CO.lerp(e["p0"], f.pose, 0.5)
            if t % 3 == 0:
                s.fx.append({"tipo": "terra", "t": s.t, "x": f.x + f.face * 52, "y": f.piso, "dir": f.face})
            if t == g["prep"] - 1:
                for o in s.formigas:                 # só 1 de cada vez: o antigo some
                    if o["dono"] == f.nome and o["fim"] is None:
                        o["fim"] = s.t
                s.formigas.append({"dono": f.nome, "x": f.x + f.face * FORMIGA_DX, "y": f.piso, "t": s.t,
                                   "fim": None, "presos": {}})
                s.log.append(f"t{s.t:4d} {f.nome}: formigueiro em x={f.x + f.face * FORMIGA_DX:.0f}")
        else:
            e["fase"] = "volta"
            f.pose = KA.chaves(FORM_FIM, t - g["prep"])

    def formigueiros(s):
        """A armadilha: quem pisa (no chão, encostando no montinho) fica preso 40 t pulando com as formigas."""
        for o in s.formigas:
            if o["fim"] is None and s.t - o["t"] >= FORMIGA_DUR:
                o["fim"] = s.t
            if o["fim"] is not None:
                continue
            for b in s.L:
                if b.nome == o["dono"] or b.esq_t > 0 or abs(b.y - o["y"]) > 2 or abs(b.x - o["x"]) > 30:
                    continue
                if s.t - o["presos"].get(b.nome, -999) < 120 or b.preso:
                    continue
                o["presos"][b.nome] = s.t
                dono = s.L_(o["dono"])
                s.acerta(dono, b, dict(KA.GOLPE["tam_formigueiro"], _grupo="formiga"), (b.x, b.y - 20))
                b.vx = 0.0
                o["fim"] = s.t + 40                  # o montinho se desfaz quando a vítima sai
                s.log.append(f"t{s.t:4d} {b.nome} pisou no formigueiro")

    def _k_linguada(s, f, e):
        g, t = KIT["linguada"], e["t"]
        sai0, volta0 = g["prep"], g["prep"] + g["ativo"]
        fim = volta0 + g["volta"]
        if t >= fim:
            return s.fim_tam(f)
        if t < sai0:
            e["fase"] = "prep"
            f.pose = KA.chaves(LING_PREP, t)
            if t == 0 and e.get("p0"):
                f.pose = CO.lerp(e["p0"], f.pose, 0.5)
            e["ponta"] = 0.0
            return
        f.pose = dict(LING_SAI)
        if t < volta0:                                # a língua sai (até 4 blocos), pega o primeiro que encontrar
            e["fase"] = "ativo"
            u = t - sai0 + 1
            e["ponta"] = LINGUA_MAX * u / g["ativo"]
            boca = FOCINHO
            alvo = None
            for b in sorted((o for o in s.L if o is not f), key=lambda o: (o.x - f.x) * f.face):
                frente = (b.x - f.x) * f.face
                if 0 < frente - 24 <= boca[0] + e["ponta"] and b.y - 72 <= f.y + boca[1] <= b.y + 4 + 40:
                    alvo = b
                    break
            if alvo and not e.get("pegou"):
                e["pegou"] = alvo.nome
                e["ponta"] = (alvo.x - f.x) * f.face - 24 - boca[0]
                if alvo.esq_t > round((AN.ESQ["duracao"] - AN.ESQ["protecao"]) * 60):
                    s.texto(alvo, "esquivou!", "#2f7a4f")
                    e["pegou"] = "-"
                else:
                    s.acerta(f, alvo, dict(KA.GOLPE["tam_linguada"], _grupo="lingua"), (alvo.x, alvo.y - 50))
                    alvo.vx = alvo.vy = 0.0
                    e["dx0"] = (alvo.x - f.x) * f.face
                    e["t_pegou"] = t
                    e["volta_cedo"] = True
            if e.get("volta_cedo"):
                e["fase"] = "volta"
        if e.get("pegou") and e["pegou"] != "-":     # puxa até ~100 px dele (10 ticks), a língua recolhe junto
            b = s.L_(e["pegou"])
            u = t - e["t_pegou"]
            q = min(1.0, u / 10)
            k = 1 - (1 - q) ** 2
            d = e["dx0"] + (LINGUA_PARA - e["dx0"]) * k
            b.x, b.vx = f.x + f.face * d, 0.0
            if b.y < 0:
                b.y = min(0.0, b.y + 8)
            e["ponta"] = max(0.0, d - 24 - FOCINHO[0])
            e["fase"] = "volta"
            if q >= 1:
                e["pegou"] = "-"
                e["recolhe0"] = t
        elif t >= volta0 or e.get("recolhe0") is not None:   # recolhe
            e["fase"] = "volta"
            r0 = e.get("recolhe0", volta0)
            e["ponta"] = max(0.0, e.get("ponta", 0.0) - 26.0) if t > r0 else e.get("ponta", 0.0)
            if e["ponta"] <= 0:
                f.pose = KA.chaves(LING_FIM, t - r0)
            if t - r0 > LING_FIM[-1][0]:
                return s.fim_tam(f)

    def _k_fisga(s, f, e):
        g, t = KIT["fisga"], e["t"]
        if t < g["prep"]:
            e["fase"] = "prep"
            f.pose = KA.chaves(FISGA_PREP, t)
            if t == 0 and e.get("p0"):
                f.pose = CO.lerp(e["p0"], f.pose, 0.5)
            e["y0"], e["x0"] = f.y, f.x
            if t == g["prep"] - 1:                  # escolhe o alvo: a beirada de viga mais perto, à frente e acima
                alvo = None
                for x0, x1, topo in s.vigas:
                    borda = x0 if f.face > 0 else x1
                    dxb = (borda - f.x) * f.face
                    if -40 <= dxb <= 140 and 0 < f.y - topo <= FISGA_ALCANCE:
                        alvo = (borda + f.face * 14, topo)
                e["alvo"] = alvo
                e["gancho"] = (alvo[0], alvo[1] + 2) if alvo else (f.x + f.face * 30, f.y - FISGA_SOBE - 70)
                s.log.append(f"t{s.t:4d} {f.nome}: {'fisgou a viga' if alvo else 'não fisgou nada: sobe 1,5 bloco'}")
            return
        u = t - g["prep"]
        if u < g["ativo"]:                           # se puxa pelo cabo
            e["fase"] = "ativo"
            q = (u + 1) / g["ativo"]
            k = 1 - (1 - q) ** 2
            if e["alvo"]:
                ax, ay = e["alvo"]
            else:
                ax, ay = e["x0"] + f.face * 30, e["y0"] - FISGA_SOBE
            nx = e["x0"] + (ax - e["x0"]) * k
            ny = e["y0"] + (ay - e["y0"]) * k - 26 * math.sin(math.pi * q)
            f.vx, f.vy = (nx - f.x) * 60, (ny - f.y) * 60
            f.x, f.y = nx, ny
            f.pose = dict(FISGA_SOBE_P if q < 0.85 else FISGA_TOPO)
            f.pose["tool"] = s._fisga_tool(f, e)
            e["hbs"] = [(s.ret_mundo(f, (-20, -78, 30, 0)), "tam_fisga", "sobe")]
            if u == 0:
                s.fx.append({"tipo": "poeira", "t": s.t, "x": e["x0"], "y": 0, "s": 0.8})
            return
        e["fase"] = "volta"                          # solta: cai livre (ou já está de pé na viga)
        f.esp_ar = False
        f.vy = min(f.vy, -60.0) if f.y < f.piso - 1 else 0.0
        s.fim_tam(f)

    def _fisga_tool(s, f, e):
        """A picareta aponta para o gancho: os braços seguram o cabo esticado (ângulo do mundo para o do corpo)."""
        gx, gy = e["gancho"]
        hx, hy = (gx - f.x) * f.face, gy - f.y
        ang = math.degrees(math.atan2(hy + 44, hx - 10))
        return (10, -44, max(-110.0, min(-40.0, ang)))

    def _k_abraco(s, f, e):
        g, t = KIT["abraco"], e["t"]
        corre0 = g["prep"]
        aperta0 = corre0 + g["ativo"]
        if e.get("pegou"):
            return s._abraco_agarrado(f, e)
        if t < corre0:
            e["fase"] = "prep"
            f.pose = KA.chaves(ABR_ABRE, t)
            if t == 0 and e.get("p0"):
                f.pose = CO.lerp(e["p0"], f.pose, 0.5)
            return
        if t < aperta0:                               # corre de braços abertos (~2 blocos)
            e["fase"] = "ativo"
            u = t - corre0
            f.x += f.face * ABRACO_VEL
            f.pose = dict(ABR_CORRE[(u // 3) % 2])
            for b in sorted((o for o in s.L if o is not f), key=lambda o: abs(o.x - f.x)):
                frente = (b.x - f.x) * f.face
                if 0 < frente <= par(f, b) + 12 and abs(b.y - f.y) < 60:
                    if b.esq_t > round((AN.ESQ["duracao"] - AN.ESQ["protecao"]) * 60):
                        s.texto(b, "esquivou!", "#2f7a4f")
                        continue
                    e["pegou"], e["t_pegou"] = b.nome, t
                    s.textos.append({"t": s.t, "x": f.x + f.face * 30, "y": f.y - 130, "txt": "ABRAÇO!", "cor": OURO})
                    s.log.append(f"t{s.t:4d} {f.nome}: agarrou {b.nome}")
                    return s._abraco_agarrado(f, e)
            return
        e["fase"] = "volta"                           # ninguém no caminho: fecha os braços no vazio
        u = t - aperta0
        f.pose = KA.chaves(ABR_VAZIO, u)
        if u >= ABR_VAZIO[-1][0]:
            s.fim_tam(f)

    def _abraco_agarrado(s, f, e):
        g = KIT["abraco"]
        b = s.L_(e["pegou"])
        u = e["t"] - e["t_pegou"]
        if u < g["segura"]:                           # 2 apertos (3% cada), a vítima no colo, sem escapar
            e["fase"] = "segura"
            i, v = divmod(u, 15)
            f.pose = KA.chaves(ABR_APERTA, v)
            b.x, b.y, b.vx, b.vy = f.x + f.face * 34, f.y - (6 if v < 8 else 3), 0.0, 0.0
            b.face = -f.face
            b.preso = max(b.preso, 8)
            b.estado = "preso"
            if v == 6:
                s.acerta(f, b, dict(KA.GOLPE["tam_abraco"], _grupo="a%d" % i), (b.x, b.y - 40))
                b.x, b.y, b.vx, b.vy = f.x + f.face * 34, f.y - 6, 0.0, 0.0
                s.tremor = max(s.tremor, 3)
            return
        w = u - g["segura"]
        if w < g["volta"]:                            # arremesso: por cima da cabeça, para trás (135°)
            e["fase"] = "segura"
            f.pose = KA.chaves(ABR_JOGA, w)
            arco = [(34, -6), (30, -40), (8, -78), (-22, -70)]
            if w < 4:
                px, py = arco[w]
                b.x, b.y, b.vx, b.vy = f.x + f.face * px, f.y + py, 0.0, 0.0
                b.face = -f.face
                b.preso = max(b.preso, 4)
            if w == 3:
                s.acerta(f, b, dict(KA.GOLPE["tam_abraco3"], _grupo="joga"), (b.x, b.y - 30))
                s.tremor = max(s.tremor, 6)
            return
        z = w - g["volta"]
        e["fase"] = "volta"
        f.pose = KA.chaves(ABR_FIM, z)
        if z >= ABR_FIM[-1][0]:
            s.fim_tam(f)

    # ----- empurrão (a caixa de cada par é a soma das larguras dos desenhos)
    def empurra(s):
        for i, a in enumerate(s.L):
            for b in s.L[i + 1:]:
                if not (a.no_chao() and b.no_chao()) or abs(a.y - b.y) > 4 or a.esq_t > 0 or b.esq_t > 0:
                    continue
                if a.congela or b.congela:
                    continue
                if any(f.esp and f.esp.get("pegou") not in (None, "-") for f in (a, b)):
                    continue
                d = b.x - a.x
                falta = par(a, b) - abs(d)
                if falta > 0:
                    m = min(falta, CO.EMPURRA_VEL) / 2
                    sg = (1 if d > 0 else -1) if d else -a.face
                    a.x -= sg * m
                    b.x += sg * m

    def passo_livre(s, f, dx):
        for o in s.L:
            if o is f or abs(o.y - f.y) > 72:
                continue
            frente = (o.x - f.x) * f.face
            if 0 <= frente:
                dx = max(0.0, min(dx, frente - par(f, o)))
        return dx

    # ----- colisões: as do animatic (capivara) + as caixas do tamanduá (cada grupo acerta uma vez)
    def colisoes(s):
        caixas = {f.nome: s.hitboxes_de(f) for f in s.L}
        golpe = {f.nome: f.golpe for f in s.L}
        chocou, acertos = set(), []
        for a in s.L:
            for b in s.L:
                if a is b or not caixas[a.nome] or not caixas[b.nome] or b.nome in a.alvos:
                    continue
                if any(s.toca(p, q) for p in caixas[a.nome] for q in caixas[b.nome]):
                    par_ = tuple(sorted((a.nome, b.nome)))
                    if par_ not in chocou:
                        chocou.add(par_)
                        s.choque(a, b)
        presos = {n for p_ in chocou for n in p_}
        esq0 = round((AN.ESQ["duracao"] - AN.ESQ["protecao"]) * 60)
        for a in s.L:
            if a.nome in presos:
                continue
            for b in s.L:
                if a is b or not caixas[a.nome] or b.nome in a.alvos:
                    continue
                corpo = (b.x - 24, b.y - 72, b.x + 24, b.y)
                hit = [p for p in caixas[a.nome] if s.toca(p, corpo)]
                if not hit:
                    continue
                a.alvos.add(b.nome)
                if b.esq_t > esq0:
                    s.texto(b, "esquivou!", "#2f7a4f")
                    s.log.append(f"t{s.t:4d} {b.nome} esquivou de {AN.G[golpe[a.nome]]['nome']}")
                    continue
                acertos.append((a, b, s.golpe_efetivo(a, golpe[a.nome]), s._ponto(hit[0], corpo)))
        for a in s.L:
            e = a.esp
            if not e or not e.get("hbs") or a.congela:
                continue
            for b in s.L:
                if a is b:
                    continue
                corpo = (b.x - 24, b.y - 72, b.x + 24, b.y)
                for r, gk, grupo in e["hbs"]:
                    feitos = e["alvos_g"].setdefault(grupo, set())
                    if b.nome in feitos or not s.toca(r, corpo):
                        continue
                    feitos.add(b.nome)
                    if b.esq_t > esq0:
                        s.texto(b, "esquivou!", "#2f7a4f")
                        s.log.append(f"t{s.t:4d} {b.nome} esquivou de {KA.GOLPE[gk]['nome']}")
                        break
                    acertos.append((a, b, dict(KA.GOLPE[gk], _grupo=grupo), s._ponto(r, corpo)))
                    break
        for a, b, g, ponto in acertos:
            s.acerta(a, b, g, ponto)

    @staticmethod
    def _ponto(p, corpo):
        return ((max(p[0], corpo[0]) + min(p[2], corpo[2])) / 2, (max(p[1], corpo[1]) + min(p[3], corpo[3])) / 2)

    def acerta(s, a, b, g, ponto, mult=1.0):
        if b.esp:
            if not (b.esp.get("nome") == "tam" and b.esp.get("golpe") == "abraco" and b.esp.get("pegou")):
                s.texto(b, "INTERROMPIDO!", "#c98a00")
                s.log.append(f"t{s.t:4d} {b.nome}: golpe INTERROMPIDO")
                if tam(b):
                    s.fim_tam(b)
                else:
                    s.fim_esp(b)
        n_fx = len(s.fx)
        AN.Cena.acerta(s, a, b, g, ponto, mult)
        if a.esp and a.esp.get("nome") == "tam":
            a.esp["acertou"] = True
            if a.esp.get("golpe") in ("ancora", "abraco", "fisga", "linguada"):
                a.congela = min(a.congela, 3)
        if g["nome"] in ("Formigueiro", "Linguada", "Abraço"):
            b.vx = b.vy = 0.0
        for e in s.fx[n_fx:]:
            if e["tipo"] == "estrela":
                e["golpe"], e["cor"], e["dir"] = g["nome"], a.cor, a.face
                if g["nome"] in GRANDES:
                    e["s"] = 1.8
                if g["nome"] == "Linguada":
                    e["vida"] = 3                    # a vítima é puxada: o balão não fica boiando no lugar antigo
        a.barra = min(100.0, a.barra + (20 if g["botao"] == "pesado" else 10))
        b.barra = min(100.0, b.barra + 5)

    # ----- pose fora de golpe
    def pose_livre(s, f):
        if not tam(f):
            return super().pose_livre(f)
        if f.travado:
            return dict(TRAVADO)
        if f.silhueta():
            if f.no_chao() and f.estado == "preso":
                q = dict(APANHA)
                q["dx"] = q.get("dx", 0) + (1.2 if s.t % 2 else -1.2)
                return q
            f.giro = (f.giro + (20 if math.hypot(f.vx, f.vy) > 700 else 7)) % 360
            return dict(RODA, spin=-f.giro * (1 if f.vx * f.face < 0 else -1))
        if f.lancado and not f.no_chao() and math.hypot(f.vx, f.vy) > 300:
            f.giro = (f.giro + 12) % 360
            return dict(RODA, spin=-f.giro * (1 if f.vx * f.face < 0 else -1))
        if f.esq_t > 0:                              # a esquiva dele: se cobre com o rabo-bandeira e escorrega
            return dict(ESQUIVA)
        if f.pouso:
            return dict(POUSO)
        if not f.no_chao():
            return pose_ar(f.vy)
        if abs(f.vx) > 60:
            f.dist += abs(f.vx) * DT
            return dict(CORRE[int(f.dist / 8) % len(CORRE)])
        return dict(GUARDA)


# poses do kit
FORM_CAVA = [K(0, Q(lean=20, sq=0.88, dy=4, head=10, tool=(26, -30, 40), pega=8, face="esforco", ear=10,
                    feet=[(-12, 0, 0), (13, 0, 0)])),
             K(3, Q(lean=8, sq=0.94, dy=2, head=4, tool=(18, -48, -40), face="esforco", ear=-6,
                    feet=[(-12, 0, 0), (13, 0, 0)])),
             K(6, Q(lean=22, sq=0.86, dy=5, head=12, tool=(28, -28, 44), pega=10, face="esforco", ear=14,
                    feet=[(-12, 0, 0), (13, 0, 0)])),
             K(9, Q(lean=8, sq=0.94, dy=2, head=4, tool=(18, -48, -40), face="esforco", ear=-6,
                    feet=[(-12, 0, 0), (13, 0, 0)])),
             K(11, Q(lean=24, sq=0.86, dy=5, head=12, tool=(28, -28, 46), pega=10, face="satisfeito", ear=14,
                     feet=[(-12, 0, 0), (13, 0, 0)]))]
FORM_FIM = [K(0, FORM_CAVA[-1][1]), K(12, GUARDA, "out")]
LING_PREP = [K(0, Q(lean=4, tool=(18, -46, 60), face="esforco", feet=[(-11, 0, 0), (12, 0, 0)])),
             K(7, Q(lean=-6, sq=1.04, head=-8, tool=(14, -48, 66), face="forca", ear=-12,
                    feet=[(-12, 0, 0), (12, 0, 0)]))]
LING_SAI = Q(lean=12, sq=0.98, head=4, tool=(18, -46, 72), face="grito", ear=10, feet=[(-12, 0, 0), (13, 0, 0)])
LING_FIM = [K(0, LING_SAI), K(10, GUARDA, "out")]
FISGA_PREP = [K(0, Q(lean=0, sq=0.94, dy=2, tool=(14, -44, -30), face="forca", feet=[(-11, 0, 0), (12, 0, 0)])),
              K(5, Q(lean=-10, sq=0.86, dy=5, tool=(6, -40, -80), face="forca", head=-12, look=(1, -2), ear=-14,
                     feet=[(-12, 0, 0), (12, 0, 0)]))]
FISGA_SOBE_P = Q("queda", lean=-4, head=-10, tool=(8, -62, -72), pega=17, feet=[(-7, -8, 20), (8, -10, 0)],
                 face="esforco", look=(1, -2), ear=-20, rabo=((-28, 0), (-36, 14)))
FISGA_TOPO = Q("pulo", lean=10, head=-4, tool=(16, -52, -50), pega=8, feet=[(-8, -6, 30), (7, -4, 10)],
               face="satisfeito", ear=-10)
ABR_ABRE = [K(0, Q(lean=4, tool=(4, -46, 200), tool_back=True, face="brilho", feet=[(-11, 0, 0), (12, 0, 0)])),
            K(9, Q(lean=16, sq=0.94, dy=2, tool=(-6, -40, 200), tool_back=True, free="f", hand_free=(30, -52),
                   face="grito", ear=-12, feet=[(-13, 0, 10), (13, 0, 0)]))]
ABR_CORRE = [Q("corre_contato", lean=18, tool=(-6, -40, 200), tool_back=True, free="f", hand_free=(30, -50),
               face="grito"),
             Q("corre_passagem", lean=16, tool=(-6, -42, 200), tool_back=True, free="f", hand_free=(30, -46),
               face="grito")]
ABR_APERTA = [K(0, Q(lean=6, tool=(-6, -44, 200), tool_back=True, free="f", hand_free=(26, -40), face="esforco",
                     feet=[(-12, 0, 0), (12, 0, 0)])),
              K(6, Q(lean=-4, sq=1.06, tool=(-6, -46, 200), tool_back=True, free="f", hand_free=(18, -42), face="forca",
                     head=-6, ear=-10, feet=[(-12, 0, 0), (12, 0, 0)])),
              K(10, Q(lean=4, sq=0.96, tool=(-6, -44, 200), tool_back=True, free="f", hand_free=(24, -40),
                      face="esforco", feet=[(-12, 0, 0), (12, 0, 0)]))]
ABR_JOGA = [K(0, Q(lean=0, tool=(-6, -46, 200), tool_back=True, free="f", hand_free=(24, -46), face="forca",
                   feet=[(-12, 0, 0), (12, 0, 0)])),
            K(3, Q("pesado_prep", lean=-24, sq=1.06, tool=(-6, -50, 210), tool_back=True, free="f", hand_free=(-6, -76),
                   face="grito", pega=0.0)),
            K(9, Q("pesado_prep", lean=-14, sq=1.02, tool=(-6, -50, 210), tool_back=True, face="vitoria", pega=0.0))]
ABR_FIM = [K(0, ABR_JOGA[-1][1]), K(20, GUARDA, "out")]
ABR_VAZIO = [K(0, ABR_CORRE[0]), K(6, Q(lean=-6, tool=(-6, -44, 200), tool_back=True, face="susto",
                                        feet=[(-12, 0, 0), (12, 0, 0)])), K(20, GUARDA, "out")]


# ---------------------------------------------------------------- desenho: ele (vestido, com a pega e o rabo)
_CORES_TAM = set()
_corpo_kit = KA.corpo_kit


def corpo_tam(pose, col, px, py, k, face, extra=""):
    if col not in _CORES_TAM:
        return _corpo_kit(pose, col, px, py, k, face, extra)
    p = dict(pose)
    sx, sy = p.pop("_sx", 1.0), p.pop("_sy", 1.0)
    if p.get("flip", 1.0) < 0:
        sx = -sx
    return (f'<g transform="translate({px:.1f},{py:.1f}) scale({k * face * sx:.3f},{k * sy:.3f})"{extra}>'
            f'{M.draw(p, col)}</g>')


P.corpo = corpo_tam


def atua(cena):
    """Camada de atuação (pés plantados, molas, respiração) com o esqueleto de cada bicho."""
    todos = cena.L
    try:
        for grupo, vestir in (([f for f in todos if not tam(f)], False),
                              ([f for f in todos if tam(f) and not f.esp and f.esq_t <= 0], True)):
            cena.L = grupo
            if not grupo:
                continue
            if vestir:
                perna = AT.PERNA
                AT.PERNA = PERNA_TAM
                with M.vestido():
                    AT.atua(cena)
                AT.PERNA = perna
            else:
                AT.atua(cena)
    finally:
        cena.L = todos
    for f in todos:
        if tam(f) and (f.esp or f.esq_t > 0):
            f.pose_vis = dict(f.pose)
            if hasattr(f, "_at"):
                f._at["pes"] = None
                f._at["vis"] = None


def focinho(pose):
    """Ponta do focinho (de onde sai a língua), em coordenadas do corpo (face = +1)."""
    sq = pose.get("sq", 1.0)
    sx, sy, lean = 1 / sq ** 0.5, sq ** 0.5, pose.get("lean", 0)
    hip = (pose.get("dx", 0), -M.RIG["hip_h"] + pose.get("dy", 0))
    T_ = lambda q: C.add(C.rot((q[0] * sx, q[1] * sy), lean), hip)  # noqa: E731
    hang = lean + pose.get("curva", 0) + pose.get("head", 0)
    hc = C.add(T_(M.RIG["neck"]), C.rot(M.RIG["head_c"], hang))
    tip = C.add(hc, C.rot((41.8 * M.HK, 0.6), hang))
    return (tip[0], tip[1] + pose.get("air", 0.0))


def viga(x0, x1):
    """Viga de aço pendurada no guindaste (2 cabos e o gancho): o lugar alto do "Fisga e sobe"."""
    w = x1 - x0
    o = ""
    for cx in (x0 + w * 0.2, x1 - w * 0.2):
        o += f'<path d="M{cx:.0f},-4 L{(x0 + x1) / 2:.0f},-120" stroke="#5a5560" stroke-width="2.6"/>'
    o += (f'<path d="M{(x0 + x1) / 2:.0f},-120 V-900" stroke="#5a5560" stroke-width="3"/>'
          f'<path d="M{(x0 + x1) / 2 - 8:.0f},-120 q8,14 16,0" stroke="#3c3842" stroke-width="5" fill="none"/>')
    o += (f'<rect x="{x0}" y="0" width="{w}" height="5" rx="1.5" fill="#d8962f"/>'
          f'<rect x="{x0 + 6}" y="5" width="{w - 12}" height="11" fill="#b9771f"/>'
          f'<rect x="{x0}" y="16" width="{w}" height="5" rx="1.5" fill="#d8962f"/>'
          + "".join(f'<circle cx="{x0 + 14 + i * 26}" cy="10.5" r="2.4" fill="#8c5714"/>' for i in range(int((w - 20) / 26) + 1))
          + f'<rect x="{x0}" y="0" width="{w}" height="2" fill="#f3c46e"/>')
    return o


def fundo_tam(cena, sh):
    b = []
    for x0, x1, topo in cena.vigas:
        b.append(KA.grupo(cena, 0, topo, sh, viga(x0, x1)))
    return "".join(b)


def fx_tam(cena, sh, frente):
    b = []
    L = {f.nome: f for f in cena.L}
    if not frente:
        for o in cena.formigas:
            idade = cena.t - o["t"]
            s_ = min(1.0, 0.3 + idade / 6)
            if o["fim"] is not None and cena.t >= o["fim"]:
                s_ *= max(0.0, 1 - (cena.t - o["fim"]) / 12)
            if s_ > 0.05:
                b.append(KA.grupo(cena, o["x"], o["y"], sh, GM.formigueiro(0, 0, 1.1 * s_)))
    for e in cena.fx:
        idade = cena.t - e["t"]
        if idade < 0:
            continue
        tp = e["tipo"]
        if frente and tp == "terra" and idade < 12:
            u = idade / 12
            o = "".join(f'<circle cx="{dx * (4 + 20 * u):.1f}" cy="{-6 - 26 * u + 30 * u * u:.1f}" r="{r * (1 - 0.4 * u):.1f}" '
                        f'fill="#a0703e"/>' for dx, r in ((-1, 3.2), (-0.4, 2.4), (0.3, 2.8)))
            b.append(KA.grupo(cena, e["x"], e["y"], sh, o, -e["dir"]))
        elif frente and tp == "pedras" and idade < 10:
            b.append(KA.grupo(cena, e["x"], 0, sh, C.fx_draw([("pedras", 0, 0)]), op=1 - idade / 10))
    if frente:                                        # formigas subindo em quem pisou
        for o in cena.formigas:
            for nome, t0 in o["presos"].items():
                f = L.get(nome)
                if not f or cena.t - t0 > 40:
                    continue
                u = cena.t - t0
                ants = "".join(
                    f'<g transform="translate({math.sin(u * 0.5 + i) * 16:.1f},{-6 - ((u * 2.2 + i * 13) % 56):.1f})">'
                    f'<ellipse cx="0" cy="0" rx="2.2" ry="1.5" fill="#2b1d18"/><circle cx="2.4" cy="-0.4" r="1.3" fill="#2b1d18"/></g>'
                    for i in range(6))
                b.append(KA.grupo(cena, f.x, f.y, sh, ants))
        for f in cena.L:                              # a língua e o cabo do "Fisga e sobe"
            e = f.esp
            if not (tam(f) and e and e.get("nome") == "tam"):
                continue
            if e["golpe"] == "linguada" and e.get("ponta", 0) > 2:
                x0, y0 = focinho(f.pose)
                b.append(KA.grupo(cena, f.x, f.y, sh, GM.lingua(x0, y0, x0 + e["ponta"], y0 + 6, -8), f.face))
            if e["golpe"] == "fisga" and e["fase"] == "ativo" and e.get("gancho"):
                hx, hy = na_picareta(f.pose, L_PIC, 0)
                gx, gy = e["gancho"]
                gx, gy = (gx - f.x) * f.face, gy - f.y
                if math.hypot(gx - hx, gy - hy) > 6:
                    b.append(KA.grupo(cena, f.x, f.y, sh,
                                      f'<path d="M{hx:.1f},{hy:.1f} L{gx:.1f},{gy:.1f}" stroke="#7a5a32" stroke-width="2.6" '
                                      f'stroke-dasharray="7 4" stroke-linecap="round"/>', f.face))
    return "".join(b)


def junta_tracos(cena, rastros):
    """O caminho da cabeça da picareta nos ticks ativos vira um traço (como o da marreta)."""
    for f in cena.L:
        if not tam(f):
            continue
        e = f.esp
        if (not e or e["nome"] != "tam" or e["golpe"] not in MOV or e["fase"] != "ativo" or e["golpe"] == "ancora"):
            f._p_ant = dict(f.pose)
            continue
        ant = getattr(f, "_p_ant", None) or f.pose
        chave = (f.nome, e["uid"], "ponta")
        tr = rastros.setdefault(chave, {"pts": [], "cor": f.cor, "fim": cena.t, "ult": -1})
        tr["fim"] = cena.t
        if tr["ult"] != e["t"]:
            tr["ult"] = e["t"]
            for i in range(1 if tr["pts"] else 0, 7):
                c = na_picareta(CO.lerp(ant, f.pose, i / 6), L_PIC, 10)
                tr["pts"].append((f.x + f.face * c[0], f.y + min(c[1], -3)))
        f._p_ant = dict(f.pose)


def hud_tam(cena):
    b = []
    x = 40
    for f in cena.L:
        y = H - 106
        if tam(f):
            cheia = f.barra >= 100
            b.append(f'<rect x="{x}" y="{y}" width="250" height="20" rx="10" fill="#fffaf0"/>'
                     f'<rect x="{x + 3}" y="{y + 3}" width="244" height="14" rx="7" fill="#2a1a2e" opacity="0.6"/>')
            if f.barra > 0:
                b.append(f'<rect x="{x + 3}" y="{y + 3}" width="{244 * f.barra / 100:.1f}" height="14" rx="7" '
                         f'fill="{OURO if cheia else f.cor}"/>')
            rot = "SUPER: ABRAÇO!" if cheia else "super"
            b.append(f'<text x="{x + 4}" y="{y - 8}" font-family="Fredoka" font-size="{20 if cheia else 17}" '
                     f'fill="{"#c98a00" if cheia else "#2a1a2e"}" stroke="#fffaf0" stroke-width="5" paint-order="stroke">{rot}</text>')
            for i, (nome, sim) in enumerate((("formigueiro", "▼"), ("linguada", "►"), ("fisga", "▲"))):
                cx, cy = x + 158 + i * 32, y - 16
                cd = f.cd[nome] / RECARGA[nome]
                ativo = bool(f.esp) and f.esp.get("golpe") == nome
                b.append(f'<circle cx="{cx}" cy="{cy}" r="14" fill="{f.cor if cd <= 0 else "#9aa3ab"}" stroke="#fffaf0" stroke-width="3"/>')
                if cd > 0:
                    a = 2 * math.pi * cd
                    x1, y1 = cx + 14 * math.sin(a), cy - 14 * math.cos(a)
                    b.append(f'<path d="M{cx},{cy} L{cx},{cy - 14} A14,14 0 {1 if cd > 0.5 else 0},1 {x1:.1f},{y1:.1f} Z" '
                             f'fill="#2a1a2e" opacity="0.35"/>')
                if ativo:
                    b.append(f'<circle cx="{cx}" cy="{cy}" r="17" fill="none" stroke="{OURO}" stroke-width="3"/>')
                b.append(f'<text x="{cx}" y="{cy + 6}" text-anchor="middle" font-size="15" fill="#fffaf0">{sim}</text>')
        x += 270
    return "".join(b)


def quadro_svg(cena, golpe_em, rastros, lento=False):
    sh = (((cena.tremor % 2) * 2 - 1) * cena.tremor * 1.4, 0) if cena.tremor else (0, 0)
    mundo = (P.fundo(cena, sh) + fundo_tam(cena, sh) + KA.fx_atras(cena, sh) + fx_tam(cena, sh, False)
             + P.tracos(cena, sh, rastros) + P.lutadores(cena, sh) + fx_tam(cena, sh, True) + P.acertos(cena, sh, golpe_em))
    return doc(W, H, f'<g filter="url(#rough)">{mundo}</g>{P.textos(cena, sh)}{hud_tam(cena)}{P.hud(cena, lento)}',
               P.defs())


def cartao_svg(cena, n, de):
    return doc(W, H, f'<rect width="{W}" height="{H}" fill="#e9d6b4"/>'
               f'<text x="120" y="360" font-family="Fredoka" font-size="40" fill="#5a4630">TAMANDUÁ-BANDEIRA · {n} de {de}</text>'
               f'<text x="120" y="460" font-family="Fredoka" font-size="88" fill="#2a1a2e">{cena.titulo}</text>'
               f'<text x="124" y="540" font-family="Fredoka" font-size="36" fill="#5a4630">{cena.sub}</text>'
               f'<text x="124" y="630" font-family="Fredoka" font-size="30" fill="#5a4630" opacity="0.8">'
               f'1 desenho por tick · tempos reais (60 por segundo) · depois em câmera lenta ¼</text>', P.defs())


# ---------------------------------------------------------------- cenas
def L_(nome, cor, x, face, pct=30, bicho="capivara", y=0.0):
    f = Lut(nome, cor, x, face, pct)
    f.bicho = bicho
    f.y = float(y)
    if bicho == "tamandua":
        f.pose = dict(GUARDA)
        f.pulos_ar = PULOS_AR
    return f


BIC_T0, BIC_T1, BIC_H = 18, 30, 8
MO = (39, 44, 50)


def cenas():
    A_ = lambda x=-70, pct=30: L_("Azul", "azul", x, 1, pct, "tamandua")  # noqa: E731
    R_ = lambda x=60, pct=30, face=-1, y=0.0: L_("Rosa", "rosa", x, face, pct, y=y)  # noqa: E731
    out = []
    out.append(CenaTam("SEQUÊNCIA DE LONGE", "leve, leve: Fisgada → Varrida (garantido, 10%), a mais de 1 bloco",
                       [A_(-70), R_(62)], [(10, "Azul", "leve"), (18, "Azul", "leve")], 70, lento=(8, 52)))
    out.append(CenaTam("FINCADA", "leve, pesado: a Fisgada emenda a picareta (garantido, 15%)",
                       [A_(-70), R_(62)], [(10, "Azul", "leve"), (18, "Azul", "pesado")], 76, lento=(8, 56)))
    out.append(CenaTam("VARRE-PÉ → ARCO ALTO → MOINHO", "▼ leve · ▲ leve (garantido) · pula atrás · Moinho no ar",
                       [A_(-50), R_(48, pct=20)],
                       [(10, "Azul", "leve", "baixo"), (18, "Azul", "leve", "cima"), (MO[0], "Azul", "pulo", 10),
                        (MO[0], "Azul", "anda", 1), (MO[1], "Azul", "anda", 0), (MO[2], "Azul", "leve")],
                       92, lento=(8, 76)))
    out.append(CenaTam("INVESTIDA", "leve correndo: a picareta deitada como lança, desliza ~1 bloco",
                       [A_(-330), R_(80)], [(4, "Azul", "anda", 1), (34, "Azul", "leve")], 84, lento=(28, 70)))
    out.append(CenaTam("PICARETADA", "pesado: 28 ticks de preparo · crava lá na frente, 13%",
                       [A_(-70), R_(66, pct=40)], [(10, "Azul", "pesado")], 84, lento=(10, 66)))
    out.append(CenaTam("ESQUIVA COM O RABO → ÂNCORA", "a marretada passa: ele se cobre com o rabo · pula e crava do alto",
                       [A_(-40), R_(50, pct=40)],
                       [(6, "Rosa", "pesado"), (24, "Azul", "esquiva", "tras"), (38, "Azul", "anda", 1),
                        (44, "Azul", "pulo", 8), (60, "Azul", "anda", 0), (60, "Azul", "pesado")], 120, lento=(18, 104)))
    out.append(CenaTam("BICADA", "leve + ▼ no ar: o bico desce na diagonal e pega quem está embaixo, sem cair em cima",
                       [A_(-150), R_(40)],
                       [(6, "Azul", "pulo", BIC_H), (6, "Azul", "anda", 1), (BIC_T0, "Azul", "anda", 0),
                        (BIC_T1, "Azul", "leve", "baixo")], 84, lento=(4, 70)))
    out.append(CenaTam("▼ FORMIGUEIRO", "especial + baixo: a armadilha 1 bloco à frente; quem pisa fica preso 40 t",
                       [A_(-80), R_(160)],
                       [(8, "Azul", "especial", "baixo"), (30, "Rosa", "anda", -1), (54, "Azul", "leve"),
                        (62, "Azul", "leve")], 110, lento=(6, 90)))
    out.append(CenaTam("► LINGUADA", "especial + lado: a língua sai até 4 blocos e PUXA quem foge · Fisgada → Varrida",
                       [A_(-60), R_(60)],
                       [(8, "Rosa", "anda", 1), (8, "Azul", "especial", "frente"), (40, "Azul", "leve"),
                        (54, "Azul", "leve")], 100, lento=(6, 84)))
    out.append(CenaTam("▲ FISGA E SOBE", "especial + cima: fisga a viga lá em cima (3 blocos), se puxa e luta lá no alto",
                       [A_(-20), R_(150, y=-192)], [(10, "Azul", "especial", "cima"), (40, "Azul", "leve"),
                                                    (48, "Azul", "leve")], 96, lento=(8, 80), vigas=[(40, 210, -192)]))
    out.append(CenaTam("★ ABRAÇO", "SUPER (barrinha cheia · leve + pesado): corre, agarra, 2 apertos e arremessa para trás",
                       [A_(-70), R_(130), L_("Verde", "verde", -260, 1, 30)],
                       [(10, "Azul", "super")], 150, lento=(18, 112), barra={"Azul": 100}))
    return out


# ---------------------------------------------------------------- simulação → quadros → vídeo
TMP = "/tmp/claude-0/tamandua_quadros_%d"


def simula(n, sel=None, so_log=False):
    cena = cenas()[n - 1]
    _CORES_TAM.clear()
    _CORES_TAM.update(f.cor for f in cena.L if tam(f))
    tmp = TMP % n
    cena.tracos = []
    for f in cena.L:
        f._sil = False
    golpe_em, rastros, cam, feitos = {}, {}, {}, {}
    os.makedirs(tmp, exist_ok=True)
    faixas = P.lentas(cena)
    P.ROTULO = ""
    while cena.t < cena.dur:
        antes = {f.nome: (f.preso, f.semctrl) for f in cena.L}
        n_log = len(cena.log)
        cena.passo()
        if so_log:
            continue
        atua(cena)
        P.camera(cena, cam)
        P.junta_tracos(cena, rastros)
        junta_tracos(cena, rastros)
        for ln in cena.log[n_log:]:
            if " acerta " in ln:
                golpe_em[cena.t] = ln.split(" acerta ")[1].split(" em ")[0]
        for f in cena.L:
            p0, s0 = antes[f.nome]
            if f.preso > p0 or f.semctrl > s0:
                f._hit_t = cena.t
        if sel is not None and cena.t not in sel:
            continue
        for lento in ((False, True) if any(a <= cena.t < b for a, b in faixas) and sel is None else (False,)):
            nome = f"{cena.t:04d}{'l' if lento else ''}"
            queue(quadro_svg(cena, golpe_em, rastros, lento), f"{tmp}/{nome}.svg", f"{tmp}/{nome}.png", W, H, 1)
            feitos[nome] = f"{tmp}/{nome}.png"
    if so_log:
        return cena, {}
    if sel is None:
        queue(cartao_svg(cenas()[n - 1], n, len(cenas())), f"{tmp}/cartao.svg", f"{tmp}/cartao.png", W, H, 1)
        feitos["cartao"] = f"{tmp}/cartao.png"
    render_all()
    return cena, feitos


def sequencia(n):
    cena, q = simula(n)
    reais = [q[f"{t:04d}"] for t in range(1, cena.dur + 1)]
    seq = [q["cartao"]] * 80 + reais + [reais[-1]] * 24
    for a, b in P.lentas(cena):
        lentos = [q[f"{t:04d}l"] for t in range(max(a, 1), b)]
        for p in lentos:
            seq += [p] * 4
        seq += [lentos[-1]] * 24
    seq += reais + [reais[-1]] * 30
    return cena, seq


def video(ns, saida):
    seq = []
    for n in ns:
        seq += sequencia(n)[1]
    lst = "/tmp/claude-0/tamandua_lista_" + "_".join(map(str, ns))
    shutil.rmtree(lst, ignore_errors=True)
    os.makedirs(lst)
    for j, p in enumerate(seq):
        os.link(p, os.path.join(lst, f"{j:06d}.png"))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "60", "-i", os.path.join(lst, "%06d.png"),
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", saida], check=True)
    print(saida, f"{len(seq) / 60:.1f} s")


# ---------------------------------------------------------------- garantias: se o 1º acerta, a rota fecha
class CenaFila(CenaTam):
    """O jogador perfeito: aperta o próximo botão da rota a cada tick até ele entrar."""

    def __init__(s, *a, fila=(), **kw):
        super().__init__(*a, **kw)
        s.fila = list(fila)

    def passo(s):
        if s.fila:
            f = s.L_("Azul")
            if s.tenta(f, s.fila[0]):
                s.fila.pop(0)
        super().passo()


ROTAS = [
    ("Fisgada → Varrida", [("leve",), ("leve",)], ["Fisgada", "Varrida"]),
    ("Fisgada → Fincada", [("leve",), ("pesado",)], ["Fisgada", "Fincada"]),
    ("Varre-pé → Arco alto", [("leve", "baixo"), ("leve", "cima")], ["Varre-pé", "Arco alto"]),
]


def _eventos(cena):
    ev = []
    for ln in cena.log:
        if ln[6:].startswith("Azul: ") and "errou" not in ln and "formigueiro em" not in ln and "fisgou" not in ln:
            ev.append(("+", ln.split("Azul: ")[1]))
        elif "Azul acerta " in ln:
            ev.append(("x", ln.split(" acerta ")[1].split(" em ")[0]))
    return ev


def garantias():
    falhas = 0
    for nome, fila, espera in ROTAS:
        ruins, testados = [], 0
        for pct in range(0, 151, 10):
            d0 = int(par(L_("a", "azul", 0, 1, 0, "tamandua"), L_("b", "rosa", 0, 1)))
            for d in range(d0, 241, 2):
                a = L_("Azul", "azul", 0, 1, 0, "tamandua")
                r = L_("Rosa", "rosa", d, -1, pct)
                cena = CenaFila("t", "", [a, r], [], 90, fila=fila)
                cena.roda()
                ev = _eventos(cena)
                if ev[:2] != [("+", espera[0]), ("x", espera[0])]:
                    continue                             # o 1º golpe não acertou: fora da garantia
                testados += 1
                certo = [x for g in espera for x in (("+", g), ("x", g))]
                if ev[:len(certo)] != certo:
                    ruins.append((d, pct, [f"{k}{g}" for k, g in ev[:len(certo)]]))
        falhas += len(ruins)
        print(f"{nome}: {testados} casos em que o 1º acerta · {len(ruins)} falhas")
        for d, pct, hits in ruins[:6]:
            print(f"    d={d} pct={pct}: {hits}")
    # Linguada → Fisgada → Varrida: a língua pega de longe e puxa para o ponto da Fisgada
    ruins, testados = [], 0
    for d in range(120, 320, 8):
        a = L_("Azul", "azul", 0, 1, 0, "tamandua")
        r = L_("Rosa", "rosa", d, -1, 40)
        cena = CenaFila("t", "", [a, r], [], 110, fila=[("especial", "frente"), ("leve",), ("leve",)])
        cena.roda()
        ev = _eventos(cena)
        if ev[:2] != [("+", "Linguada"), ("x", "Linguada")]:
            continue
        testados += 1
        certo = [("+", "Linguada"), ("x", "Linguada"), ("+", "Fisgada"), ("x", "Fisgada"), ("+", "Varrida"), ("x", "Varrida")]
        if ev[:6] != certo:
            ruins.append((d, 40, [f"{k}{g}" for k, g in ev[:6]]))
    falhas += len(ruins)
    print(f"Linguada → Fisgada → Varrida: {testados} casos em que a língua pega · {len(ruins)} falhas")
    for d, pct, hits in ruins[:6]:
        print(f"    d={d} pct={pct}: {hits}")
    return falhas


def alcance():
    """Mede de que distância (centro a centro, no chão) cada golpe pega a capivara parada."""
    botoes = [("Fisgada", ("leve",)), ("Varre-pé", ("leve", "baixo")), ("Arco alto", ("leve", "cima")),
              ("Picaretada", ("pesado",))]
    for nome, bt in botoes:
        pega = []
        for d in range(104, 260, 2):
            a = L_("Azul", "azul", 0, 1, 0, "tamandua")
            r = L_("Rosa", "rosa", d, -1, 30)
            cena = CenaTam("t", "", [a, r], [(2, "Azul") + bt], 70)
            cena.roda()
            if any(f"Azul acerta {nome}" in ln for ln in cena.log):
                pega.append(d)
        txt = f"{min(pega)}–{max(pega)} px" if pega else "não pega"
        print(f"{nome:12s} pega a capivara de {txt} (centro a centro; colado = 104)")


if __name__ == "__main__":
    args = sys.argv[1:]
    if args and args[0] == "log":
        for i in range(1, len(cenas()) + 1):
            if len(args) > 1 and str(i) not in args[1].split(","):
                continue
            c, _ = simula(i, so_log=True)
            print(f"== {i} {c.titulo}")
            for ln in c.log:
                print("  ", ln)
    elif args and args[0] == "garantias":
        sys.exit(1 if garantias() else 0)
    elif args and args[0] == "alcance":
        alcance()
    elif len(args) == 2:
        n, sel = int(args[0]), {int(x) for x in args[1].split(",")}
        shutil.rmtree(TMP % n, ignore_errors=True)
        _, q = simula(n, sel)
        d = os.path.join(C.OUT, "tamandua_demo")
        os.makedirs(d, exist_ok=True)
        for nome, p in q.items():
            shutil.copy(p, os.path.join(d, f"{n}_{nome}.png"))
        print(d, sorted(q))
    elif len(args) == 1:
        n = int(args[0])
        shutil.rmtree(TMP % n, ignore_errors=True)
        video([n], os.path.join(C.OUT, f"tamandua_cena{n}.mp4"))
    else:
        ns = list(range(1, len(cenas()) + 1))
        for n in ns:
            shutil.rmtree(TMP % n, ignore_errors=True)
        video(ns, os.path.join(C.OUT, "tamandua_demo.mp4"))
