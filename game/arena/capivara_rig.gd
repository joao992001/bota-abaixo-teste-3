class_name ArenaCapivaraRig
extends Node2D
## TESTE (2026-12-16): a capivara EM PARTES, animada por código (como os robôs antigos: game/player/robot_visual.gd).
## As peças saem do desenho aprovado (art/src/personagens/capivara_partes.py); braços e pernas são desenhados aqui com
## a mesma conta do desenho (capivara.py: ik + tube_pts), com joelho e cotovelo. Cada número da pose vai até a pose-alvo
## por uma mola: nada pula de um desenho para outro. Só o desenho: caixas, tempos e controle são os mesmos dos quadros.
## Números e poses em data/arena_teste/capivara_rig.json. F7 na arena liga e desliga.

static var ligado := false
static var _cfg := {}
static var _pc := {}

const DT := 1.0 / 60.0
const SUB := 4                     # passos da mola por tick (mola dura fica estável)
const CHAVES := ["lean", "dx", "dy", "sq", "head", "tx", "ty", "ta", "b_x", "b_y", "b_a", "f_x", "f_y", "f_a", "hx", "hy"]
const INK := Color("#2a1a2e")

var cor_idx := 0
var p := {}                         # pose mostrada (números)
var v := {}                         # velocidade de cada número
var flags := {"face": "normal", "swap": false, "tool_back": false, "free": ""}
var spin := 0.0
var fase_corre := 0.0
var rastro: Array = []              # pontas da marreta nos últimos ticks do golpe
var _no_chao := true
var _vy := 0.0
var _salto := 99
var _grupo: CanvasGroup
var _corpo: Node2D
var _fundo: Node2D
var _geo := {}

static func cfg() -> Dictionary:
	if _cfg.is_empty():
		_cfg = ArenaDados.ler("data/arena_teste/capivara_rig.json")
		_pc = ArenaDados.ler("data/arena_teste/capivara_partes.json")
	return _cfg

static func recarrega() -> void:
	_cfg = {}
	cfg()

func configura(n: int) -> void:
	cor_idx = n % 4
	cfg()
	_fundo = Node2D.new()
	_fundo.draw.connect(_desenha_rastro)
	add_child(_fundo)
	_grupo = CanvasGroup.new()
	_grupo.fit_margin = 16.0
	_grupo.clear_margin = 16.0
	var mat := ShaderMaterial.new()
	mat.shader = preload("res://arena/adesivo.gdshader")
	_grupo.material = mat
	add_child(_grupo)
	_corpo = Node2D.new()
	_corpo.draw.connect(_desenha)
	_grupo.add_child(_corpo)
	_poe(_alvo_pose("parado"), true)

