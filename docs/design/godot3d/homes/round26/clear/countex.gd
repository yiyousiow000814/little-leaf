extends SceneTree
var library=preload("res://terrain/places/lamp_meshes.gd").new()
var poses={}
func touching(geo,id,reference):
	var a=poses[id]
	var key=library.recipe(a)
	var basis=Basis(Vector3.UP,-float(a[4])).scaled(Vector3.ONE*float(a[5]))
	for part in 2:
		var verts=library.templates[key][part].get_faces()
		var f=Transform3D(basis,reference+(Vector3(a[7]-a[0],a[8]-a[1],a[9]-a[2]) if part else Vector3.ZERO))
		var v=f*verts
		for i in range(0,v.size(),3):
			for j in 3:
				var hit=geo.intersect_segment(v[i+j],v[i+(j+1)%3])
				if not hit.is_empty():
					if hit.position.y-reference.y<.13:continue
					return hit.position
	return null
func _initialize():
	call_deferred("go")
func go():
	var dir=OS.get_cmdline_user_args()[0]
	var game=preload("res://terrain/world.tscn").instantiate()
	game.manual=true
	root.add_child(game)
	game.set_process(false)
	library.read_library()
	var outer={}
	var f=FileAccess.open(dir+"/outer.csv",FileAccess.READ)
	f.get_csv_line()
	while f.get_position()<f.get_length():
		var r=f.get_csv_line()
		if r.size()<8:continue
		outer[r[0]]=r
	f=FileAccess.open(dir+"/height_old.csv",FileAccess.READ)
	f.get_csv_line()
	var pts={}
	while f.get_position()<f.get_length():
		var r=f.get_csv_line()
		if not r[0] in outer:continue
		pts[r[0]]=Vector3(float(r[1]),float(r[2]),float(r[3]))
	for id in pts:
		var t=pts[id]
		var a=outer[id]
		poses[id]=[t.x,t.y,t.z,1 if a[3]=="lantern" else 0,float(a[4]),float(a[5]),"outland",t.x+float(a[6]),t.y+float(a[7]),t.z+float(a[8])]
	var log=FileAccess.open(dir+"/exacthits.csv",FileAccess.WRITE)
	for key in ["outland","cape"]:
		var part=game.get_node(key)
		for uid in part.streams:
			var b=part.streams[uid][2]
			var area=Rect2(b[0],b[2],b[3]-b[0],b[5]-b[2]).grow(.4)
			var sel=[]
			for id in pts:
				var pt=pts[id]
				if area.has_point(Vector2(pt.x,pt.z)):sel.append(id)
			if sel.is_empty():continue
			var result=[]
			part.decode(part.streams[uid],[],result,part.folder)
			for group in result[0]:
				var geo=TriangleMesh.new()
				if not geo.create_from_faces(group[1][0]):continue
				for id in sel:
					var p=pts[id]
					var at=touching(geo,id,p)
					if at!=null:log.store_csv_line([id,key,str(uid),str(at.x),str(at.y),str(at.z),str(at.y-p.y)])
	log.close()
	game.queue_free()
	for i in 5:await process_frame
	quit()
