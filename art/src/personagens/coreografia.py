"""Coreografia dos golpes (etapa C2 do docs/revisoes/protocolo_combate.md).

Cada golpe é uma lista de CHAVES (tick, pose da capivara, curva para chegar nela) encaixada nos tempos de
data/golpes.json. A partir delas sai, para CADA tick de 1/60 s:
  • a pose (mesmo dicionário que capivara.py desenha → o desenho final usa exatamente esta coreografia);
  • a posição da cabeça da marreta e o HITBOX dos ticks ativos (retângulo em volta da cabeça de ferro);
  • o deslocamento do corpo (raiz) e os eventos de efeito/som.
Saída: fichas em art/out/personagens/coreografia/ (boneco simples do mesmo esqueleto, 1 desenho por tick).

Uso: python3 art/src/personagens/coreografia.py            → todas as fichas
     python3 art/src/personagens/coreografia.py dados      → só confere chaves × tempos e alcance das mãos
"""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import anima as A  # noqa: E402
import capivara as C  # noqa: E402
import combate as K  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

ROOT = C.ROOT
GJ = json.load(open(os.path.join(ROOT, "data/golpes.json"), encoding="utf-8"))
G = GJ["golpes"]
OUT = os.path.join(ROOT, "art/out/personagens/coreografia")
P = C.POSES

# ---------------------------------------------------------------- poses-chave (reaproveita o estudo de combate.py)
GUARDA = dict(K.GUARDA)
TOPO = dict(A.TOPO, face="normal")
CAI = dict(A.CAI)

G1A_OVER = dict(K.G1A_HIT, lean=27, sq=0.93, tool=(41, -29, -3))
G1B_OVER = dict(K.G1B_HIT, lean=24, sq=0.86, tool=(26, -31, 55))
GUARDA_380 = dict(K.GUARDA, tool=(16, -36, 380))      # mesma guarda, ângulo contínuo depois do arco por cima
CAMBALEIA = dict(K.HV_CAMBALEIA, tool=(16, -38, 390))
VOLTA_P = {"lean": 12, "sq": 0.97, "dy": 1, "tool": (21, -32, 390), "feet": [(-12, 0, 6), (14, 0, 0)], "face": "normal"}
G2_MID = {"lean": 18, "dx": 8, "sq": 0.97, "head": -10, "tool": (34, -38, -12), "feet": [(-14, 0, 15), (19, 0, 0)],
          "face": "grito", "ear": -20}
G2_END = {"lean": 10, "dx": 8, "tool": (24, -48, -46), "feet": [(-13, 0, 10), (17, 0, 0)], "face": "esforco", "ear": -10}
# ---------------------------------------------------------------- refino 3 do piloto (2026-12-14): um desenho por tick
# Cutucão, Batida e Revés ganham uma chave em CADA tick do preparo, do ativo e da segura (antes: 2 ou 3 chaves e
# interpolação reta, com todas as juntas virando juntas no mesmo tick). Regras do desenho:
#  • antecipação com arco (a marreta sobe/desce por fora, não em linha reta);
#  • quebra das juntas em sequência: no último tick do preparo o QUADRIL já foi para a frente e o PEITO ainda está
#    para trás (curva negativa); no acerto o peito chega e a CABEÇA fica para trás; a cabeça alcança depois;
#  • ombro e pescoço se mexem (ombro avança no acerto, recolhe no preparo); no Revés a mão de trás solta a marreta
#    e abre para trás (contrapeso) e o corpo dá a volta de verdade (flip = cos do giro, recorte de papel virando).
# A marreta dos ticks que viram caixa de acerto (último do preparo + ativos) é a MESMA de antes.
def _q(lean, dx, dy, sq, curva, hang, tool, feet, face="esforco", ear=0.0, **kw):
    """Pose pelo ângulo final da cabeça (hang = lean + curva + head): fica fácil escrever a cabeça que atrasa."""
    p = {"lean": lean, "dx": dx, "dy": dy, "sq": sq, "curva": curva, "head": hang - lean - curva, "tool": tool,
         "feet": feet, "face": face, "ear": ear}
    p.update(kw)
    return p


PE_G = [(-10, 0, 5), (12, 0, 0)]
CU = [  # Cutucão — recolhe, carrega, o quadril sai na frente, estocada esticada, o peito e a cabeça chegam depois
    _q(4, -2, 2, 1.02, -5, 2, (9, -35, 10), PE_G, ear=8, pescoco=(-1, 0.5)),
    _q(-8, -5, 5, 1.06, -16, -14, (2, -33, 0), [(-12, 0, 0), (11, 0, 0)], ear=14, ombro=(-4, 0), pescoco=(-3, 1)),
    _q(12, 4, 6, 1.02, -36, -16, K.G1A_PREP["tool"], [(-12, 0, 8), (19, 0, 0)], ear=16, ombro=(-5, 0), pescoco=(-3, 1)),
    _q(26, 8, 4, 0.82, 2, 2, K.G1A_HIT["tool"], [(-15, 0, 18), (23, 0, 0)], "grito", -24, helmet_dy=1, ombro=(5, 1),
       pescoco=(3, 0)),
    _q(28, 8, 5, 0.9, 14, 22, G1A_OVER["tool"], [(-15, 0, 18), (23, 0, 0)], "grito", -8, helmet_dy=1, ombro=(4, 1),
       pescoco=(2, 0)),
    _q(22, 6, 4, 0.95, 12, 16, K.G1A_FOLLOW["tool"], [(-13, 0, 18), (21, 0, 0)], ear=6, ombro=(2, 0), pescoco=(1, 0)),
    _q(19, 5, 3, 0.97, 8, 14, (33, -29, 9), [(-13, 0, 16), (20, 0, 0)], ear=8, ombro=(1, 0)),
    _q(17, 4, 3, 0.98, 4, 12, (31, -30, 11), [(-13, 0, 14), (19, 0, 0)], ear=4),
]
CU_9 = _q(11, 2, 1, 1.01, -3, 9, (22, -34, 17), [(-11, 0, 6), (14, 0, 0)], ear=2)
BA = [  # Batida — a marreta sobe pela frente num arco, passa por cima da cabeça, o corpo arqueia e desce esmagando
    _q(12, 0, 1, 1.03, -6, -2, (26, -48, -45), [(-11, 0, 5), (13, 0, 0)], ear=10, ombro=(1, -2)),
    _q(-4, -2, -2, 1.1, -18, -20, (7, -55, -95), [(-12, 0, 0), (11, 0, 0)], ear=18, tool_back=True, ombro=(-1, -3),
       pescoco=(-1, -1)),
    _q(10, 3, 3, 1.06, -38, -26, K.G1B_PREP["tool"], [(-12, 0, 6), (17, 0, 0)], ear=20, tool_back=True, ombro=(-2, -3),
       pescoco=(-2, 0)),
    _q(22, 5, 5, 0.8, 4, 6, K.G1B_HIT["tool"], [(-14, 0, 12), (20, 0, 0)], "grito", -22, helmet_dy=2, ombro=(3, 2),
       pescoco=(2, 1)),
    _q(25, 6, 6, 0.85, 14, 22, G1B_OVER["tool"], [(-14, 0, 12), (20, 0, 0)], "grito", -6, helmet_dy=1, ombro=(3, 2),
       pescoco=(1, 1)),
    _q(21, 5, 5, 0.89, 14, 22, K.G1B_FOLLOW["tool"], [(-14, 0, 12), (20, 0, 0)], ear=6, ombro=(2, 1)),
    _q(18, 4, 4, 0.93, 9, 18, (23, -32, 44), [(-13, 0, 10), (19, 0, 0)], ear=8, ombro=(1, 0)),
    _q(15, 3, 3, 0.96, 4, 14, (22, -33, 38), [(-13, 0, 8), (18, 0, 0)], ear=4),
]
BA_9 = _q(10, 1, 1, 1.01, -3, 8, (19, -35, 28), [(-11, 0, 6), (14, 0, 0)], ear=2)
# Revés — tira a marreta do chão, leva por baixo para trás, torce; o quadril sai na frente e a varrida vai com UMA mão
# (a de trás abre para trás); a marreta segue subindo e o corpo gira uma volta inteira com ela esticada.
TRAS = (-6, -32)            # mão de trás solta: abre para trás e para baixo (contrapeso)
RV = [
    _q(12, 3, 4, 0.96, 4, 10, (16, -46, 88), [(-13, 0, 10), (18, 0, 0)], ear=4, ombro=(2, 1)),
    _q(2, 0, 3, 1.0, -8, -2, (6, -44, 128), [(-13, 0, 0), (15, 0, 0)], ear=12, tool_back=True, ombro=(-3, 0)),
    _q(-10, -3, 4, 1.04, -20, -18, (-6, -42, 156), [(-14, 0, -5), (12, 0, 0)], ear=16, tool_back=True, ombro=(-4, -1),
       pescoco=(-2, 0)),
    _q(8, 3, 5, 1.0, -38, -20, K.G2_PREP["tool"], [(-13, 0, 0), (17, 0, 0)], ear=18, tool_back=True, ombro=(-5, -1),
       pescoco=(-2, 0)),
    _q(18, 7, 3, 0.86, 2, 2, K.G2_HIT["tool"], [(-14, 0, 15), (20, 0, 0)], "grito", -20, free="b", hand_free=TRAS,
       ombro=(5, 0), pescoco=(2, 0)),
    _q(22, 8, 3, 0.9, 12, 14, G2_MID["tool"], [(-14, 0, 15), (20, 0, 0)], "grito", -8, free="b", hand_free=(-1, -47),
       ombro=(5, -1), pescoco=(1, 0)),
    _q(16, 8, 2, 0.95, 14, 20, G2_END["tool"], [(-13, 0, 10), (17, 0, 0)], ear=4, free="b", hand_free=(-1, -55),
       ombro=(3, -2)),
]
# o giro: ângulo do corpo por tick depois do ativo (0 = de frente para o rival); flip = cos (recorte de papel virando)
RV_GIRO = [20, 55, 100, 150, 200, 245, 285, 320, 342, 355, 360, 360]          # ticks 7..18
RV_FERRO = [(24, -52, -56), (26, -48, -34), (27, -46, -20), (26, -44, -14), (26, -44, -12), (26, -44, -12),
            (26, -44, -12), (25, -42, -6), (22, -40, 6), (18, -38, 14), (17, -37, 18), (16, -36, 20)]