# ---------------------------------------------------------------- a pose-alvo de cada tick
func _alvo_pose(nome: String) -> Dictionary:
	var po: Dictionary = cfg()["poses"].get(nome, cfg()["poses"]["parado"])
	var t: Array = po.get("tool", [14, -35, 55])
	var fe: Array = po.get("feet", [[-7, 0, 0], [7, 0, 0]])
	var hf: Array = po.get("hand_free", [20, -30])
	return {"lean": float(po.get("lean", 0)), "dx": float(po.get("dx", 0)), "dy": float(po.get("dy", 0)),
		"sq": float(po.get("sq", 1.0)), "head": float(po.get("head", 0)),
		"tx": float(t[0]), "ty": float(t[1]), "ta": float(t[2]),
		"b_x": float(fe[0][0]), "b_y": float(fe[0][1]), "b_a": float(fe[0][2]),
		"f_x": float(fe[1][0]), "f_y": float(fe[1][1]), "f_a": float(fe[1][2]),
		"hx": float(hf[0]), "hy": float(hf[1]),
		"_face": String(po.get("face", "normal")), "_swap": bool(po.get("swap", false)),
		"_tool_back": bool(po.get("tool_back", false)), "_free": String(po.get("free", "")), "_gira": int(po.get("gira", 0))}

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
	if f.congela > 0:                                   # congelada: a pose para; quem apanha treme
		if f.silhueta() or f.travado > 0:
			var tp := float(imp.get("treme_px", 3.0)) * (1.0 if f.tick % 2 == 0 else -1.0)
			position = Vector2(tp * float(f.face), 0.0) if f.no_chao else Vector2(0.0, tp)
		_corpo.queue_redraw()
		_fundo.queue_redraw()
		return
	var molas: Dictionary = c["molas"]
	var m: Array = molas["normal"]
	var a: Dictionary
	var cr: Dictionary = c["corrida"]
	var sl: Dictionary = c["salto"]
	var correndo := false
	var spin_alvo := 0.0
	var em_golpe := false
	var g := f.golpe_atual() if (f.golpe != "" or not f.esp.is_empty()) else ""
	if g != "":
		var botao := String(f.golpes.get(g, {}).get("botao", "leve"))
		var par: Array = c["golpes"].get(g, c["por_botao"].get(botao, c["por_botao"]["leve"]))
		var fs := f.fase_atual()
		if fs == "prep":
			a = _alvo_pose(par[0])
			m = molas["preparo"]
		elif fs == "ativo" or fs == "segura":
			a = _alvo_pose(par[1])
			m = molas["ativo"]
			em_golpe = true
		elif _progresso(f) < float(c.get("volta_segura", 0.4)):     # o peso: a pancada fica um pouco antes de voltar
			a = _alvo_pose(par[1])
			m = molas["volta"]
		else:
			a = _alvo_pose("parado" if f.no_chao else "queda")
			m = molas["volta"]
	elif f.travado > 0:
		a = _alvo_pose("travado")
	elif f.silhueta() and f.no_chao and f.estado == "preso":
		a = _alvo_pose("apanha")
	elif f.silhueta() or (f.lancado and not f.no_chao and Vector2(f.vx, f.vy).length() > 300.0):
		a = _alvo_pose("encolhe")
		spin_alvo = -f.giro * (1.0 if f.vx * f.face < 0.0 else -1.0)
	elif f.esq_t > 0:
		a = _alvo_pose("esquiva_ar" if not f.no_chao else ("esquiva_tras" if f.esq_dir * f.face < 0.0 else "esquiva"))
		m = molas["esquiva"]
	elif not f.no_chao:
		if f.salto_t < int(sl["giro_ticks"]):           # pulo no ar: cambalhota encolhida
			a = _alvo_pose("encolhe")
			var k := float(f.salto_t + 1) / float(sl["giro_ticks"])
			spin_alvo = float(sl["giro_graus"]) * (1.0 - (1.0 - k) * (1.0 - k))
			m = molas["esquiva"]
		else:
			a = _mistura(_alvo_pose("pulo"), _alvo_pose("queda"), clampf((f.vy + 150.0) / 500.0, 0.0, 1.0))
	elif f.pouso > 0 or f.pouso_vis > 0:
		a = _alvo_pose("pouso")
	elif absf(f.vx) > float(cr["minimo_vx"]):
		a = _alvo_pose("corre")
		correndo = true
		_corre(a, f, cr)
	else:
		a = _alvo_pose("parado")
		var rs: Dictionary = c["respira"]
		var r := sin(TAU * float(f.tick) / float(rs["ticks"]))
		a["sq"] = float(a["sq"]) * (1.0 + float(rs["amasso"]) * r)
		a["head"] = float(a["head"]) + float(rs["cabeca"]) * sin(TAU * float(f.tick) / float(rs["ticks"]) - 1.0)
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
	a["ta"] = float(p["ta"]) + da
	if absf(float(p["ta"])) > 720.0:
		p["ta"] = wrapf(float(p["ta"]), -180.0, 180.0)
		a["ta"] = float(p["ta"]) + da
	for ch in CHAVES:
		var mm: Array = m
		if ch == "sq":
			mm = molas["amasso"] if (g == "" and f.esq_t <= 0) else m
		elif correndo and (ch.begins_with("b_") or ch.begins_with("f_") or ch == "dy"):
			mm = molas["pes_correndo"]
		_mola(ch, float(a[ch]), mm)
	p["sq"] = clampf(float(p["sq"]), 0.6, 1.4)
	# a marreta troca de lado (atrás / na frente do corpo) só perto do lugar: não passa na frente da cara no caminho
	var tb := bool(a["_tool_back"])
	if tb != bool(flags["tool_back"]) and absf(float(p["ta"]) - float(a["ta"])) > float(c.get("troca_lado_graus", 70.0)):
		tb = flags["tool_back"]
	flags = {"face": a["_face"], "swap": a["_swap"], "tool_back": tb, "free": a["_free"]}
	if spin_alvo != 0.0:
		spin = spin_alvo
	else:
		spin = lerpf(wrapf(spin, -180.0, 180.0), 0.0, 0.5) if absf(spin) > 0.5 else 0.0
	if f.silhueta() and idade < 2:
		scale *= Vector2(1.08, 0.88)
	# rastro da marreta no golpe
	var rr: Dictionary = c["rastro"]
	if em_golpe:
		rastro.push_front(_ponta())
		while rastro.size() > int(rr["ticks"]):
			rastro.pop_back()
	elif not rastro.is_empty():
		rastro.pop_back()
	_corpo.queue_redraw()
	_fundo.queue_redraw()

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
	var b := cos(TAU * 2.0 * (fase_corre - ap / 2.0))
	a["dy"] = float(a["dy"]) + float(cr["quica"]) * (b - 1.0) / 2.0
	a["lean"] = float(cr["lean"]) + 2.0 * b
	a["head"] = float(a["head"]) - float(cr["cabeca_balanca"]) * b
	a["ta"] = float(a["ta"]) + float(cr["marreta_balanca"]) * sin(TAU * 2.0 * fase_corre)
	var bs: Array = cr.get("braco_solto", [])            # o braço da frente solto balança contra a perna da frente
	if bs.size() == 2:
		var k := (1.0 + cos(TAU * (fase_corre + 0.5 - ap / 2.0))) / 2.0
		a["hx"] = lerpf(float(bs[0][0]), float(bs[1][0]), k)
		a["hy"] = lerpf(float(bs[0][1]), float(bs[1][1]), k)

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
	var t := Vector2(float(p["tx"]), float(p["ty"])) + Vector2(37, 0).rotated(deg_to_rad(float(p["ta"])))
	return _gira(t)

