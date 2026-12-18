class_name ArenaEfeitos
extends Node2D
## Textos e efeitos dos golpes na arena (etapa 4): estrela do acerto na cor de quem bateu, faísca do choque,
## poeira da onda do Pilão e textos curtos ("recarregando", "quica!", o dano). Tudo dura poucos ticks.

const Kit := preload("res://ui/kit.gd")
const INK := Color("#2a1a2e")
const AGUA := Color("#86d6e8")
const AGUA_D := Color("#4aa9c6")
const AGUA_L := Color("#d6f4fa")
const CREME := Color("#fffaf0")
var itens: Array = []        # {tipo, p, t, dur, ...}
# ---- rastro do golpe (plano_jogabilidade J1; bíblia §8 / estudo §3): a ponta das caixas ativas de cada golpe vira uma
# faixa de giz na cor do jogador com miolo creme, que some em rastro_ticks (data/golpes.json). Kit fica de fora (tem o
# próprio efeito). Só desenho: não muda a simulação.
var _rastro := {}            # "num|golpe_n" → {"cor": Color, "pts": [[Vector2, tick]]}
var _rt := 0
var rastro_pontos := 0       # quantos pontos de rastro já foram gravados (autoteste)

func rastros(lutadores: Array) -> void:
	_rt += 1
	for f in lutadores:
		if f.rig != null and f.rig.visible:    # a capivara em partes desenha o próprio borrão (capivara_rig.gd)
			continue
		var cx: Array = f.caixas_mundo()
		if cx.is_empty() and not f.esp.is_empty() and f.golpes.get(String(f.esp["golpe"]), {}).get("tipo", "") == "mov":
			cx = f.esp_hbs
		if cx.is_empty():
			continue
		var meio: Vector2 = f.position + Vector2(0, -36)
		var ponta := Vector2.ZERO
		var dist := -1.0
		for c in cx:
			var r: Rect2 = c[0]
			var p := r.get_center()
			if p.distance_to(meio) > dist:
				dist = p.distance_to(meio)
				ponta = p
		var k := "%d|%d" % [f.num, f.golpe_n]
		if not _rastro.has(k):
			_rastro[k] = {"cor": Data.COLORS[f.num % Data.COLORS.size()], "pts": []}
		_rastro[k]["pts"].append([ponta, _rt])
		rastro_pontos += 1
	var vida := int(Data.golpes.get("rastro_ticks", 10))
	for k in _rastro.keys():
		var pts: Array = _rastro[k]["pts"]
		_rastro[k]["pts"] = pts.filter(func(q): return _rt - int(q[1]) < vida)
		if _rastro[k]["pts"].is_empty():
			_rastro.erase(k)

func _desenha_rastros() -> void:
	var vida := float(Data.golpes.get("rastro_ticks", 10))
	var w := float(Data.ctrl.get("impacto", {}).get("rastro_px", 14.0))
	for k in _rastro:
		var pts: Array = _rastro[k]["pts"]
		var cor: Color = _rastro[k]["cor"]
		for i in range(1, pts.size()):
			var p0: Vector2 = pts[i - 1][0]
			var p1: Vector2 = pts[i][0]
			var vivo := 1.0 - float(_rt - int(pts[i][1])) / vida
			if vivo <= 0.0:
				continue
			var lw := w * (0.35 + 0.65 * vivo)
			draw_line(p0, p1, Color(cor, 0.85 * vivo), lw, true)
			draw_circle(p1, lw / 2.0, Color(cor, 0.85 * vivo))
			draw_line(p0, p1, Color(CREME, 0.9 * vivo), lw * 0.4, true)

func passo() -> void:
	for it in itens:
		it["t"] += 1
		if it.get("acaba", false) and not it.has("t_fim"):     # a faixa do Bando: some em 8 ticks depois do fim
			it["t_fim"] = it["t"]
			it["dur"] = it["t"] + int(it.get("some_em", {"poca": 10, "lamina": 20, "jato": 12, "giro": 4, "zona": 1, "racha": 10}.get(it["tipo"], 8)))
	itens = itens.filter(func(it): return it["t"] < it["dur"])
	ArenaDados.redesenha(self)

func texto(p: Vector2, txt: String, cor: Color, chave := "") -> void:
	if chave != "":            # um texto por chave (o % de cada alvo): o novo substitui o anterior
		itens = itens.filter(func(it): return it.get("chave", "") != chave)
	itens.append({"tipo": "texto", "p": p, "t": 0, "dur": 40, "txt": txt, "cor": cor, "chave": chave})

func acerto(p: Vector2, cor: Color, pesado: bool) -> void:
	itens.append({"tipo": "estrela", "p": p, "t": 0, "dur": 14 if pesado else 9, "cor": cor, "r": 46.0 if pesado else 30.0})

## Balão de quadrinho com a palavra do golpe (design C, aprovado em 2026-12-14; coreografia encadeada 2026-12-17):
## borda irregular creme com sombra na cor de quem bateu, estrela amarela atrás, linhas de impacto e a palavra em
## tinta. Pula para o tamanho em 3 ticks e some nos últimos 4. face = para onde o golpe foi (o balão inclina para lá).
func balao(p: Vector2, cor: Color, txt: String, pesado: bool, face: int, quem: int) -> void:
	itens = itens.filter(func(it): return not (it["tipo"] == "balao" and int(it["quem"]) == quem))   # um por vez
	itens.append({"tipo": "balao", "p": p, "t": 0, "dur": 16 if pesado else 10, "cor": cor, "txt": txt,
		"r": 32.0 if pesado else 25.0, "face": face, "quem": quem, "s": int(absf(p.x) * 13.0 + absf(p.y) * 7.0) % 997})

func choque(p: Vector2, pesado: bool) -> void:
	itens.append({"tipo": "choque", "p": p, "t": 0, "dur": 16, "r": 60.0 if pesado else 40.0})

## Poeira de papel (esquiva da capivara: marreta fincada, pouso, derrapada): n bolinhas creme com sombra bege que
## crescem, sobem um pouco e andam para 'para' (1 direita, −1 esquerda, 0 os dois lados), sumindo em 12 ticks.
func poeira(p: Vector2, n: int, para: float) -> void:
	itens.append({"tipo": "poeira", "p": p, "t": 0, "dur": 12, "n": n, "para": para, "s": int(absf(p.x) * 7.0 + absf(p.y) * 3.0) % 97})

