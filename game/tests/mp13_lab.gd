extends RefCounted
## MP13 — laboratório do Marretão articulado (pacote MP13): pranchas de prova com o MESMO rig do jogo.
##   --mp13lab=DIR   guarda × MP11-01 (lado a lado e sobreposta) + 6 montagens (guarda, corrida, compressão do salto,
##                   preparação do pesado, impacto do pesado, comemoração), ampliado e a 1×, em fundo claro e escuro.
## O rig roda sem robô (estado de laboratório), quadro a quadro a 60 q/s; nada de física aqui.

const Rig := preload("res://player/rig/rig_mp13.gd")
const DT := 1.0 / 60.0
var d     # driver de testes (frames, main)
var cl: CanvasLayer
var fundo: ColorRect


func _init(driver) -> void:
	d = driver


func _prepara() -> void:
	cl = CanvasLayer.new()
	cl.layer = 100
	d.main.add_child(cl)
	fundo = ColorRect.new()
	fundo.size = Vector2(1920, 1080)
	cl.add_child(fundo)


func _limpa() -> void:
	for c in cl.get_children():
		if c != fundo:
			c.queue_free()
	await d.frames(1)


func _rig(pos: Vector2, k: float) -> Node2D:
	var rg: Node2D = Rig.new()
	rg.setup(null)
	rg.set_physics_process(false)
	rg.position = pos
	rg.scale = Vector2(k, k)
	cl.add_child(rg)
	return rg


func _estado(extra := {}) -> Dictionary:
	var e := {"pos": Vector2.ZERO, "vel": Vector2.ZERO, "chao": true, "facing": 1.0, "atk": "", "atk_t": 0.0, "atk_hit": false,
		"atk_landed": false, "atk_dir": "frente", "carga": 0.0, "hitstop": 0.0, "esquiva": 0.0, "atordoado": 0.0, "vivo": true,
		"land_v": 0.0, "rolando": false, "giro": 0.0, "combo": 0, "baixo": false, "vitoria": false, "perigo": false}
	e.merge(extra, true)
	return e


func _roda(rg: Node2D, n: int, estado: Dictionary, pose := "") -> void:
	rg.lab = {"estado": estado}
	if pose != "":
		rg.lab["pose"] = pose
	for i in n:
		if estado.has("vel"):
			estado["pos"] = (estado["pos"] as Vector2) + (estado["vel"] as Vector2) * DT
		rg.passo_rig(DT)


func _texto(s: String, p: Vector2, tam := 22, cor := Color("#2a2420")) -> void:
	var l := Label.new()
	l.text = s
	l.position = p
	l.add_theme_font_size_override("font_size", tam)
	l.add_theme_color_override("font_color", cor)
	cl.add_child(l)


func _imagem(caminho_rel: String, pos: Vector2, k: float, alfa := 1.0) -> Sprite2D:
	var im := Image.load_from_file(ProjectSettings.globalize_path("res://").path_join("../" + caminho_rel).simplify_path())
	var sp := Sprite2D.new()
	sp.texture = ImageTexture.create_from_image(im)
	sp.centered = false
	sp.position = pos
	sp.scale = Vector2(k, k)
	sp.modulate.a = alfa
	sp.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	cl.add_child(sp)
	return sp


func _salva(dir: String, nome: String) -> void:
	await d.frames(2)
	await RenderingServer.frame_post_draw
	var img: Image = d.get_viewport().get_texture().get_image()
	img.save_png(dir.path_join(nome))
	print("MP13LAB;", nome)


const REF := "art/src/mp13/fonte/01_MP11_Poses/"
const GUARDA := REF + "MP11-01_Guarda_V1.0_82600.webp"


## Guarda: MP11-01 (esq.) × rig (meio) × sobreposição (dir.), mesma escala (px da guarda × g × zoom), chão alinhado.
func guarda(dir: String) -> void:
	fundo.color = Color("#d9d4ca")
	var z := 4.6
	var g := 0.09
	var chao := 900.0
	var xs := [330.0, 960.0, 1590.0]
	for i in 3:
		if i != 1:
			_imagem(GUARDA, Vector2(xs[i] - 620.0 * g * z, chao - 1005.0 * g * z), g * z, 1.0 if i == 0 else 0.45)
	var a := _rig(Vector2(xs[1], chao), z)
	_roda(a, 90, _estado(), "guarda")
	var b := _rig(Vector2(xs[2], chao), z)
	b.modulate.a = 0.6
	_roda(b, 90, _estado(), "guarda")
	_texto("MP11-01 (aprovada)", Vector2(xs[0] - 110, 990))
	_texto("rig MP13 (peças MP12)", Vector2(xs[1] - 120, 990))
	_texto("sobreposição (MP11-01 45% + rig 60%)", Vector2(xs[2] - 200, 990))
	_texto("guarda · mesma escala, chão alinhado · %.0f px no jogo → ×%.1f" % [absf(a.topo_y), z], Vector2(40, 24), 24)
	await _salva(dir, "mp13_guarda_x_mp11.png")
	await _limpa()


