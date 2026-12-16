extends Node
## Scene-owned checkout presentation. Sheet, orthographic projection and redraws belong
## to the shared actor host. A refused pair leaves the normal character artist in charge.
const Tail=preload("res://assets/characters/skins/fox_guest/daybook.res")
const Dress=preload("res://scripts/characters/daybook_wardrobe.gd")
const Driver=preload("res://scripts/characters/action_cast.gd")
const META=preload("res://scripts/characters/daybook_registration.gd").REG
const LIBRARY=preload("res://assets/characters/actions/daybook.res")

var follow=preload("res://scripts/characters/daybook_followthrough.gd").new()
var sheet
var refresh:Callable
var g
var gate
var v
var slot:=-1
var turn:=-1
var number:=-1
var invoice
var rejected=[]
var cache={}
var pair={}
var active={}
var sprites=[]
var origin=Vector2.ZERO
var pose_tick:=0.
## One same-frame seal for the one admitted shared actor pool.
var admission_serial:=0
var live_paint_serial:=-1
var live_paint_members:Dictionary={}
var live_paint_emitted:Dictionary={}

func reset_visible_paint():
	live_paint_serial=-1
	live_paint_members.clear()
	live_paint_emitted.clear()

func begin_visible_paint(a,entities,street):
	if not host_is_live():return
	if not a.is_visible_in_tree() or g.paused or g.editing or g.save_recovery_blocked or not sheet.paint_enabled():return
	var roles:Dictionary=follow.roles.duplicate()
	for which in active:
		var role=active[which].role
		if roles.has(role.tag):return
		roles[role.tag]=role
	if roles.is_empty():return
	var seen={}
	var unique_slots={}
	var visible=[]
	var actor_entries:Array=entities.duplicate()
	# Adopt only the identical, already-visible actual guest records. Ambient
	# pedestrians may coincidentally share a numeric appearance index.
	for e in street:
		if e.has("guest"):actor_entries.append({"type":"guest","entry":e.guest,"motion_key":"guest_%s"%e.guest.id,"anchor":a.iso(e.position.x,e.position.y)})
	for e in actor_entries:
		if e.type not in ["guest","staff"] or bool(e.get("reach_overlay",false)):continue
		var staff=e.type=="staff"
		var id=int(e.index) if staff else int(e.entry.id)
		var tag=("staff_" if staff else "guest_")+str(id)
		if not roles.has(tag):continue
		var x=roles[tag]
		var raw=("staff_%s"%id) if staff else ("guest_%s"%e.entry.id)
		if raw!=e.motion_key or seen.has(tag) or unique_slots.has(x.idx) or not sheet.paint_slot_valid(tag,x.anchor,x.idx):return
		if not is_instance_valid(x.sk) or x.sk.find_bone(x.info.offer)<0 or x.sk.find_bone(x.info.receive)<0 or x.sk.find_bone(x.info.write)<0:return
		if outfit(e.entry,id,staff)!=x.fit or not x.garment.matches(Dress.COLORS[4 if staff else id%4]):return
		if not staff and v._drink_in_hand(e.entry,g.service_guests.get(id,{})):return
		seen[tag]={"role":x,"raw":raw}
		unique_slots[x.idx]=true
		visible.append({"actor_key":StringName(raw),"part":&"body","anchor":e.anchor+a._presentation_offset})
	if seen.size()!=roles.size():return
	if not sheet.preview_role_paint(a.canvas_stream.frame_id,admission_serial,visible):return
	live_paint_members=seen
	live_paint_serial=admission_serial

func finish_visible_paint(a):
	if live_paint_serial<0 or not host_is_live():return
	if live_paint_emitted.size()!=live_paint_members.size():
		sheet.paint_incomplete(a.canvas_stream.frame_id,live_paint_serial,live_paint_emitted.keys(),live_paint_members.keys())
		return
	sheet.commit_visible_paint(a.canvas_stream.frame_id,live_paint_serial,live_paint_emitted)


