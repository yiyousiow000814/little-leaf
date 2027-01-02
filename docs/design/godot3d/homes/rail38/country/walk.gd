extends SceneTree
## Local acceptance of all nineteen changed edges. Test the actual near
## station meshes and walk collision, independent of renderer distance.
const STATIONS := {3:"35",42:"1930",43:"1932",44:"1934",45:"1936",46:"1938",47:"1940",48:"1942",52:"1950",57:"1960",58:"1960",59:"1964"}
const SLUGS := {49:"windgrass",50:"seagate",51:"seagate",53:"huwei",54:"fishnet",55:"olive",56:"heron"}
var world
var walker
var places
var ground
var failures := 0
var count := 0
var max_grade_step := 0.
var paths := 0
var models := {}
var live := "--world" in OS.get_cmdline_user_args()
var focused := -1

class TestWorld extends Node3D:
	var graded := false
	var connected := false
	func height_at(_x, _z) -> float:
		return -100.

func _initialize():
	run.call_deferred()

func load_group(index:int):
	if STATIONS.has(index):
		var key=STATIONS[index]
		if not ground.active.has(key):
			ground.load_site(key)
		return [ground.active[key]]
	var slug=SLUGS[index]
	if models.has(slug):
		return models[slug]
	var file="town/"+slug+"/town_traffic00.bin" if slug!="huwei" else "wheat/huwei/village.bin"
	var id=places.paths.map(func(item):return item[0]).find(file)
	var rows=[]
	for offset in places.rail_platforms.banks[file][3]:
		rows.append_array([id,offset,0,0])
	var nodes=[]
	for batch in places.detailed(rows,{}):
		var mesh=ArrayMesh.new()
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,batch[0])
		var node=MeshInstance3D.new()
		node.mesh=mesh
		world.add_child(node)
		nodes.append(node)
	models[slug]=nodes
	return nodes

func step_curve(index:int, points:Array) -> void:
	walker.foot=points[0]
	var keep={}
	if live:
		if focused!=index:
			world.cam.position=points[0]+Vector3.UP*2.
			world.update_lod(true)
			for k in 350:
				world.update_lod()
				places.focus(world.cam.position)
				await process_frame
				if k>=55 and places.active.size()>=places.wanted.size() and ground.todo.is_empty() and k%10==0:break
			focused=index
		walker.refresh()
	else:
		for node in load_group(index):
			walker._nearby(node,keep)
	await physics_frame
	await physics_frame
	for j in range(1,points.size()):
		var d:Vector3=points[j]-points[j-1]
		d.y=0.
		var steps=ceili(d.length()/.085)
		for i in range(1,steps+1):
			var vec:Vector3=points[j-1]+d*float(i)/steps-walker.foot
			vec.y=0.
			var before:Vector3=walker.foot
			if not walker.advance(vec):
				print("FAILED ",index," at ",before," next ",walker.ground(before+vec))
				for hit in world.get_world_3d().direct_space_state.intersect_shape(walker.probe,1):print("  ",hit.collider.get_path()," ",hit.collider.get_parent().get_aabb()," ",hit.collider.global_position)
				failures+=1
				return
			max_grade_step=maxf(max_grade_step,absf(walker.foot.y-before.y))
			count+=1
	if absf(walker.foot.y-points[-1].y)>.04:
		print("LEVEL ",index," at ",walker.foot," target ",points[-1])
		failures+=1
		return
	paths+=1

func run():
	if live:
		world=load("res://terrain/world.tscn").instantiate()
		root.add_child(world)
		world.manual=true
		world.set_process(false)
		places=world.get_node("places")
		ground=world.get_node("outland_ground")
	else:
		world=TestWorld.new()
		root.add_child(world)
		places=preload("res://terrain/places/main.gd").new()
		world.add_child(places)
		places.set_process(false)
		ground=preload("res://terrain/outland/ground.gd").new()
		world.add_child(ground)
	walker=preload("res://terrain/footpath.gd").new(world)
	var base=get_script().resource_path.get_base_dir()+"/"
	var routes=JSON.parse_string(FileAccess.get_file_as_string(base+"routes.json"))
	for row in routes:
		if live:print("check ",row[0]," ",row[1])
		var line=row[2].map(func(p):return Vector3(p[0],p[2],p[1]))
		await step_curve(row[0],line)
		line.reverse()
		await step_curve(row[0],line)
	var checks=FileAccess.open(base+"measure.csv",FileAccess.READ)
	checks.get_csv_line()
	var hits=0
	var err=0.
	while not live and not checks.eof_reached():
		var p=checks.get_csv_line()
		if p.size()<9:break
		var target=Vector3(float(p[2]),float(p[4]),float(p[3]))
		var hint=Vector3(float(p[5]),float(p[7]),float(p[6]))
		var probe=Vector3(float(p[9]),float(p[11]),float(p[10]))
		if absf(target.distance_to(hint)-.6)>.003:failures+=1
		var h:float=walker.ground(probe)
		if absf(h-probe.y)>.02:
			print("GROUND ",p[0]," ",target," h ",h)
			failures+=1
		err=maxf(err,absf(h-probe.y))
		hits+=1
	if paths!=routes.size()*2 or count==0 or (not live and hits!=183):
		failures+=1
	print("path ",paths," steps ",count," max_y ",max_grade_step," checks ",hits," max_error ",err," failures ",failures)
	walker.leave()
	world.queue_free()
	await process_frame
	await process_frame
	quit(0 if failures==0 else 1)
