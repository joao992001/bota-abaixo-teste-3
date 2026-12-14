extends Node2D
## ARENA DE TESTE do combate (2026-12-14) — modo isolado, feito do zero, para lapidar o combate dos 4 bichos.
## Mapa puro (data/arena_teste/mapa.json): sem destruição, peças, itens, spells ou engenhoca.
## Os 4 bichos sempre em campo: quem aperta PULAR assume o próximo boneco; START troca de bicho; F1 caixas e números.
## Botões = os mesmos do jogo com funções novas: PULAR, LEVE (hammer), PESADO (heavy), ESQUIVA (dodge), ESPECIAL (item).
## Do jogo antigo só usa a entrada (PlayerInput), a leitura de arquivos (Data) e o som de menu.
## Teste sem tela: godot --headless --path game --fixed-fps 60 res://arena/arena.tscn -- --arena-teste

const MENU := "res://main.tscn"

var mapa: ArenaMapa
var cam: Camera2D
var hud: ArenaHud
var lutadores: Array[ArenaLutador] = []
var ctrl := {}
var debug := false
var _f1 := false
var autoteste := false
var _foto := ""      # --arena-foto=caminho.png: tira uma captura depois de 90 quadros e sai (conferência)
var _quadros := 0
var demo := false     # --arena-demo: os botões vêm do roteiro de demo.gd (vídeo de demonstração)
var demo_log := false
var demo_cena := {}   # --arena-demo=golpes: ArenaDemo.GOLPES (quem entra, onde, os botões)
var fx: ArenaEfeitos

func _ready() -> void:
	ctrl = ArenaDados.ctrl()
	mapa = ArenaMapa.new()
	add_child(mapa)
	mapa.carrega(ArenaDados.mapa())
	for i in ArenaDados.BICHOS.size():
		var f := ArenaLutador.new()
		f.configura(ArenaDados.BICHOS[i], i, ctrl)
		f.nasce = mapa.spawns[i % mapa.spawns.size()]
		f.face = 1 if f.nasce.x < 0.0 else -1
		f.renasce(f.nasce)
		f.arena_ref = self
		add_child(f)
		lutadores.append(f)
	fx = ArenaEfeitos.new()
	fx.z_index = 20
	add_child(fx)
	cam = Camera2D.new()
	add_child(cam)
	cam.make_current()
	cam.position = Vector2(0.0, float(mapa.cam.get("centro_y", -170.0)))
	cam.zoom = Vector2.ONE
	var camada := CanvasLayer.new()
	add_child(camada)
	hud = ArenaHud.new()
	hud.arena = self
	camada.add_child(hud)
	_camera(true)
	autoteste = "--arena-teste" in OS.get_cmdline_user_args()
	demo_log = "--arena-demo-log" in OS.get_cmdline_user_args()
	demo = demo_log or "--arena-demo" in OS.get_cmdline_user_args()
	if "--arena-demo=golpes" in OS.get_cmdline_user_args():
		demo = true
		demo_cena = ArenaDemo.GOLPES
		for i in lutadores.size():
			var li: Dictionary = demo_cena["lutadores"][i]
			lutadores[i].configura(li["bicho"], i, ctrl)
			lutadores[i].renasce(Vector2(float(li["x"]), 0.0))
			lutadores[i].face = int(li["face"])
			lutadores[i].dano = float(li["dano"])
			lutadores[i].protege = 0
		_camera(true)
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--arena-foto="):
			_foto = a.substr(13)
			debug = "--debug" in OS.get_cmdline_user_args()
			for f in lutadores:
				f.debug = debug
	if autoteste:
		ArenaAutoteste.roda(self)
		return
	# quem confirmou no menu (ou quem já estava na partida) entra como jogador 1
	var devs: Array = PlayerInput.slots.duplicate()
	if ArenaDados.primeiro_dev != "" and not ArenaDados.primeiro_dev in devs:
		devs.push_front(ArenaDados.primeiro_dev)
	if devs.is_empty():
		devs = ["kb_a"]
	for i in mini(devs.size(), lutadores.size()):
		lutadores[i].dono = devs[i]

func _physics_process(_dt: float) -> void:
	if autoteste:
		return
	if demo:
		tick(ArenaDemo.entradas(_quadros, demo_cena))
		if demo_log and _quadros % 10 == 0:
			var l := "t%03d" % _quadros
			for f in lutadores:
				l += "  %s (%.0f,%.0f)%s %s" % [f.bicho.left(4), f.position.x, f.position.y, "c" if f.no_chao else "a", f.quadro]
			print(l)
		_quadros += 1
		if _quadros >= (int(demo_cena["dur"]) if not demo_cena.is_empty() else ArenaDemo.DUR):
			get_tree().quit()
		return
	if _foto != "":
		_quadros += 1
		if _quadros == 90:
			await RenderingServer.frame_post_draw
			get_viewport().get_texture().get_image().save_png(_foto)
			get_tree().quit()
			return
	var f1 := Input.is_key_pressed(KEY_F1)
	if f1 and not _f1:
		debug = not debug
		for f in lutadores:
			f.debug = debug
	_f1 = f1
	# entrar / sair / trocar de bicho
	for dev in PlayerInput.all_devices():
		var dono := _de(dev)
		if dono == null:
			if PlayerInput.dev_pressed(dev, "jump"):
				for f in lutadores:
					if f.dono == "":
						f.dono = dev
						Audio.play("menu_ok")
						break
		else:
			if PlayerInput.dev_pressed(dev, "back"):
				Audio.play("menu_voltar")
				get_tree().change_scene_to_file(MENU)
				return
			if PlayerInput.dev_pressed(dev, "start"):
				var i := (ArenaDados.BICHOS.find(dono.bicho) + 1) % ArenaDados.BICHOS.size()
				dono.configura(ArenaDados.BICHOS[i], dono.num, ctrl)
				Audio.play("menu_mover")
	var entradas: Array[Dictionary] = []
	for f in lutadores:
		entradas.append(entrada_de(f.dono))
	tick(entradas)