func vec(a):return Vector3(a[0],a[1],a[2])
func pose(m):return Transform3D(Basis(vec(m[0]),vec(m[1]),vec(m[2])).transposed(),Vector3(m[0][3],m[1][3],m[2][3]))
func screen(p):return Vector2((p.x-p.z)*sqrt(.5),(p.x+p.z)*sqrt(.125)-p.y*sqrt(.75))

func _has_provider(host,dirty:Callable)->bool:
	if not is_instance_valid(host) or not dirty.is_valid() or not "viewport" in host or not "cell" in host:return false
	var vp=host.viewport
	return is_instance_valid(vp) and vp is SubViewport and vp.is_inside_tree() and not vp.is_queued_for_deletion() and not vp.disable_3d and vp.get_texture()!=null and host.cell==Vector2i(128,200)

func host_is_live()->bool:
	return _has_provider(sheet,refresh)

func prepare(game,lease,host,dirty:Callable)->bool:
	if not _has_provider(host,dirty):return false
	for method in ["acquire","retire","region","foot","target","pin"]:
		if not host.has_method(method):return false
	for method in ["paint_enabled","paint_slot_valid","paint_incomplete","stage_role_pose","preview_role_paint","commit_visible_paint"]:
		if not host.has_method(method):return false
	g=game
	gate=lease
	v=g.illustration
	sheet=host
	refresh=dirty
	return true

func make_entry(fit):
	if sheet.has_method("signed_cast"):
		return sheet.signed_cast(fit,follow.joined(LIBRARY,false),follow.joined(Tail,true) if str(fit).begins_with("fox") else null)
	var garment=Dress.new()
	var scene=garment.make(fit)
	if scene==null:return null
	var rig=scene.get_node(Dress.OUTFITS[fit][1])
	var sk=rig.get_node("Skeleton3D")
	var actor=Driver.new()
	for i in 16:sk.set_bone_pose(i,Transform3D.IDENTITY)
	if not actor.bind(rig,follow.joined(LIBRARY,false),follow.joined(Tail,true) if str(fit).begins_with("fox") else null):
		scene.free()
		return null
	var anchor=Node3D.new()
	anchor.visible=false
	sheet.viewport.add_child(anchor)
	anchor.add_child(scene)
	return {"actor":actor,"sk":sk,"anchor":anchor,"fit":fit,"grip":{},"garment":garment,
		"tag":&"","idx":-1,"facing":-1,"delta":Vector2.ZERO}

func _warm(fit):
	if cache.has(fit):return true
	var entry=make_entry(fit)
	if entry==null:return false
	cache[fit]=entry
	return true

func _register(entry):
	if entry.facing==turn:return true
	var guest=entry.fit in Dress.GUEST
	entry.key=("guest" if guest else "clerk")+"_t"+str(turn)
	entry.info=META.casts[entry.key]
	var registration=pose(entry.info.registration)
	entry.anchor.transform=registration
	entry.offset=registration.origin
	entry.elevation=registration.origin.y
	if not guest:
		for i in range(68,97,2):
			if not entry.actor.sample(entry.key,i/60.,false):return false
			entry.sk.force_update_all_bone_transforms()
			entry.grip[i]=_joint(entry,entry.info.receive)
		entry.actor.clear()
	entry.facing=turn
	return true

func bind_site(place:Dictionary,which:int)->bool:
	release_site()
	if place.is_empty() or which<0 or which>=g.staff_states.size():return false
	if not host_is_live():return false
	turn=int(place.rot)
	# Stage the immutable source, FX banks and role/hand registration without
	# exposing a cabinet, Shop icon or actor role to the stock painter.
	if v.CheckoutArt.prepared_daybook_cell(turn)==null or not gate.warm(turn):return false
	var clerk=Dress.CLERK[posmod(which,3)]
	for fit in [clerk]+Dress.GUEST:
		if not _warm(fit) or not _register(cache[fit]):return false
	number=int(place.id)
	slot=which
	return true