RV_CORPO = [  # lean, dx, dy, sq, curva, hang (o corpo inclina para trás contra a marreta e cai no peso no fim)
    (10, 6, 1, 1.03, 10, 18), (4, 3, 0, 1.05, 4, 10), (0, 1, 0, 1.04, 0, 4), (-2, 0, 0, 1.03, -2, 0),
    (-2, 0, 0, 1.03, -2, 0), (-1, 0, 0, 1.03, -2, 0), (1, 0, 1, 1.02, -1, 2), (4, 1, 1, 1.0, 0, 4),
    (8, 2, 2, 0.96, 2, 8), (12, 2, 3, 0.93, 4, 12), (10, 1, 1, 1.01, 1, 10), (8, 0, 0, 1.0, 0, 8)]
# Giro SEM estreitar (pedido do usuário, 2026-12-14): o corpo tem sempre a largura inteira e vira de lado de uma vez
# (flip = ±1) quando o giro passa de 90° e de 270°; quem mostra a volta é a marreta esticada, vista em perspectiva:
# encurta quando aponta para a câmera (tool_sx = |cos|) e passa para trás do corpo quando aponta para o fundo.
for i, (th, ferro, (le, dx_, dy_, sq_, cu, ha)) in enumerate(zip(RV_GIRO, RV_FERRO, RV_CORPO)):
    c, s_ = math.cos(math.radians(th)), math.sin(math.radians(th))
    k = max(0.35, abs(c))
    pes = [(-11, 0, 0), (12, 0, 0)] if i >= 8 else [(-8, 0, 0), (9, 0, 0)]     # base fechada enquanto gira
    p = _q(le, dx_, dy_, sq_, cu, ha, (ferro[0] * k, ferro[1], ferro[2]), pes, "normal" if i >= 9 else "esforco",
           12 if 2 <= i <= 6 else 0, flip=1.0 if c >= 0 else -1.0, tool_sx=round(k, 3), giro=th,
           tool_back=s_ < -0.3)
    if i < 2:
        p.update(free="b", hand_free=[(-10, -52), (-10, -44)][i])
    RV.append(p)
DESENHADOS = ("cutucao", "batida", "reves")

UP_MID = {"lean": 2, "sq": 1.06, "tool": (20, -46, -30), "feet": [(-11, 0, 5), (12, 0, 0)], "face": "grito", "ear": -10}
UP_LAND = {"sq": 0.86, "dy": 4, "lean": 6, "tool": (0, -52, -118), "tool_back": True, "feet": [(-11, 0, 0), (12, 0, 0)],
           "face": "esforco"}
RAS_PREP = {"lean": -2, "sq": 0.84, "dy": 6, "dx": -2, "tool": (-10, -20, 188), "tool_back": True,
            "feet": [(-13, 0, 0), (10, 0, 0)], "face": "esforco", "ear": 16}
RAS_HIT = {"lean": 34, "sq": 0.80, "dy": 9, "dx": 5, "head": -16, "tool": (24, -15, 6), "feet": [(-15, 0, 10), (22, 0, -6)],
           "face": "grito", "ear": -20}
RAS_OVER = dict(RAS_HIT, tool=(29, -14, 12), lean=36)
RAS_FOLLOW = dict(RAS_HIT, tool=(30, -14, 15), lean=32, sq=0.84, face="esforco")
RUN_PREP = {"lean": 24, "sq": 0.92, "dy": 3, "tool": (22, -30, -8), "feet": [(-14, -2, 30), (12, 0, -5)], "face": "esforco",
            "ear": -20}
SPIN_C = (0, -44)
RODA_PREP = {"lean": -10, "sq": 0.9, "tool": (-8, -46, 200), "tool_back": True, "feet": [(-8, -8, 10), (8, -10, -10)],
             "face": "esforco", "ear": 20, "spin_c": SPIN_C}
RODA_A = {"lean": 4, "sq": 1.0, "tool": (31, -42, 0), "feet": [(-9, -8, 10), (9, -10, -10)], "face": "grito", "ear": -20,
          "spin_c": SPIN_C}
RODA_END = dict(RODA_A, tool=(32, -40, 8), face="esforco")
DN_MID = {"lean": 8, "sq": 0.95, "tool": (26, -46, 30), "feet": [(-12, -10, 30), (2, -12, 20)], "face": "grito", "ear": -20}
DN_FOLLOW = dict(K.DN_HIT, tool=(10, -28, 106), face="esforco")
PIL_UP = {"lean": -6, "sq": 1.06, "tool": (-2, -62, -100), "tool_back": True, "feet": [(-8, -10, 20), (8, -12, -20)],
          "face": "esforco", "ear": -20}
PIL_TOP = dict(PIL_UP, face="brilho", sq=1.1, lean=-10, tool=(-6, -60, -120))
PIL_DOWN = {"lean": 10, "sq": 1.12, "tool": (14, -34, 98), "feet": [(-6, 0, 10), (6, 0, -10)], "face": "grito", "ear": -30,
            "helmet_dy": -4}
PIL_LAND = {"lean": 18, "sq": 0.78, "dy": 8, "tool": (22, -36, 90), "feet": [(-15, 0, 0), (16, 0, 0)], "face": "grito", "ear": 20}
PIL_OK = {"lean": 14, "sq": 0.9, "dy": 4, "tool": (24, -38, 80), "feet": [(-14, 0, 0), (15, 0, 0)], "face": "satisfeito"}


def sp(pose, ang):
    return dict(pose, spin=ang)


# ---------------------------------------------------------------- coreografia: (tick, pose, curva para chegar)
# tick -1 = pose em que o golpe começa (guarda); a primeira chave visível é o 1º tick do preparo.
# Letras: A antecipação · C contato · S segura · V volta à guarda.
CHAVES = {
    "cutucao": ([(-1, GUARDA, "")] + [(t, CU[t], "io", {2: "A", 3: "C", 5: "S"}.get(t, "")) for t in range(8)]
                + [(9, CU_9, "io"), (12, GUARDA, "io", "V")]),
    "batida": ([(-1, GUARDA, "")] + [(t, BA[t], "io", {2: "A", 3: "C", 5: "S"}.get(t, "")) for t in range(8)]
               + [(9, BA_9, "io"), (12, GUARDA, "io", "V")]),
    "reves": ([(-1, GUARDA, "")] + [(t, RV[t], "io", {3: "A", 4: "C", 7: "S"}.get(t, "")) for t in range(19)]
              + [(19, GUARDA, "io", "V")]),
    "gancho": [(-1, GUARDA, ""), (3, K.UP_PREP, "out", "A"), (4, UP_MID, "lin", "C"), (5, K.UP_HIT, "lin"),
               (6, dict(K.UP_HIT, air=-15, sq=1.2, tool=(-6, -64, -110)), "out"), (7, K.UP_FOLLOW, "out", "S"),
               (9, dict(K.UP_FOLLOW, air=-10, sq=1.06), "io"), (12, UP_LAND, "in"), (18, GUARDA, "io", "V")],
    "rasteira": [(-1, GUARDA, ""), (2, RAS_PREP, "out", "A"), (3, RAS_HIT, "lin", "C"), (4, RAS_OVER, "out"),
                 (5, dict(RAS_OVER, tool=(30, -14, 15)), "lin"), (6, RAS_FOLLOW, "out", "S"),
                 (7, dict(RAS_FOLLOW, sq=0.88), "io"), (15, GUARDA, "io", "V")],
    "ariete": [(-1, P["corre_contato"], ""), (2, RUN_PREP, "out", "A"), (3, K.RUN_HIT, "lin", "C"),
               (8, dict(K.RUN_HIT, lean=30), "lin"), (11, K.RUN_SLIDE, "out", "S"), (16, dict(K.RUN_SLIDE, sq=0.97), "io"),
               (21, GUARDA, "io", "V")],
    "roda": [(-1, sp(TOPO, 0), ""), (2, sp(RODA_PREP, -20), "out", "A"), (3, sp(RODA_A, 0), "lin", "C"),
             (4, sp(RODA_A, 90), "lin"), (5, sp(RODA_A, 180), "lin"), (6, sp(RODA_A, 270), "lin"),
             (7, sp(RODA_END, 360), "out", "S"), (8, sp(dict(RODA_END, lean=8), 360), "io"), (15, sp(TOPO, 360), "io", "V")],
    "meteoro": [(-1, TOPO, ""), (4, K.DN_PREP, "out", "A"), (5, DN_MID, "lin", "C"), (6, K.DN_HIT, "lin"),
                (8, dict(K.DN_HIT, tool=(10, -28, 104), sq=0.9), "out"), (9, DN_FOLLOW, "out", "S"),
                (11, dict(DN_FOLLOW, lean=14), "io"), (20, CAI, "io", "V")],
    "marretada": [(-1, GUARDA, ""), (4, K.HV_ANT, "out", "A"), (10, K.HV_UP, "io"), (14, K.HV_HOLD, "out"),
                  (18, dict(K.HV_HOLD, sq=1.15, lean=-17), "io"), (19, K.HV_BRILHO, "lin"),
                  (22, dict(K.HV_BRILHO, lean=-19, sq=1.17), "io"), (23, K.HV_OVER, "in"), (24, K.HV_HIT, "lin", "C"),
                  (25, dict(K.HV_HIT, sq=0.82, dy=7), "out"), (27, K.HV_HIT, "io"), (28, K.HV_OK, "out", "S"),
                  (33, dict(K.HV_OK, lean=12, sq=0.98), "io"), (37, VOLTA_P, "io"), (42, GUARDA_380, "io", "V")],
    "emenda": [(-1, K.G1B_FOLLOW, ""), (2, dict(K.HV_UP, face="segura"), "out", "A"), (5, K.HV_HOLD, "out"),
               (6, K.HV_BRILHO, "lin"), (7, K.HV_OVER, "in"), (8, K.HV_HIT, "lin", "C"),
               (9, dict(K.HV_HIT, sq=0.82, dy=7), "out"), (11, K.HV_HIT, "io"), (12, K.HV_OK, "out", "S"),
               (17, dict(K.HV_OK, lean=12, sq=0.98), "io"), (21, VOLTA_P, "io"), (26, GUARDA_380, "io", "V")],
    "pilao": [(-1, TOPO, ""), (3, PIL_UP, "out", "A"), (7, PIL_TOP, "io"), (8, PIL_DOWN, "lin", "C"),
              (15, PIL_DOWN, "lin"), (16, PIL_LAND, "lin"), (19, dict(PIL_LAND, sq=0.84), "out", "S"),
              (24, PIL_OK, "out"), (34, GUARDA, "io", "V")],
}
# erro da marretada: a marreta afunda, puxa, puxa e sai de uma vez (volta_erro = 30 t)
ERRO_MARRETADA = [(28, K.HV_PRESO, "out", "S"), (33, dict(K.HV_PRESO, dy=6), "io"), (38, K.HV_PUXA1, "io"),
                  (43, K.HV_PUXA2, "io"), (47, K.HV_PUXA1, "io"), (52, K.HV_SOLTA, "out"), (57, CAMBALEIA, "io"),
                  (64, GUARDA_380, "io", "V")]