func onda(p: Vector2, face: int) -> void:
	itens.append({"tipo": "onda", "p": p, "t": 0, "dur": 18, "face": face})

## Fim gradual dos efeitos que duram o golpe todo (1 → 0 depois do "acaba").
func _some(it: Dictionary, n: float) -> float:
	return 1.0 if not it.has("t_fim") else maxf(0.0, 1.0 - float(it["t"] - it["t_fim"]) / n)

func _gotas(c: Vector2, seed_: int, n: int, idade: int, vmin: float, vmax: float, a0: float, a1: float, vida := 22) -> void:
	var rnd := RandomNumberGenerator.new()
	rnd.seed = seed_
	for i in n:
		var a := deg_to_rad(rnd.randf_range(a0, a1))
		var v := rnd.randf_range(vmin, vmax)
		var r := rnd.randf_range(1.8, 3.2) * (1.0 - 0.5 * idade / vida)
		var p := c + Vector2(cos(a) * v * idade, sin(a) * v * idade + 0.5 * 0.75 * idade * idade)
		if p.y > c.y + 1.0 or idade > vida:
			continue
		draw_circle(p, r + 1.0, AGUA_D)
		draw_circle(p, r, AGUA)

func _coluna(x: float, y: float, topo: float, larg: float) -> void:
	var pts := PackedVector2Array([Vector2(x - larg - 5.0, y + 2.0), Vector2(x - larg, y + topo * 0.5), Vector2(x - larg * 0.7, y + topo),
		Vector2(x, y + topo - 9.0), Vector2(x + larg * 0.7, y + topo), Vector2(x + larg, y + topo * 0.5), Vector2(x + larg + 5.0, y + 2.0)])
	draw_colored_polygon(pts, Color(AGUA, 0.93))
	draw_polyline(PackedVector2Array([Vector2(x - 5.0, y + topo + 8.0), Vector2(x - 7.0, y + topo * 0.5), Vector2(x - 4.0, y - 2.0)]), AGUA_L, 3.0)

func _agua(it: Dictionary) -> void:
	var idade: int = it["t"]
	if it.get("papel", false) and _agua_papel(it):     # Tchibum novo (2026-12-17): água em papel e giz
		return
	match it["tipo"]:
		"poca":
			var sc := minf(1.0, 0.35 + idade / 4.0) * _some(it, 10.0)
			var rx := 30.0 * sc
			var c := Vector2(it["x"], it["y"])
			draw_set_transform(c, 0.0, Vector2(1.0, 0.24))
			draw_circle(Vector2(0, 5), rx + 2.6, Data.COLORS[int(it["cor"]) % Data.COLORS.size()])
			draw_circle(Vector2(0, 3), rx, AGUA_D)
			draw_circle(Vector2.ZERO, rx * 0.9, AGUA)
			draw_set_transform(Vector2.ZERO)
			if it.get("bolhas", false) and not it.has("t_fim"):
				for i in 5:
					var bx := -24.0 + fmod(37.0 * (i + 1) + 13.0 * (idade / 2), 48.0)
					draw_arc(c + Vector2(bx, -4.0 - fmod(idade * 3.0 + i * 7.0, 22.0)), 2.0, 0, TAU, 10, AGUA_D, 1.3)
		"anel":
			var u := idade / 16.0
			draw_set_transform(it["p"] + Vector2(0, 0.5), 0.0, Vector2(1.0, (6.0 + 5.0 * u) / (26.0 + 26.0 * u)))
			draw_arc(Vector2.ZERO, 26.0 + 26.0 * u, 0, TAU, 32, Color(AGUA_D, 1.0 - u), 2.2 * (1.0 - u) * 4.0)
			draw_set_transform(Vector2.ZERO)
		"lamina":
			var op := _some(it, 20.0)
			var x0: float = minf(it["x0"], it["x1"])
			var x1: float = maxf(it["x0"], it["x1"])
			draw_rect(Rect2(x0, it["y"] - 3.0, x1 - x0, 5.0), Color(AGUA, 0.95 * op))
			var x := x0 + 10.0
			while x < x1 - 10.0:
				draw_line(Vector2(x, it["y"] - 1.2), Vector2(minf(x + 7.0, x1 - 10.0), it["y"] - 1.2), Color(AGUA_L, op), 1.2)
				x += 13.0
		"espirra":
			var fr: int = it.get("frente", 0)
			var a0 := -170.0 if fr == 0 else (-80.0 if fr > 0 else -160.0)
			var a1 := -10.0 if fr == 0 else (-20.0 if fr > 0 else -100.0)
			_gotas(it["p"], int(it["seed"]), int(it["n"]), idade, 4.0, 9.0, a0, a1)
		"coluna":
			var h := 126.0 * minf(1.0, (idade + 1) / 3.0) if idade < 7 else 126.0 * maxf(0.0, 1.0 - (idade - 7) / 9.0)
			if h > 4.0 and idade < 16:
				_coluna(it["p"].x, it["p"].y, -h, 18.0)
			_gotas(it["p"], int(it["seed"]), 16, idade, 5.0, 11.0, -165.0, -15.0)
		"jato":
			var topo: float = it["topo"]
			var larg := 16.0
			if it.has("t_fim"):
				var q := float(idade - int(it["t_fim"])) / 12.0
				topo *= (1.0 - q)
				larg *= (1.0 - 0.4 * q)
			_coluna(it["x"], it["y"], minf(-6.0, topo), larg)
			if idade < 30:
				_gotas(Vector2(it["x"], it["y"]), 7, 14, idade, 4.0, 8.0, -175.0, -5.0, 26)
		"giro":
			var f: Node2D = it["dono"]
			if not is_instance_valid(f):
				return
			for i in 3:
				var dy: float = [-10.0, -34.0, -58.0][i]
				var rx: float = [38.0, 42.0, 36.0][i]
				var c: Vector2 = f.position + Vector2(0, dy)
				draw_set_transform(c, 0.0, Vector2(1.0, 0.22))
				for j in 6:                                  # anel tracejado girando
					var a := float(j) / 6.0 * TAU + idade * 0.35 + i
					draw_arc(Vector2.ZERO, rx, a, a + 0.75, 8, Color(AGUA if sin(a + 0.4) > 0.0 else AGUA_D, 0.9), [4.0, 3.4, 2.8][i] * 4.0)
				draw_set_transform(Vector2.ZERO)
		"zona":
			if it.has("t_fim"):
				return
			var cor: Color = Data.COLORS[int(it["cor"]) % Data.COLORS.size()]
			var op := 0.7 + 0.3 * sin(idade * 0.9)
			var x0: float = it["x0"]
			var x1: float = it["x1"]
			var y: float = it["y"]
			draw_rect(Rect2(x0, y - 3.0, x1 - x0, 8.0), Color(CREME, 0.9 * op))
			var x := x0 + 4.0
			while x < x1:
				draw_colored_polygon(PackedVector2Array([Vector2(x, y - 3), Vector2(x + 6, y - 3), Vector2(x, y + 5), Vector2(x - 6, y + 5)]), Color(cor, op))
				x += 12.0
			draw_rect(Rect2(x0, y - 3.0, x1 - x0, 8.0), Color(cor, op), false, 1.6)
			for q in [0.3, 0.7]:
				var sx: float = x0 + (x1 - x0) * q
				var sy := y - 54.0 + 4.0 * sin(idade * 0.6)
				draw_line(Vector2(sx, sy), Vector2(sx, y - 16.0), Color(cor, op), 3.0)
				draw_colored_polygon(PackedVector2Array([Vector2(sx, y - 16.0), Vector2(sx - 4.4, y - 23.0), Vector2(sx + 4.4, y - 23.0)]), Color(cor, op))
		"racha":
			var op := 1.0 if idade < 40 else (60.0 - idade) / 20.0
			var rnd := RandomNumberGenerator.new()
			rnd.seed = int(it["seed"])
			var x := float(it["x0"]) + 4.0
			while x < float(it["x1"]):
				var y: float = it["y"]
				var p1 := Vector2(x + rnd.randf_range(-7, 7), y + 9.0)
				draw_polyline(PackedVector2Array([Vector2(x, y + 3.0), p1, p1 + Vector2(rnd.randf_range(-7, 7), 7.0)]), Color(INK, 0.7 * op), 2.0)
				x += 12.0
		"kabum":
			var s := minf(1.0, idade / 3.0) * (1.0 + 0.15 * maxf(0.0, 1.0 - idade / 6.0))
			var a := 1.0 if idade < 12 else (16.0 - idade) / 4.0
			var cor: Color = Data.COLORS[int(it["cor"]) % Data.COLORS.size()]
			draw_colored_polygon(_estrela(it["p"], 62.0 * s, 12, 0.1), Color(INK, a))
			draw_colored_polygon(_estrela(it["p"], 56.0 * s, 12, 0.1), Color(cor, a))
			draw_colored_polygon(_estrela(it["p"], 44.0 * s, 12, 0.1), Color(CREME, a))
			var f := ThemeDB.fallback_font
			draw_string_outline(f, it["p"] + Vector2(-90, 10.0 * s), "KABUM!", HORIZONTAL_ALIGNMENT_CENTER, 180, int(30 * s) + 1, 6, Color(CREME, a))
			draw_string(f, it["p"] + Vector2(-90, 10.0 * s), "KABUM!", HORIZONTAL_ALIGNMENT_CENTER, 180, int(30 * s) + 1, Color(INK, a))
		"lascas":
			var rnd := RandomNumberGenerator.new()
			rnd.seed = int(it["seed"])
			for i in 9:
				var vx := rnd.randf_range(-5, 5)
				var vy := rnd.randf_range(-11, -5)
				var ang := deg_to_rad(rnd.randf_range(0, 180) + idade * 25.0)
				var p: Vector2 = it["p"] + Vector2(vx * idade, vy * idade + 0.45 * idade * idade)
				if p.y > it["p"].y + 2.0:
					continue
				draw_set_transform(p, ang)
				draw_rect(Rect2(-5, -3, 10, 6), Color("#d9c7a6"))
				draw_rect(Rect2(-5, 1, 10, 2), Color("#a88f68"))
				draw_set_transform(Vector2.ZERO)
		"pof":
			var u := idade / 14.0
			for d in [[0, 0, 7], [9, -5, 5], [-8, -6, 5], [4, 8, 4]]:
				draw_circle(it["p"] + Vector2(d[0], d[1]) * (1.0 + 2.0 * u), d[2] * (1.0 + u), Color(CREME, 0.95 * (1.0 - u)))

