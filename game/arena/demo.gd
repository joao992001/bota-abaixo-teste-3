class_name ArenaDemo
extends RefCounted
## Roteiro do vídeo de demonstração da arena (etapa 3): os 4 bichos correm, pulam, sobem no andaime e na viga, descem
## com ▼ e esquivam. Aqui só há botões apertados; o resto é o jogo de verdade (mesmo tick, mesma física, mesmo desenho).
## Gravar: xvfb-run -a godot --path game --resolution 1920x1080 --write-movie saida.avi --fixed-fps 60
##         res://arena/arena.tscn -- --arena-demo        (sem gravar, com posições no terminal: -- --arena-demo-log)

const DUR := 560
## Por jogador: [tick inicial, tick final, botões]. "x"/"y" valem o intervalo todo; "pulo" aperta no 1º tick e segura
## até o fim; "esquiva" aperta no 1º tick; "baixo" aperta ▼ no 1º tick.
const ROTEIRO := [
	[   # P1 capivara: nasce embaixo do andaime da esquerda
		[40, 58, {"pulo": true}], [80, 92, {"x": 1}], [92, 120, {"x": 1, "pulo": true}],
		[170, 171, {"esquiva": true, "x": 1}], [200, 214, {"x": -1}], [240, 241, {"baixo": true}],
		[300, 330, {"x": 1}], [330, 348, {"x": 1, "pulo": true}], [362, 376, {"x": 1, "pulo": true}],
		[420, 421, {"esquiva": true, "x": -1}], [470, 490, {"x": -1}]],
	[   # P2 ariranha: nasce embaixo do andaime da direita (2 pulos no ar = cambalhotas)
		[25, 45, {"x": -1}], [45, 62, {"x": -1, "pulo": true}], [72, 84, {"x": -1, "pulo": true}],
		[96, 108, {"pulo": true}], [150, 151, {"esquiva": true, "x": -1}], [190, 240, {"x": 1}],
		[240, 258, {"pulo": true}], [300, 301, {"baixo": true}], [340, 341, {"esquiva": true, "x": -1}],
		[400, 430, {"x": -1}]],
	[   # P3 tatu-bola: a esquiva dele vira bola e rola
		[50, 51, {"esquiva": true, "x": 1}], [100, 101, {"esquiva": true, "x": -1}], [140, 170, {"x": -1}],
		[170, 188, {"x": -1, "pulo": true}], [230, 250, {"x": 1}], [280, 298, {"pulo": true}],
		[310, 324, {"pulo": true}], [380, 381, {"esquiva": true, "x": 1}], [430, 450, {"x": 1}]],
	[   # P4 tamanduá: sobe no andaime da direita, passa para a viga e desce
		[30, 50, {"x": 1}], [50, 68, {"x": 1, "pulo": true}], [110, 124, {"x": -1}],
		[124, 150, {"x": -1, "pulo": true}], [200, 201, {"esquiva": true, "x": 1}], [250, 251, {"baixo": true}],
		[300, 330, {"x": -1}], [360, 361, {"esquiva": true, "x": 1}], [420, 440, {"x": 1}]],
]

static func entradas(t: int) -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	for r in ROTEIRO:
		var e := {}
		for item in r:
			if t < int(item[0]) or t >= int(item[1]):
				continue
			var b: Dictionary = item[2]
			for k in b:
				if k == "pulo":
					e["pulo"] = t == int(item[0])
					e["pulo_seg"] = true
				elif k == "esquiva" or k == "baixo":
					if t == int(item[0]):
						e[k] = true
						if k == "baixo":
							e["y"] = 1
				else:
					e[k] = b[k]
		out.append(e)
	return out
