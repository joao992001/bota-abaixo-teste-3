"""Golpes dos bichos para a ARENA DE TESTE (etapa 4, 2026-12-14).

Nada é redesenhado nem inventado: a linha do tempo de cada golpe (o desenho de cada tick, as caixas de acerto e o
passo à frente) sai da MESMA simulação dos vídeos aprovados, e os números (dano, preso, lançamento, recarga) dos
mesmos dicionários. O jogo (game/arena/lutador.gd + golpes.gd) toca a linha do tempo e resolve os acertos com as
mesmas regras (animatic.py: colisoes, choque, acerta).

Saída, por bicho:
  game/assets/arena/bichos/<bicho>/g*.png (+ _m.png)   o desenho de cada tick (base + máscara da cor, como os quadros)
  data/arena_teste/golpes_<bicho>.json                 linha do tempo por tick de cada golpe (gerado, não editar)
  data/bichos/<bicho>.json  → "golpes", "entradas"     números de cada golpe (o "corpo" fica como está)

Uso: python3 art/src/personagens/golpes_arena.py capivara   (um bicho por processo: cada vídeo troca o desenho)
     python3 art/src/personagens/golpes_arena.py capivara --sem-imagens   (só os números e a linha do tempo)
"""
import json
import os
import shutil
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
sys.path.insert(0, os.path.join(AQUI, ".."))
import quadros_arena as QA  # noqa: E402

ROOT = QA.ROOT
OUT = os.path.join(ROOT, "art/out/game/arena/golpes")
GAME = QA.GAME
DADOS = os.path.join(ROOT, "data/arena_teste")
NUMEROS = ("nome", "botao", "prep", "ativo", "segura", "volta", "congela", "atordoa", "dano", "angulo", "forca",
           "forca_por", "reacao", "palavra")


def _r(v, n=2):
    return round(float(v), n)


def _chave(p):
    return json.dumps(p, sort_keys=True, default=str)


# ---------------------------------------------------------------- capivara (animatic.py + coreografia.py)
def _marretada_nova(ticks, erro):
    """Ação 7 (aprovada em 2026-12-17): a Marretada parada com o desenho de marretada_capivara.py. Os tempos já são
    os da D6 (16 de preparo; erro com 21 de volta): a linha antiga é reamostrada para eles (o desenho q antigo fica
    para quem não usa as partes) e as caixas e o passo vêm do desenho novo. No erro, até o fim do ativo o jogo ainda
    está na linha do acerto: o passo do erro conta a partir de onde ela chegou ali."""
    import marretada_capivara as MC
    ac = MC.acertou()
    ks = MC.errou() if erro else ac
    ticks = _reamostra(ticks, "prep", MC.PREP)
    if erro:
        ticks = _reamostra(ticks, "volta", MC.VOLTA_ERRO)
    assert len(ticks) == len(ks), (len(ticks), len(ks))
    import coreografia as CO
    em = MC.PREP + MC.ATIVO
    fr = [dict(CO.DEFP, **{k: v for k, v in q.items() if not k.startswith("_")}) for q in ks]
    hb = [[] for _ in ks]                             # a cabeça de ferro no tick e no meio do caminho desde o anterior
    for t in range(MC.PREP, em):
        hb[t] = [CO.hitbox(CO.lerp(fr[t - 1], fr[t], 0.5)), CO.hitbox(fr[t])]
    # a descida (do alto ao chão num tick só) começa onde a marreta estava no alto: duas Marretadas de frente se
    # encontram lá em cima e chocam (D8), como as marretas de verdade
    hb[MC.PREP].insert(0, CO.hitbox(fr[MC.PREP - 1]))
    rs = [p["_r"] for p in (ac[:em] + ks[em:] if erro else ks)]
    for t, tk in enumerate(ticks):
        tk["dx"] = _r(rs[t] - (rs[t - 1] if t else 0.0))
        tk["hb"] = [[_r(r[0]), _r(r[1]), _r(r[2]), _r(r[3]), "marretada", "a"] for r in hb[t]]
    return ticks



