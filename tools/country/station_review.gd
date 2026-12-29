extends SceneTree
## Capture the connected world. The camera paths use the same anchors as poses.json.
const PATH="res://../docs/design/godot3d/homes/station12/poses.json"
var out=OS.get_environment("CAFE_OUT")
var poses
var world
var count=0

func _initialize():call_deferred("run")

func anchor(key):
	var p=poses[key]
	var eye=Vector3(p[0],p[1],p[2])
	eye.y+=.10
	var face=Vector3(p[3],p[1],p[5])
	var into=(face-eye).normalized()
	return [face,into,into.cross(Vector3.UP)]

func prepare(eye,view,hour):
	world.sky.hour=hour
	world.cam.look_at_from_position(eye,eye+view)
	world.update_lod(true)
	var places=world.get_node("places")
	for i in 500:
		world.atmosphere(2.)
		world.update_lod()
		await process_frame
		if i%15==14:
			places.focus(eye)
			if i>=89 and places.active.size()>=places.wanted.size() and world.cover.tufts.settled():break
	for i in 18:await RenderingServer.frame_post_draw

func shot(label,key,end,hour,frames):
	var a=anchor(key)
	var enter=key==end
	var eye=a[0]-a[1]*(3.62 if enter else 5.4)
	var finish=a[0]+a[1]*1.46 if enter else anchor(end)[0]-a[1]*5.4
	var view=a[1]-Vector3.UP*.13 if enter else a[2]+a[1]*.65+Vector3.UP*.17
	await prepare(eye,view,hour)
	for i in frames:
		var t=i/float(frames-1)
		var pos=eye.lerp(finish,smoothstep(.01,.97,t) if enter else t)
		if enter:
			var distance=(a[0]-pos).dot(a[1])
			pos.y=lerpf(poses[key][4]-.02,eye.y,smoothstep(.35,2.8,distance))
		var look=view-a[2]*.53*smoothstep(.62,1.,t) if enter else view
		world.cam.look_at_from_position(pos,pos+look)
		world.atmosphere(2.+i/30.)
		world.update_lod()
		await RenderingServer.frame_post_draw
		var image=root.get_texture().get_image()
		if i==0 or i==frames-1:image.save_jpg(out.path_join(label+str(i)+".jpg"),.97)
		image.save_jpg(out.path_join("%04d.jpg"%count),.96)
		count+=1
	print(label," ",count)

# Two continuous street views, then the twelve thresholds in walking order.
# The draft switch takes only the inspection stills, never a time-lapsed movie.
func street_path(first:Vector3,last:Vector3,along:Vector3,t:float,south:bool)->Vector3:
	var eye=first.lerp(last,t)
	if south:
		# Keep the inspection walk on the shop side of the tree well,
		# returning to the original line after the low branches.
		var arc=smoothstep(.18,.38,t)*(1.-smoothstep(.5,.70,t))
		eye+=along*2.32*arc
	return eye

func traverse():
	var proof=OS.get_cmdline_user_args().has("--stills")
	var north=["17655","17654","17653","17652","17651"]
	var south=["17452","17451","17450","17449","17448","17656","17657"]
	for line in [north,south]:
		var a=anchor(line.front())
		var label="North" if line==north else "South"
		var start=a[0]-a[1]*6.5-a[2]*4.7
		var end=anchor(line.back())[0]-a[1]*6.5+a[2]*1.4
		var frames=roundi(30.*start.distance_to(end)/1.83)
		var look=a[2]+a[1]*.71+Vector3.UP*.14
		await prepare(start,look,14.)
		var height=[]
		for i in frames:
			var p=street_path(start,end,a[1],i/float(frames-1),line==south)
			height.append(world.height_at(p.x,p.z)+1.70)
		for i in frames:
			if proof and i%60!=0 and i!=frames-1:continue
			var p=street_path(start,end,a[1],i/float(frames-1),line==south)
			var smooth=0.
			for j in range(-8,9):smooth+=height[clampi(i+j,0,frames-1)]
			p.y=smooth/17.
			world.cam.look_at_from_position(p,p+look)
			world.atmosphere(2.+i/30.)
			world.update_lod()
			await RenderingServer.frame_post_draw
			var image=root.get_texture().get_image()
			if i%60==0 or i==frames-1:image.save_jpg(out.path_join(label+str(i)+".jpg"),.97)
			if not proof:image.save_jpg(out.path_join("%04d.jpg"%count),.96)
			count+=1
		print(label," ",count)
	for key in north+south:
		var a=anchor(key)
		var start=a[0]-a[1]*2.85
		start.y+=.10
		var end=a[0]+a[1]*1.56
		end.y=poses[key][4]
		var look=a[1]+Vector3.UP*.11
		await prepare(start,look,14.)
		for i in 120:
			var t=smoothstep(.04,.92,i/119.)
			var p=start.lerp(end,t)
			p.y=lerpf(start.y,end.y,smoothstep(.12,.62,t))
			var turn=1.12 if key in ["17655","17653","17449","17448","17656"] else -1.08
			var angle=turn*smoothstep(.56,.986,i/119.)
			var view=a[1]*cos(angle)+a[2]*sin(angle)
			view.y=lerpf(.11,-.17,smoothstep(.08,.94,i/119.))
			world.cam.look_at_from_position(p,p+view)
			world.atmosphere(2.+i/30.)
			world.update_lod()
			await RenderingServer.frame_post_draw
			if proof and not i in [0,62,119]:continue
			var image=root.get_texture().get_image()
			if i in [0,62,119]:image.save_jpg(out.path_join(key+"-"+str(i)+".jpg"),.97)
			if not proof:image.save_jpg(out.path_join("%04d.jpg"%count),.96)
			count+=1
		print(key," ",count)
	var a=anchor("17655")
	var p=a[0]-a[1]*6.5-a[2]*4.7
	p.y=world.height_at(p.x,p.z)+1.7
	await prepare(p,a[2]+a[1]*.71+Vector3.UP*.14,19.35)
	root.get_texture().get_image().save_jpg(out.path_join("Evening.jpg"),.97)

