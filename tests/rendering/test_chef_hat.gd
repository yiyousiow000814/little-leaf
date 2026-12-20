extends SceneTree
const Cast = preload("res://scripts/rendering/live_cast.gd")
var cast = Cast.new()
var checks = 0
var failures = []

func check(ok, label):
	checks += 1
	if not ok and label not in failures:
		failures.append(label)
		printerr("FAIL ",label)

func _initialize():
	run.call_deferred()


func run():
	var art=preload("res://scripts/rendering/illustrated_cafe.gd").new()
	for role in ["chef","cashier","guest","waiter","cleaner"]:
		var rig=cast.acquire(root,1,role)
		var hats=rig.actor.find_children("Hat","MeshInstance3D",true,false)
		var visible=hats.filter(func(h):return h.visible)
		check(visible.size()==(1 if role=="chef" else 0),"hat only on the chef")
		if role=="chef" and visible.size()==1:
			var hat=visible[0]
			check(hat.get_aabb().has_volume(),"chef crown has depth")
			check(hat.get_parent()==rig.skeleton,"crown follows the rig")
			for view in 8:
				var yaw=view*TAU/8
				rig.apply("idle0",cast._sample("idle0",0)[1],yaw,view,0,false,0,[],false)
				check(hat.is_visible_in_tree() and hat.global_transform.is_finite(),"chef crown present in view "+str(view))
		rig.view.free()
	for mirror in [-1,1]:
		var pose={"mirror":mirror}
		var chef=art._character_bubble_anchor(0,true,false,pose,"chef")
		var cashier=art._character_bubble_anchor(0,true,false,pose,"cashier")
		check(chef.y<=cashier.y and chef.y<=-70.5,"thought bubble leaves clearance above crown")
	art.free()
	print("CHEF_HAT_TESTS checks=",checks," failures=",failures.size())
	quit(0 if failures.is_empty() else 1)
