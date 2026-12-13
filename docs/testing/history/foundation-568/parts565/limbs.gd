extends SceneTree
class Artist extends "res://scripts/rendering/illustrated_cafe.gd":
	var slots=[]
	var metadata=[]
	var arm=[]
	var page=0
	func _ready():
		set_process(false)
		use_cached_moving_art=false
		use_cached_heads=false
		use_retained_geometry=false
		use_native_object_nodes=false
	func _round_limb(start:Vector2,finish:Vector2,color,width:float):
		arm.append([[start.x,start.y],[finish.x,finish.y],width])
		super._round_limb(start,finish,color,width)
	func _draw():
		metadata=[]
		for i in slots.size():
			arm=[]
			var s=slots[i]
			if page==0:
				art_transform(Vector2(144+(i%6)*288,264+(i/6)*320),0,Vector2.ONE*4)
				var p=directional_character.draw(self,Vector2.ZERO,s.species,s.back,false,0.0,false,s.profile,{"action":"idle","seat_mix":s.seated})
				var joints={}
				for k in p:
					if p[k] is Vector2:joints[k]=[p[k].x,p[k].y]
				metadata.append([s,joints,arm])
			else:
				var row=s
				var grip=Vector2(row.hand_grip[0],row.hand_grip[1])
				var socket=Vector2(row.grip[0],row.grip[1])
				art_transform(Vector2(128+(i%6)*256,150+(i/6)*256)-grip*8,0,Vector2.ONE*8)
				if page==1:
					var cfg={"action":"collecting_drink","progress":row.phase,"drink_pickup":.65,
						"payload":"drink","reach":socket,"role":"waiter","tool":"none"}
					var p=directional_character.draw(self,Vector2.ZERO,0,row.back,false,0.0,true,false,cfg)
					metadata.append([row.tick,[p.near_hand.x,p.near_hand.y],arm,[p.carry.x,p.carry.y]])
				elif page==2:
					var shoulder=Vector2(row.shoulder[0],row.shoulder[1])
					var endpoint=Vector2(row.actual_endpoint[0],row.actual_endpoint[1])
					_round_limb(shoulder,endpoint,"ffffff",4.8)
				else:_cup(grip+Vector2(4,3),true,false)
func _initialize():run.call_deferred()
func run():
	var out=OS.get_environment("LEAF_PARTS_DIR")
	DirAccess.make_dir_recursive_absolute(out)
	var vp=SubViewport.new()
	vp.transparent_bg=true
	vp.size=Vector2i(1728,1280)
	vp.render_target_update_mode=SubViewport.UPDATE_DISABLED
	root.add_child(vp)
	var a=Artist.new()
	vp.add_child(a)
	for s in 3:
		for back in [false,true]:
			for profile in [false,true]:
				for seated in [0.0,1.0]:
					a.slots.append({"species":s,"back":back,"profile":profile,"seated":seated})
	var records=JSON.parse_string(FileAccess.get_file_as_string(out.get_base_dir()+"/saveguard/roles/pickup.json"))
	for i in 4:
		a.page=i
		if i==1:a.slots=records.filter(func(q):return q.payload=="drink")
		a.queue_redraw()
		vp.render_target_update_mode=SubViewport.UPDATE_ONCE
		await RenderingServer.frame_post_draw
		var img=vp.get_texture().get_image()
		if img.save_png(out.path_join(str(i)+".png"))!=OK:quit(2);return
		if not a.metadata.is_empty():
			var f=FileAccess.open(out.path_join(str(i)+".json"),FileAccess.WRITE)
			f.store_string(JSON.stringify(a.metadata,"",true,true))
			f.close()
	print("BODY PARTS")
	quit()
