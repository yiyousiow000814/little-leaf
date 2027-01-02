extends Node3D
var _scene_quality=preload("res://quality/access.gd").current()
# Map-space character controller. The recorded path and manual movement use the
# same solid list, stair opening, step limits and hinge clearance.
const R = .29
const HEIGHT = 1.82
var buildings = {}
var ids = []
var lights = []
var scene
var active = false
var addr = 439
var feet = Vector3.ZERO
var yaw = 0.
var pitch = 0.
var rises = 0
var visits = false
var testing = false
var failed = 0

func build(host):
	scene=host
	_scene_quality.changed.connect(_apply_lamps)
	for p in host.meta.spaces:
		var root=Node3D.new()
		add_child(root)
		root.position=Vector3(p.x,p.y,p.z)
		root.rotation.y=p.yaw
		p.root=root
		p.leaves=[]
		buildings[int(p.id)]=p
		ids.append(int(p.id))
		for item in p.items:
			var obj=scene.place(item[0] if item[0].begins_with("oak_") else "kit_"+item[0],root)
			obj.position=Vector3(item[1],item[3],item[2])
			obj.rotation.y=-item[4]
			obj.scale=Vector3.ONE*item[5]
		for side in [-1,1]:
			var hinge=Node3D.new()
			root.add_child(hinge)
			hinge.position=Vector3(p.door+side*1.23,.012,p.depth*.5+.12)
			p.leaves.append(hinge)
			for key in ["kit_door","kit_glassdoor"]:
				var obj=scene.place(key,hinge)
				obj.scale.x=-side
		open(p,Vector3.UP*90.)
	for i in 24:
		var lamp=OmniLight3D.new()
		lamp.light_color=Color("ffda9e")
		lamp.light_energy=1.86
		lamp.omni_range=6.
		lamp.omni_attenuation=.93
		lamp.visible=false
		add_child(lamp)
		lights.append(lamp)

func _apply_lamps(_keys:Array):
	if active:illuminate(buildings[addr],feet)

func illuminate(p,pos):
	var i=0
	for l in p.lights:
		if i>=lights.size():break
		var weight=(1.-smoothstep(.92,2.07,abs(l[2]-pos.y-2.22)))*(1.-smoothstep(6.1,9.,abs(l[0]-pos.x)))
		if weight<=0.:continue
		lights[i].light_energy=1.86*weight
		lights[i].position=p.root.to_global(Vector3(l[0],l[2]-.15,l[1]))
		lights[i].visible=true
		i+=1
	for j in range(i,lights.size()):lights[j].visible=false
	var keep := ceili(i*_scene_quality.amount("lamps"))
	if keep < i:
		var eye = p.root.to_global(pos+Vector3.UP*1.595)
		var nearby = lights.slice(0,i)
		nearby.sort_custom(func(a,b):return a.global_position.distance_squared_to(eye)<b.global_position.distance_squared_to(eye))
		for j in range(keep,i):nearby[j].visible=false

func hinge_angle(p,q):
	if p.open_shop:return 1.624
	var dist=Vector3(q.x-p.door,q.y,q.z-p.depth*.5+.36).length()
	return (1.-smoothstep(1.67,3.86,dist))*1.591
func open(p,q):
	var angle=hinge_angle(p,q)
	p.leaves[0].rotation.y=angle
	p.leaves[1].rotation.y=-angle

func terrain(p,q):
	var x=p.root.to_global(q).x+scene.OX
	return scene.lane(x).y+.13-p.y

func enter(id):
	if buildings.has(addr):open(buildings[addr],Vector3(0,90,0))
	active=true
	addr=id
	var p=buildings[addr]
	feet=Vector3(p.door,0,p.depth*.5+p.approach+2.64)
	if p.side_entry:feet=Vector3(p.door-p.approach-.91,0,p.depth*.5+1.46)
	feet.y=terrain(p,feet)
	yaw=0.
	pitch=.056
	draw(p,feet,yaw,pitch)

func draw(p,q,angle,tilt):
	open(p,q)
	illuminate(p,q)
	var cam=scene.camera
	cam.projection=Camera3D.PROJECTION_PERSPECTIVE
	cam.near=.042
	cam.fov=83.
	_scene_quality.sun(scene.sun,56.)
	cam.global_transform=p.root.global_transform*Transform3D(Basis.from_euler(Vector3(tilt,angle,0)),q+Vector3.UP*1.595)

