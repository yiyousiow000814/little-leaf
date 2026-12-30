extends "res://../tools/country/station_view.gd"
## Station street, second section. Use the connected world and the same settle
## and capture paths as section one. Filter with --only=17376,17647 or --views=door.
const WEST := [
	"17376","17374","17375","17373","17372","17370","17371","17646","17645",
	"17647","17400","17401","17404","17402","17403"
]
# All existing exterior lanterns, including the seven on section one.
const LANTERN := {
	"17652":2.45, "17651":2.45, "17656":.74, "17448":2.19, "17449":-.21,
	"17451":-.42, "17452":-.36, "17376":3.25, "17374":.75, "17375":-1.51,
	"17373":2.16, "17372":2.17, "17370":.99, "17645":.99, "17647":-1.4,
	"17401":-1.49, "17403":3.15,
}
const DETAILS := {
	"17376":["street","evening","west","corner"],
	"17374":["foot","kerb","crossing","signal","lamps","dusk"],
	"17375":["near","across"],
	"17402":["glazing"],
	"17370":["near"],
	"17373":["plaster","flank"],
	"17371":["dusk"],
	"17646":["steps"],
	"17645":["steps"],
	"17647":["street","evening","near","night"],
	"17400":["timber","east"],
	"17404":["dusk","across","signal","lamps"],
	"17403":["near"],
}

func view(id:String,key:String):
	# The opposite sides of the signal crossing, once at 14:00 and once at
	# 18:48. The north streetlamp at (8852.1,7109.5) is in the same frame.
	var times:={"signal":14.,"lamps":18.8,"pane":14.,"lit":18.8,"late":22.}
	if not times.has(key):
		await super.view(id,key)
		return
	var parts:=option("views").split(",",false)
	if parts.size() and not parts.has(key):return
	var at:=shot(id,key)
	world.sky.hour=times[key]
	var ready:bool=await prepare(at)
	for j in 18:await RenderingServer.frame_post_draw
	var image:=root.get_texture().get_image()
	var tag:=id+"-"+key
	var err:=image.save_jpg(folder.path_join(tag+".jpg"),.975)
	report.scenes[tag]={"eye":str(at.origin),"look":str(-at.basis.z),"settled":ready,
		"hour":world.sky.hour,"size":str(image.get_size()),"saved":err==OK}
	if not ready or err!=OK:failures+=1
	print(tag," ",ready," ",image.get_size())

func shot(id:String,key:String,_t:=0.)->Transform3D:
	var x:float=shops[id].door
	var y:float=1.70-shops[id].drop
	match key:
		"front":
			return pose(id,Vector3(-.43 if id=="17372" else .16,y,3.34 if id=="17372" else 5.42),Vector3(.05,2.18,0.))
		"door":
			return pose(id,Vector3(x,y,2.88),Vector3(x*.36,1.44,-.18))
		"goods":
			if id=="17402":
				return pose(id,Vector3(-.29,1.69,-1.23),Vector3(-1.45,1.22,-2.62))
			if id in ["17645","17646"]:
				return pose(id,Vector3(x,1.69,-.70),Vector3(-x*.24,1.18,-2.84))
			return pose(id,Vector3(x,1.69,-1.31),Vector3(-x*.24,1.18,-2.94))
		"street","evening":
			return pose(id,Vector3(-3.9,y,3.9),Vector3(8.4,2.13,.7))
		"across":
			return pose(id,Vector3(-.45,y,24.45),Vector3(.12,3.82,.0))
		"steps":
			return pose(id,Vector3(x+1.37,y,3.05),Vector3(x,-.19,.54))
		"plaster":
			return pose(id,Vector3(2.00,y,.73),Vector3(2.1,1.51,0.))
		"timber":
			return pose(id,Vector3(.74,y,.81),Vector3(.55,1.23,0.))
		"glazing":
			return pose(id,Vector3(-1.2,y,.82),Vector3(-1.04,1.45,0.))
		"foot":
			return pose(id,Vector3(-.94,y,.79),Vector3(-1.29,-.03,.12))
		"kerb":
			return pose(id,Vector3(-.35,y,5.84),Vector3(.12,-.18,6.66))
		"corner":
			return pose(id,Vector3(-5.16,y,.67),Vector3(-4.80,1.90,-.02))
		"pane","lit","late":
			var px:float=LANTERN[id]
			var z:=1.67 if id!="17645" else 2.4
			return pose(id,Vector3(px-.51,y,z),Vector3(px-.16,2.05,.21))
		"signal","lamps":
			var eye:=Vector3(8841.69,61.25,7110.43) if id=="17374" else Vector3(8858.16,61.37,7128.44)
			var at:=Vector3(8847.43,62.42,7109.73) if id=="17374" else Vector3(8851.8,61.98,7125.8)
			return Transform3D(Basis.IDENTITY,eye).looking_at(at,Vector3.UP)
		"crossing":
			return pose(id,Vector3(1.22,y,3.48),Vector3(3.01,.0,8.82))
		"flank":
			return pose(id,Vector3(-4.75,y,2.84),Vector3(-2.44,1.78,-1.45))
		"west":
			return pose(id,Vector3(-6.98,y,2.76),Vector3(-4.89,1.79,-1.58))
		"east":
			return pose(id,Vector3(-4.93,y,3.27),Vector3(-2.65,1.67,1.50))
		"near":
			match id:
				"17375":
					return pose(id,Vector3(1.67,1.70,-2.0),Vector3(1.81,1.63,-3.63))
				"17370":
					return pose(id,Vector3(.13,1.69,-1.72),Vector3(1.41,1.04,-2.22))
				"17647":
					return pose(id,Vector3(.05,1.69,-1.42),Vector3(.47,1.31,-2.52))
				"17403":
					return pose(id,Vector3(-.46,1.69,-2.05),Vector3(-.11,1.48,-3.1))
	push_error("Unrecognised shot "+id+"-"+key)
	failures+=1
	return Transform3D.IDENTITY

