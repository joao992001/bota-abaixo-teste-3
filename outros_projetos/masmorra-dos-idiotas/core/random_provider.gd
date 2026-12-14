## RNG determinístico (PCG32 da Godot) com estado salvável. Toda aleatoriedade do motor passa por aqui.
extends RefCounted

var _rng := RandomNumberGenerator.new()


func set_seed(seed_value: int) -> void:
	_rng.seed = seed_value


func get_state() -> int:
	return _rng.state


func set_state(st: int) -> void:
	_rng.state = st


func randi_range(a: int, b: int) -> int:
	return _rng.randi_range(a, b)


func randf() -> float:
	return _rng.randf()


func chance(p: float) -> bool:
	return _rng.randf() < p


func pick(arr: Array) -> Variant:
	if arr.is_empty():
		return null
	return arr[_rng.randi_range(0, arr.size() - 1)]


## Fisher–Yates determinístico (não usar Array.shuffle, que usa o RNG global).
func shuffle(arr: Array) -> void:
	for i in range(arr.size() - 1, 0, -1):
		var j := _rng.randi_range(0, i)
		var tmp: Variant = arr[i]
		arr[i] = arr[j]
		arr[j] = tmp


## Sorteia k elementos distintos sem alterar o array original.
func sample(arr: Array, k: int) -> Array:
	var copy := arr.duplicate()
	shuffle(copy)
	return copy.slice(0, min(k, copy.size()))