def capivara():
    """A capivara: os golpes da C2 (data/golpes.json) com os quadros e caixas da coreografia, exatamente como o
    animatic.py os toca (Cena.atualiza): pose fr[gt], passo rdx[gt] (parado pelo rival à frente), caixas hb[gt]. O
    Pilão para no ar no preparo (sobe rdy), despenca a 1500 px/s segurando o último quadro da queda até pousar e, ao
    pousar, pula para o quadro da onda (as caixas da onda acertam com os números da onda)."""
    import animatic as AN
    import coreografia as CO
    import corpo_capivara as CC
    G = AN.G
    poses, golpes = {}, {}
    jogo = CC.no_jogo()

    def linha(nome, erro=False):
        fr, hb, (rdx, rdy) = AN.golpe_dados(nome, erro)
        if nome in CC.JOGO and not erro:              # corpo inteiro (2026-12-17): caixas e passo do desenho novo
            hb = CC.caixas(nome, jogo[nome])
            rdx = CC.passos(jogo[nome])
        g = G[nome]
        n = CO.total(nome, erro)
        ticks = []
        for t in range(n):
            q = _chave(fr[t])
            poses.setdefault(q, dict(fr[t]))
            tk = {"q": q, "f": CO.fase_do_tick(nome, t, erro), "dx": _r(rdx[t])}
            k = nome
            if nome == "pilao" and t >= g["prep"] + CO.PILAO_QUEDA:
                k = "pilao_onda"
            tk["hb"] = [[_r(r[0]), _r(r[1]), _r(r[2]), _r(r[3]), k, "a"] for r in hb[t]] if t < len(hb) else []
            if nome == "pilao":
                q0 = g["prep"]
                if t < q0:
                    tk.update(vy=0.0, g=0.0, dy=_r(rdy[t]))
                elif t < q0 + CO.PILAO_QUEDA:
                    tk.update(vy=float(g["queda_vel"]), g=0.0)
                    if t == q0 + CO.PILAO_QUEDA - 1:
                        tk["cai"] = True            # ainda no ar: segura este quadro até pousar
            ticks.append(tk)
        if nome == "marretada":                       # ação 7 (2026-12-17): o desenho novo (marretada_capivara.py)
            ticks = _marretada_nova(ticks, erro)
        return ticks

    for nome in G:
        if not isinstance(G[nome], dict) or "prep" not in G[nome]:
            continue
        d = {"ticks": linha(nome)}
        if nome == "marretada":                       # errou (nada no ativo): fica presa
            d["erro"] = {"em": G[nome]["prep"] + G[nome]["ativo"], "ticks": linha(nome, True)}
        if nome == "pilao":                           # pousou na queda: vai para o quadro da onda
            d["pousa"] = {"ate": G[nome]["prep"] + CO.PILAO_QUEDA, "vai": G[nome]["prep"] + CO.PILAO_QUEDA}
        if G[nome].get("onde") == "ar" and nome != "pilao":
            d["ar_controle"] = True                  # no ar a capivara ainda freia/acelera (animatic: andar no ar)
        golpes[nome] = d
    # números (data/golpes.json, aprovados na C2)
    num = {}
    for nome, g in G.items():
        if not isinstance(g, dict) or "prep" not in g:
            continue
        e = {k: g.get(k) for k in NUMEROS}
        e["volta_erro"] = g.get("volta_erro")
        e["recarga"] = g.get("recarga")
        e["paira"] = g.get("paira")
        # J5: o leve no chão não freia seco (o atrito do chão freia); o pesado com passo continua parando
        e["zera_vx"] = "sempre" if nome == "ariete" else ("chao" if g.get("avanco") and g.get("botao") == "pesado" else None)
        enc = {}
        for x in g.get("encadeia", []):
            if x == "pulo":
                pass        # J2: o pulo que cancela está nas janelas (regras_golpe.janelas), não no golpe
            elif x == "batida":
                enc["leve"] = "batida"
            elif x == "reves":
                enc["leve"] = "reves"
            elif x == "emenda":
                enc["pesado"] = "emenda"
            elif x == "gancho":
                enc["leve_cima"] = "gancho"
            elif x == "meteoro":
                enc["leve_baixo"] = "meteoro"
        e["encadeia"] = enc
        num[nome] = e
    o = G["pilao"]["onda"]
    num["pilao_onda"] = dict(num["pilao"], nome="Pilão (onda)", dano=o["dano"], angulo=o["angulo"], forca=o["forca"],
                             forca_por=o.get("forca_por", o.get("por")), reacao=o["reacao"], atordoa=None,
                             congela=3)
    # animatic.py: pode_encadear = acertou, segura ou volta, golpe leve; pulo cancela qualquer golpe que acertou
    # na segura; o kit (esp) não se cancela
    so = {"fases": ["segura", "volta"], "so_acerto": True}
    regras = {"janelas": _janelas(padrao={"esquiva": so, "pulo": so, "leve": so, "pesado": so},
                                  por_botao={"pesado": {"esquiva": False, "pulo": {"fases": ["segura"], "so_acerto": True},
                                                        "leve": False, "pesado": False}},
                                  por_tipo={"kit": {"esquiva": False, "pulo": False, "leve": False, "pesado": False}}),
              "termina_ao_pousar": False, "recarga_pesado": 54,
              "correndo": "ariete", "nota": "animatic.py: quando dá para sair de um golpe está em janelas (J2)"}
    entradas = {"chao": {"leve": "cutucao", "leve_cima": "gancho", "leve_baixo": "rasteira", "pesado": "marretada"},
                "ar": {"leve": "roda", "leve_cima": "gancho", "leve_baixo": "meteoro", "pesado": "pilao"},
                "especial": {"baixo": "tchibum", "cima": "geiser", "": "redemoinho"}}
    # o KIT (kit_anim.py, CenaKit: _tchibum, _redemoinho, _geiser, _marretao): lógica portada em bicho_capivara.gd
    import kit_anim as KA
    trilhas = {}

    def nome_pose(p):
        p = dict(p)
        q = _chave(p)
        poses.setdefault(q, p)
        return q

    for nome_t, lst in kit_poses(quadros=True).items():
        trilhas[nome_t] = [nome_pose(p) for p in lst]
    E_ = KA.ESP
    M_ = E_["marretao"]
    for k, v in KA.GOLPE.items():
        base = E_.get(k, E_["redemoinho"])
        num[k] = dict({c: v.get(c) for c in NUMEROS}, tipo="kit", prep=base.get("prep", 0), ativo=base.get("ativo", 0),
                      segura=0, volta=base.get("volta", 0))
    regras["motor"] = "capivara"
    regras["esp"] = {
        "recarga": {k: v["recarga"] for k, v in E_.items() if "recarga" in v},
        "tchibum": {k: E_["tchibum"][k] for k in ("prep", "max", "min", "vel", "ativo", "volta")},
        "redemoinho": {"prep": E_["redemoinho"]["prep"], "ativo": E_["redemoinho"]["ativo"],
                       "volta": E_["redemoinho"]["volta"], "vel": E_["redemoinho"]["vel"],
                       "batidas": list(E_["redemoinho"]["batidas"])},
        "geiser": dict(E_["geiser"]), "marretao": dict(M_),
        "armadura_tudo": True, "armadura_texto": "NÃO PARA!",
        # números escritos direto no código do vídeo (CenaKit._tchibum, _redemoinho, _geiser, _marretao, acerta, empurra)
        "tch_prep_passo": 3.0, "caixa_tchibum": [-30, -124, 30, 4], "tch_levanta": -80.0,
        "tch_balao": [-6.0, -118.0],     # o balão TCHIBUM! na entrada da água (tchibum_prancha.png, 2026-12-17)
        "caixa_redemoinho": [4, -74, 72, 0], "red_arrasta": 80.0, "red_freia": 8.0,
        "caixa_jato": [-72, -48, 72, 4], "caixa_jato_topo": [-30, -10, 30, 0], "gei_sai_vy": -60.0,
        "gei_balao": [46.0, -36.0],      # o balão XUÁ! no estouro do jato (geiser_prancha.png, 2026-12-17)
        "gei_cola": 7, "gei_afunda": 14.0,   # o jato vai junto dos pés até este tick; depois afunda (px/tick)
        # Marretão (marretao_prancha.png, 2026-12-17): onde fica a cabeça da marreta gigante (desenho dela, px)
        "mar_tremor": [-63.0, -100.0], "mar_cabeca": [87.0, -12.0], "mar_pof": [48.0, -22.0],
        "mar_balao": [118.0, -96.0],
        "mar_zona_x0": 20.0, "caixa_marretao": [-110, 4], "parede": CO.G_ENCOSTA,
        "nota": "kit_anim.py: números do kit da capivara (a lógica está em game/arena/bicho_capivara.gd)"}
    return poses, golpes, num, entradas, regras, trilhas


