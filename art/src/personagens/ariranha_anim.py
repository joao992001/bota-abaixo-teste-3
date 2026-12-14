"""Vídeo demonstrativo da ARIRANHA (2026-12-14): os 8 golpes da matriz e o kit (▼ Berro, ► Zigue-zague,
▲ Cambalhota dupla, ★ O Bando), desenhados tick a tick no design C, contra a capivara, com a MESMA simulação do
animatic e do kit (física, acerto, congelada, preso/lançado, proteções).

Definição: docs/revisoes/golpes_ariranha.md. Os números moram aqui (MOV) até a definição ser aprovada; nada disto está
no jogo nem em data/golpes.json. Não mexe em animatic.py, piloto.py nem kit_anim.py: estende a CenaKit.

Uso: python3 art/src/personagens/ariranha_anim.py             → art/out/personagens/ariranha_demo.mp4 (as cenas todas)
     python3 art/src/personagens/ariranha_anim.py 3           → só a cena 3 (art/out/personagens/ariranha_cena3.mp4)
     python3 art/src/personagens/ariranha_anim.py 3 10,20,30  → cena 3, só esses ticks em PNG (art/out/personagens/ariranha_demo/)
     python3 art/src/personagens/ariranha_anim.py log         → só simula e imprime os eventos
     python3 art/src/personagens/ariranha_anim.py garantias   → confere as rotas garantidas (distâncias × %)
"""
import contextlib
import math
import os
import random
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
import anima as AM  # noqa: E402
import kit_anim as KA  # noqa: E402
import ariranha as AR  # noqa: E402
import golpes_ariranha as GA  # noqa: E402
from svg import doc, queue, render_all  # noqa: E402

W, H = P.W, P.H
DT = AN.DT
OURO = KA.OURO
INK = C.INK

# ---------------------------------------------------------------- quem ela é (golpes_ariranha.md §1)
RUN_ARI = 704.0                  # 11 blocos/s (capivara 9 = 576)
RUN_CAPI = AN.RUN
VOA_MAIS = 1.15                  # leve: quando apanha, voa 15% mais longe
PULOS_AR = 2
LARG = {"capivara": 44.0, "ariranha": 46.0}   # da linha do meio até o focinho (caixa de empurrão = soma dos dois)
PERNA_ARI = sum(AR.RIG["leg"][:2]) - 0.4
SPC = (0, -30)                   # centro do giro do corpo dela
RECARGA = {"berro": 240, "zigue": 150, "cambalhota": 180, "pesado": 42}


def ari(f):
    return getattr(f, "bicho", "capivara") == "ariranha"


def par(a, b):
    return LARG[getattr(a, "bicho", "capivara")] + LARG[getattr(b, "bicho", "capivara")]


# ---------------------------------------------------------------- poses (mãos pelo ombro: golpes_ariranha.pose)
def Q(base="parado", **kw):
    p = GA.pose(base, **kw)
    if "air" not in kw:
        p.pop("air", None)
    return p


def K(t, p, cv="io"):
    return (t, p, cv)


TUCK = GA.GUARDA_TUCK
RABO_G = ((-20, -8), (-33, -6))
GUARDA = Q(lean=8, curva=2, feet=[(-9, 0, 5), (10, 0, 0)], f=(-25, 14, -60), b=(105, 10, 150), face="esforco",
           rabo=RABO_G, ear=4)
APANHA = Q(lean=-18, head=-15, sq=0.9, f=(-125, 15, -150), b=(-155, 13, -175), feet=[(-10, 0, -10), (9, -2, 15)],
           face="apanha", rabo=((-18, 4), (-28, 12)), ear=20)
RODA = Q("queda", lean=-10, f=(-140, 16, -160), b=(170, 15, 190), feet=[(-12, -6, -30), (10, -10, 30)], face="apanha",
         spin_c=SPC)
TRAVADO = Q(lean=-14, head=-10, f=(-100, 15, -120), b=(150, 11, 170), face="susto", feet=[(-11, 0, -5), (9, 0, 5)])
DESLIZA = Q("esquiva")                                     # a esquiva dela: deslize de barriga
DESLIZA_AR = Q("esquiva", dy=0, lean=80, head=-55, feet=[(-20, -12, 150), (-14, -9, 160)])
POUSO = Q("pouso", f=(-10, 14, -30), b=(110, 10, 160))
SOBE = Q("pulo", lean=4, f=(-60, 16, -80), b=(160, 12, 190), face="esforco", ear=-14)
TOPO = Q("pulo", lean=0, sq=1.02, f=(-110, 15, -130), b=(170, 13, 200), face="normal",
         feet=[(-8, -6, 30), (6, -4, 20)], ear=0, rabo=((-18, -10), (-28, -18)))
CAI = Q("queda", lean=-6, f=(-120, 16, -140), b=(-150, 15, -170), ear=30)


def pose_ar(vy):
    if vy < -300:
        return CO.lerp(SOBE, TOPO, max(0.0, min(1.0, (vy + 900) / 600)) * 0.5)
    if vy < 250:
        return CO.lerp(SOBE, TOPO, (vy + 300) / 550) if vy < 0 else CO.lerp(TOPO, CAI, vy / 250 * 0.5)
    return CO.lerp(TOPO, CAI, min(1.0, 0.5 + vy / 1200))


def _ciclo_corrida():
    """Corrida dela: baixa e esticada (inclina mais que a capivara), as 2 chaves balançando ao contrário das pernas."""
    near = [  # (pose, ticks)
        (dict(lean=30, dy=1, sq=0.96, feet=[(-12, -2, 32), (13, 0, -16)], f=(115, 14, 150), b=(10, 16, -20),
              head=-22), 2),                                                                              # contato
        (dict(lean=32, dy=4, sq=0.9, feet=[(-9, -9, 55), (5, 0, 0)], f=(95, 15, 120), b=(35, 16, 20), head=-24), 1),  # desce
        (dict(lean=30, dy=-1, sq=1.0, feet=[(3, -10, 15), (-4, 0, 10)], f=(60, 15, 70), b=(70, 15, 90), head=-22), 2),  # passagem
        (dict(lean=28, dy=-5, sq=1.07, feet=[(11, -5, -10), (-10, -4, 42)], f=(15, 16, -10), b=(110, 14, 140),
              head=-20), 1),                                                                              # alto
    ]
    keys = []
    for lado in (0, 1):
        for k, n in near:
            kk = dict(k)
            if lado:
                kk["feet"] = [k["feet"][1], k["feet"][0]]
                kk["f"], kk["b"] = k["b"], k["f"]
            p = Q(face="esforco", rabo=((-25, -14), (-41, -15)), ear=14, **kk)
            keys.append((p, n, "io"))
    return AM.secondary(AM.build(keys, loop=True), loop=True)


CORRE = _ciclo_corrida()


# ---------------------------------------------------------------- a matriz (golpes_ariranha.md §2)
def _b1():
    r0 = ((-18, -12), (-28, -20))
    return [K(0, Q(lean=-2, curva=-6, sq=1.04, dy=-1, feet=[(-10, 0, 5), (10, 0, 0)], f=(150, 10, 175), b=TUCK,
                   face="esforco", head=-4, ear=-6, rabo=r0)),
            K(1, Q(lean=2, curva=-9, sq=1.03, feet=[(-11, 0, 5), (11, 0, 0)], f=(168, 8, 196), b=TUCK, face="esforco",
                   head=-7, ear=-8, rabo=r0)),
            K(2, Q(dx=5, lean=20, curva=9, dy=1, feet=[(-12, 0, 5), (14, 0, 0)], f=(-4, 17, -4), b=TUCK, face="esforco",
                   head=5, ear=10, rabo=((-22, -6), (-35, -2))), "in"),
            K(3, Q(dx=5, lean=22, curva=11, dy=1, feet=[(-12, 0, 5), (14, 0, 0)], f=(-2, 17, 2), b=TUCK, face="esforco",
                   head=7, ear=14, rabo=((-23, -4), (-36, 2)))),
            K(4, Q(dx=5, lean=19, curva=8, feet=[(-12, 0, 5), (14, 0, 0)], f=(2, 16, 6), b=TUCK, face="esforco", head=4,
                   ear=10, rabo=((-22, -6), (-35, -2)))),
            K(7, GUARDA, "out")]


def _b2():
    return [K(0, Q(lean=8, curva=-5, feet=[(-12, 0, 5), (13, 0, 0)], f=(40, 14, 30), b=(170, 10, 200), face="esforco",
                   head=-3, ear=-4)),
            K(1, Q(lean=10, curva=-9, sq=1.02, feet=[(-12, 0, 5), (13, 0, 0)], f=(80, 12, 100), b=(185, 9, 220),
                   face="esforco", head=-6, ear=-8, rabo=((-18, -12), (-28, -20)))),
            K(2, Q(dx=6, lean=25, curva=11, dy=1, feet=[(-13, 0, 5), (15, 0, 0)], f=(115, 10, 150), b=(-6, 17, -2),
                   tool2_front=True, face="esforco", head=5, ear=14, rabo=((-22, -6), (-35, -2))), "in"),
            K(3, Q(dx=6, lean=27, curva=13, dy=1, feet=[(-13, 0, 5), (15, 0, 0)], f=(118, 10, 155), b=(-3, 17, 4),
                   tool2_front=True, face="esforco", head=7, ear=18, rabo=((-23, -4), (-36, 2)))),
            K(4, Q(dx=6, lean=24, curva=10, feet=[(-13, 0, 5), (15, 0, 0)], f=(110, 10, 150), b=(2, 16, 8), tool2_front=True,
                   face="esforco", head=4, ear=12)),
            K(7, GUARDA, "out")]