func _reserve(entry,tag):
	var i=sheet.acquire(tag,entry.anchor)
	if i<0:return false
	var foot=Vector2(64,187 if str(entry.fit).begins_with("rabbit") else 166)
	if not sheet.pin(i,foot):
		sheet.retire(tag,entry.anchor)
		return false
	entry.tag=tag
	entry.idx=i
	entry.anchor.basis=pose(entry.info.registration).basis
	entry.elevation=entry.info.registration[1][3]
	entry.anchor.position=sheet.target(i)
	return true

func _retire(entry):
	if entry==null or entry.idx<0:return
	if is_instance_valid(entry.anchor):
		entry.actor.clear()
		entry.anchor.visible=false
		if is_instance_valid(sheet):sheet.retire(entry.tag,entry.anchor)
	entry.idx=-1
	entry.tag=&""

func clear_roles():
	var visible=not active.is_empty()
	for key in pair:
		var entry=pair[key]
		if entry==null or follow.roles.has(entry.tag):continue
		if key=="clerk" and active.has(key) and invoice!=null and gate.note.is_empty() and pose_tick>=482.:
			follow.hand_over(self,entry)
		else:_retire(entry)
	active.clear()
	sprites.clear()
	pair.clear()
	invoice=null
	if visible and refresh.is_valid():refresh.call()

func release_site():
	if gate!=null:gate.clear()
	clear_roles()
	follow.clear(self)
	rejected=[]
	number=-1
	slot=-1

func _exit_tree():
	release_site()
	for entry in cache.values():
		if is_instance_valid(entry.anchor):entry.anchor.queue_free()
	cache.clear()

func outfit(actor,id,staff):
	var options={}
	v.character_appearance.apply_actor(actor,options)
	var role=actor.get("art_role",actor.get("role","customer")) if staff else "customer"
	var shirt=["9cbbbd","c98e83","d6b16b","a9b78a"][id%4] if not staff else {"chef":"739c7f","waiter":"b99578","cleaner":"91b2ad","cashier":"b68b92"}.get(role,"739c7f")
	options["shirt"]=options.get("outfit",shirt)
	options["role"]=role
	options["tool"]=actor.get("art_tool","none")
	options["payload"]=actor.get("art_payload","none")
	return Dress.resolve(posmod(id,3),staff,options)

func owns(ticket):
	if not host_is_live() or ticket!=invoice or ticket==rejected or slot<0 or slot>=g.staff_states.size():return false
	var c=g.staff_states[slot]
	if not is_instance_valid(c.node) or c.node.is_queued_for_deletion() or c.node.get_instance_id()!=ticket[0] or number!=ticket[1]:return false
	var clerk=outfit(c,slot,true)
	if not cache.has(clerk) or clerk!=pair.clerk.fit:return false
	var live=g.Checkout.guest_by_id(g.model,ticket[2])
	var guest=outfit(live,int(ticket[2]),false) if not live.is_empty() else pair.guest.fit
	return guest==pair.guest.fit and cache.has(guest) and pair.guest.garment.matches(Dress.COLORS[int(ticket[2])%4])


func refuse(ticket):
	rejected=ticket
	gate.clear()
	clear_roles()

func matches(c,ticket):
	if rejected==ticket:return false
	if invoice==ticket:return owns(ticket)
	clear_roles()
	var live=g.Checkout.guest_by_id(g.model,ticket[2])
	if live.is_empty():return false
	var clerk=outfit(c,slot,true)
	var guest=outfit(live,int(ticket[2]),false)
	if not cache.has(clerk) or not cache.has(guest):return false
	pair.clerk=follow.checkout(self,clerk,"staff_%s"%slot)
	if pair.clerk==null:return false
	pair.guest=follow.checkout(self,guest,"guest_%s"%ticket[2])
	if pair.guest==null:return false
	return pair.guest.garment.wear(int(ticket[2])%4)

func paw(role,hand):
	return _joint(pair[role],hand)

func _joint(entry,hand):
	var sk=entry.sk
	var world=(sk.global_transform*sk.get_bone_global_pose(sk.find_bone(hand))).origin
	if entry.idx>=0:
		world=world-entry.anchor.position+entry.offset
	return screen(world)