# ---------------------------------------------------------------- os outros bichos (golpes próprios, "esp")
def _janelas(padrao, por_botao=None, por_tipo=None, golpes=None):
    """J2 (plano de jogabilidade): quando dá para sair de um golpe. Uma janela = fases do golpe em que a ação entra
    (+ so_acerto: só se o golpe acertou); False = não sai. O lutador lê em camadas: padrao ← por_botao ← por_tipo ←
    golpes. É regra da arena: o gerador só escreve estas se o arquivo do bicho ainda não tem janelas."""
    return {"nota": "J2: quando dá para sair de um golpe (lutador.gd: pode_cancelar). Ação = esquiva, pulo, leve, "
                    "pesado, especial ou super; janela = fases do golpe em que ela entra (so_acerto: só se o golpe "
                    "acertou); false ou ausente = não sai. Camadas: padrao ← por_botao ← por_tipo ← golpes[nome]. "
                    "Leve/pesado só levam ao que o golpe lista em 'encadeia'.",
            "padrao": padrao, "por_botao": por_botao or {}, "por_tipo": por_tipo or {}, "golpes": golpes or {}}


def _janelas_esp(num):
    """Tatu e ariranha (tatu_anim.py / ariranha_anim.py: tenta_ e pulo_cancela): encadeia só na segura de um golpe
    que acertou; o pulo cancela só os que têm pulo_cancela, na segura ou na volta; a esquiva não cancela."""
    seg = {"fases": ["segura"], "so_acerto": True}
    nada = {"esquiva": False, "pulo": False, "leve": False, "pesado": False}
    pulo = {n: {"pulo": {"fases": ["segura", "volta"], "so_acerto": True}}
            for n, g in num.items() if g.pop("pulo_cancela", False)}
    return _janelas(padrao={"esquiva": False, "pulo": False, "leve": seg, "pesado": seg},
                    por_tipo={"kit": dict(nada), "extra": dict(nada)}, golpes=pulo)


def _numeros(g):
    e = {k: g.get(k) for k in NUMEROS}
    for k in ("paira", "volta_erro", "pulo_cancela", "grande", "ar", "armadura_prep", "dois_lados", "familia"):
        if g.get(k) is not None:
            e[k] = g[k]
    return e


