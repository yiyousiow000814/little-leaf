extends SceneTree
const Cast=preload("res://scripts/rendering/live_cast.gd")
var checks=0
var failures=[]
func check(ok,label):
 checks+=1
 if not ok and not failures.has(label):failures.append(label);printerr(label)
func _initialize():run.call_deferred()
func run():
 var cast=Cast.new()
 var stage=Node2D.new()
 root.add_child(stage)
 for id in [1,2,3]:
  var rig=cast.acquire(stage,id,"guest")
  var foreground=[]
  for mesh in rig.actor.find_children("*","MeshInstance3D",true,false):
   if mesh.layers & 2:
    foreground.append(mesh.name)
    check(mesh.name in ["ForeLayer","Paw_L","Paw_R"],"Face or torso leaked into dining overlay")
  check(foreground.size()==(2 if id==1 else 1),"Guest missing foreground hand geometry")
  for unit in [1.0,4.0,9.0]:
   rig.fit_to_screen(unit)
   var actor={"id":id,"elapsed":0.0,"duration":25.0}
   for step in 40:
    actor.elapsed=step/30.0
    var pose=cast._sample("tuck",16)[1]
    Cast.eat(pose,actor,1.0,false)
    rig.apply("tuck",pose,PI*.5,actor.elapsed,0,false,0,[])
    var original=rig.pose.duplicate()
    rig.foreground(true)
    check(rig.overlay.world_3d==rig.view.world_3d and rig.overlay.get_camera_3d().cull_mask==2,"Overlay must isolate the shared hands")
    check(rig.overlay.size*2==rig.view.size,"Overlay pixel density differs from actor")
    check(rig.pose==original,"Overlay moved the skeleton")
    check(Cast.Rig.PAWS_REGION.position.y>=-30.0,"Overlay extends above the tabletop into the face")
 stage.free()
 print("DINING_OCCLUSION_RESULT ",JSON.stringify({"checks":checks,"failures":failures}))
 quit(0 if failures.is_empty() else 1)
