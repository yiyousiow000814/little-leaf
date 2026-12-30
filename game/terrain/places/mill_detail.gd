extends RefCounted
## Survey 2076, 麦丘村. Decorate the original clipped tower, never close the
## doorway or replace the collision, interior, axle or sail assembly.
var groups := {}
var centre: Vector3
var orientation: Basis
var v: PackedVector3Array
var n: PackedVector3Array
var c: PackedColorArray

func index():
	var village = JSON.parse_string(FileAccess.get_file_as_string("res://wheat/village.json"))
	var door = village.entries["2076"][0]
	orientation = Basis(Vector3.UP,-door[3])
	centre = Vector3(door[0],door[1],door[2])-orientation.z*5.5
	var fp = FileAccess.open("res://wheat/homes.bin",FileAccess.READ)
	for i in 1+3*village.homes.size():
		if i%3==1:
			var name = village.homes[(i-1)/3][0]
			if name=="Walls#2244":groups[fp.get_position()]="Library"
			elif name.ends_with("#2076"):
				groups[fp.get_position()] = name.get_slice("#",0)
		fp.get_32()
		var size = fp.get_32()
		fp.seek(fp.get_position()+size)

func patch(offset: int, geometry: Array):
	if groups.is_empty():index()
	var part = groups.get(offset)
	if part=="Library":return _library(geometry)
	if part not in ["Walls","Stone","Roofs"]:return geometry
	v = geometry[0].to_vector3_array()
	n = geometry[1].to_vector3_array()
	c = geometry[2].to_color_array()
	if part=="Walls":_open_landings()
	for i in v.size():
		var p = v[i]-centre
		if part=="Stone" and absf(p.y-.008)<.0002:
			# The foundation is underneath the floorboards, not their finish.
			v[i].y=centre.y-.003
		var radial := Vector3(p.x,0,p.z)
		# Keep the caps, cut jambs and the inclined shaft's own normals.
		if abs(n[i].y)>.99 or radial.length()<.012 or (part=="Walls" and c[i].r<.5):continue
		radial=radial.normalized()
		if absf(n[i].dot(radial))<.47:continue
		var tilt=clampf(n[i].y,-1.,1.)
		n[i]=radial*sqrt(1.-tilt*tilt)*signf(n[i].dot(radial))+Vector3.UP*tilt
	if part=="Walls":
		plinth()
		ledges()
		entry()
		glazing()
	var result=[v.to_byte_array(),n.to_byte_array(),c.to_byte_array()]
	v=PackedVector3Array()
	n=PackedVector3Array()
	c=PackedColorArray()
	return result

# The three round shell courses (inner plaster, exterior and drip mould)
# each had a solid fan at the landing. Keep one annular cap, clear of the
# stair opening. The streamed floor already covers the interior.
func _library(geometry:Array):
	var pos=geometry[0].to_vector3_array()
	var normals=geometry[1].to_vector3_array()
	var paint=geometry[2].to_color_array()
	# Wall courses in the school library have solid fan caps which
	# cross the spiral stair. Keep the rim and leave the roof intact.
	for i in range(0,pos.size(),3):
		var a:Vector3=pos[i]
		var b:Vector3=pos[i+1]
		var o:Vector3=pos[i+2]
		if o.y<69. or o.y>78. or absf(o.y-a.y)+absf(o.y-b.y)>.001:continue
		if absf(o.x-7354.9)+absf(o.z-8503.)>.01:continue
		if minf(a.distance_to(o),b.distance_to(o))<2.95:continue
		pos[i+2]=o+o.direction_to(b)*2.99
		for p in [a,pos[i+2],o+o.direction_to(a)*2.99]:
			pos.append(p)
			normals.append(normals[i])
			paint.append(paint[i])
	return [pos.to_byte_array(),normals.to_byte_array(),paint.to_byte_array()]

func _open_landings():
	var points := v
	var axes := n
	var colours := c
	v=PackedVector3Array()
	n=PackedVector3Array()
	c=PackedColorArray()
	for i in range(0,points.size(),3):
		var p=points[i]-centre
		if p.y>2.9 and absf(axes[i].y)>.999 and absf(points[i].y-points[i+1].y)<.0001 and absf(points[i].y-points[i+2].y)<.0001:
			continue
		for j in range(i,i+3):
			v.append(points[j])
			n.append(axes[j])
			c.append(colours[j])
	for h in [3.05,6.10,9.15,12.4]:
		var edge=radius(h)
		for i in 48:
			var a=i*TAU/48.
			var b=(i+1)*TAU/48.
			quad(stone(h,edge+.036,a),stone(h,edge+.036,b),
				stone(h,edge-.45,b),stone(h,edge-.45,a),Color("998f7f"))

func quad(a: Vector3,b: Vector3,d: Vector3,e: Vector3,colour: Color):
	var normal := orientation*(b-a).cross(e-a).normalized()
	for p in [a,e,d,a,d,b]:
		v.append(centre+orientation*p)
		n.append(normal)
		c.append(colour)

# Opposing section profiles, ordered counterclockwise on the front face.
func prism(front: Array,back: Array,paint: Color):
	quad(front[0],front[1],front[2],front[3],paint)
	quad(back[3],back[2],back[1],back[0],paint)
	for k in 4:
		var j=(k+1)%4
		quad(front[k],back[k],back[j],front[j],paint)

