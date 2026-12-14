"""Vídeo demonstrativo do TATU-BOLA tuneleiro (2026-12-14): os 8 golpes da matriz, o Arrombo, a esquiva em bola e o kit
(▼ Bola de canhão, ► Boliche, ▲ Britadeira-foguete, ★ Terremoto), desenhados tick a tick, contra a capivara, com a MESMA
simulação do animatic, do kit e da ariranha (física, acerto, congelada, preso/lançado, proteções).

Definição: docs/revisoes/golpes_tatu.md (aprovada). Os números moram aqui (MOV, KIT) até as fichas; nada disto está no
jogo nem em data/golpes.json. Não mexe em animatic.py, piloto.py, kit_anim.py nem ariranha_anim.py: estende a CenaKit.

Uso: python3 art/src/personagens/tatu_anim.py             → art/out/personagens/tatu_demo.mp4 (as cenas todas)
     python3 art/src/personagens/tatu_anim.py 3           → só a cena 3 (art/out/personagens/tatu_cena3.mp4)
     python3 art/src/personagens/tatu_anim.py 3 10,20,30  → cena 3, só esses ticks em PNG (art/out/personagens/tatu_demo/)
     python3 art/src/personagens/tatu_anim.py log         → só simula e imprime os eventos
     python3 art/src/personagens/tatu_anim.py garantias   → confere as rotas garantidas (distâncias × %)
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
import anima as AM  # noqa: E402
import kit_anim as KA  # noqa: E402
import tatu as T  # noqa: E402
import golpes_tatu as GT  # noqa: E402
from svg import doc, queue, render_all  # noqa: E402

W, H = P.W, P.H
DT = AN.DT
OURO = KA.OURO
INK = C.INK

# ---------------------------------------------------------------- quem ele é (golpes_tatu.md §1)
RUN_TATU = 480.0                 # 7,5 blocos/s (capivara 9 = 576)
RUN_CAPI = AN.RUN
JUMP_TATU = AN.JUMP * 0.92       # pulo mais baixo (~85% da altura)
JUMP_CAPI = AN.JUMP
VOA_MENOS = 0.8                  # pesado: quando apanha, voa 20% menos
PULOS_AR = 1
LARG = {"capivara": 44.0, "tatu": 48.0}   # da linha do meio até o focinho (caixa de empurrão = soma dos dois)
PERNA_TATU = sum(T.RIG["leg"][:2]) - 0.4
SPC = (0, -42)                   # centro do giro do corpo dele
PONTA = 41.6                     # da pegada (barra em T) à ponta da ponteira
MOTOR = 15.0                     # da pegada ao meio do motor
RECARGA = {"bola": 240, "boliche": 180, "foguete": 180, "pesado": 66}


def tat(f):
    return getattr(f, "bicho", "capivara") == "tatu"


def par(a, b):
    return LARG[getattr(a, "bicho", "capivara")] + LARG[getattr(b, "bicho", "capivara")]


# ---------------------------------------------------------------- poses (tool = pegada da britadeira: x, y, ângulo)
def Q(base="parado", **kw):
    p = dict(T.POSES[base])
    p.pop("fx", None)
    p.pop("fx_b", None)
    if "air" not in kw:
        p.pop("air", None)
    p.update(kw)
    return p


def K(t, p, cv="io"):
    return (t, p, cv)


def BOLA(giro=0.0, **kw):
    return dict({"bola": True, "giro": giro}, **kw)


RABO_G = ((-24, -8), (-31, -4))
GUARDA = Q(lean=6, tool=(23, -40, 76), feet=[(-10, 0, 5), (11, 0, 0)], face="esforco", rabo=RABO_G, ear=4)
APANHA = Q(lean=-18, head=-12, sq=0.9, tool=(6, -54, -120), feet=[(-11, 0, -10), (10, -2, 15)], face="apanha",
           rabo=((-22, 2), (-30, 8)), ear=20)
RODA = Q("queda", lean=-10, tool=(8, -54, -150), feet=[(-12, -6, -30), (10, -10, 30)], face="apanha", spin_c=SPC)
TRAVADO = Q(lean=-14, head=-10, tool=(4, -56, -100), face="susto", feet=[(-12, 0, -5), (10, 0, 5)])
POUSO = Q("pouso")
SOBE = Q("pulo", lean=4, face="esforco", ear=-14)
TOPO = Q("pulo", lean=0, sq=1.02, tool=(22, -48, 80), face="normal", feet=[(-8, -6, 30), (6, -4, 20)], ear=0)
CAI = Q("queda", lean=-6, ear=30)


def pose_ar(vy):
    if vy < -300:
        return CO.lerp(SOBE, TOPO, max(0.0, min(1.0, (vy + 900) / 600)) * 0.5)
    if vy < 250:
        return CO.lerp(SOBE, TOPO, (vy + 300) / 550) if vy < 0 else CO.lerp(TOPO, CAI, vy / 250 * 0.5)
    return CO.lerp(TOPO, CAI, min(1.0, 0.5 + vy / 1200))


def _ciclo_corrida():
    """Corrida dele: passos curtos e pesados, a britadeira balança na frente do peito."""
    near = [
        (dict(Q("corre_contato")), 3),
        (dict(Q("corre_contato", dy=3, sq=0.93, tool=(18, -37, 40), feet=[(-10, -6, 45), (8, 0, 0)])), 2),
        (dict(Q("corre_passagem")), 3),
        (dict(Q("corre_passagem", dy=-4, sq=1.04, tool=(20, -45, 36), feet=[(9, -5, -5), (-8, -3, 35)])), 2),
    ]
    keys = []
    for lado in (0, 1):
        for k, n in near:
            kk = dict(k, face="esforco")
            if lado:
                kk["feet"] = [k["feet"][1], k["feet"][0]]
            keys.append((kk, n, "io"))
    return AM.secondary(AM.build(keys, loop=True), loop=True)


CORRE = _ciclo_corrida()


# ---------------------------------------------------------------- a matriz (golpes_tatu.md §2)
def _estocada():
    return [K(0, Q(lean=-2, tool=(16, -42, 10), face="forca", feet=[(-11, 0, 5), (11, 0, 0)], ear=-4)),
            K(6, Q(lean=-9, sq=1.04, dy=-1, tool=(9, -44, 4), face="forca", head=-4, feet=[(-12, 0, 5), (11, 0, 0)],
                   ear=-10, rabo=((-22, -12), (-28, -18)))),
            K(7, Q(dx=4, lean=15, tool=(25, -44, 0), face="grito", head=4, feet=[(-13, 0, 10), (14, 0, 0)], ear=12),
              "in"),
            K(9, Q(dx=5, lean=18, sq=0.96, dy=1, tool=(28, -44, 0), face="grito", head=6, feet=[(-13, 0, 10), (15, 0, 0)],
                   ear=16, rabo=((-25, -6), (-32, -2)))),
            K(11, Q(dx=5, lean=17, tool=(27, -44, 2), face="satisfeito", head=4, feet=[(-13, 0, 10), (15, 0, 0)], ear=12)),
            K(21, GUARDA, "out")]


def _tranco():
    return [K(0, Q(dx=4, lean=10, tool=(18, -46, -20), face="forca", feet=[(-12, 0, 5), (13, 0, 0)])),
            K(5, Q(lean=-10, sq=1.05, dy=-1, tool=(6, -54, -72), face="forca", head=-6, ear=-12,
                   feet=[(-12, 0, 5), (12, 0, 0)], rabo=((-22, -12), (-28, -20)))),
            K(6, Q(dx=6, lean=16, tool=(27, -46, 8), face="grito", head=4, ear=10, feet=[(-13, 0, 5), (15, 0, 0)]), "in"),
            K(7, Q(dx=7, lean=22, sq=0.94, dy=2, tool=(30, -42, 28), face="grito", head=8, ear=18,
                   feet=[(-14, 0, 5), (16, 0, 0)], rabo=((-26, -4), (-33, 0))), "lin"),
            K(9, Q(dx=7, lean=24, sq=0.92, dy=3, tool=(29, -39, 42), face="grito", head=8, ear=20,
                   feet=[(-14, 0, 5), (16, 0, 0)])),
            K(12, Q(dx=6, lean=20, sq=0.95, dy=2, tool=(26, -39, 50), face="satisfeito", feet=[(-14, 0, 5), (16, 0, 0)])),
            K(23, GUARDA, "out")]


def _fura_teto():
    return [K(0, Q(lean=8, sq=0.92, dy=3, tool=(18, -36, 40), face="forca", feet=[(-11, 0, 0), (12, 0, 0)])),
            K(5, Q(lean=12, sq=0.84, dy=6, head=-6, tool=(16, -32, 50), face="forca", ear=-12,
                   feet=[(-12, 0, 0), (12, 0, 0)], rabo=((-24, -2), (-31, 2)))),
            K(6, Q(dx=4, lean=6, sq=1.06, tool=(26, -52, -36), face="grito", head=-12, ear=-6,
                   feet=[(-9, 0, 5), (10, 0, 0)]), "in"),
            K(7, Q(dx=4, lean=0, sq=1.14, dy=-1, tool=(27, -56, -46), face="grito", head=-18, ear=-20,
                   feet=[(-6, 0, 20), (7, 0, 10)], rabo=((-20, 4), (-26, 14)))),
            K(9, Q(dx=4, lean=-4, sq=1.15, dy=-1, tool=(24, -59, -58), face="grito", head=-20, ear=-24,
                   feet=[(-6, 0, 20), (7, 0, 10)])),
            K(11, Q(dx=3, lean=-2, sq=1.08, tool=(22, -58, -62), face="satisfeito", head=-12, ear=-14,
                    feet=[(-7, 0, 15), (8, 0, 8)])),
            K(21, GUARDA, "out")]


def _tremor():
    return [K(0, Q(lean=-4, tool=(18, -48, 40), face="forca", feet=[(-11, 0, 0), (12, 0, 0)])),
            K(5, Q(lean=-10, sq=1.06, dy=-1, tool=(14, -56, 18), face="forca", head=-6, ear=-12,
                   feet=[(-12, 0, 0), (12, 0, 0)], rabo=((-22, -12), (-28, -18)))),
            K(6, Q(dx=3, lean=16, sq=0.9, dy=3, tool=(25, -37, 80), face="grito", head=-8, ear=18,
                   feet=[(-13, 0, 0), (13, 0, 0)]), "in"),
            K(8, Q(dx=3, lean=18, sq=0.88, dy=4, tool=(25, -36, 82), face="grito", head=-8, ear=22,
                   feet=[(-13, 0, 0), (13, 0, 0)], rabo=((-24, -2), (-31, 2)))),
            K(10, Q(dx=3, lean=14, sq=0.92, dy=3, tool=(25, -37, 82), face="satisfeito", feet=[(-13, 0, 0), (13, 0, 0)])),
            K(20, GUARDA, "out")]


def _trombada():
    casco = dict(lean=42, dy=6, sq=0.9, head=-34, tool=(4, -38, 160), face="grito", ear=30,
                 feet=[(-16, -2, 40), (12, 0, 0)], rabo=((-24, -18), (-30, -16)))
    return [K(0, Q("corre_contato", face="esforco")),
            K(4, Q(lean=30, dy=4, sq=0.92, head=-24, tool=(10, -40, 140), face="forca", ear=20,
                   feet=[(-15, 0, 30), (12, 0, 0)])),
            K(5, Q(**casco), "in"),
            K(12, Q(**dict(casco, lean=40, head=-30))),
            K(16, Q(lean=24, dy=3, sq=0.95, head=-14, tool=(14, -40, 110), face="satisfeito", ear=14,
                    feet=[(-13, 0, 20), (13, 0, 0)])),
            K(27, GUARDA, "out")]


def _rodada():
    return [K(0, Q("pulo", lean=-2, tool=(14, -50, -70), face="esforco", ear=-8)),
            K(3, Q("pulo", lean=-8, sq=1.04, tool=(8, -54, -112), face="forca", ear=-12, head=-6)),
            K(4, Q("pulo", lean=6, tool=(20, -50, -40), face="grito", ear=10), "in"),
            K(6, Q("pulo", lean=14, tool=(25, -44, 20), face="grito", ear=20, feet=[(-9, -4, 30), (7, -2, 20)])),
            K(7, Q("pulo", lean=12, tool=(22, -38, 80), face="grito", ear=24, feet=[(-9, -4, 30), (7, -2, 20)]), "lin"),
            K(9, Q("pulo", lean=6, tool=(20, -40, 96), face="satisfeito", ear=6)),
            K(17, TOPO, "out")]


def _galochada():
    pe = [(-4, 6, 10), (7, 6, -5)]
    return [K(0, Q("pulo", lean=-4, sq=1.04, tool=(14, -56, -60), face="forca", ear=-12,
                   feet=[(-7, -8, 40), (6, -6, 30)])),
            K(4, Q("pulo", lean=-8, sq=1.08, tool=(10, -58, -70), face="forca", ear=-16, head=-6,
                   feet=[(-7, -10, 50), (6, -8, 40)])),
            K(5, Q("queda", lean=4, sq=1.1, tool=(14, -58, -64), face="grito", ear=30, head=-8, feet=pe), "in"),
            K(9, Q("queda", lean=6, sq=1.12, tool=(14, -58, -64), face="grito", ear=34, head=-10, feet=pe)),
            K(20, CAI, "out")]


GALO_POUSO = [K(0, Q("pouso", face="satisfeito", sq=0.72, dy=8)),
              K(9, GUARDA, "out")]


def _britadeira(prep, batidas, erro=False):
    """Pesado: levanta a britadeira no ombro (prep), depois bate na frente uma vez a cada 3 ticks."""
    k = prep
    alto = Q("pesado_prep", face="forca", rabo=((-23, -5), (-31, 0)))
    keys = [K(0, Q(lean=-2, tool=(16, -46, 20), face="forca", feet=[(-12, 0, 5), (12, 0, 0)]))]
    if k > 14:
        keys += [K(k // 3, Q("pesado_prep", lean=-8, sq=1.02, face="forca", head=2)),
                 K(k - 1, Q("pesado_prep", lean=-14, sq=1.07, dy=-1, face="forca", head=6, ear=-16,
                            rabo=((-22, -10), (-28, -16))))]
    else:
        keys += [K(k - 1, dict(alto, lean=-13, sq=1.06))]
    bate = dict(dx=5, lean=20, sq=0.9, dy=3, head=-8, face="grito", feet=[(-13, 0, 10), (15, 0, 0)], ear=22,
                rabo=((-25, -6), (-32, -2)))
    sobe = dict(bate, lean=14, sq=0.95, dy=2)
    for i in range(batidas):
        u = k + 3 * i
        keys.append(K(u, Q(tool=(30, -44, 26), **bate), "in"))
        keys.append(K(u + 1, Q(tool=(31, -41, 33), **dict(bate, sq=0.87, dy=4))))
        if i < batidas - 1:
            keys.append(K(u + 2, Q(tool=(24, -48, 14), **sobe)))
    fim = k + 3 * (batidas - 1) + 1
    if not erro:
        keys += [K(fim + 4, Q(tool=(29, -41, 36), **dict(bate, face="satisfeito", lean=16))),
                 K(fim + 4 + 12, GUARDA, "out")]
    else:      # errou: a ponteira entra no chão e ele fica preso, sacudindo junto com o motor
        keys += [K(fim + 3, Q(tool=(26, -36, 70), **dict(bate, face="susto", lean=24, sq=0.84, dy=6, ear=28))),
                 K(fim + 3 + 18, Q(tool=(26, -36, 72), **dict(bate, face="tonto", lean=22, sq=0.86, dy=5))),
                 K(fim + 4 + 34, GUARDA, "out")]
    return keys


def _bate_estaca():
    return [K(0, Q("pulo", lean=-4, tool=(14, -52, -40), face="forca", ear=-10)),
            K(7, Q("pulo", lean=-2, sq=1.06, tool=(12, -27, 90), face="forca", ear=-16, head=4,
                   feet=[(-9, -10, 40), (8, -8, 30)])),
            K(8, Q("queda", lean=2, sq=1.08, tool=(12, -26, 90), face="grito", ear=30, head=6,
                   feet=[(-9, -10, 40), (8, -8, 30)]))]


BATE_POUSO = [K(0, Q(lean=10, sq=0.74, dy=8, tool=(12, -30, 90), face="grito", ear=30, feet=[(-14, 0, 0), (14, 0, 0)])),
              K(5, Q(lean=8, sq=0.8, dy=6, tool=(12, -31, 90), face="satisfeito", feet=[(-14, 0, 0), (14, 0, 0)])),
              K(18, GUARDA, "out")]
BATE_POUSO_ERRO = [K(0, BATE_POUSO[0][1]),
                   K(5, Q(lean=12, sq=0.8, dy=6, tool=(12, -30, 90), face="tonto", feet=[(-14, 0, 0), (14, 0, 0)])),
                   K(18, Q(lean=10, sq=0.82, dy=5, tool=(12, -31, 90), face="tonto", feet=[(-14, 0, 0), (14, 0, 0)])),
                   K(26, GUARDA, "out")]


def _g(nome, botao, prep, ativo, segura, volta, congela, atordoa, dano, ang, forca, por, reacao, **kw):
    return dict(nome=nome, botao=botao, prep=prep, ativo=ativo, segura=segura, volta=volta, congela=congela,
                atordoa=atordoa, dano=dano, angulo=ang, forca=forca, forca_por=por, reacao=reacao, **kw)


# acerta: ((distância na britadeira a partir da pegada, raio da caixa), ...). batidas: (tick do ativo, golpe)
MOV = {
    "estocada": _g("Estocada", "leve", 7, 3, 2, 10, 2, 20, 6, 10, 120, 0.25, "encolhe", chaves=_estocada(),
                   passo={6: 4, 7: 5, 8: 4}, acerta=((PONTA, 13), (30, 10)),
                   encadeia={"estocada": "tranco", "britadeira": "arrombo"}),
    "tranco": _g("Tranco", "leve", 6, 3, 3, 12, 3, None, 7, 35, 750, 8.0, "lancado", chaves=_tranco(),
                 passo={4: 4, 5: 6, 6: 6, 7: 4}, acerta=((MOTOR, 14), (28, 14), (PONTA, 14)), grande=True),
    "fura_teto": _g("Fura-teto", "leve", 6, 4, 2, 10, 3, None, 7, 85, 800, 7.0, "lancado", chaves=_fura_teto(),
                    passo={3: 4, 4: 6, 5: 6, 6: 6, 7: 4}, acerta=((PONTA, 16), (26, 14)), grande=True, pulo_cancela=True),
    "tremor": _g("Tremor", "leve", 6, 3, 2, 10, 3, 16, 5, 85, 450, 2.0, "levanta", chaves=_tremor(),
                 encadeia={"fura_teto": "fura_teto"}, caixa=[(-34, -18, 94, 2)]),
    "trombada": _g("Trombada", "leve", 5, 8, 0, 15, 3, None, 7, 20, 850, 9.0, "lancado", chaves=_trombada(),
                   caixa=[(-4, -64, 72, 2)], grande=True),
    "rodada": _g("Rodada", "leve", 4, 4, 2, 8, 2, 12, 6, 55, 300, 0.8, "encolhe", chaves=_rodada(), ar=True, paira=10,
                 encadeia={"galochada": "galochada"}, acerta=((PONTA, 14), (24, 12)), pulo_cancela=True),
    "galochada": _g("Galochada", "leve", 5, 5, 2, 9, 3, None, 7, -70, 650, 6.0, "cravado", chaves=_galochada(), ar=True,
                    caixa=[(-16, -18, 26, 6)], grande=True),
    "britadeira": _g("Britadeira tripla", "pesado", 30, 8, 4, 12, 3, 14, 5, 10, 150, 0.3, "encolhe",
                     chaves=_britadeira(30, 3), chaves_erro=_britadeira(30, 3, True), volta_erro=34,
                     passo={29: 6, 30: 5, 33: 3, 36: 3}, acerta=((PONTA, 14), (28, 12)),
                     batidas=((0, "brit1"), (3, "brit1"), (6, "brit3")), armadura_prep=True),
    "arrombo": _g("Arrombo", "pesado", 12, 5, 4, 12, 3, 14, 6, 10, 150, 0.3, "encolhe",
                  chaves=_britadeira(12, 2), chaves_erro=_britadeira(12, 2, True), volta_erro=34,
                  passo={10: 6, 11: 6, 12: 5, 13: 4, 15: 5, 16: 4}, acerta=((PONTA, 14), (28, 12)),
                  batidas=((0, "arr1"), (3, "arr2"))),
    "bate_estaca": _g("Bate-estaca", "pesado", 8, 30, 0, 18, 6, None, 16, -70, 1050, 10.0, "cravado",
                      chaves=_bate_estaca(), ar=True, volta_erro=26, caixa=[(-14, -40, 34, 14)]),
}
EXTRA = {   # os acertos de dentro dos golpes (cada batida, a onda)
    "brit1": _g("Britadeira", "pesado", 0, 0, 0, 0, 3, 14, 5, 10, 60, 0.1, "encolhe"),
    "brit3": _g("Britadeira tripla", "pesado", 0, 0, 0, 0, 6, None, 8, 45, 1150, 13.0, "lancado"),
    "arr1": _g("Britadeira", "pesado", 0, 0, 0, 0, 3, 14, 6, 10, 60, 0.1, "encolhe"),
    "arr2": _g("Arrombo", "pesado", 0, 0, 0, 0, 6, None, 8, 45, 1100, 12.0, "lancado"),
    "bate_onda": _g("Bate-estaca (onda)", "pesado", 0, 0, 0, 0, 3, None, 4, 80, 520, 3.0, "levanta"),
}
QUEDA_VEL = 1100.0               # Bate-estaca e Bola de canhão: despencam reto

# ---------------------------------------------------------------- o kit (golpes_tatu.md §3)
KIT = {
    "bola": _g("Bola de canhão", "pesado", 8, 20, 0, 14, 5, None, 8, -80, 900, 8.0, "cravado"),
    "bola_onda": _g("Bola de canhão (onda)", "pesado", 0, 0, 0, 0, 3, None, 4, 80, 520, 3.0, "levanta"),
    "boliche": _g("Boliche", "leve", 6, 24, 0, 14, 3, None, 6, 25, 800, 7.0, "lancado"),
    "foguete": _g("Britadeira-foguete", "leve", 4, 30, 0, 0, 2, 14, 3, 80, 300, 1.0, "levanta"),
    "foguete3": _g("Britadeira-foguete!", "pesado", 0, 0, 0, 0, 4, None, 5, 80, 850, 9.0, "lancado"),
    "terremoto": _g("Terremoto", "leve", 24, 42, 0, 30, 2, 14, 3, 85, 60, 0.2, "encolhe"),
    "terremoto3": _g("Terremoto!", "pesado", 0, 0, 0, 0, 6, None, 8, 80, 1000, 12.0, "lancado"),
}
BOLA_PULO = -600.0
BOLICHE_VEL = 13.4               # px por tick: 24 ticks ≈ 5 blocos
FOG_ALT = (0.0, -84.0, -160.0, -224.0)   # altura no fim de cada quique (3,5 blocos)
FOG_VX = 90.0
ONDA_CADA = 20

for _k, _v in list(MOV.items()) + list(EXTRA.items()) + list(KIT.items()):
    KA.GOLPE["tat_" + _k] = {c: _v[c] for c in ("nome", "botao", "congela", "atordoa", "dano", "angulo", "forca",
                                                 "forca_por", "reacao")}
    if _v.get("paira"):
        KA.GOLPE["tat_" + _k]["paira"] = _v["paira"]
V.ONO.update({"Estocada": "TUC!", "Tranco": "TRANC!", "Fura-teto": "PÁ!", "Tremor": "TRRR!", "Trombada": "BUM!",
              "Rodada": "VUP!", "Galochada": "PLOFT!", "Britadeira": "TRA!", "Britadeira tripla": "TRA-TRAC!",
              "Arrombo": "TRAC!", "Bate-estaca": "BLAM!", "Bate-estaca (onda)": "TUM!", "Bola de canhão": "BUMM!",
              "Bola de canhão (onda)": "TUM!", "Boliche": "TOC!", "Britadeira-foguete": "TRÁ!",
              "Britadeira-foguete!": "POING!", "Terremoto": "TRRUM!", "Terremoto!": "TRRRUM!"})
GRANDES = {"Tranco", "Fura-teto", "Trombada", "Galochada", "Britadeira tripla", "Arrombo", "Bate-estaca",
           "Bola de canhão", "Britadeira-foguete!", "Terremoto!"}
ESPECIAIS_RIVAIS = {"Tchibum", "Redemoinho", "Redemoinho!", "Gêiser", "Marretão"}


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


# ---------------------------------------------------------------- caixas de acerto pela britadeira
def _tf(pose, p):
    sp = pose.get("spin", 0.0)
    if sp:
        cx, cy = pose.get("spin_c", SPC)
        p = C.add(C.rot((p[0] - cx, p[1] - cy), sp), (cx, cy))
    return (p[0], p[1] + pose.get("air", 0.0))


def na_britadeira(pose, d):
    x, y, ang = pose["tool"]
    return _tf(pose, C.add((x, y), C.rot((d, 0), ang)))


def caixas_britadeira(pose, acerta):
    out = []
    for d, pad in acerta:
        cx, cy = na_britadeira(pose, d)
        out.append((cx - pad, cy - pad, cx + pad, cy + pad))
    return out


# ---------------------------------------------------------------- a cena
class CenaTatu(KA.CenaKit):
    def __init__(s, *a, **kw):
        super().__init__(*a, **kw)
        for f in s.L:
            if tat(f):
                f.cd = {k: 0 for k in RECARGA}
                f.pulos_ar = PULOS_AR

    # ----- números dele (corrida e pulo) só enquanto age
    def _dele(s, f, fn, *a):
        if not tat(f):
            return fn(*a)
        AN.RUN, AN.JUMP = RUN_TATU, JUMP_TATU
        try:
            return fn(*a)
        finally:
            AN.RUN, AN.JUMP = RUN_CAPI, JUMP_CAPI

    # ----- botões
    def resolve_tat(s, f, botao, dirx):
        chao = f.no_chao()
        if botao == "leve":
            if chao:
                if dirx == "cima":
                    return "fura_teto"
                if dirx == "baixo":
                    return "tremor"
                if abs(f.vx) > RUN_TATU * AN.CTRL["combo"]["corrida_vel"] and not f.esp:
                    return "trombada"
                return "estocada"
            return "galochada" if dirx == "baixo" else "rodada"
        return "britadeira" if chao else "bate_estaca"

    def tenta_(s, f, acao):
        if not tat(f):
            return super().tenta_(f, acao)
        tipo, arg = acao[0], acao[1] if len(acao) > 1 else None
        e = f.esp
        if f.congela or f.travado or f.preso or f.semctrl or f.pouso:
            return False
        if tipo in ("leve", "pesado"):
            nome = s.resolve_tat(f, tipo, arg)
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
            s.comeca_tat(f, nome)
            return True
        if tipo == "pulo" and e:
            g = MOV.get(e["golpe"], {})
            if not (g.get("pulo_cancela") and e.get("acertou") and e["fase"] in ("segura", "volta")):
                return False
            s.fim_tat(f)
            e = None
        if tipo == "especial":
            if e or not f.livre():
                return False
            nome = {"baixo": "bola", "cima": "foguete"}.get(arg, "boliche")
            if f.cd[nome] > 0:
                s.texto(f, "recarregando")
                return True
            if not f.no_chao():
                if not f.esp_ar:
                    return False
                f.esp_ar = False
            f.cd[nome] = RECARGA[nome]
            s.comeca_tat(f, nome)
            return True
        if tipo == "super":
            if e or not f.livre() or not f.no_chao():
                return False
            if f.barra < 100:
                s.texto(f, "barra vazia")
                return True
            f.barra = 0.0
            s.textos.append({"t": s.t, "x": f.x, "y": f.y - 130, "txt": "SUPER!", "cor": "#c98a00"})
            s.comeca_tat(f, "terremoto")
            return True
        if e:
            return False
        return s._dele(f, AN.Cena.tenta_, s, f, acao)

    def comeca_tat(s, f, nome):
        p0 = dict(getattr(f, "pose", GUARDA))
        s.n_golpes = getattr(s, "n_golpes", 0) + 1
        f.esp = {"uid": s.n_golpes, "nome": "tat", "golpe": nome, "t": 0, "fase": "prep", "x0": f.x, "alvos": set(),
                 "hb": [], "hbs": [], "alvos_g": {}, "p0": p0, "acertou": False, "erro": False, "no_ar": not f.no_chao()}
        f.golpe, f.estado, f.anda, f.inicio = None, "esp", 0, None
        g = MOV.get(nome)
        if g and g["botao"] == "pesado":
            f.cd["pesado"] = RECARGA["pesado"]
        if g and not g.get("ar") and nome != "trombada":
            f.vx = 0.0
        if nome == "rodada":
            f.vy = min(f.vy, 0.0) * 0.35
        if nome in ("galochada", "bate_estaca"):
            f.paira = 0
        s.log.append(f"t{s.t:4d} {f.nome}: {(g or KIT[nome])['nome']}")

    def fim_tat(s, f):
        f.esp = None
        f.estado = "livre"
        f.inicio = None
        if f.no_chao():
            f.vx = 0.0

    # ----- um tick
    def atualiza(s, f):
        if not tat(f):
            return super().atualiza(f)
        if not f.esp:
            s._dele(f, super().atualiza, f)
        else:
            super().atualiza(f)                    # CenaKit: recargas, congelada e o _tat abaixo
        if f.no_chao():
            f.pulos_ar = PULOS_AR
        f.pose = dict(f.pose)

    def _tat(s, f, e):
        e["hbs"] = []
        nome = e["golpe"]
        if nome in KIT:
            return getattr(s, "_k_" + nome)(f, e)
        if nome == "bate_estaca":
            return s._m_bate(f, e)
        g, t = MOV[nome], e["t"]
        if t == g["prep"] + g["ativo"] and not e["acertou"] and g.get("volta_erro"):
            e["erro"] = True
            s.log.append(f"t{s.t:4d} {f.nome}: errou a {g['nome']} → preso {g['volta_erro']} t")
        if e.get("pouso_t") is not None:            # a Galochada pousou: termina no chão
            u = t - e["pouso_t"]
            f.pose = KA.chaves(GALO_POUSO, u)
            e["fase"] = "volta"
            if u >= GALO_POUSO[-1][0]:
                s.fim_tat(f)
            return
        if t >= total(g, e["erro"]):
            s.fim_tat(f)
            f.pose = s.pose_livre(f)
            return
        e["fase"] = fase_de(g, t, e["erro"])
        e["armadura"] = (g.get("armadura_prep") and e["fase"] == "prep") or (nome == "trombada" and e["fase"] == "ativo")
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
            elif nome == "galochada":
                if e["fase"] == "prep":
                    f.vy, g_mult = 0.0, 0.0
                    f.vx = f.face * 150.0                   # para no ar e se ajeita
                elif e["fase"] == "ativo" and t == g["prep"]:
                    f.vy, f.vx = 820.0, f.face * 150.0      # desce de galocha
            elif nome == "rodada" and e["fase"] in ("prep", "ativo"):
                g_mult = 0.5
        elif nome == "trombada":
            u = t - g["prep"]
            if e["fase"] == "prep":
                f.vx = f.face * max(abs(f.vx), RUN_TATU)
            elif e["fase"] == "ativo":
                f.vx = f.face * (760.0 - 30.0 * u)
            else:
                f.vx -= f.vx / 4
        else:
            f.vx += max(-AN.CTRL["decel_ground"] * DT, min(AN.CTRL["decel_ground"] * DT, -f.vx))
        estava_ar = not f.no_chao()
        s.fisica(f, g_mult)
        if estava_ar and f.no_chao():
            if nome == "galochada":
                e["pouso_t"] = t
                f.vx = 0.0
                s.fx.append({"tipo": "poeira", "t": s.t, "x": f.x + f.face * 10, "y": 0, "s": 1.3})
                s.tremor = max(s.tremor, 3)
                f.pose = KA.chaves(GALO_POUSO, 0)
                return
            s.fim_tat(f)
            f.pouso = 4
            s.fx.append({"tipo": "poeira", "t": s.t, "x": f.x, "y": 0, "s": 1.0})
            f.pose = s.pose_livre(f)
            return
        dx = g.get("passo", {}).get(t, 0.0)
        if dx:
            f.x += f.face * s.passo_livre(f, dx)
        u = t - g["prep"]
        if "batidas" in g:
            for i, (u0, gk) in enumerate(g["batidas"]):
                if u0 <= u < u0 + 2 and e["fase"] == "ativo":
                    ant = e.get("pose_ant") or p
                    cx = caixas_britadeira(p, g["acerta"]) + caixas_britadeira(CO.lerp(ant, p, 0.5), g["acerta"])
                    e["hbs"] = [(s.ret_mundo(f, r), "tat_" + gk, "b%d" % i) for r in cx]
                if u == u0:
                    ponta = na_britadeira(p, PONTA)
                    s.fx.append({"tipo": "poeira", "t": s.t, "x": f.x + f.face * ponta[0], "y": 0, "s": 0.7})
                    s.tremor = max(s.tremor, 3)
        elif e["fase"] == "ativo":
            if "caixa" in g:
                e["hbs"] = [(s.ret_mundo(f, r), "tat_" + nome, "a") for r in g["caixa"]]
            else:
                ant = e.get("pose_ant") or p
                cx = caixas_britadeira(p, g["acerta"]) + caixas_britadeira(CO.lerp(ant, p, 0.5), g["acerta"])
                e["hbs"] = [(s.ret_mundo(f, r), "tat_" + nome, "a") for r in cx]
        if nome == "tremor" and u == 0:
            ponta = na_britadeira(p, PONTA)
            x = f.x + f.face * ponta[0]
            s.fx.append({"tipo": "tremor", "t": s.t, "x": x, "larg": 64})
            s.fx.append({"tipo": "racha", "t": s.t, "x0": x - 40, "x1": x + 40, "seed": s.t})
            s.fx.append({"tipo": "poeira", "t": s.t, "x": x, "y": 0, "s": 1.0})
            s.tremor = max(s.tremor, 4)
        if nome == "tremor" and e["fase"] == "ativo":
            p["dx"] = p.get("dx", 0) + (0.9 if s.t % 2 else -0.9)
        if nome == "trombada" and e["fase"] == "ativo":
            p["fx_b"] = [("linhas", -44, -40, 5, 30)]
            if u == 0:
                s.fx.append({"tipo": "poeira", "t": s.t, "x": f.x - f.face * 24, "y": 0, "s": 1.0})
        if g.get("armadura_prep") and e["fase"] == "prep" and t >= 4:
            p["dx"] = p.get("dx", 0) + (0.8 if t % 2 else -0.8)      # o motor já ligado, tremendo
        if e["erro"] and e["fase"] == "volta" and t < total(g, True) - 12:
            p["dx"] = p.get("dx", 0) + (1.1 if t % 2 else -1.1)
        e["pose_ant"] = p
        f.pose = p

    def fisica(s, f, g_mult=1.0, vmax=None):
        f.vy = min(f.vy + AN.GRAV * g_mult * DT, vmax or AN.MAXF)
        f.x += f.vx * DT
        f.y += f.vy * DT
        if f.y >= 0:
            f.y, f.vy = 0.0, 0.0

    # ----- Bate-estaca: para no ar, despenca de britadeira para baixo, a onda no pouso
    def _m_bate(s, f, e):
        g, t = MOV["bate_estaca"], e["t"]
        if e.get("pouso_t") is None:
            if t < g["prep"]:
                e["fase"] = "prep"
                f.pose = KA.chaves(g["chaves"], t)
                if t == 0 and e.get("p0"):
                    f.pose = CO.lerp(e["p0"], f.pose, 0.5)
                f.vy, f.vx = 0.0, f.vx * 0.8
                return
            e["fase"] = "ativo"
            f.vy, f.vx = QUEDA_VEL, 0.0
            s.fisica(f, 0.0, QUEDA_VEL)
            f.pose = dict(KA.chaves(g["chaves"], g["prep"]), fx_b=[("linhas", 6, -60, 4, 22)])
            if not f.no_chao():
                e["hbs"] = [(s.ret_mundo(f, r), "tat_bate_estaca", "cai") for r in g["caixa"]]
                return
            e["pouso_t"] = t
            e["erro"] = not e["acertou"]
            if e["erro"]:
                s.log.append(f"t{s.t:4d} {f.nome}: errou o Bate-estaca → preso 26 t")
            s.fx.append({"tipo": "tremor", "t": s.t, "x": f.x + f.face * 22, "larg": 64})
            s.fx.append({"tipo": "racha", "t": s.t, "x0": f.x - 40, "x1": f.x + 60, "seed": s.t})
            s.fx.append({"tipo": "poeira", "t": s.t, "x": f.x + f.face * 16, "y": 0, "s": 1.8})
            s.tremor = 7
        u = t - e["pouso_t"]
        keys = BATE_POUSO_ERRO if e["erro"] else BATE_POUSO
        e["fase"] = "volta"
        f.pose = KA.chaves(keys, u)
        if u < 3:                                    # a onda: 1 bloco para cada lado, quem já levou a queda não leva
            e["hbs"] = [(s.ret_mundo(f, (-64 + 22, -16, 64 + 22, 2)), "tat_bate_onda", "onda")]
            e["alvos_g"].setdefault("onda", set()).update(e["alvos_g"].get("cai", set()))
        if e["erro"] and 4 <= u < 20:
            f.pose["dx"] = f.pose.get("dx", 0) + (1.0 if s.t % 2 else -1.0)
        if u >= keys[-1][0]:
            s.fim_tat(f)

    # ----- o kit
    def _k_bola(s, f, e):
        g, t = KIT["bola"], e["t"]
        prep = 4 if e["no_ar"] else g["prep"]
        e["armadura"] = False
        if e.get("pouso_t") is None:
            if t < prep:
                e["fase"] = "prep"
                if t == 0:
                    if not e["no_ar"]:
                        f.vy = BOLA_PULO               # pula curto e enrola
                        s.fx.append({"tipo": "poeira", "t": s.t, "x": f.x, "y": 0, "s": 0.8})
                    else:
                        f.vy = 0.0
                q = t / max(1, prep - 1)
                f.pose = CO.lerp(Q("pulo", sq=0.9, tool=(14, -40, 60), face="forca"), BOLA(giro=-60), q)
                f.pose["giro"] = -60 * q
                s.fisica(f, 0.0 if e["no_ar"] else 1.0)
                f.y = min(f.y, -1.0)
                return
            e["fase"] = "ativo"
            f.vy, f.vx = QUEDA_VEL, 0.0
            s.fisica(f, 0.0, QUEDA_VEL)
            f.pose = BOLA(giro=-60 + (t - prep) * 22, fx_b=[("linhas", -6, -50, 4, 24)])
            if not f.no_chao():
                e["hbs"] = [(s.ret_mundo(f, (-24, -46, 24, 4)), "tat_bola", "cai")]
                return
            e["pouso_t"] = t
            s.fx.append({"tipo": "tremor", "t": s.t, "x": f.x, "larg": 96})
            s.fx.append({"tipo": "racha", "t": s.t, "x0": f.x - 60, "x1": f.x + 60, "seed": s.t})
            s.fx.append({"tipo": "poeira", "t": s.t, "x": f.x, "y": 0, "s": 2.0})
            s.tremor = 8
        u = t - e["pouso_t"]
        e["fase"] = "volta"
        if u < 3:
            e["hbs"] = [(s.ret_mundo(f, (-96, -16, 96, 2)), "tat_bola_onda", "onda")]
            e["alvos_g"].setdefault("onda", set()).update(e["alvos_g"].get("cai", set()))
        if u < 5:
            f.pose = BOLA(giro=-60 + (t - prep) * 22, _sx=1.1 - 0.02 * u, _sy=0.86 + 0.03 * u)
        else:
            f.pose = KA.chaves(DESENROLA, u - 5)
        if u >= 5 + DESENROLA[-1][0]:
            s.fim_tat(f)

    def _k_boliche(s, f, e):
        g, t = KIT["boliche"], e["t"]
        rola0 = g["prep"]
        fim0 = rola0 + g["ativo"]
        e["atravessa"] = rola0 <= t < fim0
        e["armadura"] = rola0 <= t < fim0
        if t >= fim0 + DESENROLA[-1][0]:
            return s.fim_tat(f)
        if t < rola0:
            e["fase"] = "prep"
            q = t / (rola0 - 1)
            f.pose = CO.lerp(Q(lean=24, sq=0.88, dy=4, head=-16, tool=(12, -36, 120), face="brilho",
                               feet=[(-12, 0, 0), (11, 0, 0)]), BOLA(), q)
            f.pose["giro"] = 40 * q
            if t == 0 and e.get("p0"):
                f.pose = CO.lerp(e["p0"], f.pose, 0.5)
        elif t < fim0:
            e["fase"] = "ativo"
            u = t - rola0
            f.x += f.face * BOLICHE_VEL
            f.pose = BOLA(giro=40 + u * 38, fx_b=[("linhas", -32, -30, 4, 26)], fx=[("poeira", -20, 0, 0.5)] if u % 6 == 0 else [])
            e["hbs"] = [(s.ret_mundo(f, (-22, -44, 24, 2)), "tat_boliche", "rola")]
            if u == 0:
                s.fx.append({"tipo": "poeira", "t": s.t, "x": f.x - f.face * 20, "y": 0, "s": 0.9})
        else:
            e["fase"] = "volta"
            f.pose = KA.chaves(DESENROLA, t - fim0)
        s.fisica(f, 1.0 if not f.no_chao() else 0.0)

    def _k_foguete(s, f, e):
        g, t = KIT["foguete"], e["t"]
        if t < g["prep"]:
            e["fase"] = "prep"
            f.pose = KA.chaves(FOG_PREP, t)
            if t == 0 and e.get("p0"):
                f.pose = CO.lerp(e["p0"], f.pose, 0.5)
            e["y0"] = f.y
            return
        u = t - g["prep"]
        e["fase"] = "ativo"
        q, v = divmod(u, 10)
        if q >= 3:
            f.vy = -80.0
            s.fim_tat(f)
            f.esp_ar = False
            return
        if v == 0:
            s.fx.append({"tipo": "quique", "t": s.t, "x": f.x + f.face * 8, "y": f.y + 12})
            s.tremor = max(s.tremor, 2)
        a, b = FOG_ALT[q], FOG_ALT[q + 1]
        k = 1 - (1 - v / 9) ** 2                            # cada quique: sobe rápido e freia
        yy = e["y0"] + a + (b - a) * k
        f.vy = (yy - f.y) * 60
        f.y = yy
        f.vx = f.face * FOG_VX
        f.x += f.vx * DT
        f.pose = dict(FOG_QUIQUE[min(v, len(FOG_QUIQUE) - 1)])
        for o in s.L:                                # os 2 primeiros prendem e levam junto para cima
            ar_ = e.get("arrasta", {}).get(o.nome)
            if ar_ and q < 2 and o.preso > 0:
                o.x, o.y, o.vy = f.x + f.face * ar_[0], min(0.0, f.y + ar_[1]), f.vy
        if v < 4:
            gk = "tat_foguete3" if q == 2 else "tat_foguete"
            e["hbs"] = [(s.ret_mundo(f, (-6, -84, 76, 16)), gk, "q%d" % q)]

    def _k_terremoto(s, f, e):
        g, t = KIT["terremoto"], e["t"]
        e["armadura"] = t < g["prep"]
        n = g["prep"] + g["ativo"] + g["volta"]
        if t >= n:
            return s.fim_tat(f)
        if t < g["prep"]:
            e["fase"] = "prep"
            f.pose = KA.chaves(TER_PREP, t)
            if t == 0 and e.get("p0"):
                f.pose = CO.lerp(e["p0"], f.pose, 0.5)
            if t >= 8:
                f.pose["dx"] = f.pose.get("dx", 0) + (0.9 if t % 2 else -0.9)
            return
        u = t - g["prep"]
        if u < g["ativo"]:
            e["fase"] = "ativo"
            i, v = divmod(u, ONDA_CADA)
            f.pose = KA.chaves(TER_BATE, v)
            if v == 0 and i < 3:
                s.fx.append({"tipo": "terremoto", "t": s.t, "x": f.x + f.face * 28, "i": i})
                s.fx.append({"tipo": "racha", "t": s.t, "x0": f.x - 300 - 200 * i, "x1": f.x + 300 + 200 * i,
                             "seed": s.t})
                for dx, sz in ((-300, 1.2), (f.face * 46, 0.7), (300, 1.2)):
                    s.fx.append({"tipo": "poeira", "t": s.t, "x": f.x + f.face * 28 + dx, "y": 0,
                                 "s": sz + 0.3 * i})
                s.tremor = 8 + 3 * i
            if v < 2 and i < 3:
                gk = "tat_terremoto3" if i == 2 else "tat_terremoto"
                e["hbs"] = [((f.x - 2000, -14, f.x + 2000, 2), gk, "o%d" % i)]
                e["alvos_g"].setdefault("o%d" % i, set()).add(f.nome)
        else:
            e["fase"] = "volta"
            f.pose = KA.chaves(TER_FIM, u - g["ativo"])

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

    # ----- colisões: as do animatic (capivara) + as caixas do tatu (cada grupo acerta uma vez)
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
        leve = g["botao"] == "leve" and g["nome"] not in ESPECIAIS_RIVAIS
        if tat(b) and b.esp and b.esp.get("armadura") and leve:     # ARMADURA: o leve não para nem empurra
            dano = g["dano"] * mult
            b.pct += dano
            a.acertou = True
            a.congela = max(a.congela, g["congela"])
            b.congela = max(b.congela, 2)
            s.fx.append({"tipo": "estrela", "t": s.t, "x": ponto[0], "y": ponto[1], "s": 1.0, "vida": 4,
                         "golpe": g["nome"], "cor": a.cor, "dir": a.face})
            s.fx.append({"tipo": "armadura", "t": s.t, "dono": b.nome})
            s.textos.append({"t": s.t, "x": b.x - 46 * b.face, "y": b.y - 70, "txt": f"+{dano:.0f}%", "cor": "#b3261e"})
            s.textos.append({"t": s.t + 2, "x": b.x - 60 * b.face, "y": b.y - 100, "txt": "ARMADURA!", "cor": "#c98a00"})
            s.log.append(f"t{s.t:4d} {a.nome} acerta {g['nome']} em {b.nome} ({b.pct:.0f}%) — armadura: não para")
            a.barra = min(100.0, a.barra + 10)
            b.barra = min(100.0, b.barra + 5)
            return
        if b.esp:
            s.texto(b, "INTERROMPIDO!", "#c98a00")
            s.log.append(f"t{s.t:4d} {b.nome}: golpe INTERROMPIDO")
            if tat(b):
                s.fim_tat(b)
            else:
                s.fim_esp(b)
        if tat(b):
            g = dict(g, forca=g["forca"] * VOA_MENOS, forca_por=g["forca_por"] * VOA_MENOS)
        n_fx = len(s.fx)
        AN.Cena.acerta(s, a, b, g, ponto, mult)
        if a.esp and a.esp.get("nome") == "tat":
            a.esp["acertou"] = True
            if a.esp.get("golpe") == "foguete" and g["nome"] == "Britadeira-foguete":
                a.esp.setdefault("arrasta", {})[b.nome] = (max(60.0, (b.x - a.x) * a.face), -8.0)
            if a.esp.get("golpe") in ("terremoto", "bola", "bate_estaca"):
                a.congela = min(a.congela, 3)
        for e in s.fx[n_fx:]:
            if e["tipo"] == "estrela":
                e["golpe"], e["cor"], e["dir"] = g["nome"], a.cor, a.face
                if g["nome"] in GRANDES:
                    e["s"] = 1.8
        a.barra = min(100.0, a.barra + (20 if g["botao"] == "pesado" else 10))
        b.barra = min(100.0, b.barra + 5)

    # ----- pose fora de golpe
    def pose_livre(s, f):
        if not tat(f):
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
        if f.esq_t > 0:                              # a esquiva dele: vira bola e rola
            n = round(AN.ESQ["duracao"] * 60)
            sg = 1 if f.esq_dir * f.face >= 0 else -1
            return BOLA(giro=sg * (n - f.esq_t + 1) * 40, fx_b=[("linhas", -30, -30, 4, 16)])
        if f.pouso:
            return dict(POUSO)
        if not f.no_chao():
            return pose_ar(f.vy)
        if abs(f.vx) > 60:
            f.dist += abs(f.vx) * DT
            return dict(CORRE[int(f.dist / 7) % len(CORRE)])
        return dict(GUARDA)


# poses do kit
DESENROLA = [K(0, BOLA(giro=0)),
             K(3, Q(lean=20, sq=0.86, dy=5, head=-14, tool=(14, -36, 110), face="satisfeito", feet=[(-12, 0, 0), (12, 0, 0)]),
               "out"),
             K(14, GUARDA, "out")]
FOG_PREP = [K(0, Q(lean=4, sq=0.9, dy=3, tool=(14, -38, 80), face="forca", feet=[(-11, 0, 0), (12, 0, 0)])),
            K(3, Q(lean=0, sq=0.84, dy=6, tool=(10, -34, 90), face="forca", head=-6, ear=-12,
                   feet=[(-12, 0, 0), (12, 0, 0)]))]
_fq = dict(tool=(9, -30, 90), face="grito", feet=[(-5, -10, 40), (6, -10, 40)], rabo=((-22, 2), (-28, 10)))
FOG_QUIQUE = [Q("pulo", lean=-2, sq=0.86, dy=4, ear=-14, **_fq),
              Q("pulo", lean=-4, sq=1.06, ear=8, **_fq),
              Q("pulo", lean=-4, sq=1.1, ear=18, **_fq),
              Q("pulo", lean=-2, sq=1.06, ear=22, **dict(_fq, face="esforco")),
              Q("pulo", lean=0, sq=1.02, ear=18, **dict(_fq, face="esforco"))]
TER_PREP = [K(0, Q(lean=-4, sq=1.02, tool=(16, -48, 20), face="forca", head=-4)),
            K(8, Q("pesado_prep", face="grito", head=2, ear=-12)),
            K(20, Q("pesado_prep", lean=-16, sq=1.09, dy=-2, face="grito", head=8, ear=-20)),
            K(23, Q("pesado_prep", lean=-18, sq=1.1, dy=-2, face="grito", head=10, ear=-22))]
TER_BATE = [K(0, Q(dx=3, lean=18, sq=0.84, dy=6, head=-8, tool=(26, -36, 84), face="grito", ear=26,
                   feet=[(-14, 0, 0), (14, 0, 0)]), "in"),
            K(3, Q(dx=3, lean=14, sq=0.9, dy=3, head=-6, tool=(25, -38, 84), face="grito", ear=20,
                   feet=[(-14, 0, 0), (14, 0, 0)])),
            K(8, Q(lean=-6, sq=1.05, head=2, tool=(14, -52, 30), face="grito", ear=-10,
                   feet=[(-13, 0, 0), (13, 0, 0)])),
            K(11, Q(lean=-10, sq=1.07, head=4, tool=(10, -56, 10), face="grito", ear=-14,
                    feet=[(-13, 0, 0), (13, 0, 0)]))]
TER_FIM = [K(0, Q(lean=16, sq=0.88, dy=4, tool=(26, -37, 84), face="vitoria", feet=[(-14, 0, 0), (14, 0, 0)])),
           K(14, Q(lean=-4, sq=1.04, tool=(23, -41.6, 90), face="vitoria", feet=[(-10, 0, 0), (10, 0, 0)])),
           K(30, GUARDA, "out")]


# ---------------------------------------------------------------- desenho: ele (vestido, ou em bola)
_CORES_TATU = set()


def corpo_tatu(pose, col, px, py, k, face, extra=""):
    if col in _CORES_TATU:
        if pose.get("bola"):
            p = dict(pose)
            sx, sy = p.pop("_sx", 1.0), p.pop("_sy", 1.0)
            return (f'<g transform="translate({px:.1f},{py:.1f}) scale({k * face * sx:.3f},{k * sy:.3f})"{extra}>'
                    f'{T.bola_svg(p, col)}</g>')
        with T.vestido():
            return KA.corpo_kit(pose, col, px, py, k, face, extra)
    return KA.corpo_kit(pose, col, px, py, k, face, extra)


P.corpo = corpo_tatu


def atua(cena):
    """Camada de atuação (pés plantados, molas, respiração) com o esqueleto de cada bicho."""
    todos = cena.L
    try:
        for grupo, vestir in (([f for f in todos if not tat(f)], False), ([f for f in todos if tat(f) and not f.esp], True)):
            cena.L = grupo
            if not grupo:
                continue
            if vestir:
                perna = AT.PERNA
                AT.PERNA = PERNA_TATU
                with T.vestido():
                    AT.atua(cena)
                AT.PERNA = perna
            else:
                AT.atua(cena)
    finally:
        cena.L = todos
    for f in todos:
        if tat(f) and (f.esp or f.pose.get("bola")):
            f.pose_vis = dict(f.pose)
            if hasattr(f, "_at"):
                f._at["pes"] = None
                f._at["vis"] = None


def ondas_chao(x0, x1, idade, vida, amp=6, n=3):
    """O chão tremendo: linhas brancas onduladas (o mesmo traço da prancha de golpes)."""
    if not 0 <= idade < vida:
        return ""
    op = 0.95 * (1 - idade / vida)
    sob = 4 + idade * 0.5
    out = GT.onda_chao(x0, x1, y=2 - sob * 0.2, amp=amp * (1 - idade / vida * 0.5), n=n, op=op)
    return out


def fx_tatu(cena, sh, frente):
    b = []
    L = {f.nome: f for f in cena.L}
    for e in cena.fx:
        idade = cena.t - e["t"]
        if idade < 0:
            continue
        tp = e["tipo"]
        if not frente and tp == "tremor" and idade < 14:
            b.append(KA.grupo(cena, 0, 0, sh, ondas_chao(e["x"] - e["larg"], e["x"] + e["larg"], idade, 14)))
        elif not frente and tp == "terremoto" and idade < 20:
            larg = 360 + 240 * e["i"] + idade * 60
            b.append(KA.grupo(cena, 0, 0, sh, ondas_chao(e["x"] - larg, e["x"] + larg, idade, 20, amp=7 + 2 * e["i"], n=3)))
        elif frente and tp == "quique" and idade < 10:
            u = idade / 10
            o = "".join(f'<path d="M{dx * (6 + 18 * u):.1f},{2 + 3 * u:.1f} L{dx * (14 + 26 * u):.1f},{6 + 8 * u:.1f}" '
                        f'stroke="#fffaf0" stroke-width="{3.2 * (1 - u):.1f}" stroke-linecap="round"/>'
                        for dx in (-1, 1, -0.5, 0.5))
            o += f'<ellipse cx="0" cy="4" rx="{8 + 16 * u:.1f}" ry="{3 + 3 * u:.1f}" fill="none" stroke="#fffaf0" ' \
                 f'stroke-width="{2.6 * (1 - u):.1f}" opacity="{1 - u:.2f}"/>'
            b.append(KA.grupo(cena, e["x"], e["y"], sh, o))
        elif frente and tp == "armadura" and idade < 10 and e["dono"] in L:
            f = L[e["dono"]]
            u = idade / 10
            o = (f'<ellipse cx="-4" cy="-44" rx="{40 + 10 * u:.1f}" ry="{48 + 10 * u:.1f}" fill="none" stroke="{OURO}" '
                 f'stroke-width="{5 * (1 - u):.1f}" opacity="{1 - u:.2f}"/>')
            b.append(KA.grupo(cena, f.x, f.y, sh, o, f.face))
    return "".join(b)


def junta_tracos(cena, rastros):
    """O caminho da ponta da britadeira nos ticks ativos vira um traço (como o da marreta)."""
    for f in cena.L:
        if not tat(f):
            continue
        e = f.esp
        if (not e or e["nome"] != "tat" or e["golpe"] not in MOV or e["fase"] != "ativo" or "caixa" in MOV[e["golpe"]]
                or f.pose.get("bola")):
            f._p_ant = dict(f.pose)
            continue
        ant = getattr(f, "_p_ant", None) or f.pose
        chave = (f.nome, e["uid"], "ponta")
        tr = rastros.setdefault(chave, {"pts": [], "cor": f.cor, "fim": cena.t, "ult": -1})
        tr["fim"] = cena.t
        if tr["ult"] != e["t"] and not ant.get("bola"):
            tr["ult"] = e["t"]
            for i in range(1 if tr["pts"] else 0, 7):
                c = na_britadeira(CO.lerp(ant, f.pose, i / 6), PONTA)
                tr["pts"].append((f.x + f.face * c[0], f.y + min(c[1], -3)))
        f._p_ant = dict(f.pose)


def hud_tatu(cena):
    b = []
    x = 40
    for f in cena.L:
        y = H - 106
        if tat(f):
            cheia = f.barra >= 100
            b.append(f'<rect x="{x}" y="{y}" width="250" height="20" rx="10" fill="#fffaf0"/>'
                     f'<rect x="{x + 3}" y="{y + 3}" width="244" height="14" rx="7" fill="#2a1a2e" opacity="0.6"/>')
            if f.barra > 0:
                b.append(f'<rect x="{x + 3}" y="{y + 3}" width="{244 * f.barra / 100:.1f}" height="14" rx="7" '
                         f'fill="{OURO if cheia else f.cor}"/>')
            rot = "SUPER: TERREMOTO!" if cheia else "super"
            b.append(f'<text x="{x + 4}" y="{y - 8}" font-family="Fredoka" font-size="{20 if cheia else 17}" '
                     f'fill="{"#c98a00" if cheia else "#2a1a2e"}" stroke="#fffaf0" stroke-width="5" paint-order="stroke">{rot}</text>')
            for i, (nome, sim) in enumerate((("bola", "▼"), ("boliche", "►"), ("foguete", "▲"))):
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
    mundo = (P.fundo(cena, sh) + KA.fx_atras(cena, sh) + fx_tatu(cena, sh, False) + P.tracos(cena, sh, rastros)
             + P.lutadores(cena, sh) + fx_tatu(cena, sh, True) + P.acertos(cena, sh, golpe_em))
    return doc(W, H, f'<g filter="url(#rough)">{mundo}</g>{P.textos(cena, sh)}{hud_tatu(cena)}{P.hud(cena, lento)}',
               P.defs())


def cartao_svg(cena, n, de):
    return doc(W, H, f'<rect width="{W}" height="{H}" fill="#e9d6b4"/>'
               f'<text x="120" y="360" font-family="Fredoka" font-size="40" fill="#5a4630">TATU-BOLA · {n} de {de}</text>'
               f'<text x="120" y="460" font-family="Fredoka" font-size="88" fill="#2a1a2e">{cena.titulo}</text>'
               f'<text x="124" y="540" font-family="Fredoka" font-size="36" fill="#5a4630">{cena.sub}</text>'
               f'<text x="124" y="630" font-family="Fredoka" font-size="30" fill="#5a4630" opacity="0.8">'
               f'1 desenho por tick · tempos reais (60 por segundo) · depois em câmera lenta ¼</text>', P.defs())


# ---------------------------------------------------------------- cenas
def L_(nome, cor, x, face, pct=30, bicho="capivara"):
    f = AN.Lutador(nome, cor, x, face, pct)
    f.bicho = bicho
    if bicho == "tatu":
        f.pose = dict(GUARDA)
        f.pulos_ar = PULOS_AR
    return f


ENTRA = [(2, "Azul", "anda", 1), (8, "Azul", "anda", 0)]            # ele entra andando e para colado no rival
ROTA3 = [(12, "Azul", "leve", "baixo"), (18, "Azul", "leve", "cima"), (37, "Azul", "pulo", 10), (37, "Azul", "anda", 1),
         (44, "Azul", "anda", 0), (50, "Azul", "leve"), (64, "Azul", "leve", "baixo")]


def cenas():
    A_ = lambda x=-48, pct=30: L_("Azul", "azul", x, 1, pct, "tatu")  # noqa: E731
    R_ = lambda x=44, pct=30, face=-1: L_("Rosa", "rosa", x, face, pct)  # noqa: E731
    out = []
    out.append(CenaTatu("SEQUÊNCIA", "leve, leve: Estocada → Tranco (garantido, 13%)",
                        [A_(-110), R_()], ENTRA + [(14, "Azul", "leve"), (20, "Azul", "leve")], 66, lento=(10, 50)))
    out.append(CenaTatu("ARROMBO", "leve, pesado: a Estocada emenda a britadeira (garantido, 20%)",
                        [A_(-110), R_()], ENTRA + [(14, "Azul", "leve"), (20, "Azul", "pesado")], 76, lento=(10, 58)))
    out.append(CenaTatu("TREMOR → FURA-TETO → NO AR", "▼ leve · ▲ leve · pula · Rodada · Galochada",
                        [A_(-110), R_(pct=20)], ENTRA + ROTA3, 104, lento=(10, 92)))
    out.append(CenaTatu("TROMBADA (ARMADURA)", "leve correndo: entra de casco; o leve do rival não o para",
                        [A_(-300), R_(80)], [(4, "Azul", "anda", 1), (34, "Azul", "leve"), (37, "Rosa", "leve")], 92,
                        lento=(28, 70)))
    out.append(CenaTatu("BRITADEIRA TRIPLA", "pesado: 30 ticks de preparo com armadura · 3 batidas, 18%",
                        [A_(-110), R_(pct=50)], ENTRA + [(14, "Azul", "pesado"), (30, "Rosa", "leve")], 104,
                        lento=(12, 82)))
    out.append(CenaTatu("ESQUIVA EM BOLA → BATE-ESTACA", "a marretada passa por cima da bola · pula e crava a britadeira",
                        [A_(-60), R_(60)], [(6, "Rosa", "pesado"), (24, "Azul", "esquiva", "frente"),
                                            (48, "Azul", "vira"), (50, "Azul", "pulo", 6), (52, "Azul", "anda", -1),
                                            (56, "Azul", "anda", 0), (58, "Azul", "pesado")], 124, lento=(18, 104)))
    out.append(CenaTatu("▼ BOLA DE CANHÃO", "especial + baixo: enrola e despenca; a onda pega quem está do lado",
                        [A_(-100), R_(30), L_("Verde", "verde", 112, -1, 30)],
                        [(4, "Azul", "pulo", 8), (4, "Azul", "anda", 1), (16, "Azul", "anda", 0),
                         (18, "Azul", "especial", "baixo")], 80, lento=(12, 60)))
    out.append(CenaTatu("► BOLICHE", "especial + lado: rola ~5 blocos e derruba todo mundo na linha",
                        [A_(-160), R_(-20), L_("Verde", "verde", 110, -1, 30)],
                        [(10, "Azul", "especial", "frente")], 74, lento=(8, 56)))
    out.append(CenaTatu("▲ BRITADEIRA-FOGUETE", "especial + cima: 3 quiques na britadeira, sobe ~3,5 blocos",
                        [A_(-48), R_(44)], [(10, "Azul", "especial", "cima")], 86, lento=(8, 60)))
    out.append(CenaTatu("★ TERREMOTO", "SUPER (barrinha cheia · leve + pesado): 3 ondas no chão da tela toda",
                        [A_(0), R_(220), L_("Verde", "verde", -240, 1, 30)],
                        [(10, "Azul", "super"), (26, "Verde", "pulo", 2), (50, "Verde", "pulo", 2)], 140, lento=(30, 100), barra={"Azul": 100}))
    return out


# ---------------------------------------------------------------- simulação → quadros → vídeo
TMP = "/tmp/claude-0/tatu_quadros_%d"


def simula(n, sel=None, so_log=False):
    cena = cenas()[n - 1]
    _CORES_TATU.clear()
    _CORES_TATU.update(f.cor for f in cena.L if tat(f))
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
    lst = "/tmp/claude-0/tatu_lista_" + "_".join(map(str, ns))
    shutil.rmtree(lst, ignore_errors=True)
    os.makedirs(lst)
    for j, p in enumerate(seq):
        os.link(p, os.path.join(lst, f"{j:06d}.png"))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "60", "-i", os.path.join(lst, "%06d.png"),
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", saida], check=True)
    print(saida, f"{len(seq) / 60:.1f} s")


# ---------------------------------------------------------------- garantias: se o 1º acerta, a rota fecha
class CenaFila(CenaTatu):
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
    ("Estocada → Tranco", [("leve",), ("leve",)], ["Estocada", "Tranco"]),
    ("Estocada → Arrombo", [("leve",), ("pesado",)], ["Estocada", "Arrombo"]),
    ("Tremor → Fura-teto", [("leve", "baixo"), ("leve", "cima")], ["Tremor", "Fura-teto"]),
]


def garantias():
    falhas = 0
    for nome, fila, espera in ROTAS:
        ruins, testados = [], 0
        for pct in range(0, 151, 10):
            d0 = int(par(L_("a", "azul", 0, 1, 0, "tatu"), L_("b", "rosa", 0, 1)))
            for d in range(d0, 161, 2):
                a = L_("Azul", "azul", 0, 1, 0, "tatu")
                r = L_("Rosa", "rosa", d, -1, pct)
                cena = CenaFila("t", "", [a, r], [], 90, fila=fila)
                cena.roda()
                ev = []                                  # ("+", golpe começou) / ("x", golpe acertou), só do Azul
                for ln in cena.log:
                    if ln[6:].startswith("Azul: ") and "errou" not in ln:
                        ev.append(("+", ln.split("Azul: ")[1]))
                    elif "Azul acerta " in ln:
                        ev.append(("x", ln.split(" acerta ")[1].split(" em ")[0]))
                ev = [x for x in ev if x[1] != "Britadeira"]     # a 1ª batida do Arrombo conta como o Arrombo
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
            if len(args) > 1 and str(i) not in args[1].split(","):
                continue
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
        d = os.path.join(C.OUT, "tatu_demo")
        os.makedirs(d, exist_ok=True)
        for nome, p in q.items():
            shutil.copy(p, os.path.join(d, f"{n}_{nome}.png"))
        print(d, sorted(q))
    elif len(args) == 1:
        n = int(args[0])
        shutil.rmtree(TMP % n, ignore_errors=True)
        video([n], os.path.join(C.OUT, f"tatu_cena{n}.mp4"))
    else:
        ns = list(range(1, len(cenas()) + 1))
        for n in ns:
            shutil.rmtree(TMP % n, ignore_errors=True)
        video(ns, os.path.join(C.OUT, "tatu_demo.mp4"))
