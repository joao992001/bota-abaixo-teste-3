## Raiz do aplicativo: fundo, margens da área segura e troca de telas.
extends Control

const Style := preload("res://ui/style.gd")
const SCREENS := {
	"menu": "res://scenes/main_menu/main_menu.gd",
	"setup": "res://scenes/setup/setup.gd",
	"match": "res://scenes/match/match.gd",
	"library": "res://scenes/card_library/card_library.gd",
	"results": "res://scenes/results/results.gd",
	"lab": "res://scenes/laboratory/laboratory.gd",
	"rules": "res://scenes/rules/how_to_play.gd",
	"settings": "res://scenes/settings/settings.gd",
}

var holder: MarginContainer
var current: Control = null
var current_name := ""


func _ready() -> void:
	theme = App.theme
	set_anchors_preset(Control.PRESET_FULL_RECT)
	var bg := preload("res://ui/wood_background.gd").new()
	bg.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(bg)
	holder = MarginContainer.new()
	holder.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(holder)
	get_viewport().size_changed.connect(_apply_safe_area)
	_apply_safe_area()
	App.main = self
	get_tree().set_auto_accept_quit(true)
	get_tree().set_quit_on_go_back(false)
	var start := "menu"
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--screen="):
			start = a.substr(9)
	show_screen(start, {})
	if OS.get_cmdline_user_args().has("--ui-smoke"):
		add_child(load("res://tests/ui_smoke.gd").new())
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--ui-shots="):
			add_child(load("res://tests/ui_shots.gd").new())


func _apply_safe_area() -> void:
	# Retrato é a base (720×1280); em paisagem a base vira 1280×720 para o texto manter o tamanho.
	var ws := DisplayServer.window_get_size()
	var want := Vector2i(1280, 720) if ws.x > ws.y else Vector2i(720, 1280)
	if get_window().content_scale_size != want:
		get_window().content_scale_size = want
	var m := {"left": 16, "right": 16, "top": 16, "bottom": 16}
	var win := DisplayServer.window_get_size()
	var safe := DisplayServer.get_display_safe_area()
	var vp := get_viewport_rect().size
	if win.x > 0 and win.y > 0 and safe.size.x > 0 and OS.has_feature("mobile"):
		var sx := vp.x / float(win.x)
		var sy := vp.y / float(win.y)
		m.left += int(safe.position.x * sx)
		m.top += int(safe.position.y * sy)
		m.right += int(max(0, win.x - safe.end.x) * sx)
		m.bottom += int(max(0, win.y - safe.end.y) * sy)
	for k in m.keys():
		holder.add_theme_constant_override("margin_" + k, m[k])


func show_screen(name: String, params: Dictionary) -> void:
	if current != null:
		current.queue_free()
		current = null
	var scr: GDScript = load(SCREENS.get(name, SCREENS.menu))
	current = scr.new()
	current.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	current.size_flags_vertical = Control.SIZE_EXPAND_FILL
	current_name = name
	holder.add_child(current)
	if current.has_method("setup"):
		current.setup(params)


func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_GO_BACK_REQUEST:
		if current != null and current.has_method("on_back"):
			current.on_back()
		elif current_name != "menu":
			show_screen("menu", {})
		else:
			get_tree().quit()
