extends RefCounted
## Original centres and skin profiles measured from 车_近, in mm until emission.
## All trim shares the car's opaque pass. Only the outer lens uses glass.
const BODY := "车身"
const LENS := "玻璃_车身"
enum { HEAD, TAIL, TURN, SIDE, GRILLE, FRONT_GUARD, BACK_GUARD }

static func build(kit,level:int) -> void:
	for side in [-1,1]:
		_head(kit,level,side)
		_tail(kit,level,side)
		_marker(kit,level,side)
		if level < 2:
			_guard(kit,level,side,FRONT_GUARD)
			_guard(kit,level,side,BACK_GUARD)
	_grille(kit,level)

# Depth relative to each curved panel. The steep outer edges need a quartic
# falloff. Inset the seal into the body, never the emitting face.
static func _point(panel:int,side:int,u:float,v:float,d:float) -> Vector3:
	var x:=u
	var y:=v
	var z:=0.
	var s:=1.
	match panel:
		HEAD:
			s=-1.
			x=u/80.
			y=v/70.
			z=1614.8-x*(17.2+x*(8.7+2.*x))-y*(13.5+y*(7.5+y*(4.5+2.6*y)))+x*y*(10.9+x*(.85-1.54*x)-y*(.43+5.43*y))
			x=u+517.5
			y=v+712.5
		TAIL:
			x=u/43.
			y=v/121.
			z=1620.8-x*(15.+x*(5.2+x*(3.94+1.2*x)))-y*(1.16+y*(22.+y*(19.+3.47*y)))-x*y*(2.6+1.5*x+y*(9.3+5.6*x+2.*y))
			x=u+637.5
			y=v+815.
		TURN:
			x=u/42.
			z=1616.6-x*(15.54+x*(4.76+x*(3.68+1.95*x)))-v*.018
			x=u+636.
			y=v+652.5
		SIDE:
			return Vector3(side*(747.3+.15*u+.20*v+d),714.+v,-1300.+u)*.001
		GRILLE:
			s=-1.
			x=u/438.
			y=(v-710.)/67.
			z=1639.73-x*x*(17.4-3.3*x*x-1.28*y)-y*(20.47+y*(7.15+y*(.84+.25*y)))
			x=u
			y=v
		FRONT_GUARD,BACK_GUARD:
			x=(u-440.)/196.
			y=(v-400.)/39.
			if panel==FRONT_GUARD:
				s=-1.
				z=1629.-x*(15.25+x*(21.26+x*(32.55+17.77*x)))+y*(5.63-y*(2.61-.79*y)+x*(-1.52+x*(.91+2.41*x)))
			else:
				z=1620.49-x*(5.59+x*(-2.42+x*(9.53+11.07*x)))+y*(11.88-y*(3.-.33*y))
			x=u
			y=v
	return Vector3(x*side,y,s*(z+d))*.001

# Profile rows: horizontal & vertical radii, stand-off, colour and material
# of the annulus arriving at that ring, optional light group.
static func _rings(kit,panel:int,side:int,count:int,exponent:float,rows:Array,glass:=false) -> void:
	var part:=LENS if glass else BODY
	var reverse:=side>0 if panel in [TAIL,TURN] else side<0
	var circle:=PackedVector2Array()
	for k in count:
		var t:=TAU*float(k)/count
		var p:=Vector2(cos(t),sin(t))
		circle.append(p/pow(pow(absf(p.x),exponent)+pow(absf(p.y),exponent),1./exponent))
	var outer:=PackedVector3Array()
	for row in rows:
		var inner:=PackedVector3Array()
		var cap:bool=row[0]==0
		for dir in circle:
			inner.append(_point(panel,side,dir.x*row[0],dir.y*row[1]+(710. if panel==GRILLE else 0.),row[2]))
		if outer.size()>0:
			var lamp:int=row[5] if row.size()>5 else 0
			var n:=PackedVector3Array()
			for i in count:
				var tangent:=outer[(i+1)%count]-outer[(i+count-1)%count]
				var normal:Vector3=(inner[i]-outer[i]).cross(tangent).normalized()
				n.append(-normal if reverse else normal)
			var centre:=Vector3.ZERO
			if cap:
				for normal in n:centre+=normal
				centre=centre.normalized()
			for k in count:
				var i:=k if not reverse else (k+1)%count
				var j:=(k+1)%count if not reverse else k
				var tone:String=row[3]
				var mat:int=row[4]
				if tone=="bowl":
					# Broad opposing facets catch sky at the bottom and shade at the top.
					var h:=circle[i].y+circle[j].y
					tone="405464" if h>.7 else ("c1d5d4" if h<-.7 else "819ba5")
				if tone=="signal":
					# Split the lower outboard sector into the front turn signal.
					if circle[i].x+circle[j].x>.05 and circle[i].y+circle[j].y<-.65:
						tone="ea8d32"
						lamp=3
					else:
						tone="f9e7be"
						lamp=1
				kit.smooth(part,outer[i],outer[j],inner[i],n[i],n[j],centre if cap else n[i],tone,mat,lamp)
				if not cap:kit.smooth(part,inner[i],outer[j],inner[j],n[i],n[j],n[j],tone,mat,lamp)
		outer=inner