func move(p,prev,q):
	var f=p.depth*.5
	var a=abs(q.x-p.door)
	var d=q.z-f
	var run=p.run
	var top=p.levels-1
	if p.side_entry and d>0:
		var along=p.door-q.x
		if d>1.91 or along<-.89 or (along>.89 and d<.99):return prev
		if along>p.approach:q.y=terrain(p,q)
		else:q.y=-p.drop*clampf((along-1.146)/maxf(.254,p.approach-1.),0.,1.)
	elif d>=.57+R:
		if a>p.width*.5+1.7 or d>p.approach+6.:return prev
		if d<p.approach and a>1.72 and p.drop>.24:return prev
		if d>p.approach or a>1.72:
			q.y=terrain(p,q)
		else:
			q.y=-p.drop*clampf((d-.462)/maxf(.254,p.approach-.288),0.,1.)
	elif d>0:
		if a>.868:return prev
		q.y=-p.drop*clampf((d-.462)/maxf(.254,p.approach-.288),0.,1.)
	else:
		if abs(q.x)>p.width*.5-.41-R or q.z < -f+.36+R:return prev
		if d>-.31-R and a>.868 and prev.y<1.7:return prev
		if d>-.31-R and prev.y>=1.7:return prev
		if abs(q.x-p.stair)<1.03 and abs(q.z)<run*.5:
			var t=.5-q.z/run
			q.y=3.*(clampf(round(prev.y/3.-t),0,top-1)+t)
		else:q.y=3.*clampf(round(prev.y/3.),0,top)
		if d>-1.35-R and prev.y<1.7 and a>.868 and a<1.62:return prev
	if abs(q.y-prev.y)>.24:return prev
	if d<.52 and d>-.47 and (a>.86 or hinge_angle(p,q)<1.5):return prev
	for b in p.solid:
		if q.y>=b[2]+b[5]-.012 or q.y+HEIGHT<=b[2]:continue
		if abs(q.x-b[0])<b[3]*.5+R and abs(q.z-b[1])<b[4]*.5+R:return prev
	return q

func input(ev):
	if ev is InputEventKey and ev.pressed and not ev.echo:
		if ev.keycode==KEY_F and not active:
			enter(439)
			return true
		if active and ev.keycode in [KEY_ESCAPE,KEY_F]:
			active=false
			_scene_quality.sun(scene.sun,240.)
			for l in lights:l.visible=false
			open(buildings[addr],Vector3.UP*90)
			return true
		if active and ev.keycode in [KEY_PAGEUP,KEY_PAGEDOWN]:
			enter(ids[posmod(ids.find(addr)+(1 if ev.keycode==KEY_PAGEDOWN else -1),ids.size())])
	if active and ev is InputEventMouseMotion and ev.button_mask&MOUSE_BUTTON_MASK_LEFT:
		yaw-=ev.relative.x*.003
		pitch=clampf(pitch-ev.relative.y*.003,-1.38,1.38)
	return active

func process(delta):
	var strafe=int(Input.is_key_pressed(KEY_D))-int(Input.is_key_pressed(KEY_A))
	var forward=int(Input.is_key_pressed(KEY_S))-int(Input.is_key_pressed(KEY_W))
	yaw-=Input.get_axis("ui_left","ui_right")*delta*1.64
	var ds=Vector3(strafe,0,forward).normalized().rotated(Vector3.UP,yaw)*minf(delta,.1)*3.55
	var count=maxi(1,ceili(ds.length()/.047))
	for i in count:
		step_world(Vector3.RIGHT*ds.x/count)
		step_world(Vector3.BACK*ds.z/count)
	draw(buildings[addr],feet,yaw,pitch)

