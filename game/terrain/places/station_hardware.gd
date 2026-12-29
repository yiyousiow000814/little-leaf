extends RefCounted
## Station shop brassware. Measurements are relative to the moving door leaf.
## Paint is the same in sunlight and shade; only the bevels get a lighter edge.
const HANDLES = {
	"17655":["ce9955","805437",.128,.009], # tea counter, turned grip
	"17654":["e6b867","985a2d",.135,.004],
	"17653":["d39c59","845332",.123,.006],
	"17652":["c69157","52443d",.137,.000],
	"17651":["dfa963","96633f",.125,.008],
	"17657":["dba857","74462c",.129,.011],
	"17656":["bc8651","744e34",.133,.000],
	"17448":["dba054","8c5834",.132,.005],
	"17449":["d5a266","754326",.124,.012],
	"17450":["e3ac62","905733",.129,.009],
	"17451":["d4ab66","7e5237",.134,.003],
	"17452":["cf985c","855334",.131,.002]
}

static func stud(g,x,y,z,side,alloy,slot):
	g.pin(x,y,side*z,.0036,.0025,alloy,PI/2)
	g.board(x,y,side*(z+.00125),.0046,.00085,.0006,slot)

static func face(g,w,side,detail):
	var x=w-.061
	var y=1.035
	var metal=Color(detail[0])
	var patina=Color(detail[1])
	var light=metal.lightened(.25)
	var shadow=patina.darkened(.39)
	# Stepped rose seats against the stile. The two small slotted screws
	# remain visible above and below the shaft.
	g.pin(x,y,side*.0315,.0385,.006,patina,PI/2)
	g.pin(x,y,side*.035,.0362,.004,light,PI/2)
	g.pin(x,y,side*.037,.0337,.004,metal,PI/2)
	g.pin(x,y,side*.039,.021,.003,patina,PI/2)
	g.pin(x,y,side*.042,.018,.005,light,PI/2)
	g.pin(x,y,side*.045,.015,.006,patina,PI/2)
	for v in [-.027,.027]:stud(g,x,y+v,.04,side,light,shadow)
	# Separate key cylinder below the grip, well clear of the glass bead.
	var lock_y=.947
	g.pin(x,lock_y,side*.032,.023,.005,patina,PI/2)
	g.pin(x,lock_y,side*.035,.021,.004,light,PI/2)
	g.pin(x,lock_y,side*.037,.018,.003,metal,PI/2)
	g.pin(x,lock_y,side*.0385,.0105,.002,patina,PI/2)
	g.pin(x,lock_y,side*.04,.0088,.002,light,PI/2)
	g.pin(x,lock_y+.0016,side*.041,.0026,.0014,shadow,PI/2)
	g.board(x,lock_y-.0022,side*.0413,.0025,.007,.0009,shadow)
	lever(g,Vector3(x,y,0),side,metal,detail[2],detail[3])

static func lever(g,center,side,metal,length,lift):
	# A bent spindle flows directly into the slightly flattened handle.
	# Consecutive rings share positions and normals through the bend.
	var path=[Vector3(0,0,.046),Vector3(0,0,.067)]
	var sizes=[.012,.011]
	for i in range(1,7):
		var a=i*PI/12.
		path.append(Vector3(.022*(cos(a)-1),0,.067+.022*sin(a)))
		sizes.append(.011+.001*sin(a))
	for p in [[.28,.2,.0127],[.61,.56,.011],[.85,.94,.0125],[.95,1.,.012],[.99,1.,.009],[1.025,1.,.004],[1.03,1.,0.]]:
		path.append(Vector3(-length*p[0],lift*p[1],.089))
		sizes.append(p[2])
	var before=[]
	var count=18
	for i in path.size():
		var axis=(path[mini(i+1,path.size()-1)]-path[maxi(i-1,0)]).normalized()
		var right=Vector3(axis.z,0,-axis.x).normalized()
		var up=axis.cross(right).normalized()
		var ring=[]
		for j in count:
			var t=TAU*j/count
			var radius=sizes[i]
			var n=right*cos(t)+up*sin(t)
			var point=center+path[i]+radius*(right*cos(t)+up*sin(t)*.93)
			if i>=path.size()-3:n=n.lerp(axis,(i-path.size()+3.)/2.).normalized()
			var tint=metal.lerp(Color("fff2cd"),.52*pow(maxf(0.,n.y*.68+n.z*.73),18.))
			tint=tint.darkened(maxf(0.,-n.y)*.32)
			n.z*=side
			point.z=point.z*side+g.offset
			ring.append([g.axes*point,g.axes*n,tint])
		if i:
			for j in count:
				var a=before[j-1]
				var b=before[j]
				var c=ring[j-1]
				var d=ring[j]
				var band=[a,c,b] if side>0 else [a,b,c]
				if sizes[i]>0:band.append_array([b,c,d] if side>0 else [b,d,c])
				for vertex in band:
					g.st.set_normal(vertex[1])
					g.st.set_color(vertex[2])
					g.st.add_vertex(vertex[0])
		before=ring

static func latch(g,w,detail):
	# Edge plate and a flush latch nose become visible on entry.
	var metal=Color(detail[0])
	var dark=Color(detail[1])
	g.board(w+.0007,.997,0,.002,.184,.035,dark)
	g.board(w+.002,.997,0,.0018,.178,.032,metal)
	for h in [.925,1.07]:
		g.board(w+.003,h,0,.0018,.006,.006,dark)
	for h in [.947,1.035]:
		g.board(w+.003,h,0,.002,.022,.016,dark)
		g.board(w+.004,h,0,.003,.017,.012,metal.lightened(.18))

static func glazing(g,w,h,side,base):
	# Each loop turns the same profile through 45-degree mitres. The last
	# dark bead returns directly into the pane. No overlapping corner strips.
	var loop=[]
	var raise=base.lightened(.15)
	for p in [[-.004,.028,base],[0.,.034,raise],[.005,.038,raise],
		[.019,.038,base.lightened(.10)],[.024,.035,base],[.029,.026,base],
		[.029,.021,base.darkened(.21)],[.036,.018,base.darkened(.26)],
		[.037,.008,base.darkened(.46)],[.041,.006,base.darkened(.51)],
		[.041,0.,base.darkened(.58)]]:
		var x=.11+p[0]
		var y=.892+p[0]
		var top=h-.13-p[0]
		var z=side*p[1]+g.offset
		var ring=[Vector3(x,y,z),Vector3(w-x,y,z),Vector3(w-x,top,z),Vector3(x,top,z)]
		if not loop.is_empty():
			for j in 4:
				var a=loop[j-1]
				var b=loop[j]
				var c=ring[j-1]
				var d=ring[j]
				var n=(b-a).cross(c-a).normalized()*side
				var band=[a,c,b,b,c,d] if side>0 else [a,b,c,b,d,c]
				for vertex in band:
					g.st.set_normal(g.axes*n)
					g.st.set_color(p[2])
					g.st.add_vertex(g.axes*vertex)
		loop=ring
