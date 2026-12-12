extends SceneTree

const Harness=preload("res://tests/rendering/test_standby_native_retention.gd")
const Pick=preload("res://scripts/rendering/cafe_character_pick_geometry.gd")
const Character=preload("res://scripts/rendering/directional_character_art.gd")
class Artist extends Harness.Recorder:
	var tints=[]
	func col(c):
		if c is String and not tints.has(c):tints.append(c)
		return super.col(c)

var checks=0
var failures=[]

func check(ok:bool, message:String):
	checks+=1
	if not ok and not failures.has(message):failures.append(message)

func _initialize():run.call_deferred()

func run():
	var art=Artist.new()
	art.use_native_object_nodes=false
	art.use_retained_geometry=false
	art.use_cached_heads=false
	art.art_transform(Vector2.ZERO)
	var catalog=art.character_appearance
	var image=Image.create(8,8,false,Image.FORMAT_RGBA8)
	image.fill(Color.WHITE)
	image.set_pixel(1,1,Color.TRANSPARENT)
	var texture=ImageTexture.create_from_image(image)
	var grip=Rect2(-4,-4,8,8)
	var cap=Rect2(-4,-66,8,8)
	check(not catalog.register_species("extra",3,Color.WHITE,Color.BLACK),"Unsupported shape must not wrap into rabbit")
	check(catalog.register_species("extra",Character.Appearance.Shape.BEAR,Color("ffbb22"),Color("995511")),"Fourth species")
	check(not catalog.register_species("extra",0,Color.WHITE,Color.BLACK),"No duplicate definitions")
	check(catalog.register_shirt("uniform",Color("3366cc")),"Shirt definition")
	check(catalog.register_attachment("cap","hat",texture,cap,Rect2(-5,-67,8,8)),"Headwear definition")
	check(not catalog.register_attachment("pouch","payload",texture,cap,grip),"Grip must lie within both views")
	check(not catalog.register_attachment("plate","payload",texture,grip,grip),"Do not override service payloads")
	check(catalog.register_attachment("pouch","payload",texture,grip,Rect2(-5,-3,8,8)),"Payload definition")
	var actor={"art_species":"extra","art_shirt":"uniform","art_hat":"cap","art_payload":"pouch"}
	var saved=actor.duplicate(true)
	var pick=Pick.new()
	for back in [true,false]:
		for mirror in [1.0,-1.0]:
			var pose={"view_back":back,"mirror":mirror}
			var control_pose=pose.duplicate()
			catalog.apply_actor({"art_species":"extra"},pose)
			check(art._character_bubble_anchor(3,false,false,pose)==art._character_bubble_anchor(2,false,false,control_pose),"Actor 3 inherits bear bounds")
			check(art._character_bubble_anchor(3,false,false,pose)!=art._character_bubble_anchor(0,false,false,control_pose),"No rabbit alias")
			catalog.apply_actor(actor,pose)
			check(is_equal_approx(art._character_bubble_anchor(3,true,false,pose).y,-74.0 if back else -73.0),"Hat clears bubble")
			for step in 17:
				var t=step/16.0
				pose.phase=t
				art.commands=[]
				art.tints=[]
				art.art_transform(Vector2.ZERO,0,Vector2(mirror,1))
				art.character(Vector2.ZERO,3,true,true,false,"walking",t,Vector2.ZERO,Vector2.RIGHT,"pouch","none",pose)
				if step==0:check(art.tints.has("ffbb22") and art.tints.has("995511") and art.tints.has("3366cc"),"Palette and shirt reach live artist")
				var attachments=art.commands.filter(func(command):return command[0]=="art_draw_texture_rect_region")
				check(attachments.size()==2,"Live character draws exactly one pouch and one cap")
				if attachments.size()!=2:continue
				var paw=attachments[0][2]
				var hat=attachments[1][2]
				var expected=Character.new().draw(art,Vector2.ZERO,2,back,true,t,true,false,{"action":"walking","payload":"pouch"})
				check((paw[1].position+ (Vector2(5,3) if back else Vector2(4,4))).is_equal_approx(expected.near_hand),"Payload follows solved paw, not target")
				check(hat[1].position.is_equal_approx(expected.body+(Vector2(-5,-67) if back else cap.position)),"Head attachment follows body")
				check(attachments[0][1].x.x==mirror and attachments[1][1].x.x==mirror,"Both attachments inherit actor mirror")
				var images={texture:image}
				check(pick.command_hit(&"draw_texture_rect_region",paw,expected.near_hand,1.0,Transform2D.IDENTITY,null,images)==Pick.HIT,"Opaque grip occludes litter")
				check(pick.command_hit(&"draw_texture_rect_region",paw,paw[1].position+Vector2(1.5,1.5),1.0,Transform2D.IDENTITY,null,images)==Pick.CLEAR,"Transparent texel remains clear")
			for action in ["walking","cooking","sweeping","taking_payment","eating","standby"]:
				for step in 17:
					var t=step/16.0
					var settings={"action":action,"progress":t,"seat_mix":1.0 if action=="eating" else 0.0,"mirror":mirror,"cooking_elapsed":t*2}
					var walking=action=="walking"
					var staff=action!="eating"
					art.commands=[]
					var control=Character.new().draw(art,Vector2.ZERO,2,back,walking,t,staff,false,settings)
					catalog.apply_actor({"art_species":"extra"},settings)
					var actual=Character.new().draw(art,Vector2.ZERO,2,back,walking,t,staff,false,settings)
					check(actual==control,"Compatible rig preserves all contacts for "+action)
			for overlay in [false,true]:
				pose.reach_overlay=overlay
				pose.hide_reach=not overlay
				art.commands=[]
				art.character(Vector2.ZERO,3,true,true,false,"walking",.5,Vector2.ZERO,Vector2.RIGHT,"pouch","none",pose)
				var layers=art.commands.filter(func(cmd):return cmd[0]=="art_draw_texture_rect_region")
				check(layers.size()==1 and (layers[0][2][1].position.y>-40)==overlay,"Split depth draws cap with body and pouch with reach")
	await check_retention(art,actor)
	check(actor==saved,"Painter cannot mutate simulation state")
	art.free()
	print("CHARACTER_APPEARANCE_RESULT ",JSON.stringify({"checks":checks,"failures":failures}))
	quit(0 if failures.is_empty() else 1)


func check_retention(art, actor):
	var fixture=Harness.Fixture.new()
	art.game=fixture
	art.use_native_object_nodes=true
	root.add_child(art)
	art.canvas_stream.active=true
	var previous=0
	var had_costume=false
	for state in [{},actor,actor,{}]:
		var pose={}
		art.character_appearance.apply_actor(state,pose)
		art.canvas_stream.cursor=0
		art.character(Vector2.ZERO,3,true,false,false,"standby",.25,Vector2.ZERO,Vector2.RIGHT,"none","none",pose)
		var owner=art.native_object_nodes[0]
		var dressed=not state.is_empty()
		if previous==0 or had_costume!=dressed:
			check(owner.paint_revision>previous,"Costume change invalidates retained actor")
		else:
			check(owner.paint_revision==previous,"Stable costume reuses retained actor")
		previous=owner.paint_revision
		had_costume=dressed
		await process_frame
		await process_frame
		var layers=owner.get_meta("proof_commands").filter(func(cmd):return cmd[0]=="art_draw_texture_rect_region")
		check(layers.size()==int(not state.is_empty()),"No stale hat after retained repaint")
	art.game=null
	fixture.free()
