extends RefCounted
# 小叶镇 / 道路高度.json, 货运站台坡道. Last control meets the existing walk at 67.37.
const PATH=[Vector3(9361.,65.4,7154.5),Vector3(9361.3,65.55,7160.),Vector3(9363.,65.9,7166.5),Vector3(9366.6,66.35,7173.),Vector3(9371.4,66.85,7178.8),Vector3(9377.6,67.35,7183.8),Vector3(9384.5,67.37,7187.)]

static func ground(x,z,base):
	if z<7154 or x<9354 or x>9385 or z>7193:return base
	var pos=Vector2(x,z)
	var dist=100.
	var level=0.
	var east=0.
	for i in range(1,PATH.size()):
		var a=Vector2(PATH[i-1].x,PATH[i-1].z)
		var b=Vector2(PATH[i].x,PATH[i].z)
		var pt=Geometry2D.get_closest_point_to_segment(pos,a,b)
		if pt.distance_to(pos)<dist:
			dist=pt.distance_to(pos)
			east=(pos-pt).cross((b-a).normalized())
			level=lerpf(PATH[i-1].y,PATH[i].y,pt.distance_to(a)/a.distance_to(b))
	var high=68.8-.045*(z-7157.)
	var weight=smoothstep(2.65,7.,dist)
	if x<=9366 and z<=7165:
		return lerpf(level-.15,base,1.-smoothstep(9354.,9358.,x))
	if east>0. and z<7177. and x>=9366:
		weight=smoothstep(3.15,4.6,dist)
		base=lerpf(high,base,smoothstep(4.,11.,dist))
	return lerpf(level-.15,base,weight)

static func tangent(i):
	var t=PATH[mini(i+1,PATH.size()-1)]-PATH[maxi(i-1,0)]
	return Vector3(t.z,0,-t.x).normalized()

static func build(site,stone,kit):
	var group=Node3D.new()
	site.add_child(group)
	var m=SurfaceTool.new()
	m.begin(Mesh.PRIMITIVE_TRIANGLES)
	m.set_material(stone)
	for i in range(1,PATH.size()):
		var start=PATH[i-1]-site.position
		var end=PATH[i]-site.position
		var n=tangent(i-1)
		var r=tangent(i)
		var rows=roundi(start.distance_to(end)/.55)
		if i==1:start=start.lerp(end,.096)
		for row in rows:
			var u=float(row)/rows
			var v=float(row+1)/rows
			var l=n.lerp(r,u).normalized()
			var h=n.lerp(r,v).normalized()
			for j in 6:
				var x=j*.6-1.8
				var a=start.lerp(end,u)+l*x
				var b=start.lerp(end,v)+h*x
				tile(m,a,b,b+h*.6,a+l*.6,j==0 or j==5)
				if j in [0,5]:
					var p=a if j==0 else a+l*.6
					var q=b if j==0 else b+h*.6
					m.set_normal(l*(-1. if j==0 else 1.))
					m.set_color(Color(.35,.30,.245))
					for point in [p,q,p+Vector3.DOWN,q,q+Vector3.DOWN,p+Vector3.DOWN]:m.add_vertex(point)
	var road=MeshInstance3D.new()
	road.mesh=m.commit()
	group.add_child(road)
	# Along the uphill bank, use horizontal two-metre courses, never stretch the railings.
	var p=Vector3(9366.,65.45,7157.)
	for j in 12:
		var angle=[0.,0.,0.,0.,.22,.45,.54,.64,.70,.80,.87,.90][j]
		var step=Vector3(sin(angle),0.,cos(angle))*1.99
		var mid=p+step*.5
		var road_y=65.48+.055*(mid.z-7157.)
		var bank=68.8-.045*(mid.z-7157.)
		var gap=bank-road_y
		if gap<.3:break
		var top=bank+.12
		for k in range(ceili((gap+.18)/2.2)):
			place(group,kit[0],p,top-1.13-2.18*k,angle,site)
		if gap>1.:
			place(group,kit[1],p+Vector3(.20*cos(angle),0.,-.20*sin(angle)),top,angle,site)
		p+=step

static func place(parent,prototype,p,height,angle,site):
	var piece=prototype.duplicate()
	parent.add_child(piece)
	piece.position=Vector3(p.x,height,p.z)-site.position
	piece.rotation.y=angle-PI*.5

static func tile(m,a,b,c,e,border):
	var center=(a+b+c+e)*.25
	var tint=Color(.71,.63,.48) if border else Color(.54,.475,.39)
	m.set_normal((b-a).cross(e-a).normalized())
	for pair in [[a,b],[b,c],[c,e],[e,a]]:
		var p=pair[0].lerp(center,.025)
		var q=pair[1].lerp(center,.025)
		var x=pair[0]-Vector3.UP*.004
		var y=pair[1]-Vector3.UP*.004
		m.set_color(tint*(.97+.045*sin(center.x*47.+center.z*7.)))
		for pos in [center,q,p]:m.add_vertex(pos)
		m.set_color(tint*.7)
		for pos in [p,q,y,y,x,p]:m.add_vertex(pos)
