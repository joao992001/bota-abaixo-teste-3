class_name ArenaCapivaraRig
extends Node2D
## TESTE (2026-12-16): a capivara EM PARTES, animada por código (como os robôs antigos: game/player/robot_visual.gd).
## As peças saem do desenho aprovado (art/src/personagens/capivara_partes.py); braços e pernas são desenhados aqui com
## a mesma conta do desenho (capivara.py: ik + tube_pts), com joelho e cotovelo. Cada número da pose vai até a pose-alvo
## por uma mola: nada pula de um desenho para outro. Só o desenho: caixas, tempos e controle são os mesmos dos quadros.
## Números e poses em data/arena_teste/capivara_rig.json. F7 na arena liga e desliga.
## 2026-12-16 (processo do movimento aprovado, docs/revisoes/processo_movimento.md): esqueleto mais rico — tronco que
## dobra na cintura (bend), capacete e 2 orelhas soltos com mola (reagem à aceleração da cabeça), piscada — e as
## camadas automáticas da capivara parada (respiração, peso de um pé para o outro, orelha que treme). --folha=ARQ
## grava as partes a cada tick para a conferência (tools/folha_movimento.py).

static var ligado := false
static var adesivo := true          # F9 na arena: liga/desliga borda e sombra (diagnóstico de desempenho)
static var _cfg := {}
static var _pc := {}
static var _gk := {}                # pose de cada tick de cada golpe (capivara_golpes_rig.json, da coreografia aprovada)
static var _fk := {}                # o 1º desenho da esquiva depois de uma finta (capivara_golpes_rig.json › finta)
static var _ek := {}                # pose de cada tick de cada esquiva (capivara_esquiva_rig.json, esquiva_arena.py)
static var _kk := {}                # o KIT por tick (capivara_golpes_rig.json › kit: trilha → poses)
static var _ak := {}                # chaves de apanhar e voar (capivara_apanha_rig.json, apanha_capivara.py)
static var folha := ""             # --folha=arquivo: uma linha JSON por tick com a posição de cada parte
static var _arq: FileAccess

const DT := 1.0 / 60.0
const SUB := 4                     # passos da mola por tick (mola dura fica estável)
const CHAVES := ["lean", "dx", "dy", "sq", "head", "tx", "ty", "ta", "b_x", "b_y", "b_a", "f_x", "f_y", "f_a", "hx", "hy",
	"bend", "ear", "om_x", "om_y", "pe_x", "pe_y", "hdy", "tsx"]
const INK := Color("#2a1a2e")
const CREME := Color("#fffaf0")
const RISCO_VIDA := 7

var cor_idx := 0
var p := {}                         # pose mostrada (números)
var v := {}                         # velocidade de cada número
var flags := {"face": "normal", "swap": false, "tool_back": false, "free": ""}
var spin := 0.0
var fase_corre := 0.0
var borrao: Array = []              # a marreta nos ticks do golpe que deixam borrão (_borra; o mais novo no fim)
var _ult_am := {}                   # a marreta do tick anterior (o começo do borrão)
var _no_chao := true
var _vy := 0.0
var _salto := 99
var _grupo: Node2D        # material = corpo (peca.gdshader, modo 0); filhos: sombra, borda, corpo
var _sombra_n: Node2D     # silhueta da sombra do adesivo (modo 1)
var _borda_n: Node2D      # silhueta da borda creme (modo 1)
var _mat_sombra: ShaderMaterial
var _mat_borda: ShaderMaterial
var _rec: Array = []      # as peças do quadro, montadas uma vez e desenhadas 3× (sombra, borda, corpo)
var _rec_quadro := -1
const PECA_SH := preload("res://arena/peca.gdshader")
var _corpo: Node2D
var _fundo: Node2D
var _rng := RandomNumberGenerator.new()
# partes soltas com mola (no sistema da cabeça): o capacete escorrega e as orelhas atrasam quando a cabeça acelera
var _hel := Vector2.ZERO
var _hel_v := Vector2.ZERO
var _orl := [0.0, 0.0]              # orelha de trás, da frente (graus a mais)
var _orl_v := [0.0, 0.0]
var _cab_ant := Vector2.INF
var _cab_vel := Vector2.ZERO
var _hang_ant := 0.0
var _hang_vel := 0.0
var _face_ant := 1
var _pisca_t := -99
var _prox_pisca := 70
var _prox_tremida := 120
var _vx_ant := 0.0
var _acc_s := 0.0                   # aceleração para a frente, suavizada (px/s²): arranca > 0, freia < 0
var _face_vis := 1
var _vira_t := 99                   # ticks desde que virou de lado (o recorte de papel "gira" estreitando)
var _pose_nome := ""                # nome da pose deste tick (vai para a folha da conferência)
var _ultima := ""                   # pose do tick anterior
var _vy_hist: Array[float] = []     # vy dos últimos ticks (o mais novo primeiro): cabeça e marreta seguem o vy de antes
var _tela: Node2D                   # onde as peças estão sendo desenhadas (o corpo ou um eco da esquiva)
var _ecos: Array = []               # [CanvasGroup, Node2D] de cada eco da esquiva (o 1º é desenhado embaixo)
var _eco_snap: Array = []           # retratos do corpo deixados na esquiva (o mais novo primeiro)
var _esq_tick := -99                # último tick desenhado em esquiva (para saber quando uma começa)
var _esq_ini := 0                   # tick em que a esquiva atual começou
var _riscos: Array = []             # riscos de velocidade da esquiva: [ponto no mundo, para onde (±1), idade]
var _esq_tipo := ""                 # esquiva atual (frente, tras, lugar, ar_frente, ar_tras: capivara_esquiva_rig.json)
var _spin_c := Vector2.ZERO         # centro do giro do golpe deste tick (_spin_c_on)
var _spin_c_on := false
var _decola_t := 99                 # ticks desde que saiu do chão pulando
# ---- apanhar e voar (ação 6, aprovada em 2026-12-17): capivara_rig.json › apanhar
var _topo: Node2D                   # na frente do corpo, fora da tinta de quem apanha: estrelinhas e o tum
var _ap_hit := -99                  # hit_t do acerto mostrado
var _ap_tipo := ""                  # leve, rasteira, voa, amassa (ArenaGolpes.tipo_apanha)
var _ap_ini := -1                   # 1º tick depois da congelada do acerto (-1: ainda congelada)
var _ap_cong0 := 0                  # congelada do acerto (o amassa vira panqueca na metade)
var _ap_lado := 1.0                 # 1: voa para trás (gira para trás); -1: para a frente
var _ap_spin := 0.0                 # giro acumulado do voo (graus)
var _ap_chao_t := -99               # rasteira: tick em que sentou
var _ap_quica_t := -99              # amassa: tick do quique
var _ap_quica_ant := false
var _ap_sil_ant := false
var _ap_voo_ant := false
var _ap_voando := false             # voou (para pousar de mau jeito)
var _ap_fim_t := -99                # tick em que o controle voltou no ar (pirueta)
var _ap_pir0 := 0.0                 # giro no começo da pirueta
var _ap_pousa_t := -99              # tick em que pousou depois de voar
var _ap_chave := ""                 # chave do tick anterior (os efeitos saem quando a chave entra)
var _esc := Vector2.ONE             # escala do corpo inteiro (amassa / estica), em volta dos pés
var _estrelas := false
var _tum_t := -99
var _tick_vis := 0
var _sub := INF                     # kit: Tchibum nadando = y do centro da cabeça (só ela, cortada na água); INF = não
var _subr := -4.0                   # kit: Tchibum nadando = inclinação da cabeça (graus)
var _corte := INF                   # kit: Tchibum = o corpo some da linha d'água (y local, nos pés) para baixo
var _espuma := INF                  # kit: Tchibum em cima da coluna = altura dos pés (a espuma fica debaixo deles)
var _gig := 1.0                     # kit: Marretão = quanto a cabeça da marreta inchou

static func cfg() -> Dictionary:
	if _cfg.is_empty():
		_cfg = ArenaDados.ler("data/arena_teste/capivara_rig.json")
		_pc = ArenaDados.ler("data/arena_teste/capivara_partes.json")
		var gr: Dictionary = ArenaDados.ler("data/arena_teste/capivara_golpes_rig.json")
		_gk = gr.get("golpes", {})
		_fk = gr.get("finta", {})
		_kk = gr.get("kit", {})
		_ek = ArenaDados.ler("data/arena_teste/capivara_esquiva_rig.json").get("esquiva", {})
		_ak = ArenaDados.ler("data/arena_teste/capivara_apanha_rig.json").get("apanha", {})
	return _cfg

static func recarrega() -> void:
	_cfg = {}
	cfg()

func configura(n: int) -> void:
	cor_idx = n % 4
	cfg()
	_rng.seed = 7919 + n
	_fundo = Node2D.new()
	_fundo.draw.connect(_desenha_rastro)
	add_child(_fundo)
	for i in int(cfg()["esquiva"]["eco"]["max"]):     # ecos da esquiva: atrás do corpo, cada um uma silhueta na cor
		var cg := Node2D.new()                         # antes CanvasGroup (copiava a tela): agora o eco é a silhueta na cor
		var me := ShaderMaterial.new()
		me.shader = PECA_SH
		cg.material = me
		var nd := Node2D.new()
		nd.use_parent_material = true
		nd.draw.connect(_desenha_eco.bind(i))
		cg.add_child(nd)
		cg.visible = false
		add_child(cg)
		_ecos.append([cg, nd])
	_grupo = Node2D.new()
	var mat := ShaderMaterial.new()
	mat.shader = PECA_SH
	_grupo.material = mat
	add_child(_grupo)
	_corpo = Node2D.new()
	_corpo.draw.connect(_desenha)
	# o giro do corpo é posto na hora do desenho (_desenha): sem a suavização de física ele não chega 1 tick atrasado
	# (no Tchibum o 1º tick do nado saía com o giro do mergulho: o capacete de ponta-cabeça fora d'água)
	_corpo.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	_corpo.use_parent_material = true
	_mat_sombra = ShaderMaterial.new()
	_mat_sombra.shader = PECA_SH
	_mat_sombra.set_shader_parameter("modo", 1)
	_mat_borda = ShaderMaterial.new()
	_mat_borda.shader = PECA_SH
	_mat_borda.set_shader_parameter("modo", 1)
	_sombra_n = Node2D.new()
	_sombra_n.material = _mat_sombra
	_sombra_n.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	_sombra_n.draw.connect(_desenha_sombra)
	_grupo.add_child(_sombra_n)
	_borda_n = Node2D.new()
	_borda_n.material = _mat_borda
	_borda_n.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	_borda_n.draw.connect(_desenha_borda)
	_grupo.add_child(_borda_n)
	_grupo.add_child(_corpo)
	_topo = Node2D.new()
	_topo.draw.connect(_desenha_topo)
	add_child(_topo)
	_poe(_alvo_pose("parado"), true)

# ---------------------------------------------------------------- a pose-alvo de cada tick
func _alvo_pose(nome: String) -> Dictionary:
	_pose_nome = nome
	var po: Dictionary = cfg()["poses"].get(nome, cfg()["poses"]["parado"])
	var t: Array = po.get("tool", [14, -35, 55])
	var fe: Array = po.get("feet", [[-7, 0, 0], [7, 0, 0]])
	var hf: Array = po.get("hand_free", [20, -30])
	return {"lean": float(po.get("lean", 0)), "dx": float(po.get("dx", 0)), "dy": float(po.get("dy", 0)),
		"sq": float(po.get("sq", 1.0)), "head": float(po.get("head", 0)), "bend": float(po.get("bend", 0)),
		"tx": float(t[0]), "ty": float(t[1]), "ta": float(t[2]),
		"b_x": float(fe[0][0]), "b_y": float(fe[0][1]), "b_a": float(fe[0][2]),
		"f_x": float(fe[1][0]), "f_y": float(fe[1][1]), "f_a": float(fe[1][2]),
		"hx": float(hf[0]), "hy": float(hf[1]), "ear": float(po.get("ear", 0)),
		"om_x": float(po.get("om", [0, 0])[0]), "om_y": float(po.get("om", [0, 0])[1]),
		"pe_x": float(po.get("pe", [0, 0])[0]), "pe_y": float(po.get("pe", [0, 0])[1]),
		"hdy": float(po.get("hdy", 0)), "tsx": float(po.get("tsx", 1.0)),
		"_face": String(po.get("face", "normal")), "_swap": bool(po.get("swap", false)),
		"_tool_back": bool(po.get("tool_back", false)), "_free": String(po.get("free", "")), "_gira": int(po.get("gira", 0)),
		"_gira_longe": int(po.get("gira_longe", 0))}

func _mistura(a: Dictionary, b: Dictionary, k: float) -> Dictionary:
	var o := (a if k < 0.5 else b).duplicate()
	for ch in CHAVES:
		o[ch] = lerpf(float(a[ch]), float(b[ch]), k)
	return o

func _poe(a: Dictionary, ja := false) -> void:
	for ch in CHAVES:
		if ja or not p.has(ch):
			p[ch] = a[ch]
			v[ch] = 0.0
	flags = {"face": a["_face"], "swap": a["_swap"], "tool_back": a["_tool_back"], "free": a["_free"]}

func _mola(ch: String, alvo: float, m: Array) -> void:
	var w := TAU * float(m[0])
	var z := float(m[1])
	var h := DT / SUB
	for i in SUB:
		v[ch] += (-2.0 * z * w * v[ch] - w * w * (p[ch] - alvo)) * h
		p[ch] += v[ch] * h

