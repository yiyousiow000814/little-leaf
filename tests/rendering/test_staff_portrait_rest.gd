extends SceneTree
## Run before a cafe exists, then again after a complete live cast is built.
const Card = preload("res://scripts/rendering/cafe_staff_portrait.gd")
const Cast=preload("res://scripts/rendering/live_cast.gd")

var checks: int = 0
var failures: Array[String] = []

func check(ok: bool, message: String):
	checks += 1
	if not ok: failures.append(message)

func _initialize():
	var first=Card.portrait_rest()
	var library=Cast.new(false)
	var authored:Dictionary=library.clips.idle0[0][1]
	check(not first.is_empty() and first == authored, "Portrait must use the authored idle transforms.")
	check(first.is_read_only(), "The shared pose must be read-only.")
	check(is_same(first, Card.portrait_rest()), "Portraits must reuse the same value.")
	check(not is_same(first, authored), "The shared value must not alias a live clip.")
	for bone in first:
		check(typeof(first[bone]) == TYPE_TRANSFORM3D, "The shared pose must only contain transform values.")
	if first.has("Body") and authored.has("Body"):
		var original: Transform3D = first.Body
		var changed := original
		changed.origin += Vector3.RIGHT
		authored.Body = changed
		check(Card.portrait_rest().Body == original, "Editing a live clip must not change the shared pose.")
	else:
		check(false, "Missing the authored body transform.")
	print("STAFF_PORTRAIT_REST_RESULT ", JSON.stringify({"checks": checks, "failures": failures}))
	quit(0 if failures.is_empty() else 1)
