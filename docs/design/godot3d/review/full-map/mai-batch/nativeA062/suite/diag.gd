extends "compare.gd"
func capture(key,at,aim,fov,hour,duration):
	if key!=OS.get_cmdline_user_args()[2]+"day":return
	await super.capture(key,at,aim,fov,hour,0)
	await create_timer(30.).timeout
	var ent=world.get_node("entries").active.wheat[0].get_node("A18Rooms")
	var groups={}
	for id in ["11051","11084","11082"]:
		groups[id]=[ent.rooms.inside[id]]
	groups["outside"]=[world.get_node("places").direct_a08]
	var shrub=[]
	for n in world.mai_batch2.a12_scene.get_children():
		if n is MultiMeshInstance3D and (n.visibility_range_begin==45. or n.visibility_range_end==45.):shrub.append(n)
	groups["hedge"]=shrub
	groups["grass"]=[world.cover.tufts]
	groups["sun"]=world.find_children("*","DirectionalLight3D",true,false)
	for id in groups:
		var nodes=groups[id]
		var old=[]
		for n in nodes:
			old.append(n.shadow_enabled if id=="sun" else n.visible)
			if id=="sun":n.shadow_enabled=false
			else:n.visible=false
		await create_timer(1.).timeout
		var raw=PackedInt32Array()
		var start=Time.get_ticks_usec()
		var last=start
		while last-start<20000000:
			await RenderingServer.frame_post_draw
			var now=Time.get_ticks_usec()
			raw.append(now-last)
			last=now
		var f=FileAccess.open(dst+"/"+id+".us",FileAccess.WRITE)
		f.store_buffer(raw.to_byte_array())
		f.close()
		var changed=0
		for i in nodes.size():
			var n=nodes[i]
			if id=="sun":
				if old[i] and not n.shadow_enabled:changed+=1
				n.shadow_enabled=old[i]
			else:
				if old[i] and not n.visible:changed+=1
				n.visible=old[i]
		print("ISOLATE ",key," ",id," ",changed,"/",nodes.size()," draws ",RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME)," prim ",RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME)," mean_ms ",.001*(last-start)/raw.size()," frames ",raw.size())
		await create_timer(.5).timeout
