extends SceneTree
## Original connected-world camera. No replacement scene, mesh or lighting.
## See station_view.ps1. Screenshots and frame timing run in separate passes.
const STREET := "res://town/station/street.json"
# Door centre x in the combined street.json's local shop axes.
const DOOR := {
	"17655":1.26,"17654":1.09,"17653":-1.02,"17652":1.50,"17651":1.50,
	"17657":1.42,"17656":-.04,"17448":1.24,"17449":-1.33,"17450":1.38,
	"17451":-1.54,"17452":-1.48,
	"17376":2.3,"17374":-0.03,"17375":-2.29,"17373":1.21,"17372":1.22,"17370":0.04,"17371":2.42,"17646":-1.17,"17645":0.04,"17647":-2.18,"17400":-0.03,"17401":-2.27,"17404":-2.34,"17402":0.0,"17403":2.2
}
const ORDERS := ["17655","17654","17653","17652","17651","17452","17451","17450","17449","17448","17656","17657",
	"17376", "17374", "17375", "17373", "17372", "17370", "17371", "17646", "17645", "17647", "17400", "17401", "17404", "17402", "17403"]
const FPS := 60.
const LOW_REVIEW := ["17655-street","17452-street","17652-across","17449-across",
	"17652-front","17450-goods","17449-counter","17451-up"]
var world
var folder := OS.get_environment("CAFE_OUT")
var shops := {}
var report := {}
var failures := 0
var split_doors := false
var args := OS.get_cmdline_user_args()

func _initialize():
	call_deferred("run")

func option(key:String, fallback:String="")->String:
	for arg in args:
		if arg.begins_with("--"+key+"="):
			return arg.get_slice("=",1)
	return fallback

func pose(id:String,eye:Vector3,target:Vector3)->Transform3D:
	var basis:Transform3D=shops[id].basis
	return Transform3D(Basis.IDENTITY,basis*eye).looking_at(basis*target,Vector3.UP)

func shot(id:String,key:String,t:=0.)->Transform3D:
	var x:float=DOOR[id]
	var below:float=shops[id].drop
	var y:=1.61-below
	match key:
		"west":
			if id=="17652":
				return pose(id,Vector3(-5.35,y,2.26),Vector3(-3.62,2.36,-1.27))
			# 17657 abuts 17656 on the west. Show the joint from the street.
			return pose(id,Vector3(3.06,y,1.18),Vector3(3.25,1.88,0.))
		"east":
			return pose(id,Vector3(-3.95,y,2.34),Vector3(-3.20,1.94,-.82))
		"door":
			return pose(id,Vector3(x,1.70-below,2.88),Vector3(x*.44,1.49,0.))
		"plaster":
			return pose(id,Vector3(2.85,1.70-below,.78),Vector3(2.64,1.93,.0))
		"timber":
			return pose(id,Vector3(.48,1.70-below,.77),Vector3(.72,1.18,.0))
		"glazing":
			return pose(id,Vector3(-1.44,1.70-below,.76),Vector3(-.99,1.04,.0))
		"corner":
			return pose(id,Vector3(-3.68,1.70-below,.65),Vector3(-3.13,1.97,.0))
		"foot":
			return pose(id,Vector3(-2.54,1.70-below,.74),Vector3(-2.33,.02,.11))
		"kerb":
			return pose(id,Vector3(.38,1.70-below,4.80),Vector3(1.00,-.14,5.39))
		"near":
			match id:
				"17655":
					return pose(id,Vector3(-.83,1.67,-2.76),Vector3(-1.32,1.48,-3.75))
				"17449":
					return pose(id,Vector3(.20,1.67,-3.53),Vector3(.28,1.33,-4.7))
			return pose(id,Vector3(.91,1.67,-2.97),Vector3(1.34,1.28,-1.87))
		"evening":
			return shot(id,"street")
		"front":
			return pose(id,Vector3(.26,y,5.90),Vector3(0.,2.34,0.))
		"stone":
			return pose(id,Vector3(x*.36,y,2.67),Vector3(x*.82,.37,.26))
		"goods":
			return pose(id,Vector3(x,1.52,-.66),Vector3(-x*.52,1.20,-2.52))
		"counter":
			# From an open spot on the entrance aisle look back at the
			# actual counter, which lies below the view on entry.
			var retreat:=1.90 if id in ["17449","17656"] else 2.47
			var toward:float=1.22 if x<0. else -1.22
			return pose(id,Vector3(x,1.53,-retreat),Vector3(toward,1.06,-.58))
		"entrance":
			# 5.95 metres over 3.5 s, no stop on a threshold.
			var z:=lerpf(5.27,-.68,t)
			var face:=smoothstep(.55,.99,t)
			var altitude:=1.60-below*smoothstep(.04,1.35,z)
			return pose(id,Vector3(x,altitude,z),Vector3(lerpf(x*.44,-x*.52,face),lerpf(1.75,1.20,face),-2.52))
		"street":
			var lateral:=lerpf(-3.7,4.8,t)
			return pose(id,Vector3(lateral,y,3.76),Vector3(lateral+12.,2.46,-.88))
		"across":
			return pose(id,Vector3(-4.+3.4*t,y,19.8),Vector3(.4,3.74,0.))
		"stairs":
			if id=="17655":
				return pose(id,Vector3(-1.28,1.50,-4.55),Vector3(-1.31,1.18,-6.82))
			return pose(id,Vector3(1.69,1.50,-5.36),Vector3(1.77,1.24,-7.40))
		"up":
			return pose(id,Vector3(.28,4.77,-3.65),Vector3(-.5,4.46,-.76))
		"rear":
			if id=="17655":
				return pose(id,Vector3(.51,1.50,-6.48),Vector3(1.68,1.1,-7.77))
			return pose(id,Vector3(.54,1.49,-9.67),Vector3(-1.64,1.12,-10.77))
	push_error("Unknown station shot "+key)
	failures+=1
	return Transform3D.IDENTITY