def _catraca():
    return [K(0, Q(lean=6, curva=-4, sq=1.02, f=(120, 12, 170), b=(135, 11, 190), feet=[(-12, 0, 5), (12, 0, 0)],
                   face="forca", head=-5, ear=-6)),
            K(2, Q(lean=-6, curva=-13, sq=1.07, dy=-1, f=(150, 11, 215), b=(160, 10, 232), feet=[(-13, 0, 5), (12, 0, 0)],
                   face="forca", head=-11, ear=-14, rabo=((-18, -14), (-26, -24)))),
            K(3, Q(dx=5, lean=20, curva=8, f=(-30, 17, -62), b=(35, 17, 30), tool2_front=True, feet=[(-13, 0, 5), (15, 0, 0)],
                   face="grito", head=0, ear=10), "in"),
            K(4, Q(dx=5, lean=27, curva=11, sq=0.94, dy=2, f=(-14, 17, -22), b=(8, 17, 38), tool2_front=True,
                   feet=[(-14, 0, 5), (16, 0, 0)], face="grito", head=6, ear=18, rabo=((-24, -4), (-38, 0))), "lin"),
            K(5, Q(dx=5, lean=27, curva=12, sq=0.92, dy=3, f=(-15, 17, -10), b=(8, 17, 60), tool2_front=True,
                   feet=[(-14, 0, 5), (16, 0, 0)], face="grito", head=8, ear=22, rabo=((-25, -2), (-40, 4)))),
            K(7, Q(dx=5, lean=24, curva=9, sq=0.95, dy=2, f=(-10, 16, 0), b=(10, 16, 55), tool2_front=True,
                   feet=[(-14, 0, 5), (16, 0, 0)], face="satisfeito", head=4, ear=14)),
            K(13, GUARDA, "out")]


def _alavanca():
    return [K(0, Q(lean=12, sq=0.94, dy=2, curva=4, f=(60, 15, 90), b=TUCK, face="forca", feet=[(-11, 0, 0), (12, 0, 0)])),
            K(2, Q(lean=18, sq=0.84, dy=6, curva=10, head=-6, f=(95, 15, 125), b=TUCK, face="forca", ear=-12,
                   feet=[(-12, 0, 0), (12, 0, 0)], rabo=((-20, -2), (-32, 2)))),
            K(3, Q(dx=5, lean=18, sq=1.0, dy=2, f=(0, 17, -28), b=(140, 10, 170), face="grito", head=-8, ear=-4,
                   feet=[(-10, 0, 5), (10, 0, 0)]), "in"),
            K(4, Q(lean=-10, sq=1.14, dy=-1, air=-6, f=(-82, 17, -84), b=(150, 8, 160), face="grito", ear=-20, head=-16,
                   curva=-8, feet=[(-5, 0, 20), (6, 0, 10)], rabo=((-16, 2), (-22, 14)))),
            K(5, Q(lean=-12, sq=1.15, dy=-1, air=-8, f=(-86, 17, -88), b=(152, 8, 162), face="grito", ear=-24,
                   head=-18, curva=-9, feet=[(-5, 0, 20), (6, 0, 10)], rabo=((-16, 4), (-22, 16)))),
            K(6, Q(lean=-8, sq=1.08, air=-4, f=(-80, 16, -82), b=(150, 9, 165), face="satisfeito", ear=-14, head=-12,
                   feet=[(-6, 0, 15), (7, 0, 8)])),
            K(12, GUARDA, "out")]


def _rabada():
    return [K(0, Q(lean=30, sq=0.88, dy=5, head=-22, curva=8, f=(70, 12, 130), b=(80, 10, 140), face="forca", ear=14,
                   rabo=((-22, -14), (-34, -24)), feet=[(-12, 0, 0), (12, 0, 0)], flip=1.0)),
            K(1, Q(lean=36, sq=0.86, dy=7, head=-28, curva=10, f=(70, 12, 130), b=(80, 10, 140), face="forca", ear=16,
                   rabo=((-22, -18), (-36, -30)), feet=[(-12, 0, 0), (12, 0, 0)], flip=1.0)),
            K(2, Q(lean=40, sq=0.84, dy=9, head=-30, curva=12, f=(80, 12, 130), b=(90, 10, 140), face="esforco", ear=24,
                   rabo=((-24, -4), (-44, -3)), feet=[(-12, 0, 0), (11, 0, 0)], flip=-1.0), "in"),
            K(3, Q(lean=38, sq=0.85, dy=9, head=-28, curva=12, f=(85, 12, 135), b=(95, 10, 145), face="esforco", ear=26,
                   rabo=((-26, 0), (-46, 2)), feet=[(-12, 0, 0), (11, 0, 0)], flip=-1.0), "lin"),
            K(4, Q(lean=22, sq=0.9, dy=4, f=(-10, 15, -30), b=TUCK, face="satisfeito", ear=12, curva=4,
                   rabo=((-22, -6), (-34, -2)), feet=[(-12, 0, 0), (12, 0, 0)], flip=1.0)),
            K(5, Q(lean=20, sq=0.9, dy=4, f=(-10, 15, -30), b=TUCK, face="satisfeito", ear=10,
                   rabo=((-22, -6), (-34, -2)), feet=[(-12, 0, 0), (12, 0, 0)], flip=1.0)),
            K(10, dict(GUARDA, flip=1.0), "out")]


def _torpedo():
    return [K(0, Q("corre_contato", f=(10, 16, 0), b=(30, 14, -10), tool2_front=True, face="esforco")),
            K(1, Q("corre_contato", lean=58, dy=6, head=-44, f=(0, 17, -2), b=(10, 16, 4), tool2_front=True,
                   face="grito", feet=[(-16, -4, 60), (10, -2, 20)])),
            K(2, Q("esquiva", air=-10, lean=80, dy=10, head=-62, f=(-6, 17, -4), b=(4, 17, 6), tool2_front=True,
                   feet=[(-17, -10, 165), (-13, -7, 170)], face="grito", ear=34, rabo=((-38, -14), (-54, -12))), "in"),
            K(5, Q("esquiva", air=-3, lean=78, dy=11, head=-60, f=(-6, 17, -4), b=(4, 17, 6), tool2_front=True,
                   feet=[(-17, -10, 165), (-13, -7, 170)], face="grito", ear=30, rabo=((-38, -12), (-54, -8)))),
            K(9, Q("esquiva", f=(-4, 15, -4), b=(6, 15, 6), tool2_front=True, face="grito")),
            K(13, Q("esquiva", lean=52, dy=8, head=-34, f=(40, 15, 20), b=(60, 14, 40), feet=[(-14, -4, 120), (6, 0, 20)],
                    face="satisfeito", ear=16)),
            K(19, GUARDA, "out")]


def _moinho():
    sp = dict(spin_c=SPC)
    return [K(0, Q("pulo", lean=-4, f=(-120, 15, -150), b=(-150, 14, -180), face="esforco", ear=-8, spin=0.0, **sp)),
            K(1, Q("pulo", lean=-6, f=(-150, 15, -170), b=(-170, 13, -190), face="esforco", ear=-10, spin=-18.0, **sp)),
            K(2, Q("pulo", lean=10, f=(-10, 17, -10), b=(170, 14, 180), spin=60.0, face="grito", ear=20, **sp), "in"),
            K(5, Q("pulo", lean=10, f=(-10, 17, -10), b=(170, 14, 180), spin=330.0, face="grito", ear=24, **sp), "lin"),
            K(7, Q("pulo", lean=4, sq=1.04, f=(-20, 15, -20), b=(150, 12, 170), spin=360.0, face="satisfeito", ear=-6,
                   **sp)),
            K(12, dict(TOPO, spin=360.0, **sp), "out")]


def _prego():
    pe = [(-12, -4, -10), (8, -6, 20)]
    return [K(0, Q("pulo", lean=-2, sq=1.06, f=(-90, 16, -100), b=(-80, 16, -90), face="forca", ear=-14,
                   feet=[(-7, -6, 30), (6, -4, 20)])),
            K(3, Q("pulo", sq=1.1, lean=0, f=(-96, 16, -96), b=(-84, 16, -80), face="forca", ear=-16, head=-6,
                   feet=[(-7, -6, 30), (6, -4, 20)])),
            K(4, Q("queda", lean=16, sq=1.04, head=-6, f=(20, 16, 40), b=(30, 15, 50), tool2_front=True, face="grito",
                   ear=30, feet=pe), "in"),
            K(5, Q("queda", lean=26, sq=1.06, head=-10, f=(48, 16, 66), b=(58, 15, 72), tool2_front=True, face="grito",
                   ear=36, feet=pe)),
            K(9, Q("queda", lean=24, sq=1.05, head=-8, f=(46, 16, 64), b=(56, 15, 70), tool2_front=True, face="grito",
                   ear=36, feet=pe)),
            K(16, CAI, "out")]


