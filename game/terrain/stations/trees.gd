extends RefCounted
const ROWS=[
		[[9369.3,70.7,7097.4],[9371.4,70.3,7123.2]],
		[],
		[[6120.73,12.61,10832.89],[6121.53,12.61,10839.44],[6114.18,12.25,10833.69],[6114.98,12.25,10840.24],[6121.06,12.41,10865.49],[6121.86,12.41,10872.04],[6123.45,12.46,10878.5],[6108.38,12.,10882.14]]]

# A local copy keeps the dynamic leaf shader (wind, sun, winter) shared
# with the town while leaving the town's mesh and palette untouched.
static func plaza(original:ArrayMesh):
	var mesh=ArrayMesh.new()
	for i in original.get_surface_count():
		var a=original.surface_get_arrays(i)
		var pts=a[Mesh.ARRAY_VERTEX]
		var corners=a[Mesh.ARRAY_CUSTOM0]
		var colors=a[Mesh.ARRAY_COLOR]
		var fmt=0
		if corners!=null:
			fmt=Mesh.ARRAY_CUSTOM_RGBA_FLOAT << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT
			for j in pts.size():
				var c=colors[j]
				var light=1.-smoothstep(.35,1.,pts[j].y)
				colors[j]=Color(c.r*.73+.199,c.g*.75+.221,c.b*.73+.168,lerpf(c.a,1.,.78*light))
				corners[j*4]*=.74
				corners[j*4+1]*=.75
			a[Mesh.ARRAY_CUSTOM0]=corners
			a[Mesh.ARRAY_COLOR]=colors
		else:
			for j in pts.size():
				var taper=lerpf(.68,1.,smoothstep(.16,.54,pts[j].y))
				pts[j].x*=taper
				pts[j].z*=taper
			a[Mesh.ARRAY_VERTEX]=pts
			if colors!=null:
				for j in colors.size():
					var c=colors[j]
					colors[j]=Color(c.r*.72,c.g*.93,c.b*1.05+.038,c.a)
				a[Mesh.ARRAY_COLOR]=colors
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,a,[],{},fmt)
		mesh.surface_set_material(i,original.surface_get_material(i))
	return mesh
