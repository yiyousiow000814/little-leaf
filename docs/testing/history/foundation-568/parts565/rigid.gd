extends SceneTree
class Artist extends "res://scripts/rendering/illustrated_cafe.gd":
	var slots=[]
	var mode=0
	func _ready():
		set_process(false)
		use_cached_moving_art=false
		use_cached_heads=false
		use_retained_geometry=false
		use_native_object_nodes=false
	func _draw():
		for i in slots.size():
			var s=slots[i]
			var at=Vector2(128+(i%12)*256,128+(i/12)*256)
			var shoulder=Vector2(s.shoulder[0],s.shoulder[1])
			var grip=Vector2(s.grip[0],s.grip[1])
			var hand=shoulder+Vector2.from_angle(s.angle)*10.5
			art_transform(at-grip*8,0,Vector2.ONE*8)
			if mode==0:
				_cup(grip+Vector2(4,3),true,false)
			elif mode==1 or not s.far:
				_round_limb(shoulder,hand,"ffffff",4.4 if s.far else 4.8)
			else:
				var dc=directional_character
				dc.a=self
				dc.origin=Vector2.ZERO
				dc.back=s.back
				dc.far_overlay_paw(shoulder,hand,"ffffff",4.4,1)
func _initialize():run.call_deferred()
func run():
	var out=OS.get_environment("LEAF_PARTS_DIR")
	DirAccess.make_dir_recursive_absolute(out)
	var vp=SubViewport.new()
	vp.transparent_bg=true
	vp.size=Vector2i(3072,2560)
	vp.render_target_update_mode=SubViewport.UPDATE_DISABLED
	root.add_child(vp)
	var a=Artist.new()
	vp.add_child(a)
	var trials=JSON.parse_string(FileAccess.get_file_as_string(out.get_base_dir()+"/limb1/candidate.json")).trials
	for t in trials:
		for i in range(28,43):
			var u=smoothstep(.65,1.0,i/42.0)
			var j=mini(31,floori(u*32))
			var pos=Vector2(t.start[0],t.start[1]).lerp(Vector2(t.end[0],t.end[1]),u)
			a.slots.append({"tick":int(t.first)+i-1,"turn":t.turn,"far":t.far,"back":t.back,"grip":[pos.x,pos.y],"shoulder":t.shoulder,"angle":lerpf(t.angle_radians[j],t.angle_radians[j+1],u*32-j)})
	for i in 3:
		a.mode=i
		a.queue_redraw()
		vp.render_target_update_mode=SubViewport.UPDATE_ONCE
		await RenderingServer.frame_post_draw
		var img=vp.get_texture().get_image()
		if img.save_png(out.path_join(str(i)+".png"))!=OK:quit(2);return
	var f=FileAccess.open(out.path_join("frames.json"),FileAccess.WRITE)
	f.store_string(JSON.stringify(a.slots,"",true,true))
	f.close()
	print("RIGID ",a.slots.size())
	quit()
