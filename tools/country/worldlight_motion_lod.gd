extends SceneTree
var layer
## Walk across the 160 m detail and 205 m release thresholds. Keep exactly
## one representation alive during loading, including rapid changes of direction.
var frames:=0
var fail:=0
func _initialize():
	call_deferred("visit")
func visit():
	layer=preload("res://terrain/places/main.gd").new()
	root.add_child(layer)
	for slug in ["star","wheat","leaf","coast","maple","oldcity"]:
		var region=layer.districts[slug]
		var k=region[1]
		while k < region[2] and (layer.cells[k][1]!=0 or not layer.cells[k][3]):k+=1
		if k==region[2]:
			fail+=1
			continue
		var box:AABB=layer.cells[k][0]
		var eye=box.get_center()
		var ready=false
		var switches=0
		var last=-1
		for distance in [260.,200.,159.,164.,158.,164.,200.,206.,202.,207.,182.,152.,178.,216.,155.]:
			eye.x=box.end.x+distance
			layer.focus(eye)
			var target=k if layer.wanted.has(k) else ~k
			var stable=false
			for i in 900:
				await process_frame
				frames+=1
				if layer.active.has(k) and layer.active.has(~k):fail+=1
				if ready and not (layer.active.has(k) or layer.active.has(~k)):fail+=1
				if layer.active.has(target):
					ready=true
					stable=true
					if last!=-1 and last!=target:switches+=1
					last=target
					break
			if not stable:fail+=1
		if switches!=5:fail+=1
		print("LOD ",slug," cell=",k," switches=",switches," errors=",fail)
	layer.queue_free()
	for i in 3:await process_frame
	print("LOD total ",frames," errors=",fail)
	quit(0 if fail==0 else 1)
