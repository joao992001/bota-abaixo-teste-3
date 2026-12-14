"""Animatic de combate (etapa C2): bonecos simples lutando as cenas de troca da bíblia, nos tempos reais (60/s).

Não é um desenho: é uma SIMULAÇÃO tick a tick com as regras de data/golpes.json — hitbox da marreta (da coreografia)
contra o corpo 48×72, choque de marretas, congelada, preso/lançado com silhueta, boia no topo, quique, proteções
(3 acertos garantidos, esquiva devolvida) — e um roteiro de BOTÕES por cena (leve/pesado + direção, pulo, esquiva).
Se uma combinação da bíblia não entra de verdade, aparece aqui (e no registro impresso), antes de qualquer desenho.

Uso: python3 art/src/personagens/animatic.py            → art/out/personagens/animatic_combate.mp4
     python3 art/src/personagens/animatic.py log        → só simula e imprime os eventos de cada cena
     python3 art/src/personagens/animatic.py 3,5        → só essas cenas (vídeo parcial)
"""
import json
import math
import os
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.dirname(__file__))
import coreografia as CO  # noqa: E402
import anima as A  # noqa: E402
import capivara as C  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

G, GJ = CO.G, CO.GJ
CTRL = json.load(open(os.path.join(CO.ROOT, "data/controller.json"), encoding="utf-8"))
DT = 1 / 60
GRAV, MAXF, JUMP, RUN = CTRL["gravity"], CTRL["max_fall"], CTRL["jump_speed"], CTRL["max_run"]
ESQ = CTRL["esquiva"]
ARR = GJ["arremesso"]
CORES = {"azul": C.PLAYER[0], "verde": C.PLAYER[1], "rosa": C.PLAYER[2], "amarelo": C.PLAYER[3]}
OUT = os.path.join(CO.ROOT, "art/out/personagens")
TMP = "/tmp/claude-0/animatic_quadros"

# quadros de cada golpe (pose por tick), hitboxes e raiz
CACHE = {}


def golpe_dados(nome, erro=False):
    k = (nome, erro)
    if k not in CACHE:
        fr = CO.quadros(nome, erro)
        CACHE[k] = (fr, CO.hitboxes(nome, fr, erro), CO.raiz(nome, len(fr)))
    return CACHE[k]


CORRE = A.run_cycle()
GUARDA = CO.GUARDA


class Lutador:
    def __init__(s, nome, cor, x, face, pct=0.0):
        s.nome, s.cor, s.x, s.y, s.face, s.pct = nome, CORES[cor], float(x), 0.0, face, float(pct)
        s.vx = s.vy = 0.0
        s.estado = "livre"
        s.golpe, s.gt, s.erro, s.acertou, s.alvos, s.inicio = None, 0, False, False, set(), None
        s.preso = s.semctrl = s.travado = s.esq_t = s.esq_cd = s.pouso = s.congela = s.cd_pesado = 0
        s.esq_dir = s.esq_dy = 0
        s.lancado = False
        s.paira = 0
        s.rec_t = 0
        s.seq = 0
        s.esq_ar = True
        s.pulo_hold = 0
        s.pulos_ar = 1
        s.anda = 0
        s.quica = False
        s.pose = dict(GUARDA)
        s.rastro = []
        s.giro = 0.0
        s.dist = 0.0

    # ----- estado
    def no_chao(s):
        return s.y >= -0.01

    def silhueta(s):
        return s.preso > 0 or s.semctrl > 0

    def fase(s):
        if not s.golpe:
            return None
        return CO.fase_do_tick(s.golpe, s.gt, s.erro)

    def livre(s):
        return s.estado == "livre" and s.esq_t <= 0

    def pode_encadear(s):
        return s.golpe and s.acertou and s.fase() in ("segura", "volta") and G[s.golpe]["botao"] == "leve"


