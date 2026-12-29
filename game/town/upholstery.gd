extends RefCounted
## Tailor the compact two-fabric seat family once per cached model.
## Measurements, dye rows, seat height, pillow yaw and plan stay with the source.

var vertices := PackedVector3Array()
var normals := PackedVector3Array()
var tex := PackedVector2Array()
var dye := PackedVector2Array()
var indices := PackedInt32Array()

# The profile runs from the underside up around the welt to the padded crown.
# x is height relative to the centre, y is radial fullness.
const PAD = [
	[-1.,.64],[-.94,.86],[-.74,.96],[-.4,.989],[-.11,.99],
	[-.06,.998],[.0,1.],[.06,.998],[.11,.99],[.38,.987],
	[.67,.965],[.85,.913],[.948,.77],[.99,.46]]
const FRAME = [
	[-1.,.80],[-.96,.94],[-.80,.99],[-.54,1.],[.48,1.],
	[.74,.994],[.9,.97],[.985,.905],[1.,.77]]
const PILLOW = [
	[-1.,.32],[-.941,.62],[-.815,.80],[-.61,.916],[-.29,.979],
	[-.083,.978],[-.03,.997],[.0,1.],[.03,.997],[.083,.978],
	[.29,.979],[.61,.916],[.815,.80],[.941,.62],[1.,.32]]

func unit(t: float, power: float) -> float:
	return signf(t)*pow(absf(t),power)

func add_panel(at: Vector3, size: Vector3, rotation: Basis, fabric: Vector2,
		profile: Array, power: float, upright:=false):
	const STEPS = 32
	var first := vertices.size()
	var h := size*.5
	for pair in profile:
		for i in STEPS:
			var angle := TAU*i/STEPS
			var x := unit(cos(angle),power)
			var z := unit(sin(angle),power)
			var p := Vector3(x,pair[0],z)*h
			# Keep long padded sides full and put most of the easing
			# on the corners, independent of the width of the sofa.
			var pinch: float = 1.-pair[1]
			p.x *= 1.-pinch*minf(1.,h.y*1.8/h.x)
			p.z *= 1.-pinch*minf(1.,h.y*1.8/h.z)
			var uv := Vector2(p.x,p.z) if upright else Vector2(p.x+.27*p.z,p.y+.55*p.z)
			vertices.append(at+rotation*p)
			tex.append(uv*6.25)
			dye.append(fabric)
	for j in profile.size():
		var row := first+j*STEPS
		for i in STEPS:
			var a := row+i
			var b := row+(i+1)%STEPS
			var along := vertices[b]-vertices[row+(i+STEPS-1)%STEPS]
			var rise := vertices[a+(STEPS if j+1<profile.size() else 0)]-vertices[a-(STEPS if j>0 else 0)]
			var n := rise.cross(along).normalized()
			if j==0:n=-rotation.y
			if j==profile.size()-1:n=rotation.y
			normals.append(n)
			if j+1<profile.size():
				indices.append_array(PackedInt32Array([a,b,a+STEPS,b,b+STEPS,a+STEPS]))
	for i in range(1,STEPS-1):
		var last := first+(profile.size()-1)*STEPS
		indices.append_array(PackedInt32Array([first,first+i+1,first+i,last,last+i,last+i+1]))

func feet(shape: ArrayMesh, half: Vector3, center: Vector3, base: float):
	var wood := StandardMaterial3D.new()
	wood.albedo_color=Color("634231")
	wood.roughness=.63
	var foot := CylinderMesh.new()
	foot.radial_segments=12
	foot.rings=0
	foot.top_radius=.042
	foot.bottom_radius=.027
	foot.height=base+.012
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for x in [-1.,1.]:
		for z in [-1.,1.]:
			var p := Vector3(x*(half.x-.083),foot.height*.5,center.z+z*(half.z-.085))
			st.append_from(foot,0,Transform3D(Basis.IDENTITY,p))
	var surface := shape.get_surface_count()
	st.commit(shape)
	shape.surface_set_material(surface,wood)