const OURO := Color("#ffd84a")

# ---------------------------------------------------------------- água em papel e giz (design C)
# Especial 1, TCHIBUM (prancha aprovada em 2026-12-17: art/out/arena/tchibum_prancha.png, tchibum_capivara.py): a poça
# que abre e a esteira do nado, o anel de giz, a coroa do mergulho, a coluna d'água de papel e os pingos. Só os itens
# com "papel": true (os outros especiais continuam com a água antiga até serem refeitos).

## Recorte de papel: sombra de tinta deslocada, borda creme e o miolo na cor.
func _papel(pts: PackedVector2Array, cor: Color, a := 1.0, borda := 2.2) -> void:
	if pts.size() < 3:
		return
	var sh := PackedVector2Array()
	for q in pts:
		sh.append(q + Vector2(1.6, 2.2))
	draw_colored_polygon(sh, Color(INK, 0.2 * a))
	var ob := Geometry2D.offset_polygon(pts, borda)
	if not ob.is_empty():
		draw_colored_polygon(ob[0], Color(CREME, a))
	draw_colored_polygon(pts, Color(cor, a))

func _elipse(c: Vector2, rx: float, ry: float, n := 28) -> PackedVector2Array:
	var pts := PackedVector2Array()
	for i in n:
		var t := TAU * i / n
		pts.append(c + Vector2(cos(t) * rx, sin(t) * ry))
	return pts

func _giz(pts: PackedVector2Array, a: float, w := 2.2) -> void:
	draw_polyline(pts, Color(CREME, 0.95 * a), w, true)

func _curva(p0: Vector2, c: Vector2, p1: Vector2, n := 8) -> PackedVector2Array:
	var pts := PackedVector2Array()
	for i in n + 1:
		var u := float(i) / n
		pts.append(p0.lerp(c, u).lerp(c.lerp(p1, u), u))
	return pts

