extends RefCounted
const Painter=preload("res://persistent_painter.gd")
const Cleanup=preload("res://scripts/gameplay/cafe_manual_cleanup.gd")
const Coverage=preload("res://litter_coverage.gd")
const MessArt=preload("res://scripts/rendering/floor_mess_art.gd")

static func ordering(controller):
 var parent=Node2D.new()
 controller.add_child(parent)
 var painter=Painter.new(parent)
 var nodes=[]
 var reference={}
 var checks=0
 for i in 32:
  var node=Node2D.new()
  parent.add_child(node)
  nodes.append(node)
 for i in 320:
  var slot=(i*19)%32
  var node=nodes[slot]
  if i%5==1:
   reference.erase(node)
   painter.retire(node)
  else:
   var depth=float((i*7+i/32)%11)
   var tie="guest"+str(slot)
   reference[node]=[depth,tie]
   painter.place(node,depth,tie)
  var ordered=reference.keys()
  ordered.sort_custom(func(a,b):
   var x=reference[a]
   var y=reference[b]
   return x[0]<y[0] if x[0]!=y[0] else x[1]<y[1])
  controller.require(painter.valid(),"Invalid live order")
  for j in ordered.size():
   controller.require(parent.get_child(j)==ordered[j],"Order mismatch at "+str(i))
   checks+=1
  if ordered.size()>1:
   var winner=painter.visible_owner(Vector2.ZERO,func(n,_p):return n!=ordered.back())
   controller.require(winner==ordered[-2],"Reverse traversal")
 controller.report["order_checks"]=checks
 parent.free()

static func litter(controller):
 var art=controller.art
 var coverage=Coverage.new()
 var records=controller.game.floor_tasks.messes
 var checks=0
 var positives=0
 for key in records:
  var record=records[key].duplicate(true)
  var anchor=art.iso(record.floor_target.x,record.floor_target.y)
  for mode in 3:
   if mode==1:record.trash_owner="none"
   if mode==2:
    record.trash_owner="floor"
    if not record.mess_shape.pieces.is_empty():record.mess_shape.pieces[0].angle+=.2
   var tape=coverage.resolve(key,art,record)
   controller.require(tape==coverage.resolve(key,art,record),"Lost litter reuse")
   var points=[]
   for polygon in tape.polygons:points.append_array(polygon)
   for y in range(-12,13,3):
    for x in range(-18,19,3):points.append(anchor+Vector2(x,y))
   for point in points:
    var oracle=Cleanup.HitPaint.new(art,point)
    MessArt.draw(oracle,record)
    controller.require(tape.test(point)==oracle.hit,"Litter shape mismatch")
    checks+=1
    if oracle.hit:positives+=1
  var initial=art.origin
  var tile=art.tile
  var zoom=art.zoom
  for factor in [.82,1.0,1.27]:
   art.tile=tile*factor
   art.zoom=zoom*factor
   art.origin=initial+Vector2(31,-29)*factor
   var at=art.iso(record.floor_target.x,record.floor_target.y)
   for dx in [130,80,40,30,20,10,5,0,-5,-10,-20,-30,-40,-80,-130]:
    var point=at+Vector2(dx,0)
    var control=Cleanup.HitPaint.new(art,point)
    MessArt.draw(control,record)
    controller.require(coverage.hit(key,art,record,point)==control.hit,"Moving litter mismatch")
    checks+=1
    if control.hit:positives+=1
  art.origin=initial
  art.tile=tile
  art.zoom=zoom
 controller.require(coverage.rejects>0,"No camera broad phase exercised")
 controller.report["litter_checks"]=[checks,positives,coverage.builds,coverage.reuses,coverage.rejects]
 controller.require(checks>0 and positives>0 and positives<checks,"Litter coverage")
