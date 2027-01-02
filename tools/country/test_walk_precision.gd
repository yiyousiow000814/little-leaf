extends SceneTree
## Isolate precision at real map scales. Gameplay still calls advance for
## each component and cannot convert rejected motion into free distance.
class FlatWalk extends "res://terrain/footpath.gd":
	var stop_x:=INF
	func ground(_p:Vector3)->float:
		return 2.
	func barrier(p:Vector3)->bool:
		return p.x>stop_x

func _initialize():
	var w=FlatWalk.new(null)
	var origin:=Vector3(21821.311,2.,14297.366)
	w.foot=origin
	var unit:=Vector3(.4414,0.,.89731).normalized()*.00075
	var largest:=0.
	for i in 2400:
		var step:=unit if i<1200 else -unit
		w.move_step(step)
		var wanted:=unit*(i+1 if i<1200 else 2399-i)
		var actual:Vector3=(w.foot-origin)+w.remainder
		largest=maxf(largest,actual.distance_to(wanted))
		if largest>.000005 or w.remainder.length()>.0012:
			push_error("Walking precision exceeded at %s"%i)
			quit(1)
			return
	w.stop_x=origin.x
	for i in 50:
		w.move_step(Vector3(.026,0.,.012))
	if w.foot.x>origin.x or w.remainder.x!=0. or absf(w.foot.z-origin.z-.6)>.001:
		push_error("Blocked axis drift")
		quit(1)
		return
	w.stop_x=INF
	w.move_step(Vector3(.001,0.,0.))
	if absf(w.foot.x-origin.x+w.remainder.x-.001)>.000001:
		push_error("Released motion jumped")
		quit(1)
		return
	print("Subpixel round trip and wall slide OK. Maximum error (m): ",largest)
	quit()