## Um tick do desenho. Chamado pelo lutador (lutador.gd: _anima) no lugar dos quadros.
func atualiza(f: ArenaLutador) -> void:
	var c := cfg()
	scale = Vector2(float(f.face), 1.0)
	# virou de lado: o lado e a caixa viram no mesmo tick; o desenho "gira" como papel (estreita e volta)
	if int(f.face) != _face_vis:
		_face_vis = int(f.face)
		_vira_t = 0
	var papel: Array = c["virada"]["papel"]
	if _vira_t < papel.size():
		scale.x *= float(papel[_vira_t])
	_vira_t += 1
	_vy_hist.push_front(f.vy)
	if _vy_hist.size() > 8:
		_vy_hist.pop_back()
	_decola_t += 1
	var acc_x := (f.vx - _vx_ant) / DT * float(f.face)
	_vx_ant = f.vx
	_acc_s = lerpf(_acc_s, acc_x, float(c["corrida"]["arranque"]["suave"]))
	var imp: Dictionary = Data.ctrl.get("impacto", {})
	position = Vector2.ZERO
	var idade := f.tick - f.hit_t
	var mat := _grupo.material as ShaderMaterial
	var ef := 0
	if f.silhueta() or f.travado > 0:
		ef = 1 if (f.congela > 0 and idade < 3) else 2
	mat.set_shader_parameter("efeito", ef)
	mat.set_shader_parameter("clarao", float(imp.get("clarao_forca", 0.0)) if idade < int(imp.get("clarao_ticks", 0)) else 0.0)
	var ad: Dictionary = c.get("adesivo", {})
	var k_tela := absf(get_global_transform_with_canvas().get_scale().x) * get_viewport().get_final_transform().get_scale().x
	mat.set_shader_parameter("raio", float(ad.get("raio", 2.0)) * k_tela)
	var so: Array = ad.get("sombra", [0.5, 1.6])
	mat.set_shader_parameter("sombra", Vector2(float(so[0]) * float(f.face), float(so[1])) * k_tela)
	mat.set_shader_parameter("sombra_op", float(ad.get("sombra_opacidade", 0.25)))
	_tick_vis = f.tick
	_apanha_comeca(f)
	if f.congela > 0:                                   # congelada: a pose para; quem apanha treme
		if f.silhueta() and _ap_hit == f.hit_t:         # na pose do IMPACTO (amassa: vira panqueca na metade)
			var ki := _apanha_impacto(f)
			_poe(_pose_tick(ki), true)
			spin = float(ki["spin"]) * _ap_lado
			_spin_c = Vector2(float(ki["spin_c"][0]), float(ki["spin_c"][1]))
			_spin_c_on = true
			var ei: Array = ki["esc"]
			_esc = Vector2(float(ei[0]), float(ei[1]))
			_apanha_fx(f, ki, _pose_nome)
			_estrelas = false
		if f.silhueta() or f.travado > 0:
			var tp := float(imp.get("treme_px", 3.0)) * (1.0 if f.tick % 2 == 0 else -1.0)
			position = Vector2(tp * float(f.face), 0.0) if f.no_chao else Vector2(0.0, tp)
		_redesenha_corpo()
		ArenaDados.redesenha(_fundo)
		ArenaDados.redesenha(_topo)
		_grava(f)
		return
	if _ap_hit == f.hit_t and _ap_ini < 0:
		_ap_ini = f.tick
	var molas: Dictionary = c["molas"]
	var m: Array = molas["normal"]
	var a: Dictionary
	var cr: Dictionary = c["corrida"]
	var sl: Dictionary = c["salto"]
	var correndo := false
	var spin_alvo := 0.0
	# logo depois da esquiva o resto do deslize não é virada nem freada de corrida (fica parado ou já corre)
	var pos_esq := f.esq_t <= 0 and f.tick - _esq_tick <= int(c["esquiva"]["depois_ticks"])
	var g := f.golpe_atual() if (f.golpe != "" or not f.esp.is_empty()) else ""
	var gk := g
	if g != "" and _gk.has(g + "_" + f.golpe_vem):      # a Emenda sai de onde o golpe anterior deixou a marreta
		gk = g + "_" + f.golpe_vem
	elif g != "" and _gk.has(g + "_erro") and not f.acertou_atual():
		gk = g + "_erro"                              # ação 7: sem acertar, a marreta crava (até o contato é igual)
	var ks: Array = _gk.get(gk, []) if (g != "" and f.esp.is_empty() and g in c.get("por_tick", [])) else []
	var crit := false
	var borra := false
	var presa := false
	var reto := false
	var cima := false
	var exato := false
	var ap := false
	var giro_fixo := false
	var ap_esc := Vector2.ONE
	_estrelas = false
	_spin_c_on = false
	_sombra = false
	_vento = 0.0
	_sub = INF
	_subr = -4.0
	_gig = 1.0
	_corte = INF
	_espuma = INF
	if not ks.is_empty():
		# golpe desenhado tick a tick (coreografia aprovada): cada tick tem a sua pose; a marreta fica exata nos ticks
		# que viram caixa de acerto (o do contato e o anterior), o resto chega por uma mola dura (partes atrasam)
		# ritmo dos golpes (teste, ArenaGolpes.ritmo): o tick do jogo cai entre duas poses desenhadas; mistura as duas,
		# menos nos ticks da caixa de acerto (a marreta fica exata onde bate)
		var ge := maxi(f.gt - 1, 0)
		var u := float(ge) / ArenaGolpes.ritmo_de("capivara", g)
		var i := clampi(int(u), 0, ks.size() - 1)
		var kk: Dictionary = ks[i]
		var gl: Array = f._gl
		crit = (ge < gl.size() and not (gl[ge].get("hb", []) as Array).is_empty()) or \
			(ge + 1 < gl.size() and not (gl[ge + 1].get("hb", []) as Array).is_empty())
		a = _pose_tick(kk)
		var kn: Dictionary = ks[i + 1] if i + 1 < ks.size() else kk
		if not crit and u - float(i) > 0.001 and float(kn.get("flip", 1.0)) == float(kk.get("flip", 1.0)):
			a = _mistura(a, _pose_tick(kn), u - float(i))
			a["_air"] = lerpf(float(kk.get("air", 0.0)), float(kn.get("air", 0.0)), u - float(i))
		# corpo inteiro (2026-12-17): no pulinho do giro e no pulo do pesado o corpo todo sobe (só o desenho; o
		# lutador fica no chão e a caixa de acerto já conta a altura)
		var air := float(a.get("_air", 0.0))
		if air != 0.0:
			for ch in ["dy", "b_y", "f_y", "ty", "hy"]:
				a[ch] = float(a[ch]) + air
		_pose_nome = "%s_%d" % [gk, i]
		borra = bool(kk.get("borra", false)) and f.fase_atual() in ["prep", "ativo"]
		presa = bool(kk.get("presa", false))
		_estrelas = bool(kk.get("estrelas", false))
		reto = bool(kk.get("reto", false))
		cima = bool(kk.get("cima", false))          # ação 9 (Rasteira): varrida rente ao chão, o arco sobe por trás
		# ação 10 (Aríete): sombra no chão quando os dois pés estão no ar; meia-lua de giz na frente da marreta do
		# tamanho da velocidade (o passo do desenho); poeira nos pés quando o desenho troca (só no chão)
		_sombra = bool(kk.get("sombra", false)) and f.no_chao       # no ar a sombra ficaria nos pés
		if bool(kk.get("vento", false)) and f.fase_atual() == "ativo" and ge < gl.size():
			_vento = absf(float(gl[ge].get("dx", 0.0))) * ArenaGolpes.ritmo_de("capivara", g)
		if kk.has("fx") and _pose_nome != _ultima and f.no_chao:
			for e in kk["fx"]:
				_solta_fx(f, e)
		m = molas["tick"]
		if absf(float(kk["spin"])) > 0.01:
			spin_alvo = float(kk["spin"])
		_spin_c = Vector2(float(kk["spin_c"][0]), float(kk["spin_c"][1]))
		_spin_c_on = true
		scale.x *= float(kk["flip"])
	elif g != "" and not f.esp.is_empty() and _kk.has(f.kit_trilha):
		# o KIT (kit_anim.py, vídeo kit_capivara.mp4 aprovado; no jogo em 2026-12-17): a pose de cada tick da trilha
		# que o lutador mostra (bicho_capivara.gd › mostra), exata; giro, corpo virado e pulinho (air) do desenho
		var lt: Array = _kk[f.kit_trilha]
		var kk: Dictionary = lt[clampi(f.kit_i, 0, lt.size() - 1)]
		a = _pose_tick(kk)
		m = molas["tick"]
		exato = true
		_pose_nome = "%s_%d" % [f.kit_trilha, clampi(f.kit_i, 0, lt.size() - 1)]
		var air := float(a.get("_air", 0.0))
		if air != 0.0:
			for ch in ["dy", "b_y", "f_y", "ty", "hy"]:
				a[ch] = float(a[ch]) + air
		spin_alvo = float(kk["spin"])
		giro_fixo = true
		_spin_c = Vector2(float(kk["spin_c"][0]), float(kk["spin_c"][1]))
		if f.kit_trilha.begins_with("tch_"):          # Tchibum: o giro é em volta do centro JÁ no pulinho (como no
			_spin_c.y += air                          # desenho: gira e depois sobe); os outros ainda como no vídeo do kit
		_spin_c_on = true
		scale.x *= float(kk["flip"])
		_sub = float(kk.get("sub", INF))           # Tchibum nadando: só a cabeça fora d'água, boiando
		_subr = float(kk.get("subr", -4.0))
		_gig = float(kk.get("gig", 1.0))           # Marretão: a cabeça da marreta inchada
		# Tchibum (prancha aprovada em 2026-12-17, tchibum_capivara.py › MARCAS): arco de giz no mergulho, o corpo
		# cortado na linha d'água, poeira no empurrão e a espuma debaixo dos pés em cima da coluna
		borra = bool(kk.get("borra", false)) and f.fase_atual() in ["prep", "ativo"]
		_corte = float(kk.get("corte", INF))
		if bool(kk.get("espuma", false)):
			_espuma = air
		if kk.has("fx") and _pose_nome != _ultima and f.no_chao:
			for e in kk["fx"]:
				_solta_fx(f, e)
	elif g != "":
		var botao := String(f.golpes.get(g, {}).get("botao", "leve"))
		var par: Array = c["golpes"].get(g, c["por_botao"].get(botao, c["por_botao"]["leve"]))
		var fs := f.fase_atual()
		if fs == "prep":
			a = _alvo_pose(par[0])
			m = molas["preparo"]
		elif fs == "ativo" or fs == "segura":
			a = _alvo_pose(par[1])
			m = molas["ativo"]
			borra = fs == "ativo"
		elif _progresso(f) < float(c.get("volta_segura", 0.4)):     # o peso: a pancada fica um pouco antes de voltar
			a = _alvo_pose(par[1])
			m = molas["volta"]
		else:
			a = _alvo_pose("parado" if f.no_chao else "queda")
			m = molas["volta"]
	elif f.travado > 0:
		a = _alvo_pose("travado")
	elif _apanhando(f):
		# apanhar e voar (ação 6): a chave do tick (capivara_apanha_rig.json), por uma mola dura
		var kk := _apanha_chave(f)
		a = _pose_tick(kk)
		m = molas["tick"]
		ap = true
		spin_alvo = float(kk["_giro"])
		giro_fixo = true                                # o giro é o da chave (em pé = 0, sem a volta macia)
		_spin_c = Vector2(float(kk["spin_c"][0]), float(kk["spin_c"][1]))
		_spin_c_on = true
		var ek: Array = kk["esc"]
		ap_esc = Vector2(float(ek[0]), float(ek[1]))
		_estrelas = bool(kk.get("estrelas", false))
		_apanha_fx(f, kk, _pose_nome)
	elif f.esq_t > 0:
		# esquiva "salto na marreta" desenhada tick a tick (esquiva_arena.py): cada tick tem a sua pose, exata
		var kk := _esquiva_tick(f)
		a = _pose_tick(kk)
		m = molas["tick"]
		exato = true
		if absf(float(kk["spin"])) > 0.01:
			spin_alvo = float(kk["spin"])
			_spin_c = Vector2(float(kk["spin_c"][0]), float(kk["spin_c"][1]))
			_spin_c_on = true
		for e in kk.get("fx", []):
			_solta_fx(f, e)
	elif not f.no_chao:
		if _no_chao and f.vy < -100.0:
			_decola_t = 0                                # saiu do chão pulando
		var chute := int(sl["chute_ticks"])
		if f.salto_t < chute:                            # pulo no ar: primeiro chuta o ar para baixo...
			a = _alvo_pose("chute")
			m = molas["esquiva"]
		elif f.salto_t < int(sl["giro_ticks"]):          # ...depois a cambalhota encolhida (rápida no começo)
			a = _alvo_pose("encolhe")
			var k := float(f.salto_t - chute + 1) / float(int(sl["giro_ticks"]) - chute)
			spin_alvo = float(sl["giro_graus"]) * (1.0 - (1.0 - k) * (1.0 - k))
			m = molas["esquiva"]
		elif _decola_t < int(sl["decola_ticks"]):        # acabou de sair do chão: pernas esticadas, empurrando
			a = _alvo_pose("decola")
			m = molas["esquiva"]
		else:
			a = _no_ar(f.vy, sl)
			var atr: int = mini(int(sl["atraso_marreta"]), _vy_hist.size() - 1)
			var b := _no_ar(_vy_hist[atr], sl)          # marreta e cabeça seguem o vy de alguns ticks antes
			for ch in ["head", "tx", "ty", "ta"]:
				a[ch] = b[ch]
	elif (f.pouso > 0 or f.pouso_vis > 0) and f.tick - _ap_pousa_t >= int(c["apanhar"]["voa"]["pousa"]) + \
			int(c["apanhar"]["voa"]["ajeita"]):
		a = _alvo_pose("pouso")
	elif f.tick - _ap_pousa_t < int(c["apanhar"]["voa"]["pousa"]) + int(c["apanhar"]["voa"]["ajeita"]) and \
			f.vx * float(f.face) < float(cr["minimo_vx"]):
		a = _pose_tick(_ak["voa"]["ajeita"])         # pousou de mau jeito: se ajeita (escorregando; correr corta)
		_pose_nome = "ap_ajeita"
	elif not pos_esq and (f.vx * float(f.face) < -float(cr["minimo_vx"]) or (_ultima == "vira" and \
			absf(f.vx) <= float(cr["minimo_vx"]) and acc_x > 0.0)):
		# virou correndo: já olha para o outro lado e ainda escorrega (e segue na virada até arrancar)
		a = _alvo_pose("vira")
		m = molas["vira"]
	elif absf(f.vx) > float(cr["minimo_vx"]) and not (pos_esq and (acc_x < 0.0 or f.vx * float(f.face) < 0.0)):
		if not pos_esq and _acc_s < -float(cr["freia_acc"]):  # soltou: o corpo vai para trás, o pé da frente finca
			a = _alvo_pose("freia")
			m = molas["freia"]
		else:
			a = _alvo_pose("corre")
			correndo = true
			_corre(a, f, cr)
	else:
		a = _alvo_pose("parado")
		_parado(a, f, c["camadas"])
	_ap_sil_ant = f.silhueta()
	_esc = _esc.lerp(ap_esc, float(c["apanhar"]["esc_suave"]))
	if _esc.distance_to(Vector2.ONE) < 0.004:
		_esc = Vector2.ONE
	# saída do chão estica, chegada amassa (empurrão na mola do amasso)
	if _no_chao and not f.no_chao and f.vy < -100.0:
		v["sq"] += float(sl["estica"]) * 6.0
	if not _no_chao and f.no_chao:
		v["sq"] -= minf(float(sl["pouso_max"]), absf(_vy) * float(sl["pouso_amassa"])) * 6.0
	_no_chao = f.no_chao
	_vy = f.vy
	# a marreta gira pelo lado certo (golpe por cima ou por baixo) ou pelo caminho mais curto
	var da := float(a["ta"]) - float(p["ta"])
	var gira := int(a["_gira"])
	if gira > 0:
		da = fposmod(da, 360.0)
	elif gira < 0:
		da = -fposmod(-da, 360.0)
	else:
		da = wrapf(da, -180.0, 180.0)
		# de longe (marreta trocando de lado), vai pelo lado certo: por cima do ombro, nunca pelos pés
		var gl := int(a.get("_gira_longe", 0))
		if gl != 0 and absf(da) > 120.0 and signf(da) != float(gl):
			da += 360.0 * float(gl)
	a["ta"] = float(p["ta"]) + da
	if absf(float(p["ta"])) > 720.0:
		p["ta"] = wrapf(float(p["ta"]), -180.0, 180.0)
		a["ta"] = float(p["ta"]) + da
	for ch in CHAVES:
		var mm: Array = m
		if correndo and (ch.begins_with("b_") or ch.begins_with("f_") or ch == "dy"):
			mm = molas["pes_correndo"]
		elif correndo and ch in ["sq", "bend", "lean"]:
			mm = molas["corrida"]
		elif g == "" and not correndo and ch in ["tx", "ty", "ta"]:
			mm = molas["marreta"]                   # fora do golpe, a marreta é pesada: chega atrasada e passa um pouco
		elif ch == "sq":
			mm = molas["amasso"] if (g == "" and f.esq_t <= 0 and not ap) else m
		_mola(ch, float(a[ch]), mm)
	p["sq"] = clampf(float(p["sq"]), 0.6, 1.4)
	if crit:                                        # a marreta onde a caixa de acerto está, sem atraso
		for ch in ["tx", "ty", "ta", "tsx"]:
			p[ch] = a[ch]
			v[ch] = 0.0
	if exato:                                       # esquiva: o corpo e a marreta na pose do tick (marreta fincada
		for ch in CHAVES:                           # parada no chão); só cabeça, orelhas e capacete atrasam
			if not ch in ["head", "ear", "hdy"]:
				p[ch] = a[ch]
				v[ch] = 0.0
	# a marreta troca de lado (atrás / na frente do corpo) só perto do lugar: não passa na frente da cara no caminho
	var tb := bool(a["_tool_back"])
	if _pose_nome.begins_with("finta_"):
		pass                                        # finta: a marreta vem pela frente (a pancada que não veio)
	elif g == "" and tb != bool(flags["tool_back"]) and sin(deg_to_rad(float(p["ta"]))) < -0.5:
		tb = true                                   # passando por cima da cabeça: por trás dela, nunca na frente da cara
	elif tb != bool(flags["tool_back"]) and absf(float(p["ta"]) - float(a["ta"])) > float(c.get("troca_lado_graus", 70.0)):
		tb = flags["tool_back"]
	flags = {"face": a["_face"], "swap": a["_swap"], "tool_back": tb, "free": a["_free"]}
	_secundarias(f, c["camadas"])
	_ultima = _pose_nome
	if giro_fixo or spin_alvo != 0.0:
		spin = spin_alvo
	else:
		spin = lerpf(wrapf(spin, -180.0, 180.0), 0.0, 0.5) if absf(spin) > 0.5 else 0.0
	if f.silhueta() and idade < 2:
		scale *= Vector2(1.08, 0.88)
	_ecos_tick(f, c["esquiva"], mat)
	for r in _riscos:
		r[2] = int(r[2]) + 1
	_riscos = _riscos.filter(func(r: Array) -> bool: return int(r[2]) < RISCO_VIDA)
	_borra(f, borra, reto, c["borrao"], cima)
	_racha_tick(f, presa)
	_redesenha_corpo()
	ArenaDados.redesenha(_fundo)
	ArenaDados.redesenha(_topo)
	_grava(f)

