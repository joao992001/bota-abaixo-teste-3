## Autoload “App”: banco de cartas, configurações do usuário, áudio, salvamento e troca de telas.
extends Node

const CardDB := preload("res://core/card_db.gd")
const Style := preload("res://ui/style.gd")

const SETTINGS_PATH := "user://configuracoes.cfg"
const SAVE_PATH := "user://partida_salva.sav"
const SFX := ["card", "draw", "click", "coin", "loss", "debt", "contest", "reveal", "success", "failure", "victory"]

var db: CardDB
var theme: Theme
var settings := {"animations": true, "speed": 1.0, "vol_master": 0.8, "vol_music": 0.35, "vol_sfx": 0.8,
	"dev_mode": false, "pause_after_adventure": true}
var main: Node = null            # scenes/main.gd
var sfx_streams: Dictionary = {}
var sfx_players: Array = []
var music: AudioStreamPlayer


func _ready() -> void:
	db = CardDB.new()
	db.load_all()
	theme = Style.build_theme()
	load_settings()
	_setup_audio()


# ---------------------------------------------------------------- configurações

func load_settings() -> void:
	var cf := ConfigFile.new()
	if cf.load(SETTINGS_PATH) == OK:
		for k in settings.keys():
			settings[k] = cf.get_value("app", k, settings[k])
	apply_volumes()


func save_settings() -> void:
	var cf := ConfigFile.new()
	for k in settings.keys():
		cf.set_value("app", k, settings[k])
	cf.save(SETTINGS_PATH)
	apply_volumes()


func speed() -> float:
	return clampf(float(settings.speed), 0.25, 4.0)


func anim_time(base: float) -> float:
	if not settings.animations:
		return 0.0
	return base / speed()


# ---------------------------------------------------------------- áudio (sons sintetizados pelo projeto)

func _setup_audio() -> void:
	if AudioServer.get_bus_index("Music") < 0:
		AudioServer.add_bus()
		AudioServer.set_bus_name(AudioServer.bus_count - 1, "Music")
		AudioServer.add_bus()
		AudioServer.set_bus_name(AudioServer.bus_count - 1, "SFX")
	for n in SFX:
		var p := "res://assets/audio/%s.wav" % n
		if ResourceLoader.exists(p):
			sfx_streams[n] = load(p)
	for i in 4:
		var ap := AudioStreamPlayer.new()
		ap.bus = "SFX"
		add_child(ap)
		sfx_players.append(ap)
	music = AudioStreamPlayer.new()
	music.bus = "Music"
	add_child(music)
	var mp := "res://assets/audio/music_taverna.wav"
	if ResourceLoader.exists(mp):
		var st: AudioStreamWAV = load(mp)
		st.loop_mode = AudioStreamWAV.LOOP_FORWARD
		st.loop_begin = 0
		st.loop_end = int(st.get_length() * st.mix_rate)
		music.stream = st
	apply_volumes()


func apply_volumes() -> void:
	if AudioServer.get_bus_index("Music") < 0:
		return
	AudioServer.set_bus_volume_db(0, linear_to_db(max(0.0001, float(settings.vol_master))))
	AudioServer.set_bus_volume_db(AudioServer.get_bus_index("Music"), linear_to_db(max(0.0001, float(settings.vol_music))))
	AudioServer.set_bus_volume_db(AudioServer.get_bus_index("SFX"), linear_to_db(max(0.0001, float(settings.vol_sfx))))
	if music != null and music.stream != null:
		if float(settings.vol_music) > 0.01 and not music.playing:
			music.play()
		elif float(settings.vol_music) <= 0.01 and music.playing:
			music.stop()


func play(name: String) -> void:
	if not sfx_streams.has(name):
		return
	for ap in sfx_players:
		if not ap.playing:
			ap.stream = sfx_streams[name]
			ap.pitch_scale = randf_range(0.95, 1.05)
			ap.play()
			return


# ---------------------------------------------------------------- telas e salvamento

func goto(screen: String, params: Dictionary = {}) -> void:
	if main != null:
		main.show_screen(screen, params)


func has_save() -> bool:
	return FileAccess.file_exists(SAVE_PATH)


func write_save(meta: Dictionary, engine_text: String) -> void:
	var f := FileAccess.open(SAVE_PATH, FileAccess.WRITE)
	if f == null:
		return
	f.store_string(var_to_str({"meta": meta, "engine": engine_text}))
	f.close()


func read_save() -> Dictionary:
	var f := FileAccess.open(SAVE_PATH, FileAccess.READ)
	if f == null:
		return {}
	var v: Variant = str_to_var(f.get_as_text())
	return v if v is Dictionary else {}


func delete_save() -> void:
	if has_save():
		DirAccess.remove_absolute(SAVE_PATH)