G_ENCOSTA = 88           # corpo a corpo (px): o passo de um golpe para a esta distância do rival à frente, e a caixa de empurrão afasta quem está mais perto (no chão)
EMPURRA_VEL = 4.0        # caixa de empurrão: px por tick (somando os dois)
PILAO_QUEDA = 8          # ticks de queda usados na ficha (cair de ~200 px a 1500 px/s)

# deslocamento da raiz por tick (px; + = para a frente / para baixo), além da física
def raiz(nome, n):
    dx, dy = [0.0] * n, [0.0] * n
    if "avanco" in G[nome]:                                    # passo para a frente (Aríete; e os encadeados alcançam
        for i, v in enumerate(G[nome]["avanco"][:n]):         # quem o golpe anterior fez deslizar)
            dx[i] = float(v)
    elif nome == "cutucao":
        dx[3], dx[4] = 2.0, 1.5
    elif nome == "reves":
        dx[4], dx[5], dx[6] = 3.0, 3.0, 2.0
    elif nome == "rasteira":
        dx[3], dx[4] = 3.0, 2.0
    elif nome in ("marretada", "emenda"):
        c = G[nome]["prep"]
        dx[c - 1], dx[c] = 4.0, 3.0
    elif nome == "pilao":
        dy[0], dy[1], dy[2] = -3.0, -2.0, -1.0                 # sobe um tico e para no ar
        v = G["pilao"]["queda_vel"] / 60.0
        for i in range(8, 8 + PILAO_QUEDA):
            dy[i] = v
    return dx, dy


# efeitos, som e câmera por tick (a ficha mostra; o animatic usa)
EVENTOS = {
    "cutucao": {3: "traço: faixa reta curta · estrela pequena (4 t) · som 'tok' só se acertar", 5: "segura: orelha e braço livre seguem"},
    "batida": {3: "traço: arco curto de cima para baixo · estrela pequena · 'tok'"},
    "reves": {4: "traço: meia-lua horizontal grande (10 t) · estrela média + lascas · 'pá'", 13: "volta girando (corpo dá a volta)"},
    "gancho": {4: "traço: lua crescente de baixo para cima · estrela média · linhas para cima · 'pá'", 6: "pulinho (air −15)",
               12: "pouso: amassa + poeira"},
    "rasteira": {3: "traço: faixa rente ao chão · poeira na frente · estrela pequena · 'tok'"},
    "ariete": {0: "rastro de corrida + linhas de velocidade (todo o ativo)", 3: "estrela média · 'pá'", 9: "desliza freando: poeira"},
    "roda": {3: "traço: DISCO inteiro em volta do corpo (4 t ativos, some em 10 t) · estrela pequena"},
    "meteoro": {4: "olho brilha", 5: "traço: arco para baixo + linhas verticais · estrela · 'pá'"},
    "marretada": {4: "agacha (antecipação curta)", 10: "ergue", 14: "SEGURA tremendo: bochecha cheia, gota de suor",
                  19: "olho BRILHA (estrela no olho) · tremor aumenta", 23: "borrão: o arco inteiro em 2 ticks",
                  24: "PÁ: estrela grande + rachadura + onda · tela treme 6 t · som 'POW' · congela 6",
                  28: "satisfeito (acertou) · ou PRESO (errou: marreta afundada 30 t)"},
    "emenda": {2: "cara de 'segura' num piscar (sem tempo de brilhar muito)", 8: "PÁ igual à Marretada"},
    "pilao": {3: "para no ar, marreta sobe", 7: "olho brilha", 8: "despenca: linhas verticais", 16: "POUSO: onda dos 2 lados (4 t) + poeira + bloco racha · tela treme"},
}

INTENCAO = {
    "cutucao": "enfia a cabeça de ferro para a frente, rápido e curto: abre a sequência",
    "batida": "ergue curto e bate de cima: mantém o alvo preso",
    "reves": "varre na horizontal e dá a volta: fecha a sequência e afasta",
    "gancho": "de baixo para cima, sai do chão: tira quem vem pelo alto e joga para cima",
    "rasteira": "varre rente ao chão: levanta o alvo para o Gancho",
    "ariete": "correndo, marreta deitada na frente: chega de longe e empurra",
    "roda": "gira inteiro no ar com a marreta esticada: troca no ar",
    "meteoro": "ergue atrás e crava embaixo dos pés: derruba quem está embaixo",
    "marretada": "agacha, ergue, SEGURA com cara de esforço, olho brilha e PÁ: o golpe-assinatura",
    "emenda": "a Marretada com o preparo cortado, saindo da Batida: fecha o combo com o pesado",
    "pilao": "para no ar com a marreta no alto e despenca: crava quem está embaixo e racha o chão",
}
NOMES = {"chao": "chão", "ar": "ar", "encolhe": "encolhe", "levantado": "levantado", "lancado": "lançado",
         "cravado": "cravado → quica"}
ORDEM = ["cutucao", "batida", "reves", "gancho", "rasteira", "ariete", "roda", "meteoro", "marretada", "emenda", "pilao"]


# ---------------------------------------------------------------- tempos e quadros
def fases(nome, erro=False):
    g = G[nome]
    if nome == "pilao":
        return [("prep", g["prep"]), ("ativo", PILAO_QUEDA), ("ativo", g["onda"]["ticks"]), ("volta", g["volta"])]
    v = g.get("volta_erro", g["volta"]) if erro else g["volta"]
    return [("prep", g["prep"]), ("ativo", g["ativo"]), ("segura", g["segura"]), ("volta", v)]


def total(nome, erro=False):
    return sum(n for _, n in fases(nome, erro))


def fase_do_tick(nome, t, erro=False):
    acc = 0
    for f, n in fases(nome, erro):
        if t < acc + n:
            return f
        acc += n
    return "volta"


GIRO_LONGO = {("pilao", 8)}    # giros de propósito maiores que meia-volta (o Pilão desce pela frente)


def chaves(nome, erro=False, fonte=None):
    ks = (fonte or CHAVES)[nome]
    if erro and nome == "marretada":
        ks = [k for k in ks if k[0] <= 27] + (ERRO_MARRETADA if fonte is not None else ERRO_NOVO)
    # ângulo da marreta contínuo: cada chave gira pelo caminho mais curto a partir da anterior
    out, prev = [], None
    for k in ks:
        p = dict(k[1])
        if prev is not None and (nome, k[0]) not in GIRO_LONGO:
            x, y, a = p["tool"]
            while a - prev > 180:
                a -= 360
            while a - prev < -180:
                a += 360
            p["tool"] = (x, y, a)
        prev = p["tool"][2]
        out.append((k[0], p) + tuple(k[2:]))
    return out


def confere(nome):
    """As chaves C e V têm de cair no contato e no fim do golpe dados por golpes.json."""
    g = G[nome]
    ks = chaves(nome)
    marca = {k[3]: k[0] for k in ks if len(k) > 3}
    assert marca["C"] == g["prep"], (nome, "contato", marca["C"], g["prep"])
    assert marca["V"] == total(nome), (nome, "volta", marca["V"], total(nome))
    if nome != "pilao" and g["segura"]:
        assert marca["S"] == g["prep"] + g["ativo"], (nome, "segura", marca["S"])
    if nome == "marretada":
        assert ERRO_MARRETADA[-1][0] == total(nome, True)


DEFP = dict(A.DEF, spin=0.0, flip=1.0, spin_c=SPIN_C, curva=0.0, ombro=(0.0, 0.0), pescoco=(0.0, 0.0), tool_sx=1.0, giro=0.0)


def lerp(a, b, t):
    a = dict(DEFP, **a)
    b = dict(DEFP, **b)
    return A.lerp_pose(a, b, t)


def criticos(nome, erro=False):
    """Ticks cuja pose vira caixa de acerto (cada tick ativo e o anterior, pela passagem do meio)."""
    out, g = set(), G[nome]
    for t in range(total(nome, erro)):
        if fase_do_tick(nome, t, erro) != "ativo":
            continue
        if nome == "pilao" and t >= g["prep"] + PILAO_QUEDA:
            continue
        out.add(t)
        if t > 0 and not (nome == "pilao" and t > g["prep"]):
            out.add(t - 1)
    return out


MARRETA = ("tool", "tool_sx", "air", "spin", "spin_c", "flip")      # o que entra na caixa de acerto (juntas → ferro)


def quadros(nome, erro=False, inicio=None, fonte=None):
    """Uma pose por tick (0 .. total-1) + a pose de chegada (guarda)."""
    out = _quadros(nome, erro, inicio, fonte)
    if fonte is None and nome in CHAVES_C2 and CHAVES_C2[nome] is not CHAVES[nome]:
        velho = _quadros(nome, erro, inicio, CHAVES_C2)              # desenho novo, marreta da C2 nos ticks de acerto
        presa = set(range(28, 52)) if erro and nome == "marretada" else set()   # a marreta presa no chão
        for t in criticos(nome, erro) | presa:
            for k in MARRETA:
                if k in velho[t]:
                    out[t][k] = velho[t][k]
    return out


def _quadros(nome, erro=False, inicio=None, fonte=None):
    ks = list(chaves(nome, erro, fonte))
    if inicio is not None:
        ks[0] = (-1, inicio, "")
    out = []
    n = total(nome, erro)
    for t in range(n + 1):
        for i in range(len(ks) - 1):
            t0, p0 = ks[i][0], ks[i][1]
            t1, p1, cv = ks[i + 1][0], ks[i + 1][1], ks[i + 1][2]
            if t0 <= t <= t1:
                u = (t - t0) / (t1 - t0)
                out.append(lerp(p0, p1, A.ease(u, cv or "io")))
                break
    # tremor da marretada enquanto segura (o corpo nunca para)
    if nome in ("marretada", "emenda"):
        a, b = (14, 23) if nome == "marretada" else (5, 7)
        for t in range(a, b):
            amp = 0.5 + 0.9 * (t - a) / max(1, b - a)
            out[t]["dx"] = out[t].get("dx", 0) + (amp if t % 2 else -amp)
    return out


# ---------------------------------------------------------------- refino 3, todos os golpes (2026-12-14): um desenho por tick
# Mesmo método do Cutucão/Batida/Revés: chave em cada tick do preparo, do ativo e da segura; antecipação com arco;
# quadril sai na frente, peito e cabeça depois; esticado no acerto; passa do ponto e assenta. Onde a chave tem
# tool=None, a marreta (e air/spin) é a da C2 naquele tick; e quadros() SEMPRE recoloca a marreta da C2 nos ticks
# de acerto (criticos), então caixas e combos não mudam mesmo se uma chave nova errar a marreta.
CHAVES_C2 = dict(CHAVES)