# ---------------------------------------------------------------- apanhar e voar (ação 6, aprovada em 2026-12-17)
## Começa a reação num acerto novo e acompanha o que acontece depois (quique, pouso, o controle voltando no ar).
func _apanha_comeca(f: ArenaLutador) -> void:
	if f.silhueta() and f.hit_t != _ap_hit:           # acerto novo: começa na congelada, no IMPACTO
		_ap_hit = f.hit_t
		_ap_tipo = f.apanha if f.apanha != "" else ("leve" if f.preso > 0 else "voa")
		_ap_ini = -1 if f.congela > 0 else f.tick
		_ap_cong0 = maxi(f.congela, 1)
		_ap_lado = 1.0 if f.vx * float(f.face) <= 0.0 else -1.0
		_ap_spin = 0.0
		_ap_chao_t = -99
		_ap_quica_t = -99
		_ap_quica_ant = f.quica
		_ap_voando = false
		_ap_fim_t = -99
		_ap_pousa_t = -99
		_ap_chave = ""
	if f.congela > 0 or _ap_hit != f.hit_t or not _ap_tipo in ["voa", "amassa"]:
		return
	if f.quica:
		_ap_quica_ant = true
	elif _ap_quica_ant:
		_ap_quica_ant = false
		if f.vy < 0.0:                                   # quicou neste tick (ainda no chão; sobe no próximo)
			_ap_quica_t = f.tick
	if not f.no_chao and (f.silhueta() or f.lancado):
		_ap_voando = true
	elif f.no_chao and _ap_voando and f.tick != _ap_quica_t:
		_ap_voando = false
		_ap_pousa_t = f.tick
	var voo := _ap_voo(f)
	if _ap_voo_ant and not voo and not f.no_chao and _ap_fim_t < 0:
		_ap_fim_t = f.tick                               # acabou o voo sem controle: pirueta e fica em pé
		_ap_pir0 = _ap_spin
	_ap_voo_ant = voo

## O voo (estica, cambalhota, estrela): sem controle, ou com o controle de volta enquanto ainda sobe ou está no alto
## (até cair mais depressa que cai_vy) e sem ter feito nada (pulo, esquiva e golpe cortam o voo).
func _ap_voo(f: ArenaLutador) -> bool:
	if f.silhueta():
		return true
	return f.lancado and not f.no_chao and _ap_fim_t < 0 and f.esq_t <= 0 and f.golpe == "" and \
		f.salto_t >= f.tick - f.hit_t and f.vy < float(cfg()["apanhar"]["voa"]["cai_vy"])

## Ainda reagindo: sem controle, na pirueta (no ar) ou pousando de mau jeito.
func _apanhando(f: ArenaLutador) -> bool:
	if _ap_hit != f.hit_t or _ap_ini < 0:
		return false
	if f.silhueta():
		return true
	var cv: Dictionary = cfg()["apanhar"]["voa"]
	if f.esq_t > 0 or f.salto_t < f.tick - f.hit_t:
		return false
	if _ap_tipo in ["voa", "amassa"] and _ap_voo(f):
		return true
	if not f.no_chao and f.tick - _ap_fim_t < int(cv["pirueta"]):
		return true
	return f.no_chao and f.tick - _ap_pousa_t < int(cv["pousa"])

## Uma chave de capivara_apanha_rig.json (grupo leve/rasteira/amassa: índice; voa: nome).
func _ap_k(grupo: String, chave) -> Dictionary:
	_pose_nome = "ap_%s_%s" % [grupo, str(chave)]
	return _ak[grupo][chave]

## A pose do IMPACTO (na congelada do acerto). Amassa no chão: vira panqueca na metade da congelada.
func _apanha_impacto(f: ArenaLutador) -> Dictionary:
	match _ap_tipo:
		"leve":
			return _ap_k("leve", 0)
		"rasteira":
			return _ap_k("rasteira", 0)
		"amassa":
			return _ap_k("amassa", 1 if (f.no_chao and f.congela <= _ap_cong0 / 2) else 0)
	return _ap_k("voa", "dobra")

## Giro que volta a ficar em pé: o "em pé" mais perto, sem voltar para trás mais que 60°.
static func _ap_para_pe(s: float, dirg: float, vel: float) -> float:
	var alvo := snappedf(s, 360.0)
	if (alvo - s) * dirg < 0.0 and absf(alvo - s) > 60.0:
		alvo += 360.0 * dirg
	return move_toward(s, alvo, vel)

## A chave deste tick depois da congelada; _giro = o giro do corpo inteiro (graus).
func _apanha_chave(f: ArenaLutador) -> Dictionary:
	var ca: Dictionary = cfg()["apanhar"]
	var n := f.tick - _ap_ini
	var kk: Dictionary
	var giro := 0.0
	if _ap_tipo == "leve":
		var cl: Dictionary = ca["leve"]
		var sac := int(cl["sacode"])
		var r := int(cl["recua"])
		var mx := r + int(cl["maximo"])
		var tm := mx + int(cl["tum"])
		if f.preso > 0 and f.preso <= 3 * sac:          # os últimos ticks presa: sacode a cabeça
			kk = _ap_k("leve", 6 + (3 * sac - f.preso) / sac)
		elif n < r:
			kk = _ap_k("leve", 1)
		elif n < mx:
			kk = _ap_k("leve", 2)
		elif n < tm:
			kk = _ap_k("leve", 3)
		else:
			kk = _ap_k("leve", 4 + ((n - tm) / int(cl["cambaleia"])) % 2)
		giro = float(kk["spin"]) * _ap_lado
	elif _ap_tipo == "rasteira":
		var cr: Dictionary = ca["rasteira"]
		if not f.no_chao and _ap_chao_t < 0:
			kk = _ap_k("rasteira", 1)                    # no ar, deitada de costas
		else:
			if _ap_chao_t < 0:
				_ap_chao_t = f.tick
			var mm := f.tick - _ap_chao_t
			var pr := int(cr["pronta"])
			if f.preso > 0 and f.preso <= pr:
				kk = _ap_k("rasteira", 6)
			elif f.preso > 0 and f.preso <= pr + int(cr["levanta"]):
				kk = _ap_k("rasteira", 5)
			elif mm < int(cr["senta"]):
				kk = _ap_k("rasteira", 2)
			else:
				kk = _ap_k("rasteira", 3 + ((mm - int(cr["senta"])) / int(cr["tonta"])) % 2)
		giro = float(kk["spin"]) * _ap_lado
	else:
		var cv: Dictionary = ca["voa"]
		var cm: Dictionary = ca["amassa"]
		var q := f.tick - _ap_quica_t
		var dirg := -_ap_lado
		var am := _ap_tipo == "amassa"
		if am and f.quica:                              # ainda vai quicar: amassada caindo, panqueca no chão
			kk = _ap_k("amassa", 1 if f.no_chao else 0)
		elif am and q == 0:
			kk = _ap_k("amassa", 1)                      # PANQUECA no quique
		elif am and q >= 1 and q <= int(cm["quica"]):
			kk = _ap_k("amassa", 2)                      # quica esticada
		elif am and q > int(cm["quica"]) and q <= int(cm["quica"]) + int(cm["sobe"]):
			kk = _ap_k("amassa", 3)                      # sobe girando
			_ap_spin = move_toward(_ap_spin, float(kk["spin"]) * _ap_lado, float(f.giros[0]))
		elif f.no_chao:
			kk = _ap_k("voa", "pousa")                   # pousou de mau jeito (ou escorrega sem controle): em pé
			_ap_spin = snappedf(_ap_spin, 360.0)
		elif _ap_voo(f):
			if not am and n < int(cv["estica"]):
				kk = _ap_k("voa", "estica")
				_ap_spin = float(kk["spin"]) * _ap_lado
			elif absf(f.vy) >= float(cv["estrela_vy"]):
				kk = _ap_k("voa", "bola")                # subindo ou caindo depressa: cambalhota
				_ap_spin += dirg * float(f.giros[0])
			else:                                       # no alto (devagar): estrela, os braços rodando
				var ate := fposmod(-_ap_spin * dirg, 360.0)    # quanto falta para ficar em pé, girando para o mesmo lado
				if ate > 60.0 and 360.0 - ate > 60.0:
					kk = _ap_k("voa", "bola")            # ainda longe de em pé: rola até perto e abre a estrela
					_ap_spin += dirg * float(f.giros[0])
				else:
					kk = _ap_k("voa", "estrela" if (n / int(cv["estrela"])) % 2 == 0 else "estrela2")
					_ap_spin = _ap_para_pe(_ap_spin, dirg, float(f.giros[0]))
		else:                                           # o controle voltou no ar: pirueta e fica em pé
			var pir := int(cv["pirueta"])
			var u := clampf(float(f.tick - _ap_fim_t + 1) / float(pir), 0.0, 1.0)
			var alvo := snappedf(_ap_pir0, 360.0)
			while (alvo - _ap_pir0) * dirg < 180.0:
				alvo += 360.0 * dirg
			_ap_spin = lerpf(_ap_pir0, alvo, 1.0 - (1.0 - u) * (1.0 - u))
			kk = _ap_k("voa", "pirueta" if u < 0.6 else "queda")
		giro = _ap_spin
	var o := kk.duplicate()
	o["_giro"] = giro
	return o