func tailor(arrays: Array,shape: ArrayMesh,key: String):
	if key.contains("沙发"):
		sofa(arrays,key)
		return
	var ids: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
	if ids.size() not in [180,216]:return
	var v: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var inks: PackedVector2Array = arrays[Mesh.ARRAY_TEX_UV2]
	var axes: PackedVector3Array = arrays[Mesh.ARRAY_NORMAL]
	var bounds := AABB(v[ids[0]],Vector3.ZERO)
	for i in 36:bounds=bounds.expand(v[ids[i]])
	if absf(bounds.size.y-.30)>.001 or bounds.size.z<.65:return
	var c := bounds.get_center()
	var half := bounds.size*.5
	var top := bounds.end.y
	var rear := bounds.position.z
	var paint := inks[ids[0]]
	var up := Basis(Vector3.RIGHT,PI/2.)
	if bounds.position.y>.06:feet(shape,half,c,bounds.position.y)
	add_panel(c-Vector3.UP*.055,Vector3(bounds.size.x,.19,bounds.size.z),Basis.IDENTITY,paint,FRAME,.16)
	var count := 2 if ids.size()==216 else 1
	var width := (bounds.size.x-.28)/count
	for i in count:
		var x := (i-(count-1)*.5)*width
		add_panel(Vector3(x,top-.057,c.z+.08),Vector3(width-.005,.116,bounds.size.z-.16),Basis.IDENTITY,paint,PAD,.25)
		add_panel(Vector3(x,top+.19,rear+.108),Vector3(width,.164,.58),Basis(Vector3.RIGHT,.08)*up,paint,PAD,.26,true)
	for sign_x in [-1.,1.]:
		add_panel(Vector3(sign_x*(half.x-.071),top+.055,c.z),Vector3(.142,.31,bounds.size.z),Basis.IDENTITY,paint,FRAME,.28)
	for k in range(144,ids.size(),36):
		var box := AABB(v[ids[k]],Vector3.ZERO)
		for i in 36:box=box.expand(v[ids[k+i]])
		var pos := box.get_center()
		pos.y=top+.154
		pos.z=rear+.255
		var turn := Basis(axes[ids[k]],Vector3.UP,axes[ids[k+24]])
		add_panel(pos,Vector3(.363,.158,.332),turn*Basis(Vector3.RIGHT,-.21)*up,inks[ids[k]],PILLOW,.53,true)
	write_back(arrays)

func write_back(arrays: Array):
	arrays[Mesh.ARRAY_VERTEX]=vertices
	arrays[Mesh.ARRAY_NORMAL]=normals
	arrays[Mesh.ARRAY_TEX_UV]=tex
	arrays[Mesh.ARRAY_TEX_UV2]=dye
	arrays[Mesh.ARRAY_INDEX]=indices

# A second family already has feet, individual seat pads and often a coffee
# table. Preserve non-upholstery triangles and dimensions in those groups.
func sofa(arrays: Array, key: String):
	var ids: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
	var count := 32 if key.begins_with("沙发组_") else (10 if key.begins_with("单人沙发_") else 12)
	if ids.size()<count*36:return
	# Keep the source intact if an incoming model no longer uses six-face boxes.
	vertices=arrays[Mesh.ARRAY_VERTEX].duplicate()
	normals=arrays[Mesh.ARRAY_NORMAL].duplicate()
	dye=arrays[Mesh.ARRAY_TEX_UV2].duplicate()
	tex=arrays[Mesh.ARRAY_TEX_UV].duplicate()
	for k in range(0,count*36,36):
		var turn := Basis(normals[ids[k]],normals[ids[k+12]],normals[ids[k+24]])
		if absf(turn.determinant()-1.)>.001:return
		var box := AABB(turn.transposed()*vertices[ids[k]],Vector3.ZERO)
		for i in 36:
			box=box.expand(turn.transposed()*vertices[ids[k+i]])
		var pos := turn*box.get_center()
		var size := box.size
		var paint := dye[ids[k]]
		if size.y<.11:
			indices.append_array(ids.slice(k,k+36))
		elif size.y<.14:
			add_panel(pos,size,turn,paint,PAD,.24)
		elif size.z<.15:
			# Clear the arm of the single-seat version. The source pillow
			# overlaps it by nearly the full width of the arm.
			if count==10 or (count==32 and pos.z>0.):
				pos+=turn.x*.174
			pos+=turn.z*.055
			pos.y-=.017
			add_panel(pos,Vector3(size.x,size.z+.014,size.y),turn*Basis(Vector3.RIGHT,1.39),paint,PILLOW,.52,true)
		elif size.z<.21:
			add_panel(pos,Vector3(size.x,size.z,size.y),turn*Basis(Vector3.RIGHT,PI/2.),paint,PAD,.22,true)
		else:
			add_panel(pos,size,turn,paint,FRAME,.23)
	indices.append_array(ids.slice(count*36))
	write_back(arrays)