func prepare(at:Transform3D):
	world.cam.transform=at
	world.update_lod(true)
	var places=world.get_node("places")
	for i in 720:
		world.atmosphere(4.)
		world.update_lod()
		await process_frame
		if i%15==14:
			places.focus(at.origin)
			# On the low screenshot pass allow 48 or more frames
			# for the door hold and closure. Timings always use >=90+18.
			var minimum:=30 if report.mode=="views" and report.preset=="low" else 90
			if i+1>=minimum and places.active.size()>=places.wanted.size() and world.cover.tufts.settled():
				return true
	return false

func view(id:String,key:String):
	var tag:=id+"-"+key
	if report.representative and tag not in LOW_REVIEW:return
	var parts:=option("views").split(",",false)
	if parts.size()>0 and not parts.has(key):return
	var times:={"sunlit":14.0,"evening":18.22,"dusk":18.8,"night":22.0}
	var at:=shot(id,("street" if id in ["17655","17452"] else "front") if key in ["sunlit","dusk","night"] else key)
	world.sky.hour=times.get(key,14.0)
	# Settle again for room, doorway and upper floor shots.
	var ready:bool=await prepare(at)
	for j in 18:
		await RenderingServer.frame_post_draw
	var image:=root.get_texture().get_image()
	var err:=image.save_jpg(folder.path_join(tag+".jpg"),.975)
	var facing:Vector3=-world.cam.global_basis.z
	report.scenes[tag]={"eye":str(at.origin),"look":str(facing),"settled":ready,
		"hour":world.sky.hour,"size":str(image.get_size()),"saved":err==OK}
	if not ready or err!=OK:failures+=1
	print(tag," ",ready," ",image.get_size())