func _gira(q: Vector2) -> Vector2:
	if spin == 0.0:
		return q
	var cc := _centro_giro()
	return cc + (q - cc).rotated(deg_to_rad(spin))

func _centro_giro() -> Vector2:
	var gc: Array = cfg()["salto"]["giro_centro"]
	return Vector2(float(gc[0]), float(gc[1]))

# ---------------------------------------------------------------- desenho (a mesma montagem de capivara.py: draw)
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
	var hip := Vector2(float(p["dx"]), -float(rig["hip_h"]) + float(p["dy"]))
	var T := func(q: Array) -> Vector2: return hip + Vector2(float(q[0]) * sx, float(q[1]) * sy).rotated(lean)
	var G := Vector2(float(p["tx"]), float(p["ty"]))
	var A := deg_to_rad(float(p["ta"]))
	var grips: Array = []
	for gq in _pc["pegadas"]:
		grips.append(G + Vector2(float(gq[0]), float(gq[1])).rotated(A))
	var arm: Array = rig["arm"]
	var leg: Array = rig["leg"]
	var o := {"hip": hip, "lean": lean, "sx": sx, "sy": sy, "G": G, "A": A}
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
		var sh: Vector2 = T.call(rig["sh_" + lado])
		var alvo: Vector2 = grips[par[1]]
		if flags["free"] == lado:
			alvo = Vector2(float(p["hx"]), float(p["hy"]))
		var r := _ik(sh, alvo, float(arm[0]), float(arm[1]), true)
		o["braco_" + lado] = [sh, r[0], r[1]]
	var neck: Vector2 = T.call(rig["neck"])
	var hang := lean + deg_to_rad(float(p["head"]))
	o["cabeca"] = [neck + Vector2(float(rig["head_c"][0]), float(rig["head_c"][1])).rotated(hang), hang]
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
	_corpo.draw_set_transform(pos, ang, esc / e)
	_corpo.draw_texture(_tex(nome), Vector2(float(org[0]), float(org[1])) * e)
	_corpo.draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)