# Apply only to an owned pair. The checked-in registration is in art units;
# the world model, server position, path, ticket and payment clock stay intact.
func stance(key,id,position,stock):
	if invoice==null or not active.has(key) or active[key].id!=id or not owns(invoice):return stock
	var item=g.model.get_item(number)
	if item.get("kind")!="register" or int(item.rot)!=turn:return stock
	var at=Vector2(item.x+.5,item.z+.5)
	var face=gate.expected[key]
	return at+Vector2(face[0],face[1])-position

func sample(actor,display,at):
	var unit=39.*sqrt(2.)
	actor.offset=Vector3(display.x*unit,actor.elevation,display.y*unit)
	actor.delta=display
	if not actor.actor.sample(actor.key,at/60.,false):return false
	actor.sk.force_update_all_bone_transforms()
	return true

func sync():
	if not host_is_live():
		g._withdraw_daybook_register(self)
		if slot>=0:release_site()
		return
	admission_serial+=1
	_sync_checkout()
	if slot>=0 and slot<g.staff_states.size():follow.update(self)
	sheet.stage_role_pose(admission_serial,self)

func _sync_checkout():
	if slot<0:return
	var q=gate.request(g)
	if slot>=g.staff_states.size():
		release_site()
		return
	var c=g.staff_states[slot]
	if c.role!="cashier" or not is_instance_valid(c.node) or c.node.is_queued_for_deletion():
		release_site()
		return
	var cmd=[]
	var role_tick=0.
	var payer={}
	var kind="idle"
	var ticket=[]
	if not q.is_empty():
		kind="settled"
		ticket=q.key
		role_tick=q.phase
		if q.held_bank>=0:role_tick=q.held_bank
		if invoice!=ticket:refuse(ticket);return
		cmd=q.slots
	elif c.job_kind=="take_payment" and c.job_guest_id>=0 and not g.compact_ui.hud._reduced_motion_requested():
		payer=g.Checkout.guest_by_id(g.model,c.job_guest_id)
		if not payer.is_empty():
			var moment=gate.tender_frame(g,payer,c)
			if moment>=0 and int(c.station_id)==number:
				kind="offer"
				# Keep natural 60 Hz arms unless a sampled prop is in contact.
				role_tick=clampf(moment,0.,96.)
				ticket=[c.node.get_instance_id(),int(c.station_id),int(payer.id),int(payer.checkout_ticket),int(payer.checkout_token)]
				var at=mini(80,2*floori((moment+.000001)/2))
				if gate.bank.cells(turn,at).has("pouch"):
					cmd=[["pouch",at]]
					if at<=28 or at>=68 and moment<80.:role_tick=at
	if kind=="idle":
		if invoice!=null:
			if c.job_kind=="take_payment" and c.job_guest_id==invoice[2]:refuse(invoice)
			else:clear_roles()
		return
	var item=g.model.get_item(number)
	if item.get("kind")!="register" or int(item.rot)!=turn:
		release_site()
		return
	if not matches(c,ticket):
		refuse(ticket)
		return
	invoice=ticket
	rejected=[]
	pose_tick=role_tick
	origin=Vector2(item.x+.5,item.z+.5)
	var here=v._render_position("staff_%s"%slot,c.pos)-origin
	if not sample(pair.clerk,here,role_tick):refuse(ticket);return
	if kind=="offer":
		var there=v._render_position("guest_%s"%payer.id,g.Checkout.point(payer))-origin
		if not sample(pair.guest,there,role_tick):refuse(ticket);return
		install("guest",int(payer.id),pair.guest)
	else:
		if active.has("guest"):
			follow.hand_over(self,pair.guest)
			active.erase("guest")
	install("clerk",slot,pair.clerk)
	sprites.clear()
	for x in cmd:
		var name=x[0]
		var cell=gate.bank.cells(turn,x[1])[name]
		var offsets=Vector2.ZERO
		if name=="pouch" and x[1]<=28:
			offsets=paw("guest",pair.guest.info.offer)-cell.anchors.reach
		if (name=="pouch" and x[1]>=68) or name=="tender_glint":
			offsets=paw("clerk",pair.clerk.info.receive)-pair.clerk.grip[x[1]]
		var rect=Rect2(cell.bounds.position+offsets,cell.bounds.size)
		var depth=origin.x+origin.y+.03
		var hand="guest" if name=="pouch" and x[1]<=30 else "clerk"
		if (name=="pouch" or name=="tender_glint" or name=="pen" or name=="pen_glint" or name=="toss_glint") and active.has(hand):
			var rel=active[hand].role.delta
			var root=origin.x+origin.y+rel.x+rel.y
			var fore=root+.16
			var under=root+.14
			# The signed wrist rolls while the pouch is still in the guest's paw.
			# Never let it pass through the till or run back to the guest.
			if name=="pen" and x[1]<=418:
				depth=under
			elif name=="pouch" and x[1]<=14:
				depth=maxf(depth,under)
			else:
				depth=maxf(depth,fore)
		sprites.append({"id":sprites.size(),"slot":name,"tick":x[1],"src":cell,"rect":rect,"depth":depth})
	refresh.call()

