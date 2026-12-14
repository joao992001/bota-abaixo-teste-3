## Executa todos os testes sem interface:
##   godot --headless --path . --script res://tests/run_tests.gd [-- filtro]
extends SceneTree

const FILES := [
	"res://tests/test_rules.gd",
	"res://tests/test_economy.gd",
	"res://tests/test_tricks.gd",
	"res://tests/test_complications.gd",
	"res://tests/test_interactions.gd",
	"res://tests/test_integrity.gd",
	"res://tests/test_bots.gd",
]


func _init() -> void:
	var filt := ""
	var args := OS.get_cmdline_user_args()
	if args.size() > 0:
		filt = args[0]
	var total := 0
	var failed := 0
	var checks := 0
	var t0 := Time.get_ticks_msec()
	for f in FILES:
		var scr: GDScript = load(f)
		if scr == null:
			print("ERRO ao carregar ", f)
			failed += 1
			continue
		for m in scr.get_script_method_list():
			var name: String = m.name
			if not name.begins_with("test_"):
				continue
			if filt != "" and name.find(filt) < 0 and f.find(filt) < 0:
				continue
			var inst = scr.new()
			total += 1
			inst.call(name)
			checks += inst.checks
			if inst.checks == 0:
				inst.failures.append("nenhuma verificação executada (erro de script?)")
			if inst.failures.is_empty():
				print("  PASS ", f.get_file(), "::", name)
			else:
				failed += 1
				print("  FAIL ", f.get_file(), "::", name)
				for x in inst.failures.slice(0, 8):
					print("       - ", x)
	print("\n%d testes, %d falharam, %d verificações, %.1f s" % [total, failed, checks, (Time.get_ticks_msec() - t0) / 1000.0])
	quit(1 if failed > 0 else 0)