def tatu():
    """O tatu-bola (tatu_anim.py, CenaTatu._tat e o kit): a LÓGICA de cada golpe foi portada à mão para a Godot
    (game/arena/bicho_tatu.gd, linha a linha); daqui saem os desenhos (por tick ou por trilha) e as caixas de cada tick,
    calculadas da pose exatamente como no vídeo (caixas_britadeira da pose e da meia-pose anterior)."""
    import tatu_anim as TA
    import kit_anim as KA
    import coreografia as CO
    poses, golpes, trilhas = {}, {}, {}

    def nome_pose(p):
        p = dict(p)
        for k in ("fx", "fx_b"):
            p.pop(k, None)
        q = _chave(p)
        poses.setdefault(q, p)
        return q

    def caixas(f_pose, ant, acerta, chave, grupo):
        cx = TA.caixas_britadeira(f_pose, acerta) + TA.caixas_britadeira(CO.lerp(ant, f_pose, 0.5), acerta)
        return [[_r(r[0]), _r(r[1]), _r(r[2]), _r(r[3]), chave, grupo] for r in cx]

    for nome, g in TA.MOV.items():
        if nome == "bate_estaca":
            continue
        def linha(erro):
            keys = g["chaves_erro"] if erro and "chaves_erro" in g else g["chaves"]
            out, ant = [], None
            for t in range(TA.total(g, erro)):
                p = KA.chaves(keys, t)
                fase = TA.fase_de(g, t, erro)
                tk = {"q": nome_pose(p), "f": fase, "dx": _r(g.get("passo", {}).get(t, 0.0)), "hb": []}
                u = t - g["prep"]
                a0 = ant or p
                if "batidas" in g:
                    for i, (u0, gk) in enumerate(g["batidas"]):
                        if u0 <= u < u0 + 2 and fase == "ativo":
                            tk["hb"] = caixas(p, a0, g["acerta"], gk, "b%d" % i)
                elif fase == "ativo":
                    if "caixa" in g:
                        tk["hb"] = [[_r(r[0]), _r(r[1]), _r(r[2]), _r(r[3]), nome, "a"] for r in g["caixa"]]
                    else:
                        tk["hb"] = caixas(p, a0, g["acerta"], nome, "a")
                out.append(tk)
                ant = p
            return out
        d = {"ticks": linha(False)}
        if g.get("volta_erro"):
            d["erro"] = {"em": g["prep"] + g["ativo"], "ticks": linha(True)}
        golpes[nome] = d
    g = TA.MOV["bate_estaca"]
    trilhas["bate_prep"] = [nome_pose(KA.chaves(g["chaves"], t)) for t in range(g["prep"] + 1)]
    for nm, keys in (("galo_pouso", TA.GALO_POUSO), ("bate_pouso", TA.BATE_POUSO), ("bate_pouso_erro", TA.BATE_POUSO_ERRO),
                     ("desenrola", TA.DESENROLA), ("fog_prep", TA.FOG_PREP), ("ter_prep", TA.TER_PREP),
                     ("ter_fim", TA.TER_FIM)):
        trilhas[nm] = [nome_pose(KA.chaves(keys, t)) for t in range(keys[-1][0] + 1)]
    trilhas["ter_bate"] = [nome_pose(KA.chaves(TA.TER_BATE, v)) for v in range(TA.ONDA_CADA)]
    trilhas["fog_quique"] = [nome_pose(p) for p in TA.FOG_QUIQUE]
    for prep in (8, 4):
        lst = []
        for t in range(prep):
            q = t / max(1, prep - 1)
            p = CO.lerp(TA.Q("pulo", sq=0.9, tool=(14, -40, 60), face="forca"), TA.BOLA(giro=-60), q)
            p["giro"] = 0.0
            lst.append(nome_pose(p))
        trilhas["bola_prep%d" % prep] = lst
    lst = []
    k = TA.KIT["boliche"]["prep"]
    for t in range(k):
        q = t / (k - 1)
        p = CO.lerp(TA.Q(lean=24, sq=0.88, dy=4, head=-16, tool=(12, -36, 120), face="brilho",
                         feet=[(-12, 0, 0), (11, 0, 0)]), TA.BOLA(), q)
        p["giro"] = 0.0
        lst.append(nome_pose(p))
    trilhas["boliche_prep"] = lst
    trilhas["bola"] = [nome_pose(TA.BOLA(giro=0.0))]
    # números
    num = {}
    for tipo, dic in (("mov", TA.MOV), ("extra", TA.EXTRA), ("kit", TA.KIT)):
        for k, v in dic.items():
            num[k] = dict(_numeros(v), tipo=tipo, prep=v["prep"], ativo=v["ativo"], segura=v["segura"], volta=v["volta"])
            if v.get("encadeia"):
                num[k]["encadeia"] = dict(v["encadeia"])
    esp = {"recarga": dict(TA.RECARGA), "queda_vel": TA.QUEDA_VEL, "bola_pulo": TA.BOLA_PULO,
           "boliche_vel": TA.BOLICHE_VEL, "fog_alt": list(TA.FOG_ALT), "fog_vx": TA.FOG_VX, "onda_cada": TA.ONDA_CADA,
           "voa_menos": TA.VOA_MENOS, "caixa_bola": [-24, -46, 24, 4], "onda_bola": [-96, -16, 96, 2],
           "caixa_boliche": [-22, -44, 24, 2], "caixa_foguete": [-6, -84, 76, 16],
           "onda_bate": [-64 + 22, -16, 64 + 22, 2], "caixa_bate": [list(r) for r in TA.MOV["bate_estaca"]["caixa"]],
           # números escritos direto no código do vídeo (CenaTatu._tat, _m_bate, _k_foguete, _k_terremoto, comeca_tat)
           "rodada_vy": 0.35, "paira_freio": 0.5, "galochada_vx": 150.0, "galochada_vy": 820.0, "rodada_g": 0.5,
           "trombada_v0": 760.0, "trombada_freio": 30.0, "trombada_volta_div": 4.0, "bate_freio_prep": 0.8,
           "fog_quique_ticks": 10, "fog_sai_vy": -80.0, "terremoto_largura": 2000.0,
           "nota": "tatu_anim.py: números do kit e da física dos golpes (a lógica está em game/arena/bicho_tatu.gd)"}
    regras = {"motor": "tatu", "esp": esp, "giros": [20.0, 7.0, 12.0], "janelas": _janelas_esp(num),
              "nota": "golpes próprios (esp): quando dá para sair de um golpe está em janelas (J2)"}
    entradas = {"chao": {"leve": "estocada", "leve_cima": "fura_teto", "leve_baixo": "tremor", "pesado": "britadeira"},
                "ar": {"leve": "rodada", "leve_baixo": "galochada", "leve_cima": "rodada", "pesado": "bate_estaca"},
                "correndo": "trombada",
                "especial": {"baixo": "bola", "cima": "foguete", "": "boliche"}}
    return poses, golpes, num, entradas, regras, trilhas


