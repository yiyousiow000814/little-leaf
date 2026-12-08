extends SceneTree

class Board extends "res://scripts/rendering/illustrated_cafe.gd":
 var capture_zoom := 1.0
 var mode := 0
 var epoch := 0
 var draws := 0
 var shoe_routes := PackedInt32Array([0,0,0])
 var shoe_aa := PackedInt32Array([0,0])
 var disabled_local_hits := 0
 func rounded_poly(points:Array,r:float,c):
  if c is String and c=="80785b" and is_equal_approx(r,.45):
   var route:=0 if native_draw_target!=null else (1 if canvas_stream.active else 2)
   shoe_routes[route]+=1
   shoe_aa[0 if _stroke_raster_scale<=1.0 else 1]+=1
   if route!=2 and not use_local_character_geometry:disabled_local_hits+=1
  super.rounded_poly(points,r,c)
 func _ready() -> void:
  set_process(false)
  use_cached_heads = false
  use_cached_moving_art = false
  use_native_object_nodes = mode == 0
 func _draw() -> void:
  draws += 1
  draw_rect(Rect2(0,0,640,480),Color("24364a"))
  canvas_stream.begin(self,mode != 2)
  for y in range(4):
   for x in range(4):
    var facing_back := x >= 2
    var mirror := -1.0 if x % 2 else 1.0
    var phase := float(epoch)*.067 + float(y)*.23
    var axis := Vector2(.93,-.37 if facing_back else .37).normalized()
    var pose := {"phase":phase,"blend":.8,"mirror":mirror,"view_back":facing_back,"grounded_feet":y!=3,"rest_axis":axis,"left_rest":Vector2(-5,3),"right_rest":Vector2(5,3),"left_axis":axis.rotated(.13),"right_axis":axis.rotated(-.17),"left_foot":Vector2(-5+sin(phase*TAU)*3,3),"right_foot":Vector2(5-sin(phase*TAU)*3,3),"left_stance":y==0,"right_stance":y==1,"speed":3.0,"left_lift":.7,"right_lift":.8}
    art_transform(Vector2(80+x*160+epoch*.571,85+y*120+epoch*.283),0,Vector2(mirror,1)*capture_zoom)
    character(Vector2.ZERO,(x+y)%3,true,true,false,"walking",0.0,Vector2(18,-28),Vector2(1,0),"plate" if y==2 else "none","none",pose,"waiter")
  art_transform(Vector2.ZERO)
  _finish_native_objects()
  canvas_stream.finish()

func _initialize() -> void:
 run.call_deferred()

func run() -> void:
 if DisplayServer.get_name()=="headless":
  push_error("Requires graphical raster readback")
  quit(11)
  return
 create_timer(70.0).timeout.connect(func():quit(12))
 var manifest := {}
 for mode in [0,1,2]:
  for zoom in [.85,1.0,1.15,2.1]:
   var viewport := SubViewport.new()
   viewport.size=Vector2i(640,480)
   viewport.render_target_update_mode=SubViewport.UPDATE_ALWAYS
   root.add_child(viewport)
   var board := Board.new()
   board.capture_zoom=zoom
   board.mode=mode
   viewport.add_child(board)
   for epoch in [0,1,2,3]:
    board.epoch=epoch
    board.queue_redraw()
    await process_frame
    await RenderingServer.frame_post_draw
    if epoch==0:
     var first:=viewport.get_texture().get_image()
     if first==null or first.get_size()!=Vector2i(640,480):
      quit(20)
      return
     manifest["mode_%d_zoom_%d_first"%[mode,roundi(zoom*100.0)]]=image_digest(first)
    for i in range(2):
     await process_frame
    await RenderingServer.frame_post_draw
    if board.draws != epoch+1:
     push_error("Missing or unexpected board redraw")
     quit(13)
     return
    var expected:int=32*(int(epoch)+1)
    var expected_aa:=0 if zoom<=1.0 else 1
    if board.shoe_routes[mode]!=expected or board.shoe_routes[0]+board.shoe_routes[1]+board.shoe_routes[2]!=expected or board.disabled_local_hits!=0 or board.shoe_aa[expected_aa]!=expected or board.shoe_aa[1-expected_aa]!=0:
     push_error("Shoe route/AA coverage mismatch mode=%d zoom=%.2f epoch=%d routes=%s aa=%s disabled=%d" % [mode,zoom,epoch,board.shoe_routes,board.shoe_aa,board.disabled_local_hits])
     quit(21)
     return
    if mode==0 and board.native_object_nodes.size()!=16:
     push_error("Native owner path was not exercised")
     quit(14)
     return
    for owner in board.native_object_nodes.values():
     if owner.paint_revision != owner.painted_revision or not owner.visible:
      push_error("Native actor did not paint in the sampled presentation")
      quit(19)
      return
    var image:=viewport.get_texture().get_image()
    if image==null or image.get_size()!=Vector2i(640,480):
     quit(15)
     return

    # Refuse to certify an empty board or an all-background capture.
    var distinct:=0
    for y in range(23,467,3):
     for x in range(37,603,3):
      if image.get_pixel(x,y)!=image.get_pixel(0,0):distinct+=1
    if distinct<100:
     quit(16)
     return
    manifest["mode_%d_zoom_%d_frame_%d"%[mode,roundi(zoom*100.0),epoch]]=image_digest(image)
   viewport.queue_free()
   await process_frame
 if manifest.size()!=60:
  quit(17)
  return
 var file:=FileAccess.open(OS.get_environment("SHOE_RECEIPT"),FileAccess.WRITE)
 if file==null:
  quit(18)
  return
 file.store_line(JSON.stringify(manifest))
 file.close()
 quit()

func image_digest(image:Image)->String:
 image.convert(Image.FORMAT_RGBA8)
 var digest:=HashingContext.new()
 digest.start(HashingContext.HASH_SHA256)
 digest.update(image.get_data())
 return digest.finish().hex_encode()