## Pingos de papel (gota azul com borda creme) voando de c.
func _gotas_papel(c: Vector2, seed_: int, n: int, idade: int, vmin: float, vmax: float, a0: float, a1: float, vida := 22) -> void:
	var rnd := RandomNumberGenerator.new()
	rnd.seed = seed_
	for i in n:
		var a := deg_to_rad(rnd.randf_range(a0, a1))
		var v := rnd.randf_range(vmin, vmax)
		var r := rnd.randf_range(2.2, 3.8) * (1.0 - 0.45 * idade / vida)
		var q := c + Vector2(cos(a) * v * idade, sin(a) * v * idade + 0.5 * 0.75 * idade * idade)
		if q.y > c.y + 1.0 or idade > vida:
			continue
		draw_circle(q + Vector2(0.8, 1.1), r + 1.3, Color(INK, 0.18))
		draw_circle(q, r + 1.3, CREME)
		draw_circle(q, r, AGUA)

## true = desenhou (tipo com versão de papel).
func _agua_papel(it: Dictionary) -> bool:
	var idade: int = it["t"]
	match it["tipo"]:
		"poca":                                    # abre em 3 ticks; borda na cor de quem fez; brilho de giz
			var sc := minf(1.0, 0.45 + 0.55 * (idade + 1) / 3.0) * _some(it, 10.0)
			var rx := 42.0 * sc
			if rx < 2.0:
				return true
			var ry := rx * 0.26
			var c := Vector2(it["x"], it["y"])
			draw_colored_polygon(_elipse(c + Vector2(0, 3.0), rx + 3.0, ry + 2.0), Data.COLORS[int(it["cor"]) % Data.COLORS.size()])
			_papel(_elipse(c + Vector2(0, 1.5), rx, ry), AGUA_D)
			draw_colored_polygon(_elipse(c, rx * 0.93, ry * 0.78), AGUA)
			_giz(_curva(c + Vector2(-0.6 * rx, -0.2 * ry), c + Vector2(-0.25 * rx, -0.62 * ry), c + Vector2(0.12 * rx, -0.34 * ry)), 0.9 * sc, 2.0)
			if it.get("ferve", false) and not it.has("t_fim"):     # Gêiser: a poça ferve (bolhas de giz subindo)
				for i in 7:
					var bx := c.x + (fmod(37.0 * (i + 1), 14.0) / 14.0 - 0.5) * 1.4 * rx
					var by := c.y - 4.0 - fmod(i * 7.0 + idade * 2.5, 22.0)
					var br := 2.2 + fmod(i * 1.7, 2.4)
					draw_arc(Vector2(bx, by), br, 0, TAU, 12, Color(CREME, 0.95), 1.8, true)
			if it.has("nada") and not it.has("t_fim"):          # esteira de quem nada escondida: arcos de giz + bolhas
				var sd := float(it["nada"])
				for i in 3:
					var x := c.x - sd * (16.0 + 15.0 * i)
					var h := 9.0 - 2.0 * i
					_giz(_curva(Vector2(x, c.y - 1.0), Vector2(x - sd * 6.0, c.y - h), Vector2(x - sd * 12.0, c.y - 1.0)),
						0.9 - 0.22 * i, 2.4 - 0.4 * i)
				for b in [[22.0, 16.0, 3.4], [34.0, 24.0, 2.6], [12.0, 28.0, 2.2]]:
					var by := c.y - fmod(float(b[1]) + idade * 1.5, 30.0)
					draw_arc(Vector2(c.x - sd * float(b[0]), by), float(b[2]), 0, TAU, 12, Color(CREME, 0.9), 1.7, true)
			return true
		"anel":                                    # anel de giz que abre na água
			var u := idade / 16.0
			var rx := 26.0 + 26.0 * u
			var pts := _elipse(it["p"] + Vector2(0, 0.5), rx, 6.0 + 5.0 * u, 36)
			pts.append(pts[0])
			_giz(pts, 1.0 - u, 2.4 * (1.0 - u) + 0.6)
			return true
		"lamina":                                  # Redemoinho: a lâmina d'água de papel rente ao chão + riscos de giz
			var op := _some(it, 20.0)
			var x0: float = minf(it["x0"], it["x1"])
			var x1: float = maxf(it["x0"], it["x1"])
			if x1 - x0 < 6.0 or op <= 0.0:
				return true
			var y: float = it["y"]
			var pts := PackedVector2Array()
			for i in 13:
				pts.append(Vector2(lerpf(x0, x1, i / 12.0), y + 1.0 - 3.5 * sin(PI * i / 12.0)))
			for i in range(12, -1, -1):
				pts.append(Vector2(lerpf(x0, x1, i / 12.0), y + 1.0 + 1.5 * sin(PI * i / 12.0)))
			_papel(pts, AGUA, op)
			var x := x0 + 12.0
			while x < x1 - 22.0:
				_giz(PackedVector2Array([Vector2(x, y - 1.0), Vector2(x + 12.0, y - 1.5)]), 0.85 * op, 2.0)
				x += 34.0
			return true
		"giro":                                    # Redemoinho: faixa oval de giz em volta da cintura, da cauda fina
			var f: Node2D = it["dono"]             # até a cabeça da marreta (grossa); metade 1 = a da câmera (na
			if not is_instance_valid(f) or not it.has("fi"):   # frente dela), −1 = a de longe (atrás, fx_atras)
				return true
			var u_: int = it.get("u", 0)
			var op := _some(it, 4.0) * (1.0 if u_ < 20 else maxf(0.25, 1.0 - 0.15 * (u_ - 19)))
			var fc := float(f.face)
			var c: Vector2 = f.position + Vector2(4.0 * fc, -40.0)
			var fi := float(it["fi"])
			var lado := int(it["metade"])
			var n := 28
			var pp := PackedVector2Array()
			var nn := PackedVector2Array()
			for j in n + 1:
				var th := deg_to_rad(fi - 288.0 * (1.0 - float(j) / n))
				pp.append(c + Vector2(58.0 * cos(th) * fc, 16.0 * sin(th)))
				nn.append(Vector2(-16.0 * cos(th), -58.0 * sin(th) * fc).normalized())
			for j in n:
				var thm := deg_to_rad(fi - 288.0 * (1.0 - (j + 0.5) / n))
				if (sin(thm) > 0.0) != (lado > 0):
					continue
				var q0 := float(j) / n
				var q1 := float(j + 1) / n
				var w0 := (2.0 + 9.0 * q0) / 2.0
				var w1 := (2.0 + 9.0 * q1) / 2.0
				var quad := PackedVector2Array([pp[j] + nn[j] * w0, pp[j + 1] + nn[j + 1] * w1, pp[j + 1] - nn[j + 1] * w1,
					pp[j] - nn[j] * w0])
				var sh := PackedVector2Array()
				for v in quad:
					sh.append(v + Vector2(0.0, 2.5))
				_quad(sh, Color(INK, 0.2 * q1 * op))          # em 2 triângulos: o pedaço pode sair torcido na curva
				_quad(quad, Color(CREME, (0.3 + 0.68 * q1) * op))
			return true
		"tontura":                                 # tonta depois do giro: espiral de giz em cima da cabeça
			var f: Node2D = it["dono"]
			if not is_instance_valid(f):
				return true
			var c: Vector2 = f.position + Vector2(6.0 * float(f.face), -100.0)
			var pts := PackedVector2Array()
			for i in 24:
				var tt := i * 0.25
				var ang := tt * 1.9 + idade * 0.5
				pts.append(c + Vector2((3.0 + 2.2 * tt) * cos(ang), (3.0 + 2.2 * tt) * sin(ang) * 0.45))
			var a := clampf(float(int(it["dur"]) - idade) / 3.0, 0.0, 1.0)
			var sh := PackedVector2Array()
			for v in pts:
				sh.append(v + Vector2(1.0, 1.5))
			draw_polyline(sh, Color(INK, 0.2 * a), 2.2, true)
			_giz(pts, a, 2.2)
			return true
		"espirra":
			var fr: int = it.get("frente", 0)
			var a0 := -170.0 if fr == 0 else (-80.0 if fr > 0 else -160.0)
			var a1 := -10.0 if fr == 0 else (-20.0 if fr > 0 else -100.0)
			_gotas_papel(it["p"], int(it["seed"]), int(it["n"]), idade, 4.0, 9.0, a0, a1)
			return true
		"coroa":                                   # a coroa do mergulho: pula em 2 ticks e afunda
			var c: Vector2 = it["p"]
			var cresce: float = [0.55, 1.0, 1.06][mini(idade, 2)]
			var hk := cresce * maxf(0.0, 1.0 - maxf(0.0, idade - 3.0) / 11.0)
			if hk > 0.05:
				var pts := PackedVector2Array([c + Vector2(-38.0 * cresce, 2.0)])
				for i in 10:
					var u := i / 9.0
					var y := -(22.0 + 16.0 * sin(PI * u)) * hk if i % 2 == 1 else -6.0 * hk
					pts.append(c + Vector2((u - 0.5) * 70.0 * cresce, y))
				pts.append(c + Vector2(38.0 * cresce, 2.0))
				_papel(pts, AGUA)
			_gotas_papel(c + Vector2(0, -24.0), int(it["seed"]), 10, idade, 4.0, 8.0, -160.0, -20.0)
			return true
		"coluna":                                  # coluna d'água de papel, da altura da caixa (efeitos antigos: 126)
			var h := 126.0 * minf(1.0, (idade + 1) / 3.0) if idade < 7 else 126.0 * maxf(0.0, 1.0 - (idade - 7) / 9.0)
			var b0: Vector2 = it["p"]
			var sd := float(int(it["seed"]) % 7)
			if h > 4.0 and idade < 16:
				var w0 := 60.0 if idade < 8 else 48.0
				var w1 := 44.0 if idade < 8 else 34.0
				var L := PackedVector2Array()
				var R := PackedVector2Array()
				for i in 11:
					var u := i / 10.0
					var y := b0.y - h * u
					var w := (w0 + (w1 - w0) * u) / 2.0 + 2.6 * sin(u * 9.0 + sd + idade * 0.7)
					L.append(Vector2(b0.x - w, y))
					R.append(Vector2(b0.x + w + 1.5 * sin(u * 7.0 + sd), y))
				var pts := L.duplicate()
				for i in range(R.size() - 1, -1, -1):
					pts.append(R[i])
				_papel(pts, AGUA)
				draw_colored_polygon(PackedVector2Array([b0 + Vector2(-w1 * 0.18, -h + 4.0), b0 + Vector2(-w0 * 0.2, 0.0),
					b0 + Vector2(w0 * 0.05, 0.0), b0 + Vector2(w1 * 0.02, -h + 4.0)]), Color(AGUA_L, 0.8))
				for j in 3:                                    # riscos de giz subindo
					var xx := b0.x + (j - 1) * w0 * 0.22
					var ya := b0.y - fmod(14.0 + j * 31.0 + idade * 9.0, maxf(20.0, h - 18.0)) - 4.0
					_giz(PackedVector2Array([Vector2(xx, ya), Vector2(xx + 1.0, ya - 18.0)]), 0.85, 2.0)
				var topo := b0.y - h
				for e in [[-w1 * 0.4, 2.0, 7.0], [0.0, -2.0, 8.5], [w1 * 0.42, 1.0, 6.5], [-w1 * 0.1, 4.0, 6.0]]:
					draw_circle(Vector2(b0.x + float(e[0]), topo + float(e[1])) + Vector2(1.2, 1.6), float(e[2]) + 1.6, Color(INK, 0.18))
					draw_circle(Vector2(b0.x + float(e[0]), topo + float(e[1])), float(e[2]) + 1.6, CREME)
					draw_circle(Vector2(b0.x + float(e[0]), topo + float(e[1])), float(e[2]), Color("#f4efe4"))
			_gotas_papel(b0 + Vector2(0, -minf(h, 120.0)), int(it["seed"]), 12, idade, 5.0, 10.0, -165.0, -15.0)
			return true
		"jato":                                    # Gêiser: o jato de papel; vai junto dos pés, depois afunda e quebra
			var b0 := Vector2(it["x"], it["y"])
			var topo: float = float(it["topo"]) + 4.0
			var w0 := 46.0
			var w1 := 34.0
			if it.has("t_fim"):
				var q := minf(1.0, float(idade - int(it["t_fim"])) / 12.0)
				topo *= (1.0 - q)
				w0 *= (1.0 - 0.4 * q)
				w1 *= (1.0 - 0.4 * q)
			if topo > -6.0:
				return true
			var sd := 5.0
			var yb := b0.y + topo * float(it.get("quebra", 0.0))       # a parte de baixo que já virou gotas
			var L := PackedVector2Array()
			var R := PackedVector2Array()
			for i in 11:
				var u := i / 10.0
				var y := lerpf(yb, b0.y + topo, u)
				var w := (w0 + (w1 - w0) * u) / 2.0 + 2.6 * sin(u * 9.0 + sd + idade * 0.7)
				L.append(Vector2(b0.x - w, y))
				R.append(Vector2(b0.x + w + 1.5 * sin(u * 7.0 + sd + idade * 0.5), y))
			var pts := L.duplicate()
			for i in range(R.size() - 1, -1, -1):
				pts.append(R[i])
			_papel(pts, AGUA)
			var yt := b0.y + topo
			draw_colored_polygon(PackedVector2Array([Vector2(b0.x - w1 * 0.18, yt + 4.0), Vector2(b0.x - w0 * 0.2, yb),
				Vector2(b0.x + w0 * 0.05, yb), Vector2(b0.x + w1 * 0.02, yt + 4.0)]), Color(AGUA_L, 0.8))
			for j in 3:                                    # riscos de giz subindo
				var xx := b0.x + (j - 1) * w0 * 0.22
				var ya := yb - fmod(14.0 + j * 31.0 + idade * 9.0, maxf(20.0, yb - yt - 18.0)) - 4.0
				_giz(PackedVector2Array([Vector2(xx, ya), Vector2(xx + 1.0, ya - 18.0)]), 0.85, 2.0)
			for e in [[-w1 * 0.4, 2.0, 7.0], [0.0, -2.0, 8.5], [w1 * 0.42, 1.0, 6.5], [-w1 * 0.1, 4.0, 6.0]]:
				var ec := Vector2(b0.x + float(e[0]), yt + float(e[1]))
				draw_circle(ec + Vector2(1.2, 1.6), float(e[2]) + 1.6, Color(INK, 0.18))
				draw_circle(ec, float(e[2]) + 1.6, CREME)
				draw_circle(ec, float(e[2]), Color("#f4efe4"))
			_respingo(Vector2(b0.x, yt), 50 + idade / 2, 8, 10.0, 30.0, -170.0, -10.0)
			if float(it.get("quebra", 0.0)) > 0.0:
				_respingo(Vector2(b0.x, yb - 10.0), 60 + idade / 2, 7, 4.0, 26.0, -120.0, -60.0)
			return true
		"espuma":                                  # Gêiser: a espuma nos pés dela enquanto vai em cima do jato
			var c: Vector2 = it["p"]
			var a := _some(it, 6.0)
			if a <= 0.0:
				return true
			for e in [[-14.0, 2.0, 7.0], [-4.0, 4.0, 8.5], [8.0, 3.0, 8.0], [16.0, 1.0, 6.0]]:
				var ec := c + Vector2(float(e[0]), float(e[1]))
				draw_circle(ec + Vector2(1.2, 1.6), float(e[2]) * a + 1.6, Color(INK, 0.18 * a))
				draw_circle(ec, float(e[2]) * a + 1.6, Color(CREME, a))
				draw_circle(ec, float(e[2]) * a, Color(Color("#f4efe4"), a))
			_respingo(c, 70 + idade / 2, 6, 12.0, 30.0, -200.0, 20.0)
			return true
		"riscos":                                  # Gêiser: subindo rápido, riscos de giz dos dois lados
			var f: Node2D = it["dono"]
			if not is_instance_valid(f):
				return true
			var a := clampf(float(int(it["dur"]) - idade) / 3.0, 0.0, 1.0)
			for r in [[-30.0, 0.0, 34.0], [-40.0, 18.0, 24.0], [30.0, 8.0, 30.0], [40.0, 26.0, 22.0]]:
				var p0: Vector2 = f.position + Vector2(float(r[0]), -40.0 + float(r[1]))
				_giz(PackedVector2Array([p0, p0 + Vector2(0.0, float(r[2]))]), 0.9 * a, 2.6)
			return true
		"zona":                                    # Marretão: a área de fita de obra (amarela com listras de tinta)
			if it.has("t_fim"):
				return true
			var fc := float(it.get("face", 1))
			var y: float = it["y"]
			var tras: float = it["x0"] if fc > 0 else it["x1"]
			var frente: float = it["x1"] if fc > 0 else it["x0"]
			var fim := lerpf(tras, frente, minf(1.0, (idade + 1) / 3.0))       # desenrola em 3 ticks
			var xa := minf(tras, fim)
			var xb := maxf(tras, fim)
			if xb - xa < 4.0:
				return true
			_papel(PackedVector2Array([Vector2(xa, y - 3.0), Vector2(xb, y - 3.0), Vector2(xb, y + 6.0), Vector2(xa, y + 6.0)]), OURO)
			var x := xa + 2.0
			while x < xb - 6.0:
				var x2 := minf(x + 13.0, xb)
				draw_colored_polygon(PackedVector2Array([Vector2(x, y + 6.0), Vector2(x + 6.0, y - 3.0), Vector2(x2, y - 3.0),
					Vector2(minf(x + 7.0, xb), y + 6.0)]), Color(INK, 0.85))
				x += 16.0
			if idade >= 2:                         # risco de giz na ponta da frente: até aqui
				_giz(PackedVector2Array([Vector2(frente + fc * 4.0, y - 14.0), Vector2(frente + fc * 4.0, y + 4.0)]), 0.95, 2.4)
			return true
		"tremor":                                  # Marretão: NÃO PARA! riscos de giz tremendo em volta da marreta
			var f: Node2D = it["dono"]
			if not is_instance_valid(f):
				return true
			var c: Vector2 = f.position + Vector2(it["off"])
			var sg := 1.0 if idade % 2 == 0 else -1.0
			for r in [[-46.0, -10.0, 100.0], [44.0, -6.0, 80.0], [-40.0, 22.0, 110.0], [40.0, 26.0, 70.0]]:
				var a := deg_to_rad(float(r[2]))
				var p0 := c + Vector2(float(r[0]) + sg * 1.5, float(r[1]))
				var d := Vector2(cos(a), sin(a)) * 6.0
				_giz(PackedVector2Array([p0, p0 + d, p0 + d + Vector2(-5.0 * cos(a + 1.0), 5.0), p0 + d * 2.0 + Vector2(-5.0 * cos(a + 1.0), 5.0)]), 0.9, 2.2)
			return true
		"racha":                                   # Marretão: o chão racha onde a marreta crava (riscos de tinta)
			var op := _some(it, 10.0)
			var cx: float = it["x"]
			var y: float = it["y"]
			var fc := float(it.get("face", 1))
			var rnd := RandomNumberGenerator.new()
			rnd.seed = 11
			for r in [[-170.0, 46.0], [-150.0, 30.0], [-20.0, 52.0], [-35.0, 34.0], [-95.0, 18.0]]:
				var a := deg_to_rad(float(r[0]))
				var l := float(r[1]) * minf(1.0, (idade + 1) / 2.0)
				var x1 := cx + fc * l * cos(a)
				var y1 := y + 6.0 - l * 0.12 * absf(sin(a))
				var mx := (cx + x1) / 2.0 + rnd.randf_range(-4.0, 4.0)
				draw_polyline(PackedVector2Array([Vector2(cx, y + 3.0), Vector2(mx, y + 4.0 + rnd.randf_range(-2.0, 2.0)),
					Vector2(x1, y1 + 2.0)]), Color(INK, 0.8 * op), 2.4, true)
			return true
		"lascas":                                  # Marretão: lascas de papel do chão voando do KABUM!
			var rnd := RandomNumberGenerator.new()
			rnd.seed = int(it["seed"])
			for i in 9:
				var vx := rnd.randf_range(-5.0, 5.0)
				var vy := rnd.randf_range(-11.0, -5.0)
				var ang := rnd.randf_range(0.0, PI) + idade * 0.4
				var sz := rnd.randf_range(3.5, 6.5)
				var q: Vector2 = it["p"] + Vector2(vx * idade, vy * idade + 0.45 * idade * idade)
				if q.y > it["p"].y + 2.0:
					continue
				var pts := PackedVector2Array()
				for v in [Vector2(-sz, -sz * 0.6), Vector2(sz * 0.8, -sz), Vector2(sz, sz * 0.5), Vector2(-sz * 0.6, sz)]:
					pts.append(q + v.rotated(ang))
				_papel(pts, Color("#d9c7a6"), 1.0, 1.4)
			return true
		"suor":                                    # Marretão presa: gotas de suor saindo da cabeça
			var f: Node2D = it["dono"]
			if not is_instance_valid(f):
				return true
			var fc := float(f.face)
			var c: Vector2 = f.position + Vector2(20.0 * fc, -80.0)
			var a := clampf(float(int(it["dur"]) - idade) / 4.0, 0.0, 1.0)
			for g in [[0.0, -1.2, 2.6], [1.0, -0.6, 2.2], [-0.8, -0.8, 2.0]]:
				var q := c + Vector2(float(g[0]) * fc * idade * 1.4, float(g[1]) * idade * 1.6 + 0.15 * idade * idade)
				draw_circle(q + Vector2(0.8, 1.0), float(g[2]) + 1.2, Color(INK, 0.18 * a))
				draw_circle(q, float(g[2]) + 1.2, Color(AGUA, a))
				draw_circle(q, float(g[2]), Color(Color.WHITE, a))
			return true
		"pof":                                     # Marretão: o pof da marreta desinchando, nuvenzinha de papel creme
			var u := idade / 14.0
			var a := 1.0 - 0.75 * u
			var c: Vector2 = it["p"]
			for d in [[-10.0, 2.0, 9.0], [2.0, -4.0, 11.0], [13.0, 3.0, 8.0], [0.0, 8.0, 8.0]]:
				var q := c + Vector2(float(d[0]), float(d[1])) * (1.0 + 0.6 * u)
				var r := float(d[2]) * (1.0 + 0.6 * u)
				draw_circle(q + Vector2(1.2, 1.6), r + 1.6, Color(INK, 0.18 * a))
				draw_circle(q, r + 1.6, Color(CREME, a))
				draw_circle(q, r, Color(Color("#f4efe4"), a))
			return true
	return false

