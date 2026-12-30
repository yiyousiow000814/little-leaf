extends SceneTree
const Car=preload("res://terrain/leafcar/vehicle.gd")

func _initialize():test.call_deferred()
func test():
	var c=Car.new()
	root.add_child(c)
	c.lamps_auto=false
	for tier in [2,1,0]:
		c.set_lod(tier)
		c.fade(1.)
		var count:=0
		for p in c.parts.values():count+=p.mesh.surface_get_array_index_len(0)/3
		print("LOD ",tier," triangles ",count)
		for j in 61:
			var t:=float(j)/60.
			c.openings=Vector4.ONE*t
			c.pose()
			for s in [-1.,1.]:
				var door:Node3D=c.parts["门_左" if s<0 else "门_右"]
				var pin:=door.transform*Vector3(.0783*s,0.,0.)
				assert(pin.distance_to(Vector3(.772*s,.90,-1.045))<.00001)
		c.openings=Vector4.ZERO
		c.drive(.84,.3)
		assert(c.parts["轮_前左"].basis.z.x!=0.)
		assert(c.parts["轮_后左"].basis.z.x==0.)
		c.drive(-.84,0.)
		for k in c.parts:
			if k.begins_with("轮_") or k.begins_with("钳_"):assert(c.parts[k].basis.is_equal_approx(Basis.IDENTITY))
		for j in 4:
			c.lamps=Vector4.ZERO
			c.lamps[j]=1.
			c.update_lights()
			assert(c.beams[0].visible==(tier==0 and j==0))
		print("hinges & controls ok")
	c.queue_free()
	await process_frame
	Car.catalogue.clear()
	quit()
