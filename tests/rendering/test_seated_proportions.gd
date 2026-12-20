extends SceneTree
const Cast=preload("res://scripts/rendering/live_cast.gd")
const Layout=preload("res://scripts/gameplay/dining_placement.gd")
var checks=0
var failures=[]
func check(ok,label):
 checks+=1
 if not ok and not failures.has(label):failures.append(label);printerr(label)
func _initialize():
 var cast=Cast.new(false)
 for side in ["L","R"]:
  var previous={}
  for clip in ["sit"+side,"tuck","rise"+side]:
   for step in 101:
    var joints=cast._sample(clip,16.0*step/100)[1]
    var hip=joints.Root*joints["Thigh."+side]
    var knee=hip*joints["Calf."+side]
    var foot=knee*joints["Foot."+side]
    check(absf(knee.origin.distance_to(hip.origin)-8.664)<.05,"Thigh stretches in "+clip)
    check(absf(foot.origin.distance_to(knee.origin)-8.664)<.05,"Shin stretches in "+clip)
    if step>0:
     check(hip.origin.distance_to(previous.hip)<1.0 and foot.origin.distance_to(previous.foot)<2.0,"Seat transfer jumps in "+clip)
    if clip=="tuck":
     check(absf(hip.origin.y*Cast.Rig.CHARACTER_SCALE-20.74)<.5,"Seated hip leaves the cushion")
     check(knee.origin.z>hip.origin.z+6.0,"Knees must face the table")
    previous={"hip":hip.origin,"foot":foot.origin}
 check(Layout.table_height(0)==0.0 and Layout.table_height(1)==1.0,"Table floor contacts move")
 check(is_equal_approx(Layout.table_height(33),Layout.TABLE_HEIGHT),"Table artwork and dish plane disagree")
 check(Layout.TABLE_HEIGHT<29.5 and Layout.TABLE_HEIGHT>18,"Table is at shoulder height or below seat")
 print("SEATED_PROPORTIONS_RESULT ",JSON.stringify({"checks":checks,"failures":failures}))
 quit(0 if failures.is_empty() else 1)
