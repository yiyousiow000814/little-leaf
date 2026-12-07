extends RefCounted
const Art=preload("res://scripts/rendering/directional_character_art.gd")
var pinned={}
var state_key:Array=[]
var reused:int=0
var rebind:int=0
var painter=Art.new()
func body(which,species,cloth,at,h,target):
 var current=target.shape_cursor
 if pinned.has(which) and current<target.shapes.size() and target.shapes[current]==pinned[which]:
  var child=target.shapes[current]
  var place:Transform2D=h._art_transform.translated_local(at)
  if child.transform!=place:child.transform=place
  target.shape_cursor+=1
  reused+=1
 else:
  painter.retain_body_part(which,species,cloth,false)
  pinned[which]=target.shapes[current]
  rebind+=1

func emit(h,target,at:Vector2,id:int,species:int,back:bool,phase:float,progress:float,reach:Vector2,p:Dictionary)->Dictionary:
 var xf:Transform2D=target.get_global_transform_with_canvas()
 var next=[id,species,back,p.shirt,xf.x,xf.y,target.paint_opacity,h.light_mask,h.visibility_layer]
 if state_key!=next:
  pinned.clear()
  state_key=next
 var step:Dictionary=Art.leg_pose(p,true,phase,back,false)
 var origin:Vector2=at+Vector2(step.body)
 painter.a=h;painter.origin=origin;painter.back=back;painter.profile=false
 var fur:String=Art.FUR[species]
 var shade:String="b77d42" if species==1 else "ded2b0"
 var mix:float=clampf(float(p.get("blend",1.0)),0.0,1.0)
 var swing:=sin(phase*TAU)*2.0*mix
 var far:=Vector2(-6 if back else 6,-26.5)
 var near:=Vector2(7 if back else -7,-24)
 var far_tip:=far+Vector2(-1-swing,10).normalized()*10.5
 var near_tip:=near+((near+Vector2(1+swing,10))-near).normalized()*10.5
 painter.ellipse(Vector2(0,2)-Vector2(step.body),Vector2(10,3.1),Color(.37,.42,.29,.12))
 painter.paw(far,far_tip,shade,4.4)
 painter.leg(step.far_hip,step.far_foot,"938b6c",3.8,0,step.far_axis)
 painter.shoe(step.far_foot,false,step.far_axis)
 painter.leg(step.near_hip,step.near_foot,"a19774",4.1,0,step.near_axis)
 body("torso",species,p.shirt,origin,h,target)
 painter.shoe(step.near_foot,true,step.near_axis)
 body("apparel",species,p.shirt,origin,h,target)
 painter.paw(near,near_tip,fur,4.8)
 h._draw_head(origin,species,back,bool(p.get("blink",false)),false,false,3 if back else 0)
 var carry:Vector2=p.get("carry_hand",Art.carry_anchor(back))
 return {"id":id,"staff":false,"action":"walking","progress":progress,"payload":"none","arm_length":10.5,"leg_length":9.5,"limb_segments":1,"target_error":(origin+near_tip).distance_to(reach),"prop_target_error":(origin+carry).distance_to(reach),"washing_pose":{},"drop_pose":{},"dining_pose":{},"payment_pose":{},"payment_target_error":-1.0,"lean":0.0}