class Cena:
    def __init__(s, titulo, sub, lutadores, roteiro, dur, lento=None, cam=None):
        s.titulo, s.sub, s.L, s.roteiro, s.dur = titulo, sub, lutadores, roteiro, dur
        s.lento = lento
        s.cam = dict(cam or {"cx": 0, "k": 1.75})
        s.cam["cy"] = 0.0
        s.k_max = s.cam["k"]
        s.cam_ok = False
        s.t = 0
        s.fx = []          # efeitos: dicts com tipo, nascimento, dados
        s.textos = []
        s.log = []
        s.tremor = 0

    def camera(s):
        """Câmera que segue todo mundo (suave): enquadra os lutadores, sobe quando alguém voa, afasta se espalham."""
        xs, ys = [f.x for f in s.L], [f.y for f in s.L]
        x0, x1 = min(xs) - 90, max(xs) + 90
        y0, y1 = min(ys) - 150, max(ys) + 12          # cabeça + rótulo ... pés
        topo, base = 110, 625                          # faixa livre da tela (abaixo do título, acima do HUD)
        k = max(0.6, min(s.k_max, W * 0.85 / (x1 - x0), (base - topo) / (y1 - y0)))
        alvo = {"cx": (x0 + x1) / 2, "k": k, "cy": min(0.0, y0 + (CHAO_Y - topo) / k)}
        a = 1.0 if not s.cam_ok else 0.18
        for c in alvo:
            s.cam[c] += (alvo[c] - s.cam[c]) * a
        s.cam_ok = True

    def fase_(s, f):
        return CO.fase_do_tick(f.golpe, f.gt - 1, f.erro) if f.golpe and f.gt > 0 else None

    def L_(s, nome):
        return next(f for f in s.L if f.nome == nome)

    # ----- ações
    def resolve(s, f, botao, dirx):
        """Botão + direção → golpe (matriz da bíblia, fase 1)."""
        chao = f.no_chao()
        if botao == "leve":
            if chao:
                if dirx == "cima":
                    return "gancho"
                if dirx == "baixo":
                    return "rasteira"
                if abs(f.vx) > RUN * CTRL["combo"]["corrida_vel"] and not f.golpe:
                    return "ariete"
                if f.pode_encadear() and f.golpe == "cutucao":
                    return "batida"
                if f.pode_encadear() and f.golpe == "batida":
                    return "reves"
                return "cutucao"
            if dirx == "baixo":
                return "meteoro"
            if dirx == "cima":
                return "gancho"
            return "roda"
        if chao:
            if f.pode_encadear() and f.golpe == "batida":
                return "emenda"
            return "marretada"
        return "pilao"

    def tenta(s, f, acao):
        ok = s.tenta_(f, acao)
        if ok and acao[0] in ("leve", "pesado", "pulo", "esquiva"):
            f.lancado = False
        return ok

    def tenta_(s, f, acao):
        tipo, arg = acao[0], acao[1] if len(acao) > 1 else None
        if f.congela or f.travado or f.preso or f.semctrl or f.pouso:
            return False
        if tipo in ("leve", "pesado"):
            g = s.resolve(f, tipo, arg)
            if f.golpe:
                ok = f.pode_encadear() and g in G[f.golpe]["encadeia"]
                if not ok:
                    return False
            elif not f.livre():
                return False
            if G[g]["botao"] == "pesado" and f.cd_pesado > 0:
                s.texto(f, "ainda recarregando")
                return True
            s.comeca(f, g)
            return True
        if tipo == "pulo":
            if f.golpe and not (f.pode_encadear() or (f.acertou and f.fase() == "segura")):
                return False
            if not f.golpe and not f.livre():
                return False
            if f.no_chao():
                f.vy = -JUMP
            elif f.pulos_ar > 0:
                f.vy = -JUMP * 0.82
                f.pulos_ar -= 1
            else:
                return False
            f.golpe = None
            f.pulo_hold = int(arg or 10)
            f.estado = "livre"
            return True
        if tipo == "esquiva":
            if f.golpe and not f.pode_encadear():
                return False
            if not f.golpe and not f.livre():
                return False
            if f.esq_cd > 0:
                return False
            if not f.no_chao():
                if not f.esq_ar:
                    return False
                f.esq_ar = False
            f.golpe = None
            f.estado = "livre"
            f.esq_t = round(ESQ["duracao"] * 60)
            dx, dy = {"tras": (-1, 0), "frente": (1, 0), "cima": (0, -1), "baixo": (0, 1),
                      "baixo-frente": (0.71, 0.71), "baixo-tras": (-0.71, 0.71), "cima-frente": (0.71, -0.71)}[arg]
            f.esq_dir, f.esq_dy = dx * f.face, (dy if not f.no_chao() else min(dy, 0))
            f.esq_cd = round(ESQ["recarga"] * 60)
            return True
        if tipo == "anda":
            f.anda = int(arg)
            return True
        if tipo == "vira":
            f.face = -f.face
            return True
        return False

    def empurra(s):
        """Caixa de empurrão: no chão, dois lutadores mais perto que G_ENCOSTA se afastam aos poucos
        (até EMPURRA_VEL px por tick, metade para cada). Não age na esquiva (ela atravessa) nem na congelada."""
        for i, a in enumerate(s.L):
            for b in s.L[i + 1:]:
                if not (a.no_chao() and b.no_chao()) or a.esq_t > 0 or b.esq_t > 0 or a.congela or b.congela:
                    continue
                d = b.x - a.x
                falta = CO.G_ENCOSTA - abs(d)
                if falta > 0:
                    m = min(falta, CO.EMPURRA_VEL) / 2
                    sg = (1 if d > 0 else -1) if d else -a.face
                    a.x -= sg * m
                    b.x += sg * m

    def passo_livre(s, f, dx):
        """O passo do golpe para encostado no rival (não atravessa quem está na frente, como uma caixa de empurrão)."""
        for o in s.L:
            if o is f or abs(o.y - f.y) > 72:
                continue
            frente = (o.x - f.x) * f.face
            if 0 <= frente:
                dx = max(0.0, min(dx, frente - CO.G_ENCOSTA))
        return dx

    def comeca(s, f, g):
        f.inicio = dict(f.pose)
        f.golpe, f.gt, f.erro, f.acertou, f.alvos = g, 0, False, False, set()
        f.estado = "golpe"
        f.anda = 0
        if G[g]["botao"] == "pesado":
            f.cd_pesado = G[g].get("recarga", 54)
        if g == "pilao":
            f.vy = 0.0
        if g == "ariete" or (f.no_chao() and G[g].get("avanco")):
            f.vx = 0.0                        # o passo do golpe (avanco) substitui a corrida
        s.log.append(f"t{s.t:4d} {f.nome}: {G[g]['nome']}")

    def texto(s, f, txt, cor="#262320"):
        s.textos.append({"t": s.t, "x": f.x, "y": f.y - 175, "txt": txt, "cor": cor})

    # ----- um tick
    def passo(s):
        # entradas do roteiro (ficam 8 ticks no buffer)
        for (t, nome, *acao) in s.roteiro:
            if t <= s.t < t + 8:
                f = s.L_(nome)
                chave = (t, nome, tuple(acao))
                if chave in getattr(s, "feitas", set()):
                    continue
                if s.tenta(f, acao):
                    s.feitas = getattr(s, "feitas", set()) | {chave}
        for f in s.L:
            s.atualiza(f)
        s.empurra()
        s.colisoes()
        s.camera()
        s.t += 1
        s.tremor = max(0, s.tremor - 1)

    def atualiza(s, f):
        if f.congela > 0:
            f.congela -= 1
            return
        for a in ("preso", "semctrl", "travado", "esq_cd", "cd_pesado", "pouso"):
            setattr(f, a, max(0, getattr(f, a) - 1))
        if f.estado in ("preso", "lancado") and not f.preso and not f.semctrl:
            f.estado = "livre"
        if f.estado == "travado" and not f.travado:
            f.estado = "livre"
        if f.semctrl == 0 and f.rec_t > 0:
            f.rec_t -= 1
        g_mult = 1.0
        if f.paira > 0:
            f.paira -= 1
        if f.lancado and not f.semctrl and not f.rec_t:
            f.lancado = False                 # o controle voltou inteiro: gravidade normal
        if f.silhueta() or f.lancado or f.paira:
            g_mult = ARR["gravidade_mult"] * (ARR["boia_mult"] if abs(f.vy) < ARR["boia_vel"] else 1.0)
        # golpe
        if f.golpe:
            fr, hb, (rdx, rdy) = golpe_dados(f.golpe, f.erro)
            g = G[f.golpe]
            n = CO.total(f.golpe, f.erro)
            if f.golpe == "marretada" and f.gt == g["prep"] + g["ativo"] and not f.acertou and not f.erro:
                f.erro = True
                fr, hb, (rdx, rdy) = golpe_dados(f.golpe, True)
                n = CO.total(f.golpe, True)
                s.log.append(f"t{s.t:4d} {f.nome}: errou a {g['nome']} → presa {g['volta_erro']} t")
            if f.gt >= n:
                f.golpe = None
                f.estado = "livre"
            else:
                p = dict(fr[f.gt])
                if f.golpe in CO.DESENHADOS:            # desenho por tick: só o 1º tick mistura com a pose de onde veio
                    if f.inicio is not None and f.gt == 0:
                        p = CO.lerp(f.inicio, p, 0.7)
                elif f.inicio is not None and f.gt < 2:
                    p = CO.lerp(f.inicio, p, (f.gt + 1) / 3)
                f.pose = p
                f.x += f.face * s.passo_livre(f, rdx[f.gt])
                if f.golpe == "pilao":
                    q0 = g["prep"]
                    if f.gt < q0:
                        f.vy = 0.0
                        f.y += rdy[f.gt]
                        g_mult = 0.0
                    elif f.gt < q0 + CO.PILAO_QUEDA:
                        f.vy = g["queda_vel"]
                        g_mult = 0.0
                        if not f.no_chao() and f.gt == q0 + CO.PILAO_QUEDA - 1:
                            f.gt -= 1       # ainda caindo: segura a pose de queda até pousar
                f.gt += 1
        # andar / correr (como o robot.gd: sem controle segue o impulso; depois o controle volta aos poucos)
        if f.estado in ("livre", "golpe", "lancado") and f.esq_t <= 0 and not (f.golpe and f.no_chao()) and not f.preso:
            alvo_vx = f.anda * RUN if not f.semctrl else 0.0
            a = CTRL["accel_ground" if alvo_vx else "decel_ground"] * (1.0 if f.no_chao() else CTRL["air_mult"])
            if f.semctrl:
                a *= 0.15
            elif f.rec_t:
                a *= CTRL["arremesso"]["controle_inicial"] + (1 - CTRL["arremesso"]["controle_inicial"]) * (1 - f.rec_t / 30)
            f.vx += max(-a * DT, min(a * DT, alvo_vx - f.vx))
            if f.anda and not f.golpe and not f.semctrl:
                f.face = 1 if f.anda > 0 else -1
        elif f.travado:
            f.vx -= f.vx / (f.travado + 1)        # choque: recua e para no fim do travado
        elif f.preso:
            f.vx -= f.vx / (f.preso + 1)          # preso: desliza e para junto com o fim do preso (20–40 px), no chão ou no ar
        elif f.no_chao() and not f.golpe:
            f.vx += max(-CTRL["decel_ground"] * DT, min(CTRL["decel_ground"] * DT, -f.vx))
        elif f.golpe and f.no_chao() and f.golpe not in ("ariete",):
            f.vx += max(-CTRL["decel_ground"] * DT, min(CTRL["decel_ground"] * DT, -f.vx))
        # esquiva
        if f.esq_t > 0:
            k = f.esq_t / round(ESQ["duracao"] * 60)
            v = ESQ["vel"] * (ESQ["vel_final"] + (1 - ESQ["vel_final"]) * k)
            f.vx = f.esq_dir * v
            if f.esq_dy:
                f.vy = f.esq_dy * v                # esquiva no ar: reta, sem gravidade
                g_mult = 0.0
            f.esq_t -= 1
            if f.esq_t == 0:
                f.vx *= 0.3
                f.vy *= 0.3
        # pulo (sustain)
        if f.pulo_hold > 0:
            f.vy = min(f.vy, -JUMP * (0.82 if f.pulos_ar == 0 else 1.0))
            f.pulo_hold -= 1
            g_mult = 0.0
        # física
        f.vy = min(f.vy + GRAV * g_mult * DT, MAXF if f.golpe != "pilao" else G["pilao"]["queda_vel"])
        f.x += f.vx * DT
        f.y += f.vy * DT
        if f.y >= 0:
            if f.vy > 50 and f.quica and f.vy > 300:
                f.vy = -max(ARR["quique_min"], ARR["quique_mult"] * f.vy)
                f.y = 0.0
                f.quica = False
                f.semctrl = max(f.semctrl, round(-f.vy / (GRAV * ARR["gravidade_mult"]) * 60))   # sem controle até o topo do quique
                f.estado, f.lancado, f.rec_t = "lancado", True, 30
                s.fx.append({"tipo": "poeira", "t": s.t, "x": f.x, "y": 0, "s": 1.4})
                s.texto(f, "quica!")
            else:
                if f.vy > 200 and not f.golpe:
                    f.pouso = 4
                    s.fx.append({"tipo": "poeira", "t": s.t, "x": f.x, "y": 0, "s": 1.0})
                if f.golpe == "pilao" and f.gt <= G["pilao"]["prep"] + CO.PILAO_QUEDA:
                    f.gt = G["pilao"]["prep"] + CO.PILAO_QUEDA          # pousou: pula para o quadro do pouso (a onda)
                    f.pose = dict(golpe_dados("pilao")[0][f.gt])
                    f.gt += 1
                    s.fx.append({"tipo": "onda", "t": s.t, "x": f.x, "y": 0})
                    s.fx.append({"tipo": "poeira", "t": s.t, "x": f.x, "y": 0, "s": 1.8})
                    s.tremor = 6
                f.y, f.vy = 0.0, 0.0
                f.pulos_ar, f.esq_ar = 1, True
                f.quica = f.lancado = False
        # pose fora de golpe
        if not f.golpe:
            f.pose = s.pose_livre(f)
        # rastro na cor do jogador quando voa rápido
        vel = math.hypot(f.vx, f.vy)
        f.rastro = ([(f.x, f.y, dict(f.pose))] + f.rastro)[:10] if (f.lancado and vel > 600) else f.rastro[:max(0, len(f.rastro) - 2)]

    def pose_livre(s, f):
        if f.travado:
            return dict(A.APANHA, face="susto", tool=(4, -56, -100), tool_back=True)
        if f.silhueta():
            if f.no_chao() and f.estado == "preso":
                q = dict(A.APANHA)
                q["dx"] = q.get("dx", 0) + (1.2 if s.t % 2 else -1.2)
                return q
            f.giro = (f.giro + (24 if math.hypot(f.vx, f.vy) > 700 else 8)) % 360
            return dict(A.RODA, spin=-f.giro * (1 if f.vx * f.face < 0 else -1))
        if f.lancado and not f.no_chao() and math.hypot(f.vx, f.vy) > 300:
            f.giro = (f.giro + 14) % 360         # a cor voltou (pode agir), mas ainda rola até agir ou pousar
            return dict(A.RODA, spin=-f.giro * (1 if f.vx * f.face < 0 else -1))
        if f.esq_t > 0:
            if not f.no_chao():
                return dict(A.MERGULHO_AR)
            return dict(A.APANHA, face="esquiva", lean=-24) if f.esq_dir * f.face < 0 else dict(C.POSES["esquiva"])
        if f.pouso:
            return dict(C.POSES["pouso"])
        if not f.no_chao():
            return A.air_pose(f.vy, 4)
        if abs(f.vx) > 60:
            f.dist += abs(f.vx) * DT
            return dict(CORRE[int(f.dist / 9) % len(CORRE)])
        return dict(GUARDA)

    # ----- colisões
    def ret_mundo(s, f, r):
        x0, x1 = (f.x + r[0], f.x + r[2]) if f.face > 0 else (f.x - r[2], f.x - r[0])
        return (x0, f.y + r[1], x1, f.y + r[3])

    def hitboxes_de(s, f):
        if not f.golpe or f.congela:
            return []
        t = f.gt - 1
        _, hb, _ = golpe_dados(f.golpe, f.erro)
        if 0 <= t < len(hb):
            return [s.ret_mundo(f, r) for r in hb[t]]
        return []

    @staticmethod
    def toca(a, b):
        return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]

    def colisoes(s):
        """Tudo é decidido com o estado do começo do tick e aplicado depois: dois golpes no mesmo tick trocam."""
        caixas = {f.nome: s.hitboxes_de(f) for f in s.L}
        golpe = {f.nome: f.golpe for f in s.L}
        chocou, acertos = set(), []
        for a in s.L:
            for b in s.L:
                if a is b or not caixas[a.nome] or not caixas[b.nome] or b.nome in a.alvos:
                    continue
                if any(s.toca(p, q) for p in caixas[a.nome] for q in caixas[b.nome]):
                    par = tuple(sorted((a.nome, b.nome)))
                    if par not in chocou:
                        chocou.add(par)
                        s.choque(a, b)
        presos = {n for par in chocou for n in par}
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
                if b.esq_t > round((ESQ["duracao"] - ESQ["protecao"]) * 60):
                    s.texto(b, "esquivou!", "#2f7a4f")
                    s.log.append(f"t{s.t:4d} {b.nome} esquivou de {G[golpe[a.nome]]['nome']}")
                    continue
                p = hit[0]
                acertos.append((a, b, s.golpe_efetivo(a, golpe[a.nome]), ((max(p[0], corpo[0]) + min(p[2], corpo[2])) / 2,
                                                        (max(p[1], corpo[1]) + min(p[3], corpo[3])) / 2)))
        for a, b, g, ponto in acertos:
            s.acerta(a, b, g, ponto)

    def golpe_efetivo(s, a, nome):
        """O Pilão depois do pouso acerta com os números da ONDA (dano menor, levanta)."""
        g = G[nome]
        if nome == "pilao" and a.gt - 1 >= g["prep"] + CO.PILAO_QUEDA:
            o = g["onda"]
            return dict(g, nome="Pilão (onda)", dano=o["dano"], angulo=o["angulo"], forca=o["forca"], forca_por=o["por"],
                        reacao=o["reacao"], atordoa=None, congela=3)
        return g

    def choque(s, a, b):
        pa, pb = G[a.golpe]["botao"], G[b.golpe]["botao"]
        meio = ((a.x + b.x) / 2, min(a.y, b.y) - 40)
        if pa != pb:
            forte, fraco = (a, b) if pa == "pesado" else (b, a)
            forte.alvos.add(fraco.nome)
            s.log.append(f"t{s.t:4d} choque {pa}×{pb}: {forte.nome} atropela")
            s.acerta(forte, fraco, G[forte.golpe], meio, mult=GJ["choque"]["misto"]["mult"])
            return
        c = GJ["choque"]["leve" if pa == "leve" else "pesado"]
        for f in (a, b):
            f.congela = c["congela"]
            f.golpe = None
            f.estado = "travado"
            f.travado = c["travado"]
            f.vx = -f.face * c["recuo"]
            if c.get("paga_recarga"):
                f.cd_pesado = 54
        s.fx.append({"tipo": "clang", "t": s.t, "x": meio[0], "y": meio[1], "s": 1.0 if pa == "leve" else 1.7})
        s.textos.append({"t": s.t, "x": meio[0], "y": meio[1] - 60, "txt": "CLANG!", "cor": "#b3261e"})
        s.tremor = 4 if pa == "leve" else 10
        s.log.append(f"t{s.t:4d} CHOQUE {pa}×{pb} entre {a.nome} e {b.nome}")

    def acerta(s, a, b, g, ponto, mult=1.0):
        a.acertou = True
        if g.get("paira") and not a.no_chao():
            a.paira = g["paira"]              # acertar a Roda segura você no ar junto com o alvo
            a.vy = min(a.vy, 0.0)
        st = g["congela"]
        a.congela = max(a.congela, st)
        b.congela = max(b.congela, st)
        sem_ctrl = b.preso > 0 or b.semctrl > 0 or b.estado in ("lancado", "preso")
        b.seq = b.seq + 1 if sem_ctrl else 1
        if b.golpe and G[b.golpe]["botao"] == "pesado" and b.gt <= G[b.golpe]["prep"]:
            s.texto(b, "INTERROMPIDO!", "#c98a00")
            s.log.append(f"t{s.t:4d} {b.nome}: {G[b.golpe]['nome']} INTERROMPIDO")
        b.golpe = None
        b.esq_t = 0
        dano = g["dano"] * mult
        b.pct += dano
        v = min(g["forca"] + b.pct * g["forca_por"], ARR["forca_max"]) * mult
        ang = math.radians(g["angulo"])
        b.vx = a.face * v * math.cos(ang)
        b.vy = -v * math.sin(ang)
        prot = b.seq >= GJ["protecao"]["garantidos_max"]
        b.preso = b.semctrl = 0
        if g.get("atordoa"):
            b.preso = GJ["protecao"]["preso_depois"] if prot else g["atordoa"]
            b.estado = "preso"
        else:
            sc = min(CTRL["arremesso"]["sem_controle_base"] + b.pct * CTRL["arremesso"]["sem_controle_por"],
                     CTRL["arremesso"]["sem_controle_max"])
            b.semctrl = GJ["protecao"]["preso_depois"] if prot else round(sc * 60)
            b.estado, b.lancado, b.rec_t = "lancado", True, 30
            b.esq_ar = True          # ser lançado devolve a esquiva aérea
            b.quica = g["reacao"] == "cravado"
        if prot:
            b.esq_ar = True
        if g.get("atordoa") and b.no_chao() and g["reacao"] == "encolhe":
            b.vy = 0.0                        # encolhe no chão: desliza, não sai do chão
        elif b.vy < 0 and b.y >= 0:
            b.y = -0.5
        b.face = -a.face
        b.pose = s.pose_livre(b)              # já na pose de quem apanha (a congelada não atualiza a pose)
        pesado = g["botao"] == "pesado"
        s.fx.append({"tipo": "estrela", "t": s.t, "x": ponto[0], "y": ponto[1], "s": 1.8 if pesado else 1.0,
                     "vida": 6 if pesado else 4})
        if pesado:
            s.tremor = 6
            s.fx.append({"tipo": "poeira", "t": s.t, "x": ponto[0], "y": 0, "s": 1.5})
        s.textos.append({"t": s.t, "x": b.x + 46 * a.face, "y": b.y - 70, "txt": f"+{dano:.0f}%", "cor": "#b3261e"})
        s.log.append(f"t{s.t:4d} {a.nome} acerta {g['nome']} em {b.nome} ({b.pct:.0f}%, seq {b.seq}"
                     f"{', proteção' if prot else ''}; {'preso ' + str(b.preso) if b.preso else 'sem controle ' + str(b.semctrl)} t)")

    def roda(s):
        while s.t < s.dur:
            s.passo()
        return s.log


