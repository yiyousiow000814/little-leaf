extends RefCounted
## Reuse the station gravel model on the measured frames of tracks 4/5/6/29.
## Timber, rail heads and the running surface keep their original transforms.
const Terminal=preload("res://terrain/places/terminal91.gd")
const STONES="res://terrain/stations/leaf/27.bin"
var gravel:Mesh
var clips:Mesh

func material(tint:Color,metal:float):
	var m=StandardMaterial3D.new()
	m.vertex_color_use_as_albedo=true
	m.albedo_color=tint
	m.roughness=.83
	m.metallic=metal
	m.cull_mode=BaseMaterial3D.CULL_DISABLED
	return m

func build():
	var doc=GLTFDocument.new()
	var state=GLTFState.new()
	var err=doc.append_from_buffer(FileAccess.get_file_as_bytes(STONES),STONES.get_base_dir(),state)
	if err!=OK:
		push_error("Old Town ballast "+error_string(err))
		return
	var node=doc.generate_scene(state)
	gravel=node.find_children("*","MeshInstance3D",true,false)[0].mesh
	gravel.surface_set_material(0,material(Color(.83,.83,.88),0.))
	node.free()
	var st=SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	st.set_material(material(Color.WHITE,.42))
	for s in [-.72,.72]:
		prism(st,s,.103,.115,.118,.167,Color(.21,.212,.184))
		for side in [-1.,1.]:
			var z=s+side*.112
			prism(st,z,.115,.149,.048,.036,Color(.17,.264,.212))
			prism(st,z,.149,.163,.023,.023,Color(.405,.393,.313))
			prism(st,s+side*.073,.145,.157,.031,.032,Color(.24,.32,.273))
	st.index()
	clips=st.commit()

# One local assembly per sleeper. +X runs along the rails, +Z across them.
func prism(st,z,bottom,top,xr,zr,color):
	var a=Vector3(-xr,top,z-zr)
	var b=Vector3(xr,top,z-zr)
	var c=Vector3(xr,top,z+zr)
	var d=Vector3(-xr,top,z+zr)
	var down=Vector3.DOWN*(top-bottom)
	st.set_color(color)
	for pair in [[a,b],[b,c],[c,d],[d,a]]:
		var p=pair[0]
		var q=pair[1]
		st.set_normal((q-p).cross(down).normalized())
		for v in [p,q,q+down,q+down,p+down,p]:st.add_vertex(v)
	st.set_normal(Vector3.UP)
	for v in [a,b,c,c,d,a]:st.add_vertex(v)

func batch(parent,mesh,frames):
	if frames.is_empty():return
	var instance=MultiMeshInstance3D.new()
	var multi=MultiMesh.new()
	multi.transform_format=MultiMesh.TRANSFORM_3D
	multi.mesh=mesh
	multi.instance_count=frames.size()
	for i in frames.size():multi.set_instance_transform(i,frames[i])
	instance.multimesh=multi
	instance.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	instance.visibility_range_end=56. # quality: ok group spans at most 18 m, detail below a pixel
	parent.add_child(instance)

# Blend the underlying bed into the original line beyond the platform.
# Keep the rail steel and the stone shoulder geometry intact.
func shade_bed(origin,arrays):
	var delta=origin-Terminal.ORIGIN
	if absf(delta.x)>170. or absf(delta.z)>170.:return
	var points=arrays[Mesh.ARRAY_VERTEX]
	var colors=arrays[Mesh.ARRAY_COLOR]
	for i in points.size():
		var c=colors[i]
		if c.r<c.b*1.17:continue
		var p=points[i]+delta
		var u=absf(p.dot(Terminal.RIGHT))
		var v=p.dot(Terminal.INWARD)
		if u>79. or v<17.7 or v>52.6:continue
		colors[i]=c.lerp(c*Color(.42,.414,.468),1.-smoothstep(67.,79.,u))
	arrays[Mesh.ARRAY_COLOR]=colors

func fit(parent,origin:Vector3,field:PackedByteArray):
	var delta=origin-Terminal.ORIGIN
	if absf(delta.x)>170. or absf(delta.z)>170.:return
	var fittings=[]
	var rocks=[]
	for i in range(0,field.size(),64):
		var at=Vector3(field.decode_float(i+12),field.decode_float(i+28),field.decode_float(i+44))
		var u=(delta+at).dot(Terminal.RIGHT)
		var v=(delta+at).dot(Terminal.INWARD)
		if absf(u)>70.5 or minf(minf(absf(v-20.5),absf(v-32.9)),minf(absf(v-37.5),absf(v-49.9)))>.025:continue
		var x=Vector3(field.decode_float(i),field.decode_float(i+16),field.decode_float(i+32))
		var z=Vector3(field.decode_float(i+8),field.decode_float(i+24),field.decode_float(i+40))
		if absf(x.length()-.25)>.002 or absf(z.length()-2.6)>.006:continue
		if not clips:build()
		if not clips:return
		x=x.normalized()
		var up=z.cross(x).normalized()
		var frame=Basis(x,up,x.cross(up))
		fittings.append(Transform3D(frame,at))
		# Index from the station datum, so crossing a streaming page never
		# restarts the 6 m pattern. Four runs of 188 ties at 750 mm spacing.
		var n=floori((u+70.5)/.75)
		if n%8==0:
			var length=3. if n==184 else 6.
			var basis=frame*Basis.from_scale(Vector3(length/6.2,1.,.73))
			rocks.append(Transform3D(basis,at+up*.203-x*.375))
		# Weathered oak, keeping the source's per-tie colour variation.
		for k in 3:
			var j=i+48+k*4
			field.encode_float(j,field.decode_float(j)*[.46,.32,.275][k])
		if fittings.size()==24:
			batch(parent,clips,fittings)
			batch(parent,gravel,rocks)
			fittings.clear()
			rocks.clear()
	batch(parent,clips,fittings)
	batch(parent,gravel,rocks)