def ariranha():
    """A ariranha (ariranha_anim.py, CenaAri._ari e o kit): a lógica portada à mão para a Godot
    (game/arena/bicho_ariranha.gd); daqui saem os desenhos e as caixas de cada tick, calculadas da pose como no vídeo
    (caixa_chaves: a cabeça das chaves na pose e na meia-pose anterior)."""
    import ariranha_anim as M
    import kit_anim as KA
    import coreografia as CO
    poses, golpes, trilhas = {}, {}, {}

    def nome_pose(p):
        p = dict(p)
        for k in ("fx", "fx_b"):
            p.pop(k, None)
        q = _chave(p)
        poses.setdefault(q, p)
        return q

    for nome, g in M.MOV.items():
        def linha(erro):
            keys = g["chaves_erro"] if erro and "chaves_erro" in g else g["chaves"]
            out, ant = [], None
            for t in range(M.total(g, erro)):
                p = KA.chaves(keys, t)
                fase = M.fase_de(g, t, erro)
                tk = {"q": nome_pose(p), "f": fase, "dx": _r(g.get("passo", {}).get(t, 0.0)), "hb": []}
                if fase == "ativo":
                    if "caixa" in g:
                        cx = g["caixa"]
                    else:
                        a0 = ant or p
                        cx = M.caixa_chaves(p, g["acerta"]) + M.caixa_chaves(CO.lerp(a0, p, 0.5), g["acerta"])
                    tk["hb"] = [[_r(r[0]), _r(r[1]), _r(r[2]), _r(r[3]), nome, "a"] for r in cx]
                out.append(tk)
                ant = p
            return out
        d = {"ticks": linha(False)}
        if g.get("volta_erro"):
            d["erro"] = {"em": g["prep"] + g["ativo"], "ticks": linha(True)}
        golpes[nome] = d
    for nm, keys in (("prego_pouso", M.PREGO_POUSO), ("zig_prep", M.ZIG_PREP), ("zig_fim", M.ZIG_FIM),
                     ("camb_prep", M.CAMB_PREP), ("bando_prep", M.BANDO_PREP), ("bando_torce", M.BANDO_TORCE),
                     ("bando_fim", M.BANDO_FIM)):
        trilhas[nm] = [nome_pose(KA.chaves(keys, t)) for t in range(keys[-1][0] + 1)]
    b = M.KIT["berro"]
    trilhas["berro"] = [nome_pose(KA.chaves(M.BERRO, t)) for t in range(b["prep"] + b["ativo"] + b["volta"])]
    trilhas["zig_dash"] = [nome_pose(dict(M.ZIG_DASH, face="grito"))]
    trilhas["zig_dash_zag"] = [nome_pose(dict(M.ZIG_DASH, face="satisfeito"))]
    trilhas["zig_vira"] = [nome_pose(dict(M.ZIG_VIRA))]
    trilhas["camb_giro"] = [nome_pose(dict(M.CAMB_GIRO_P, spin=360.0 * (u + 1) / M.CAMB_GIRO)) for u in range(M.CAMB_GIRO)]
    trilhas["familia"] = [nome_pose(dict(p, face="satisfeito")) for p in M.CORRE]
    trilhas["familia_mae"] = [nome_pose(dict(p, face="grito")) for p in M.CORRE]
    num = {}
    for tipo, dic in (("mov", M.MOV), ("kit", M.KIT)):
        for k, v in dic.items():
            num[k] = dict(_numeros(v), tipo=tipo, prep=v["prep"], ativo=v["ativo"], segura=v["segura"], volta=v["volta"])
            if v.get("encadeia"):
                num[k]["encadeia"] = dict(v["encadeia"])
    for k in ("bando", "mae"):
        num[k]["familia"] = True          # quem bate é a família: ela não congela nem enche a barra
    esp = {"recarga": dict(M.RECARGA), "prego_vx": M.PREGO_VX, "zig_vel": M.ZIG_VEL, "zig_vira_t": M.ZIG_VIRA_T,
           "camb_alt": M.CAMB_ALT, "camb_giro": M.CAMB_GIRO, "camb_vx": M.CAMB_VX, "bando_vel": M.BANDO_VEL,
           "bando_cada": M.BANDO_CADA, "bando_faixa": M.BANDO_FAIXA,
           "bando": [[k, g] for k, g in M.BANDO], "caixa_berro": [list(r) for r in M.KIT["berro"]["caixa"]],
           "armadura_tudo": True, "armadura_texto": "NÃO PARA!", "armadura_barra_alvo": 0.0,
           # números escritos direto no código do vídeo (CenaAri.comeca_ari, _ari, _k_zigue, _k_cambalhota, _k_bando)
           "moinho_vy": 0.35, "paira_freio": 0.5, "prego_vy": 700.0, "moinho_g": 0.5, "freia_vy": 0.6, "freia_vx": 0.85,
           "torpedo_v_prep": 700.0, "torpedo_v0": 1000.0, "torpedo_freio": 45.0, "torpedo_volta_div": 4.0,
           "caixa_zigue": [-8, -46, 50, 2], "caixa_camb": [-28, -78, 58, 4], "camb_sai_vy": -60.0,
           "camb_arrasta": [56.0, -12.0], "bando_sai": 70.0, "bando_passa": 140.0, "bando_lado": 20.0,
           "caixa_familia": [-22, -70, 24, 2], "bando_faixa_x0": 30.0,
           "nota": "ariranha_anim.py: números do kit e da física dos golpes (a lógica está em game/arena/bicho_ariranha.gd)"}
    regras = {"motor": "ariranha", "esp": esp, "giros": [24.0, 8.0, 14.0], "janelas": _janelas_esp(num),
              "nota": "golpes próprios (esp): quando dá para sair de um golpe está em janelas (J2)"}
    entradas = {"chao": {"leve": "beliscao", "leve_cima": "alavanca", "leve_baixo": "rabada", "pesado": "chave_dupla"},
                "ar": {"leve": "moinho", "leve_baixo": "prego", "leve_cima": "moinho", "pesado": "tesourada"},
                "correndo": "torpedo",
                "especial": {"baixo": "berro", "cima": "cambalhota", "": "zigue"}}
    return poses, golpes, num, entradas, regras, trilhas


BICHOS = {"capivara": capivara, "tatu": tatu, "ariranha": ariranha}


def _reamostra(ticks, fase, n1):
    """Os mesmos desenhos em menos ticks (D6): a fase vira n1 ticks; cada tick novo mostra o 1º desenho do seu trecho
    e anda a soma dos passos do trecho (o golpe anda o mesmo tanto, mais rápido)."""
    idx = [i for i, t in enumerate(ticks) if t["f"] == fase]
    if not idx or n1 >= len(idx):
        return ticks
    i0, n0 = idx[0], len(idx)
    seg = ticks[i0:i0 + n0]
    novo = []
    for i in range(n1):
        a, b = (i * n0) // n1, ((i + 1) * n0) // n1
        tk = dict(seg[a])
        tk["dx"] = _r(sum(float(x.get("dx", 0.0)) for x in seg[a:b]))
        if any("dy" in x for x in seg[a:b]):
            tk["dy"] = _r(sum(float(x.get("dy", 0.0)) for x in seg[a:b]))
        novo.append(tk)
    return ticks[:i0] + novo + ticks[i0 + n0:]