## Uma montagem: referência MP11 + rig ampliado (fundo claro) + rig a 1× (fundo claro e escuro, ampliado 3× por vizinho
## na própria prancha só para leitura).
func montagem(dir: String, nome: String, ref: String, preparo: Callable, titulo: String) -> void:
	fundo.color = Color("#d9d4ca")
	var escuro := ColorRect.new()
	escuro.color = Color("#2b2a33")
	escuro.position = Vector2(1500, 0)
	escuro.size = Vector2(420, 1080)
	cl.add_child(escuro)
	var ri := Image.load_from_file(ProjectSettings.globalize_path("res://").path_join("../" + ref).simplify_path())
	var kref := minf(560.0 / ri.get_width(), 700.0 / ri.get_height())
	_imagem(ref, Vector2(30, 180), kref)
	var grande := _rig(Vector2(980, 860), 4.6)
	var pequeno := _rig(Vector2(1300, 860), 1.0)
	var esc1 := _rig(Vector2(1710, 860), 1.0)
	var media := _rig(Vector2(1710, 560), 2.0)
	for rg in [grande, pequeno, esc1, media]:
		preparo.call(rg)
	_texto(titulo, Vector2(40, 24), 28)
	_texto("referência MP11 (intenção)", Vector2(40, 140))
	_texto("rig MP13 ×4,6", Vector2(890, 900))
	_texto("1× (jogo)", Vector2(1255, 900))
	_texto("×2 e 1× · fundo escuro", Vector2(1590, 900), 22, Color("#e9e4da"))
	await _salva(dir, "mp13_" + nome + ".png")
	await _limpa()


func _p_guarda(rg) -> void:
	_roda(rg, 90, _estado(), "")


func _p_corrida(rg) -> void:
	_roda(rg, 47, _estado({"vel": Vector2(560, 0)}))


func _p_compressao(rg) -> void:
	_roda(rg, 30, _estado({"chao": false, "vel": Vector2(0, 900)}))
	_roda(rg, 4, _estado({"chao": true, "land_v": 900.0}))


func _p_prep_pesado(rg) -> void:
	for q in 21:
		_roda(rg, 1, _estado({"atk": "pesado", "atk_t": minf((q + 1) * DT, 0.34)}))
	_roda(rg, 20, _estado({"atk": "pesado", "atk_t": 0.34, "carga": 0.3}))


func _p_impacto(rg) -> void:
	for q in 25:
		var at := (q + 1) * DT
		_roda(rg, 1, _estado({"atk": "pesado", "atk_t": at, "atk_hit": at >= 0.4}))


func _p_comemora(rg) -> void:
	_roda(rg, 50, _estado({"vitoria": true}))


func provas(dir: String) -> void:
	DirAccess.make_dir_recursive_absolute(dir)
	_prepara()
	await d.frames(2)
	await guarda(dir)
	if OS.get_environment("MP13_SO") == "guarda":
		cl.queue_free()
		return
	await montagem(dir, "1_guarda", REF + "MP11-01_Guarda_V1.0_82600.webp", _p_guarda,
		"1 · GUARDA — atitude travessa (estado real: parado no chão)")
	await montagem(dir, "2_corrida", REF + "MP11-02_Corrida_V1.0_82601.webp", _p_corrida,
		"2 · CORRIDA — passada a 560 px/s (ciclo pela distância)")
	await montagem(dir, "3_compressao", REF + "MP11-07_Aterrissagem_V2.0_82611.webp", _p_compressao,
		"3 · COMPRESSÃO — pouso depois de queda (4º quadro no chão)")
	await montagem(dir, "4_prep_pesado", REF + "MP11-09_Preparacao_Pesado_V1.0_82613.webp", _p_prep_pesado,
		"4 · PREPARAÇÃO DO PESADO — carga segurada (relógio do motor)")
	await montagem(dir, "5_impacto_pesado", REF + "MP11-10_Impacto_Pesado_V2.0_82627.webp", _p_impacto,
		"5 · IMPACTO DO PESADO — quadro N+24 (atk_hit do motor)")
	await montagem(dir, "6_comemoracao", REF + "MP11-16_Comemoracao_V1.0_82624.webp", _p_comemora,
		"6 · COMEMORAÇÃO — vitória (mão livre, marreta no ombro)")
	cl.queue_free()