func box(base: Vector3,size: Vector3,paint: Color,yaw:=0.,roll:=0.):
	var a=Basis(Vector3.UP,yaw)
	var b=a*Basis(Vector3.BACK,roll)
	var front=[]
	var back=[]
	for x in [Vector2(-1,-1),Vector2(1,-1),Vector2(1,1),Vector2(-1,1)]:
		front.append(a*base+b*(Vector3(x.x,x.y,1)*size*.5))
		back.append(a*base+b*(Vector3(x.x,x.y,-1)*size*.5))
	prism(front,back,paint)

func radius(y: float):
	return 5.45-minf(y,6.1)*.45/3.05-clampf(y-6.1,0.,3.05)*.4/3.05

func stone(y: float,r: float,a: float):
	return Vector3(sin(a)*r,y,cos(a)*r)

func plinth():
	# Staggered courses of locally cut limestone. The stairs and leaf stay
	# inside the reserved 1.52 m opening. The last ring sheds rain.
	var tones = ["aa9077","c1a487","bda68f","c5ab88","bfa791","b69f88"]
	for course in 4:
		var count = [46,49,47,53][course]
		var lo = [-.16,.205,.47,.739][course]
		var hi = [.195,.46,.729,.837][course]
		for j in count:
			var a = lerpf(.149,TAU-.149,float(j)/count)+.0011
			var end = lerpf(.149,TAU-.149,float(j+1)/count)-.0011
			var thickness = .095+.007*sin(2.7*j+course) if course<3 else .113
			var tone = Color(tones[(j*5+int(j/4)+course*3)%6]) if course<3 else Color("dcc3a0")
			var front=[]
			var back=[]
			for p in [Vector2(a,lo),Vector2(end,lo),Vector2(end,hi),Vector2(a,hi)]:
				front.append(stone(p.y,radius(p.y)+thickness,p.x))
				back.append(stone(p.y,radius(p.y)-.026,p.x))
			prism(front,back,tone)

func entry():
	# Side piers, scarfed lintel with drip board, blue-green ledger
	# and a raised pair of wheat ears, all fixed to the stationary jamb.
	# Exterior rebates overlap the reveal by 22 mm, clear of the inward swing.
	box(Vector3(0,2.338,5.17),Vector3(1.294,.066,.054),Color("684331"))
	for s in [-1.,1.]:
		box(Vector3(.605*s,1.165,5.17),Vector3(.044,2.28,.053),Color("694433"))
		box(Vector3(.805*s,1.19,5.334),Vector3(.211,2.45,.438),Color("785035"))
		box(Vector3(.788*s,1.39,5.574),Vector3(.137,2.03,.094),Color("9d643b"))
		box(Vector3(.811*s,.161,5.39),Vector3(.29,.343,.513),Color("c9b18e"))
		box(Vector3(.813*s,2.29,5.43),Vector3(.304,.185,.432),Color("b98048"))
		box(Vector3(.83*s,2.38,5.51),Vector3(.246,.068,.316),Color("56372b"))
	box(Vector3(0,2.541,5.329),Vector3(2.04,.215,.615),Color("845236"))
	box(Vector3(0,2.573,5.634),Vector3(1.92,.16,.061),Color("396465"))
	box(Vector3(0,2.687,5.371),Vector3(2.184,.103,.752),Color("c08951"))
	for s in [-1.,1.]:
		box(Vector3(.493*s,2.569,5.677),Vector3(.686,.018,.016),Color("dca857"))
		for i in 4:
			for side in [-1.,1.]:
				box(Vector3(s*(.244+i*.093),2.569+.032*side,5.679),Vector3(.077,.029,.025),Color("ffd587"),0,s*side*.512)

func glazing():
	# Recessed blue panes on the tapered wall with a projecting sill,
	# battered drip cap and two corbels under each lintel.
	for floor_id in 4:
		var bottom=1.1 if floor_id==0 else 1.+floor_id*3.05
		var top=bottom+(1. if floor_id==3 else 1.1)
		var depth=radius((bottom+top)*.5)
		for angle in [[-90,45,135],[0,180],[-45,180],[-90,45]][floor_id]:
			var a=deg_to_rad(angle)
			box(Vector3(0,bottom-.049,depth+.085),Vector3(1.13,.105,.372),Color("c49a68"),a)
			box(Vector3(0,top+.064,depth+.045),Vector3(1.064,.096,.367),Color("986039"),a)
			for side in [-1.,1.]:
				box(Vector3(.355*side,bottom-.173,depth+.093),Vector3(.111,.154,.195),Color("89563a"),a)
				box(Vector3(.472*side,(top+bottom)*.5,depth+.03),Vector3(.073,top-bottom+.061,.183),Color("935e37"),a)

func ledges():
	# Close the underside of the original projecting rims and support each
	# with a stepped sandstone fillet. The exposed faces run continuously.
	for y in [3.05,6.1,9.15,12.4]:
		var r=radius(y)
		var outline=[Vector2(r-.032,y-.173),Vector2(r+.073,y-.105),Vector2(r+.073,y-.041),Vector2(r-.038,y-.041)]
		for i in 96:
			var a=i*TAU/96.
			var b=(i+1)*TAU/96.
			for j in 3:
				var p=outline[j]
				var q=outline[j+1]
				quad(stone(p.y,p.x,a),stone(p.y,p.x,b),stone(q.y,q.x,b),stone(q.y,q.x,a),Color("bd9e70" if j==1 else "d7c2a2"))