def _ritmo(golpes, num, regras, rit):
    """D6 (data/bichos/<id>.json → ritmo_arena, ajuste da arena que este gerador respeita): preparo e volta do erro
    mais curtos, recarga dos pesados."""
    for nome, aj in rit.get("golpes", {}).items():
        d, n = golpes[nome], num[nome]
        if "prep" in aj:
            d["ticks"] = _reamostra(d["ticks"], "prep", aj["prep"])
            if "erro" in d:
                d["erro"]["ticks"] = _reamostra(d["erro"]["ticks"], "prep", aj["prep"])
                d["erro"]["em"] = aj["prep"] + n["ativo"]
            n["prep"] = aj["prep"]
        if "volta_erro" in aj and "erro" in d:
            d["erro"]["ticks"] = _reamostra(d["erro"]["ticks"], "volta", aj["volta_erro"])
            n["volta_erro"] = aj["volta_erro"]
    if "recarga_pesado" in rit:
        regras["recarga_pesado"] = rit["recarga_pesado"]
        for n in num.values():
            if n.get("botao") == "pesado" and n.get("recarga") is not None:
                n["recarga"] = rit["recarga_pesado"]


def gera(bicho, imagens=True):
    poses, golpes, num, entradas, regras, trilhas = BICHOS[bicho]()
    p = os.path.join(ROOT, "data/bichos", f"{bicho}.json")
    rit = json.load(open(p)).get("ritmo_arena")
    if rit:
        _ritmo(golpes, num, regras, rit)
    nomes = {}
    for i, k in enumerate(poses):
        nomes[k] = f"g{i:03d}"
    for d in golpes.values():
        for lst in [d["ticks"]] + ([d["erro"]["ticks"]] if "erro" in d else []):
            for tk in lst:
                tk["q"] = nomes[tk["q"]]
    trilhas = {k: [nomes[q] for q in v] for k, v in trilhas.items()}
    print(f"{bicho}: {len(golpes)} golpes, {len(poses)} desenhos")
    quadros = None
    dest = os.path.join(OUT, bicho)
    if imagens:
        M = QA._modulo(bicho)
        cores = M[3]
        import capivara as C
        if cores is not None:
            cores.update({QA.BRANCO, QA.PRETO, *C.PLAYER})
        shutil.rmtree(dest, ignore_errors=True)
        quadros, erro, fora = QA.renderiza(bicho, {nomes[k]: p for k, p in poses.items()}, dest, tag_tmp="_golpes")
        g = os.path.join(GAME, bicho)
        os.makedirs(g, exist_ok=True)
        for f in os.listdir(g):
            if f.startswith("g") and f[1:4].isdigit():
                os.remove(os.path.join(g, f))
        for f in os.listdir(dest):
            shutil.copy(os.path.join(dest, f), g)
    else:
        ant = os.path.join(DADOS, f"golpes_{bicho}.json")
        quadros = json.load(open(ant))["quadros"] if os.path.exists(ant) else {}
    with open(os.path.join(DADOS, f"golpes_{bicho}.json"), "w") as fh:
        json.dump({"nota": f"Gerado por art/src/personagens/golpes_arena.py {bicho} (não editar à mão): linha do tempo "
                           "por tick de cada golpe, tirada da simulação do vídeo aprovado. q = desenho (quadros: canto "
                           "de cima à esquerda em px de jogo, imagens em 'escala'×); hb = caixas de acerto [x0, y0, x1, "
                           "y1, golpe, grupo] em px a partir dos pés, olhando para a direita; dx = passo à frente; f = "
                           "fase; vy/g/dy/cai = física do golpe naquele tick.",
                   "escala": QA.ESC, "quadros": quadros, "golpes": golpes, "trilhas": trilhas}, fh, ensure_ascii=False)
    p = os.path.join(ROOT, "data/bichos", f"{bicho}.json")
    d = json.load(open(p))
    d["golpes" if bicho == "capivara" else "golpes_arena"] = num     # tatu & cia: "golpes"/"kit" = fichas dos vídeos
    d["entradas"] = entradas
    regras["janelas"] = d.get("regras_golpe", {}).get("janelas", regras["janelas"])   # J2: regra da arena, fica
    if "termina_ao_pousar" in d.get("regras_golpe", {}):                               # D7: regra da arena, fica
        regras["termina_ao_pousar"] = d["regras_golpe"]["termina_ao_pousar"]
    d["regras_golpe"] = regras
    with open(p, "w") as fh:
        json.dump(d, fh, ensure_ascii=False, indent=2)
    print("ok:", os.path.join(DADOS, f"golpes_{bicho}.json"), "e", p)


def _v2(q, d=(0, 0)):
    q = q or d
    return [_r(q[0], 1), _r(q[1], 1)]



def kit_poses(quadros=False):
    """As poses de cada tick de cada trilha do KIT (kit_anim.py), as da capivara em partes. quadros=True: as dos
    quadros (imagens, F7 desligado), que ficam no desenho do vídeo do kit até as imagens serem refeitas."""
    import kit_anim as KA
    E_ = KA.ESP
    t = {}
    if quadros:
        t["tch_prep"] = [KA.chaves(KA.TCH_PREP, i) for i in range(E_["tchibum"]["prep"])]
        t["tch_sub"] = [dict(KA.GUARDA, _sub=True, _u=u, face="normal") for u in range(E_["tchibum"]["max"])]
        t["tch_est"] = [KA.chaves(KA.TCH_EST, u) for u in range(E_["tchibum"]["ativo"])]
        t["tch_volta"] = [KA.chaves(KA.TCH_VOLTA, u) for u in range(E_["tchibum"]["volta"])]
        t["red_prep"] = [KA.chaves(KA.RED_PREP, i) for i in range(E_["redemoinho"]["prep"])]
        t["red_gira"] = [KA.pose_gira(u % 8) for u in range(E_["redemoinho"]["ativo"])]   # o jogo mostra o tick u
        t["red_volta"] = [KA.chaves(KA.RED_VOLTA, u) for u in range(E_["redemoinho"]["volta"])]
        t["gei_prep"] = [KA.chaves(KA.GEI_PREP, i) for i in range(E_["geiser"]["prep"])]
        t["gei_sobe"] = [KA.chaves(KA.GEI_SOBE, u) for u in range(E_["geiser"]["sobe"])]
        M_ = E_["marretao"]
        t["mar_prep"] = [dict(KA.chaves(KA.MAR_PREP, i), _gig=KA.escala_marreta(i)) for i in range(M_["prep"])]
        t["mar_ativo"] = [dict(KA.chaves(KA.MAR_ATIVO, u), _gig=M_["escala"]) for u in range(M_["ativo"])]
        lst = []
        for u in range(M_["volta"]):
            p = KA.chaves(KA.MAR_VOLTA, u)
            sg = KA.desincha(u)
            p["_gig"] = sg
            if u < 20:                                # a cabeça gigante fica no chão enquanto desincha
                p["tool"] = (20, -(16.3 * sg + 1), 4 + (46 * (u - 10) / 10 if u >= 10 else 0))
            lst.append(p)
        t["mar_volta"] = lst
    else:
        # especiais 1 TCHIBUM, 2 REDEMOINHO, 3 GÊISER e 4 MARRETÃO (pranchas tick a tick aprovadas em 2026-12-17)
        import geiser_capivara as GS
        import marretao_capivara as MR
        import redemoinho_capivara as RD
        import tchibum_capivara as TC
        t.update(TC.trilhas())
        t.update(RD.trilhas())
        t.update(GS.trilhas())
        t.update(MR.trilhas())
    return t

