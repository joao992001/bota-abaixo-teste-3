"""Camada de atuação (2026-12-14): o que deixa a capivara viva POR CIMA da coreografia.

A coreografia (coreografia.py / golpes.json) manda no tempo e na marreta: caixas de acerto, alcance e combos.
Esta camada só mexe no corpo, por isso os combos continuam garantidos:
1. Pés de verdade: cada pé fica plantado no chão (no mundo) e dá passo, levantando em arco, quando fica longe do
   lugar que a pose pede. Dentro de um golpe o pé olha 2 ticks à frente, para pousar junto com o acerto.
   Se as pernas abrem, o quadril desce para os pés alcançarem o chão. Acabou o "patinar".
2. Molas: o tronco chega na pose no tick certo e depois passa do ponto e volta (follow-through).
   A cabeça atrasa do tronco e do passo. Orelhas e capacete sacodem com atraso.
3. Exagero por golpe: preparo mais carregado e acerto mais comprometido, só no corpo e na cabeça.
4. Tremor do acerto: na congelada, quem apanha treme; as molas param junto com o tempo.
5. Respiração na guarda.
Refino 3 (2026-12-14): Cutucão, Batida e Revés têm um desenho por tick feito à mão na coreografia (CO.DESENHADOS);
para eles esta camada NÃO soma exagero nem molas no tronco (o desenho já tem), só pés, orelhas e capacete, e mais:
6. Congelada viva: nos ticks congelados do acerto a marreta fica cravada, mas o corpo segue em sequência
   (quadril chega primeiro, depois o peito, por último a cabeça) até a pose do tick seguinte; quem bate treme pouco.
7. Quadro esticado: no tick do acerto, cópias da marreta no caminho que ela fez em 1 tick (some no tick seguinte).
8. Giro do Revés: rastro de rodopio enquanto o corpo gira (os pés dão passos girando; de costas o desenho espelha).
"""
import math

import animatic as AN
import capivara as C

CO = AN.CO

PERNA = sum(C.RIG["leg"][:2]) - 0.4      # coxa + canela, com folga
PASSO_T = 3                              # ticks de um passo
PASSO_ERRO = 5.0                         # px: pé plantado longe do lugar pedido -> passo
PASSO_ALTO = 5.5                         # px: altura máxima do pé no passo
OLHA = 2                                 # dentro de um golpe, o pé mira a pose de 2 ticks à frente

# exagero (somado à pose da coreografia): só corpo e cabeça; a marreta (pose["tool"]) não muda
EXAGERO = {
    "cutucao": {"prep": dict(lean=-3, curva=-10, dy=3, head=-4, sq=1.03), "ativo": dict(lean=2, curva=10, dy=3, head=6, sq=0.95)},
    "batida": {"prep": dict(lean=-4, curva=-16, dy=-1, head=-8, sq=1.06), "ativo": dict(lean=3, curva=16, dy=5, head=8, sq=0.9)},
    "reves": {"prep": dict(lean=-4, curva=-12, dy=4, head=-10, sq=0.97), "ativo": dict(lean=2, curva=10, dy=3, head=8, sq=0.95)},
}
APANHA = dict(curva=-12, head=-6)        # quem apanha arqueia para trás (o tranco)


class Segue:
    """Chega no alvo no tick certo e depois passa do ponto e volta (mola chutada pela mudança do alvo)."""

    def __init__(s, k, c, ganho):
        s.k, s.c, s.g = k, c, ganho
        s.x = s.v = 0.0
        s.ant = None

    def passo(s, alvo):
        d = 0.0 if s.ant is None else alvo - s.ant
        s.ant = alvo
        s.x += s.v
        s.v += s.k * -s.x - s.c * s.v + s.g * d
        return alvo + s.x

    def encaixa(s):
        """O golpe chegou: a pose bate exata neste tick (sem a sobra do preparo); a passada do ponto vem depois."""
        s.x = s.v = 0.0


class Atrasa:
    """Fica para trás na hora (deslocamento imediato) e alcança com uma balançada (orelha, cabeça, capacete)."""

    def __init__(s, k, c, lim):
        s.k, s.c, s.lim = k, c, lim
        s.x = s.v = 0.0

    def passo(s, empurrao):
        s.x += empurrao
        s.v += s.k * -s.x - s.c * s.v
        s.x = max(-s.lim, min(s.lim, s.x + s.v))
        return s.x


