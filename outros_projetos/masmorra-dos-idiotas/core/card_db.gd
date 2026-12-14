## Banco de cartas: lê data/*.json (fonte única de verdade) e monta os modelos e as instâncias.
extends RefCounted

const ATTR_NAMES := {"ARM": "Arma", "DEF": "Defesa", "FOR": "Força", "AGI": "Agilidade",
	"MAG": "Magia", "FER": "Ferramenta", "INT": "Intimidação", "COR": "Coragem"}
const CATEGORY_NAMES := {"mission": "Missão", "resource": "Recurso", "trick": "Truque",
	"complication": "Complicação", "treasure": "Tesouro"}

var missions: Dictionary = {}        # id -> modelo
var mission_order: Array = []
var models: Dictionary = {}          # id de modelo de Ação (R/T/C) -> modelo com "category"
var resource_ids: Array = []
var trick_ids: Array = []
var complication_ids: Array = []
var treasure_distribution: Array = []
var base_config: Dictionary = {}
var bot_profiles: Dictionary = {}


static func load_json(path: String) -> Variant:
	var f := FileAccess.open(path, FileAccess.READ)
	if f == null:
		push_error("Não foi possível abrir " + path)
		return null
	var data: Variant = JSON.parse_string(f.get_as_text())
	if data == null:
		push_error("JSON inválido: " + path)
	return data


func load_all(dir: String = "res://data") -> void:
	var m: Dictionary = load_json(dir + "/missions.json")
	for mm in m["missions"]:
		var d: Dictionary = mm.duplicate(true)
		d["gain"] = int(d["gain"]); d["loss"] = int(d["loss"]); d["debt"] = int(d["debt"])
		d["category"] = "mission"
		missions[d["id"]] = d
		mission_order.append(d["id"])
	var r: Dictionary = load_json(dir + "/resources.json")
	for rr in r["resources"]:
		var d: Dictionary = rr.duplicate(true)
		d["category"] = "resource"; d["copies"] = int(d["copies"])
		d["text"] = "Recurso de %s." % ATTR_NAMES[d["attribute"]]
		models[d["id"]] = d
		resource_ids.append(d["id"])
	var t: Dictionary = load_json(dir + "/tricks.json")
	for tt in t["tricks"]:
		var d: Dictionary = tt.duplicate(true)
		d["category"] = "trick"; d["copies"] = int(d["copies"]); d["attribute"] = ""
		models[d["id"]] = d
		trick_ids.append(d["id"])
	var c: Dictionary = load_json(dir + "/complications.json")
	for cc in c["complications"]:
		var d: Dictionary = cc.duplicate(true)
		d["category"] = "complication"; d["copies"] = int(d["copies"]); d["attribute"] = ""
		models[d["id"]] = d
		complication_ids.append(d["id"])
	var tr: Dictionary = load_json(dir + "/treasures.json")
	for e in tr["treasure_distribution"]:
		treasure_distribution.append({"value": int(e["value"]), "count": int(e["count"])})
	base_config = load_json(dir + "/rules_config.json")
	for k in base_config.keys():
		if base_config[k] is float:
			base_config[k] = int(base_config[k])
	bot_profiles = load_json(dir + "/bot_profiles.json")


## Configuração efetiva = oficial + overrides (sem alterar o oficial).
func make_config(overrides: Dictionary = {}) -> Dictionary:
	var cfg: Dictionary = base_config.duplicate(true)
	for k in overrides.keys():
		var v: Variant = overrides[k]
		if v is float and float(int(v)) == v:
			v = int(v)
		cfg[k] = v
	cfg["official"] = overrides.is_empty()
	return cfg


func copies_of(model_id: String, cfg: Dictionary) -> int:
	if cfg.get("disabled_models", []).has(model_id):
		return 0
	var ov: Dictionary = cfg.get("copies_override", {})
	if ov.has(model_id):
		return int(ov[model_id])
	return int(models[model_id]["copies"])


## Lista de instâncias de Ação: [{uid, model, category}]
func build_action_instances(cfg: Dictionary) -> Array:
	var out: Array = []
	var n := 0
	for group in [resource_ids, trick_ids, complication_ids]:
		for mid in group:
			for i in copies_of(mid, cfg):
				n += 1
				out.append({"uid": "a%d" % n, "model": mid, "category": models[mid]["category"]})
	return out


func build_treasure_instances(cfg: Dictionary) -> Array:
	var dist: Array = treasure_distribution
	var ov: Array = cfg.get("treasure_distribution_override", [])
	if not ov.is_empty():
		dist = ov
	var out: Array = []
	var n := 0
	for e in dist:
		for i in int(e["count"]):
			n += 1
			out.append({"uid": "t%d" % n, "value": int(e["value"])})
	return out


func mission(mid: String, cfg: Dictionary = {}) -> Dictionary:
	var base: Dictionary = missions[mid]
	var ov: Dictionary = cfg.get("mission_overrides", {})
	if ov.has(mid):
		var d: Dictionary = base.duplicate(true)
		for k in ov[mid].keys():
			d[k] = ov[mid][k] if k == "attributes" else int(ov[mid][k])
		return d
	return base


func model(mid: String) -> Dictionary:
	return models.get(mid, {})


func expected_action_total(cfg: Dictionary) -> int:
	var total := 0
	for mid in models.keys():
		total += copies_of(mid, cfg)
	return total


func max_treasure_value(cfg: Dictionary) -> int:
	var mx := 0
	var dist: Array = treasure_distribution
	if not cfg.get("treasure_distribution_override", []).is_empty():
		dist = cfg["treasure_distribution_override"]
	for e in dist:
		mx = max(mx, int(e["value"]))
	return mx