def pose_rig(q):
    """Uma pose do formato da coreografia (Q, curva...) nos números da capivara em partes (capivara_rig.gd
    _pose_tick). Também usada por apanha_capivara.py."""
    import coreografia as CO
    caras = json.load(open(os.path.join(DADOS, "capivara_partes.json"), encoding="utf-8"))["caras"]
    troca = {"segura": "forca", "brilho": "esforco", "satisfeito": "meio"}   # rostos que a capivara em partes não tem
    p = dict(CO.DEFP, **q)
    if p.get("face", "normal") not in caras:
        p["face"] = troca.get(p["face"], "esforco")
    k = {"lean": _r(p["lean"], 1), "dx": _r(p.get("dx", 0), 1), "dy": _r(p.get("dy", 0), 1),
         "sq": _r(p.get("sq", 1), 3), "bend": _r(p.get("curva", 0), 1), "head": _r(p.get("head", 0), 1),
         "tool": [_r(p["tool"][0], 1), _r(p["tool"][1], 1), _r(p["tool"][2], 1)],
         "tsx": _r(p.get("tool_sx", 1), 3), "feet": [[_r(c, 1) for c in f] for f in p["feet"]],
         "face": p.get("face", "normal"), "ear": _r(p.get("ear", 0), 1), "om": _v2(p.get("ombro")),
         "pe": _v2(p.get("pescoco")), "hdy": _r(p.get("helmet_dy", 0), 1), "flip": _r(p.get("flip", 1), 2),
         "spin": _r(p.get("spin", 0), 1), "spin_c": _v2(p.get("spin_c"), CO.SPIN_C),
         "air": _r(p.get("air", 0), 1)}
    if p.get("tool_back"):
        k["tool_back"] = True
    if p.get("swap"):
        k["swap"] = True
    if p.get("free"):
        k["free"] = p["free"]
        k["hand_free"] = _v2(p.get("hand_free"))
    return k