## Efeitos que saem quando a chave entra: poeira, o tum do capacete.
func _apanha_fx(f: ArenaLutador, kk: Dictionary, nome: String) -> void:
	if nome == _ap_chave:
		return
	_ap_chave = nome
	if kk.has("poeira"):
		var e: Array = ["poeira"]
		e.append_array(kk["poeira"])
		_solta_fx(f, e)
	if bool(kk.get("tum", false)):
		_tum_t = _tick_vis

## Na frente do corpo e fora da tinta de quem apanha: estrelinhas rodando na cabeça (tonta) e o tum do capacete.
func _desenha_topo() -> void:
	if _espuma != INF and not p.is_empty():            # Tchibum em cima da coluna: espuma de papel debaixo dos pés
		for e in [[-14.0, 2.0, 7.0], [-4.0, 4.0, 8.5], [8.0, 3.0, 8.0], [16.0, 1.0, 6.0]]:
			var q := Vector2(float(e[0]), _espuma + float(e[1]))
			_topo.draw_circle(q + Vector2(1.2, 1.6), float(e[2]) + 1.6, Color(INK, 0.18))
			_topo.draw_circle(q, float(e[2]) + 1.6, Color("#fffaf0"))
			_topo.draw_circle(q, float(e[2]), Color("#f4efe4"))
	var ca: Dictionary = cfg().get("apanhar", {})
	var ct: Dictionary = ca.get("tum", {})
	var tum_k := _tick_vis - _tum_t
	if _pc.is_empty() or p.is_empty() or not (_estrelas or tum_k < int(ct.get("vida", 0))):
		return
	var o := _monta()
	var x := _corpo_xf()
	var hc: Vector2 = o["capacete"][0]
	if _estrelas:
		var ce: Dictionary = ca["estrelas"]
		var c0 := x * ((hc + Vector2(0.0, -float(ce["sobe"]))) * _esc)
		var tam := float(ce["tam"])
		for i in 3:
			var an := deg_to_rad(float(_tick_vis) * float(ce["graus_tick"]) + 120.0 * float(i))
			var cc := c0 + Vector2(cos(an), sin(an) * float(ce["achata"])) * float(ce["raio"])
			var pts := PackedVector2Array()
			for j in 10:
				var r := tam * (1.0 if j % 2 == 0 else 0.45)
				pts.append(cc + Vector2(0, -r).rotated(deg_to_rad(36.0 * float(j))))
			_topo.draw_colored_polygon(pts, Color("#ffd23f"))
			pts.append(pts[0])
			_topo.draw_polyline(pts, INK, 1.2, true)
	if tum_k < int(ct.get("vida", 0)):
		var al := 1.0 - float(tum_k) / float(ct["vida"])
		var c1 := x * ((hc + Vector2(0.0, -float(ct["sobe"]))) * _esc)
		var rr: Array = ct["raio"]
		for g in [-60.0, -90.0, -120.0]:
			var d := Vector2.from_angle(deg_to_rad(g))
			_topo.draw_line(c1 + d * float(rr[0]), c1 + d * float(rr[1]), Color(INK, al), 2.4, true)

## Amostras do rastro da marreta: nos ticks marcados "borra" (corpo_capivara.py: BORRA) guarda a marreta mostrada
## (pegada, ângulo, encurtamento, com o giro) e onde o corpo estava; cada amostra vive 'vida' ticks. O desenho é o
## "arco" (_desenha_rastro_golpe).
func _borra(f: ArenaLutador, borra: bool, reto: bool, cb: Dictionary, cima := false) -> void:
	var am := {"g": _gira(Vector2(float(p["tx"]), float(p["ty"]))), "a": float(p["ta"]) + spin, "s": float(p["tsx"]),
		"xf": global_transform, "t": f.tick, "n": f.golpe_n, "reto": reto, "cima": cima, "chao": f.no_chao}
	if borra:
		if (borrao.is_empty() or int(borrao[-1]["n"]) != f.golpe_n) and not _ult_am.is_empty() and \
				int(_ult_am["n"]) == f.golpe_n:
			borrao.append(_ult_am)
		borrao.append(am)
	_ult_am = am
	var vida := int(round(float(cb["vida"]) * (1.0 if not f.esp.is_empty() else ArenaGolpes.ritmo_de("capivara"))))  # kit: 1×
	borrao = borrao.filter(func(q: Dictionary) -> bool: return f.tick - int(q["t"]) < vida)
	_agora_t = f.tick

var _agora_t := 0

## Ação 7: a marreta presa no chão (Marretada errada) racha o chão em volta da cabeça dela; a racha fica no mundo
## e some aos poucos depois que a marreta sai (capivara_rig.json › racha).
var _racha := {}
var _sombra := false                   # ação 10: os dois pés no ar (Aríete quicando): sombra no chão
var _vento := 0.0                      # ação 10: velocidade do Aríete (px por desenho); 0 = sem meia-lua

func _racha_tick(f: ArenaLutador, presa: bool) -> void:
	if presa:
		var g := _gira(Vector2(float(p["tx"]), float(p["ty"])))
		var cab := g + Vector2(37.0 * float(p["tsx"]), 0.0).rotated(deg_to_rad(float(p["ta"]) + spin))
		var w := global_transform * cab
		if _racha.is_empty() or f.tick - int(_racha["ate"]) > 1:
			_racha = {"p": Vector2(w.x, global_transform.origin.y), "ate": f.tick}
		_racha["ate"] = f.tick
	elif not _racha.is_empty() and f.tick - int(_racha["ate"]) > int(cfg()["racha"]["some"]):
		_racha = {}

func _desenha_racha() -> void:
	if _racha.is_empty():
		return
	var rc: Dictionary = cfg()["racha"]
	var a := clampf(1.0 - float(_agora_t - int(_racha["ate"])) / float(rc["some"]), 0.0, 1.0)
	var hp: Vector2 = _racha["p"]
	var k := absf(global_transform.get_scale().y)
	for r in rc["riscos"]:                             # [ângulo, comprimento]
		var ang := deg_to_rad(float(r[0]))
		var l := float(r[1])
		var a0 := hp + Vector2(8.0 * k * cos(ang), 2.0)
		var a1 := a0 + Vector2(l * k * cos(ang), -l * k * sin(ang) * 0.35 + 3.0)
		_fundo.draw_line(_fundo.to_local(a0), _fundo.to_local(a1), Color(rc["cor"], 0.7 * a), 2.0, true)
	for t in rc["torroes"]:                            # [dx, raio]
		var rr := float(t[1])
		_fundo.draw_circle(_fundo.to_local(hp + Vector2(float(t[0]) * k, -rr * k * 0.6)), rr, Color(rc["terra"], a))

## Ação 10 (Aríete): sombra no chão quando quica; "cortar o vento": meia-lua de giz na frente da cabeça da
## marreta, do tamanho da velocidade (capivara_rig.json › vento).
func _desenha_vento() -> void:
	var vc: Dictionary = cfg().get("vento", {})
	if vc.is_empty() or p.is_empty():
		return
	if _sombra:
		var sx := float(p.get("dx", 0.0))
		_fundo.draw_set_transform(Vector2(sx, 1.0), 0.0, Vector2(1.0, float(vc["sombra_achata"])))
		_fundo.draw_circle(Vector2.ZERO, float(vc["sombra_raio"]), Color(INK, float(vc["sombra_op"])))
		_fundo.draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
	if _vento <= 0.0:
		return
	var c := _ponta() + Vector2(float(vc["afasta"]), 0.0)
	var r := float(vc["raio"]) + float(vc["por_px"]) * _vento
	var w := float(vc["grossura"]) * r
	var ab := deg_to_rad(float(vc["abre"]))
	var pts := PackedVector2Array()
	var n := 14
	for i in n + 1:                                    # borda de fora
		var a := -ab + 2.0 * ab * float(i) / float(n)
		pts.append(c + Vector2(cos(a), sin(a)) * r)
	for i in range(n, -1, -1):                         # borda de dentro: o mesmo arco, recuado (fina nas pontas)
		var a := -ab + 2.0 * ab * float(i) / float(n)
		pts.append(c - Vector2(w, 0.0) + Vector2(cos(a), sin(a)) * r)
	var sb := PackedVector2Array()
	for q in pts:
		sb.append(q + Vector2(1.2, 1.4))
	_fundo.draw_colored_polygon(sb, Color(INK, float(vc["sombra"])))
	_fundo.draw_colored_polygon(pts, Color(String(vc["cor"]), float(vc["op"])))

## A cabeça da marreta (centro, eixo do cabo e meio-tamanhos) no ponto u entre duas amostras, no mundo.
func _cabeca(q0: Dictionary, q1: Dictionary, u: float, sc: float) -> Array:
	var x0: Transform2D = q0["xf"]
	var x1: Transform2D = q1["xf"]
	var chao := lerpf(x0.origin.y, x1.origin.y, u) - 10.0
	if not bool(q0.get("chao", true)) and not bool(q1.get("chao", true)):
		chao = INF                                    # no ar (Meteoro): o rastro desce abaixo dos pés
	if signf(x0.determinant()) != signf(x1.determinant()):
		# giro (o corpo vira de costas): a cabeça passa em volta do corpo, em linha no mundo, com a curva da volta
		# (mexer a transformação espelhada com a normal daria uma volta por baixo do chão)
		var a0 := _cabeca(q0, q0, 0.0, sc)
		var a1 := _cabeca(q1, q1, 0.0, sc)
		var cw: Vector2 = (a0[0] as Vector2).lerp(a1[0], u) + Vector2(0.0, 10.0 * sin(PI * u))
		var e: Vector2 = (a0[1] as Vector2).lerp(a1[1], u)
		e = e.normalized() if e.length() > 0.05 else (a1[1] as Vector2)
		return [Vector2(cw.x, minf(cw.y, chao)), e, lerpf(float(a0[2]), float(a1[2]), u), 16.5 * sc]
	var r := 37.0 + 11.0 * (1.0 - sc)                 # a borda de fora fica no lugar (a parte que bate)
	var xf: Transform2D = x0.interpolate_with(x1, u)
	var s := lerpf(float(q0["s"]), float(q1["s"]), u)
	var ang := deg_to_rad(lerpf(float(q0["a"]), float(q1["a"]), u))
	var c: Vector2
	if bool(q1["reto"]):                              # varrida de lado: a cabeça vai em linha reta
		var c0: Vector2 = q0["g"] + Vector2(r * float(q0["s"]), 0).rotated(deg_to_rad(float(q0["a"])))
		var c1: Vector2 = q1["g"] + Vector2(r * float(q1["s"]), 0).rotated(deg_to_rad(float(q1["a"])))
		c = c0.lerp(c1, u)
		ang = deg_to_rad(float(q1["a"]))
	else:
		c = (q0["g"] as Vector2).lerp(q1["g"], u) + Vector2(r * s, 0).rotated(ang)
	var eixo := xf.basis_xform(Vector2.from_angle(ang)).normalized()
	var w := xf * c
	return [Vector2(w.x, minf(w.y, chao)), eixo, 11.0 * sc * maxf(absf(s), 0.35), 16.5 * sc]

## As amostras de cada golpe (n) viram um caminho só, com 'sub' pedaços entre um tick e outro.
func _trilhas() -> Array:
	var trilhas := []
	var atual := []
	for i in borrao.size():
		if i > 0 and int(borrao[i]["n"]) != int(borrao[i - 1]["n"]):
			trilhas.append(atual)
			atual = []
		atual.append(borrao[i])
	trilhas.append(atual)
	return trilhas

## Pedaços de uma trilha: [q0, q1, u, idade].
func _pedacos(tr: Array, sub: int) -> Array:
	var pts := []
	for i in range(1, tr.size()):
		for j in sub:
			var u := float(j) / sub
			pts.append([tr[i - 1], tr[i], u, lerpf(float(_agora_t - int(tr[i - 1]["t"])), float(_agora_t - int(tr[i]["t"])), u)])
	pts.append([tr[-2], tr[-1], 1.0, float(_agora_t - int(tr[-1]["t"]))])
	return pts