def _desenho(nome, keys, fim, letras):
    """keys = [(tick, pose)] → chaves; completa a marreta da C2 onde tool=None; fim = (tick, pose)."""
    velho = _quadros(nome, fonte=CHAVES_C2)
    out = [(-1, CHAVES_C2[nome][0][1], "")]
    for t, p in keys:
        p = dict(p)
        if p.get("tool") is None:
            for k in MARRETA + ("tool_back",):
                if k in velho[t] and p.get(k) is None:
                    p[k] = velho[t][k]
        out.append((t, p, "io", letras.get(t, "")))
    out.append((fim[0], fim[1], "io", "V"))
    return out


_N = None
PE_AR = [(-8, -7, 10), (8, -9, -10)]
NOVAS = {
    # Gancho — agacha enrolado, o quadril sobe primeiro (peito e cabeça ficam), estica no golpe e passa do ponto
    # arqueado; no ar encolhe as pernas, estica para pousar e amassa
    "gancho": _desenho("gancho", [
        (0, _q(14, 1, 5, 0.9, 8, 14, (17, -28, 50), [(-12, 0, 2), (14, 0, 0)], ear=10, ombro=(2, 2), pescoco=(1, 1))),
        (1, _q(22, 2, 9, 0.8, 16, 22, (18, -23, 62), [(-13, 0, 0), (15, 0, 0)], ear=20, ombro=(3, 3), pescoco=(2, 2))),
        (2, _q(24, 2, 10, 0.77, 20, 24, (18, -22, 66), [(-13, 0, 0), (15, 0, 0)], ear=24, ombro=(3, 3), pescoco=(2, 2))),
        (3, _q(10, 1, 4, 0.96, 24, 18, _N, [(-12, 0, 0), (14, 0, -4)], ear=22, ombro=(2, 1), pescoco=(1, 1))),
        (4, _q(-4, 0, -3, 1.2, 4, -14, _N, [(-9, -2, 16), (12, 0, -6)], "grito", -22, ombro=(3, -4), pescoco=(1, -2))),
        (5, _q(-14, 0, 0, 1.26, -8, -34, _N, [(-7, -5, 28), (6, -2, 18)], "grito", -34, helmet_dy=-4, ombro=(0, -5),
               pescoco=(0, -3), look=(0.6, -1.8))),
        (6, _q(-16, 0, 0, 1.2, -14, -40, _N, [(-6, -7, 32), (6, -3, 20)], "grito", -24, helmet_dy=-3, ombro=(0, -4),
               look=(0.6, -1.8))),
        (7, _q(-12, 0, 0, 1.06, -8, -28, (-8, -61, -124), [(-5, -10, 30), (8, -8, 20)], ear=-6, air=-15, tool_back=True)),
        (8, _q(-8, 0, 0, 0.94, 4, -14, (-8, -60, -124), [(-3, -15, 25), (9, -13, 15)], ear=8, air=-13, tool_back=True)),
        (9, _q(-6, 0, 0, 0.92, 8, -8, (-7, -60, -123), [(-4, -15, 20), (9, -13, 10)], ear=14, air=-10, tool_back=True)),
        (10, _q(-2, 0, 0, 1.06, 2, -4, (-6, -58, -122), [(-9, -3, 8), (10, -1, 4)], ear=18, air=-6, tool_back=True)),
        (11, _q(0, 0, 0, 1.12, 0, 0, (-4, -55, -120), [(-10, 0, 2), (11, 0, 0)], ear=22, air=-2, tool_back=True)),
        (12, _q(12, 0, 8, 0.76, 12, 12, (0, -48, -116), [(-12, 0, 0), (13, 0, 0)], ear=-18, helmet_dy=3, tool_back=True)),
        (13, _q(5, 0, 2, 1.06, 2, 4, (2, -50, -104), [(-11, 0, 0), (12, 0, 0)], ear=-8, tool_back=True)),
        (14, _q(7, 0, 1, 0.97, 2, 9, (5, -46, -78), [(-11, 0, 1), (12, 0, 0)], ear=4, tool_back=True)),
        (15, _q(8, 0, 1, 1.02, -1, 9, (9, -42, -45), [(-10, 0, 2), (12, 0, 0)], "normal", 4)),
        (16, _q(9, 0, 0, 0.99, 0, 9, (13, -39, -10), [(-10, 0, 4), (12, 0, 0)], "normal", 0)),
    ], (18, GUARDA), {3: "A", 4: "C", 7: "S"}),
    # Rasteira — sobe antes de descer, a marreta vai para trás rente ao chão, enrola; o quadril dispara, o corpo deita
    # comprido na varrida e a cabeça chega por último; levanta o tronco primeiro e passa do ponto
    "rasteira": _desenho("rasteira", [
        (0, _q(-6, -1, -2, 1.08, -6, -8, (2, -30, 110), [(-11, 0, 2), (11, 0, 0)], ear=8, tool_back=True)),
        (1, _q(-8, -3, 8, 0.82, -14, -4, (-7, -21, 170), [(-14, 0, 0), (11, 0, 0)], ear=18, tool_back=True,
               ombro=(-4, 1))),
        (2, _q(2, 0, 11, 0.78, -24, -6, _N, [(-15, 0, 4), (15, 0, 0)], ear=24, ombro=(-5, 1), pescoco=(-2, 1))),
        (3, _q(40, 8, 10, 0.72, 2, 8, _N, [(-17, 0, 12), (26, 0, -8)], "grito", -26, ombro=(7, 2), pescoco=(4, 1))),
        (4, _q(42, 8, 10, 0.74, 12, 22, _N, [(-17, 0, 12), (26, 0, -8)], "grito", -14, ombro=(6, 2), pescoco=(3, 1))),
        (5, _q(40, 7, 10, 0.78, 14, 26, _N, [(-17, 0, 12), (25, 0, -8)], "grito", -2, ombro=(5, 1))),
        (6, _q(35, 6, 9, 0.84, 10, 22, (30, -14, 15), [(-16, 0, 10), (23, 0, -6)], ear=10, ombro=(3, 1))),
        (7, _q(32, 5, 8, 0.88, 6, 18, (30, -14, 15), [(-15, 0, 10), (22, 0, -6)], ear=8)),
        (9, _q(22, 3, 5, 0.94, -8, 6, (27, -19, 16), [(-13, 0, 8), (19, 0, -4)], ear=4)),
        (11, _q(11, 1, 1, 1.04, -4, 6, (21, -28, 18), [(-11, 0, 6), (15, 0, -2)], "normal", 2)),
        (13, _q(8, 0, 0, 0.99, 1, 9, (17, -34, 19), [(-10, 0, 5), (12, 0, 0)], "normal", 0)),
    ], (15, GUARDA), {2: "A", 3: "C", 6: "S"}),
    # Aríete — encolhe para trás com a marreta na barriga, o quadril mergulha (peito fica), estica comprido e corre
    # quicando; freia arqueado para trás e a cabeça passa do ponto para a frente
    "ariete": _desenho("ariete", [
        (0, _q(10, -2, 3, 0.92, -10, 0, (19, -33, -30), [(-14, -2, 29), (13, 0, -8)], ear=-8, ombro=(-3, 0))),
        (1, _q(4, -4, 6, 0.84, -18, -10, (18, -31, -14), [(-15, -2, 30), (11, 0, -5)], ear=-14, ombro=(-2, 0))),
        (2, _q(26, 2, 4, 0.9, -20, -6, _N, [(-15, -2, 30), (14, 0, -5)], ear=-20, ombro=(-4, 0))),
        (3, _q(38, 8, 2, 0.84, 4, 16, _N, [(-21, -2, 44), (17, 0, -10)], "grito", -36, ombro=(6, 1), pescoco=(3, 0))),
        (4, _q(36, 7, -1, 0.98, 8, 22, _N, [(-19, -2, 40), (16, 0, -10)], "grito", -26, ombro=(5, 1), pescoco=(2, 0))),
        (5, _q(34, 6, 4, 0.86, 4, 24, _N, [(-12, -4, 30), (18, 0, -10)], "grito", -36, ombro=(5, 2), pescoco=(2, 1))),
        (6, _q(34, 6, -1, 0.98, 8, 20, _N, [(-19, -2, 40), (16, 0, -10)], "grito", -26, ombro=(5, 1), pescoco=(2, 0))),
        (7, _q(32, 6, 4, 0.86, 4, 24, _N, [(-12, -4, 30), (18, 0, -10)], "grito", -36, ombro=(5, 2), pescoco=(2, 1))),
        (8, _q(30, 6, -1, 0.98, 6, 20, _N, [(-19, -2, 40), (16, 0, -10)], "grito", -26, ombro=(4, 1), pescoco=(1, 0))),
        (9, _q(4, 6, 5, 0.86, -14, -6, (28, -29, 8), [(-9, -1, 12), (21, 0, -18)], ear=16, ombro=(-2, 0))),
        (10, _q(2, 5, 4, 0.9, -14, -8, (25, -31, 12), [(-7, 0, 1), (20, 0, -18)], ear=26)),
        (11, _q(8, 5, 2, 0.96, -4, 10, (27, -30, 12), [(-7, 0, 0), (19, 0, -18)], ear=20)),
        (12, _q(12, 5, 2, 0.98, 4, 14, (27, -29, 12), [(-7, 0, 0), (19, 0, -18)], ear=6)),
        (14, _q(9, 5, 2, 0.97, 0, 8, (27, -29, 12), [(-7, 0, 0), (19, 0, -18)], ear=0)),
        (16, _q(8, 5, 1, 0.98, -1, 8, (26, -30, 13), [(-7, 0, 0), (19, 0, -18)], ear=0)),
        (19, _q(8, 2, 0.5, 0.99, 0, 8, (20, -34, 17), [(-9, 0, 3), (14, 0, -6)], "normal", 0)),
    ], (21, GUARDA), {2: "A", 3: "C", 11: "S"}),
    # Roda — enrola para trás virando bola, o quadril puxa o giro, estica no golpe e encolhe girando; abre as pernas
    # e assenta no ar
    "roda": _desenho("roda", [
        (0, _q(-8, 0, 0, 0.88, -8, -6, (-4, -47, -150), [(-5, -12, 25), (7, -13, -5)], ear=18, spin=-16,
               tool_back=True, spin_c=SPIN_C)),
        (1, _q(-14, 0, 0, 0.8, -16, -14, (-7, -46, -158), [(-3, -16, 30), (5, -17, 0)], ear=24, spin=-26,
               tool_back=True, spin_c=SPIN_C, ombro=(-4, 0))),
        (2, _q(-6, 0, 0, 0.82, -20, -16, _N, [(-3, -16, 30), (5, -17, 0)], ear=26, ombro=(-4, 0))),
        (3, _q(8, 0, 0, 0.96, 6, 2, _N, [(-12, -4, 10), (10, -7, -12)], "grito", -24, ombro=(6, 0), pescoco=(3, 0))),
        (4, _q(8, 0, 0, 0.84, 14, 10, _N, [(-4, -14, 30), (6, -15, 10)], "grito", -28, ombro=(4, 0))),
        (5, _q(8, 0, 0, 0.82, 16, 12, _N, [(-3, -15, 30), (5, -16, 10)], "grito", -28, ombro=(4, 0))),
        (6, _q(6, 0, 0, 0.86, 10, 8, _N, [(-6, -12, 20), (7, -13, 0)], "grito", -20, ombro=(3, 0))),
        (7, _q(8, 0, 0, 1.04, 8, 12, (32, -40, 8), [(-11, -4, 6), (10, -6, -12)], ear=8, spin=360, spin_c=SPIN_C)),
        (8, _q(9, 0, 0, 1.06, 4, 10, (31, -40, 4), [(-11, -5, 8), (10, -7, -10)], ear=16, spin=360, spin_c=SPIN_C)),
        (10, _q(6, 0, 0, 0.98, 2, 6, (26, -43, -20), PE_AR, ear=10, spin=360, spin_c=SPIN_C)),
        (12, _q(4, 0, 0, 0.99, 0, 4, (16, -45, -68), PE_AR, "normal", 4, spin=360, spin_c=SPIN_C, tool_back=True)),
    ], (15, sp(TOPO, 360)), {2: "A", 3: "C", 7: "S"}),
    # Meteoro — ergue atrás e estica para cima (pernas encolhidas), segura o brilho, o quadril vira primeiro com o peito
    # ainda para trás, a marreta crava embaixo com as pernas esticadas e o corpo passa do ponto enrolado
    "meteoro": _desenho("meteoro", [
        (0, _q(-6, 0, 0, 1.04, -6, -8, (2, -53, -118), [(-6, -10, 22), (7, -12, 0)], ear=10, tool_back=True)),
        (1, _q(-12, 0, 0, 1.1, -14, -18, (-1, -56, -125), [(-4, -14, 28), (6, -16, 5)], "brilho", 18, tool_back=True,
               ombro=(-2, -3))),
        (2, _q(-16, 0, 0, 1.14, -22, -26, (-3, -57, -130), [(-4, -15, 30), (6, -17, 5)], "brilho", 24, tool_back=True,
               ombro=(-2, -3))),
        (3, _q(-16, 0, 0, 1.14, -24, -28, (-4, -56, -131), [(-4, -15, 30), (6, -17, 5)], "brilho", 24, tool_back=True,
               ombro=(-2, -3))),
        (4, _q(0, 0, 0, 1.06, -28, -24, _N, [(-8, -8, 25), (6, -12, 10)], "brilho", 26, ombro=(-2, -1))),
        (5, _q(14, 0, 0, 1.12, 4, -4, _N, [(-11, -2, 25), (4, -4, 30)], "grito", -18, ombro=(5, 0), pescoco=(2, 0))),
        (6, _q(22, 0, 0, 0.84, 18, 20, _N, [(-15, -12, 45), (-5, -15, 35)], "grito", -32, helmet_dy=-5, ombro=(3, 2))),
        (7, _q(22, 0, 0, 0.84, 22, 28, _N, [(-15, -12, 45), (-5, -15, 35)], "grito", -24, helmet_dy=-3, ombro=(3, 2))),
        (8, _q(20, 0, 0, 0.88, 18, 26, _N, [(-15, -12, 45), (-5, -15, 35)], "grito", -14, helmet_dy=-2, ombro=(2, 1))),
        (9, _q(18, 0, 0, 0.92, 12, 22, (10, -28, 106), [(-15, -12, 45), (-5, -15, 35)], ear=-8)),
        (10, _q(16, 0, 0, 0.93, 8, 18, (10, -28, 106), [(-15, -12, 45), (-5, -15, 35)], ear=2)),
        (11, _q(14, 0, 0, 0.94, 4, 14, (10, -28, 106), [(-15, -12, 43), (-4, -15, 35)], ear=8)),
        (14, _q(5, 0, 0, 0.98, -6, 6, (7, -35, 140), [(-14, -10, 28), (-1, -13, 32)], ear=10)),
        (17, _q(-4, 0, 0, 1.02, -6, 0, (1, -47, 199), [(-11, -8, -3), (7, -11, 28)], "normal", 6, tool_back=True)),
    ], (20, CAI), {4: "A", 5: "C", 9: "S"}),
}
CHAVES.update(NOVAS)
DESENHADOS = ("cutucao", "batida", "reves") + tuple(NOVAS)
# Pesados. Marretada — agacha fundo, o quadril empurra para cima primeiro (peito e cabeça vêm depois), a marreta sobe
# por último e passa do ponto; SEGURA respirando e arqueando cada vez mais (arco puxado); no golpe o quadril vai na
# frente esticado, o peito e a cabeça chegam depois e o corpo amassa passando do ponto; levanta o tronco antes da cabeça
_PE_HV = [(-14, 0, 0), (13, 0, 0)]
_PE_PA = [(-15, 0, 16), (16, 0, 0)]


