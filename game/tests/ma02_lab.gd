extends RefCounted
## DV08 · MA02 — laboratório do Marretão V2.0 articulado: pranchas de prova com o MESMO rig do jogo (rig_ma02.gd).
##   --ma02lab=DIR   (env MA02LAB_SO=montagem,escala,poses,rostos,cores — padrão: todas)
##   montagem: neutro e guarda do rig × previews da MA02 (lado a lado + sobreposição, mesma escala, chão alinhado)
##   escala:   guarda e neutro a 1× e 0,727× (zoom do jogo) ao lado dos previews de zoom da MA02, fundo claro e escuro
##   poses:    18 poses do rig ao lado da intenção BP01–BP03 (referência, não quadro obrigatório)
##   rostos:   as 6 expressões no visor (ampliado e a 1×)
##   cores:    original do conceito + as 4 cores de jogador
## O rig roda sem robô (estado de laboratório), quadro a quadro a 60 q/s; nada de física aqui.

const Rig := preload("res://player/rig/rig_ma02.gd")
const DT := 1.0 / 60.0
const FONTE := "art/src/ma02/fonte/MA02/"
const PREV_K := 90.0 / 621.0          # unidades de jogo por px do preview da MA02
const PREV_O := Vector2(315, 643)     # origem (chão entre os pés) no preview
var d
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


func _rig(pos: Vector2, k: float, cor := -1) -> Node2D:
	var rg: Node2D = Rig.new()
	rg.setup(null)
	rg.usa_cor(cor)
	rg.set_physics_process(false)
	rg.position = pos
	rg.scale = Vector2(k, k)
	cl.add_child(rg)
	return rg


func _estado(extra := {}) -> Dictionary:
	var e := {"pos": Vector2.ZERO, "vel": Vector2.ZERO, "chao": true, "facing": 1.0, "atk": "", "atk_t": 0.0, "atk_hit": false,
		"atk_landed": false, "atk_dir": "frente", "carga": 0.0, "hitstop": 0.0, "esquiva": 0.0, "atordoado": 0.0, "vivo": true,
		"land_v": 0.0, "rolando": false, "giro": 0.0, "combo": 0, "baixo": false, "vitoria": false, "expr": ""}
	e.merge(extra, true)
	return e


func _roda(rg: Node2D, n: int, estado: Dictionary, pose := "") -> void:
	rg.lab = {"estado": estado}
	if pose != "":
		rg.lab["pose"] = pose
	for i in n:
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


## Preview da MA02 com o chão (origem) em `chao` e `z` px de tela por unidade de jogo.
func _preview(nome: String, chao: Vector2, z: float, alfa := 1.0) -> void:
	_imagem(FONTE + "previews/" + nome, chao - PREV_O * PREV_K * z, PREV_K * z, alfa)


func _salva(dir: String, nome: String) -> void:
	await d.frames(2)
	await RenderingServer.frame_post_draw
	var img: Image = d.get_viewport().get_texture().get_image()
	img.save_png(dir.path_join(nome))
	print("MA02LAB;", nome)


func montagem(dir: String) -> void:
	fundo.color = Color("#d9d4ca")
	var z := 5.0
	for linha in 2:
		var nome: String = ["neutro", "guarda"][linha]
		var chao := Vector2(0, [500.0, 1010.0][linha])
		var xs := [330.0, 960.0, 1590.0]
		_preview(nome + ".png", Vector2(xs[0], chao.y), z)
		var a := _rig(Vector2(xs[1], chao.y), z)
		_roda(a, 60, _estado(), nome)
		_preview(nome + ".png", Vector2(xs[2], chao.y), z, 0.55)
		var b := _rig(Vector2(xs[2], chao.y), z)
		b.modulate.a = 0.55
		_roda(b, 60, _estado(), nome)
		_texto("%s · MA02 (previews/%s.png)" % [nome, nome], Vector2(xs[0] - 200, chao.y - 470), 22)
		_texto("rig_ma02 na Godot", Vector2(xs[1] - 100, chao.y - 470), 22)
		_texto("sobreposição 55% + 55%", Vector2(xs[2] - 130, chao.y - 470), 22)
	_texto("Montagem anatômica · mesma escala (×%.0f), chão alinhado" % z, Vector2(40, 8), 26)
	await _salva(dir, "ma02_montagem.png")
	await _limpa()


