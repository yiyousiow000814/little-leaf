extends SceneTree
const DIR="res://terrain/leafcar/"
const Kit=preload("res://terrain/leafcar/kit.gd")

func frame(v:Vector3):
	return absf(v.x)>.59 and v.y>.61 and v.y<.94 and v.z>1.58

func _initialize():
	for tier in 3:
		var kit=Kit.new()
		var doc:=GLTFDocument.new()
		var state:=GLTFState.new()
		if doc.append_from_file(DIR+"source/车_"+["近","中","远"][tier]+".glb",state)!=OK:
			quit(1)
			return
		var scene=doc.generate_scene(state)
		var retired:=0
		for m in scene.find_children("*","MeshInstance3D",true,false):
			var k:=String(m.name)
			if k.begins_with("轮_"):continue
			assert(kit.joints.has(k))
			var a=m.mesh.surface_get_arrays(0)
			var v:PackedVector3Array=a[Mesh.ARRAY_VERTEX]
			var n:PackedVector3Array=a[Mesh.ARRAY_NORMAL]
			var colors:PackedColorArray=a[Mesh.ARRAY_COLOR]
			var uv:PackedVector2Array=a[Mesh.ARRAY_TEX_UV]
			var indices:PackedInt32Array=a[Mesh.ARRAY_INDEX]
			for j in range(0,indices.size(),3):
				var i:=indices[j]
				var part:=k
				if k=="车身":
					if roundi(uv[i].x)==1 and absf(colors[i].r-.047)<.001 and absf(v[i].x)>.7 and v[i].y>.755 and v[i].y<.95 and v[i].z>1.08 and v[i].z<1.27:continue
					if roundi(uv[i].x)==5 and uv[i].y<9.5:continue
					if roundi(uv[i].x)==1 and uv[i].y<.5 and frame(v[i]) and frame(v[indices[j+1]]) and frame(v[indices[j+2]]):
						retired+=1
						continue
					if absf(v[i].z)>1.63 and colors[i].r>.95 and colors[i].g>.91:continue
				if not k.begins_with("玻璃") and roundi(uv[i].x)==4 and absf(colors[i].r-.396)<.01:
					part="镜"+k
					kit.joints[part]=kit.joints[k]
				var st:=kit.surface(part)
				for l in 3:
					var at:=indices[j+l]
					st.set_normal(n[at])
					st.set_color(colors[at])
					st.set_uv(uv[at])
					var pos:=v[at]
					if k.begins_with("门_"):
						var origin:=kit.pivot(k)
						pos=preload("res://terrain/leafcar/trim.gd").fit(k,pos+origin)-origin
					st.add_vertex(pos)
		scene.free()
		for unit in ["wheels","trim","cabin","optics","motor"]:
			var path=DIR+unit+".gd"
			load(path).build(kit,tier)
		for side in [1.,-1.]:
			kit.box("车身",Vector3(0,.400,1.611 if side>0. else -1.622),Vector3(.443,.131,.082),"253636",3)
		var result:=ArrayMesh.new()
		var total:=0
		for part in kit.data:
			var st:SurfaceTool=kit.data[part]
			st.index()
			st.commit(result)
			var i=result.get_surface_count()-1
			result.surface_set_name(i,part)
			total+=result.surface_get_array_index_len(i)/3
		print("Baked ",tier," ",total,"  retired bezel ",retired," parts ",kit.data.keys())
		if ResourceSaver.save(result,DIR+"car%d.res"%tier,ResourceSaver.FLAG_COMPRESS)!=OK:
			quit(1)
			return
	quit()