## Onde a mão segura a marreta no ponto u entre duas amostras, no mundo.
func _pegada(q0: Dictionary, q1: Dictionary, u: float) -> Vector2:
	var x0: Transform2D = q0["xf"]
	var x1: Transform2D = q1["xf"]
	if signf(x0.determinant()) != signf(x1.determinant()):
		return (x0 * (q0["g"] as Vector2)).lerp(x1 * (q1["g"] as Vector2), u)
	return x0.interpolate_with(x1, u) * (q0["g"] as Vector2).lerp(q1["g"], u)

## Rastro do golpe = "arco" (aprovado em 2026-12-17, art/out/arena/rastro_prancha.png; no lugar da faixa azul
## reprovada): meia-lua de giz branco ATRÁS do corpo (a cara e a marreta ficam sempre por cima) e do lado de FORA da volta da
## marreta (da mão para a cabeça e além), então aparece em volta do bicho; a ponta para 'folga_px' antes da cabeça da
## marreta. Só aparece se a cabeça andou de verdade ('min_px'): marreta quase parada não deixa nada.
func _desenha_rastro_golpe() -> void:
	if borrao.size() < 2:
		return
	var cb: Dictionary = cfg()["borrao"]
	var ce: Dictionary = cb["arco"]
	var vida := float(ce["vida"]) * ArenaGolpes.ritmo_de("capivara")
	var inv := _fundo.get_global_transform().affine_inverse()
	for tr in _trilhas():
		if tr.size() < 2:
			continue
		var gira := false                             # o corpo virou de costas no meio (giro): redemoinho em volta
		for i in range(1, tr.size()):
			if signf((tr[i]["xf"] as Transform2D).determinant()) != signf((tr[i - 1]["xf"] as Transform2D).determinant()):
				gira = true
		if gira:
			_redemoinho(tr, ce, vida, inv)
			continue
		var pts := _pedacos(tr, int(cb["sub"]))
		var ponta: Vector2 = _cabeca(pts[-1][0], pts[-1][1], float(pts[-1][2]), 1.0)[0]
		# o rabo encolhe (pedaços mais velhos que 'rabo_vida' saem) e o arco inteiro some junto, pela idade da ponta
		var rv := float(ce["rabo_vida"]) * ArenaGolpes.ritmo_de("capivara")
		pts = pts.filter(func(x: Array) -> bool: return float(x[3]) <= rv)
		var n := pts.size()
		if n < 3:
			continue
		var vivo := clampf(1.0 - float(pts[-1][3]) / vida, 0.0, 1.0)
		var cs := []
		var fs := []
		var ops := []
		var comp := 0.0
		var corta := 0                                # da ponta para trás, os pedaços que ficam embaixo da cabeça
		for i in range(n - 1, -1, -1):
			if (_cabeca(pts[i][0], pts[i][1], float(pts[i][2]), 1.0)[0] as Vector2).distance_to(ponta) >= float(ce["folga_px"]):
				break
			corta += 1
		n -= corta
		if n < 3:
			continue
		for i in n:
			var cab := _cabeca(pts[i][0], pts[i][1], float(pts[i][2]), 1.0)
			var c: Vector2 = cab[0]
			if i > 0:
				comp += c.distance_to(cs[-1])
			cs.append(c)
			var o: Vector2 = c - _pegada(pts[i][0], pts[i][1], float(pts[i][2]))
			fs.append(o.normalized() if o.length() > 0.5 else Vector2.UP)
			ops.append(vivo)
		if comp < float(ce["min_px"]):
			continue
		# o lado de fora: a normal do caminho, sempre do mesmo lado na trilha inteira (sem torcer), o lado para longe
		# da mão na maioria dos pontos; varrida reta (a mão nem de um lado nem do outro): por cima
		var nn := []
		var soma := 0.0
		var cima := 0.0
		for i in n:
			var m: Vector2 = (cs[mini(i + 1, n - 1)] - cs[maxi(i - 1, 0)])
			var q: Vector2 = Vector2(-m.y, m.x).normalized() if m.length() > 0.01 else Vector2.ZERO
			nn.append(q)
			soma += q.dot(fs[i])
			cima += q.dot(Vector2.UP)
		var lado := signf(soma) if absf(soma) > 0.3 * n else (signf(cima) if cima != 0.0 else 1.0)
		if bool(tr[-1].get("cima", false)) and cima != 0.0:   # varrida rente ao chão (Rasteira): o arco fica por cima
			lado = signf(cima)
		for i in n:
			nn[i] = (nn[i] as Vector2) * lado
		var uus := []
		var acc := 0.0
		for i in n:
			if i > 0:
				acc += (cs[i] as Vector2).distance_to(cs[i - 1])
			uus.append(acc / maxf(comp, 0.001))
		_arco(cs, nn, uus, ops, ce, inv)

## Giro (leve 3): a cabeça da marreta dá a volta no corpo, então o rastro é um redemoinho oval em volta do bicho, na
## altura média da marreta, que cresce a cada tick do giro ('giro_amostras' = ticks da tabela até a volta completa) e
## afina no rabo. Atrás do corpo, como os outros.
func _redemoinho(tr: Array, ce: Dictionary, vida: float, inv: Transform2D) -> void:
	var ult: Dictionary = tr[-1]
	var vivo := clampf(1.0 - float(_agora_t - int(ult["t"])) / vida, 0.0, 1.0)
	if vivo <= 0.0:
		return
	var xf: Transform2D = ult["xf"]
	var raiz := xf.origin
	var rx := 0.0
	var alt := 0.0
	for q in tr:
		var cab: Vector2 = _cabeca(q, q, 0.0, 1.0)[0]
		rx = maxf(rx, absf(cab.x - raiz.x))
		alt += raiz.y - cab.y
	alt /= tr.size()
	rx = maxf(rx, 40.0) + float(ce["giro_folga"])
	var ry := rx * float(ce["giro_achata"])
	var c := raiz - Vector2(0.0, alt + float(ce.get("giro_sobe", 0.0)))
	var frente := 1.0 if (tr[0]["xf"] as Transform2D).x.x >= 0.0 else -1.0
	var prog := clampf(float(tr.size() - 1) / (float(ce["giro_amostras"]) * ArenaGolpes.ritmo_de("capivara")), 0.15, 1.0)
	var volta := TAU * 0.9 * prog
	var n := 36
	var cs := []
	var nn := []
	var uus := []
	var ops := []
	for i in n:
		var u := float(i) / (n - 1)
		var th := volta * u                         # 0 = na frente, depois por baixo (lado de cá), atrás, por cima
		cs.append(c + Vector2(frente * rx * cos(th), ry * sin(th)))
		nn.append(Vector2(frente * cos(th) / rx, sin(th) / ry).normalized())
		uus.append(u)
		ops.append(vivo)
	var cg := ce.duplicate()
	cg["fora"] = ce.get("giro_fora", 18.0)
	cg["dentro"] = ce.get("giro_dentro", -2.0)
	_arco(cs, nn, uus, ops, cg, inv)

## Faixa de quadriláteros ao longo do caminho: a[i]/b[i] = as duas bordas, ca[i]/cb[i] = as cores delas.
func _faixa_fundo(a: Array, b: Array, ca: Array, cb2: Array) -> void:
	for i in range(1, a.size()):
		_fundo.draw_primitive(PackedVector2Array([a[i - 1], a[i], b[i]]), PackedColorArray([ca[i - 1], ca[i], cb2[i]]), PackedVector2Array())
		_fundo.draw_primitive(PackedVector2Array([a[i - 1], b[i], b[i - 1]]), PackedColorArray([ca[i - 1], cb2[i], cb2[i - 1]]), PackedVector2Array())

## "arco": meia-lua de giz branco, cheia. Borda de fora nítida (onde a marreta bate); cheia até 'cheio' da largura e
## depois some para dentro; fina no rabo, larga na cabeça; uma sombra de tinta fraca embaixo para ler no céu claro.
func _arco(cs: Array, nn: Array, uus: Array, ops: Array, ce: Dictionary, inv: Transform2D) -> void:
	var fora := float(ce["fora"])
	var cheio := float(ce["cheio"])
	var de := Vector2(ce["sombra_desloca"][0], ce["sombra_desloca"][1])
	var ext := []
	var mei := []
	var inn := []
	var s_ext := []
	var s_inn := []
	var c_a := []
	var c_0 := []
	var c_s := []
	var c_s0 := []
	for i in cs.size():
		var u: float = uus[i]
		var prof := pow(u, float(ce["rabo"])) * (1.0 - 0.7 * smoothstep(0.8, 1.0, u))
		var c: Vector2 = cs[i]
		var q: Vector2 = nn[i]
		var e := c + q * fora * prof
		var d := c + q * float(ce["dentro"]) * prof
		ext.append(inv * e)
		mei.append(inv * e.lerp(d, cheio))
		inn.append(inv * d)
		s_ext.append(inv * (e + de))
		s_inn.append(inv * (e.lerp(d, cheio) + de))
		var al: float = ops[i] * lerpf(0.7, 1.0, u)
		c_a.append(Color(CREME, al * float(ce["op"])))
		c_0.append(Color(CREME, 0.0))
		c_s.append(Color(INK, al * float(ce["sombra"])))
		c_s0.append(Color(INK, 0.0))
	_faixa_fundo(s_ext, s_inn, c_s, c_s0)
	_faixa_fundo(ext, mei, c_a, c_a)
	_faixa_fundo(mei, inn, c_a, c_0)

## Onda da respiração: 0 = ar solto (embaixo), 1 = peito cheio. Enche mais depressa do que solta (enche em 'enche'
## da volta), com começo e fim macios.
static func _onda(u: float, enche: float) -> float:
	u = fposmod(u, 1.0)
	var k := u / enche if u < enche else 1.0 - (u - enche) / (1.0 - enche)
	return k * k * (3.0 - 2.0 * k)

## Camadas da capivara parada (processo do movimento, ação 1): respira (o quadril assenta e sobe, o peito enche e
## arqueia, a cabeça e a marreta chegam depois) e passa o peso de um pé para o outro, devagar. Os pés não saem do lugar.
func _parado(a: Dictionary, f: ArenaLutador, cm: Dictionary) -> void:
	var rs: Dictionary = cm["respira"]
	var tk := float(f.tick)
	var u := tk / float(rs["ticks"])
	var en := float(rs["enche"])
	var r := _onda(u, en)                                       # tronco
	var rc := _onda(u - float(rs["atraso_cabeca"]) / float(rs["ticks"]), en)   # cabeça: depois do peito
	var rm := _onda(u - float(rs["atraso_marreta"]) / float(rs["ticks"]), en)  # marreta: por último
	a["dy"] = float(a["dy"]) - float(rs["quadril"]) * r
	a["sq"] = float(a["sq"]) * (1.0 + float(rs["amasso"]) * (r - 0.5))
	a["bend"] = float(a["bend"]) + float(rs["dobra"]) * (r - 0.5)
	a["head"] = float(a["head"]) + float(rs["cabeca"]) * (rc - 0.5)
	a["ty"] = float(a["ty"]) - float(rs["marreta_y"]) * (rm - 0.5)
	a["ta"] = float(a["ta"]) + float(rs["marreta_a"]) * (rm - 0.5)
	var pe: Dictionary = cm["peso"]
	var w := sin(TAU * tk / float(pe["ticks"]))
	a["dx"] = float(a["dx"]) + float(pe["dx"]) * w
	a["lean"] = float(a["lean"]) + float(pe["lean"]) * w
	a["head"] = float(a["head"]) - float(pe["lean"]) * w * float(pe["cabeca_segura"])   # a cabeça fica quase nivelada
	a["dy"] = float(a["dy"]) + float(pe["afunda"]) * (1.0 - absf(w))                 # no meio do caminho afunda um pouco

## Partes soltas (todas as ações): o capacete escorrega e volta, as orelhas atrasam e balançam quando a cabeça acelera
## (como um pêndulo duro), a orelha às vezes treme sozinha, e o olho pisca. Contas no sistema da cabeça.
func _secundarias(f: ArenaLutador, cm: Dictionary) -> void:
	var o := _monta()
	var hc: Vector2 = o["cabeca"][0]
	var hang: float = o["cabeca"][1]
	var face := int(f.face)
	if face != _face_ant:                       # virou: o mesmo movimento, visto do outro lado
		_cab_vel.x = -_cab_vel.x
		_cab_ant = Vector2.INF
	var vel := _cab_vel
	if _cab_ant.is_finite():
		vel = (hc - _cab_ant) + Vector2(f.vx * float(face), f.vy) * DT        # px por tick
	var acc := (vel - _cab_vel).limit_length(12.0)
	_cab_vel = vel
	_cab_ant = hc
	_face_ant = face
	var hv := wrapf(hang - _hang_ant, -PI, PI)
	var hacc := rad_to_deg(hv - _hang_vel)
	_hang_vel = hv
	_hang_ant = hang
	var acc_h := acc.rotated(-hang)
	# capacete
	var hm: Dictionary = cm["capacete"]
	_hel_v -= acc_h * 60.0 * float(hm["inercia"])
	var w := TAU * float(hm["mola"][0])
	var z := float(hm["mola"][1])
	for i in SUB:
		_hel_v += (-2.0 * z * w * _hel_v - w * w * _hel) * DT / SUB
		_hel += _hel_v * DT / SUB
	_hel = _hel.limit_length(float(hm["max"]))
	# orelhas
	var om: Dictionary = cm["orelha"]
	var ow := TAU * float(om["mola"][0])
	var oz := float(om["mola"][1])
	var tr: Dictionary = om["tremida"]
	if f.tick >= _prox_tremida or _prox_tremida - f.tick > 1000:
		_prox_tremida = f.tick + _rng.randi_range(int(tr["cada"][0]), int(tr["cada"][1]))
		var qual := _rng.randi() % 3                       # 0 trás, 1 frente, 2 as duas
		for i in 2:
			if qual == 2 or qual == i:
				_orl_v[i] = float(_orl_v[i]) - float(tr["graus"]) * ow * (0.7 if qual == 2 else 1.0)
	var orls: Array = _pc["orelhas"]
	for i in 2:
		var th := hang + deg_to_rad(float(_pc["giro_chapeu"][0]) + float(orls[i][2]) + float(_orl[i]))
		var tg := Vector2(cos(th), sin(th))
		_orl_v[i] = float(_orl_v[i]) - acc.dot(tg) * 60.0 * float(om["inercia"]) - hacc * 60.0 * float(om["giro"])
		for k in SUB:
			_orl_v[i] = float(_orl_v[i]) + (-2.0 * oz * ow * float(_orl_v[i]) - ow * ow * float(_orl[i])) * DT / SUB
			_orl[i] = float(_orl[i]) + float(_orl_v[i]) * DT / SUB
		_orl[i] = clampf(float(_orl[i]), -float(om["max"]), float(om["max"]))
	# piscada (só com a cara de sempre: as caras de golpe não piscam)
	var pc: Dictionary = cm["piscada"]
	var seq: Array = pc["seq"]
	if f.tick >= _prox_pisca or _prox_pisca - f.tick > 1000:
		_pisca_t = f.tick
		var dupla := _rng.randf() < float(pc["dupla"])
		_prox_pisca = f.tick + (seq.size() + 3 if dupla else _rng.randi_range(int(pc["cada"][0]), int(pc["cada"][1])))
	var k := f.tick - _pisca_t
	if k >= 0 and k < seq.size() and String(flags["face"]) == "normal":
		flags["face"] = String(seq[k])