## Membro em curva (capivara.py: tube_pts), em pedaços convexos: volume de papel = sombra inteira e, por cima, o tom
## claro um pouco mais fino, puxado para a luz.
func _tubo(p0: Vector2, p1: Vector2, p2: Vector2, w0: float, w1: float, cor: Color, sombra: Color) -> void:
	var cc := 2.0 * p1 - (p0 + p2) / 2.0
	var pts: Array = []
	var n := 10
	for i in n + 1:
		var t := float(i) / n
		pts.append([(1 - t) * (1 - t) * p0 + 2 * (1 - t) * t * cc + t * t * p2, lerpf(w0, w1, t) / 2.0])
	for camada in 2:
		var col := sombra if camada == 0 else cor
		var enc := 1.0 if camada == 0 else 0.78
		var des := Vector2.ZERO if camada == 0 else Vector2(1.1, -1.0) * 0.55
		for i in n:
			var a: Vector2 = pts[i][0] + des
			var b: Vector2 = pts[i + 1][0] + des
			var wa: float = pts[i][1] * enc
			var wb: float = pts[i + 1][1] * enc
			var nrm := (b - a).orthogonal().normalized()
			_corpo.draw_colored_polygon(PackedVector2Array([a + nrm * wa, b + nrm * wb, b - nrm * wb, a - nrm * wa]), col)
		for i in n + 1:
			_corpo.draw_circle(pts[i][0] + des, pts[i][1] * enc, col)

func _sombra_no_tronco(pts: PackedVector2Array, des: Vector2, op: float, tronco: PackedVector2Array) -> void:
	var moved := PackedVector2Array()
	for q in pts:
		moved.append(q + des)
	var cor: Color = Color(String(_pc["pelo"]["recorte"]))
	cor.a = op
	for poly in Geometry2D.intersect_polygons(moved, tronco):
		if Geometry2D.triangulate_polygon(poly).size() > 0:
			_corpo.draw_colored_polygon(poly, cor)

func _desenha() -> void:
	if _pc.is_empty() or p.is_empty():
		return
	var cc := _centro_giro()
	var r := deg_to_rad(spin)
	_corpo.position = cc - cc.rotated(r)
	_corpo.rotation = r
	var o := _monta()
	var pelo: Dictionary = _pc["pelo"]
	var rig: Dictionary = _pc["rig"]
	var arm: Array = rig["arm"]
	var leg: Array = rig["leg"]
	var cf := Color(String(pelo["f"]))
	var cfs := Color(String(pelo["f_sombra"]))
	var cb := Color(String(pelo["b"]))
	var cbs := Color(String(pelo["b_sombra"]))
	var marreta := func() -> void: _peca("marreta", o["G"], o["A"])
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
	if flags["tool_back"]:
		marreta.call()
		mao.call("b")
	braco.call("b")
	perna.call("b")
	var tronco: PackedVector2Array = _suave(o["tronco_pts"])
	_peca("tronco", o["hip"], o["lean"], Vector2(o["sx"], o["sy"]))
	# recorte de papel: cabeça e braço da frente jogam sombra no tronco
	var hc: Array = o["cabeca"]
	var hp := PackedVector2Array()
	for q in _pc["cabeca"]:
		hp.append(hc[0] + Vector2(float(q[0]), float(q[1])).rotated(hc[1]))
	_sombra_no_tronco(hp, Vector2(-1.0, 2.6), 0.3, tronco)
	perna.call("f")
	_peca("cabeca_" + String(flags["face"]), hc[0], hc[1])
	if not flags["tool_back"]:
		marreta.call()
		mao.call("b")
	braco.call("f")
	mao.call("f")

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
	if rastro.size() < 2:
		return
	var rr: Dictionary = cfg()["rastro"]
	var w := float(rr["largura"])
	var cor := Color("#fffaf0")
	for i in rastro.size() - 1:
		var k := 1.0 - float(i) / rastro.size()
		cor.a = float(rr["opacidade"]) * k
		_fundo.draw_line(rastro[i], rastro[i + 1], cor, w * k)
		_fundo.draw_circle(rastro[i], w * k / 2.0, cor)