def _estado(f):
    if not hasattr(f, "_at"):
        f._at = {"lean": Segue(0.4, 0.45, 0.15), "curva": Segue(0.4, 0.42, 0.25), "tronco": Atrasa(0.3, 0.35, 14), "dy": Segue(0.4, 0.45, 0.25), "sq": Segue(0.45, 0.45, 0.12),
                 "cab": Atrasa(0.32, 0.38, 16), "ore": Atrasa(0.22, 0.2, 22), "cap": Atrasa(0.35, 0.3, 3.5),
                 "pes": None, "x": f.x, "vx": 0.0, "face": f.face, "cab_abs": None, "dy_ant": 0.0, "vis": None}
    return f._at


def _fase(f):
    """('prep', 0..1) | ('ativo', 1) | (None, 0) para o tick mostrado do golpe."""
    if not f.golpe:
        return None, 0.0
    g = AN.G[f.golpe]
    t = f.gt - 1
    if t < g["prep"]:
        return "prep", (t + 1) / g["prep"]
    if t < g["prep"] + g["ativo"]:
        return "ativo", 1.0
    return None, 0.0


def _pes_pedidos(f, pose):
    """Onde a pose quer os pés, no mundo. Dentro de um golpe, olha OLHA ticks à frente (pose e passo do golpe)."""
    feet, xr, fl = pose["feet"], f.x, _lado(pose)
    if f.golpe and f.no_chao():
        fr, _, (rdx, _) = AN.golpe_dados(f.golpe, f.erro)
        t = f.gt - 1
        t2 = min(len(fr) - 1, t + OLHA)
        feet, fl = fr[t2]["feet"], _lado(fr[t2])
        xr = f.x + f.face * sum(rdx[t + 1:t2 + 1])
    return [(xr + f.face * fl * fx, fy, fa) for fx, fy, fa in feet]


def _lado(pose):
    """+1 de frente para onde olha, -1 de costas (meia-volta do giro: o desenho espelha)."""
    return -1 if pose.get("flip", 1.0) < 0 else 1


def _anda_pes(f, at, pose, livre):
    """Pés plantados no mundo; passo em arco quando o pé fica longe do pedido. Devolve os pés da pose (relativos)."""
    if livre or at["face"] != f.face:
        at["pes"] = None
        return pose["feet"]
    alvo = _pes_pedidos(f, pose)
    if at["pes"] is None:
        at["pes"] = [{"x": a[0], "a": a[2], "t": -1, "x0": a[0], "a0": a[2]} for a in alvo]
    pes = at["pes"]
    erros = [abs(alvo[i][0] - pes[i]["x"]) for i in range(2)]
    andando = [p["t"] >= 0 for p in pes]
    for i in sorted(range(2), key=lambda i: -erros[i]):
        if not andando[i] and erros[i] > PASSO_ERRO and (not any(andando) or erros[i] > 3 * PASSO_ERRO):
            pes[i].update(t=0, x0=pes[i]["x"], a0=pes[i]["a"])
            andando[i] = True
    out = []
    fl = f.face * _lado(pose)
    for i, p in enumerate(pes):
        ax, ay, aa = alvo[i]
        if p["t"] >= 0:
            p["t"] += 1
            u = min(1.0, p["t"] / PASSO_T)
            e = u * u * (3 - 2 * u)
            p["x"] = p["x0"] + (ax - p["x0"]) * e
            p["a"] = p["a0"] + (aa - p["a0"]) * e
            alto = min(PASSO_ALTO, 1.5 + 0.3 * abs(ax - p["x0"])) * math.sin(math.pi * u)
            if u >= 1:
                p["t"] = -1
            out.append(((p["x"] - f.x) * fl, ay - alto, p["a"] - 10 * math.sin(math.pi * u)))
        else:
            out.append(((p["x"] - f.x) * fl, ay, p["a"]))
    return out