func test():
	var floors=0
	var samples=0
	for id in ids:
		enter(id)
		var p=buildings[id]
		var trail=[feet]
		var half=p.run*.5+.666
		var goals=[Vector3(p.door,0,p.depth*.5-2.36), Vector3(0,0,half)]
		if p.side_entry:goals.push_front(Vector3(p.door,0,p.depth*.5+1.46))
		for n in range(1,int(p.levels)):
			goals.append(Vector3(p.stair,3*(n-1),half))
			goals.append(Vector3(p.stair,3*n,-half))
			var route_x=p.balcony_path if n==1 else 0.
			goals.append(Vector3(route_x,3*n,-half))
			goals.append(Vector3(route_x,3*n,half))
		trail.append_array(goals)
		trail.reverse()
		goals.append_array(trail)
		var ok=true
		for dest in goals:
			var start=feet
			var count=maxi(1,ceili(start.distance_to(dest)/.043))
			for k in range(1,count+1):
				var next=start.lerp(dest,float(k)/count)
				feet=move(p,feet,next)
				samples+=1
				if abs(feet.x-next.x)+abs(feet.z-next.z)>.001 or (k==count and abs(feet.y-dest.y)>.02):
					print("BLOCK ",id," ",feet," going to ",next," goal ",dest)
					ok=false
					break
			if not ok:break
		if ok:
			print("CLEAR ",id," ",p.name," floors ",p.levels)
			floors+=int(p.levels)
		else:failed+=1
	print("Doors ",ids.size()," levels ",floors," steps ",samples," failures ",failed)
	return failed+cross_test()

# Beyond a doorstep stay in world space. Handoffs between buildings change only
# the reference basis, never the viewer's position or direction.
func on_access(p,q):
	var d=q.z-p.depth*.5
	if d<-.01:return false
	if p.side_entry:
		return d<=1.91 and q.x>p.door-p.approach-.15 and q.x<p.door+1.24
	return d<=p.approach+.15 and abs(q.x-p.door)<1.74

func step_world(delta):
	var p=buildings[addr]
	var next=feet+delta
	var inside=abs(feet.x)<p.width*.5 and abs(feet.z)<p.depth*.5
	if inside or on_access(p,feet):
		feet=move(p,feet,next)
		return
	var world=p.root.to_global(next)
	if world.x < -394. or world.x>387. or world.z< -71. or world.z>95.:return
	for id in ids:
		var other=buildings[id]
		var loc=other.root.to_local(world)
		if abs(loc.x)>other.width*.5+.51 or abs(loc.z)>other.depth*.5+other.approach+1.:continue
		var d=loc.z-other.depth*.5
		if d>0 and d<2.5:
			for item in other.outside:
				if abs(loc.x-item[0])<item[2]*.5+R and abs(loc.z-item[1])<item[3]*.5+R:return
		if d<.41 and loc.z> -other.depth*.5-.46:return
		if d<0:continue
		if on_access(other,loc):
			var at=other.root.to_local(p.root.to_global(feet))
			var dest=move(other,at,loc)
			if dest==at:return
			if addr!=id:
				open(p,Vector3.UP*100.)
				yaw+=p.yaw-other.yaw
				addr=id
			feet=dest
			return
		if d<1.1 and abs(loc.x-other.door)>1.62 and abs(loc.x)<other.width*.5:return
	var road=scene.lane(world.x+scene.OX)
	world.y=road.y+(.13 if abs(world.z-road.z)>8 else .03)
	feet=p.root.to_local(world)

func cross_test():
	enter(439)
	var shop=buildings[455]
	var dest=shop.root.to_global(Vector3(shop.door,0,shop.depth*.5+shop.approach+1.45))
	for goal in [dest,shop.root.to_global(Vector3(shop.door,0,shop.depth*.5-2.2))]:
		for j in 1500:
			var p=buildings[addr]
			var v=p.root.to_local(goal)-feet
			v.y=0.
			if v.length()<.04:break
			step_world(v.normalized()*.034)
		var end=buildings[addr].root.to_global(feet)-goal
		if Vector2(end.x,end.z).length()>.06:
			print("Missed street approach ",addr," ",end)
			return 1
	print("Continuous street walk from 439 to ",addr)
	return int(addr!=455)

