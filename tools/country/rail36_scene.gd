extends SceneTree
## Headless readback of post-stream meshes. Never writes to the game.
var host
var cells:={}
var folder:String
var out:FileAccess
var queue:=[]
var saved:=0
var samples:=0
var errors:=0
var streams:={}
var seen:={}
var checked_doors:={}
var unsupported:={}


# The headless renderer discards transforms set one by one and returns
# identity on readback. Observe transform call sites in this process only,
# preserving the original transform and renderer call. Nothing is saved.
var observed:=[]
func observe(source:String,call:String):
	var script:GDScript=load("res://terrain/"+source+".gd")
	var code:=script.source_code
	assert(code.contains(call))
	var pair:=call.split(".set_instance_transform(")
	script.source_code=code.replace(call,"_record("+pair[0]+","+pair[1])+"""
static func _record(m:MultiMesh,i:int,t:Transform3D):
	m.set_instance_transform(i,t)
	if not m.has_meta("qa_frames"):m.set_meta("qa_frames",[])
	m.get_meta("qa_frames").append(t)
"""
	var result:=script.reload()
	if result!=OK:
		push_error("Missing headless transform observer "+source)
		quit(4)
	observed.append(script)

func _initialize():
	observe("power/waste/walk","paths.set_instance_transform(i,tubes[i])")
	observe("power/sea/main","rods.set_instance_transform(i,beams[i])")
	observe("power/solar/main","mm.set_instance_transform(i,poses[i])")
	observe("crossings/main","multi.set_instance_transform(i,transform3)")
	observe("cover/props","multi.set_instance_transform(i, at)")
	observe("terraces/main","mm.set_instance_transform(i,rows[i][0])")
	observe("petals/models","mm.set_instance_transform(i,transforms[i])")
	observe("places/lamp_meshes","mm.set_instance_transform(i,poses[i][0])")
	run.call_deferred()

func consider(n:Node):
	if n is MeshInstance3D or n is MultiMeshInstance3D:
		queue.append(n)

func nearby(b:AABB)->bool:
	var lo:=Vector2i(floori(b.position.x/24.),floori(b.position.z/24.))
	var hi:=Vector2i(floori(b.end.x/24.),floori(b.end.z/24.))
	for i in range(lo.x,hi.x+1):
		for j in range(lo.y,hi.y+1):
			if cells.has(Vector2i(i,j)):return true
	return false

func emit(label:String,mesh:Mesh,xf:Transform3D,multi:MultiMesh=null):
	var frames:=PackedFloat32Array()
	if multi:
		var raw:=multi.buffer
		var n:=multi.instance_count
		if n<=0:return
		var stride:=12+(4 if multi.use_colors else 0)+(4 if multi.use_custom_data else 0)
		if multi.has_meta("qa_frames"):
			var cache:Array=multi.get_meta("qa_frames")
			assert(cache.size()==n)
			stride=12
			raw=PackedFloat32Array()
			for xf_local:Transform3D in cache:
				for row in 3:
					raw.append_array(PackedFloat32Array([xf_local.basis.x[row],xf_local.basis.y[row],xf_local.basis.z[row],xf_local.origin[row]]))
		if raw.size()!=stride*n:
			unsupported[label]=n
			return
		var bounds:=mesh.get_aabb()
		for i in n:
			var k:=stride*i
			var ax:=Vector3(raw[k],raw[k+4],raw[k+8])
			var ay:=Vector3(raw[k+1],raw[k+5],raw[k+9])
			var az:=Vector3(raw[k+2],raw[k+6],raw[k+10])
			var origin:=Vector3(raw[k+3],raw[k+7],raw[k+11])
			var local:=Transform3D(ax,ay,az,origin)
			if nearby(xf*local*bounds):frames.append_array(raw.slice(k,k+12))
		if frames.is_empty():return
	for i in mesh.get_surface_count():
		if mesh is ArrayMesh and mesh.surface_get_primitive_type(i)!=Mesh.PRIMITIVE_TRIANGLES:continue
		var data:=mesh.surface_get_arrays(i)
		if data.is_empty():continue
		var p:PackedVector3Array=data[Mesh.ARRAY_VERTEX]
		var ix:=PackedInt32Array()
		if data[Mesh.ARRAY_INDEX]!=null:ix=data[Mesh.ARRAY_INDEX]
		var mat:=xf.basis
		var f:=PackedFloat32Array()
		for k in 3:f.append_array(PackedFloat32Array([mat.x[k],mat.y[k],mat.z[k],xf.origin[k]]))
		out.store_pascal_string(label+"#"+str(i))
		out.store_32(p.size())
		out.store_32(ix.size())
		out.store_32(frames.size()/12)
		out.store_buffer(f.to_byte_array())
		out.store_buffer(p.to_byte_array())
		out.store_buffer(ix.to_byte_array())
		out.store_buffer(frames.to_byte_array())
		saved+=1
		samples+=maxi(1,frames.size()/12)*(ix.size()/3 if ix.size()>0 else p.size()/3)