func measure(id:String,key:String,n:int):
	var tag:=id+"-"+key
	var path:Array[Transform3D]=[]
	for i in n:
		path.append(shot(id,key,i/float(n-1)))
	var ready:bool=await prepare(path[0])
	if not ready:failures+=1
	for i in 18:await RenderingServer.frame_post_draw
	var port:=root.get_viewport_rid()
	var elapsed:=PackedInt64Array()
	var gpu:=PackedFloat32Array()
	var cpu:=PackedFloat32Array()
	var draws:=PackedInt32Array()
	var prim:=PackedInt32Array()
	var focused:=PackedByteArray()
	focused.resize(n)
	elapsed.resize(n)
	gpu.resize(n)
	cpu.resize(n)
	draws.resize(n)
	prim.resize(n)
	var start:=Time.get_ticks_usec()
	var last:=start
	for i in n:
		world.cam.transform=path[i]
		world.atmosphere(4.+i/FPS)
		world.update_lod()
		await RenderingServer.frame_post_draw
		var now:=Time.get_ticks_usec()
		elapsed[i]=now-last
		focused[i]=int(DisplayServer.window_is_focused())
		last=now
		gpu[i]=RenderingServer.viewport_get_measured_render_time_gpu(port)
		cpu[i]=RenderingServer.viewport_get_measured_render_time_cpu(port)
		draws[i]=RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME)
		prim[i]=RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME)
	var ordered:=elapsed.duplicate()
	ordered.sort()
	var stats:={"settled":ready,"n":n,"fps":n*1e6/(last-start),"p95_ms":ordered[ceili(n*.95)-1]*.001,
		"max_ms":ordered[-1]*.001,"worst":elapsed.find(ordered[-1]),"unfocused":focused.count(0),"memory":RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_VIDEO_MEM_USED)}
	report.scenes[tag]=stats
	# Freeze the samples before formatting, reporting or opening a file.
	for i in n:
		samples.append([tag,i,elapsed[i],gpu[i],cpu[i],draws[i],prim[i],focused[i],path[i].origin.x,path[i].origin.y,path[i].origin.z])
	print(tag," ",stats)

var samples: Array=[]

# Count the actual loaded geometry after timing. Inventory is LOD0, not
# the per-frame submission count and not a per-object GPU timer.
func inventory():
	var street=world.find_child("FirstBlock",true,false)
	if street==null:
		failures+=1
		push_error("Station not installed")
		return
	var fp:=FileAccess.open(folder.path_join("meshes.csv"),FileAccess.WRITE)
	fp.store_line("node,surfaces,triangles")
	for instance in street.find_children("*","MeshInstance3D",true,false):
		var mesh=instance.mesh
		if not mesh is ArrayMesh:continue
		var triangles:=0
		for s in mesh.get_surface_count():
			if mesh.surface_get_primitive_type(s)!=Mesh.PRIMITIVE_TRIANGLES:continue
			var idx:int=mesh.surface_get_array_index_len(s)
			triangles+=floori((idx if idx>0 else mesh.surface_get_array_len(s))/3.)
		fp.store_csv_line(PackedStringArray([str(street.get_path_to(instance)),str(mesh.get_surface_count()),str(triangles)]))
	fp.close()
	for id in ORDERS:
		for key in ["_goods","_front"]:
			if not street.has_node("shop_"+id+"/"+id+key):
				failures+=1
				push_error("Missing "+id+key)

		if split_doors:
			var shop=street.get_node("shop_"+id)
			var awning:bool=id in ["17448","17452","17653","17654","17375","17370","17371","17646","17403"]
			if (not shop.has_node("door/"+id+"_door") or not shop.has_node("door/"+id+"_doorglass")
					or shop.has_node(id+"_awning")!=awning):
				failures+=1
				push_error("Check detached door and awning on "+id)

