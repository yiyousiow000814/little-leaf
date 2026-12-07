extends SceneTree
const Painter=preload("res://stove_shared_grip_painter.gd")
func _initialize():run.call_deferred()
func run():
 var args:=OS.get_cmdline_user_args()
 if args.size()!=2 or DisplayServer.get_name()=="headless":
  quit(2);return
 var p=Painter.new()
 p.scale_px=float(args[0])
 root.size=Vector2i(Vector2(768,492)*p.scale_px)
 root.add_child(p)
 await process_frame
 await RenderingServer.frame_post_draw
 await RenderingServer.frame_post_draw
 var im:=root.get_texture().get_image()
 var ok:bool=not p.verification_failed and im.get_size()==root.size and im.save_png(args[1])==OK
 print("STOVE_SHARED_NATIVE_CAPTURE ",ok)
 p.queue_free()
 await process_frame
 quit(0 if ok else 1)
