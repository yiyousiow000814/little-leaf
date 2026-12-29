extends "res://terrain/cape/main.gd"
## Same moving-door and room stream, separate surveyed locations and models.
# These IDs already have an exterior, furniture and a live doorway in
# the regional stream. Preserve the district version in the connected world.
const REGIONAL := ["13612","13617","9865","5813"]

func use_regional_homes():
	for key in REGIONAL:
		streams.erase(key)
		rooms.yards.erase(key+"_yard")
	rooms.rooms.index = rooms.rooms.index.filter(func(row):return not row[0] in REGIONAL)

func _init():
	region = "outland"
	folder = "res://terrain/outland/"
