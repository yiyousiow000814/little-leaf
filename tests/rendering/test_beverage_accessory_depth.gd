extends SceneTree
const Furniture=preload("res://scripts/rendering/illustrated_furniture.gd")
class PayloadSpy:
 extends Node2D
 var calls=[]
 func _stove_heat(_id,_turn):calls.append("heat")
 func _station_payloads(_id,_kind,_rotation):calls.append("payload")
class RendererSpy:
 extends "res://scripts/rendering/illustrated_furniture.gd"
 var cached=false
 func _can_cache(_artist,_p=Vector2.ZERO)->bool:return cached
 func _cached_part(artist,part,_p,_rotation):artist.calls.append(part)
 func _stove_base():a.calls.append("stove_base")
 func _stove_controls():a.calls.append("stove_controls")
 func draw_stove_vessel(artist:Node2D,_p:Vector2,_rotation:int,_id=0):artist.calls.append("stove_pan")
 func _draw_bench_part_legacy(artist:Node2D,_p:Vector2,_rotation:int,back_only:bool):
  artist.calls.append("bench_back" if back_only else "bench_seat")
 func _beverage_base():a.calls.append("beverage_base")
 func espresso():a.calls.append("beverage_machine")
 func beverage_accessories():a.calls.append("beverage_accessories")
var checks=0
var failures=[]
func check(ok,label):
 checks+=1
 if not ok:failures.append(label);push_error(label)
func _initialize():run.call_deferred()
func run():
 var artist=PayloadSpy.new();var renderer=RendererSpy.new()
 for rotation in range(4):
  var spare_depth=Vector2(-.32,.15).rotated(rotation*PI/2).dot(Vector2.ONE)
  var machine_depth=Vector2(.08,-.13).rotated(rotation*PI/2).dot(Vector2.ONE)
  var front=spare_depth>machine_depth
  check(Furniture.beverage_accessories_in_front(rotation)==front,"Cup stack depth ignores its ground position")
  var parts=Furniture.part_sequence("beverage",rotation)
  check((parts.find("beverage_accessories")>parts.find("beverage_machine"))==front,"Rear cup stack paints over the dispenser")
  check(parts.find("beverage_base")==0 and parts.count("beverage_accessories")==1,"Cup stack duplicates or loses countertop support")
  check((parts.find("payload")>parts.find("beverage_machine"))==(rotation in [0,3]),"Live preparation cup ordering changed")
  for cached in [false,true]:
   renderer.cached=cached;artist.calls.clear()
   renderer.draw_item(artist,"beverage",Vector2.ZERO,rotation,0)
   check(artist.calls==parts,"Cached and source station painters disagree")
   artist.calls.clear();renderer.draw_beverage_foreground(artist,Vector2.ZERO,rotation)
   var expected=["beverage_machine","beverage_accessories"] if front else ["beverage_accessories","beverage_machine"]
   check(artist.calls==expected,"Staff foreground pass restores the wrong cup depth")
   artist.calls.clear()
   check(renderer.draw_item(artist,"stove",Vector2.ZERO,rotation,0),"Station painter owns the stove")
   var stove=["stove_base","heat","payload","stove_pan","stove_controls"] if rotation in [0,1] else ["stove_base","heat","stove_pan","payload","stove_controls"]
   check(artist.calls==stove,"Stove payload must stay on its side of the moving pan")
   artist.calls.clear()
   check(renderer.draw_item(artist,"bench",Vector2.ZERO,rotation,0),"Station painter owns the bench")
   var bench=["bench_back","bench_seat"] if rotation in [1,2] else ["bench_seat","bench_back"]
   check(artist.calls==bench,"Bench back must stay on its side of the seat")
 artist.free()
 print("BEVERAGE_ACCESSORY_DEPTH_RESULT ",JSON.stringify({"checks":checks,"failures":failures}))
 quit(0 if failures.is_empty() else 1)