## Conferência: a posição de cada parte neste tick (px de jogo, já virada para o lado certo) numa linha JSON.
func _grava(f: ArenaLutador) -> void:
	if folha == "" or f.num != 0:                    # a folha da conferência é só do P1
		return
	if _arq == null:
		_arq = FileAccess.open(folha, FileAccess.WRITE)
	var o := _monta()
	var face := float(f.face)
	var base := global_position
	var xf := get_global_transform_with_canvas()
	var tela := {}
	var W := func(q: Vector2) -> Array:
		var g := _gira(q)
		return [snappedf(base.x + g.x * face, 0.01), snappedf(base.y + g.y, 0.01), xf * g]
	var hc: Vector2 = o["cabeca"][0]
	var hang: float = o["cabeca"][1]
	var pts := {"quadril": W.call(o["hip"]), "peito": W.call(o["peito"]), "cabeca": W.call(hc),
		"focinho": W.call(hc + Vector2(30, -6).rotated(hang)), "capacete": W.call(o["capacete"][0] + Vector2(0, -30).rotated(o["capacete"][1])),
		"orelha_b": W.call(o["orelha_b"][0] + Vector2(0, -8).rotated(o["orelha_b"][1])),
		"orelha_f": W.call(o["orelha_f"][0] + Vector2(0, -8).rotated(o["orelha_f"][1])),
		"cotovelo_f": W.call(o["braco_f"][1]), "mao_f": W.call(o["braco_f"][2]), "mao_b": W.call(o["braco_b"][2]),
		"joelho_f": W.call(o["perna_f"][1]), "pe_f": W.call(o["perna_f"][2]), "pe_b": W.call(o["perna_b"][2]),
		"marreta": W.call(Vector2(float(p["tx"]), float(p["ty"])) + Vector2(37.0 * float(p["tsx"]), 0).rotated(deg_to_rad(float(p["ta"]))))}
	for k in pts:                                   # na tela (px da janela de 1920×1080), para recortar o vídeo
		var q: Vector2 = pts[k].pop_back()
		tela[k] = [snappedf(q.x, 0.1), snappedf(q.y, 0.1)]
	_arq.store_line(JSON.stringify({"t": f.tick, "cara": flags["face"], "chao": f.no_chao, "pose": _pose_nome,
		"vx": snappedf(f.vx, 0.1), "face": f.face, "pts": pts, "tela": tela}))
	_arq.flush()

## Corrida: os pés andam pela distância corrida (sem escorregar no apoio); entre um apoio e outro os dois pés ficam
## no ar e o corpo sobe (passada de quem corre, não de quem anda depressa).
func _corre(a: Dictionary, f: ArenaLutador, cr: Dictionary) -> void:
	var ciclo := float(cr["ciclo_px"])
	var ap := float(cr["apoio"])
	fase_corre = fposmod(fase_corre + f.vx * float(f.face) * DT / ciclo, 1.0)
	var L := ap * ciclo / 2.0
	var cen: Array = cr["centro_pes"]
	for i in 2:
		var u := fposmod(fase_corre + 0.5 * i, 1.0)
		var x: float
		var y := 0.0
		var ang := 0.0
		if u < ap:
			var k := u / ap
			x = L - 2.0 * L * k
			ang = -18.0 * pow(k, 3.0)
		else:
			var k := (u - ap) / (1.0 - ap)
			x = -L + 2.0 * L * (k * k * (3.0 - 2.0 * k))
			y = -float(cr["levanta"]) * sin(PI * k)
			ang = 35.0 * sin(PI * k)
		var lado := "b_" if i == 0 else "f_"
		a[lado + "x"] = float(cen[i]) + x
		a[lado + "y"] = y
		a[lado + "a"] = ang
	# chaves do passo (0 = o pé toca o chão; o apoio vai até 'apoio' × 2 do passo): o corpo recebe o peso, empurra e voa.
	# A cabeça e a marreta seguem as mesmas chaves alguns ticks depois (atraso); o resto vem pelas molas.
	var ks: Array = cr["chaves"]
	var s := fposmod(fase_corre * 2.0, 1.0)
	var t_passo := clampf(ciclo / 2.0 / maxf(absf(f.vx) * DT, 1.0), 4.0, 30.0)     # ticks por passo nesta velocidade
	var k0 := _chave(ks, s)
	var kc := _chave(ks, s - float(cr["atraso_cabeca"]) / t_passo)
	var km := _chave(ks, s - float(cr["atraso_marreta"]) / t_passo)
	a["dy"] = float(a["dy"]) + k0["dy"]
	a["sq"] = float(a["sq"]) * k0["sq"]
	a["bend"] = float(a["bend"]) + k0["bend"]
	a["lean"] = float(cr["lean"]) + k0["lean"]
	a["head"] = float(a["head"]) + kc["head"] - (k0["bend"] - kc["bend"])     # a cabeça não acompanha o peito na hora
	a["ty"] = float(a["ty"]) + km["marreta_y"]
	a["ta"] = float(a["ta"]) + km["marreta_a"]
	# arranque: aceleração para a frente inclina e abaixa o corpo (some sozinho quando a velocidade chega)
	var arr: Dictionary = cr["arranque"]
	var ar := clampf(_acc_s / float(arr["acc_ref"]), 0.0, 1.0)
	a["lean"] = float(a["lean"]) + float(arr["lean"]) * ar
	a["dy"] = float(a["dy"]) + float(arr["dy"]) * ar
	a["bend"] = float(a["bend"]) + float(arr["bend"]) * ar
	# o braço solto balança em ARCO em volta do ombro, contra a perna da frente (cotovelo pela conta do braço)
	var bs: Dictionary = cr["braco_solto"]
	var rig: Dictionary = _pc["rig"]
	var sh := Vector2(float(a["dx"]), -float(rig["hip_h"]) + float(a["dy"])) \
		+ _dobra(Vector2(float(rig["sh_f"][0]), float(rig["sh_f"][1])), float(a["bend"])).rotated(deg_to_rad(float(a["lean"])))
	var kb := (1.0 + cos(TAU * (fase_corre + 0.5 - ap / 2.0) - float(bs["atraso"]))) / 2.0
	var th := deg_to_rad(lerpf(float(bs["atras"]), float(bs["frente"]), kb))
	var hm := sh + Vector2(cos(th), sin(th)) * float(bs["raio"])
	a["hx"] = hm.x
	a["hy"] = hm.y

## Pose no ar pela velocidade vertical (chaves_ar: [vy, pose], do mais para cima ao mais para baixo): sobe esticada,
## encolhe no alto, abre as pernas caindo. Pulo curto passa pelas mesmas chaves mais depressa.
## Uma pose de golpe tick a tick (capivara_golpes_rig.json, gerado de coreografia.py) no formato de _alvo_pose.
func _pose_tick(k: Dictionary) -> Dictionary:
	var t: Array = k["tool"]
	var fe: Array = k["feet"]
	var hf: Array = k.get("hand_free", [20, -30])
	return {"lean": float(k["lean"]), "dx": float(k["dx"]), "dy": float(k["dy"]), "sq": float(k["sq"]),
		"head": float(k["head"]), "bend": float(k["bend"]), "tx": float(t[0]), "ty": float(t[1]), "ta": float(t[2]),
		"b_x": float(fe[0][0]), "b_y": float(fe[0][1]), "b_a": float(fe[0][2]),
		"f_x": float(fe[1][0]), "f_y": float(fe[1][1]), "f_a": float(fe[1][2]),
		"hx": float(hf[0]), "hy": float(hf[1]), "ear": float(k["ear"]),
		"om_x": float(k["om"][0]), "om_y": float(k["om"][1]), "pe_x": float(k["pe"][0]), "pe_y": float(k["pe"][1]),
		"hdy": float(k["hdy"]), "tsx": float(k["tsx"]),
		"_face": String(k["face"]), "_swap": bool(k.get("swap", false)), "_tool_back": bool(k.get("tool_back", false)),
		"_free": String(k.get("free", "")), "_gira": 0, "_gira_longe": int(k.get("gira_longe", 0)),
		"_air": float(k.get("air", 0.0))}

## Esquiva "salto na marreta" (2026-12-17): a pose do tick vem de capivara_esquiva_rig.json (esquiva_arena.py).
## O tipo é escolhido no 1º tick: no chão frente / tras / lugar pela direção; no ar ar_frente / ar_tras (o giro vai
## para o lado em que ela anda; sem direção para os lados, para a frente).
func _esquiva_tick(f: ArenaLutador) -> Dictionary:
	if _esq_tick != f.tick - 1:
		_esq_ini = f.tick
		var lado := f.esq_dir * float(f.face)
		if f.no_chao:
			_esq_tipo = "lugar" if absf(f.esq_dir) < 0.01 else ("tras" if lado < 0.0 else "frente")
		else:
			_esq_tipo = "ar_tras" if lado < -0.01 else "ar_frente"
	_esq_tick = f.tick
	var ks: Array = _ek[_esq_tipo]
	var i := clampi(f.esq_dur - 1 - f.esq_t, 0, ks.size() - 1)
	# ação 7, finta: o 1º desenho sai da pose do golpe cancelado (a marreta desce pela frente: a pancada que não veio)
	var fd: Dictionary = f.finta_de
	if i == 0 and not fd.is_empty() and f.tick - int(fd["tick"]) <= 1 and _fk.has(String(fd["golpe"])):
		var ft: Array = (_fk[String(fd["golpe"])] as Dictionary).get(_esq_tipo, [])
		if not ft.is_empty():
			var j := clampi(int(float(fd["t"]) / ArenaGolpes.ritmo_de("capivara", String(fd["golpe"]))), 0, ft.size() - 1)
			_pose_nome = "finta_%s_%d" % [_esq_tipo, j]
			return ft[j]
	_pose_nome = "esq_%s_%d" % [_esq_tipo, i]
	return ks[i]

## Efeito solto por um tick da esquiva: ["poeira", x, y, quantas, para onde] ou ["riscos", x, y, para onde], em px do
## bicho (x para a frente; para onde: 1 frente, −1 trás, 0 os dois lados).
func _solta_fx(f: ArenaLutador, e: Array) -> void:
	if f.arena_ref == null or not ("fx" in f.arena_ref) or f.arena_ref.fx == null:
		return
	var fx: ArenaEfeitos = f.arena_ref.fx
	if String(e[0]) == "poeira":
		fx.poeira(fx.to_local(to_global(Vector2(float(e[1]), float(e[2])))), int(e[3]), float(e[4]) * float(f.face))
	elif String(e[0]) == "riscos":                  # atrás do corpo (desenhados no _fundo), parados no mundo
		_riscos.push_front([to_global(Vector2(float(e[1]), float(e[2]))), float(e[3]) * float(f.face), 0])

## Ecos da esquiva: enquanto protegido, a cada 'cada' ticks fica um retrato do corpo na cor do jogador, que some em
## 'vida' ticks; o corpo fica um pouco transparente só enquanto está protegido (quando volta inteiro, já pode apanhar).
func _ecos_tick(f: ArenaLutador, es: Dictionary, mat: ShaderMaterial) -> void:
	var ec: Dictionary = es["eco"]
	var prot := int(round(float(Data.ctrl["esquiva"]["protecao"]) * 60.0))
	var protegido := f.esq_t > 0 and f.esq_t > f.esq_dur - prot
	for s in _eco_snap:
		s["idade"] = int(s["idade"]) + 1
	_eco_snap = _eco_snap.filter(func(s: Dictionary) -> bool: return int(s["idade"]) < int(ec["vida"]))
	if protegido and (f.tick - _esq_ini) % int(ec["cada"]) == 0:
		_eco_snap.push_front({"o": _monta(), "fl": flags.duplicate(), "tr": _tronco_nome(), "idade": 0,
			"xf": global_transform * _corpo_xf()})
		while _eco_snap.size() > _ecos.size():
			_eco_snap.pop_back()
	mat.set_shader_parameter("opac", float(es["protegido_opacidade"]) if protegido else 1.0)
	var cor: Color = Data.COLORS[cor_idx % Data.COLORS.size()]
	var inv := global_transform.affine_inverse()
	for i in _ecos.size():
		var j := _ecos.size() - 1 - i
		var cg: Node2D = _ecos[i][0]
		cg.visible = j < _eco_snap.size()
		if not cg.visible:
			continue
		var s: Dictionary = _eco_snap[j]
		cg.transform = inv * (s["xf"] as Transform2D)
		var me := cg.material as ShaderMaterial
		me.set_shader_parameter("eco", Color(cor, 1.0))
		me.set_shader_parameter("opac", float(ec["opacidade"]) * (1.0 - float(s["idade"]) / float(ec["vida"])))
		me.set_shader_parameter("raio", mat.get_shader_parameter("raio"))
		me.set_shader_parameter("sombra_op", 0.0)
		ArenaDados.redesenha(_ecos[i][1] as Node2D)

