from pathlib import Path
import sys
g=Path(sys.argv[1])/'scripts/rendering'
def edit(name,changes):
    p=g/name
    s=p.read_text()
    for a,b in changes:
        assert s.count(a)==1,(name,a,s.count(a))
        s=s.replace(a,b,1)
    p.write_text(s)

art_anchor='\t\t\tcharacter(Vector2.ZERO,int(e.get("index",d.get("id",1))),e.type=="staff",moving,seated,action,progress,reach,direction,payload,str(d.get("art_tool","none")),pose,str(d.get("art_role",d.get("role","chef"))))'
art_tramp='''		var qa_hand:Dictionary={}
		if e.type=="staff" and is_instance_valid(game) and game.has_meta("stove_qa"):
			var qa:Dictionary=game.get_meta("stove_qa")
			if int(e.index)==int(qa.actor):
				if qa.mode=="none":continue
				qa_hand={"wrist":Vector2(qa.wrist.x*face,qa.wrist.y),"dish":Vector2(qa.dish.x*face,qa.dish.y),"show_plate":qa.mode in ["full","accent"],"accent":qa.mode in ["accent","accent_body"]}
				pose.stove_qa_hand=qa_hand
				payload="none"
'''.replace('\n\t\t','\n\t\t\t')
art_tramp='\t'+art_tramp
edit('illustrated_cafe.gd',[(art_anchor,art_tramp+art_anchor),
('func _stove_vessel_motion(item_id:int)->Dictionary:\n','''func _stove_vessel_motion(item_id:int)->Dictionary:
	if is_instance_valid(game) and game.has_meta("stove_qa"):
		var qa:Dictionary=game.get_meta("stove_qa")
		if item_id==int(qa.stove_id):return {"pot":qa.pot,"lid":qa.pot,"steam_age":-1.0}
'''),
('func _stove_heat(item_id:int,rotation:int):\n','''func _stove_heat(item_id:int,rotation:int):
	if is_instance_valid(game) and game.has_meta("stove_qa"):
		var qa:Dictionary=game.get_meta("stove_qa")
		if item_id==int(qa.stove_id):
			var k=FurnitureArt.KitchenGeometry
			for x in [-.13,.13]:
				var a=k.surface(Vector2(x,-.43),31.,rotation)
				var b=k.surface(Vector2(x,-.43),34.+float(qa.park_lift),rotation)
				var tip=k.surface(Vector2(x,.26),34.+float(qa.park_lift),rotation)
				line(a,b,"627b70",1.25)
				line(b,tip,"8fa395",1.25)
			for x in [-.15,.15]:
				var q=Vector2(x,float(qa.plate_z))
				line(k.surface(q,31.,rotation),k.surface(q,33.,rotation),"6d8677",1.2)
''')])
edit('directional_character_art.gd',[
(' var near_tip=near_shoulder+(near_target-near_shoulder).normalized()*10.5\n',''' var near_tip=near_shoulder+(near_target-near_shoulder).normalized()*10.5
 var qa:Dictionary=settings.get("stove_qa_hand",{})
 if not qa.is_empty():
  var qa_target:Vector2=qa.wrist-legs.body
  near_tip=near_shoulder+(qa_target-near_shoulder).limit_length(10.5)
  if bool(qa.accent):cloth="1c2931"
'''),
('  else:a._action_prop(origin,carry,action,t,payload,tool,work_hand,near_tip,floor)\n if not overlay:', '''  else:a._action_prop(origin,carry,action,t,payload,tool,work_hand,near_tip,floor)
  if not qa.is_empty() and bool(qa.show_plate):
   # The plate and wearer use the same CanvasItem, transform and draw slot.
   a._plate(origin+qa.dish-legs.body,1.0,false)
 if not overlay:''')
])