func install(key,id,x):
	x.anchor.visible=true
	active[key]={"id":id,"role":x}

func mark(staff,id,species,opts):
	var key="clerk" if staff else "guest"
	var tag=("staff_" if staff else "guest_")+str(id)
	if live_paint_serial<0 or not live_paint_members.has(tag) or opts.get("_daybook_motion_key","")!=live_paint_members[tag].raw:return
	var x=active[key].role if active.has(key) and active[key].id==id else follow.roles.get(tag)
	if x==null:return
	if Dress.resolve(species,staff,opts)!=x.fit or not x.garment.matches(opts.shirt):
		return
	opts.daybook_slot=x.idx
	opts.daybook_tag=tag

func paint(a,opts,staff,reach):
	var key="clerk" if staff else "guest"
	var tag=opts.daybook_tag
	var walking=follow.roles.has(tag)
	var x=follow.roles[tag] if walking else active[key].role
	var i=opts.daybook_slot
	var tr=a._art_transform
	var sign=Vector2(-1 if opts.get("mirror",1.)<0 else 1,1)
	if sign.x<0:a._set_art_matrix(tr.scaled_local(sign))
	if not opts.get("reach_overlay",false):
		var uv=sheet.region(i)
		var lift=screen(Vector3(0,x.elevation,0))
		var box=Rect2(lift-sheet.foot(i)*.5,uv.size*.5)
		a.art_draw_texture_rect_region(sheet.viewport.get_texture(),box,uv,Color(1,1,1,a.opacity))
		if live_paint_emitted.has(tag):
			sheet.paint_incomplete(a.canvas_stream.frame_id,live_paint_serial,[tag,tag],live_paint_members.keys())
		live_paint_emitted[tag]={"slot":i,"serial":live_paint_serial,"root":a.get_global_transform_with_canvas()*a._art_transform,"dest":box,"src":uv,"raw":live_paint_members[tag].raw}
	if sign.x<0:a._set_art_matrix(tr)
	var palm=x.info.offer if not staff else (x.info.receive if pose_tick<=110. else x.info.write)
	var p=(_joint(x,palm)-screen(x.offset))*sign
	var out={"near_hand":p,"carry":p}
	if opts.action in ["taking_payment","paying"]:out["payment_pose"]={"hand":p,"target":reach}
	return out

func queue(a,entities):
	if live_paint_serial<0:return
	if sprites.is_empty() or not host_is_live():return
	var at=a.iso(origin.x,origin.y)
	if not a._render_anchor_visible(at,at):return
	for sprite in sprites:
		entities.append({"type":"bookkeeping","depth":sprite.depth,"entry":sprite,"anchor":at})

func draw_cell(a,e):
	var it=e.entry
	var saved=a._art_transform
	var unit=a.ui_scale*a.zoom*(1.55 if g.wall_detail else 1.)
	a.art_transform(e.anchor,0,Vector2.ONE*unit)
	a.art_draw_texture_rect_region(it.src.texture,it.rect,it.src.region,Color(1,1,1,a.opacity))
	a._set_art_matrix(saved)