def rig():
    """data/arena_teste/capivara_golpes_rig.json: a pose de CADA tick de cada golpe da capivara (os mesmos quadros
    da coreografia aprovada que viram desenho e caixa de acerto na arena), nos números da capivara em partes
    (game/arena/capivara_rig.gd). O jogo só usa os golpes listados em capivara_rig.json › por_tick."""
    import animatic as AN
    import coreografia as CO
    tick = pose_rig

    out = {}
    for nome in CO.ORDEM:
        for erro in ((False, True) if nome == "marretada" else (False,)):
            fr = AN.golpe_dados(nome, erro)[0][:CO.total(nome, erro)]
            out[nome + ("_erro" if erro else "")] = [tick(q) for q in fr]
    # coreografia de corpo inteiro (corpo_capivara.py, aprovada em 2026-12-17): leves e Emenda (uma por golpe anterior).
    # borra = a cabeça da marreta deixa o borrão chegando neste tick; reto = chega em linha reta (varrida de lado)
    import corpo_capivara as CC
    for nome, ks in CC.no_jogo().items():
        base = CC.JOGO[nome]
        lst = [tick(q) for q in ks]
        for t in CC.borra(base):
            lst[t]["borra"] = True
        for t in CC.RETO.get(base, ()):
            lst[t]["reto"] = True
        out[nome] = lst
    # ação 7 (2026-12-17): a Marretada parada e o erro (marretada_capivara.py); presa = a marreta presa no chão
    import marretada_capivara as MC
    for nome, ks in (("marretada", MC.acertou()), ("marretada_erro", MC.errou())):
        lst = [tick(q) for q in ks]
        for t in MC.BORRA:
            lst[t]["borra"] = True
        if nome.endswith("erro"):
            for t in range(MC.PRESA[0], MC.PRESA[1] + 1):
                lst[t]["presa"] = True
            for t in range(MC.TONTA[0], MC.TONTA[1] + 1):
                lst[t]["estrelas"] = True
        out[nome] = lst
    # ação 10 (2026-12-17): o Aríete (ariete_capivara.py); vento = a meia-lua de giz na frente da marreta; sombra = os
    # dois pés no ar (quica); fx = poeira nos pés (só no chão)
    import ariete_capivara as AR
    lst = []
    for t, q in enumerate(AR.poses()):
        k = tick(q)
        if t in AR.VENTO:
            k["vento"] = True
        if t in AR.QUICA:
            k["sombra"] = True
        if AR.fx(t, q):
            k["fx"] = AR.fx(t, q)
        lst.append(k)
    out["ariete"] = lst
    # ação 8 (2026-12-17): o Gancho (gancho_capivara.py); borra = o arco da marreta subindo no ativo; sombra = pulinho
    import gancho_capivara as GA
    lst = []
    for t, q in enumerate(GA.poses()):
        k = tick(q)
        if t in GA.BORRA:
            k["borra"] = True
        if t in GA.NO_AR:
            k["sombra"] = True
        if GA.fx(t, q):
            k["fx"] = GA.fx(t, q)
        lst.append(k)
    out["gancho"] = lst
    # ação 9 (2026-12-17): a Rasteira (rasteira_capivara.py), refeita do vídeo aprovado do chat antigo; borra = o arco
    # da marreta varrendo rente ao chão; fx = poeira da marreta raspando atrás, do pé de trás e da marreta na frente
    import rasteira_capivara as RA
    lst = []
    for t, q in enumerate(RA.poses()):
        k = tick(q)
        if t in RA.BORRA:
            k["borra"] = True
            k["cima"] = True         # a marreta varre rente ao chão: o arco de giz sobe por trás (vídeo aprovado)
        if t in RA.RETO:
            k["reto"] = True
        if RA.fx(t, q):
            k["fx"] = RA.fx(t, q)
        lst.append(k)
    out["rasteira"] = lst
    # ação 11 (2026-12-17): o Meteoro (meteoro_capivara.py), no ar; borra = o arco da marreta descendo até embaixo
    # dos pés (no ar o rastro não fica preso acima dos pés: capivara_rig.gd _cabeca)
    import meteoro_capivara as ME
    lst = []
    for t, q in enumerate(ME.poses()):
        k = tick(q)
        if t in ME.BORRA:
            k["borra"] = True
        lst.append(k)
    out["meteoro"] = lst
    # ação 12 (2026-12-17): o Pilão é o do piloto (refino 4, aprovado no vídeo das 7 cenas), já desenhado tick a tick
    # na coreografia; só ganha o arco de giz quando a marreta vem por cima, pela frente (8) e a poeira dos dois lados no pouso (16)
    for t in (CO.G["pilao"]["prep"],):
        out["pilao"][t]["borra"] = True
        out["pilao"][t]["gira_longe"] = 1    # de trás da cabeça até embaixo dos pés pela FRENTE (GIRO_LONGO do piloto)
    out["pilao"][CO.G["pilao"]["prep"] + CO.PILAO_QUEDA]["fx"] = [["poeira", -20.0, 0, 3, -1], ["poeira", 34.0, 0, 3, 1]]
    # a finta (ESQUIVA no preparo): o 1º desenho da esquiva sai misturado com a pose em que ela estava
    finta = {"marretada": {}}
    pr = MC.preparo()
    for tipo in ("frente", "tras", "lugar"):
        e0 = MC.ESQ[tipo][0]
        lst = []
        for t in range(MC.PREP):
            p0 = CC.CC.no_chao({k: v for k, v in pr[t].items() if k != "fx"})
            q = tick(MC.mistura_finta(p0, MC.de_rig(e0), MC.FINTA_U))
            if e0.get("fx"):
                q["fx"] = e0["fx"]
            lst.append(q)
        finta["marretada"][tipo] = lst
    # o KIT (kit_anim.py, aprovado no vídeo kit_capivara.mp4; levado para o jogo em 2026-12-17): a pose de cada tick de
    # cada trilha (lutador.mostra); sub = só a cabeça fora d'água (Tchibum, u = tick nadando); gig = a cabeça da
    # marreta inchada (Marretão)
    import math as _m
    kit = {}
    for nome_t, lst in kit_poses().items():
        kl = []
        for q in lst:
            k = tick({c: v for c, v in q.items() if not c.startswith("_")})
            if q.get("_sub"):
                u = q.get("_u", 0)
                k["sub"] = round(q.get("_suby", 1.2 * _m.sin(u * 0.55) - 2.0), 2)  # kit_anim.corpo_kit: a cabeça boia
                k["ear"] = round(q.get("_ear", -14 + 6 * _m.sin(u * 0.4)), 1)
                k["subr"] = q.get("_rot", -4)
            if q.get("_gig") and q["_gig"] > 1.01:
                k["gig"] = round(q["_gig"], 3)
            kl.append(k)
        kit[nome_t] = kl
    # Tchibum (2026-12-17): arco de giz no mergulho, corpo cortado na linha d'água, poeira no empurrão, espuma nos pés
    # Redemoinho (2026-12-17): poeira no passo do preparo; Gêiser (2026-12-17): poeira quando crava a marreta
    # Marretão (2026-12-17): poeira ao plantar e no pulo, rastro ARCO na descida, poeira no KABUM!
    import geiser_capivara as GS
    import marretao_capivara as MR
    import redemoinho_capivara as RD
    import tchibum_capivara as TC
    for marcas_ in (TC.MARCAS, RD.MARCAS, GS.MARCAS, MR.MARCAS):
        for nome_t, marcas in marcas_.items():
            for i, m in marcas.items():
                kit[nome_t][i].update(m)
    caminho = os.path.join(DADOS, "capivara_golpes_rig.json")
    with open(caminho, "w", encoding="utf-8") as fh:
        json.dump({"nota": "Gerado por art/src/personagens/golpes_arena.py rig (não editar à mão): a pose de cada tick "
                           "de cada golpe da capivara, da coreografia aprovada (coreografia.py: quadros), nos números "
                           "da capivara em partes. bend = curva; om = ombro; pe = pescoço; hdy = capacete; tsx = marreta "
                           "em perspectiva; flip = corpo virado no giro; spin/spin_c = giro do corpo. presa = a "
                           "marreta presa no chão (racha). finta = o 1º desenho da esquiva que cancela o golpe no "
                           "preparo, por tipo de esquiva e tick do preparo em que ela estava.",
                   "golpes": out, "finta": finta, "kit": kit}, fh, ensure_ascii=False, separators=(",", ":"))
    print("ok:", caminho, {k: len(v) for k, v in out.items()}, "kit:", {k: len(v) for k, v in kit.items()})


if __name__ == "__main__":
    if sys.argv[1] == "rig":
        rig()
    else:
        gera(sys.argv[1], "--sem-imagens" not in sys.argv)
