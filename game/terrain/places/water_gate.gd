extends "res://terrain/places/garden_gallery.gd"
## Baihe water gate #217, local X east, negative V south. The diagonal
## crossing reaches the east gatehouse but leaves a slot of moat between
## its western edge and the opposite store door. Keep the river bed open.
func mount(parent:Node3D):
	for tint in ["8b919d","babac0","bebec4","c0c0c6","724035","522f2d","504953"]:
		var paint:=StandardMaterial3D.new()
		paint.albedo_color=Color(tint)
		paint.roughness=.9
		wood.append(paint)
	deck=Node3D.new()
	deck.name="WaterGateLanding_217"
	deck.position=Vector3(25493.,16.8,11610.)
	parent.add_child(deck)
	body=StaticBody3D.new()
	body.collision_layer=8
	body.collision_mask=0
	body.set_meta("source","water_gate")
	deck.add_child(body)

	# Two masonry abutments beneath the survey's 4.40 x 8.00 gatehouses.
	# The bridge piers remain open between them.
	for sign_x in [-1.,1.]:
		part(sign_x*5.8,-2.26,-4.,4.28,4.,7.86,0)
		part(sign_x*5.8,-.25,-4.,4.42,.18,8.05,2)
		part(sign_x*5.8,-.66,-4.,4.32,.105,7.93,1)
	# Match the surveyed paving interval, ending where the south lane
	# already covers the western shelf. Bridge crown is at -0.10 m.
	for i in 9:
		for j in 3:
			part(-3.15+j*.9,-.135,-(i+.5)*.60,.9,.14,.60,1+(i+2*j)%3,false)
	box(Vector3(-2.25,-.135,2.7),Vector3(2.7,.14,5.4))
	part(-2.25,-.29,-2.7,2.69,.17,5.35,0)
	# Exposed threshold returns and short waterside railing.
	for i in 4:
		var x:float=-3.50+i*.816
		part(x,.388,-.084,.103,.91,.103,4)
		part(x,.858,-.084,.142,.074,.142,5)
		part(x,-.01,-.084,.148,.11,.148,6)
		if i<3:
			for k in 3:
				part(x+.195*(k+1),.394,-.084,.046,.61,.042,4)
	for y in [.116,.473,.709]:
		part(-2.276,y,-.084,2.50,.068,.086,4)
	# The surveyed two solid towers stop at the 5.20 m undercroft.
	# Their 0.60 m internal walls are only streamed as the player enters.
	# Keep a dressed outer stone face here throughout exterior viewing,
	# with a 0.96 m archway at z = 1.50 m and no invented windows.
	for tint in ["a3a6ad","bdc0c6","9399a4","535f71"]:
		var paint:=StandardMaterial3D.new()
		paint.albedo_color=Color(tint)
		paint.roughness=.93
		wood.append(paint)
	for s in [-1.,1.]:
		for side in [.0,8.]:
			part(s*5.8,2.515,-side,4.49,5.36,.094,7,false)
			for h in [.54,4.69,5.02]:
				part(s*5.8,h,-side,4.58,.09,.18,10,false)
			for x in [3.69,7.91]:
				part(s*x,2.60,-side,.245,4.99,.14,9,false)
				part(s*x,.246,-side,.338,.54,.212,10,false)
		part(s*8.,2.515,-4.,.098,5.36,7.95,7,false)
		for h in [.54,4.69,5.02]:
			part(s*8.,h,-4.,.175,.09,7.96,10,false)
		# The reveals are just outside the streamed room. Keep the
		# original opening clear right through the threshold.
		part(s*3.60,3.67,-4.,.086,3.04,7.945,7,false)
		part(s*3.60,1.,-.515,.086,2.30,.995,7,false)
		part(s*3.60,1.,-4.98,.086,2.30,6.,7,false)
		for v in [.968,2.032]:
			part(s*3.57,1.084,-v,.135,2.167,.103,10,false)
		part(s*3.57,2.21,-1.5,.155,.118,1.285,10,false)
		for h in [4.69,5.02]:
			part(s*3.6,h,-4.,.173,.09,7.96,10,false)
		# A load-bearing timber cap ties the stone to the inset timber
		# gatehouse instead of leaving a slit of sky at the upper storey.
		part(s*5.8,5.265,-4.,4.59,.218,8.14,6,false)
	for piece in deck.get_children():
		if piece is MeshInstance3D:
			piece.visibility_range_end=205.
