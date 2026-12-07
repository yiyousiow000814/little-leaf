extends SceneTree
const Painter=preload("res://stove_staging_painter.gd")
func _initialize():
 call_deferred("run")
func run():
 var args=OS.get_cmdline_user_args()
 var p=Painter.new()
 p.camera_scale=float(args[0]) if args.size()>0 else 1.0
 p.jitter=Vector2(float(args[2]),float(args[3])) if args.size()>3 else Vector2.ZERO
 root.size=Vector2i(Vector2(770,418)*p.camera_scale)
 root.add_child(p)
 await process_frame
 await RenderingServer.frame_post_draw
 await RenderingServer.frame_post_draw
 var error=root.get_texture().get_image().save_png(args[1] if args.size()>1 else "/tmp/stove-probe.png")
 quit(error)
