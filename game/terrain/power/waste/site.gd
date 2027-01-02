extends RefCounted
# Alter the live streams rather than hiding a single camera's current nodes.
const DIR:="res://terrain/power/waste/"
const PATCHES:=["Plot_140_68","Plot_142_68","Plot_140_69","Plot_141_69","Plot_142_69"]
const HOUSE:="13461"
const CENTRE:=Vector2(13480.,6623.)
var world
var lower:=0.
var modified:=0
var adjusted:={}

static func local(p:Vector3)->Vector2:
	return (Vector2(p.x,p.z)-CENTRE).rotated(-.3)

static func point(u:float,h:float,v:float)->Vector3:
	var p:=CENTRE+Vector2(u,v).rotated(.3)
	return Vector3(p.x,h,p.y)

func setup(host):
	world=host
	for x in [17,18]:
		var key:="%d_8.bin"%x
		var patch:=FileAccess.get_file_as_bytes(DIR+"grade%d.bin"%x)
		if not host.foundations.has(key):host.foundations[key]=PackedByteArray()
		host.foundations[key].append_array(patch)
		modified+=patch.size()>>3
	var apron=world.get_node("outland_ground")
	apron.rows.erase(HOUSE)
	var outer=world.get_node("outland")
	lower=70.5-float(outer.anchors[HOUSE][1])
	outer.anchors[HOUSE][1]=70.5
	for k in [1,4]:outer.streams[HOUSE][2][k]+=lower
	outer.child_entered_tree.connect(_seat)
	for row in outer.rooms.rooms.index:
		if str(row[0])==HOUSE:row[2]=70.5
	if outer.rooms.yards.has(HOUSE+"_yard"):
		var yard:Transform3D=outer.rooms.yards[HOUSE+"_yard"]
		yard.origin.y+=lower
		outer.rooms.yards[HOUSE+"_yard"]=yard

func _seat(node:Node):
	if node.name=="Outland_"+HOUSE:
		# The lift pivots are children in the same baked world coordinate frame.
		node.position.y=lower

func clear_old(data:Array,coord:Vector2i):
	var label:="Plot_%d_%d"%[coord.x,coord.y]
	if label not in PATCHES:return
	var origin:=Vector2(coord*96)
	var clear:=0
	var pixels:PackedByteArray=data[0]
	# The field shader and the individual sprigs share this RG8 mask.
	# Keep the exterior ground, all orchard batches and crop variation.
	if not pixels.is_empty():
		var step:=Vector2(.25,0.).rotated(-.3)
		for j in 384:
			var uv:=(origin+Vector2(.125,.125+j*.25)-CENTRE).rotated(-.3)
			for i in 384:
				var k:=(384*j+i)*2
				if pixels[k]!=0 and uv.x>=5. and uv.x<404. and uv.y< -2. and uv.y> -200.:
					pixels[k]=0
					clear+=1
				uv+=step
		data[0]=pixels
	adjusted[label]=[clear,_fence(data)]

# Move the excavated west/south boundary out beyond the highest coping.
# Each rail end follows its nearest post. Avoid moving the office fence.
func _fence(data:Array)->int:
	var frames:PackedFloat32Array=data[7].to_float32_array()
	var from:=PackedVector3Array()
	var shifts:=PackedVector3Array()
	var count:=0
	for i in range(frames.size()>>4):
		var p:=Vector3(frames[16*i+3],frames[16*i+7],frames[16*i+11])
		var uv:=local(p)
		from.append(p)
		var west:=(1.-smoothstep(6.,11.,uv.x))*smoothstep(-102.,-90.,uv.y)
		var south:=smoothstep(-6.,-3.1,uv.y)*(1.-smoothstep(164.,176.,uv.x))
		var shift:=Vector3.ZERO
		if west>0. or south>0.:
			var q:=point(uv.x-3.2*west,0.,uv.y+3.4*south)
			q.y=world.height_at(q.x,q.z)
			shift=q-p
			frames[16*i+3]=q.x
			frames[16*i+7]=q.y
			frames[16*i+11]=q.z
			count+=1
		shifts.append(shift)
	if count==0:return 0
	data[7]=frames.to_byte_array()
	var v:PackedVector3Array=data[1].to_vector3_array()
	for j in v.size():
		var best:=INF
		var move:=Vector3.ZERO
		for i in from.size():
			var gap:=Vector2(v[j].x-from[i].x,v[j].z-from[i].z).length_squared()
			if gap<best:
				best=gap
				move=shifts[i]
		v[j]+=move
	data[1]=v.to_byte_array()
	return count

