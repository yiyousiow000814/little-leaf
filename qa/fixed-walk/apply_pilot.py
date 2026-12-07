from pathlib import Path
import sys
game=Path(sys.argv[1])
art=game/"scripts/rendering/illustrated_cafe.gd"
native=game/"scripts/rendering/cafe_native_draw_node.gd"
def patch(p,pairs):
 data=p.read_bytes(); newline=b"\r\n" if b"\r\n" in data else b"\n";s=data.decode().replace("\r\n","\n")
 for old,new in pairs:
  assert s.count(old)==1,(p,old,s.count(old))
  s=s.replace(old,new)
 p.write_bytes(s.replace("\n",newline.decode()).encode())
patch(native,[("var shape_cursor: int = 0","var shape_cursor: int = 0\nvar qa_walk_slots = null")])
patch(art,[
 ('func character(p:Vector2,id:int,staff=false,moving=false,seated=false,action="idle",progress=0.0,reach=Vector2(18,-28),look=Vector2(1,0),payload="none",tool="none",pose={},role="chef"):', '''var qa_full_walk_draws:=0
var qa_fixed_walk_draws:=0
func _qa_paint_fixed_walk(p:Vector2,id:int,species:int,away:bool,phase:float,progress:float,reach:Vector2,options:Dictionary)->Dictionary:
\tvar node=native_draw_target
\tif node==null:return _paint_native_character(p,id,false,true,species,away,phase,"walking",progress,reach,"none",options)
\tif node.qa_walk_slots==null:node.qa_walk_slots=preload("res://scripts/rendering/walk_slot_pilot.gd").new()
\tqa_fixed_walk_draws+=1
\treturn node.qa_walk_slots.emit(self,node,p,id,species,away,phase,progress,reach,options)
func character(p:Vector2,id:int,staff=false,moving=false,seated=false,action="idle",progress=0.0,reach=Vector2(18,-28),look=Vector2(1,0),payload="none",tool="none",pose={},role="chef"):'''),
 ('\tvar callback = _paint_native_character.bind(p, id, staff, moving, species, away, phase, action, visual_progress, reach, payload, options)','''\tvar callback = _paint_native_character.bind(p, id, staff, moving, species, away, phase, action, visual_progress, reach, payload, options)
\tif "--qa-retained-walk" in OS.get_cmdline_user_args() and bool(options.get("qa_walk_eligible",false)) and not staff and moving and not seated and action=="walking" and payload=="none" and tool=="none" and is_zero_approx(float(options.seat_mix)) and not bool(options.get("dismounting",false)) and not bool(options.get("reach_overlay",false)) and not bool(options.get("hide_reach",false)):
\t\tcallback=_qa_paint_fixed_walk.bind(p,id,species,away,phase,visual_progress,reach,options)'''),
 ('\tvar geometry=directional_character.draw(self,p,species,away,moving,phase,staff,false,options)','\tif moving and not staff and action=="walking":qa_full_walk_draws+=1\n\tvar geometry=directional_character.draw(self,p,species,away,moving,phase,staff,false,options)'),
 ('\t\t\tvar action=str(d.get("art_action","idle")) if e.type=="staff" else CheckoutArt.guest_action(d,game.service_guests.get(int(d.id),{}))','\t\t\tif "--qa-retained-walk" in OS.get_cmdline_user_args() and e.type=="guest":pose["qa_walk_eligible"]=true\n\t\t\tvar action=str(d.get("art_action","idle")) if e.type=="staff" else CheckoutArt.guest_action(d,game.service_guests.get(int(d.id),{}))')
])
