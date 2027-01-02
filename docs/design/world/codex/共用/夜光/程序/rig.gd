extends RefCounted
static func ground(w, x: float, z: float) -> float:
	var n := int(w.info.size[0])+1
	return w.height_samples[int(round(z-w.info.origin[1]))*n+int(round(x-w.info.origin[0]))]

static func run(w):
	var list = JSON.parse_string(FileAccess.get_file_as_string(OS.get_environment("SHOTS")))
	var out := OS.get_environment("CAFE_OUT")
	for i in 2: await RenderingServer.frame_post_draw
	if OS.has_environment("NIGHT"):
		var n = load("res://night/%s.gd"%OS.get_environment("NIGHT")).new()
		n.build(w)
	print("READY ",Time.get_ticks_msec())
	for s in list:
		w.get_window().size = Vector2i(s.w,s.h)
		w.cam.projection = Camera3D.PROJECTION_PERSPECTIVE
		var e := Vector3(s.eye[0],ground(w,s.eye[0],s.eye[2])+s.eye[1],s.eye[2])
		var a := Vector3(s.at[0],ground(w,s.at[0],s.at[2])+s.at[1],s.at[2])
		if s.get("abs",false): e.y = s.eye[1]; a.y = s.at[1] # heights given as they are, for places beside a wall
		w.cam.look_at_from_position(e,a)
		w.cam.fov = s.fov
		w.sky.hour = s.hour
		w.sky.target_rain = s.get("rain",0.)
		w.sky.rain = w.sky.target_rain
		w.sky.advance(0.)
		w.last = Vector3.INF
		w.nearby()
		w._process(0.)
		for i in 3: await RenderingServer.frame_post_draw
		w.get_viewport().get_texture().get_image().save_jpg(out.path_join(s.name+".jpg"),.95)
		print("STAT ",s.name," ",Time.get_ticks_msec()," tris ",RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME)," calls ",RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME)," y ",e.y)
	w.get_tree().quit()

## Street lamps stay (user, 29 Dec 16:45). Kept as a switch for tests only.
const GONE := []
static func posted(p: Vector3) -> bool:
	for g in GONE:
		if absf(p.x-g[0])<.75 and absf(p.z-g[1])<.75: return true
	return false
static func unpost(v, n, c) -> Array:
	var a := PackedVector3Array(); var b := PackedVector3Array(); var d := PackedColorArray()
	for i in range(0,v.size(),3):
		if posted((v[i]+v[i+1]+v[i+2])/3.): continue
		for k in 3:
			a.append(v[i+k]); b.append(n[i+k])
			if c != null and c.size(): d.append(c[i+k])
	return [a,b,d if d.size() else null]
static func unpost_idx(v, idx) -> PackedInt32Array:
	var o := PackedInt32Array()
	for i in range(0,idx.size(),3):
		if posted((v[idx[i]]+v[idx[i+1]]+v[idx[i+2]])/3.): continue
		o.append(idx[i]); o.append(idx[i+1]); o.append(idx[i+2])
	return o
static func dark(w):
	w.lamps = w.lamps.filter(func(l): return not posted(l))
	w.last = Vector3.INF