_BAMBA = [0.0, 1.0, -0.6, 0.8, -1.0, 0.5, -0.8, 1.0, -0.4, 0.9]      # a marreta bamba no alto (irregular)


def _bamba(i, forca=1.0):
    """Marreta no alto balançando com o peso (fora dos ticks de acerto: não mexe em caixa)."""
    w = _BAMBA[i % len(_BAMBA)] * forca
    return (-8 + 0.8 * w, -54 + 0.6 * abs(w), -145 + 5 * w)


def _segura(t0, n, lean0, sq0):
    """Ticks da segura: respira, os joelhos cedem com o peso, a marreta balança, a cabeça treme e o corpo arqueia
    um pouco mais a cada tick (arco puxado)."""
    out = []
    for i in range(n):
        lean = lean0 - 0.35 * i
        sq = sq0 + (0.018 if i % 2 else 0.0)
        cede = 1.6 if i % 2 else 0.0
        out.append((t0 + i, _q(lean, 0, -0.5 + cede, sq, -12 - 0.4 * i, lean - 14 - 0.4 * i + (1.8 if i % 2 else -1.8),
                               _bamba(i), _PE_HV, "segura", -30 - (i % 2) * 4, tool_back=True,
                               ombro=(0, 1.2 * cede / 1.6))))
    return out


def _paa(t0, crit=True):
    """Do chicote ao amasso (o mesmo PÁ da Marretada e da Emenda): t0 = tick antes do contato."""
    return [
        (t0, _q(10, 2, -3, 1.2, -14, -8, _N, [(-15, 0, 6), (15, 0, 0)], "grito", -26, ombro=(2, -4))),
        (t0 + 1, _q(28, 3, 6, 0.82, 14, 30, _N, _PE_PA, "grito", 20, helmet_dy=3, ombro=(5, 3), pescoco=(3, 2))),
        (t0 + 2, _q(30, 3, 8, 0.78, 16, 34, _N, _PE_PA, "grito", 26, helmet_dy=4, ombro=(5, 3), pescoco=(3, 2))),
        (t0 + 3, _q(28, 3, 7, 0.82, 13, 31, _N, _PE_PA, "grito", 22, helmet_dy=2, ombro=(4, 2))),
        (t0 + 4, _q(27, 2, 6, 0.86, 10, 30, _N, _PE_PA, "grito", 14, ombro=(3, 1))),
        (t0 + 5, _q(18, 1, 2, 1.02, 2, 16, (24, -30, 38), [(-14, 0, 10), (15, 0, 0)], "satisfeito", 4)),
        (t0 + 6, _q(16, 1, 2, 0.97, 2, 18, (24, -30, 38), [(-14, 0, 10), (15, 0, 0)], "satisfeito", 0)),
        (t0 + 8, _q(14, 0, 2, 0.97, 0, 14, (24, -30, 38), [(-14, 0, 10), (15, 0, 0)], "satisfeito", -2)),
        (t0 + 10, _q(12, 0, 2, 0.98, 0, 12, (24, -30, 38), [(-14, 0, 10), (15, 0, 0)], "satisfeito", 0)),
        (t0 + 12, _q(10, 0, 1, 0.98, -4, 4, (22, -31, 34), [(-13, 0, 8), (14, 0, 0)], "normal", 0)),
        (t0 + 14, _q(12, 0, 1, 0.97, 0, 11, (21, -32, 30), [(-12, 0, 6), (14, 0, 0)], "normal", 0)),
        (t0 + 17, _q(9, 0, 0, 0.99, 0, 9, (18, -34, 24), [(-11, 0, 5), (13, 0, 0)], "normal", 0)),
    ]