## Gotas de papel paradas em volta de c (o respingo de um tick; o seed muda a cada 2 ticks).
func _respingo(c: Vector2, seed_: int, n: int, r0: float, r1: float, a0: float, a1: float) -> void:
	var rnd := RandomNumberGenerator.new()
	rnd.seed = seed_
	for i in n:
		var a := deg_to_rad(a0 + (a1 - a0) * (i + rnd.randf_range(0.15, 0.85)) / n)
		var q := c + Vector2(cos(a), sin(a)) * rnd.randf_range(r0, r1)
		var r := rnd.randf_range(2.0, 3.2)
		draw_circle(q + Vector2(0.8, 1.1), r + 1.3, Color(INK, 0.18))
		draw_circle(q, r + 1.3, CREME)
		draw_circle(q, r, AGUA)

func _estrela_irr(rnd: RandomNumberGenerator, n: int, r_out: float, r_in: float, giro: float) -> PackedVector2Array:
	var pts := PackedVector2Array()
	for i in 2 * n:
		var rr := r_out * rnd.randf_range(0.78, 1.18) if i % 2 == 0 else r_in * rnd.randf_range(0.85, 1.1)
		var a := deg_to_rad(i * 180.0 / n + giro + rnd.randf_range(-6.0, 6.0))
		pts.append(Vector2(cos(a), sin(a)) * rr)
	return pts