# Three authored road strips cross at different heights. Bring the approaches
# onto a shared grade without altering any X/Z, widths, paint or source mesh.
# Each row is u, v, crown, crossfall, half length and half blend extent.
const JOINS:=[
	[14.,-112.,73.925,-.048,5.1,20.6],
	[106.,-112.,68.59,-.024,5.5,12.],
	[231.,-112.,71.41,.092,7.2,16.]
]

static func join_roads(mesh:ArrayMesh)->ArrayMesh:
	var arrays:=mesh.surface_get_arrays(0)
	var p:PackedVector3Array=arrays[Mesh.ARRAY_VERTEX]
	var tape:PackedVector2Array=arrays[Mesh.ARRAY_TEX_UV]
	var route:=-1
	var h:=FileAccess.get_file_as_bytes(DIR+"height.f32").to_float32_array()
	for k in p.size():
		if tape[k].x<.001 and (k==0 or tape[k-1].x>5.):route+=1
		var uv:=Vector2(p[k].x+180.,p[k].z-23.).rotated(-.3)
		for j in JOINS:
			var dx:float=uv.x-j[0]
			var dz:float=uv.y-j[1]
			var radius:=maxf(absf(dx),absf(dz))
			if radius>=j[5]:continue
			var target:float=j[2]+j[3]*dx-70.
			# Secondary strip stays a centimetre below the main where they
			# overlap. Separate depth planes even at oblique camera angles.
			if route>0:target-=.012
			p[k].y=lerpf(target,p[k].y,smoothstep(j[4],j[5],radius))
		# The four outer ribbons meet uneven fill. For the few shoulder vertices
		# under the survey, recover the surface before building the walk shape.
		# Read the final grid directly so order of terrain streaming does not matter.
		if absf(tape[k].y)>.1:
			var cell:=Vector2(p[k].x+205.,p[k].z+230.)
			var i:=floori(cell.y)*500+floori(cell.x)
			var f:=cell-cell.floor()
			var y:=lerpf(lerpf(h[i],h[i+1],f.x),lerpf(h[i+500],h[i+501],f.x),f.y)
			if is_finite(y):p[k].y=maxf(p[k].y,y-70.+.015)
	arrays[Mesh.ARRAY_VERTEX]=p
	var lods:={}
	for level in RenderingServer.mesh_get_surface(mesh.get_rid(),0).get("lods",[]):
		var raw:PackedByteArray=level.index_data
		var indices:=PackedInt32Array()
		indices.resize(raw.size()>>1)
		for i in indices.size():indices[i]=raw.decode_u16(i*2)
		lods[level.edge_length]=indices
	var result:=ArrayMesh.new()
	result.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays,[],lods)
	return result


# Seal the exposed sides of the raised roadbed. Only the outermost
# longitudinal edges carry a skirt, never a crossing or a lane seam.
static func shoulders(road:MeshInstance3D):
	var a:=road.mesh.surface_get_arrays(0)
	var p:PackedVector3Array=a[Mesh.ARRAY_VERTEX]
	var tape:PackedVector2Array=a[Mesh.ARRAY_TEX_UV]
	var idx:PackedInt32Array=a[Mesh.ARRAY_INDEX]
	var v:=PackedVector3Array()
	for i in range(0,idx.size(),3):
		for j in 3:
			var l:=idx[i+j]
			var r:=idx[i+(j+1)%3]
			if absf(tape[l].y)<2.7 or not is_equal_approx(tape[l].y,tape[r].y):continue
			var x:=p[l]
			var y:=p[r]
			v.append_array(PackedVector3Array([x,y,y-Vector3.UP*1.36,x,y-Vector3.UP*1.36,x-Vector3.UP*1.36]))
	var side:=MeshInstance3D.new()
	var parts:=[]
	parts.resize(Mesh.ARRAY_MAX)
	parts[Mesh.ARRAY_VERTEX]=v
	var mesh:=ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,parts)
	side.name="Shoulders"
	side.mesh=mesh
	side.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	side.material_override=road.material_override
	road.add_child(side)