func run():
	var quality=root.get_node("Quality")
	if folder.is_empty() or DisplayServer.get_name()=="headless" or quality.preset()!=option("quality"):
		quit(2)
		return
	var data:Dictionary=JSON.parse_string(FileAccess.get_file_as_string(STREET))
	for h in data["房子"]:
		var id:=str(int(h["编号"]))
		if id not in WEST and not LANTERN.has(id):continue
		var r=h["往右"]
		var inside=h["往屋里"]
		var o=h["门面正中"]
		var axis:=Basis(Vector3(r[0],0.,r[1]).normalized(),Vector3.UP,-Vector3(inside[0],0.,inside[1]).normalized())
		var d:Dictionary=h["门"]
		var x:float=d["门轴"][0]+d["推开往哪边转"]*d["宽"]*.5
		shops[id]={"basis":Transform3D(axis,Vector3(o[0],h["地板海拔"],o[1])),"drop":h["门前人行道比地板低"],"door":x}
	if not shops.has_all(WEST) or not shops.has_all(LANTERN.keys()) or data["房子"].size()!=27:
		push_error("Missing station section two")
		quit(3)
		return
	DirAccess.make_dir_recursive_absolute(folder)
	Engine.max_fps=0
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	seed(765)
	world=load("res://terrain/world.tscn").instantiate()
	root.add_child(world)
	world.set_process(false)
	world.manual=true
	world.cam.near=.047
	world.cam.fov=67.
	world.sky.hour=14.
	world.sky.rate=0.
	report={"gpu":RenderingServer.get_video_adapter_name(),"engine":Engine.get_version_info().string,
		"renderer":RenderingServer.get_current_rendering_method(),"preset":quality.preset(),
		"viewport":str(root.size),"scale":root.scaling_3d_scale,"msaa":root.msaa_3d,"taa":root.use_taa,
		"representative":false,"source":FileAccess.get_sha256(STREET),"fov":world.cam.fov,"mode":"views","scenes":{}}
	var selected:=option("only").split(",",false)
	var order:=["17646","17647","17404"]
	for id in WEST:
		if id not in order:order.append(id)
	for id in LANTERN:
		if id not in order:order.append(id)
	for id in order:
		if selected.size()>0 and not selected.has(id):continue
		var keys:Array=["door","front","goods"]+DETAILS.get(id,[]) if id in WEST else []
		if LANTERN.has(id):
			keys.append_array(["pane","lit","late"])
		for key in keys:
			await view(id,key)
	report["failures"]=failures
	var fp:=FileAccess.open(folder.path_join("samples.json"),FileAccess.WRITE)
	fp.store_line(JSON.stringify(report,"  "))
	fp.close()
	world.queue_free()
	for i in 5:await process_frame
	quit(0 if failures==0 and not report.scenes.is_empty() else 1)
