class_name ArenaCena
extends RefCounted
## Toca uma CENA de um vídeo aprovado no jogo (data/arena_teste/rotas_<bicho>.json → cenas): quem entra, onde, e os
## botões em cada tick, como o roteiro dos vídeos (art/src/personagens/animatic.py: Cena.roteiro). Usada pelo
## autoteste (confere eventos e posições com o vídeo) e pela demonstração (-- --arena-demo=cenas, o vídeo do jogo).
## Golpes (leve, pesado, especial, super, solta) entram como no vídeo: o botão tenta por 8 ticks até entrar; andar e
## virar seguem o roteiro; pulo e esquiva entram pelos botões do jogo.

var c := {}
var fs: Array[ArenaLutador] = []
var nomes := []
var anda := {}
var segura := {}        # índice → ticks segurando PULAR
var feitas := {}
var tt := 0

static func prepara(arena: Node, todos: Array[ArenaLutador], cena: Dictionary, id: String) -> ArenaCena:
	var s := ArenaCena.new()
	s.c = cena
	for i in cena["lutadores"].size():
		var li: Dictionary = cena["lutadores"][i]
		var f := todos[i]
		f.configura(String(li.get("bicho", id)), i, arena.ctrl)
		f.renasce(Vector2(float(li["x"]), float(li["y"])))
		f.face = int(li["face"])
		f.dano = float(li["pct"])
		f.barra = float(li.get("barra", 0.0))
		f.protege = 0
		f.no_chao = true
		f.visible = true
		s.nomes.append(li["nome"])
		s.fs.append(f)
	for i in range(cena["lutadores"].size(), todos.size()):
		todos[i].visible = false
		todos[i].position = Vector2(0, 5000)
	arena.lutadores = s.fs
	ArenaGolpes.t = 0
	ArenaGolpes.eventos = []
	return s

func acabou() -> bool:
	return tt >= int(c["dur"])

func passo(arena: Node) -> void:
	var ent: Array[Dictionary] = []
	for f in fs:
		ent.append({"x": int(anda.get(f.num, 0))})
	for rb in c["roteiro"]:
		var t0 := int(rb[0])
		var k := "%d|%s|%s|%s" % [t0, rb[1], rb[2], rb[3]]
		if not (t0 <= tt and tt < t0 + 8) or feitas.has(k):
			continue
		var i: int = nomes.find(rb[1])
		var f: ArenaLutador = fs[i]
		var tipo := String(rb[2])
		if tipo in ["leve", "pesado", "especial", "super", "solta"]:
			var tinha := f.golpe
			var gt0 := f.gt
			var uid0: int = f.esp.get("uid", -1)
			var dr := "" if rb[3] == null or String(rb[3]) == "frente" else String(rb[3])
			if f.tenta_golpe(tipo, dr):
				feitas[k] = true
				if tipo in ["leve", "pesado"]:
					f.lancado = false
				if f.golpe != tinha or f.gt != gt0 or f.esp.get("uid", -1) != uid0:      # o roteiro do vídeo solta a direção ao começar um golpe
					anda[f.num] = 0
					ent[i]["x"] = 0
			continue
		if f.congela > 0 or f.travado > 0 or f.preso > 0 or f.semctrl > 0 or f.pouso > 0:
			continue
		feitas[k] = true
		match tipo:
			"anda":
				anda[f.num] = int(rb[3])
				ent[i]["x"] = int(rb[3])
			"vira":
				f.face = -f.face
			"pulo":
				ent[i]["pulo"] = true
				segura[i] = int(rb[3]) if rb[3] != null else 10
			"esquiva":
				var d: Vector2 = {"tras": Vector2(-1, 0), "frente": Vector2(1, 0), "cima": Vector2(0, -1), "baixo": Vector2(0, 1),
					"baixo-frente": Vector2(1, 1), "baixo-tras": Vector2(-1, 1), "cima-frente": Vector2(1, -1)}[String(rb[3])]
				ent[i]["esquiva"] = true
				ent[i]["x"] = int(d.x) * f.face
				ent[i]["y"] = int(d.y)
	var hold0 := []
	for i in fs.size():
		hold0.append(fs[i].pulo_hold)
		if segura.get(i, 0) > 0:
			ent[i]["pulo_seg"] = true
	arena.tick(ent)
	for i in fs.size():          # o vídeo segura PULAR por N ticks de subida, contados do tick em que pulou
		if segura.get(i, 0) > 0 and fs[i].pulo_hold != hold0[i]:
			segura[i] -= 1
	tt += 1
