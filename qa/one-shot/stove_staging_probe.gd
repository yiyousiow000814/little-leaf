extends SceneTree
const Painter=preload("res://stove_staging_painter.gd")
const PHASES:=[.65,.82,.88,.94,1.0]
var failures:=0
func _initialize():
 call_deferred("run")

func expect(ok:bool,label:String):
 if not ok:
  failures+=1
  printerr("FAIL ",label)

func frame(p:Painter)->Image:
 p.queue_redraw()
 await process_frame
 await RenderingServer.frame_post_draw
 await RenderingServer.frame_post_draw
 return root.get_texture().get_image()

func delta(p:Painter,control:Image,candidate:Image,label:String):
 var total:=0
 for r in range(4):
  for c in range(8):
   var top:=p.worktop(r)
   var center:=Vector2(50+c*95,82+r*104)
   var diff:=0
   var wrong:=0
   for y in range(floori(r*104*p.camera_scale),floori((r+1)*104*p.camera_scale)):
    for x in range(floori(c*95*p.camera_scale),floori((c+1)*95*p.camera_scale)):
     if control.get_pixel(x,y)==candidate.get_pixel(x,y):continue
     diff+=1
     var local:Vector2=(Vector2(x+.5,y+.5)/p.camera_scale)-center
     var on_top:=Geometry2D.is_point_in_polygon(local,top)
     if not on_top:
      for j in range(top.size()):
       if local.distance_to(Geometry2D.get_closest_point_to_segment(local,top[j],top[(j+1)%top.size()]))<=1.0:
        on_top=true
        break
     if not on_top:wrong+=1
   var scoped:=r in [0,3] and c in [3,4,6,7]
   expect((scoped or diff==0) and wrong==0,"overlay escaped cabinet top or original pass at r=%s c=%s phase=%s"%[r,c,label])
   if c==6 and r in [0,3]:
    expect(diff>=maxi(1,roundi(p.camera_scale*p.camera_scale)),"rear custody overlay was invisible r="+str(r))
   if c==7:
    print("REAR_GRIP_MASK phase=",label," r=",r," changed=",diff," outside_top=",wrong)
   total+=diff
 expect(total>0,"non-empty rear overlay comparison")

func run():
 var args:=OS.get_cmdline_user_args()
 if args.size()<2:
  printerr("expected scale and local output directory");quit(2);return
 var p=Painter.new()
 p.camera_scale=float(args[0])
 p.jitter=Vector2(float(args[2]),float(args[3])) if args.size()>3 else Vector2.ZERO
 root.size=Vector2i(Vector2(770,418)*p.camera_scale)
 root.add_child(p)
 for t in PHASES:
  var suffix:=str(roundi(t*100))
  p.departure_phase=t
  for r in range(4):
   var reached:Dictionary=p._contact(r,.65)
   var old_end:Dictionary=p._contact(r,1.0)
   var fixed:Vector2=Painter.K.surface(Vector2(0,.20),37.0,r)
   var old_carry:=Vector2(13,-17) if r in [0,3] else Vector2(2,-18)
   var mirror:float=old_end.mirror
   var expected:Vector2=old_end.foot+(old_carry+Vector2(4,-2))*Vector2(mirror,1)
   expect((reached.plate as Vector2).distance_to(fixed)<.001,"cutover retains exact dish origin")
   expect((old_end.hand as Vector2).distance_to(old_carry)<.001 and (old_end.plate as Vector2).distance_to(expected)<.001,"departure reaches unchanged carry pose")
  p.rear_overlay_enabled=false
  var control:Image=await frame(p)
  p.rear_overlay_enabled=true
  var candidate:Image=await frame(p)
  expect(control.get_size()==candidate.get_size() and candidate.get_size()==root.size,"logical capture size")
  if control.get_size()==candidate.get_size() and candidate.get_size()==root.size:delta(p,control,candidate,suffix)
  expect(candidate.save_png(args[1].path_join("phase-"+suffix+".png"))==OK,"phase wrote "+suffix)
 print("STOVE_REAR_RESULT failures=",failures)
 root.remove_child(p)
 p.free()
 await process_frame
 quit(0 if failures==0 else 1)
