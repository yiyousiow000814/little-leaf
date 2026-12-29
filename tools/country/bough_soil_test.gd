extends SceneTree
## Run from repository root, --headless --path game --script ../tools/country/bough_soil_test.gd
const Tufts=preload("res://terrain/cover/tufts.gd")

func _initialize():
	call_deferred("run")

func run():
	var world=preload("res://terrain/world.tscn").instantiate()
	world.manual=true
	root.add_child(world)
	world.set_process(false)
	world.cam.position=Vector3(3070.,108.,3893.)
	world.update_lod(true)
	var plots=JSON.parse_string(FileAccess.get_file_as_string("res://terrain/elder/plots.json"))
	var samples:=0
	var gap:=INF
	for plot in plots:
		var polygon:=PackedVector2Array()
		for point in plot[2]:polygon.append(Vector2(point[0],point[1]))
		var bounds:=Rect2(polygon[0],Vector2.ZERO)
		for point in polygon:bounds=bounds.expand(point)
		for i in range(floori(bounds.position.x*4),ceili(bounds.end.x*4)):
			for j in range(floori(bounds.position.y*4),ceili(bounds.end.y*4)):
				var point:=Vector2(i*.25,j*.25)
				if not Geometry2D.is_point_in_polygon(point,polygon):continue
				var clearance:float=plot[1]-world.height_at(point.x,point.y)
				gap=minf(clearance,gap)
				samples+=1
	var tufts=world.cover.tufts
	var roots:=0
	var blocked:=0
	for cell:Vector2i in tufts.soil.tree_floors:
		var origin:Vector2i=tufts._page_origin(cell)
		var page=tufts.pages[origin]
		for tier in 3:
			var job:=Tufts.Patch.new()
			job.tier=tier
			job.mask=page[0]
			job.grow(tufts.soil,cell,cell-origin,page[1],page[2])
			for buf in job.buffers:
				for k in range(0,buf.size(),20):
					var pt:=Vector2(cell)+Vector2(buf[k+3],buf[k+11])
					roots+=1
					for poly in tufts.soil.tree_floors[cell]:
						if Geometry2D.is_point_in_polygon(pt,poly):blocked+=1
	print("SOIL plots=",plots.size()," samples=",samples," gap=",gap," roots=",roots," intrusions=",blocked)
	var ok:bool=plots.size()==17 and samples>0 and gap>.14 and roots>0 and blocked==0
	world.queue_free()
	await process_frame
	quit(0 if ok else 1)