func bench():
	var a=anchor("17655")
	var eye=a[0]-a[1]*4.7
	var view=a[2]+a[1]*.65+Vector3.UP*.17
	await prepare(eye,view,14.)
	var marks=PackedInt64Array()
	var start=Time.get_ticks_usec()
	marks.append(start)
	for i in 9000:
		var t=(marks[-1]-start)/1e6
		var pos=eye+a[2]*(.5-.5*cos(t*PI/6.))*8.9
		world.cam.look_at_from_position(pos,pos+view)
		world.atmosphere(2.+t)
		world.update_lod()
		await RenderingServer.frame_post_draw
		marks.append(Time.get_ticks_usec())
		if marks[-1]-start>=12000000:break
	var f=FileAccess.open(out.path_join("frames.csv"),FileAccess.WRITE)
	f.store_line("frame,microseconds")
	for j in range(1,marks.size()):f.store_line("%d,%d"%[j,marks[j]-marks[j-1]])
	f.close()
	print("FPS ",(marks.size()-1)*1e6/(marks[-1]-start)," size ",root.size," scale ",root.scaling_3d_scale," cap ",Engine.max_fps," ground ",root.get_node("Quality").number("scenery","ground"))

func run():
	poses=JSON.parse_string(FileAccess.get_file_as_string(ProjectSettings.globalize_path(PATH)))
	world=load("res://terrain/world.tscn").instantiate()
	root.add_child(world)
	world.set_process(false)
	world.cam.near=.047
	world.cam.fov=72.
	if OS.get_cmdline_user_args().has("--frontage"):
		for key in ["17655","17452","17657"]:
			var a=anchor(key)
			var eye=a[0]-a[1]*5.4
			for hour in [14.,19.35]:
				await prepare(eye,a[2]+a[1]*.65+Vector3.UP*.17,hour)
				root.get_texture().get_image().save_jpg(out.path_join("street"+key+"-"+str(int(hour))+".jpg"),.97)
		world.free()
		quit()
		return
	if OS.get_cmdline_user_args().has("--walk-all"):
		await traverse()
		world.free()
		quit()
		return
	if OS.get_cmdline_user_args().has("--measure-street"):
		await bench()
		world.free()
		quit()
		return
	if not OS.get_cmdline_user_args().has("--details-only"):
		await shot("North","17655","17653",14.,180)
		await shot("Bakery","17654","17654",14.,135)
		await shot("South","17452","17450",15.,225)
		await shot("Shop","17449","17449",15.,135)
		await shot("Blue","17655","17653",19.35,180)
	var shots={
		"Plaster":["17652",1.8,.87,.08,.05,14.],
		"Wood":["17654",1.12,.8,-.32,-.2,14.],
		"Window":["17655",-1.35,.91,-.22,-.35,14.],
		"Eaves":["17450",-1.32,.97,.15,1.15,15.],
		"Stone":["17654",1.25,.93,.04,-1.45,15.],
		"Street":["17653",1.,5.9,.5,-1.3,14.],
		"Side":["17654",-1.4,2.,.4,.1,16.8],
		"Shade":["17449",1.45,2.,-.08,.1,14.]
	}
	for k in shots:
		var s=shots[k]
		var a=anchor(s[0])
		var eye=a[0]-a[1]*s[2]+a[2]*s[1]
		await prepare(eye,a[1]+a[2]*s[3]+Vector3.UP*s[4],s[5])
		root.get_texture().get_image().save_jpg(out.path_join("Joinery"+k+".jpg"),.97)
	world.free()
	quit()
