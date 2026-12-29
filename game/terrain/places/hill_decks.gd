extends "res://terrain/places/garden_gallery.gd"

# Both existing foundations meet the hillside along a side or back wall.
# Keep the downhill front doors and approach from the high side.
static func route(key):
	if key=="13746":
		return [Vector2(-4.25,18.55),Vector2(-4.25,-.81),Vector2(0,-.81),Vector2(0,.8)]
	return [Vector2(-8.55,-.81),Vector2(0,-.81),Vector2(0,.8)]

func mount(parent:Node3D):
	for tint in ["8a6346","946c50","997358","89664c","664735","a57e59","746754"]:
		var paint=StandardMaterial3D.new()
		paint.albedo_color=Color(tint)
		paint.roughness=.91
		wood.append(paint)
	start(parent,"13746",Vector3(23499.17,71.8,6909.34),Vector3(-.980741918,0,.195308343))
	run(-4.25,8.30,19.52,true)
	run(-1.475,-.81,4.25,false)
	# Surveyed ground depths along the uphill run, 1.60 m centres.
	var depth=[5.52,5.1,4.04,3.05,2.55,2.2,1.8,1.51,1.2,.95,.72,.5,.27]
	for i in depth.size():
		post(-4.85,-1.41+i*1.6,depth[i])
		if i>0:post(-3.65,-1.41+i*1.6,depth[i])
	for u in [-3.52,-2.15,-.78,.60]:
		post(u,-1.41,5.55)
		if u< -1.:post(u,-.21,5.44)
	for h in [.49,.97]:
		part(-4.85,h,8.19,.078,.079,19.2,5)
		part(-3.65,h,8.99,.078,.079,17.6,5)
		part(-2.125,h,-1.41,5.45,.079,.078,5)
		part(-2.90,h,-.21,1.5,.079,.078,5)
		part(.60,h,-.81,.078,.079,1.20,5)
	part(0.,.012,.055,1.30,.06,.39,2)
	start(parent,"2381",Vector3(22732.0332,73.1,7146.7593),Vector3(-.231697127,0,.972787976))
	run(-3.635,-.81,8.57,false)
	for i in 7:
		var u=.60-i*1.35
		post(u,-1.41,[6.65,6.65,6.72,6.76,5.,1.45,.44][i])
		if i>=2:post(u,-.21,[0.,0.,5.65,5.6,2.91,.34,.29][i])
	for h in [.49,.97]:
		part(-3.45,h,-1.41,8.1,.079,.078,5)
		part(-4.80,h,-.21,5.4,.079,.078,5)
		part(.60,h,-.81,.078,.079,1.20,5)
	part(0.,.012,.055,1.30,.06,.39,2)

func start(parent,key,anchor,axis):
	deck=Node3D.new()
	deck.name="HillsideWalk"+key
	var right=axis.normalized()
	deck.transform=Transform3D(Basis(right,Vector3.UP,right.cross(Vector3.UP)),anchor)
	parent.add_child(deck)
	body=StaticBody3D.new()
	body.collision_layer=8
	body.collision_mask=0
	body.set_meta("source","stoop")
	deck.add_child(body)

func run(u,v,length,along):
	var count=ceili(length/.165)
	var pitch=length/count
	for i in count:
		var d=pitch*(i+.5)-length*.5
		if along:part(u,.012,v+d,1.30,.06,pitch,i%4,false)
		else:part(u+d,.012,v,pitch,.06,1.30,i%4,false)
	box(Vector3(u,.012,-v),Vector3(1.30,.06,length) if along else Vector3(length,.06,1.30))
	for shift in [-.53,.53]:
		if along:part(u+shift,-.111,v,.16,.19,length,4)
		else:part(u,-.111,v+shift,length,.19,.16,4)

func post(u,v,depth):
	part(u,(1.025-depth)*.5,v,.145,1.025+depth,.145,4)
	part(u,1.044,v,.165,.043,.165,5)
	part(u,.24-depth,v,.25,.48,.25,6)