func _balao(it: Dictionary) -> void:
	var idade: int = it["t"]
	var sc: float = [0.55, 1.2, 1.06, 1.0][mini(idade, 3)]
	var a := clampf(float(int(it["dur"]) - idade) / 4.0, 0.0, 1.0)
	var R: float = float(it["r"]) * sc
	var cor: Color = it["cor"]
	var rnd := RandomNumberGenerator.new()
	rnd.seed = int(it["s"])
	var incl := deg_to_rad(-8.0 * float(it["face"]))
	var c: Vector2 = it["p"]
	for i in 14:                                   # linhas de impacto em volta
		var ang := deg_to_rad(i * 360.0 / 14.0 + rnd.randf_range(-8.0, 8.0))
		var r0 := R * 1.35
		var r1 := R * rnd.randf_range(1.7, 1.95)
		var d := Vector2(cos(ang) * 1.3, sin(ang))
		draw_line(c + d * r0, c + d * r1, Color(INK, 0.7 * a), 1.8, true)
	var bal := _estrela_irr(rnd, 12, R, R * 0.74, rnd.randf_range(0.0, 20.0))
	var est := _estrela_irr(rnd, 10, R * 1.3, R * 0.82, 0.0)
	draw_set_transform(c, incl, Vector2(1.3, 1.0))
	draw_colored_polygon(est, Color(OURO, a))
	draw_set_transform(c + Vector2(1.8, 2.2), incl, Vector2(1.3, 1.0))
	draw_colored_polygon(bal, Color(cor, a))
	draw_set_transform(c, incl, Vector2(1.3, 1.0))
	draw_colored_polygon(bal, Color(CREME, a))
	var fonte: Font = Kit.font()
	var tam := int(R * 0.56)
	var txt: String = it["txt"]
	draw_set_transform(c, incl)
	var w := fonte.get_string_size(txt, HORIZONTAL_ALIGNMENT_LEFT, -1, tam).x
	var base := Vector2(-w / 2.0, tam * 0.36)
	draw_string(fonte, base + Vector2(1.2, 1.4), txt, HORIZONTAL_ALIGNMENT_LEFT, -1, tam, Color(cor, a))
	draw_string(fonte, base, txt, HORIZONTAL_ALIGNMENT_LEFT, -1, tam, Color(INK, a))
	draw_set_transform(Vector2.ZERO)

