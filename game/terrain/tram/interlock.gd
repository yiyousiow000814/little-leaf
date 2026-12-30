extends RefCounted
## Signalling only, with no movement, rolling stock or visual dependencies.
## Each side measures its own metres from the survey segment start.
## 552 continues into 553. Do not truncate a protected section at a file seam.
var sections: Dictionary
var owners := {}
var waiting := {}
const HALF_LENGTH := 7.

func _init():
	sections = JSON.parse_string(FileAccess.get_file_as_string("res://terrain/tram/bends.json"))
	for key in sections:
		waiting[int(key)] = []

func allow(segment: int, side: int, vehicle: int, previous: float, proposed: float) -> bool:
	if not sections.has(str(segment)) or side < 0 or side > 1:
		return false
	var limits: Array = sections[str(segment)][side]
	var start: float = limits[0] - HALF_LENGTH
	var end: float = limits[1] + HALF_LENGTH
	var queue: Array = waiting[segment]
	var reaches := maxf(previous, proposed) >= start and minf(previous, proposed) <= end
	if owners.get(segment) == vehicle:
		# Neither stopping nor reversing frees the section before the tail exits.
		if proposed < start or proposed > end:
			owners.erase(segment)
		return true
	if not reaches:
		queue.erase(vehicle)
		return true
	if not queue.has(vehicle):
		queue.append(vehicle)
	if owners.has(segment) or queue.front() != vehicle:
		return false
	queue.pop_front()
	if proposed >= start and proposed <= end:
		owners[segment] = vehicle
	return true

func withdraw(segment: int, vehicle: int) -> void:
	# Cancellation is for waiting traffic only.
	if waiting.has(segment):
		waiting[segment].erase(vehicle)
