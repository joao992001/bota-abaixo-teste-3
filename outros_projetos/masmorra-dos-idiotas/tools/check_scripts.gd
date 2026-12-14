## Compila todos os .gd do projeto e lista erros:  godot --headless --path . --script res://tools/check_scripts.gd
extends SceneTree

func _init() -> void:
	var bad := 0
	for dir in ["res://core", "res://effects", "res://ai", "res://simulation", "res://scenes", "res://ui", "res://tests"]:
		var d := DirAccess.open(dir)
		if d == null:
			continue
		for f in _list(dir):
			var s: GDScript = load(f)
			if s == null or not s.can_instantiate():
				print("ERRO: ", f)
				bad += 1
	print("scripts com erro: ", bad)
	quit(1 if bad > 0 else 0)


func _list(dir: String) -> Array:
	var out: Array = []
	var d := DirAccess.open(dir)
	for f in d.get_files():
		if f.ends_with(".gd"):
			out.append(dir + "/" + f)
	for sub in d.get_directories():
		out += _list(dir + "/" + sub)
	return out