PREGO_POUSO = [K(0, Q("pouso", f=(40, 15, 60), b=(55, 14, 75), tool2_front=True, face="satisfeito", sq=0.74, dy=8)),
               K(3, Q("pouso", f=(40, 15, 60), b=TUCK, face="satisfeito")),
               K(9, GUARDA, "out")]


def _chave_dupla(prep, erro=False):
    k = prep
    fim = k + 3 + 4 + (22 if erro else 7) - 1
    keys = [K(0, Q(lean=-2, f=(120, 13, 160), b=(140, 12, 180), face="forca", feet=[(-12, 0, 5), (12, 0, 0)], head=-4)),
            K(max(1, k // 2), Q("pesado_prep", lean=-9, curva=-8, face="forca", head=-6, ear=-6)),
            K(k - 1, Q("pesado_prep", lean=-13, curva=-14, sq=1.07, dy=-1, face="forca", head=-10, ear=-12,
                       rabo=((-18, -14), (-26, -26)))),
            K(k, Q(lean=12, sq=0.95, curva=4, dy=1, f=(-50, 17, -40), b=(-70, 15, -70), face="grito", head=-4, ear=6,
                   feet=[(-13, 0, 10), (14, 0, 0)]), "in"),
            K(k + 1, Q("pesado_golpe", dx=5, lean=30, f=(12, 17, 28), b=(2, 17, 14), face="grito",
                       rabo=((-24, -12), (-38, -18)))),
            K(k + 2, Q("pesado_golpe", dx=6, lean=33, sq=0.84, dy=6, head=-16, f=(14, 17, 32), b=(4, 17, 18), face="grito",
                       ear=22, rabo=((-26, -14), (-40, -22))))]
    if not erro:
        keys += [K(k + 6, Q("pesado_golpe", dx=4, lean=26, sq=0.9, dy=4, face="satisfeito", f=(30, 16, 40), b=(15, 16, 8),
                            tool2_front=True)),
                 K(fim, GUARDA, "out")]
    else:      # errou: as chaves batem no chão e ela fica presa, puxando
        keys += [K(k + 5, Q("pesado_golpe", lean=34, sq=0.82, dy=8, head=-6, face="susto", ear=28, f=(40, 17, 80),
                            b=(30, 17, 70), tool2_front=True)),
                 K(k + 16, Q("pesado_golpe", lean=30, sq=0.84, dy=7, head=-2, face="tonto", ear=20, f=(40, 17, 80),
                             b=(30, 17, 70), tool2_front=True)),
                 K(fim, GUARDA, "out")]
    return keys


def _tesourada(erro=False):
    keys = [K(0, Q("pulo", lean=-4, f=(-30, 16, -40), b=(40, 16, 50), face="forca", ear=-6)),
            K(9, Q("pulo", lean=-10, sq=1.08, f=(-70, 17, -75), b=(80, 16, 85), face="forca", ear=-20,
                   feet=[(-8, -3, 30), (6, -1, 20)])),
            K(10, Q("pulo", lean=8, f=(-30, 17, -50), b=(35, 17, 55), tool2_front=True, face="grito", ear=4,
                    feet=[(-10, -2, 25), (6, -2, 15)]), "in"),
            K(11, Q("pulo", dx=4, lean=22, sq=0.96, f=(14, 17, -12), b=(4, 17, 40), tool2_front=True, face="grito", ear=20,
                    feet=[(-12, -2, 20), (6, -3, 10)])),
            K(12, Q("pulo", dx=4, lean=25, sq=0.95, f=(18, 17, -4), b=(8, 17, 34), tool2_front=True, face="grito", ear=24,
                    feet=[(-12, -2, 20), (6, -3, 10)])),
            K(16, Q("queda", lean=10, f=(-30, 15, -40), b=(20, 15, 30), face="satisfeito" if not erro else "susto"))]
    keys.append(K(26 if not erro else 34, CAI, "out"))
    return keys


def _g(nome, botao, prep, ativo, segura, volta, congela, atordoa, dano, ang, forca, por, reacao, **kw):
    return dict(nome=nome, botao=botao, prep=prep, ativo=ativo, segura=segura, volta=volta, congela=congela,
                atordoa=atordoa, dano=dano, angulo=ang, forca=forca, forca_por=por, reacao=reacao, **kw)


# golpes da matriz. passo = px por tick (o passo à frente dos encadeados; para encostado no rival)
MOV = {
    "beliscao": _g("Beliscão", "leve", 2, 1, 2, 3, 2, 12, 2, 10, 120, 0.25, "encolhe", chaves=_b1(), passo={1: 3, 2: 3},
                   encadeia={"beliscao": "beliscao2"}, acerta=("tool",)),
    "beliscao2": _g("Beliscão", "leve", 2, 1, 2, 3, 2, 12, 2, 10, 120, 0.25, "encolhe", chaves=_b2(),
                    passo={0: 4, 1: 5, 2: 4}, encadeia={"beliscao": "catraca", "chave_dupla": "arremate"},
                    acerta=("tool2",)),
    "catraca": _g("Catraca", "leve", 3, 2, 3, 6, 3, None, 4, 35, 600, 7.5, "lancado", chaves=_catraca(),
                  passo={1: 4, 2: 5, 3: 4}, acerta=("tool", "tool2"), grande=True),
    "alavanca": _g("Alavanca", "leve", 3, 2, 2, 6, 3, None, 4, 85, 700, 6.5, "lancado", chaves=_alavanca(),
                   passo={1: 4, 2: 5, 3: 5}, acerta=("tool",), grande=True, pulo_cancela=True),
    "rabada": _g("Rabada", "leve", 2, 2, 2, 5, 2, 14, 3, 85, 400, 1.6, "levanta", dois_lados=True, chaves=_rabada(),
                 encadeia={"alavanca": "alavanca"}, caixa=[(-66, -28, 78, 2)]),
    "torpedo": _g("Torpedo", "leve", 2, 8, 0, 10, 3, None, 4, 20, 800, 8.0, "lancado", chaves=_torpedo(),
                  caixa=[(4, -36, 74, 2)], grande=True),
    "moinho": _g("Moinho", "leve", 2, 4, 2, 5, 2, 12, 3, 65, 180, 0.4, "encolhe", chaves=_moinho(), ar=True, paira=10,
                 encadeia={"prego": "prego"}, acerta=("tool", "tool2"), pulo_cancela=True),
    "prego": _g("Prego", "leve", 4, 4, 2, 7, 3, None, 4, -75, 600, 5.0, "cravado", chaves=_prego(), ar=True,
                acerta=("tool", "tool2"), grande=True),
    "chave_dupla": _g("Chave dupla", "pesado", 16, 3, 4, 7, 5, None, 10, 40, 950, 11.5, "lancado",
                      chaves=_chave_dupla(16), chaves_erro=_chave_dupla(16, True), volta_erro=22,
                      passo={15: 5, 16: 5, 17: 3}, acerta=("tool", "tool2")),
    "arremate": _g("Arremate", "pesado", 6, 3, 4, 7, 5, None, 10, 40, 950, 11.5, "lancado",
                   chaves=_chave_dupla(6), chaves_erro=_chave_dupla(6, True), volta_erro=22,
                   passo={4: 4, 5: 5, 6: 5, 7: 3}, acerta=("tool", "tool2")),
    "tesourada": _g("Tesourada", "pesado", 10, 3, 4, 10, 5, None, 9, 45, 900, 10.0, "lancado", chaves=_tesourada(),
                    chaves_erro=_tesourada(True), volta_erro=18, ar=True, acerta=("tool", "tool2"), freia=True),
}

# ---------------------------------------------------------------- o kit (golpes_ariranha.md §3)
KIT = {
    "berro": _g("Berro", "pesado", 6, 4, 0, 12, 3, None, 3, 30, 550, 3.0, "lancado", dois_lados=True, caixa=[(-88, -88, 88, 4)]),
    "zigue": _g("Zigue", "leve", 4, 8, 0, 10, 2, 14, 2, 0, 0, 0.0, "encolhe"),
    "zague": _g("Zague", "pesado", 0, 8, 0, 10, 4, None, 4, 65, 640, 6.0, "lancado"),
    "cambalhota": _g("Cambalhota", "leve", 3, 9, 0, 0, 2, 12, 2, 88, 560, 1.0, "levanta"),
    "cambalhota2": _g("Cambalhota", "pesado", 0, 9, 0, 0, 4, None, 4, 80, 800, 8.0, "lancado"),
    "bando": _g("Bando", "leve", 20, 24, 0, 30, 2, 14, 3, 0, 420, 0.0, "encolhe"),
    "mae": _g("Mãe", "pesado", 0, 0, 0, 0, 6, None, 7, 35, 1000, 12.0, "lancado"),
}
ZIG_VEL, ZIG_VIRA_T = 18.0, 2
CAMB_ALT, CAMB_GIRO, CAMB_VX = 192.0, 9, 150.0
PREGO_VX = 240.0
BANDO_VEL, BANDO_CADA, BANDO_FAIXA = 24.0, 8, 430.0
BANDO = [(0.62, "bando"), (0.72, "bando"), (1.0, "mae")]        # escala, golpe: 2 filhotes e a mãe

for _k, _v in list(MOV.items()) + list(KIT.items()):
    KA.GOLPE["ari_" + _k] = {c: _v[c] for c in ("nome", "botao", "congela", "atordoa", "dano", "angulo", "forca",
                                                 "forca_por", "reacao")}
    for _c in ("paira", "dois_lados"):
        if _v.get(_c):
            KA.GOLPE["ari_" + _k][_c] = _v[_c]
V.ONO.update({"Beliscão": "TIC!", "Catraca": "TRRAC!", "Alavanca": "TÓC!", "Rabada": "VAP!", "Torpedo": "FIUM!",
              "Moinho": "VUP!", "Prego": "PLÉC!", "Chave dupla": "CRÉC!", "Arremate": "CRÉC!", "Tesourada": "TCHAC!",
              "Berro": "ÔÔNK!", "Zigue": "ZIP!", "Zague": "ZAP!", "Cambalhota": "VUPT!", "Bando": "TUM!",
              "Mãe": "ÔÔNK!"})
GRANDES = {"Catraca", "Alavanca", "Torpedo", "Prego", "Chave dupla", "Arremate", "Tesourada", "Zague", "Mãe"}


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


# ---------------------------------------------------------------- caixas de acerto pela cabeça das chaves
def _tf(pose, p):
    sp = pose.get("spin", 0.0)
    if sp:
        cx, cy = pose.get("spin_c", SPC)
        p = C.add(C.rot((p[0] - cx, p[1] - cy), sp), (cx, cy))
    fl = -1 if pose.get("flip", 1.0) < 0 else 1
    return (p[0] * fl, p[1] + pose.get("air", 0.0))


def cabeca(pose, chave):
    x, y, ang = pose[chave]
    return _tf(pose, C.add((x, y), C.rot((21, 0), ang)))


def caixa_chaves(pose, chaves, pad=13):
    out = []
    for ch in chaves:
        cx, cy = cabeca(pose, ch)
        out.append((cx - pad, cy - pad, cx + pad, cy + pad))
    return out


# ---------------------------------------------------------------- a cena
class CenaAri(KA.CenaKit):
    def __init__(s, *a, **kw):
        super().__init__(*a, **kw)
        for f in s.L:
            if ari(f):
                f.cd = {k: 0 for k in RECARGA}
                f.pulos_ar = PULOS_AR
                f._salto = -99
        s.rastros_ari = {}

    # ----- botões
    def resolve_ari(s, f, botao, dirx):
        chao = f.no_chao()
        if botao == "leve":
            if chao:
                if dirx == "cima":
                    return "alavanca"
                if dirx == "baixo":
                    return "rabada"
                if abs(f.vx) > RUN_ARI * AN.CTRL["combo"]["corrida_vel"] and not f.esp:
                    return "torpedo"
                return "beliscao"
            return "prego" if dirx == "baixo" else "moinho"
        return "chave_dupla" if chao else "tesourada"

    def tenta_(s, f, acao):
        if not ari(f):
            return super().tenta_(f, acao)
        tipo, arg = acao[0], acao[1] if len(acao) > 1 else None
        e = f.esp
        if f.congela or f.travado or f.preso or f.semctrl or f.pouso:
            return False
        if tipo in ("leve", "pesado"):
            nome = s.resolve_ari(f, tipo, arg)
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
            s.comeca_ari(f, nome)
            return True
        if tipo == "pulo" and e:
            g = MOV.get(e["golpe"], {})
            if not (g.get("pulo_cancela") and e.get("acertou") and e["fase"] in ("segura", "volta")):
                return False
            s.fim_ari(f)
            e = None
        if tipo == "especial":
            if e or not f.livre():
                return False
            nome = {"baixo": "berro", "cima": "cambalhota"}.get(arg, "zigue")
            if f.cd[nome] > 0:
                s.texto(f, "recarregando")
                return True
            if not f.no_chao():
                if not f.esp_ar:
                    return False
                f.esp_ar = False
            f.cd[nome] = RECARGA[nome]
            s.comeca_ari(f, nome)
            return True
        if tipo == "super":
            if e or not f.livre() or not f.no_chao():
                return False
            if f.barra < 100:
                s.texto(f, "barra vazia")
                return True
            f.barra = 0.0
            s.textos.append({"t": s.t, "x": f.x, "y": f.y - 130, "txt": "SUPER!", "cor": "#c98a00"})
            s.comeca_ari(f, "bando")
            return True
        if e:
            return False
        ok = AN.Cena.tenta_(s, f, acao)
        if ok and tipo == "pulo" and not f.no_chao():
            f._salto = s.t                       # pulo no ar: cambalhota de enfeite
        return ok

    def comeca_ari(s, f, nome):
        p0 = dict(getattr(f, "pose", GUARDA))
        s.n_golpes = getattr(s, "n_golpes", 0) + 1
        f.esp = {"uid": s.n_golpes, "nome": "ari", "golpe": nome, "t": 0, "fase": "prep", "x0": f.x, "alvos": set(), "hb": [], "hbs": [],
                 "alvos_g": {}, "p0": p0, "acertou": False, "erro": False}
        f.golpe, f.estado, f.anda, f.inicio = None, "esp", 0, None
        g = MOV.get(nome)
        if g and g["botao"] == "pesado":
            f.cd["pesado"] = RECARGA["pesado"]
        if g and not g.get("ar") and nome != "torpedo":
            f.vx = 0.0
        if nome == "moinho":
            f.vy = min(f.vy, 0.0) * 0.35          # troca no ar: segura a subida
        if nome == "prego":
            f.paira = 0                           # o Prego mergulha: acaba a pairada do Moinho
        s.log.append(f"t{s.t:4d} {f.nome}: {(g or KIT[nome])['nome']}")

    def fim_ari(s, f):
        f.esp = None
        f.estado = "livre"
        f.inicio = None
        if f.no_chao():
            f.vx = 0.0

    # ----- um tick
    def atualiza(s, f):
        if not ari(f):
            return super().atualiza(f)
        if not f.esp:
            AN.RUN = RUN_ARI
            try:
                super().atualiza(f)
            finally:
                AN.RUN = RUN_CAPI
        else:
            super().atualiza(f)                    # CenaKit: recargas, congelada e o _ari abaixo
        if f.no_chao():
            f.pulos_ar = PULOS_AR
        f.pose = dict(f.pose)

    def _ari(s, f, e):
        e["hbs"] = []
        nome = e["golpe"]
        if nome in KIT:
            return getattr(s, "_k_" + nome)(f, e)
        g, t = MOV[nome], e["t"]
        if t == g["prep"] + g["ativo"] and not e["acertou"] and g.get("volta_erro"):
            e["erro"] = True
            s.log.append(f"t{s.t:4d} {f.nome}: errou a {g['nome']} → presa {g['volta_erro']} t")
        if e.get("pouso_t") is not None:            # o Prego pousou: termina no chão
            u = t - e["pouso_t"]
            f.pose = KA.chaves(PREGO_POUSO, u)
            e["fase"] = "volta"
            if u >= PREGO_POUSO[-1][0]:
                s.fim_ari(f)
            return
        if t >= total(g, e["erro"]):
            s.fim_ari(f)
            f.pose = s.pose_livre(f)
            return
        e["fase"] = fase_de(g, t, e["erro"])
        keys = g["chaves_erro"] if e["erro"] and "chaves_erro" in g else g["chaves"]
        p = KA.chaves(keys, t)
        if t == 0 and e.get("p0"):
            p = CO.lerp(e["p0"], p, 0.5)
        # física do golpe
        g_mult = 1.0
        if g.get("ar"):
            if f.paira > 0:
                f.paira -= 1
                g_mult, f.vy = 0.0, min(f.vy, 0.0) * 0.5
            elif g.get("freia") and e["fase"] == "prep":
                f.vy *= 0.6
                f.vx *= 0.85
                g_mult = 0.0
            elif nome == "prego":
                if e["fase"] == "prep":
                    f.vy, g_mult = 0.0, 0.0
                    f.vx = f.face * PREGO_VX              # para no ar e já vai para a frente
                elif e["fase"] == "ativo" and t == g["prep"]:
                    f.vy, f.vx = 700.0, f.face * PREGO_VX  # mergulha na diagonal
            elif nome == "moinho" and e["fase"] in ("prep", "ativo"):
                g_mult = 0.5
        elif nome == "torpedo":
            u = t - g["prep"]
            if e["fase"] == "prep":
                f.vx = f.face * max(abs(f.vx), 700.0)
            elif e["fase"] == "ativo":
                f.vx = f.face * (1000.0 - 45.0 * u)
            else:
                f.vx -= f.vx / 4
        else:
            f.vx += max(-AN.CTRL["decel_ground"] * DT, min(AN.CTRL["decel_ground"] * DT, -f.vx))
        estava_ar = not f.no_chao()
        s.fisica(f, g_mult)
        if estava_ar and f.no_chao():
            if nome == "prego":
                e["pouso_t"] = t
                f.vx = 0.0
                s.fx.append({"tipo": "poeira", "t": s.t, "x": f.x + f.face * 30, "y": 0, "s": 1.3})
                s.tremor = max(s.tremor, 3)
                f.pose = KA.chaves(PREGO_POUSO, 0)
                return
            s.fim_ari(f)
            f.pouso = 4
            s.fx.append({"tipo": "poeira", "t": s.t, "x": f.x, "y": 0, "s": 1.0})
            f.pose = s.pose_livre(f)
            return
        dx = g.get("passo", {}).get(t, 0.0)
        if dx:
            f.x += f.face * s.passo_livre(f, dx)
        if e["fase"] == "ativo":
            if "caixa" in g:
                e["hbs"] = [(s.ret_mundo(f, r), "ari_" + nome, "a") for r in g["caixa"]]
            else:
                ant = e.get("pose_ant") or p
                cx = caixa_chaves(p, g["acerta"]) + caixa_chaves(CO.lerp(ant, p, 0.5), g["acerta"])
                e["hbs"] = [(s.ret_mundo(f, r), "ari_" + nome, "a") for r in cx]
        if nome == "torpedo" and e["fase"] == "ativo":
            p["fx_b"] = [("linhas", -40, -26, 5, 30)]
        if nome == "rabada" and e["fase"] == "ativo":
            p["fx_b"] = [("elipse", 0, -8, 46, 9, 200, 520, 6)]
        if nome == "chave_dupla" and e["fase"] == "prep" and t >= g["prep"] - 7:
            p["dx"] = p.get("dx", 0) + (0.7 if t % 2 else -0.7)
        e["pose_ant"] = p
        f.pose = p

    def fisica(s, f, g_mult=1.0):
        f.vy = min(f.vy + AN.GRAV * g_mult * DT, AN.MAXF)
        f.x += f.vx * DT
        f.y += f.vy * DT
        if f.y >= 0:
            f.y, f.vy = 0.0, 0.0

    # ----- o kit
    def _k_berro(s, f, e):
        g, t = KIT["berro"], e["t"]
        n = g["prep"] + g["ativo"] + g["volta"]
        if t >= n:
            return s.fim_ari(f)
        e["fase"] = fase_de(g, t)
        f.pose = KA.chaves(BERRO, t)
        if t == 0 and e.get("p0"):
            f.pose = CO.lerp(e["p0"], f.pose, 0.5)
        if not f.no_chao() and t < g["prep"] + g["ativo"]:
            f.vy = 0.0                               # no ar, a onda segura a queda
        else:
            s.fisica(f)
        if e["fase"] == "ativo":
            e["hbs"] = [(s.ret_mundo(f, r), "ari_berro", "a") for r in g["caixa"]]
            f.pose["dx"] = f.pose.get("dx", 0) + (0.8 if s.t % 2 else -0.8)
            if t == g["prep"]:
                s.fx.append({"tipo": "berro", "t": s.t, "x": f.x + f.face * 14, "y": f.y - 66, "face": f.face})
                s.tremor = max(s.tremor, 4)

    def _k_zigue(s, f, e):
        g, t = KIT["zigue"], e["t"]
        ida0 = g["prep"]
        vira0 = ida0 + g["ativo"]
        volta0 = vira0 + ZIG_VIRA_T
        fim0 = volta0 + KIT["zague"]["ativo"]
        n = fim0 + KIT["zague"]["volta"]
        e["atravessa"] = ida0 <= t < fim0
        if t >= n:
            return s.fim_ari(f)
        if t < ida0:
            e["fase"] = "prep"
            f.pose = KA.chaves(ZIG_PREP, t)
            if t == 0 and e.get("p0"):
                f.pose = CO.lerp(e["p0"], f.pose, 0.5)
        elif t < vira0:
            e["fase"] = "ativo"
            u = t - ida0
            f.x += f.face * ZIG_VEL
            f.pose = dict(ZIG_DASH, fx_b=[("linhas", -40, -30, 4, 34)], face="grito")
            e["hbs"] = [(s.ret_mundo(f, (-8, -46, 50, 2)), "ari_zigue", "ida")]
            if u == 0:
                s.fx.append({"tipo": "poeira", "t": s.t, "x": f.x - f.face * 20, "y": 0, "s": 0.8})
        elif t < volta0:
            e["fase"] = "ativo"
            u = t - vira0
            if u == 0:
                f.face = -f.face                     # derrapa e vira
                s.fx.append({"tipo": "poeira", "t": s.t, "x": f.x - f.face * 16, "y": 0, "s": 1.1})
            f.pose = dict(ZIG_VIRA)
        elif t < fim0:
            e["fase"] = "ativo"
            f.x += f.face * ZIG_VEL
            f.pose = dict(ZIG_DASH, fx_b=[("linhas", -40, -30, 4, 34)], face="satisfeito" if e.get("zag") else "grito")
            e["hbs"] = [(s.ret_mundo(f, (-8, -46, 50, 2)), "ari_zague", "volta")]
        else:
            e["fase"] = "volta"
            f.pose = KA.chaves(ZIG_FIM, t - fim0)
        if not f.no_chao():
            f.vy = 0.0                               # no ar vai e volta reto, sem cair
        f.y = min(f.y, 0.0)

    def _k_cambalhota(s, f, e):
        g, t = KIT["cambalhota"], e["t"]
        if t < g["prep"]:
            e["fase"] = "prep"
            f.pose = KA.chaves(CAMB_PREP, t)
            if t == 0 and e.get("p0"):
                f.pose = CO.lerp(e["p0"], f.pose, 0.5)
            return
        u = t - g["prep"]
        e["fase"] = "ativo"
        if u == 0:
            e["y0"] = f.y
            s.fx.append({"tipo": "poeira", "t": s.t, "x": f.x, "y": 0, "s": 1.2})
        yy = e["y0"] - CAMB_ALT * (1 - (1 - min(1.0, (u + 1) / (2 * CAMB_GIRO))) ** 2)
        f.vy = (yy - f.y) * 60
        f.y = yy
        f.vx = f.face * CAMB_VX
        f.x += f.vx * DT
        f.pose = dict(CAMB_GIRO_P, spin=360.0 * (u + 1) / CAMB_GIRO)
        volta = u // CAMB_GIRO
        for o in s.L:                                # a 1ª cambalhota prende e leva junto para cima
            ar_ = e.get("arrasta", {}).get(o.nome)
            if ar_ and volta == 0 and o.preso > 0:
                o.x, o.y, o.vy = f.x + f.face * ar_[0], min(0.0, f.y + ar_[1]), f.vy
        e["hbs"] = [(s.ret_mundo(f, (-28, -78, 58, 4)), "ari_cambalhota" if volta == 0 else "ari_cambalhota2", str(volta))]
        if u >= 2 * CAMB_GIRO - 1:
            f.vy = -60.0
            f.pose["spin"] = 0.0
            s.fim_ari(f)

    def _k_bando(s, f, e):
        g, t = KIT["bando"], e["t"]
        e["armadura"] = t < g["prep"]
        n = g["prep"] + g["ativo"] + g["volta"]
        if t >= n and not any(c["viva"] for c in e.get("corre", [])):
            return s.fim_ari(f)
        if t == 2:
            e["faixa"] = {"tipo": "faixa", "t": s.t, "x0": f.x + f.face * 30, "x1": f.x + f.face * BANDO_FAIXA,
                          "fim": None}
            s.fx.append(e["faixa"])
        if t < g["prep"]:
            e["fase"] = "prep"
            f.pose = KA.chaves(BANDO_PREP, t)
            if t in (4, 12):
                s.fx.append({"tipo": "berro", "t": s.t, "x": f.x + f.face * 14, "y": f.y - 66, "face": f.face,
                             "lado": -1})
        elif t < g["prep"] + g["ativo"]:
            e["fase"] = "ativo"
            f.pose = KA.chaves(BANDO_TORCE, t - g["prep"])
        else:
            e["fase"] = "volta"
            f.pose = KA.chaves(BANDO_FIM, min(t - g["prep"] - g["ativo"], BANDO_FIM[-1][0]))
            if e.get("faixa") and e["faixa"]["fim"] is None:
                e["faixa"]["fim"] = s.t
        e.setdefault("corre", [])
        u = t - g["prep"]
        if 0 <= u and u % BANDO_CADA == 0 and len(e["corre"]) < len(BANDO):
            k, gk = BANDO[len(e["corre"])]
            c = {"tipo": "bando", "t": s.t, "x0": f.x - f.face * 70, "face": f.face, "k": k, "g": gk,
                 "i": len(e["corre"]), "viva": True, "x": f.x - f.face * 70, "cor": f.cor}
            e["corre"].append(c)
            s.fx.append(c)
        for c in e["corre"]:
            if not c["viva"]:
                continue
            c["x"] = c["x0"] + c["face"] * BANDO_VEL * (s.t - c["t"])
            if (c["x"] - e["x0"]) * c["face"] > BANDO_FAIXA + 140:
                c["viva"] = False
                c["fim"] = s.t
                continue
            lado = (c["x"] - e["x0"]) * c["face"]
            if lado > 20:
                x, k = c["x"], c["k"]
                e["hbs"].append(((x - 22 * k, -70 * k, x + 24 * k, 2), "ari_" + c["g"], "r%d" % c["i"]))

    # ----- empurrão (a caixa de cada par é a soma das larguras dos desenhos)
    def empurra(s):
        for i, a in enumerate(s.L):
            for b in s.L[i + 1:]:
                if not (a.no_chao() and b.no_chao()) or a.esq_t > 0 or b.esq_t > 0 or a.congela or b.congela:
                    continue
                if any(f.esp and f.esp.get("atravessa") for f in (a, b)):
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

    # ----- colisões: as do animatic (capivara) + as caixas da ariranha (cada grupo acerta uma vez)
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
                    continue
                p = hit[0]
                acertos.append((a, b, s.golpe_efetivo(a, golpe[a.nome]), s._ponto(p, corpo)))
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
                        break
                    acertos.append((a, b, dict(KA.GOLPE[gk], _grupo=grupo), s._ponto(r, corpo)))
                    break
        for a, b, g, ponto in acertos:
            s.acerta(a, b, g, ponto)

    @staticmethod
    def _ponto(p, corpo):
        return ((max(p[0], corpo[0]) + min(p[2], corpo[2])) / 2, (max(p[1], corpo[1]) + min(p[3], corpo[3])) / 2)

    def acerta(s, a, b, g, ponto, mult=1.0):
        bando = g["nome"] in ("Bando", "Mãe")
        if b.esp and b.esp.get("armadura"):                 # O Bando (preparo): leva o dano e NÃO para
            dano = g["dano"] * mult
            b.pct += dano
            a.acertou = True
            a.congela = max(a.congela, g["congela"])
            b.congela = max(b.congela, 2)
            s.fx.append({"tipo": "estrela", "t": s.t, "x": ponto[0], "y": ponto[1], "s": 1.0, "vida": 4,
                         "golpe": g["nome"], "cor": a.cor, "dir": a.face})
            s.textos.append({"t": s.t, "x": b.x - 46 * b.face, "y": b.y - 70, "txt": f"+{dano:.0f}%", "cor": "#b3261e"})
            s.textos.append({"t": s.t + 2, "x": b.x - 70 * b.face, "y": b.y - 96, "txt": "NÃO PARA!", "cor": "#c98a00"})
            s.log.append(f"t{s.t:4d} {a.nome} acerta {g['nome']} em {b.nome} ({b.pct:.0f}%) — o Bando aguenta e não para")
            a.barra = min(100.0, a.barra + (20 if g["botao"] == "pesado" else 10))
            return
        if b.esp:
            s.texto(b, "INTERROMPIDO!", "#c98a00")
            s.log.append(f"t{s.t:4d} {b.nome}: golpe INTERROMPIDO")
            if ari(b):
                s.fim_ari(b)
            else:
                s.fim_esp(b)
        if ari(b):
            g = dict(g, forca=g["forca"] * VOA_MAIS, forca_por=g["forca_por"] * VOA_MAIS)
        cong_a = a.congela
        n_fx = len(s.fx)
        face_a = a.face
        if g.get("dois_lados") and b.x != a.x:      # pega dos dois lados: lança para longe dela
            a.face = 1 if b.x > a.x else -1
        lado = a.face
        AN.Cena.acerta(s, a, b, g, ponto, mult)
        a.face = face_a
        if bando:
            a.congela = cong_a                       # quem bate é a família: ela não congela
        if a.esp and a.esp.get("nome") == "ari":
            a.esp["acertou"] = True
            if g["nome"] == "Zague":
                a.esp["zag"] = True
            if a.esp.get("golpe") == "cambalhota" and g.get("_grupo") == "0":
                a.esp.setdefault("arrasta", {})[b.nome] = (max(56.0, (b.x - a.x) * a.face), -12.0)
        for e in s.fx[n_fx:]:
            if e["tipo"] == "estrela":
                e["golpe"], e["cor"], e["dir"] = g["nome"], a.cor, lado
                if g["nome"] in GRANDES:
                    e["s"] = 1.8
        if not bando:
            a.barra = min(100.0, a.barra + (20 if g["botao"] == "pesado" else 10))
        b.barra = min(100.0, b.barra + 5)

    # ----- pose fora de golpe
    def pose_livre(s, f):
        if not ari(f):
            return super().pose_livre(f)
        if f.travado:
            return dict(TRAVADO)
        if f.silhueta():
            if f.no_chao() and f.estado == "preso":
                q = dict(APANHA)
                q["dx"] = q.get("dx", 0) + (1.2 if s.t % 2 else -1.2)
                return q
            f.giro = (f.giro + (24 if math.hypot(f.vx, f.vy) > 700 else 8)) % 360
            return dict(RODA, spin=-f.giro * (1 if f.vx * f.face < 0 else -1))
        if f.lancado and not f.no_chao() and math.hypot(f.vx, f.vy) > 300:
            f.giro = (f.giro + 14) % 360
            return dict(RODA, spin=-f.giro * (1 if f.vx * f.face < 0 else -1))
        if f.esq_t > 0:
            if not f.no_chao():
                return dict(DESLIZA_AR)
            return dict(APANHA, face="esquiva", lean=-24) if f.esq_dir * f.face < 0 else dict(DESLIZA)
        if f.pouso:
            return dict(POUSO)
        if not f.no_chao():
            p = pose_ar(f.vy)
            u = s.t - f._salto
            if 0 <= u < 14:                          # 2º e 3º pulo: cambalhota para a frente
                p["spin"], p["spin_c"] = 360.0 * AM.ease(u / 14, "out"), SPC
            return p
        if abs(f.vx) > 60:
            f.dist += abs(f.vx) * DT
            return dict(CORRE[int(f.dist / 8) % len(CORRE)])
        return dict(GUARDA)


# poses do kit
BERRO = [K(0, Q(lean=-6, sq=1.05, f=(130, 12, 160), b=(140, 11, 170), face="forca", head=-6, curva=-4)),
         K(5, Q(lean=-16, sq=1.13, f=(150, 12, 170), b=(160, 10, 180), face="forca", head=-12, ear=-18, curva=-10,
                rabo=((-18, -14), (-26, -24)))),
         K(6, Q(lean=4, sq=0.94, dy=2, f=(40, 15, 60), b=(140, 13, 160), face="grito", head=-10, ear=-30,
                feet=[(-12, 0, 0), (12, 0, 0)], rabo=((-22, -2), (-34, 4))), "in"),
         K(9, Q(lean=6, sq=0.93, dy=2, f=(36, 15, 55), b=(138, 13, 158), face="grito", head=-12, ear=-34,
                feet=[(-12, 0, 0), (12, 0, 0)], rabo=((-22, -2), (-34, 4)))),
         K(13, Q(lean=2, face="satisfeito", f=(-10, 14, -20), b=TUCK, feet=[(-11, 0, 0), (11, 0, 0)])),
         K(21, GUARDA, "out")]
ZIG_PREP = [K(0, Q(lean=20, sq=0.92, dy=3, head=-12, f=(30, 15, 20), b=(40, 14, 10), tool2_front=True, face="brilho",
                   feet=[(-12, 0, 0), (11, 0, 0)])),
            K(3, Q(lean=34, sq=0.86, dy=6, head=-24, feet=[(-14, 0, 0), (12, 0, 0)], f=(10, 14, 0), b=(20, 13, -10),
                   tool2_front=True, face="brilho", ear=10))]
ZIG_DASH = Q("esquiva", air=-8, lean=62, dy=6, head=-44, f=(-4, 17, 0), b=(6, 17, 10), tool2_front=True,
             feet=[(-16, -12, 150), (-10, -10, 160)], face="grito", ear=30, rabo=((-34, -16), (-50, -14)))
ZIG_VIRA = Q(lean=-14, sq=0.82, dy=7, head=-6, f=(-60, 15, -80), b=(160, 12, 190), face="esforco", ear=-20,
             feet=[(-16, 0, -10), (14, 0, 10)], rabo=((-16, -2), (-24, 8)))
ZIG_FIM = [K(0, Q("esquiva", lean=50, dy=8, head=-32, f=(20, 15, 10), b=(40, 14, 20), tool2_front=True,
                  feet=[(-14, -4, 120), (6, 0, 20)], face="satisfeito", ear=16)),
           K(9, GUARDA, "out")]
CAMB_PREP = [K(0, Q("pouso", sq=0.86, dy=4, f=(30, 14, 20), b=(40, 13, 30), tool2_front=True, face="forca")),
             K(2, Q("pouso", f=(30, 14, 20), b=(40, 13, 30), tool2_front=True, face="forca"))]
CAMB_GIRO_P = Q("pulo", lean=0, sq=0.94, f=(-20, 17, -20), b=(160, 16, 170), spin_c=SPC, face="grito", ear=30,
                feet=[(-6, -10, 60), (6, -12, 80)])
BANDO_PREP = [K(0, Q(lean=-6, sq=1.04, f=(-60, 15, -70), b=(150, 11, 170), face="forca", head=-6)),
              K(6, Q(lean=-14, sq=1.1, f=(-100, 17, -95), b=(150, 10, 170), face="grito", head=-14, ear=-24, curva=-8)),
              K(14, Q(lean=-12, sq=1.08, f=(-95, 17, -92), b=(150, 10, 170), face="grito", head=-12, ear=-20, curva=-7)),
              K(19, Q(lean=4, sq=0.96, f=(-20, 17, -20), b=(150, 10, 170), face="grito", head=-4, ear=-10))]
BANDO_TORCE = [K(0, Q(face="satisfeito", lean=4, f=(-90, 16, -90), b=TUCK)),
               K(12, Q(face="satisfeito", lean=6, sq=0.97, f=(-80, 16, -70), b=TUCK)),
               K(24, Q(face="satisfeito", lean=4, f=(-90, 16, -90), b=TUCK))]
BANDO_FIM = [K(0, Q(face="vitoria", lean=-4, sq=1.05, f=(-95, 17, -95), b=TUCK)),
             K(16, Q(face="vitoria", lean=-6, sq=1.06, f=(-100, 17, -100), b=(-120, 15, -130))),
             K(30, GUARDA, "out")]


# ---------------------------------------------------------------- desenho: ela (vestida) e a família
_CORES_ARI = set()


def corpo_ari(pose, col, px, py, k, face, extra=""):
    if col in _CORES_ARI:
        with AR.vestida():
            return KA.corpo_kit(pose, col, px, py, k, face, extra)
    return KA.corpo_kit(pose, col, px, py, k, face, extra)


P.corpo = corpo_ari


def atua(cena):
    """Camada de atuação (pés plantados, molas, respiração) com o esqueleto de cada bicho."""
    todos = cena.L
    try:
        for grupo, vestir in (([f for f in todos if not ari(f)], False), ([f for f in todos if ari(f) and not f.esp], True)):
            cena.L = grupo
            if not grupo:
                continue
            if vestir:
                perna = AT.PERNA
                AT.PERNA = PERNA_ARI
                with AR.vestida():
                    AT.atua(cena)
                AT.PERNA = perna
            else:
                AT.atua(cena)
    finally:
        cena.L = todos
    for f in todos:
        if ari(f) and f.esp:
            f.pose_vis = dict(f.pose)
            if hasattr(f, "_at"):
                f._at["pes"] = None
                f._at["vis"] = None


def familia_svg(cena, c, sh):
    idade = cena.t - c["t"]
    p = dict(CORRE[int(idade * BANDO_VEL / 8) % len(CORRE)])
    p["face"] = "grito" if c["g"] == "mae" else "satisfeito"
    with AR.vestida():
        corpo = C.draw(p, c["cor"])
    k = c["k"]
    op = 1.0 if c["viva"] else max(0.0, 1 - (cena.t - c.get("fim", cena.t)) / 6)
    if op <= 0:
        return ""
    return KA.grupo(cena, c["x"], 0, sh, f'<g transform="scale({k})" filter="url(#adesivo)">{corpo}</g>', c["face"], op)


def onda_berro(cena, e, sh):
    idade = cena.t - e["t"]
    if not 0 <= idade < 16:
        return ""
    out = ""
    lados = (e["face"],) if e.get("lado") else (1, -1)
    for s_ in lados:
        for i in range(3):
            r = 16 + idade * 6.5 + i * 13
            op = max(0.0, 0.95 - idade / 16 - i * 0.18)
            a0, a1 = -50, 50
            p0 = (s_ * r * math.cos(math.radians(a0)), r * math.sin(math.radians(a0)))
            p1 = (s_ * r * math.cos(math.radians(a1)), r * math.sin(math.radians(a1)))
            out += (f'<path d="M{p0[0]:.1f},{p0[1]:.1f} A{r:.1f},{r:.1f} 0 0 {1 if s_ > 0 else 0} {p1[0]:.1f},{p1[1]:.1f}" '
                    f'stroke="#ffffff" stroke-width="{4.2 - i:.1f}" fill="none" stroke-linecap="round" opacity="{op:.2f}"/>'
                    f'<path d="M{p0[0]:.1f},{p0[1]:.1f} A{r:.1f},{r:.1f} 0 0 {1 if s_ > 0 else 0} {p1[0]:.1f},{p1[1]:.1f}" '
                    f'stroke="{INK}" stroke-width="0.8" fill="none" opacity="{op * 0.35:.2f}" transform="translate(1.2,1.4)"/>')
    return KA.grupo(cena, e["x"], e["y"], sh, out)


def faixa_svg(cena, e, sh):
    idade = cena.t - e["t"]
    fim = e.get("fim")
    if fim is not None and cena.t - fim > 8:
        return ""
    pisca = 1.0 if (fim is None and (idade // 4) % 2 == 0) else 0.55
    if fim is not None:
        pisca *= max(0.0, 1 - (cena.t - fim) / 8)
    x0, x1 = sorted((e["x0"], e["x1"]))
    return KA.grupo(cena, 0, 0, sh, GA.faixa_aviso(x0, x1, y=1, op=round(pisca, 2)))


def fx_ari(cena, sh, frente):
    b = []
    for e in cena.fx:
        if e["t"] > cena.t:
            continue
        tp = e["tipo"]
        if not frente and tp == "faixa":
            b.append(faixa_svg(cena, e, sh))
        elif frente and tp == "bando":
            b.append(familia_svg(cena, e, sh))
        elif frente and tp == "berro":
            b.append(onda_berro(cena, e, sh))
    return "".join(b)


def junta_tracos(cena, rastros):
    """O caminho da cabeça de cada chave nos ticks ativos vira um traço (como o da marreta)."""
    for f in cena.L:
        if not ari(f):
            continue
        e = f.esp
        if not e or e["nome"] != "ari" or e["golpe"] not in MOV or e["fase"] != "ativo" or "caixa" in MOV[e["golpe"]]:
            f._p_ant = dict(f.pose)
            continue
        g = MOV[e["golpe"]]
        ant = getattr(f, "_p_ant", None) or f.pose
        for ch in g["acerta"]:
            chave = (f.nome, e["uid"], ch)
            tr = rastros.setdefault(chave, {"pts": [], "cor": f.cor, "fim": cena.t, "ult": -1})
            tr["fim"] = cena.t
            if tr["ult"] == e["t"]:
                continue
            tr["ult"] = e["t"]
            for i in range(1 if tr["pts"] else 0, 7):
                c = cabeca(CO.lerp(ant, f.pose, i / 6), ch)
                tr["pts"].append((f.x + f.face * c[0], f.y + min(c[1], -3)))
        f._p_ant = dict(f.pose)


def hud_ari(cena):
    b = []
    x = 40
    for f in cena.L:
        y = H - 106
        if ari(f):
            cheia = f.barra >= 100
            b.append(f'<rect x="{x}" y="{y}" width="250" height="20" rx="10" fill="#fffaf0"/>'
                     f'<rect x="{x + 3}" y="{y + 3}" width="244" height="14" rx="7" fill="#2a1a2e" opacity="0.6"/>')
            if f.barra > 0:
                b.append(f'<rect x="{x + 3}" y="{y + 3}" width="{244 * f.barra / 100:.1f}" height="14" rx="7" '
                         f'fill="{OURO if cheia else f.cor}"/>')
            rot = "SUPER: BANDO!" if cheia else "super"
            b.append(f'<text x="{x + 4}" y="{y - 8}" font-family="Fredoka" font-size="{20 if cheia else 17}" '
                     f'fill="{"#c98a00" if cheia else "#2a1a2e"}" stroke="#fffaf0" stroke-width="5" paint-order="stroke">{rot}</text>')
            for i, (nome, sim) in enumerate((("berro", "▼"), ("zigue", "►"), ("cambalhota", "▲"))):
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
    mundo = (P.fundo(cena, sh) + fx_ari(cena, sh, False) + P.tracos(cena, sh, rastros) + P.lutadores(cena, sh)
             + fx_ari(cena, sh, True) + P.acertos(cena, sh, golpe_em))
    return doc(W, H, f'<g filter="url(#rough)">{mundo}</g>{P.textos(cena, sh)}{hud_ari(cena)}{P.hud(cena, lento)}',
               P.defs())


def cartao_svg(cena, n, de):
    return doc(W, H, f'<rect width="{W}" height="{H}" fill="#a9e4ec"/>'
               f'<text x="120" y="360" font-family="Fredoka" font-size="40" fill="#2a4a58">ARIRANHA · {n} de {de}</text>'
               f'<text x="120" y="460" font-family="Fredoka" font-size="88" fill="#2a1a2e">{cena.titulo}</text>'
               f'<text x="124" y="540" font-family="Fredoka" font-size="36" fill="#2a4a58">{cena.sub}</text>'
               f'<text x="124" y="630" font-family="Fredoka" font-size="30" fill="#2a4a58" opacity="0.8">'
               f'1 desenho por tick · tempos reais (60 por segundo) · depois em câmera lenta ¼</text>', P.defs())


# ---------------------------------------------------------------- cenas
def L_(nome, cor, x, face, pct=30, bicho="capivara"):
    f = AN.Lutador(nome, cor, x, face, pct)
    f.bicho = bicho
    if bicho == "ariranha":
        f.pose = dict(GUARDA)
        f.pulos_ar = PULOS_AR
    return f


def cenas():
    A_ = lambda x=-44, pct=30: L_("Azul", "azul", x, 1, pct, "ariranha")  # noqa: E731
    R_ = lambda x=44, pct=30, face=-1: L_("Rosa", "rosa", x, face, pct)  # noqa: E731
    out = []
    out.append(CenaAri("SEQUÊNCIA", "leve, leve, leve: Beliscão → Beliscão → Catraca (garantido, 8%)",
                       [A_(-90), R_()], ENTRA + [(12, "Azul", "leve"), (14, "Azul", "leve"), (19, "Azul", "leve")], 64,
                       lento=(4, 44)))
    out.append(CenaAri("ARREMATE", "leve, leve, pesado: o 2º Beliscão emenda a Chave dupla (garantido, 14%)",
                       [A_(-90), R_()], ENTRA + [(12, "Azul", "leve"), (14, "Azul", "leve"), (19, "Azul", "pesado")], 72,
                       lento=(4, 50)))
    out.append(CenaAri("RABADA → ALAVANCA → NO AR", "▼ leve · ▲ leve · pula · Moinho · pula · Prego: persegue com 2 pulos no ar",
                       [A_(-90), R_(pct=70)], ENTRA + [(t + 2, *r) for t, *r in ROTA3], 112, lento=(8, 98)))
    out.append(CenaAri("TORPEDO → TESOURADA", "leve correndo: mergulha de longe · pula atrás e fecha com o pesado no ar",
                       [A_(-330), R_(120)], ROTA4, 125, lento=(26, 100)))
    out.append(CenaAri("▼ BERRO", "especial + baixo: a onda empurra quem está perto, dos dois lados",
                       [A_(0), R_(190), L_("Verde", "verde", -190, 1, 30)],
                       [(4, "Rosa", "anda", -1), (4, "Verde", "anda", 1), (12, "Rosa", "anda", 0), (12, "Verde", "anda", 0),
                        (18, "Azul", "especial", "baixo")], 66, lento=(14, 46)))
    out.append(CenaAri("► ZIGUE-ZAGUE", "especial + lado: atravessa, vira e volta; a ida prende, a volta lança",
                       [A_(-60), R_(40)], [(10, "Azul", "especial", "frente")], 74, lento=(8, 52)))
    out.append(CenaAri("▲ CAMBALHOTA DUPLA", "especial + cima: 2 cambalhotas sobem ~3 blocos; a 1ª prende, a 2ª lança",
                       [A_(-40), R_(46)], [(10, "Azul", "especial", "cima")], 80, lento=(8, 46)))
    out.append(CenaAri("★ O BANDO", "SUPER (barrinha cheia · leve + pesado): a família atravessa a faixa correndo",
                       [A_(-200), R_(60)],
                       [(10, "Azul", "super"), (12, "Rosa", "anda", -1), (19, "Rosa", "anda", 0), (20, "Rosa", "leve")],
                       118, lento=(8, 80), barra={"Azul": 100}))
    return out


ENTRA = [(2, "Azul", "anda", 1), (6, "Azul", "anda", 0)]            # ela entra correndo e para colada no rival
ROTA3 = [(10, "Azul", "leve", "baixo"), (12, "Azul", "leve", "cima"), (26, "Azul", "pulo", 6), (26, "Azul", "anda", 1),
         (29, "Azul", "anda", 0), (40, "Azul", "pulo", 4), (50, "Azul", "leve"), (58, "Azul", "pulo", 1),
         (58, "Azul", "anda", 1), (64, "Azul", "leve", "baixo"), (64, "Azul", "anda", 0)]
ROTA4 = [(4, "Azul", "anda", 1), (30, "Azul", "leve"), (54, "Azul", "anda", 1), (72, "Azul", "pulo", 1),
         (74, "Azul", "pesado")]


# ---------------------------------------------------------------- simulação → quadros → vídeo
TMP = "/tmp/claude-0/ari_quadros_%d"


def simula(n, sel=None, so_log=False):
    cena = cenas()[n - 1]
    _CORES_ARI.clear()
    _CORES_ARI.update(f.cor for f in cena.L if ari(f))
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
    lst = "/tmp/claude-0/ari_lista_" + "_".join(map(str, ns))
    shutil.rmtree(lst, ignore_errors=True)
    os.makedirs(lst)
    for j, p in enumerate(seq):
        os.link(p, os.path.join(lst, f"{j:06d}.png"))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "60", "-i", os.path.join(lst, "%06d.png"),
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", saida], check=True)
    print(saida, f"{len(seq) / 60:.1f} s")


# ---------------------------------------------------------------- garantias: se o 1º acerta, a rota fecha
class CenaFila(CenaAri):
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
    ("Beliscão → Beliscão → Catraca", [("leve",), ("leve",), ("leve",)], ["Beliscão", "Beliscão", "Catraca"], 0.0),
    ("Beliscão → Beliscão → Arremate", [("leve",), ("leve",), ("pesado",)], ["Beliscão", "Beliscão", "Arremate"], 0.0),
    ("Rabada → Alavanca", [("leve", "baixo"), ("leve", "cima")], ["Rabada", "Alavanca"], 0.0),
    ("Moinho → Prego (rival no chão)", [("leve",), ("leve", "baixo")], ["Moinho", "Prego"], (-70.0, 0.0)),
    ("Moinho → Prego (rival no ar)", [("leve",), ("leve", "baixo")], ["Moinho", "Prego"], (-150.0, -150.0)),
]


def garantias():
    falhas = 0
    for nome, fila, espera, y0 in ROTAS:
        ruins, testados = [], 0
        for pct in range(0, 151, 10):
            d0 = 40 if y0 else int(par(L_("a", "azul", 0, 1, 0, "ariranha"), L_("b", "rosa", 0, 1)))   # no ar não há empurrão
            for d in range(d0, 141, 2):
                a = L_("Azul", "azul", 0, 1, 0, "ariranha")
                r = L_("Rosa", "rosa", d, -1, pct)
                if y0:
                    a.y, r.y = y0                        # ela no alto (topo de um pulo); o rival no chão ou no ar
                cena = CenaFila("t", "", [a, r], [], 90, fila=fila)
                cena.roda()
                ev = []                                  # ("+", golpe começou) / ("x", golpe acertou), só da Azul
                for ln in cena.log:
                    if ln[6:].startswith("Azul: ") and "errou" not in ln:
                        ev.append(("+", ln.split("Azul: ")[1]))
                    elif "Azul acerta " in ln:
                        ev.append(("x", ln.split(" acerta ")[1].split(" em ")[0]))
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
    return falhas


if __name__ == "__main__":
    args = sys.argv[1:]
    if args and args[0] == "log":
        for i in range(1, len(cenas()) + 1):
            c, _ = simula(i, so_log=True)
            print(f"== {i} {c.titulo}")
            for ln in c.log:
                print("  ", ln)
    elif args and args[0] == "garantias":
        sys.exit(1 if garantias() else 0)
    elif len(args) == 2:
        n, sel = int(args[0]), {int(x) for x in args[1].split(",")}
        shutil.rmtree(TMP % n, ignore_errors=True)
        _, q = simula(n, sel)
        d = os.path.join(C.OUT, "ariranha_demo")
        os.makedirs(d, exist_ok=True)
        for nome, p in q.items():
            shutil.copy(p, os.path.join(d, f"{n}_{nome}.png"))
        print(d, sorted(q))
    elif len(args) == 1:
        n = int(args[0])
        shutil.rmtree(TMP % n, ignore_errors=True)
        video([n], os.path.join(C.OUT, f"ariranha_cena{n}.mp4"))
    else:
        ns = list(range(1, len(cenas()) + 1))
        for n in ns:
            shutil.rmtree(TMP % n, ignore_errors=True)
        video(ns, os.path.join(C.OUT, "ariranha_demo.mp4"))