func _no_ar(vy: float, sl: Dictionary) -> Dictionary:
	var ks: Array = sl["chaves_ar"]
	if vy <= float(ks[0][0]):
		return _alvo_pose(String(ks[0][1]))
	for i in ks.size() - 1:
		var v0 := float(ks[i][0])
		var v1 := float(ks[i + 1][0])
		if vy < v1:
			var k := (vy - v0) / (v1 - v0)
			var o := _mistura(_alvo_pose(String(ks[i][1])), _alvo_pose(String(ks[i + 1][1])), k * k * (3.0 - 2.0 * k))
			_pose_nome = String(ks[i][1] if k < 0.5 else ks[i + 1][1])
			return o
	return _alvo_pose(String(ks[-1][1]))

## Chaves em volta de um ciclo (s de 0 a 1, a primeira em s = 0): curva suave que passa por todas (Catmull-Rom).
static func _chave(ks: Array, s: float) -> Dictionary:
	s = fposmod(s, 1.0)
	var n := ks.size()
	var i := n - 1
	for j in n:
		if float(ks[j]["s"]) <= s:
			i = j
	var i1 := (i + 1) % n
	var s0 := float(ks[i]["s"])
	var s1 := float(ks[i1]["s"]) + (1.0 if i1 == 0 else 0.0)
	var t := (s - s0) / maxf(s1 - s0, 0.0001)
	var o := {}
	for k in ["dy", "sq", "bend", "lean", "head", "marreta_y", "marreta_a"]:
		var pad := 1.0 if k == "sq" else 0.0
		var p0 := float(ks[(i - 1 + n) % n].get(k, pad))
		var p1 := float(ks[i].get(k, pad))
		var p2 := float(ks[i1].get(k, pad))
		var p3 := float(ks[(i + 2) % n].get(k, pad))
		o[k] = 0.5 * (2.0 * p1 + (-p0 + p2) * t + (2.0 * p0 - 5.0 * p1 + 4.0 * p2 - p3) * t * t
			+ (-p0 + 3.0 * p1 - 3.0 * p2 + p3) * t * t * t)
	return o

## Quanto da fase atual do golpe já passou (0..1), pela linha do tempo do golpe (lutador.gd: _gl).
func _progresso(f: ArenaLutador) -> float:
	var gl: Array = f._gl
	var i := f.gt - 1
	if f.golpe == "" or i < 0 or i >= gl.size():
		return 1.0
	var fs := String(gl[i]["f"])
	var a := i
	while a > 0 and String(gl[a - 1]["f"]) == fs:
		a -= 1
	var b := i
	while b < gl.size() - 1 and String(gl[b + 1]["f"]) == fs:
		b += 1
	return float(i - a + 1) / float(b - a + 1)

func _ponta() -> Vector2:
	var t := Vector2(float(p["tx"]), float(p["ty"])) + Vector2(37.0 * float(p["tsx"]), 0).rotated(deg_to_rad(float(p["ta"])))
	return _gira(t)

func _gira(q: Vector2) -> Vector2:
	if spin == 0.0:
		return q
	var cc := _centro_giro()
	return cc + (q - cc).rotated(deg_to_rad(spin))

func _centro_giro() -> Vector2:
	if _spin_c_on:
		return _spin_c
	var gc: Array = cfg()["salto"]["giro_centro"]
	return Vector2(float(gc[0]), float(gc[1]))

# ---------------------------------------------------------------- desenho (a mesma montagem de capivara.py: draw)
## Dobra do tronco na cintura (capivara.py: curva_fn): o peito gira sobre curva_piv; perto do quadril não muda.
static func _dobra(q: Vector2, ang: float) -> Vector2:
	if ang == 0.0:
		return q
	var pv: Array = _pc["curva_piv"]
	var piv := Vector2(float(pv[0]), float(pv[1]))
	var w := clampf((-q.y - 7.0) / 18.0, 0.0, 1.0)
	w = w * w * (3.0 - 2.0 * w)
	if w <= 0.0:
		return q
	return piv + (q - piv).rotated(deg_to_rad(ang * w))

static func _ik(raiz: Vector2, alvo: Vector2, a: float, b: float, cotovelo: bool) -> Array:
	var d := clampf(raiz.distance_to(alvo), absf(a - b) + 0.01, a + b - 0.01)
	var th := (alvo - raiz).angle()
	var al := acos(clampf((a * a + d * d - b * b) / (2.0 * a * d), -1.0, 1.0))
	var c1 := raiz + Vector2(cos(th + al), sin(th + al)) * a
	var c2 := raiz + Vector2(cos(th - al), sin(th - al)) * a
	var fim := raiz + Vector2(cos(th), sin(th)) * d
	var s1 := (c1.y - c1.x * 0.3) if cotovelo else c1.x
	var s2 := (c2.y - c2.x * 0.3) if cotovelo else c2.x
	return [c1 if s1 >= s2 else c2, fim]

func _monta() -> Dictionary:
	var rig: Dictionary = _pc["rig"]
	var sq := float(p["sq"])
	var sx := 1.0 / sqrt(sq)
	var sy := sqrt(sq)
	var lean := deg_to_rad(float(p["lean"]))
	var bend := float(p["bend"])
	var hip := Vector2(float(p["dx"]), -float(rig["hip_h"]) + float(p["dy"]))
	# pé no chão manda: se a perna não alcança o pé apoiado, o quadril desce (o pé nunca sai do chão sozinho)
	var alcance := float(rig["leg"][0]) + float(rig["leg"][1]) - 0.05
	var desce := 0.0
	for lado in ["b", "f"]:
		if float(p[lado + "_y"]) < -0.01:
			continue
		var anc0 := Vector2(float(p[lado + "_x"]), float(p[lado + "_y"])) + Vector2(0, -3.5).rotated(deg_to_rad(float(p[lado + "_a"])))
		var q0: Array = rig["hp_" + lado]
		var b0 := _dobra(Vector2(float(q0[0]), float(q0[1])), bend)
		var hp0 := hip + Vector2(b0.x * sx, b0.y * sy).rotated(lean)
		var dxp := absf(hp0.x - anc0.x)
		if dxp < alcance:
			desce = maxf(desce, (anc0.y - sqrt(alcance * alcance - dxp * dxp)) - hp0.y)
	hip.y += desce
	var T := func(q: Array) -> Vector2:
		var b := _dobra(Vector2(float(q[0]), float(q[1])), bend)
		return hip + Vector2(b.x * sx, b.y * sy).rotated(lean)
	var G := Vector2(float(p["tx"]), float(p["ty"]))
	var A := deg_to_rad(float(p["ta"]))
	var grips: Array = []
	var tsx := float(p["tsx"])
	for gq in _pc["pegadas"]:                         # marreta apontando para a câmera: encurta ao longo do cabo
		grips.append(G + Vector2(float(gq[0]) * tsx, float(gq[1])).rotated(A))
	var arm: Array = rig["arm"]
	var leg: Array = rig["leg"]
	var o := {"hip": hip, "lean": lean, "sx": sx, "sy": sy, "G": G, "A": A, "tsx": tsx, "peito": T.call([8, -24])}
	for lado in ["b", "f"]:
		var hp: Vector2 = T.call(rig["hp_" + lado])
		var fa := deg_to_rad(float(p[lado + "_a"]))
		var anc := Vector2(float(p[lado + "_x"]), float(p[lado + "_y"])) + Vector2(0, -3.5).rotated(fa)
		var r := _ik(hp, anc, float(leg[0]), float(leg[1]), false)
		o["perna_" + lado] = [hp, r[0], r[1], fa]
	var lados := [["b", 0], ["f", 1]] if flags["swap"] else [["b", 1], ["f", 0]]
	for par in lados:
		var lado: String = par[0]
		var k_om := 1.0 if lado == "f" else 0.6
		var sq0: Array = rig["sh_" + lado]                # ombro avança/recolhe/sobe (o de trás vai 60%)
		var sh: Vector2 = T.call([float(sq0[0]) + float(p["om_x"]) * k_om, float(sq0[1]) + float(p["om_y"]) * k_om])
		var alvo: Vector2 = grips[par[1]]
		if flags["free"] == lado:
			alvo = Vector2(float(p["hx"]), float(p["hy"]))
		var r := _ik(sh, alvo, float(arm[0]), float(arm[1]), true)
		o["braco_" + lado] = [sh, r[0], r[1]]
	var nq: Array = rig["neck"]                            # pescoço estica/encolhe
	var neck: Vector2 = T.call([float(nq[0]) + float(p["pe_x"]), float(nq[1]) + float(p["pe_y"])])
	var hang := lean + deg_to_rad(bend + float(p["head"]))
	var hc := neck + Vector2(float(rig["head_c"][0]), float(rig["head_c"][1])).rotated(hang)
	if _sub != INF:                                        # Tchibum nadando: a cabeça boia na água (kit_anim.corpo_kit)
		hc = Vector2(0.0, _sub)
		hang = deg_to_rad(_subr)
	o["cabeca"] = [hc, hang]
	o["sub"] = _sub
	o["gig"] = _gig
	# capacete (gira e escorrega sobre o alto da cabeça) e orelhas (saem dos furos do capacete)
	var gc: Array = _pc["giro_chapeu"]
	var piv := Vector2(float(gc[1]), float(gc[2]))
	var hr := deg_to_rad(_hel.x * float(cfg()["camadas"]["capacete"]["giro"])) if _sub == INF else 0.0
	var hel := (_hel if _sub == INF else Vector2.ZERO) + Vector2(0.0, float(p["hdy"]))  # nadando: o capacete fica na cabeça
	var helq := func(q: Vector2) -> Vector2: return hc + (piv + (q - piv).rotated(hr) + hel).rotated(hang)
	o["capacete"] = [helq.call(Vector2.ZERO), hang + hr]
	var orls: Array = _pc["orelhas"]
	for i in 2:
		var e0 := piv + (Vector2(float(orls[i][0]), float(orls[i][1])) - piv).rotated(deg_to_rad(float(gc[0])))
		o["orelha_" + ("b" if bool(orls[i][3]) else "f")] = [helq.call(e0),
			hang + hr + deg_to_rad(float(gc[0]) + float(orls[i][2]) + float(_orl[i])
				+ float(p["ear"]) * (0.55 if bool(orls[i][3]) else 0.7))]
	var tw := PackedVector2Array()
	for q in _pc["tronco"]:
		tw.append(T.call(q))
	o["tronco_pts"] = tw
	return o

func _tex(nome: String) -> Texture2D:
	return Data.tex("arena/bichos/capivara_partes/%s_%d" % [nome, cor_idx])

func _peca(nome: String, pos: Vector2, ang: float, esc := Vector2.ONE) -> void:
	var e := float(_pc["escala"])
	var org: Array = _pc["origem"][nome]
	_rec.append([0, _tex(nome), Transform2D(ang, esc / e, 0.0, pos), Vector2(float(org[0]), float(org[1])) * e])

## Peça cortada na linha da água (y_agua, no corpo): só as linhas da imagem acima dela (a cabeça quase não gira).
func _peca_corte(nome: String, pos: Vector2, ang: float, y_agua: float) -> void:
	var e := float(_pc["escala"])
	var org: Array = _pc["origem"][nome]
	var tex := _tex(nome)
	var h := clampf((y_agua - pos.y - float(org[1])) * e, 0.0, float(tex.get_height()))
	if h <= 0.0:
		return
	_rec.append([1, tex, Transform2D(ang, Vector2.ONE / e, 0.0, pos), Rect2(Vector2(float(org[0]), float(org[1])) * e,
		Vector2(tex.get_width(), h)), Rect2(0.0, 0.0, tex.get_width(), h)])

## Membro em curva (capivara.py: tube_pts), em pedaços convexos: volume de papel = sombra inteira e, por cima, o tom
## claro um pouco mais fino, puxado para a luz.
const DISCO := 16   # lados dos discos das juntas dos membros

func _tubo(p0: Vector2, p1: Vector2, p2: Vector2, w0: float, w1: float, cor: Color, sombra: Color) -> void:
	var cc := 2.0 * p1 - (p0 + p2) / 2.0
	var pts: Array = []
	var n := 10
	for i in n + 1:
		var t := float(i) / n
		pts.append([(1 - t) * (1 - t) * p0 + 2 * (1 - t) * t * cc + t * t * p2, lerpf(w0, w1, t) / 2.0])
	# cada camada num comando só (triângulos dos pedaços + discos nas juntas): antes eram 21 comandos por camada,
	# 168 por capivara só nos membros — o que mais pesava no desenho (2026-12-18). A forma é a mesma.
	for camada in 2:
		var col := sombra if camada == 0 else cor
		var enc := 1.0 if camada == 0 else 0.78
		var des := Vector2.ZERO if camada == 0 else Vector2(1.1, -1.0) * 0.55
		var vs := PackedVector2Array()
		var ix := PackedInt32Array()
		for i in n:
			var a: Vector2 = pts[i][0] + des
			var b: Vector2 = pts[i + 1][0] + des
			var wa: float = pts[i][1] * enc
			var wb: float = pts[i + 1][1] * enc
			var nrm := (b - a).orthogonal().normalized()
			var k := vs.size()
			vs.append_array([a + nrm * wa, b + nrm * wb, b - nrm * wb, a - nrm * wa])
			ix.append_array([k, k + 1, k + 2, k, k + 2, k + 3])
		for i in n + 1:
			var c: Vector2 = pts[i][0] + des
			var r: float = pts[i][1] * enc
			var k := vs.size()
			vs.append(c)
			for j in DISCO:
				vs.append(c + Vector2(r, 0.0).rotated(TAU * j / DISCO))
			for j in DISCO:
				ix.append_array([k, k + 1 + j, k + 1 + (j + 1) % DISCO])
		var cs := PackedColorArray()
		cs.resize(vs.size())
		cs.fill(col)
		_rec.append([2, ix, vs, cs])
	_rec.append([4, pts])            # o contorno do membro (camada de fora) para a borda e a sombra

