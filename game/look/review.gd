extends "res://town/district.gd"

func _ready():
	if OS.has_environment("TOWN"): district = OS.get_environment("TOWN")
	super._ready()

func photos():
	var list=JSON.parse_string(FileAccess.get_file_as_string(OS.get_environment("SHOTS")))
	var out=OS.get_environment("CAFE_OUT")
	var count=int(OS.get_environment("FRAMES"))
	for i in 4:await RenderingServer.frame_post_draw
	for s in list:
		get_window().size=Vector2i(s.w,s.h)
		cam.projection=Camera3D.PROJECTION_PERSPECTIVE
		cam.look_at_from_position(vec(s.eye),vec(s.at))
		cam.fov=s.fov
		sky.hour=s.hour
		sky.target_rain=s.get("rain",0.)
		sky.rain=sky.target_rain
		sky.advance(0.)
		last=Vector3.INF
		nearby()
		_process(0.)
		for i in (30 if count>0 else 7):await RenderingServer.frame_post_draw
		var frame_usec=PackedInt64Array()
		var last_frame=Time.get_ticks_usec()
		for i in count:
			await RenderingServer.frame_post_draw
			var now=Time.get_ticks_usec()
			frame_usec.append(now-last_frame)
			last_frame=now
		var meta={"times":Array(frame_usec),"camera":s,"method":RenderingServer.get_current_rendering_method(),"gpu":RenderingServer.get_video_adapter_name(),"version":Engine.get_version_info().string,"actual":str(get_viewport().get_visible_rect().size),"tris":RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME),"calls":RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME)}
		var f=FileAccess.open(out.path_join(s.name+".json"),FileAccess.WRITE)
		f.store_string(JSON.stringify(meta))
		f.close()
		get_viewport().get_texture().get_image().save_jpg(out.path_join(s.name+".jpg"),.95)
		print("STAT ",s.name," tris ",meta.tris," calls ",meta.calls)
	get_tree().quit()