func _estrela(c: Vector2, r: float, pontas: int, giro: float) -> PackedVector2Array:
	var pts := PackedVector2Array()
	for i in pontas * 2:
		var a := giro + PI * i / pontas
		pts.append(c + Vector2(cos(a), sin(a)) * (r if i % 2 == 0 else r * 0.45))
	return pts

func _draw() -> void:
	_desenha_rastros()
	var f := ThemeDB.fallback_font
	for it in itens:
		if int(it["t"]) < 0:
			continue
		var k: float = float(it["t"]) / float(it["dur"])
		var p: Vector2 = it.get("p", Vector2.ZERO)
		match it["tipo"]:
			"texto":
				var y := p + Vector2(-120, -30.0 * k)
				var a := 1.0 - k * k
				draw_string_outline(f, y, it["txt"], HORIZONTAL_ALIGNMENT_CENTER, 240, 26, 8, Color(CREME, a))
				draw_string(f, y, it["txt"], HORIZONTAL_ALIGNMENT_CENTER, 240, 26, Color(it["cor"], a))
			"balao":
				_balao(it)
			"estrela":
				var r: float = it["r"] * (0.6 + 0.6 * sqrt(k))
				var a := 1.0 - k
				draw_colored_polygon(_estrela(p, r + 6.0, 8, 0.2), Color(CREME, a))
				draw_colored_polygon(_estrela(p, r, 8, 0.2), Color(it["cor"], a))
				draw_colored_polygon(_estrela(p, r * 0.45, 8, 0.6), Color(INK, a))
			"choque":
				var r: float = it["r"] * (0.5 + k)
				var a := 1.0 - k
				for i in 10:
					var ang := TAU * i / 10.0 + 0.3
					var d := Vector2(cos(ang), sin(ang))
					draw_line(p + d * r * 0.4, p + d * r, Color(INK, a), 6.0)
					draw_line(p + d * r * 0.4, p + d * r, Color(CREME, a), 3.0)
			"poca", "anel", "lamina", "espirra", "coluna", "jato", "giro", "zona", "racha", "kabum", "lascas", "pof", "coroa", "tontura", "espuma", "riscos", "tremor", "suor":
				_agua(it)       # capivara: kit da água (kit_anim.py: fx_atras / fx_frente)
			"berro":      # ariranha: 3 arcos brancos saindo da boca (um lado ou os dois)
				var idade: int = it["t"]
				var lados: Array = [it["face"]] if it["lado"] else [1, -1]
				for sd in lados:
					for i in 3:
						var r := 16.0 + idade * 6.5 + i * 13.0
						var op := maxf(0.0, 0.95 - idade / 16.0 - i * 0.18)
						var a0 := 0.0 if sd > 0 else PI
						draw_arc(p + Vector2(1.2, 1.4), r, a0 - deg_to_rad(50), a0 + deg_to_rad(50), 16, Color(INK, op * 0.35), 0.8)
						draw_arc(p, r, a0 - deg_to_rad(50), a0 + deg_to_rad(50), 16, Color(CREME, op), 4.2 - i)
			"faixa":      # O Bando: faixa amarela no chão com setas, piscando enquanto a família corre
				var x0: float = minf(it["x0"], it["x1"])
				var x1: float = maxf(it["x0"], it["x1"])
				var op := 1.0 if (not it.has("t_fim") and (int(it["t"]) / 4) % 2 == 0) else 0.55
				if it.has("t_fim"):
					op *= maxf(0.0, 1.0 - float(it["t"] - it["t_fim"]) / 8.0)
				var y: float = it["y"] + 1.0
				draw_rect(Rect2(x0, y - 2.0, x1 - x0, 5.0), Color(Color("#f2c84b"), op))
				var sd: float = it["face"]
				var x := x0 + 4.0
				while x < x1 - 4.0:
					var b := x + (0.0 if sd > 0 else 5.0)
					draw_polyline(PackedVector2Array([Vector2(b, y - 2.0), Vector2(b + 5.0 * sd, y + 0.5), Vector2(b, y + 3.0)]), Color(INK, op), 1.4)
					x += 14.0
			"poeira":
				var u := sqrt(k)
				var n: int = it["n"]
				for i in n:
					var ai := float(i) * 2.399 + float(it["s"])
					var lado: float = it["para"] if absf(float(it["para"])) > 0.01 else (-1.0 if i % 2 == 0 else 1.0)
					var off := Vector2((float(i) - (n - 1) / 2.0) * 6.0 + lado * 40.0 * u * (0.6 + 0.4 * absf(sin(ai))),
						-4.0 - 12.0 * u * (0.4 + 0.6 * absf(cos(ai))))
					var r := (4.0 + 2.5 * absf(sin(ai * 1.7))) * (0.6 + 0.8 * u)
					var op := (1.0 - k) * (1.0 - k)
					draw_circle(p + off + Vector2(1.2, 1.5), r, Color(0.75, 0.68, 0.58, 0.5 * op))
					draw_circle(p + off, r, Color(CREME, 0.85 * op))
			"onda":
				var a := 1.0 - k
				for s in [-1, 1]:
					var x: float = p.x + s * (30.0 + 160.0 * k)
					draw_circle(Vector2(x, p.y - 10.0), 18.0 * (1.0 - k * 0.5), Color(0.75, 0.68, 0.58, a * 0.8))

## Quadrilátero em 2 triângulos (draw_primitive não triangula: um pedaço torcido não vira erro nem some).
func _quad(q: PackedVector2Array, c: Color) -> void:
	draw_primitive(PackedVector2Array([q[0], q[1], q[2]]), PackedColorArray([c, c, c]), PackedVector2Array())
	draw_primitive(PackedVector2Array([q[0], q[2], q[3]]), PackedColorArray([c, c, c]), PackedVector2Array())