# ---------------------------------------------------------------- desenho
W, H, SS = 1280, 720, 2
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FT = {k: ImageFont.truetype(p, z * SS) for k, p, z in (("T", FB, 30), ("S", FR, 18), ("B", FB, 18), ("p", FB, 15),
                                                      ("txt", FB, 22), ("G", FB, 46))}
CHAO_Y = 560


def rgb(h, a=255):
    return CO.rgb(h, a)


def tela(cena, x, y, shake=(0, 0)):
    k = cena.cam["k"]
    return ((W / 2 + (x - cena.cam["cx"]) * k + shake[0]) * SS, (CHAO_Y + (y - cena.cam["cy"]) * k + shake[1]) * SS)


def estrela(d, cx, cy, r, cor_borda="#f2c84b", n=8, alpha=255):
    pts = []
    for i in range(n * 2):
        a = math.pi * i / n
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr))
    d.polygon(pts, fill=(255, 255, 255, alpha), outline=rgb(cor_borda, alpha), width=max(2, int(r * 0.08)))


def quadro(cena, slow=False, cabecalho=True):
    k = cena.cam["k"]
    sh = (((cena.tremor % 2) * 2 - 1) * cena.tremor * 0.9, 0) if cena.tremor else (0, 0)
    im = Image.new("RGBA", (W * SS, H * SS), rgb("#efe7d8"))
    d = ImageDraw.Draw(im)
    # chão em blocos de 64 px
    gy = tela(cena, 0, 0, sh)[1]
    d.rectangle((0, min(gy, H * SS), W * SS, H * SS), fill=rgb("#d9c7a6"))
    x0w = cena.cam["cx"] - W / 2 / k - 64
    bx = math.floor(x0w / 64) * 64
    while bx < cena.cam["cx"] + W / 2 / k + 64:
        p = tela(cena, bx, 0, sh)
        d.line((p[0], gy, p[0], gy + 22 * SS), fill=rgb("#bfa982"), width=2 * SS)
        bx += 64
    d.line((0, gy, W * SS, gy), fill=rgb("#8f7a55"), width=3 * SS)
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ld = ImageDraw.Draw(lay)
    # traços dos golpes (atrás dos bonecos)
    for tr in cena.tracos:
        idade = cena.t - tr["t"]
        if idade < 0 or idade > GJ["rastro_ticks"]:
            continue
        al = int(230 * (1 - idade / (GJ["rastro_ticks"] + 1)))
        pts = [tela(cena, x, y, sh) for x, y in tr["pts"]]
        if len(pts) > 1:
            w = int(tr["w"] * k * SS * (1 - 0.5 * idade / GJ["rastro_ticks"]))
            ld.line(pts, fill=rgb(tr["cor"], al), width=w + 6 * SS, joint="curve")
            ld.line(pts, fill=(255, 250, 236, al), width=w, joint="curve")
    im.alpha_composite(lay)
    d = ImageDraw.Draw(im)
    # efeitos de chão
    for e in cena.fx:
        idade = cena.t - e["t"]
        if e["tipo"] == "poeira" and 0 <= idade < 14:
            for ox, r in ((-26, 7), (-12, 10), (0, 12), (13, 10), (27, 7)):
                cx, cy = tela(cena, e["x"] + ox * e["s"] * (1 + idade / 10), -r * 0.6 - idade * 0.6, sh)
                rr = r * e["s"] * k * SS * (1 - idade / 18)
                d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), fill=rgb("#f4ecdc", int(230 * (1 - idade / 14))))
        if e["tipo"] == "onda" and 0 <= idade < 9:
            for lado in (-1, 1):
                cx, cy = tela(cena, e["x"] + lado * (20 + idade * 11), -6, sh)
                rr = (10 + idade * 2) * k * SS
                d.arc((cx - rr, cy - rr, cx + rr, cy + rr), 200 if lado < 0 else 270, 270 if lado < 0 else 340,
                      fill=rgb("#fffaf0", int(255 * (1 - idade / 9))), width=4 * SS)
    # bonecos (rastro na cor do jogador quando voam)
    for f in sorted(cena.L, key=lambda f: 0 if f.silhueta() else 1):     # quem apanha atrás, quem bate na frente
        for i, (x, y, p) in reversed([(j, f.rastro[j * 3]) for j in (1, 2, 3) if len(f.rastro) > j * 3]):
            lay = Image.new("RGBA", im.size, (0, 0, 0, 0))
            px, py = tela(cena, x, y, sh)
            CO.boneco(ImageDraw.Draw(lay), p, px, py, k * SS, f.face, f.cor, silhueta=f.cor)
            a = (0, 85, 50, 25)[i]
            lay.putalpha(lay.getchannel("A").point(lambda v, a=a: v * a // 255))
            im.alpha_composite(lay)
        d = ImageDraw.Draw(im)
        px, py = tela(cena, f.x, f.y, sh)
        CO.boneco(d, f.pose, px, py, k * SS, f.face, f.cor, silhueta=f.silhueta())
        # sombra no chão quando no ar
        if f.y < -4:
            sx, sy = tela(cena, f.x, 0, sh)
            rr = max(8, 26 + f.y * 0.08) * k * SS
            d.ellipse((sx - rr, sy - 5 * SS, sx + rr, sy + 5 * SS), fill=rgb("#8f7a55", 90))

    # rótulos (nome e %) por cima de todos os corpos; se dois se encostam, o de trás sobe
    feitos = []
    for f in sorted(cena.L, key=lambda f: f.x):
        lx, ly = tela(cena, f.x, f.y - 112, sh)
        ly -= 26 * SS
        lab = f"{f.nome} {f.pct:.0f}%"
        tw = d.textlength(lab, font=FT["p"])
        r = [lx - tw / 2 - 8 * SS, ly - 4 * SS, lx + tw / 2 + 8 * SS, ly + 20 * SS]
        while any(r[0] < q[2] + 4 * SS and q[0] < r[2] + 4 * SS and r[1] < q[3] and q[1] < r[3] for q in feitos):
            r[1] -= 26 * SS
            r[3] -= 26 * SS
        feitos.append(r)
        d.rounded_rectangle(r, 6 * SS, fill=rgb(f.cor))
        d.text((lx - tw / 2, r[1] + 4 * SS), lab, fill=rgb("#ffffff"), font=FT["p"])
    # estrelas e clang
    for e in cena.fx:
        idade = cena.t - e["t"]
        if e["tipo"] == "estrela" and 0 <= idade < e["vida"]:
            cx, cy = tela(cena, e["x"], e["y"], sh)
            estrela(d, cx, cy, (26 - idade * 3) * e["s"] * k * SS)
        if e["tipo"] == "clang" and 0 <= idade < 10:
            cx, cy = tela(cena, e["x"], e["y"], sh)
            estrela(d, cx, cy, (34 - idade * 2.5) * e["s"] * k * SS, "#d9433b", 10)
            for i in range(8):
                a = i * math.pi / 4 + 0.3
                r0, r1 = (20 + idade * 9) * e["s"] * k * SS, (30 + idade * 11) * e["s"] * k * SS
                d.line((cx + math.cos(a) * r0, cy + math.sin(a) * r0, cx + math.cos(a) * r1, cy + math.sin(a) * r1),
                       fill=rgb("#f2c84b"), width=3 * SS)
    for tx_ in cena.textos:
        idade = cena.t - tx_["t"]
        if 0 <= idade < 20:
            cx, cy = tela(cena, tx_["x"], tx_["y"] - idade * 1.2, sh)
            tw = d.textlength(tx_["txt"], font=FT["txt"])
            d.text((cx - tw / 2, cy), tx_["txt"], fill=rgb(tx_["cor"], int(255 * min(1, (20 - idade) / 6))),
                   font=FT["txt"], stroke_width=3 * SS, stroke_fill=rgb("#fffaf0", int(255 * min(1, (20 - idade) / 6))))
    # cabeçalho e HUD
    if cabecalho:
        d.text((24 * SS, 16 * SS), cena.titulo, fill=rgb("#262320"), font=FT["T"])
        d.text((24 * SS, 56 * SS), cena.sub, fill=rgb("#5d574f"), font=FT["S"])
    y = 650
    x = 24
    for f in cena.L:
        fa = f.fase()
        d.rounded_rectangle((x * SS, y * SS, (x + 16) * SS, (y + 16) * SS), 3 * SS, fill=rgb(f.cor))
        if f.golpe:
            st = f"{G[f.golpe]['nome']}  t{max(0, f.gt - 1)}  {fa}"
            cor = CO.COR.get(fa, "#262320")
        elif f.silhueta():
            st, cor = ("preso" if f.preso else "sem controle"), "#8f7a55"
        elif f.travado:
            st, cor = "travado (choque)", "#b3261e"
        elif f.esq_t > 0:
            st, cor = "esquiva", "#2f7a4f"
        else:
            st, cor = "livre", "#5d574f"
        d.text(((x + 24) * SS, (y - 2) * SS), st, fill=rgb(cor), font=FT["B"])
        x += 330
    d.text(((W - 300) * SS, 690 * SS), f"tick {cena.t}  ·  {cena.t / 60:.2f} s" + ("   ·   ×¼" if slow else ""),
           fill=rgb("#5d574f"), font=FT["B"])
    if slow:
        tw = d.textlength("CÂMERA LENTA ×¼", font=FT["T"])
        d.text((W * SS - tw - 24 * SS, 16 * SS), "CÂMERA LENTA ×¼", fill=rgb("#b3261e"), font=FT["T"])
    return im.convert("RGB").resize((W, H), Image.LANCZOS)


def registra_tracos(cena):
    """Depois de cada tick: guarda o pedaço de traço dos golpes no ativo (e no último tick do preparo)."""
    for f in cena.L:
        if not f.golpe or f.congela:
            continue
        t = f.gt - 1
        fa = CO.fase_do_tick(f.golpe, t, f.erro) if t >= 0 else None
        prep = G[f.golpe]["prep"]
        if not (fa == "ativo" or t == prep - 1) or t < 1:
            continue
        if f.golpe == "pilao" and t >= prep + CO.PILAO_QUEDA:
            continue
        fr, _, _ = golpe_dados(f.golpe, f.erro)
        pts = []
        for i in range(7):
            p = CO.lerp(fr[t - 1], fr[t], i / 6)
            c = CO.juntas(p)["ferro_c"]
            pts.append((f.x + f.face * c[0], f.y + c[1]))
        cena.tracos.append({"t": cena.t, "pts": pts, "w": 22, "cor": f.cor})


# ---------------------------------------------------------------- cenas (roteiro de BOTÕES)
def cenas():
    L = Lutador
    out = []
    # 1 — troca de leves: A entra e erra (B esquiva para trás), B volta e faz a sequência inteira
    out.append(Cena("1 · Troca de leves", "Azul cutuca; Rosa esquiva ATRAVESSANDO e pune pelas costas: Cutucão → Batida → Revés",
                    [L("Azul", "azul", -110, 1, 20), L("Rosa", "rosa", 60, -1, 20)],
                    [(8, "Azul", "anda", 1), (18, "Azul", "anda", 0), (21, "Azul", "leve"), (23, "Rosa", "esquiva", "frente"),
                     (34, "Rosa", "vira"), (35, "Rosa", "leve"), (41, "Rosa", "leve"), (47, "Rosa", "leve")],
                    150, lento=(18, 75)))
    # 2 — pesado errado é punido: Azul solta a Marretada de longe, Rosa recua, entra e pune com Emenda
    out.append(Cena("2 · Pesado errado é punido", "Marretada no vazio fica presa 30 ticks; Rosa entra com Cutucão → Batida → EMENDA",
                    [L("Azul", "azul", -40, 1, 30), L("Rosa", "rosa", 80, -1, 30)],
                    [(8, "Azul", "pesado"), (14, "Rosa", "esquiva", "tras"), (40, "Rosa", "anda", -1), (52, "Rosa", "anda", 0),
                     (54, "Rosa", "leve"), (60, "Rosa", "leve"), (66, "Rosa", "pesado")], 160, lento=(50, 110), cam={"cx": 40, "k": 1.75}))
    # 3 — rasteira, gancho e perseguição: o 3º acerto já não prende; Rosa escapa do Meteoro com a esquiva devolvida
    out.append(Cena("3 · Rasteira → Gancho → perseguição", "Rasteira → Gancho é garantido; no ar é leitura: Rosa recupera a cor e não reage → Roda → Meteoro → quica",
                    [L("Azul", "azul", -30, 1, 40), L("Rosa", "rosa", 42, -1, 40)],
                    [(10, "Azul", "leve", "baixo"), (16, "Azul", "leve", "cima"), (24, "Azul", "pulo", 12), (25, "Azul", "anda", 1), (36, "Azul", "anda", 0),
                     (34, "Azul", "leve"), (44, "Azul", "leve", "baixo")],
                    150, lento=(8, 80), cam={"cx": 20, "k": 1.75}))
    # 4 — anti-aéreo: Azul salta curto e tenta o Pilão em cima de Rosa; Rosa responde com o Gancho e INTERROMPE
    out.append(Cena("4 · Pilão × Gancho (anti-aéreo)", "Quem para no ar para preparar fica exposto: o Gancho pega o Pilão no preparo",
                    [L("Azul", "azul", -135, 1, 30), L("Rosa", "rosa", 40, -1, 30)],
                    [(4, "Azul", "anda", 1), (14, "Azul", "pulo", 1), (14, "Azul", "anda", 0), (24, "Azul", "pesado"),
                     (25, "Rosa", "leve", "cima")], 130, lento=(20, 60), cam={"cx": 0, "k": 1.75}))
    # 5 — choque de marretas: leve × leve e depois pesado × pesado
    out.append(Cena("5 · Choque de marretas", "Leve × leve: CLANG, os dois voltam no mesmo tick. Pesado × pesado: os dois pagam a recarga",
                    [L("Azul", "azul", -58, 1, 10), L("Rosa", "rosa", 58, -1, 10)],
                    [(10, "Azul", "leve"), (10, "Rosa", "leve"), (60, "Azul", "pesado"), (60, "Rosa", "pesado")],
                    150, lento=[(8, 30), (78, 104)]))
    # 6 — lançado que escapa: Gancho joga Rosa para cima, Azul persegue com a Roda, Rosa usa a esquiva devolvida e pune
    out.append(Cena("6 · Lançado escapa com a esquiva devolvida", "Rosa é lançada; quando a cor volta, esquiva pela Roda de Azul e pune: Roda → Meteoro",
                    [L("Azul", "azul", -30, 1, 30), L("Rosa", "rosa", 46, -1, 60)],
                    [(6, "Azul", "leve", "cima"), (16, "Azul", "pulo", 12), (17, "Azul", "anda", 1), (22, "Azul", "anda", 0),
                     (31, "Azul", "leve"), (33, "Rosa", "esquiva", "baixo-frente"),
                     (44, "Rosa", "vira"), (45, "Rosa", "leve"), (52, "Rosa", "leve", "baixo")],
                    170, lento=(20, 80), cam={"cx": 60, "k": 1.75}))
    # 7 — festa a 3: Verde chega correndo e interrompe a Marretada de Azul em Rosa
    out.append(Cena("7 · Festa a 3", "Azul prepara a Marretada em Rosa; Verde chega correndo com o Aríete e INTERROMPE",
                    [L("Azul", "azul", -20, 1, 30), L("Rosa", "rosa", 96, -1, 30), L("Verde", "verde", -330, 1, 30)],
                    [(6, "Azul", "pesado"), (2, "Verde", "anda", 1), (20, "Verde", "leve")], 130, lento=(14, 50),
                    cam={"cx": -60, "k": 1.75}))
    return out


def garantias():
    """Confere a promessa da bíblia: se o 1º golpe da rota acerta, os seguintes acertam (qualquer distância, 0–150 %)."""
    rotas = [("Cutucão → Batida → Revés", ["leve", "leve", "leve"], None, 0),
             ("Cutucão → Batida → Emenda", ["leve", "leve", "pesado"], None, 0),
             ("Rasteira → Gancho", [("leve", "baixo"), ("leve", "cima")], None, 0),
             ("Roda → Meteoro", ["leve", ("leve", "baixo")], None, -200)]
    ok_total = True
    for nome, botoes, _, alt in rotas:
        linha = []
        for pct in (0, 50, 100, 150):
            primeiras, completas = 0, 0
            for d in range(20, 140, 2):
                a, b = Lutador("A", "azul", 0, 1, 0), Lutador("B", "rosa", d, -1, pct)
                a.y = b.y = float(alt)
                rot = []
                for i, bt in enumerate(botoes):
                    bt = bt if isinstance(bt, tuple) else (bt,)
                    rot += [(2 + i * 4 + k, "A") + bt for k in range(0, 40, 4)] if i else [(2, "A") + bt]
                c = Cena("", "", [a, b], rot, 90)
                c.L[0].pulo_hold = c.L[1].pulo_hold = 0
                if alt:
                    for f in c.L:
                        f.pulos_ar = 0
                log = c.roda()
                hits = [ln for ln in log if " acerta " in ln]
                g0 = c.resolve(Lutador("x", "azul", 0, 1), *(botoes[0] if isinstance(botoes[0], tuple) else (botoes[0], None))) \
                    if not alt else "roda"
                # estrito (corrigido na C3): os N primeiros golpes começados são os N primeiros acertos, em ordem —
                # antes contava acertos soltos em 90 ticks e uma rota quebrada que reacertava o Cutucão passava
                comecou = [ln.split(": ", 1)[1] for ln in log if " A: " in ln][:len(botoes)]
                acertou = [ln.split(" acerta ")[1].split(" em ")[0] for ln in hits][:len(botoes)]
                if hits and int(hits[0][1:5]) <= 2 + CO.total(g0):
                    primeiras += 1
                    if acertou == comecou and len(acertou) == len(botoes):
                        completas += 1
            linha.append(f"{pct:3d}%: {completas}/{primeiras}")
            ok_total &= completas == primeiras
        print(f"{nome:28s} " + "   ".join(linha))
    return ok_total


def simula(cena, render_dir=None, slow=False):
    cena.tracos = []
    paths = []
    while cena.t < cena.dur:
        cena.passo()
        registra_tracos(cena)
        if render_dir:
            p = os.path.join(render_dir, f"{cena.t:05d}.png")
            quadro(cena, slow).save(p)
            paths.append(p)
    return paths


def cartao(cena, n):
    im = Image.new("RGB", (W * SS, H * SS), CO.rgb("#efe7d8")[:3])
    d = ImageDraw.Draw(im)
    d.text((80 * SS, 280 * SS), cena.titulo, fill=(38, 35, 32), font=FT["G"])
    d.text((80 * SS, 350 * SS), cena.sub, fill=(93, 87, 79), font=FT["S"])
    d.text((80 * SS, 400 * SS), "boneco simples · tempos reais (60 ticks = 1 s) · depois repete em câmera lenta ×¼",
           fill=(93, 87, 79), font=FT["S"])
    return im.resize((W, H), Image.LANCZOS)


def video(sel):
    shutil.rmtree(TMP, ignore_errors=True)
    os.makedirs(TMP)
    seq = []
    for i, cena in enumerate(cenas(), 1):
        if sel and i not in sel:
            continue
        d = os.path.join(TMP, f"c{i}")
        os.makedirs(d)
        cp = os.path.join(d, "cartao.png")
        cartao(cena, i).save(cp)
        seq += [cp] * 75
        reais = simula(cena, d)
        seq += reais + [reais[-1]] * 20
        if cena.lento:
            c2 = cenas()[i - 1]
            dl = os.path.join(TMP, f"c{i}l")
            os.makedirs(dl)
            lent = simula(c2, dl, slow=True)
            for a, b in (cena.lento if isinstance(cena.lento, list) else [cena.lento]):
                for p in lent[a:b]:
                    seq += [p] * 4
                seq += [lent[b - 1]] * 24
        print(f"cena {i}: {len(reais)} ticks", flush=True)
    lst = os.path.join(TMP, "lista")
    os.makedirs(lst)
    for j, p in enumerate(seq):
        os.link(p, os.path.join(lst, f"{j:06d}.png"))
    saida = os.path.join(OUT, "animatic_combate.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "60", "-i", os.path.join(lst, "%06d.png"),
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", saida], check=True)
    print(saida, f"{len(seq) / 60:.1f} s")


if __name__ == "__main__":
    args = sys.argv[1:]
    if args and args[0] == "log":
        for i, c in enumerate(cenas(), 1):
            c.tracos = []
            print(f"--- {c.titulo}")
            for ln in c.roda():
                print("  " + ln)
        sys.exit(0)
    if args and args[0] == "garantias":
        sys.exit(0 if garantias() else 1)
    if args and args[0] == "trace":
        c = cenas()[int(args[1]) - 1]
        a0, a1 = (int(x) for x in args[2].split("-")) if len(args) > 2 else (0, c.dur)
        while c.t < c.dur:
            c.passo()
            if a0 <= c.t <= a1:
                ln = []
                for f in c.L:
                    st = f"{G[f.golpe]['nome'][:6]}{f.gt - 1}{(c.fase_(f) or '')[:2]}" if f.golpe else (
                        "pr" + str(f.preso) if f.preso else "sc" + str(f.semctrl) if f.semctrl else
                        "es" + str(f.esq_t) if f.esq_t else f.estado[:4])
                    hb = c.hitboxes_de(f)
                    hb = " hb" + ",".join(f"({r[0]:.0f},{r[1]:.0f},{r[2]:.0f},{r[3]:.0f})" for r in hb) if hb else ""
                    ln.append(f"{f.nome[:2]} x{f.x:6.1f} y{f.y:6.1f} v{f.vx:5.0f},{f.vy:5.0f} {st}{hb}")
                print(f"{c.t:3d} " + " | ".join(ln))
        for ln in c.log:
            print(ln)
        sys.exit(0)
    sel = {int(x) for x in args[0].split(",")} if args else set()
    video(sel)