PESADOS = {
    "marretada": _desenho("marretada", [
        (0, _q(10, 0, 2, 0.93, 2, 12, (18, -32, 36), [(-11, 0, 3), (12, 0, 0)], ear=6)),
        (1, _q(14, 0, 4, 0.88, 6, 18, (19, -30, 44), [(-12, 0, 1), (12, 0, 0)], ear=10)),
        (2, _q(17, 0, 6, 0.83, 10, 24, (20, -28, 50), [(-13, 0, 0), (13, 0, 0)], ear=14, ombro=(2, 2))),
        (3, _q(18, 0, 7, 0.8, 13, 27, (20, -27, 53), [(-13, 0, 0), (13, 0, 0)], ear=18, ombro=(2, 2), pescoco=(1, 1))),
        (4, _q(17, 0, 7, 0.81, 15, 28, (20, -28, 52), [(-13, 0, 0), (13, 0, 0)], ear=20, ombro=(2, 2), pescoco=(1, 1))),
        (5, _q(8, 0, 3, 0.95, 17, 22, (19, -33, 30), [(-13, 0, 0), (13, 0, 0)], ear=16, ombro=(1, 1))),
        (6, _q(2, 0, 1, 1.05, 8, 10, (14, -40, 0), [(-12, 0, 0), (12, 0, 0)], ear=4)),
        (7, _q(-2, 0, 0, 1.1, 0, 0, (8, -46, -35), [(-12, 0, 0), (12, 0, 0)], ear=-6, tool_back=True)),
        (8, _q(-6, 0, -1, 1.15, -6, -10, (3, -52, -70), [(-12, 0, 0), (11, 0, 0)], ear=-12, tool_back=True,
               ombro=(0, -3))),
        (9, _q(-8, 0, -1, 1.17, -8, -14, (0, -57, -95), [(-12, 0, 0), (11, 0, 0)], ear=-16, tool_back=True,
               ombro=(0, -3), helmet_dy=-2)),
        (10, _q(-10, 0, -1, 1.15, -8, -16, (-2, -60, -108), [(-12, 0, 0), (11, 0, 0)], ear=-20, tool_back=True,
                helmet_dy=-2)),
        (11, _q(-12, 0, -1, 1.12, -10, -20, (-5, -58, -125), [(-13, 0, 0), (12, 0, 0)], ear=-24, tool_back=True)),
        (12, _q(-14, 0, 0, 1.09, -12, -24, (-7, -55, -138), _PE_HV, "segura", -28, tool_back=True)),
    ] + _segura(13, 6, -15, 1.11) + [
        (19, _q(-18, 0, -1, 1.17, -14, -32, _bamba(6, 1.2), _PE_HV, "brilho", -32, tool_back=True, helmet_dy=-2)),
        (20, _q(-19, 0, 0.6, 1.16, -15, -36, _bamba(7, 1.2), _PE_HV, "brilho", -27, tool_back=True, helmet_dy=-1)),
        (21, _q(-20, 0, -1, 1.2, -16, -36, _bamba(8, 1.2), _PE_HV, "brilho", -34, tool_back=True, helmet_dy=-2)),
        (22, _q(-22, 0, -1.5, 1.22, -18, -40, (-9, -54, -148), _PE_HV, "brilho", -30, tool_back=True, helmet_dy=-3)),
    ] + _paa(23), (42, GUARDA_380), {4: "A", 24: "C", 28: "S"}),
    # Emenda — a Marretada com o preparo cortado: sobe num puxão (passa do ponto), segura 3 ticks e o mesmo PÁ
    "emenda": _desenho("emenda", [
        (0, _q(4, 1, 1, 1.02, 6, 10, (8, -48, -50), [(-12, 0, 4), (13, 0, 0)], "segura", -10, tool_back=True)),
        (1, _q(-4, 0, -1, 1.14, -4, -8, (0, -57, -95), [(-12, 0, 0), (11, 0, 0)], "segura", -18, tool_back=True,
               ombro=(0, -3))),
        (2, _q(-9, 0, -1, 1.18, -8, -16, (-3, -60, -112), [(-12, 0, 0), (11, 0, 0)], "segura", -22, tool_back=True,
               helmet_dy=-2)),
        (3, _q(-13, 0, 0.6, 1.11, -10, -24, (-6, -56, -130), [(-13, 0, 0), (12, 0, 0)], "segura", -28, tool_back=True)),
        (4, _q(-16, 0, -1, 1.13, -12, -26, _bamba(1), _PE_HV, "segura", -32, tool_back=True)),
        (5, _q(-17, 0, 0.8, 1.12, -14, -31, _bamba(2), _PE_HV, "segura", -28, tool_back=True)),
        (6, _q(-21, 0, -1, 1.2, -16, -36, (-8, -54, -145), _PE_HV, "brilho", -32, tool_back=True, helmet_dy=-2)),
    ] + _paa(7), (26, GUARDA_380), {2: "A", 8: "C", 12: "S"}),
    # Pilão — sobe encolhendo as pernas, passa do ponto no alto e assenta, arqueia cada vez mais (brilho); despenca
    # com o quadril na frente e o corpo esticado (orelha e capacete batendo no vento), amassa ao pousar e quica
    "pilao": _desenho("pilao", [
        (0, _q(-4, 0, 0, 1.06, -6, -10, (2, -56, -105), [(-6, -12, 22), (7, -14, -18)], ear=-14, tool_back=True)),
        (1, _q(-8, 0, 0, 1.12, -10, -18, (0, -60, -102), [(-5, -15, 28), (6, -17, -14)], ear=-22, tool_back=True,
               helmet_dy=-2)),
        (2, _q(-8, 0, 0, 1.1, -10, -18, (-2, -62, -100), [(-5, -15, 28), (6, -17, -14)], ear=-24, tool_back=True)),
        (3, _q(-6, 0, 0, 1.03, -8, -14, (-2, -62, -100), [(-7, -12, 22), (7, -14, -20)], ear=-16, tool_back=True)),
        (4, _q(-7, 0, 0, 1.05, -10, -16, (-3, -62, -104), [(-7, -12, 22), (7, -14, -20)], ear=-12, tool_back=True)),
        (5, _q(-9, 0, 0, 1.09, -14, -22, (-4, -61, -110), [(-7, -12, 22), (7, -14, -20)], "brilho", -14,
               tool_back=True)),
        (6, _q(-11, 0, 0, 1.13, -18, -28, (-5, -60, -116), [(-7, -12, 22), (7, -14, -20)], "brilho", -18,
               tool_back=True, ombro=(-1, -2))),
        (7, _q(-12, 0, 0, 1.16, -22, -32, _N, [(-7, -12, 22), (7, -14, -20)], "brilho", -20, ombro=(-1, -3))),
        (8, _q(12, 0, 0, 1.18, -6, -6, _N, [(-6, 0, 10), (6, 0, -10)], "grito", -30, helmet_dy=-4, ombro=(3, 0))),
        (9, _q(14, 0, 0, 1.2, 4, 10, _N, [(-6, 0, 10), (6, 0, -10)], "grito", -34, helmet_dy=-5)),
        (10, _q(12, 0, 0, 1.22, 6, 14, _N, [(-6, 0, 10), (6, 0, -10)], "grito", -38, helmet_dy=-6)),
        (11, _q(12, 0, 0, 1.2, 6, 14, _N, [(-6, 0, 10), (6, 0, -10)], "grito", -32, helmet_dy=-5)),
        (12, _q(12, 0, 0, 1.22, 6, 14, _N, [(-6, 0, 10), (6, 0, -10)], "grito", -40, helmet_dy=-6)),
        (13, _q(12, 0, 0, 1.2, 6, 14, _N, [(-6, 0, 10), (6, 0, -10)], "grito", -32, helmet_dy=-5)),
        (14, _q(12, 0, 0, 1.22, 6, 14, _N, [(-6, 0, 10), (6, 0, -10)], "grito", -40, helmet_dy=-6)),
        (15, _q(12, 0, 0, 1.2, 6, 14, _N, [(-6, 0, 10), (6, 0, -10)], "grito", -34, helmet_dy=-5)),
        (16, _q(22, 0, 10, 0.72, 12, 28, _N, [(-16, 0, 0), (17, 0, 0)], "grito", 24, helmet_dy=4)),
        (17, _q(21, 0, 9, 0.78, 11, 26, _N, [(-16, 0, 0), (17, 0, 0)], "grito", 30, helmet_dy=2)),
        (18, _q(20, 0, 8, 0.85, 10, 24, _N, [(-15, 0, 0), (16, 0, 0)], "grito", 22)),
        (19, _q(19, 0, 8, 0.82, 10, 26, _N, [(-15, 0, 0), (16, 0, 0)], "grito", 18)),
        (21, _q(16, 0, 5, 0.92, 4, 18, _N, [(-14, 0, 0), (15, 0, 0)], "satisfeito", 6)),
        (24, _q(14, 0, 4, 0.9, 2, 16, _N, [(-14, 0, 0), (15, 0, 0)], "satisfeito", 0)),
        (27, _q(12, 0, 2, 0.96, -4, 6, _N, [(-12, 0, 3), (14, 0, 0)], "normal", 0)),
        (30, _q(10, 0, 1, 0.99, 0, 10, _N, [(-11, 0, 4), (13, 0, 0)], "normal", 0)),
    ], (34, GUARDA), {3: "A", 8: "C", 19: "S"}),
}
CHAVES.update(PESADOS)
# erro da Marretada, desenhado: afunda e geme, prepara cada puxão (agacha antes), puxa arqueando, solta de uma vez,
# passa do ponto para trás e cambaleia. A marreta (presa no chão) é a da C2 tick a tick até soltar.
_V_ERRO = _quadros("marretada", True, fonte=CHAVES_C2)


def _erro(keys):
    out = []
    for t, p in keys:
        p = dict(p)
        for k in MARRETA + ("tool_back",):
            if k in _V_ERRO[t] and p.get(k) is None:
                p[k] = _V_ERRO[t][k]
        out.append((t, p, "io", "S" if t == 28 else ""))
    return out + [(64, GUARDA_380, "io", "V")]


ERRO_NOVO = _erro([
    (28, _q(26, 0, 6, 0.86, 14, 38, _N, _PE_PA, "preso", 20)),
    (30, _q(24, 0, 6, 0.9, 10, 30, _N, _PE_PA, "preso", 14)),
    (33, _q(25, 0, 7, 0.88, 12, 32, _N, _PE_PA, "preso", 10)),
    (35, _q(30, 4, 8, 0.84, 14, 36, _N, [(-6, 0, 0), (21, 0, 8)], "preso", 4)),
    (38, _q(-8, 12, 0, 1.04, -4, -12, _N, [(-3, 0, -8), (22, 0, 12)], "preso", 16, ombro=(2, 1))),
    (40, _q(-2, 12, 1, 1.0, -4, -2, _N, [(-3, 0, -8), (22, 0, 12)], "preso", 10)),
    (41, _q(6, 12, 3, 0.92, 2, 10, _N, [(-3, 0, -8), (22, 0, 12)], "preso", 4)),
    (43, _q(-15, 11, 0, 1.07, -6, -22, _N, [(-5, 0, -12), (21, 0, 18)], "preso", 24, helmet_dy=-2, ombro=(3, 1))),
    (45, _q(-4, 11, 1, 1.0, -4, -4, _N, [(-5, 0, -12), (21, 0, 18)], "preso", 12)),
    (47, _q(-8, 12, 0, 1.02, -8, -10, _N, [(-3, 0, -8), (22, 0, 12)], "preso", 16)),
    (50, _q(8, 11, 3, 0.9, 4, 12, _N, [(-4, 0, -8), (22, 0, 12)], "preso", 6)),
    (52, _q(-24, 2, 0, 1.12, -18, -34, _N, [(-17, -3, -15), (6, 0, 10)], "susto", 34, helmet_dy=-5)),
    (54, _q(-28, 0, 1, 1.06, -14, -36, _N, [(-19, -4, -15), (4, 0, 8)], "susto", 28, helmet_dy=-3)),
    (57, _q(-8, -4, 2, 0.94, 0, -6, _N, [(-18, -5, -10), (2, 0, 0)], "tonto", 18)),
    (60, _q(4, -2, 1, 0.97, 2, 8, _N, [(-14, 0, -4), (8, 0, 0)], "tonto", 8)),
])
DESENHADOS = DESENHADOS + tuple(PESADOS)