func escala(dir: String) -> void:
	for escuro in [false, true]:
		fundo.color = Color("#34323c") if escuro else Color("#e8e2d6")
		var cor_t := Color("#f4efe6") if escuro else Color("#2a2420")
		var x := 120.0
		for nome in ["guarda", "neutro"]:
			for z in [1.0, 0.727]:
				var zs := "%.3f" % z
				_preview("%s_zoom_%s.png" % [nome, zs], Vector2(x, 300), 1.0)   # os previews de zoom já vêm na escala de tela
				var rg := _rig(Vector2(x + 130.0, 300), z)
				_roda(rg, 60, _estado(), nome)
				_texto("%s %s× · MA02 | rig" % [nome, zs], Vector2(x - 60, 330), 18, cor_t)
				x += 450.0
		_texto("Escala real (90 u de altura; zoom 1 e 0,727) — esquerda: preview MA02 · direita: rig na Godot", Vector2(40, 30), 24, cor_t)
		# ampliação 4× por vizinho mais próximo, só para leitura (sem filtrar): corte da faixa
		await _salva(dir, "ma02_escala_%s.png" % ("escuro" if escuro else "claro"))
		await _limpa()


const PARES := [
	["neutro", "01_BP01/BP01-P01_Anatomia_Neutra.webp"], ["guarda", "01_BP01/BP01-P02_Guarda_de_Combate.webp"],
	["corrida", "01_BP01/BP01-P03_Corrida_em_Extensao.webp"], ["impulso", "01_BP01/BP01-P04_Impulsao_do_Salto.webp"],
	["sobe", "01_BP01/BP01-P05_Salto_no_Ar.webp"], ["aterrissa", "01_BP01/BP01-P06_Aterrissagem.webp"],
	["rapido_prep", "02_BP02/BP02-P01_Rapido_Antecipacao_V1.0.webp"], ["rapido_hit", "02_BP02/BP02-P02_Rapido_Impacto_V1.0.webp"],
	["rapido_rec", "02_BP02/BP02-P03_Rapido_Recuperacao_V1.0.webp"], ["pesado_prep", "02_BP02/BP02-P04_Pesado_Preparacao_Maxima_V1.0.webp"],
	["pesado_hit", "02_BP02/BP02-P05_Pesado_Impacto_V1.0.webp"], ["pesado_rec", "02_BP02/BP02-P06_Pesado_Recuperacao_V1.0.webp"],
	["esquiva", "03_BP03/BP03-P01_Esquiva_Terrestre_V1.0.webp"], ["esquiva_ar", "03_BP03/BP03-P02_Esquiva_Aerea_V1.0.webp"],
	["dano", "03_BP03/BP03-P03_Impacto_Leve_Recebido_V1.0.webp"], ["dano_pesado", "03_BP03/BP03-P04_Impacto_Pesado_Recebido_V1.0.webp"],
	["arremesso", "03_BP03/BP03-P05_Arremesso_V1.0.webp"], ["levanta", "03_BP03/BP03-P06_Recuperacao_V1.0.webp"],
]