def _agacha(p):
    """Quanto o quadril precisa descer para os dois pés alcançarem o chão (pernas abertas -> quadril baixo)."""
    sq = p.get("sq", 1.0)
    sx, sy = 1 / sq ** 0.5, sq ** 0.5
    lean = math.radians(p.get("lean", 0))
    precisa = 0.0
    for side, (fx, fy, fa) in zip(("b", "f"), p["feet"]):
        hx, hy = C.RIG["hp_" + side]
        hx, hy = hx * sx, hy * sy
        jx = p.get("dx", 0) + hx * math.cos(lean) - hy * math.sin(lean)
        jy = -C.RIG["hip_h"] + p.get("dy", 0) + hx * math.sin(lean) + hy * math.cos(lean)
        ax, ay = fx - 3.5 * math.sin(math.radians(fa)), fy - 3.5 * math.cos(math.radians(fa))
        h = abs(ax - jx)
        v = math.sqrt(max(0.0, PERNA * PERNA - h * h))
        precisa = max(precisa, (ay - v) - jy)
    return min(9.0, max(0.0, precisa))


def _desenhado(f):
    return f.golpe in CO.DESENHADOS


def _mistura(a, b, u):
    """Congelada: cada grupo de juntas anda para a pose seguinte no seu tempo (quadril → peito → cabeça)."""
    v = dict(a)
    grupos = ((("lean", "dx", "dy", "sq"), min(1.0, u * 1.6)), (("curva", "ombro"), u), (("head", "pescoco"), u ** 1.7))
    for ks, w in grupos:
        for k in ks:
            x0, x1 = a.get(k, CO.DEFP.get(k)), b.get(k, CO.DEFP.get(k))
            if isinstance(x0, (tuple, list)):
                v[k] = tuple(p + (q - p) * w for p, q in zip(x0, x1))
            else:
                v[k] = x0 + (x1 - x0) * w
    return v


def _fantasmas(t0, t1, n=4):
    """Cópias da marreta no caminho de 1 tick (mesma interpolação do traço e da caixa de acerto)."""
    out = []
    for i in range(1, n + 1):
        u = i / (n + 1)
        out.append((t0[0] + (t1[0] - t0[0]) * u, t0[1] + (t1[1] - t0[1]) * u, t0[2] + (t1[2] - t0[2]) * u,
                    0.16 + 0.34 * u))
    return out