func run():
	var quality=root.get_node("Quality")
	var mode:=option("mode","views")
	if folder.is_empty() or DisplayServer.get_name()=="headless" or mode not in ["views","frames","audit"]:
		quit(2)
		return
	var gpu:=RenderingServer.get_video_adapter_name()
	if (not option("adapter").is_empty() and not gpu.containsn(option("adapter"))) or quality.preset()!=option("quality"):
		push_error("Check adapter and quality: "+gpu+" "+quality.preset())
		quit(3)
		return
	folder=folder.path_join(quality.preset()).path_join(mode)
	DirAccess.make_dir_recursive_absolute(folder)
	Engine.max_fps=0
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	seed(765)
	var data:Dictionary=JSON.parse_string(FileAccess.get_file_as_string(STREET))
	split_doors=data["房子"][0].has("门")
	for item in data["房子"]:
		var id:=str(int(item["编号"]))
		var r=item["往右"]
		var inside=item["往屋里"]
		var origin=item["门面正中"]
		var axis:=Basis(Vector3(r[0],0.,r[1]).normalized(),Vector3.UP,-Vector3(inside[0],0.,inside[1]).normalized())
		shops[id]={"basis":Transform3D(axis,Vector3(origin[0],item["地板海拔"],origin[1])),"drop":item["门前人行道比地板低"]}
		if split_doors:
			var door:Dictionary=item["门"]
			var centre:float=door["门轴"][0]+door["推开往哪边转"]*door["宽"]*.5
			if absf(centre-DOOR[id])>.001:
				push_error("Entry camera no longer aligned at "+id)
				quit(4)
				return
	if shops.size()!=27 or not shops.has_all(ORDERS):
		push_error("Unexpected station shop list")
		quit(4)
		return
	world=load("res://terrain/world.tscn").instantiate()
	root.add_child(world)
	world.set_process(false)
	world.manual=true
	world.cam.near=.047
	world.cam.fov=67.
	world.sky.hour=14.
	world.sky.rate=0.
	if mode=="frames":RenderingServer.viewport_set_measure_render_time(root.get_viewport_rid(),true)
	report={"gpu":gpu,"cpu":OS.get_processor_name(),"engine":Engine.get_version_info().string,
		"driver":RenderingServer.get_current_rendering_driver_name(),"renderer":RenderingServer.get_current_rendering_method(),"preset":quality.preset(),
		"viewport":str(root.size),"scale":root.scaling_3d_scale,"msaa":root.msaa_3d,"taa":root.use_taa,
		"representative":mode=="views" and quality.preset()=="low" and option("representative")=="yes",
		"split_doors":split_doors,"source":FileAccess.get_sha256(STREET),"hour":14.,"fov":world.cam.fov,"mode":mode,"scenes":{}}
	print("Station ",report)
	var selected:=option("only").split(",",false)
	for id in ORDERS:
		if selected.size()>0 and not selected.has(id):continue
		if mode=="views" and option("views")!="":
			for variant in ["sunlit","dusk","night"]:await view(id,variant)
		if mode=="audit":
			await view(id,"door")
			if split_doors and id in ["17652","17656"]:await view(id,"west")
			if split_doors and id=="17656":await view(id,"east")
			if id=="17655":
				for key in ["plaster","timber","corner","foot","kerb","evening"]:await view(id,key)
			if id=="17654":await view(id,"glazing")
			if id in ["17655","17449","17451"]:await view(id,"near")
		elif mode=="frames":
			if id in ["17655","17452"]:await measure(id,"street",301)
			if id in ["17652","17449"]:await measure(id,"across",121)
			await measure(id,"entrance",211)
		else:
			if id in ["17655","17452"]:await view(id,"street")
			if id in ["17652","17449"]:await view(id,"across")
			for key in ["front","stone","goods","counter"]:await view(id,key)
			if id in ["17655","17451"]:
				for key in ["stairs","up","rear"]:await view(id,key)
	save_pass(mode)
	if mode=="views" and option("warm")=="17652":
		folder=folder.get_base_dir().path_join("warm")
		DirAccess.make_dir_recursive_absolute(folder)
		report["mode"]="warm"
		report["scenes"]={}
		report["warm_after"]="8 representative views" if report.representative else "all stationary views"
		RenderingServer.viewport_set_measure_render_time(root.get_viewport_rid(),true)
		await measure("17652","entrance",211)
		save_pass("warm")
	world.queue_free()
	for n in 5:await process_frame
	quit(0 if failures==0 and not report.scenes.is_empty() else 1)

func save_pass(mode:String):
	if mode in ["frames","warm"]:
		var fp:=FileAccess.open(folder.path_join("frames.csv"),FileAccess.WRITE)
		fp.store_line("take,frame,wall_us,viewport_gpu_ms,viewport_cpu_ms,draws,primitives,focused,eye_x,eye_y,eye_z")
		for row in samples:fp.store_csv_line(PackedStringArray(row.map(func(v):return str(v))))
		fp.close()
	inventory()
	report["failures"]=failures
	var output:=FileAccess.open(folder.path_join("samples.json"),FileAccess.WRITE)
	output.store_line(JSON.stringify(report,"  "))
	output.close()
