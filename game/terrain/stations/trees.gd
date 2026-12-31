extends RefCounted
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
				colors[j]=Color(c.r*.88+.15,c.g*.88+.135,c.b*.87+.105,lerpf(c.a,1.,.42*light))
				corners[j*4]*=.86
				corners[j*4+1]*=.86
			a[Mesh.ARRAY_CUSTOM0]=corners
			a[Mesh.ARRAY_COLOR]=colors
		else:
			for j in pts.size():
				var taper=lerpf(.68,1.,smoothstep(.16,.54,pts[j].y))
				pts[j].x*=taper
				pts[j].z*=taper
			a[Mesh.ARRAY_VERTEX]=pts
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,a,[],{},fmt)
		mesh.surface_set_material(i,original.surface_get_material(i))
	return mesh

# Forest-edge firs keep branches lower than the pruned street variety.
# Remap the vertical profile continuously, preserving roots and tips.
static func forest_edge(source:ArrayMesh):
	var mesh=ArrayMesh.new()
	for i in source.get_surface_count():
		var a=source.surface_get_arrays(i)
		var v=a[Mesh.ARRAY_VERTEX]
		var colors=a[Mesh.ARRAY_COLOR]
		for j in v.size():
			var t=clampf(v[j].y,0.,1.)
			v[j].y-=.205*sin(PI*t)
			var width=1.+.34*smoothstep(.44,.8,t)
			v[j].x*=width
			v[j].z*=width
			if colors!=null and colors[j].g>colors[j].r:
				var c=colors[j]
				colors[j]=Color(c.r*1.19+.032,c.g*1.08+.015,c.b*.96,c.a)
		a[Mesh.ARRAY_VERTEX]=v
		a[Mesh.ARRAY_COLOR]=colors
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,a)
		mesh.surface_set_material(i,source.surface_get_material(i))
	return mesh