def atua(cena):
    """Chamar depois de cena.passo(): põe f.pose_vis em cada lutador."""
    for f in cena.L:
        at = _estado(f)
        p = dict(f.pose)
        parado = at.get("cong", 0) > 0                   # congelado desde o tick anterior (no tick do acerto a pose já andou)
        at["cong"] = f.congela
        if parado and at["vis"] is not None:             # o tempo parou: as molas também; quem apanha treme
            v = dict(at["vis"])
            imp = at.get("imp")
            if imp and not f.silhueta():                 # 6. congelada viva de quem bate
                imp["k"] += 1
                u = imp["k"] / (imp["n"] + 1)
                v = _mistura(imp["p0"], imp["p1"], u)
                v["tool"] = imp["p0"]["tool"]            # a marreta fica cravada
                v["ear"] = imp["p0"].get("ear", 0) + (imp["p1"].get("ear", 0) - imp["p0"].get("ear", 0)) * u \
                    + at["ore"].passo(0.0)
                v["helmet_dy"] = imp["p0"].get("helmet_dy", 0) + at["cap"].passo(0.0)
                v["dx"] = v.get("dx", 0) + (0.9 if cena.t % 2 else -0.9) * (1 - u)
                if imp["k"] == 1 and imp.get("fant"):
                    v["ghosts"] = [(x, y, a, op * 0.45) for x, y, a, op in imp["fant"][-2:]]
                else:
                    v.pop("ghosts", None)
                at["vis"] = v
            if f.silhueta():
                v["dx"] = v.get("dx", 0) + (2.4 if cena.t % 2 else -2.4)
            f.pose_vis = v
            continue
        at["imp"] = None
        vx = f.x - at["x"]
        ax = (vx - at["vx"]) * f.face
        at["x"], at["vx"] = f.x, vx
        correndo = not f.golpe and abs(f.vx) > 60
        livre = (not f.no_chao()) or f.esq_t > 0 or p.get("spin") or correndo or f.estado == "lancado"
        desenho = _desenhado(f)
        # 3. exagero do golpe
        fase, u = _fase(f)
        if fase == "ativo" and at.get("fase") == "prep":
            for k in ("lean", "curva", "sq", "dy"):
                at[k].encaixa()
            at["cab"].x = at["cab"].v = 0.0             # a cabeça também chega junto no acerto
            at["cab_abs"] = None
        contato = fase == "ativo" and at.get("fase") == "prep"
        at["fase"] = fase
        if fase and not desenho:
            for k, d in EXAGERO.get(f.golpe, {}).get(fase, {}).items():
                base = p.get(k, 1.0 if k == "sq" else 0.0)
                p[k] = base * (1 + (d - 1) * u) if k == "sq" else base + d * u
        if f.silhueta() and not livre:
            for k, d in APANHA.items():
                p[k] = p.get(k, 0) + d
        # 5. respiração na guarda
        if not f.golpe and not livre and not f.silhueta() and abs(vx) < 0.5:
            r = math.sin(2 * math.pi * cena.t / 46)
            p["sq"] = p.get("sq", 1.0) * (1 + 0.022 * r)
            p["head"] = p.get("head", 0) + 1.6 * math.sin(2 * math.pi * cena.t / 46 - 1.0)
            p["curva"] = p.get("curva", 0) + 1.5 * math.sin(2 * math.pi * cena.t / 46 - 0.5)
        # 2. molas do corpo
        if livre:
            for k in ("lean", "dy", "sq", "curva"):
                at[k].ant = None
            at["lean_ant"] = None
        elif desenho:                                    # o desenho já tem a passada do ponto e o assentar
            for k in ("lean", "curva", "sq"):
                at[k].encaixa()
                at[k].ant = p.get(k, 1.0 if k == "sq" else 0.0)
            at["tronco"].x = at["tronco"].v = 0.0
            at["lean_ant"] = p.get("lean", 0)
        else:
            lean_alvo = p.get("lean", 0)
            d_lean = 0.0 if at.get("lean_ant") is None else lean_alvo - at["lean_ant"]
            at["lean_ant"] = lean_alvo
            p["lean"] = at["lean"].passo(lean_alvo)
            # o peito atrasa do quadril e depois passa (quebra das juntas em sequência)
            p["curva"] = at["curva"].passo(p.get("curva", 0)) + at["tronco"].passo(-0.12 * d_lean)
            p["sq"] = max(0.84, min(1.14, at["sq"].passo(p.get("sq", 1.0))))
        # 1. pés plantados e quadril que desce quando as pernas abrem
        if not livre:
            p["feet"] = _anda_pes(f, at, p, livre)
            p["dy"] = max(p.get("dy", 0), _agacha(p))
            if desenho:
                at["dy"].encaixa()
                at["dy"].ant = p["dy"]
            else:
                p["dy"] = at["dy"].passo(p["dy"])
        else:
            at["pes"] = None
        # cabeça atrasa do tronco e do passo; orelhas e capacete sacodem
        cab_abs = p.get("lean", 0) + p.get("curva", 0) + p.get("head", 0)
        d_cab = 0.0 if at["cab_abs"] is None else cab_abs - at["cab_abs"]
        at["cab_abs"] = cab_abs
        d_dy = p.get("dy", 0) - at["dy_ant"]
        at["dy_ant"] = p.get("dy", 0)
        cab = at["cab"].passo((-0.1 if desenho else -0.3) * d_cab - 0.7 * ax)
        p["head"] = p.get("head", 0) + cab
        p["ear"] = p.get("ear", 0) + at["ore"].passo(-1.1 * (d_cab + cab - (at.get("cab_x") or 0)) + 1.8 * d_dy - 0.6 * f.vy * AN.DT)
        at["cab_x"] = cab
        p["helmet_dy"] = p.get("helmet_dy", 0) + at["cap"].passo(-0.45 * d_dy + 0.05 * f.vy * AN.DT)
        if desenho and contato and at.get("vis"):       # 7. quadro esticado (1 tick de golpe)
            fant = _fantasmas(at["vis"]["tool"], p["tool"])
            p["ghosts"] = fant
            fr, _, _ = AN.golpe_dados(f.golpe, f.erro)
            prox = fr[min(len(fr) - 1, f.gt)]
            at["imp"] = {"p0": dict(p, ghosts=[]), "p1": dict(prox), "k": 0, "n": f.congela, "fant": fant}
        if desenho and 30 <= p.get("giro", 0) <= 330:     # 8. rodopio (mais forte no meio da volta)
            op = min(1.0, 0.35 + math.sin(math.radians(p["giro"] / 2)) * 0.75)
            p["fx_b"] = [("elipse", 0, -44, 40, 9, 200, 340, 3.2 * op)]
            p["fx"] = [("elipse", 0, -44, 40, 9, 20, 160, 3.2 * op)]
        at["face"] = f.face
        at["vis"] = p
        f.pose_vis = p