func _de(dev: String) -> ArenaLutador:
	for f in lutadores:
		if f.dono == dev:
			return f
	return null

func entrada_de(dev: String) -> Dictionary:
	if dev == "":
		return {}
	var x := int(PlayerInput.dev_held(dev, "right")) - int(PlayerInput.dev_held(dev, "left"))
	var y := int(PlayerInput.dev_held(dev, "down")) - int(PlayerInput.dev_held(dev, "up"))
	return {"x": x, "y": y, "pulo": PlayerInput.dev_pressed(dev, "jump"), "pulo_seg": PlayerInput.dev_held(dev, "jump"),
		"esquiva": PlayerInput.dev_pressed(dev, "dodge"), "baixo": PlayerInput.dev_pressed(dev, "down"),
		"leve": PlayerInput.dev_pressed(dev, "hammer"), "pesado": PlayerInput.dev_pressed(dev, "heavy"),
		"especial": PlayerInput.dev_pressed(dev, "item")}

## Um tick da arena com as entradas dadas (uma por lutador): movimento, empurrão, acertos, nocaute, câmera.
func tick(entradas: Array[Dictionary]) -> void:
	for i in lutadores.size():
		lutadores[i].passo(entradas[i] if i < entradas.size() else {}, mapa)
	_empurra()
	ArenaGolpes.resolve(lutadores)
	fx.passo()
	for f in lutadores:
		if f.fora(mapa):
			f.kos += 1
			f.renasce(Vector2(f.nasce.x, ArenaLutador.VOLTA_Y))
			f.protege = ArenaLutador.PROTEGE_VOLTA
	_camera()
	hud.queue_redraw()

## Caixa de empurrão (como na simulação): no chão, na mesma altura, mais perto que a soma das larguras → afasta
## aos poucos (empurra_vel px por tick, metade para cada). A esquiva atravessa.
func _empurra() -> void:
	var vel := ArenaDados.empurra_vel()
	for i in lutadores.size():
		for j in range(i + 1, lutadores.size()):
			var a := lutadores[i]
			var b := lutadores[j]
			if a.esp.get("atravessa", false) or b.esp.get("atravessa", false):
				continue
			if not (a.no_chao and b.no_chao) or a.esq_t > 0 or b.esq_t > 0 or a.congela > 0 or b.congela > 0 \
					or absf(a.position.y - b.position.y) > 1.0:
				continue
			var d := b.position.x - a.position.x
			var falta := a.largura_empurrao() + b.largura_empurrao() - absf(d)
			if falta > 0.0:
				var m := minf(falta, vel) / 2.0
				var sg := (1.0 if d > 0.0 else -1.0) if d != 0.0 else float(-a.face)
				a.position.x -= sg * m
				b.position.x += sg * m

## Câmera de jogo de luta de plataforma: enquadra todos (com margem), aproxima/afasta entre zoom_min e zoom_max.
func _camera(na_hora := false) -> void:
	var sv: Array = mapa.cam.get("sempre_ve", [-640, -620, 640, 120])
	var r := Rect2(float(sv[0]), float(sv[1]), float(sv[2]) - float(sv[0]), float(sv[3]) - float(sv[1]))
	for f in lutadores:
		if mapa.ko.has_point(f.position):
			r = r.expand(f.position + Vector2(0, -36))
	var margem := float(mapa.cam.get("margem", 220.0))
	r = r.grow(margem)
	r = r.grow_individual(0.0, 110.0, 0.0, 0.0)   # espaço para a faixa do HUD em cima
	var z := clampf(minf(1920.0 / r.size.x, 1080.0 / r.size.y), float(mapa.cam.get("zoom_min", 0.85)), float(mapa.cam.get("zoom_max", 1.35)))
	var alvo := r.get_center()
	cam.position = alvo if na_hora else cam.position.lerp(alvo, 0.12)
	cam.zoom = Vector2(z, z) if na_hora else cam.zoom.lerp(Vector2(z, z), 0.08)

# ---------------------------------------------------------------- textos e efeitos dos golpes (etapa 4)
func texto(p: Vector2, txt: String, cor_t: Color) -> void:
	fx.texto(p, txt, cor_t)

func fx_acerto(a: ArenaLutador, b: ArenaLutador, ponto: Vector2, g: Dictionary, d: float, pesado: bool) -> void:
	fx.acerto(ponto, Data.COLORS[a.num % Data.COLORS.size()], pesado)
	fx.texto(b.position + Vector2(0, -150), "%d%%" % roundi(b.dano), Color("#b3261e"), "dano%d" % b.num)

func fx_choque(meio: Vector2, pesado: bool) -> void:
	fx.choque(meio, pesado)

## Efeito próprio de um golpe (onda do Berro, faixa do Bando...): o dicionário fica vivo, o golpe pode mudá-lo.
func efeito(d: Dictionary) -> void:
	fx.itens.append(d)

func fx_onda(f: ArenaLutador) -> void:
	fx.onda(f.position, f.face)