# ---------------------------------------------------------------- esqueleto (mesma geometria do capivara.draw)
CABECA_FERRO = [(29, -13), (45, -13), (45, 13), (29, 13)]


def juntas(pose):
    sq = pose.get("sq", 1.0)
    sx, sy = 1 / sq ** 0.5, sq ** 0.5
    lean = pose.get("lean", 0)
    hip = (pose.get("dx", 0), -C.RIG["hip_h"] + pose.get("dy", 0))
    B = C.curva_fn(pose.get("curva", 0)) or (lambda p: p)              # mesma geometria do capivara.draw
    T = lambda p: C.add(C.rot((B(p)[0] * sx, B(p)[1] * sy), lean), hip)  # noqa: E731
    om, pe = pose.get("ombro") or (0, 0), pose.get("pescoco") or (0, 0)
    Gp, Ang = pose["tool"][:2], pose["tool"][2]
    tsx = pose.get("tool_sx", 1.0)
    grips = [C.add(Gp, C.rot((g[0] * tsx, g[1]), Ang)) for g in C.GRIPS]
    a, b = C.RIG["arm"][:2]
    la, lb = C.RIG["leg"][:2]
    J = {"alcance": 0.0}
    for side in ("b", "f"):
        hp = T(C.RIG["hp_" + side])
        fx, fy, fa = pose["feet"][0 if side == "b" else 1]
        ankle = C.add((fx, fy), C.rot((0, -3.5), fa))
        knee, end = C.ik(hp, ankle, la, lb, lambda q: q[0] * 1.0)
        J["perna_" + side] = [hp, knee, end, C.add(end, C.rot((6, 3.5), fa))]
    for side, gi in ((("b", 0), ("f", 1)) if pose.get("swap") else (("b", 1), ("f", 0))):
        k_om = 1.0 if side == "f" else 0.6
        sh = T(C.add(C.RIG["sh_" + side], (om[0] * k_om, om[1] * k_om)))
        target = tuple(pose["hand_free"]) if pose.get("free") == side else grips[gi]
        el, end = C.ik(sh, target, a, b, lambda q: q[1] - q[0] * 0.3)
        J["braco_" + side] = [sh, el, end]
        J["alcance"] = max(J["alcance"], math.hypot(target[0] - sh[0], target[1] - sh[1]) - (a + b))
    neck = T(C.add(C.RIG["neck"], pe))
    hang = lean + pose.get("curva", 0) + pose.get("head", 0)
    hc = C.add(neck, C.rot(C.RIG["head_c"], hang))
    J["cabeca"] = [C.add(C.rot(q, hang), hc) for q in C.HEAD]
    J["olho"] = C.add(C.rot(C.EYE, hang), hc)
    J["tronco"] = [T(q) for q in C.TORSO]
    J["colete"] = [T(q) for q in C.VEST]
    J["cabo"] = [C.add(Gp, C.rot((-17 * tsx, 0), Ang)), C.add(Gp, C.rot((31 * tsx, 0), Ang))]
    J["ferro"] = [C.add(Gp, C.rot((q[0] * tsx, q[1]), Ang)) for q in CABECA_FERRO]
    J["ferro_c"] = C.add(Gp, C.rot((37 * tsx, 0), Ang))
    # giro do corpo inteiro, espelho (meia-volta) e altura do pulo
    sp_, (cx, cy) = pose.get("spin", 0.0), pose.get("spin_c", SPIN_C)
    fl, air = pose.get("flip", 1.0), pose.get("air", 0.0)

    def tf(p):
        if sp_:
            p = C.add(C.rot((p[0] - cx, p[1] - cy), sp_), (cx, cy))
        return (p[0] * fl, p[1] + air)

    for k, v in list(J.items()):
        if isinstance(v, list):
            J[k] = [tf(p) for p in v]
        elif isinstance(v, tuple):
            J[k] = tf(v)
    return J


def hitbox(pose, pad=4):
    """Retângulo (corpo-local: x para a frente, y para baixo, 0 = chão sob o quadril) em volta da cabeça de ferro."""
    fe = juntas(pose)["ferro"]
    xs, ys = [p[0] for p in fe], [p[1] for p in fe]
    return (min(xs) - pad, min(ys) - pad, max(xs) + pad, max(ys) + pad)


def hitboxes(nome, frames, erro=False):
    """Hitbox de cada tick ativo (lista de retângulos por tick; vazio fora do ativo)."""
    out = [[] for _ in frames]
    for t in range(len(frames) - 1):
        if fase_do_tick(nome, t, erro) != "ativo":
            continue
        if nome == "pilao" and t >= G["pilao"]["prep"] + PILAO_QUEDA:
            r = G["pilao"]["onda"]["alcance_px"]
            out[t] = [(-r, -22, -14, 0), (14, -22, r, 0)]      # a onda (relativa ao ponto de pouso)
            continue
        out[t] = [hitbox(frames[t])]
        if t > 0 and not (nome == "pilao" and t > G["pilao"]["prep"]):
            out[t].insert(0, hitbox(lerp(frames[t - 1], frames[t], 0.5)))   # a marreta passa por aqui entre um tick e outro
        if nome == "pilao":
            out[t].append((-20, -14, 20, 4))                   # os pés também cravam
    return out


# ---------------------------------------------------------------- boneco simples (mesmo esqueleto)
PELO, PELO_B, FERRO, CABO = "#a4724a", "#7d5434", "#5d6470", "#8a5a33"
TINTA = "#262320"
SILH = GJ["silhueta"]


def boneco(d, pose, ox, oy, k, facing=1, col=C.PLAYER[0], silhueta=False, alpha=255, J=None):
    """Desenha o boneco (PIL). ox, oy = ponto do chão sob o personagem na tela; k = px por unidade."""
    J = J or juntas(pose)

    def S(p):
        return (ox + p[0] * k * facing, oy + p[1] * k)

    plana = silhueta if isinstance(silhueta, str) else None    # uma cor só (rastro na cor do jogador)

    def cor(c):
        if silhueta:
            c = plana or SILH
        h = c.lstrip("#")
        return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (alpha,)

    tin = cor(TINTA) if not silhueta else (cor(plana) if plana else (150, 132, 104, alpha))
    w = max(2, int(5.2 * k))

    def membro(pts, c):
        q = [S(p) for p in pts]
        d.line(q, fill=tin, width=w + max(2, int(2.4 * k)), joint="curve")
        d.line(q, fill=cor(c), width=w, joint="curve")
        for p in (q[0], q[-1]):
            r = w * 0.55
            d.ellipse((p[0] - r, p[1] - r, p[0] + r, p[1] + r), fill=cor(c))

    def ferramenta():
        q = [S(p) for p in J["cabo"]]
        d.line(q, fill=tin, width=max(2, int(4.4 * k)))
        d.line(q, fill=cor(CABO), width=max(1, int(2.6 * k)))
        d.polygon([S(p) for p in J["ferro"]], fill=cor(FERRO), outline=tin, width=max(1, int(1.6 * k)))

    tool_back = pose.get("tool_back", False)
    if tool_back:
        ferramenta()
    membro(J["braco_b"], PELO_B)
    membro(J["perna_b"], PELO_B)
    d.polygon([S(p) for p in J["tronco"]], fill=cor(PELO), outline=tin, width=max(1, int(1.8 * k)))
    d.polygon([S(p) for p in J["colete"]], fill=cor(col))
    membro(J["perna_f"], PELO)
    d.polygon([S(p) for p in J["cabeca"]], fill=cor(PELO), outline=tin, width=max(1, int(1.8 * k)))
    e = S(J["olho"])
    r = max(1.5, 2.6 * k)
    d.ellipse((e[0] - r, e[1] - r, e[0] + r, e[1] + r), fill=tin)
    if not tool_back:
        ferramenta()
    membro(J["braco_f"], PELO)


# ---------------------------------------------------------------- fichas
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SS = 2   # supersample
F = {n: ImageFont.truetype(FB if b else FR, s * SS) for n, b, s in
     (("T", 1, 34), ("H", 1, 24), ("B", 1, 16), ("R", 0, 17), ("S", 1, 12), ("r", 0, 14))}
COR = {"prep": "#e9a23b", "ativo": "#d9433b", "segura": "#8e44ad", "volta": "#3b7dd8"}
PAPEL, CINZA = "#f4efe6", "#6d675f"


def rgb(h, a=255):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (a,)