func _sombra_no_tronco(pts: PackedVector2Array, des: Vector2, op: float, tronco: PackedVector2Array) -> void:
	var moved := PackedVector2Array()
	for q in pts:
		moved.append(q + des)
	var cor: Color = Color(String(_pc["pelo"]["recorte"]))
	cor.a = op
	for poly in Geometry2D.intersect_polygons(moved, tronco):
		if Geometry2D.triangulate_polygon(poly).size() > 0:
			_rec.append([3, poly, cor])

## Pede o desenho das 3 camadas, na ordem em que elas desenham (a 1ª monta as peças do quadro).
func _redesenha_corpo() -> void:
	ArenaDados.redesenha(_sombra_n)
	ArenaDados.redesenha(_borda_n)
	ArenaDados.redesenha(_corpo)

## Monta as peças deste quadro uma vez (_rec) e acerta a posição das 3 camadas; quem desenhar primeiro monta.
func _garante_rec() -> bool:
	if _pc.is_empty() or p.is_empty():
		return false
	var q := Engine.get_process_frames()
	if _rec_quadro == q:
		return true
	_rec_quadro = q
	var x := _corpo_xf()
	for n in [_sombra_n, _borda_n, _corpo]:
		n.position = x.origin
		n.rotation = x.get_rotation()
		n.scale = _esc
	var mat := _grupo.material as ShaderMaterial
	var cu := 2.0
	if _corte != INF:
		var tela := get_viewport().get_final_transform() * get_global_transform_with_canvas()
		cu = (tela * Vector2(0.0, _corte)).y / float(get_window().size.y)
	mat.set_shader_parameter("corte", cu)
	var ad: Dictionary = cfg().get("adesivo", {})
	var op := float(mat.get_shader_parameter("opac"))
	_mat_borda.set_shader_parameter("cor_sil", Color(1.0, 0.98, 0.94, 1.0))
	_mat_sombra.set_shader_parameter("cor_sil", Color(0.1647, 0.102, 0.1804, float(ad.get("sombra_opacidade", 0.25)) * 0.45))
	for m in [_mat_borda, _mat_sombra]:
		m.set_shader_parameter("corte", cu)
		m.set_shader_parameter("opac", op)
	_rec = []
	_pinta(_monta(), flags, _tronco_nome())
	return true

## Desenha as peças gravadas em n. sil: só o contorno (r = quanto a silhueta engorda, em px do corpo; desl = deslocamento).
func _replay(n: CanvasItem, rec: Array, sil: bool, r := 0.0, desl := Vector2.ZERO) -> void:
	var offs: Array = [desl]
	if sil and r > 0.0:
		offs = []
		for k in 8:
			offs.append(desl + Vector2(r, 0.0).rotated(TAU * k / 8.0))
	var ci := n.get_canvas_item()
	for cmd in rec:
		match int(cmd[0]):
			0:
				for o in offs:                      # o mesmo desenho em seguida: a Godot junta num só
					n.draw_set_transform_matrix((cmd[2] as Transform2D).translated(o))
					n.draw_texture(cmd[1], cmd[3])
			1:
				for o in offs:
					n.draw_set_transform_matrix((cmd[2] as Transform2D).translated(o))
					n.draw_texture_rect_region(cmd[1], cmd[3], cmd[4])
			2:
				if not sil:
					n.draw_set_transform_matrix(Transform2D.IDENTITY)
					RenderingServer.canvas_item_add_triangle_array(ci, cmd[1], cmd[2], cmd[3])
			3:
				if not sil:
					n.draw_set_transform_matrix(Transform2D.IDENTITY)
					n.draw_colored_polygon(cmd[1], cmd[2])
			4:
				if sil:                             # membro: engorda a curva de verdade (1 desenho, não 8)
					n.draw_set_transform_matrix(Transform2D.IDENTITY)
					_tubo_sil(ci, cmd[1], r, desl)
	n.draw_set_transform_matrix(Transform2D.IDENTITY)

func _tubo_sil(ci: RID, pts: Array, r: float, desl: Vector2) -> void:
	var vs := PackedVector2Array()
	var ix := PackedInt32Array()
	var n := pts.size() - 1
	for i in n:
		var a: Vector2 = pts[i][0] + desl
		var b: Vector2 = pts[i + 1][0] + desl
		var wa: float = pts[i][1] + r
		var wb: float = pts[i + 1][1] + r
		var nrm := (b - a).orthogonal().normalized()
		var k := vs.size()
		vs.append_array([a + nrm * wa, b + nrm * wb, b - nrm * wb, a - nrm * wa])
		ix.append_array([k, k + 1, k + 2, k, k + 2, k + 3])
	for i in n + 1:
		var c0: Vector2 = pts[i][0] + desl
		var rr: float = pts[i][1] + r
		var k := vs.size()
		vs.append(c0)
		for j in DISCO:
			vs.append(c0 + Vector2(rr, 0.0).rotated(TAU * j / DISCO))
		for j in DISCO:
			ix.append_array([k, k + 1 + j, k + 1 + (j + 1) % DISCO])
	var cs := PackedColorArray()
	cs.resize(vs.size())
	cs.fill(Color.WHITE)
	RenderingServer.canvas_item_add_triangle_array(ci, ix, vs, cs)

## Raio da borda e deslocamento da sombra, de px de tela (data: adesivo) para px do corpo.
func _px_corpo(v: float) -> float:
	var k := absf(_corpo.get_global_transform_with_canvas().get_scale().x) * get_viewport().get_final_transform().get_scale().x
	return v / maxf(k, 0.001)

func _desenha_sombra() -> void:
	if not adesivo or not _garante_rec():
		return
	var ad: Dictionary = cfg().get("adesivo", {})
	var so: Array = ad.get("sombra", [0.5, 1.6])
	var r := float(ad.get("raio", 2.0))
	# sombra em volta e para baixo (antes: a borda deslocada, numa camada só); a cópia de tela saiu
	var d := _corpo.get_global_transform().affine_inverse().basis_xform(Vector2(float(so[0]) * float(_face_vis), float(so[1])))
	_replay(_sombra_n, _rec, true, r, d)

func _desenha_borda() -> void:
	if not adesivo or not _garante_rec():
		return
	_replay(_borda_n, _rec, true, float(cfg().get("adesivo", {}).get("raio", 2.0)))

func _desenha() -> void:
	if not _garante_rec():
		return
	_replay(_corpo, _rec, false)

## Giro do corpo (cambalhota) em volta do centro de giro.
func _corpo_xf() -> Transform2D:
	var cc := _centro_giro()
	var r := deg_to_rad(spin)
	return Transform2D(r, cc - cc.rotated(r))

func _desenha_eco(i: int) -> void:
	var j := _ecos.size() - 1 - i                  # o eco desenhado mais embaixo é o mais velho
	if j >= _eco_snap.size() or _pc.is_empty():
		return
	var s: Dictionary = _eco_snap[j]
	var guarda := _rec
	_rec = []
	_pinta(s["o"], s["fl"], s["tr"])
	var er := _rec
	_rec = guarda
	_replay(_ecos[i][1], er, false)

## Desenha as peças montadas (o) em _tela, com os sinais fl (cara, marreta atrás...) e o tronco tr.
func _pinta(o: Dictionary, fl: Dictionary, tr: String) -> void:
	var pelo: Dictionary = _pc["pelo"]
	var rig: Dictionary = _pc["rig"]
	var arm: Array = rig["arm"]
	var leg: Array = rig["leg"]
	var cf := Color(String(pelo["f"]))
	var cfs := Color(String(pelo["f_sombra"]))
	var cb := Color(String(pelo["b"]))
	var cbs := Color(String(pelo["b_sombra"]))
	var marreta := func() -> void:
		_peca("marreta", o["G"], o["A"], Vector2(float(o.get("tsx", 1.0)), 1.0))
		var sg := float(o.get("gig", 1.0))
		if sg > 1.01:                                  # Marretão: a cabeça incha para fora das mãos (cabo igual)
			var cab: Vector2 = o["G"] + Vector2((27.0 + 10.4 * sg) * float(o.get("tsx", 1.0)), 0.0).rotated(o["A"])
			_peca("marreta_cab", cab, o["A"], Vector2(sg * float(o.get("tsx", 1.0)), sg))
	if float(o.get("sub", INF)) != INF:                # Tchibum nadando: só a cabeça, o capacete e as orelhas
		var hs: Array = o["cabeca"]
		_peca_corte("cabeca_" + String(fl["face"]), hs[0], hs[1], -0.8)
		_peca("capacete", o["capacete"][0], o["capacete"][1])
		_peca("orelha_b", o["orelha_b"][0], o["orelha_b"][1])
		_peca("orelha_f", o["orelha_f"][0], o["orelha_f"][1])
		return
	var mao := func(lado: String) -> void:
		var br: Array = o["braco_" + lado]
		_peca("luva_" + lado, br[2], (br[2] - br[1]).angle())
	var braco := func(lado: String) -> void:
		var br: Array = o["braco_" + lado]
		_tubo(br[0], br[1], br[2], float(arm[2]), float(arm[3]), cf if lado == "f" else cb, cfs if lado == "f" else cbs)
	var perna := func(lado: String) -> void:
		var pe: Array = o["perna_" + lado]
		_tubo(pe[0], pe[1], pe[2], float(leg[2]), float(leg[3]), cf if lado == "f" else cb, cfs if lado == "f" else cbs)
		_peca("bota_" + lado, pe[2], pe[3])
	if fl["tool_back"]:
		marreta.call()
		mao.call("b")
	braco.call("b")
	perna.call("b")
	var tronco: PackedVector2Array = _suave(o["tronco_pts"])
	_peca(tr, o["hip"], o["lean"], Vector2(o["sx"], o["sy"]))
	# recorte de papel: cabeça e braço da frente jogam sombra no tronco
	var hc: Array = o["cabeca"]
	var hp := PackedVector2Array()
	for q in _pc["cabeca"]:
		hp.append(hc[0] + Vector2(float(q[0]), float(q[1])).rotated(hc[1]))
	_sombra_no_tronco(hp, Vector2(-1.0, 2.6), 0.3, tronco)
	perna.call("f")
	_peca("cabeca_" + String(fl["face"]), hc[0], hc[1])
	_peca("capacete", o["capacete"][0], o["capacete"][1])
	_peca("orelha_b", o["orelha_b"][0], o["orelha_b"][1])
	_peca("orelha_f", o["orelha_f"][0], o["orelha_f"][1])
	if not fl["tool_back"]:
		marreta.call()
		mao.call("b")
	braco.call("f")
	mao.call("f")

## O desenho do tronco dobrado mais perto da dobra atual (as peças vêm em passos de 4°).
func _tronco_nome() -> String:
	var cs: Array = _pc.get("curvas", [])
	if cs.is_empty():
		return "tronco"
	var melhor := 0
	for i in cs.size():
		if absf(float(cs[i]) - float(p["bend"])) < absf(float(cs[melhor]) - float(p["bend"])):
			melhor = i
	return "tronco_%d" % melhor

static func _suave(pts: PackedVector2Array) -> PackedVector2Array:
	var o := PackedVector2Array()
	var n := pts.size()
	for i in n:
		var p0 := pts[(i - 1 + n) % n]
		var p1 := pts[i]
		var p2 := pts[(i + 1) % n]
		var p3 := pts[(i + 2) % n]
		for j in 4:
			var t := j / 4.0
			o.append(0.5 * ((2.0 * p1) + (-p0 + p2) * t + (2.0 * p0 - 5.0 * p1 + 4.0 * p2 - p3) * t * t
				+ (-p0 + 3.0 * p1 - 3.0 * p2 + p3) * t * t * t))
	return o

func _desenha_rastro() -> void:
	_desenha_racha()
	_desenha_vento()
	_desenha_rastro_golpe()
	for r in _riscos:                               # riscos de velocidade da esquiva (giz creme, parados no mundo)
		var a := 1.0 - float(r[2]) / RISCO_VIDA
		var dir: float = r[1]
		for i in 3:
			var x0: float = (r[0] as Vector2).x - dir * (i % 2) * 8.0
			var y: float = (r[0] as Vector2).y + (i - 1) * 12.0
			var l := (24.0 + 12.0 * (i % 2)) * (1.0 - 0.4 * float(r[2]) / RISCO_VIDA)
			var q0 := _fundo.to_local(Vector2(x0, y))
			var q1 := _fundo.to_local(Vector2(x0 - dir * l, y))
			_fundo.draw_line(q0 + Vector2(1.0, 1.2), q1 + Vector2(1.0, 1.2), Color(INK, 0.22 * a), 3.6, true)
			_fundo.draw_line(q0, q1, Color("#fffaf0", 0.9 * a), 2.6, true)

