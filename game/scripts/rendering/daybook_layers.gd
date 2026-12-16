extends RefCounted
## Scene-owned. Prepare during asset loading, not when a patron starts paying.
## The register owns the only pick surface. Effects below contain no body or actor.

const Frames = preload("res://scripts/rendering/asset_frames.gd")
const FX := "res://assets/effects/daybook/daybook-"
const EXCHANGE := "daybook_fx/exchange"
const EXCHANGE_SHA := "74f3d7baa70c821bbac5c2986b8609d049cebee745e5c5476901f6ae19aaef75"
const ENTRY_SHA := [
	"c4ead5ff85d14fc9dfb482fd7aae578af8ee090f523305e0736fbb24f120079d",
	"6d51b36d07e0f02c91408df7c0385b5d6efc84bda37d18418c278bdfc12fdddf",
	"63054599ba9d429dff7f38834e5dfd14037ed0fad77c152df23dbbaf8bdd61a5",
	"5b72d1084a1c2ee65a795a6684e1f2425a66a496f27fcb61c7e8c70d160200f4",
]
const SETTLEMENT_TICK := 96
const END_TICK := 482

var _bank := Frames.new()
var _facings := {}


func _append(path: String, digest: String, id: String) -> bool:
	if _bank.assets.has(id):
		return true
	if not FileAccess.file_exists(path) or FileAccess.get_sha256(path) != digest:
		return false
	var data = bytes_to_var(FileAccess.get_file_as_bytes(path))
	return data is Dictionary and _bank.load_pack(data) and _bank.assets.has(id)


func prepare(facing: int) -> bool:
	if _facings.has(facing):
		return true
	if facing < 0 or facing >= ENTRY_SHA.size():
		return false
	if not _append(FX + "exchange.frames", EXCHANGE_SHA, EXCHANGE):
		return false
	var key := "daybook_fx/entry/t%d" % facing
	if not _append(FX + "entry-t%d.frames" % facing, ENTRY_SHA[facing], key):
		return false
	var exchange = _bank.assets[EXCHANGE].directions[facing].exchange
	var tail = _bank.assets[key].directions[facing].entry
	if exchange.frames.size() * 2 != SETTLEMENT_TICK or tail.frames.size() * 2 != END_TICK - SETTLEMENT_TICK:
		return false
	# Index once. Never submit the transparent sentinel or expose a partial facing.
	var poses := []
	for clip in [exchange, tail]:
		for frame in clip.frames:
			var slots := {}
			for layer in frame:
				if layer.slot != "body":
					slots[layer.slot] = layer.cell
			slots.make_read_only()
			poses.append(slots)
	_facings[facing] = poses
	return true


## Source lookup only. A source flash is not permission to show a receipt.
func cells(facing: int, tick: int) -> Dictionary:
	if not _facings.has(facing) or tick < 0 or tick >= END_TICK:
		return {}
	return _facings[facing][tick >> 1]