func flush_pending():
	for node in queue:
		if not is_instance_valid(node) or not node.is_inside_tree():continue
		var par:Node=node
		while par and par.get_parent()!=host:
			if par.is_queued_for_deletion():break
			par=par.get_parent()
		if not par or (not streams.has(str(par.name)) and (par!=host.sky or not host.sky.world_lamps.is_ancestor_of(node))):continue
		if node.is_queued_for_deletion() or not node.is_visible_in_tree():continue
		var multi:MultiMesh=node.multimesh if node is MultiMeshInstance3D else null
		if node is MultiMeshInstance3D and not multi:continue
		var mesh:Mesh=multi.mesh if multi else node.mesh
		if not mesh:continue
		if not multi and not nearby(node.global_transform*mesh.get_aabb()):continue
		var label:=str(host.get_path_to(node))
		if label.begins_with("utilities/waste/RecoveryYard/") and multi and node.name!="Guardrails":continue
		if par==host.sky:label="lamps/"+str(host.sky.world_lamps.get_path_to(node))
		if node.has_meta("stand"):continue
		if par.name=="meadows":
			if multi and multi.mesh!=par.assets[3]:continue
			if not multi and not mesh is ArrayMesh:continue
			label="meadows/%s/%s"%[node.get_parent().name,node.get_index()]
		if multi and par.name=="crossings":
			var kind=par.catalogue.find_key(mesh)
			if kind!=null and (kind.get_slice("_",0) in par.SHRUBS or kind.trim_suffix("_1").trim_suffix("_2") in par.WOODY):continue
		if par.name=="crossings" and multi:
			var item=par.catalogue.find_key(mesh)
			if item!=null:label="crossings/%s/%s"%[par.loaded.find_key(node.get_parent()),item]
		if par.name in ["places","rails"]:
			var group:Node=node
			while group.get_parent()!=par:group=group.get_parent()
			var code=par.active.find_key(group)
			if code!=null:
				var kind:int=par.materials.find(node.material_override) if par.name=="places" else -1
				label="%s/%s/%s/%s"%[par.name,str(code),kind,group.get_path_to(node) if node.get_parent()!=group else str(node.get_index())]
		if par.name=="depots" and par.active.values().has(node):
			var last_surface:int=mesh.get_surface_count()-1
			var count:int=mesh.surface_get_array_len(last_surface)/3
			label="depots/"+str(node.name)
			var key:String=par.active.find_key(node)
			if checked_doors.has(key):checked_doors[key]["retaining_triangles"]=count
		if par.name=="trainbridges":
			var key:int=par.active.find_key(node) if par.active.find_key(node)!=null else -1
			if key>=0:label="trainbridges/"+str(par.pages[key/2][0])+"/"+str(key)
		if seen.has(label):continue
		seen[label]=true
		emit(label,mesh,node.global_transform,multi)
	queue.clear()

func run():
	folder=OS.get_cmdline_user_args()[0]
	var route:Dictionary=JSON.parse_string(FileAccess.get_file_as_string(folder+"/route.json"))
	for p in route.cells:
		for i in range(-1,2):
			for j in range(-1,2):cells[Vector2i(int(p[0])+i,int(p[1])+j)]=true
	out=FileAccess.open(folder+"/objects.bin",FileAccess.WRITE)
	host=load("res://terrain/world.tscn").instantiate()
	node_added.connect(consider)
	root.add_child(host)
	host.set_process(false)
	for branch in host.streams:
		if branch.name not in ["forest97","elder","rooms"]:
			streams[str(branch.name)]=true
	streams["utilities"]=true
	var town=host.get_node("places")
	var j:=0
	host.get_node("meadows").page_view=165.
	for point in route.views:
		var eye:=Vector3(point[0],point[1]+2.,point[2])
		host.cam.position=eye
		for stream in host.streams:
			if streams.has(str(stream.name)):stream.focus(eye)
		host.utilities.follow()
		if host.sky:host.sky.world_lamps.update(eye,10.)
		await process_frame
		var start:=Time.get_ticks_msec()
		for k in 30000:
			town._process(0.)
			town.lock.lock()
			var idle:bool=town.work.is_empty() and town.busy==-2147483648 and town.results.is_empty()
			town.lock.unlock()
			if idle and town.uploading.is_empty():break
			if Time.get_ticks_msec()-start>30000:
				errors+=1
				push_error("Place stream timeout "+str(eye))
				break
			OS.delay_msec(1)
		await process_frame
		# Wait out the normal 1.5 s opening cycle before probing the
		# workshop portals. The parked stock is intentionally left in place.
		if host.has_node("depots"):
			var depot=host.get_node("depots")
			while not depot.pending.is_empty() or not depot.tasks.is_empty():
				await process_frame
			# A worker can install the shed on this very frame, after its
			# previous doors tick. Apply the active daytime schedule first.
			depot.doors._process(1.6)
			for key in depot.doors.gates:
				if checked_doors.has(key):continue
				var opened:=0
				for gate in depot.doors.gates[key]:
					if gate[4] and is_equal_approx(gate[2],1.):opened+=1
				checked_doors[key]={"open":opened}
				if opened!=(1 if key=="1975" else 2):
					errors+=1
					push_error("Depot door state "+str(key)+" "+str(opened))
		# Signal approaching trains and wait through the warning phase and
		# descent before reading back the road crossing arms.
		var crossing=host.get_node("crossings")
		for id in crossing.arms:crossing.set_train_approaching(id,true)
		crossing._process(crossing.WARNING+crossing.TRAVEL+.01)
		flush_pending()
		j+=1
		if j%10==1 or j==route.views.size():print("envelope ",j,"/",route.views.size()," meshes ",saved," triangles ",samples," MB ",out.get_position()/1000000," unresolved ",unsupported.size()," elapsed ",Time.get_ticks_msec()/1000)
	out.close()
	node_added.disconnect(consider)
	FileAccess.open(folder+"/unsupported.json",FileAccess.WRITE).store_string(JSON.stringify(unsupported))
	FileAccess.open(folder+"/depots.json",FileAccess.WRITE).store_string(JSON.stringify(checked_doors))
	host.free()
	quit(1 if errors or not unsupported.is_empty() else 0)