static func _head(kit,level:int,side:int) -> void:
	var n:int=[28,16,10][level]
	var rows:=[[80,69,-9],[79,68,14,"252f38",3]]
	if level<2:
		rows.append_array([[76,65,19,"81918d",4],[72,61,19,"d4d1b7",4],[70,59,17,"37454d",1]])
	rows.append([59,49,17,"signal",5])
	if level==0:
		rows.append_array([[57,47,16,"b89b6d",4],[52,43,11,"243441",1]])
	rows.append([30,27,6,"bowl",4])
	if level<2:
		rows.append_array([[25,22,9,"263b48",1],[22,19,12,"a6bdb9",4],[17,15,16,"659296",5,1]])
	rows.append([0,0,18,"ffe6af",5,1])
	_rings(kit,HEAD,side,n,2.60,rows)
	if level==0:
		_rings(kit,HEAD,side,n,2.60,[[71,60,18],[56,47,23,"ffffff",0],[30,26,26,"ffffff",0],[0,0,27,"ffffff",0]],true)

static func _tail(kit,level:int,side:int) -> void:
	var red:=[[43,121,-10],[42,120,11,"26303a",3],[36,114,14,"622735",1]]
	var amber:=[[42,38,-8],[41,37,10,"26303a",3],[35,31,13,"8a4829",1]]
	if level<2:
		red.append_array([[31,108,18,"de4650",5,2],[24,94,19,"ff7862",5,2],[20,87,16,"962335",5,2]])
		amber.append_array([[29,25,17,"ea802e",5,3],[23,19,18,"ffbe51",5,3]])
	red.append([0,0,21,"b32737",5,2])
	amber.append([0,0,19,"dc6724",5,3])
	_rings(kit,TAIL,side,[24,16,10][level],2.10,red)
	_rings(kit,TURN,side,[16,12,8][level],2.80,amber)
	if level==0:
		_rings(kit,TAIL,side,24,2.10,[[37,115,13],[33,110,22,"ffffff",1],[24,94,24,"ffffff",1],[12,56,26,"ffffff",1],[0,0,27,"ffffff",1]],true)
		_rings(kit,TURN,side,16,2.80,[[36,32,12],[33,29,17,"ffffff",1],[27,23,21,"ffffff",1],[0,0,24,"ffffff",1]],true)

static func _marker(kit,level:int,side:int) -> void:
	var rows:=[[44,15,-5],[43,14,4,"334047",3]]
	if level<2:
		rows.append_array([[39,11,6,"a49372",4],[36,9,8,"db7323",5,3]])
	rows.append([0,0,10,"ffb347",5,3])
	_rings(kit,SIDE,side,[16,10,6][level],2.7,rows)

# Swept stepped trims return into the panel on all four edges.
static func _trim(kit,panel:int,side:int,path:Array,y:float,profile:Array) -> void:
	var flip:bool=(side==-1)!=(panel==BACK_GUARD)
	var prev:=PackedVector3Array()
	for j in profile.size():
		var row:Array=profile[j]
		var next:=PackedVector3Array()
		for i in path.size():
			var t:=0. if i==0 or i==path.size()-1 else 1.
			next.append(_point(panel,side,path[i],y+row[0]*lerpf(.57,1.,t),lerpf(-6.,row[1],t)))
		if j>0:
			for k in range(path.size()-1):
				var a:=k+1 if flip else k
				var b:=k if flip else k+1
				kit.tri(BODY,prev[a],prev[b],next[a],row[2],row[3])
				kit.tri(BODY,next[a],prev[b],next[b],row[2],row[3])
		prev=next

static func _guard(kit,level:int,side:int,panel:int) -> void:
	var path:=[257,267,322,404,463,505,542,573,603,620,629] if level==0 else [257,267,385,480,542,590,620,629]
	var profile:=[[-30,-7],[-22,9,"263239",3],[18,10,"414a50",3],[25,7,"717675",1],[30,-7,"2d393f",3]]
	_trim(kit,panel,side,path,401,profile)
	if level==0:
		var accent:="983c37" if panel==BACK_GUARD else "788e8a"
		_trim(kit,panel,side,[474,482,508,532,552,565,572],402,[[-11,9],[-8,15,"272d32",3],[6,16,accent,1],[10,9,"baa888",4]])

static func _grille(kit,level:int) -> void:
	if level==2:return
	for side in [-1,1]:
		for y in [677,711,745]:
			var reach:=427 if y==711 else 413
			var path:=[46,54,117,208,310,reach-12,reach]
			var rim:="b1b9aa" if y==711 else "647978"
			_trim(kit,GRILLE,side,path,y,[[-8,-4],[-5,9,"18272e",1],[3,10,"3c5155",1],[6,8,rim,4],[7,-3,"344448",1]])
	# A small two-leaf pressed badge, with its crease carried by the actual facets.
	_rings(kit,GRILLE,1,20 if level==0 else 12,2.,[[42,40,-4],[40,38,7,"39484b",1],[35,33,10,"cabc93",4],[0,0,11,"23564b",1]])
	for side in [-1,1]:
		var a:=_point(GRILLE,side,1,695,10)
		var b:=_point(GRILLE,side,26,724 if side>0 else 718,10)
		var mid:=_point(GRILLE,side,14,710 if side>0 else 706,15)
		var low:=_point(GRILLE,side,20,699,10)
		var high:=_point(GRILLE,side,3,716 if side>0 else 711,10)
		var pts:=[a,low,b,high]
		for i in 4:
			var c:Vector3=pts[i]
			var e:Vector3=pts[(i+1)%4]
			kit.tri(BODY,c if side>0 else e,e if side>0 else c,mid,"f0dcaa" if i>=2 else "ae9a71",4)
