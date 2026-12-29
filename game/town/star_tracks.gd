extends RefCounted
## Two batches per occupied building. The fixed sash is part of the facade;
## only the second panel travels, on a parallel track on the balcony side.
var plans = JSON.parse_string(FileAccess.get_file_as_string("res://town/star/tracks.json"))
var live := {}
var trim := StandardMaterial3D.new()
var pane := StandardMaterial3D.new()
var frame := ArrayMesh.new()

func _init():
	trim.albedo_color = Color("445364")
	trim.roughness = .55
	pane.albedo_color = Color(.57,.81,.93,.24)
	pane.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	pane.roughness = .22
	var mesh := BoxMesh.new()
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for s in [-1.,1.]:
		st.append_from(mesh,0,Transform3D(Basis.from_scale(Vector3(.036,.994,.029)),Vector3(.429*s,0,0)))
		st.append_from(mesh,0,Transform3D(Basis.from_scale(Vector3(.822,.018,.029)),Vector3(0,.488*s,0)))
	# Recessed pull stays within the sliding track.
	st.append_from(mesh,0,Transform3D(Basis.from_scale(Vector3(.022,.122,.041)),Vector3(-.414,-.035,0)))
	st.commit(frame)

func batch(house,mesh,finish,count):
	var group := MultiMeshInstance3D.new()
	group.multimesh = MultiMesh.new()
	group.multimesh.transform_format = MultiMesh.TRANSFORM_3D
	group.multimesh.mesh = mesh
	group.multimesh.instance_count = count
	group.material_override = finish
	group.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	house.add_child(group)
	return group.multimesh

# Gather the fabric on the fixed side of each glazed opening. A curtain
# down the middle of a floor-to-ceiling pane would block the doorway.
func gather(id,row) -> int:
	var centre := Vector3(row[0],row[1],row[2])
	var along := Vector3.RIGHT.rotated(Vector3.UP,row[3])
	for panel in plans.get(id,[]):
		var delta := Vector3(panel[0],panel[1]+panel[4],panel[2])-centre
		if absf(delta.y)>.38 or absf(delta.dot(along.cross(Vector3.UP)))>.38:continue
		var offset := delta.dot(along)
		if absf(offset)<row[4]*.5+.09:return -1 if offset>0 else 1
	return 0

func mount(id,house):
	if not plans.has(id):return
	var rows = plans[id]
	var glass := BoxMesh.new()
	glass.size = Vector3(.825,.956,.007)
	var parts := [batch(house,frame,trim,rows.size()),batch(house,glass,pane,rows.size())]
	var slots := []
	for i in rows.size():
		var r = rows[i]
		var local := Transform3D(Basis(Vector3.UP,r[3]).scaled(Vector3(1.,r[4],1.)),Vector3(r[0],r[1]+r[4]*.5,r[2]))
		slots.append([local,r[5],0.])
		for group in parts:group.set_instance_transform(i,local)
	live[id] = [parts,slots]

func tick(id,house,eye,dt):
	if not live.has(id):return
	var pos: Vector3 = house.to_local(eye)
	var sliders = live[id]
	for i in sliders[1].size():
		var state = sliders[1][i]
		var closed: Transform3D = state[0]
		var d := pos-closed.origin
		if absf(d.y)>1.23 and state[2]==0.:continue
		var reach := 1.96 if state[2]>0 else 1.62
		var open := absf(d.y)<1.23 and absf(d.dot(closed.basis.x))<.99 and absf(d.dot(closed.basis.z))<reach
		var t := move_toward(float(state[2]),1. if open else 0.,dt*(2.15 if open else 1.5))
		if t==state[2]:continue
		state[2] = t
		closed.origin += closed.basis.x*(.919*state[1]*smoothstep(0.,1.,t))
		for group in sliders[0]:group.set_instance_transform(i,closed)