# Ground-level route controls: seconds, target x/z, horizontal gaze, vertical gaze.
# Heights are solved by move() even for captures; cuts only between addresses.
var scenes=[]
var previous=-1
var lens=1.595
var all_doors=false
var plaque: Label
func route(all=false):
	all_doors=all
	visits=true
	scenes.clear()
	if all:
		plaque=Label.new()
		var font=SystemFont.new()
		font.font_names=PackedStringArray(["Microsoft YaHei","Noto Sans CJK SC"])
		font.font_weight=700
		plaque.add_theme_font_override("font",font)
		plaque.add_theme_font_size_override("font_size",25)
		plaque.add_theme_color_override("font_color",Color("fff4de"))
		plaque.add_theme_color_override("font_outline_color",Color("253931b0"))
		plaque.add_theme_constant_override("outline_size",7)
		plaque.position=Vector2(24,18)
		add_child(plaque)
		for id in ids:
			var p=buildings[id]
			var f=p.depth*.5
			var x=p.door
			var path=[[0,x,f+p.approach+1.17,0,5],[8 if id==462 else 4,x,f-3.52,0,-5]]
			if p.side_entry:
				path=[[0,x-p.approach-.91,f+1.46,-87,6],[2.28,x-.6,f+1.46,-75,1],[.72,x,f+1.46,0,1],[3,x,f-3.51,0,-5]]
			scenes.append([id,path])
	else:
		scenes=[
		 [2082,[[0,0,12.15,0,9],[3,0,6.32,0,0],[3,0,1.55,56,-5],[2,0,-1.14,87,-4]]],
		 [454,[[0,0,17.4,0,14],[3,0,11.36,0,0],[3,0,5.534,24,-5],[3,0,2.42,7,13]]],
		 [453,[[0,.1,15.6,0,9],[3,0,10.1,0,-1],[4,0,3.71,50,-4]]],
		 [439,[[0,0,20.21,0,16],[2,0,15.51,0,8],[3,0,9.712,0,-2],[3,0,4.11,23,-8],[2,.77,3.56,-61,-9],[3,6.895,3.56,-79,-6],[1,8.4,3.56,0,4],[4,8.4,-3.496,0,-11],[2,7.661,-3.496,86,-9],[4,.45,-3.496,96,-6],[2,.42,-3.496,171,-5],[2,1.1,-3.496,255,-5],[4,8.4,-3.496,273,-12],[1,8.4,-3.496,180,-32],[4,8.4,3.5,180,-24],[1,8.4,3.5,98,-8],[4,0,3.6,125,-5],[2,0,6.74,180,0],[4,0,14.462,180,-13],[2,0,17.76,182,-3]]]]
	previous=-1

func duration_of(path):
	var d=0.
	for point in path:d+=point[0]
	return d

func shot(t):
	var idx=0
	while idx<scenes.size()-1 and t>=duration_of(scenes[idx][1]):
		t-=duration_of(scenes[idx][1])
		idx+=1
	var seq=scenes[idx]
	var path=seq[1]
	var p=buildings[seq[0]]
	if idx!=previous:
		enter(seq[0])
		previous=idx
		if all_doors:
			var title=p.name
			if addr==2087 or addr==2088:title="街边小店 "+("A" if addr==2087 else "B")
			plaque.text="%02d / 33    %s" % [idx+1,title]
		feet=Vector3(path[0][1],0,path[0][2])
		feet.y=terrain(p,feet)
		lens=feet.y+1.595
		print("At ",addr," ",p.name)
	var k=1
	while k<path.size()-1 and t>=path[k][0]:
		t-=path[k][0]
		k+=1
	var a=path[k-1]
	var b=path[k]
	var u=clampf(t/b[0],0.,1.)
	var f=smoothstep(0.,1.,u)
	var target=Vector3(lerpf(a[1],b[1],u),0.,lerpf(a[2],b[2],u))
	var count=maxi(1,ceili(Vector2(target.x-feet.x,target.z-feet.z).length()/.045))
	var start=feet
	for j in range(1,count+1):
		feet=move(p,feet,start.lerp(target,float(j)/count))
	if abs(feet.x-target.x)+abs(feet.z-target.z)>.001:
		if failed==0:print("Camera obstructed ",p.id," ",feet," ",target)
		failed+=1
	lens=lerpf(lens,feet.y+1.595,.47)
	draw(p,feet,deg_to_rad(lerpf(a[3],b[3],f)),deg_to_rad(lerpf(a[4],b[4],f)))
	scene.camera.position.y=p.y+lens
	if all_doors:scene.camera.fov=94.
