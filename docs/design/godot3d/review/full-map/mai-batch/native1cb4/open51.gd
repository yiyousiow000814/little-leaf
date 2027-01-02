extends "../open.gd"
var collecting=false
var timings=PackedFloat32Array()
func frame():
	super.frame()
	if collecting:
		var rid=root.get_viewport_rid()
		timings.append(RenderingServer.viewport_get_measured_render_time_cpu(rid))
		timings.append(RenderingServer.viewport_get_measured_render_time_gpu(rid))
		timings.append(Performance.get_monitor(Performance.TIME_PROCESS)*1000.)
		timings.append(Performance.get_monitor(Performance.TIME_PHYSICS_PROCESS)*1000.)
		timings.append(RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME))
		timings.append(RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME))
		timings.append(RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_VIDEO_MEM_USED)/1048576.)
func capture(key,at,aim,fov,hour,duration):
	if key!="11051day":return
	RenderingServer.viewport_set_measure_render_time(root.get_viewport_rid(),true)
	collecting=true
	await super.capture(key,at,aim,fov,hour,duration)
	collecting=false
	var out=FileAccess.open(dst+"/counters.f32",FileAccess.WRITE)
	out.store_buffer(timings.to_byte_array())
	out.close()
	print("COUNTERS ",timings.size()/7)