def bloco(nome, erro=False, col=C.PLAYER[0]):
    """Ficha de um golpe: título, 1 desenho por tick, painel de trajetória/hitbox, eventos."""
    g = G[nome]
    fr = quadros(nome, erro)
    hb = hitboxes(nome, fr, erro)
    n = total(nome, erro)
    dx, dy = raiz(nome, n + 1)
    ks = chaves(nome, erro)
    letra = {k[0]: k[3] for k in ks if len(k) > 3}
    cw, chh, k = 126, 150, 0.95
    cols = min(n + 1, 22)
    rows = (n + 1 + cols - 1) // cols
    painel_w = 620
    W = 40 + cols * (cw + 4) + 30 + painel_w
    H = 96 + rows * (chh + 34) + 20
    ev = EVENTOS.get(nome, {})
    H = max(H, 96 + 330 + 26 * (len(ev) + 2) + 20)
    im = Image.new("RGBA", (W * SS, H * SS), rgb(PAPEL))
    d = ImageDraw.Draw(im)

    def tx(x, y, s, f="R", c=TINTA):
        d.text((x * SS, y * SS), s, fill=rgb(c), font=F[f])

    tit = f"{g['nome']}" + ("  (errou)" if erro else "")
    tx(20, 12, tit, "T")
    tx(20 + d.textlength(tit, font=F["T"]) / SS + 18, 26,
       f"{g['botao']} · {NOMES[g['onde']]} · {g['dir']}   ·   {n} ticks   ·   {g['papel']}", "R", CINZA)
    tx(20, 56, "Intenção: " + INTENCAO[nome], "B")
    # tiras: 1 desenho por tick (cada quadro desenhado no próprio recorte)
    for t in range(n + 1):
        r_, c_ = divmod(t, cols)
        x0, y0 = 20 + c_ * (cw + 4), 92 + r_ * (chh + 34)
        f = fase_do_tick(nome, t, erro) if t < n else None
        cell = Image.new("RGBA", (cw * SS, chh * SS), rgb("#ffffff"))
        dd = ImageDraw.Draw(cell)
        ox, oy = cw * 0.36 * SS, (chh - 16) * SS
        gy = oy
        if nome == "pilao":    # câmera acompanha: o chão aparece quando ele chega perto
            alt = sum(dy[: t + 1]) - sum(dy[: G["pilao"]["prep"] + PILAO_QUEDA + 1])
            gy = oy - alt * k * SS
        dd.line((0, gy, cw * SS, gy), fill=rgb("#bfa982"), width=2 * SS)
        for r in hb[t]:
            dd.rectangle((ox + r[0] * k * SS, oy + r[1] * k * SS, ox + r[2] * k * SS, oy + r[3] * k * SS),
                         outline=rgb("#d9433b"), width=2 * SS)
        boneco(dd, fr[t], ox, oy, k * SS, 1, col)
        dd.rectangle((0, 0, cw * SS - 1, chh * SS - 1), outline=rgb("#d8cfbf"), width=SS)
        im.paste(cell, (x0 * SS, y0 * SS))
        d.rectangle((x0 * SS, (y0 + chh + 2) * SS, (x0 + cw) * SS, (y0 + chh + 14) * SS),
                    fill=rgb(COR[f] if f else "#cccccc"))
        lab = f"t{t}" + (f" {letra[t]}" if t in letra else "")
        tx(x0 + 3, y0 + 2, lab, "S", TINTA if t not in letra else "#b3261e")
    # painel: trajetória da cabeça de ferro + hitboxes + raiz (desenhado num recorte próprio)
    px0, py0 = 20 + cols * (cw + 4) + 20, 92
    pw, ph = painel_w, 330
    pan = Image.new("RGBA", (pw * SS, ph * SS), rgb("#ffffff"))
    pd = ImageDraw.Draw(pan)
    rx = [sum(dx[: t + 1]) for t in range(n + 1)]
    ry = [sum(dy[: t + 1]) for t in range(n + 1)]
    span_x = max(max(rx), 0) - min(min(rx), 0)
    span_y = max(ry) - min(ry)
    kk = min(1.6, (ph - 60) / (span_y + 110), (pw - 60) / (span_x + 120))
    ox = (pw * 0.42 - span_x * kk * 0.5) * SS
    oy = (ph - 24) * SS
    yshift = -ry[-1]

    def P_(x, y):
        return (ox + x * kk * SS, oy + (y + yshift) * kk * SS)

    for t in range(0, n + 1, 2):
        boneco(pd, fr[t], *P_(rx[t], ry[t]), kk * SS, 1, col, alpha=40)
    for t in sorted(letra):
        if t >= 0:
            boneco(pd, fr[t], *P_(rx[t], ry[t]), kk * SS, 1, col, alpha=150)
    pd.line((0, oy, pw * SS, oy), fill=rgb("#bfa982"), width=2 * SS)
    prev = None
    for t in range(n + 1):
        c = juntas(fr[t])["ferro_c"]
        p = P_(c[0] + rx[t], c[1] + ry[t])
        f = fase_do_tick(nome, t, erro) if t < n else "volta"
        if prev:
            pd.line((prev, p), fill=rgb(COR[f]), width=3 * SS)
        rr = 4 * SS
        pd.ellipse((p[0] - rr, p[1] - rr, p[0] + rr, p[1] + rr), fill=rgb(COR[f]))
        prev = p
        for r in hb[t]:
            pd.rectangle((*P_(r[0] + rx[t], r[1] + ry[t]), *P_(r[2] + rx[t], r[3] + ry[t])), outline=rgb("#d9433b", 160),
                         width=SS)
    pd.rectangle((0, 0, pw * SS - 1, ph * SS - 1), outline=rgb("#d8cfbf"), width=SS)
    im.paste(pan, (px0 * SS, py0 * SS))
    tx(px0 + 10, py0 + 8, "cabeça de ferro tick a tick (cor = fase) · vermelho = hitbox", "S", CINZA)
    if span_x > 1:
        tx(px0 + 10, py0 + 26, f"o corpo anda {span_x:.0f} px para a frente", "S", CINZA)
    if span_y > 1:
        tx(px0 + 10, py0 + 26, f"cai {span_y:.0f} px (despenca a {G['pilao']['queda_vel']} px/s)", "S", CINZA)
    # eventos
    ey = py0 + ph + 14
    tx(px0, ey, "Efeitos · som · câmera", "B")
    ey += 24
    for t in sorted(ev):
        tx(px0, ey, f"t{t}", "S", "#b3261e")
        tx(px0 + 36, ey - 2, ev[t], "r")
        ey += 22
    if g.get("reacao"):
        tx(px0, ey + 4, f"Reação do alvo: {NOMES[g['reacao']]}" + (f" · preso {g['atordoa']} t" if g.get("atordoa") else "")
           + f" · {g['dano']}% · {g['angulo']}°", "B")
    im = im.resize((W, H), Image.LANCZOS)
    return im


def prancha(nomes, saida, titulo):
    blocos = []
    for nm in nomes:
        blocos.append(bloco(nm))
        if nm == "marretada":
            blocos.append(bloco(nm, erro=True))
    W = max(b.width for b in blocos)
    H = 70 + sum(b.height + 16 for b in blocos)
    im = Image.new("RGB", (W, H), "#e8e0d2")
    d = ImageDraw.Draw(im)
    d.text((20, 16), titulo, fill=TINTA, font=ImageFont.truetype(FB, 32))
    y = 70
    for b in blocos:
        im.paste(b, (0, y), b)
        y += b.height + 16
    os.makedirs(OUT, exist_ok=True)
    im.save(saida, optimize=True)
    print(saida, im.size)


def checa():
    for nm in ORDEM:
        confere(nm)
        for erro in ((False, True) if nm == "marretada" else (False,)):
            fr = quadros(nm, erro)
            assert len(fr) == total(nm, erro) + 1, (nm, len(fr))
            pior = max(juntas(p)["alcance"] for p in fr)
            if pior > 0.5:
                ruins = [t for t, p in enumerate(fr) if juntas(p)["alcance"] > 0.5]
                print(f"  aviso {nm}{' (erro)' if erro else ''}: mão não alcança a pegada em t{ruins} (até {pior:.1f} px)")
        for erro in ((False, True) if nm == "marretada" else (False,)):
            ks = chaves(nm, erro)
            for a, b in zip(ks, ks[1:]):
                da = b[1]["tool"][2] - a[1]["tool"][2]
                if abs(da) > 200:
                    print(f"  aviso {nm}: marreta gira {da:.0f}° entre t{a[0]} e t{b[0]}")
    print("chaves × tempos de golpes.json: ok")


PARTES = ["braco_b", "perna_b", "tronco", "colete", "perna_f", "cabeca", "olho", "cabo", "ferro", "braco_f"]


def _quadro_jogo(pose):
    """Uma pose → juntas prontas para o jogo desenhar (corpo-local, 1 unidade = 1 px, y = 0 no chão)."""
    p = dict(DEFP, **pose)
    J = juntas(p)
    pts = []
    for k in PARTES:
        v = J[k]
        flat = list(v) if isinstance(v, tuple) else [c for q in v for c in q]
        pts.append([round(c, 1) for c in flat])
    return {"p": pts, "tb": bool(p.get("tool_back", False))}


def exporta_jogo():
    """data/golpes_quadros.json: o que o jogo (C3, greybox) usa da coreografia — pose, hitbox e passo por tick de cada
    golpe, e as poses fora de golpe do animatic. Gerado: não editar à mão (os números ficam em golpes.json)."""
    out = {"nota": "GERADO por art/src/personagens/coreografia.py (python3 … coreografia.py dados). Não editar: "
                   "os números ficam em data/golpes.json. Coordenadas corpo-local: x para a frente, y para baixo, "
                   "0 = chão sob o robô; 1 unidade = 1 px.",
           "partes": PARTES, "encosta_px": G_ENCOSTA, "empurra_vel": EMPURRA_VEL, "pilao_queda": PILAO_QUEDA, "spin_c": list(SPIN_C),
           "golpes": {}, "livres": {}}
    for nm in ORDEM:
        for erro in ((False, True) if nm == "marretada" else (False,)):
            fr = quadros(nm, erro)
            dx, dy = raiz(nm, len(fr))
            out["golpes"][nm + ("_erro" if erro else "")] = {
                "fases": [[f, n] for f, n in fases(nm, erro)],
                "quadros": [_quadro_jogo(p) for p in fr],
                "caixas": [[[round(c, 1) for c in r] for r in t] for t in hitboxes(nm, fr, erro)],
                "dx": [round(v, 2) for v in dx], "dy": [round(v, 2) for v in dy]}
    L = out["livres"]
    L["guarda"] = [_quadro_jogo(GUARDA)]
    L["corre"] = [_quadro_jogo(p) for p in A.run_cycle()]
    L["ar"] = [_quadro_jogo(A.air_pose(v, 4)) for v in range(-1200, 1201, 100)]   # índice = (vy + 1200) / 100
    L["apanha"] = [_quadro_jogo(A.APANHA)]
    L["roda"] = [_quadro_jogo(dict(A.RODA, spin=0.0))]                              # o jogo gira em volta de spin_c
    L["mergulho"] = [_quadro_jogo(A.MERGULHO_AR)]
    L["esquiva"] = [_quadro_jogo(P["esquiva"])]
    L["esquiva_tras"] = [_quadro_jogo(dict(A.APANHA, face="esquiva", lean=-24))]
    L["pouso"] = [_quadro_jogo(P["pouso"])]
    L["travado"] = [_quadro_jogo(dict(A.APANHA, face="susto", tool=(4, -56, -100), tool_back=True))]
    caminho = os.path.join(ROOT, "data/golpes_quadros.json")
    with open(caminho, "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, separators=(",", ":"))
    print(f"data/golpes_quadros.json: {len(out['golpes'])} golpes, {os.path.getsize(caminho) // 1024} KB")


if __name__ == "__main__":
    checa()
    if "dados" in sys.argv[1:]:
        exporta_jogo()
        sys.exit(0)
    prancha(["cutucao", "batida", "reves"], os.path.join(OUT, "1_sequencia.png"), "Fichas de coreografia · 1 · Sequência")
    prancha(["gancho", "rasteira", "ariete"], os.path.join(OUT, "2_gancho_rasteira_ariete.png"),
            "Fichas de coreografia · 2 · Gancho, Rasteira, Aríete")
    prancha(["roda", "meteoro", "pilao"], os.path.join(OUT, "3_ar.png"), "Fichas de coreografia · 3 · No ar: Roda, Meteoro, Pilão")
    prancha(["marretada", "emenda"], os.path.join(OUT, "4_pesado.png"), "Fichas de coreografia · 4 · Marretada e Emenda")