func poses(dir: String) -> void:
	for folha in 2:
		fundo.color = Color("#d9d4ca")
		for c in 9:
			var par: Array = PARES[folha * 9 + c]
			var cx := 20.0 + (c % 3) * 633.0
			var cy := 50.0 + floorf(c / 3.0) * 343.0
			var im := _imagem(FONTE + "referencias/" + String(par[1]), Vector2(cx, cy), 1.0)
			var tw := float(im.texture.get_width())
			im.scale = Vector2.ONE * (300.0 / tw)
			var rg := _rig(Vector2(cx + 470.0, cy + 300.0), 3.0)
			_roda(rg, 60, _estado(), String(par[0]))
			_texto(String(par[0]), Vector2(cx + 330.0, cy + 4.0), 20)
		_texto("Poses do rig (direita, ×3) × intenção BP01–BP03 (esquerda) — %d/2" % (folha + 1), Vector2(20, 8), 24)
		await _salva(dir, "ma02_poses_%d.png" % (folha + 1))
		await _limpa()
	# poses sem prancha BP (combo, cima/baixo, freada, carga, esquiva para trás, comemoração)
	fundo.color = Color("#d9d4ca")
	var resto := ["freada", "agacha", "cai", "pesado_ante", "pesado_desce", "rapido2_prep", "rapido2_hit", "rapido3_prep",
		"rapido3_hit", "rapido_cima_prep", "rapido_cima_hit", "rapido_baixo_hit", "pesado_cima_hit", "esquiva_tras", "comemora"]
	for c in resto.size():
		var cx := 190.0 + (c % 5) * 380.0
		var cy := 330.0 + floorf(c / 5.0) * 345.0
		var rg := _rig(Vector2(cx, cy), 3.0)
		_roda(rg, 60, _estado(), String(resto[c]))
		_texto(String(resto[c]), Vector2(cx - 120.0, cy + 2.0), 20)
	_texto("Poses do rig sem prancha BP (×3)", Vector2(20, 8), 24)
	await _salva(dir, "ma02_poses_3.png")
	await _limpa()


func rostos(dir: String) -> void:
	fundo.color = Color("#d9d4ca")
	var nomes := ["normal", "piscar", "esforco", "susto", "vitoria", "eliminado"]
	for i in 6:
		var x := 170.0 + i * 300.0
		var rg := _rig(Vector2(x, 620), 5.0)
		_roda(rg, 30, _estado({"expr": nomes[i] if nomes[i] in ["eliminado", "vitoria", "susto", "piscar"] else ""}), "guarda")
		rg.rosto = nomes[i]
		rg.queue_redraw()
		var r1 := _rig(Vector2(x, 900), 1.0)
		_roda(r1, 30, _estado(), "guarda")
		r1.rosto = nomes[i]
		r1.queue_redraw()
		_texto("%s (EF01-0%d)" % [nomes[i], i + 1], Vector2(x - 90, 960), 20)
	_texto("Expressões no visor (mesma transformação da cabeça) · ×5 e 1×", Vector2(40, 8), 26)
	await _salva(dir, "ma02_rostos.png")
	await _limpa()


func cores(dir: String) -> void:
	for escuro in [false, true]:
		fundo.color = Color("#34323c") if escuro else Color("#d9d4ca")
		var cor_t := Color("#f4efe6") if escuro else Color("#2a2420")
		for i in 5:
			var x := 200.0 + i * 380.0
			var rg := _rig(Vector2(x, 560), 4.0, i - 1)
			_roda(rg, 60, _estado(), "guarda")
			var r1 := _rig(Vector2(x, 850), 1.0, i - 1)
			_roda(r1, 60, _estado(), "guarda")
			_texto("original (conceito)" if i == 0 else "jogador %d" % i, Vector2(x - 80, 880), 20, cor_t)
		_texto("Cor do jogador (peças em data/rigs/marretao_ma02.json · cor_jogador)", Vector2(40, 8), 26, cor_t)
		await _salva(dir, "ma02_cores_%s.png" % ("escuro" if escuro else "claro"))
		await _limpa()


func provas(dir: String) -> void:
	DirAccess.make_dir_recursive_absolute(dir)
	d.main.go_menu()
	await d.frames(2)
	_prepara()
	var so := OS.get_environment("MA02LAB_SO")
	var quer := func(nome: String) -> bool: return so == "" or nome in so.split(",")
	if quer.call("montagem"):
		await montagem(dir)
	if quer.call("escala"):
		await escala(dir)
	if quer.call("poses"):
		await poses(dir)
	if quer.call("rostos"):
		await rostos(dir)
	if quer.call("cores"):
		await cores(dir)
	cl.queue_free()
