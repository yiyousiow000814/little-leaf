extends RefCounted
## The presentation lease cannot delay service or update the wallet.
## No display node, save field, shared clock, wallet observer, or scheduler lock.
var artist_id:int
var note:Dictionary={}
var flash:float=-1.0
var flourish:float=-1.0
var moved:bool=false

func _init(artist):
	artist_id=artist.get_instance_id()

func clear():
	note={};flash=-1.0;flourish=-1.0;moved=false

func _available(g)->bool:
	return not g.editing and not g.save_recovery_blocked and is_instance_valid(g.illustration) and is_instance_valid(g.illustration.furniture_art) and artist_id==g.illustration.furniture_art.get_instance_id()

func _same_order(guest,cashier,id:int)->bool:
	return guest.phase=="paying" and not guest.paid and guest.settlement_mode=="register" and int(guest.checkout_register_id)==id and int(guest.checkout_ticket)>0 and int(guest.checkout_token)>0 and cashier.role=="cashier" and cashier.on_duty and cashier.job_kind=="take_payment" and int(cashier.job_guest_id)==int(guest.id) and int(cashier.job_token)==int(guest.checkout_token) and int(cashier.station_id)==id

func tender_frame(g,guest,cashier)->float:
	# Pouch position/arm transform only. Never sample the source blink or
	# pouch fade on this channel: those source keys predate actual payment.
	if not _available(g) or not _same_order(guest,cashier,int(cashier.station_id)):return -1.0
	if g.model.layout_held("guests",int(guest.id)) or cashier.art_action!="taking_payment":return -1.0
	return 96.0*g.illustration.CheckoutArt.guest_progress(g,guest)

func capture(g,slot:int,guest,item)->Dictionary:
	var c=g.staff_states[slot]
	if not _available(g) or item.kind!="register" or not _same_order(guest,c,int(item.id)):return {}
	if c.art_action!="taking_payment" or int(c.art_target_id)!=int(item.id) or c.art_phase<1.0:return {}
	if int(g.service_guests[int(guest.id)].token)!=int(c.job_token) or g.compact_ui.hud._reduced_motion_requested():return {}
	var a=g.illustration
	var at=g.Checkout.point(guest)
	return {"register":int(item.id),"bounds":g.model.furniture_bounds(item),"rotation":int(item.rot),
		"model":g.model.get_instance_id(),"slot":slot,"worker":c.node.get_instance_id(),"clerk":c.pos,
		"guest":int(guest.id),"ticket":int(guest.checkout_ticket),"token":int(c.job_token),"front":at,
		"clerk_display":a._render_position("staff_%s"%slot,c.pos),"guest_display":a._render_position("guest_%s"%guest.id,at)}

func _valid_order(g,d:Dictionary)->bool:
	if not _available(g) or d.model!=g.model.get_instance_id() or d.slot>=g.staff_states.size():return false
	var c=g.staff_states[d.slot]
	if c.node.get_instance_id()!=d.worker or c.role!="cashier" or not c.on_duty or c.job_kind!="" or c.pos.distance_to(d.clerk)>=.03 or g.model.layout_held("staff",d.slot):return false
	var item=g.model.get_item(d.register)
	return item.get("kind","")=="register" and int(item.rot)==d.rotation and g.model.furniture_bounds(item)==d.bounds

func _leaving(g,d:Dictionary):
	var guest=g.Checkout.guest_by_id(g.model,d.guest)
	if guest.is_empty() or not guest.paid or guest.phase!="leaving" or guest.settlement_mode!="register" or g.model.layout_held("guests",d.guest):return {}
	if int(guest.checkout_ticket)!=d.ticket or int(guest.checkout_token)!=d.token or int(guest.checkout_register_id)!=d.register:return {}
	return guest

var expected:Dictionary
var bank=preload("res://scripts/rendering/daybook_layers.gd").new()
var subject=""
var anchor=Vector2.ZERO
var frozen_face={}
var turn:=-1
var marker:Vector2

func warm(facing:int):
	if turn==facing:return true
	if not bank.prepare(facing):return false
	turn=facing
	var bindings=preload("res://scripts/characters/daybook_registration.gd").REG.casts
	expected={}
	for role in ["guest","clerk"]:
		var m=bindings[role+"_t"+str(turn)].registration
		expected[role]=[m[0][3]/(39.*sqrt(2.)),m[2][3]/(39.*sqrt(2.))]
	marker=Vector2(expected.guest[0],expected.guest[1]).normalized()
	return true

func can_show(g,d):
	if d.is_empty() or not is_instance_valid(g.illustration.daybook_player):return false
	var player=g.illustration.daybook_player
	return player.owns([d.worker,d.register,d.guest,d.ticket,d.token])

func _same_site(g,d:Dictionary)->bool:
	if d.is_empty() or not can_show(g,d):return false
	if g._daybook!=self or int(d.rotation)!=turn or int(d.slot)>=g.staff_states.size():return false
	var c=g.staff_states[d.slot]
	if not is_instance_valid(c.node) or c.node.is_queued_for_deletion() or not c.node.is_inside_tree():return false
	if not _valid_order(g,d) or g.compact_ui.hud._reduced_motion_requested():return false
	var item=g.model.get_item(d.register)
	var back=g.Checkout.rear(g.model,item)
	if c.pos!=d.clerk or c.destination!=back or c.index<c.path.size() or c.blocked_reason!="" or c.art_payload!="none" or c.art_tool!="none":return false
	if c.art_action not in ["taking_payment","standby"] or int(c.art_target_id)!=d.register:return false
	if c.art_action=="standby" and int(c.idle_home_id)!=d.register:return false
	if g.model.cell_center(back).distance_to(c.pos)>.00001 or not g._staff_walkable(back) or g.model.edge_blocked(Vector2i(item.x,item.z),back):return false
	var face=g.illustration.character_facings.get(subject,{})
	return face==frozen_face and not face.is_empty() and face.back==(marker.x+marker.y<0) and face.mirror==(-1. if marker.x-marker.y<0 else 1.)

func accepted(g,d:Dictionary,at:float):
	clear()
	if d.is_empty():return
	subject="staff_%s"%d.slot
	frozen_face=g.illustration.character_facings.get(subject,{}).duplicate()
	if not _same_site(g,d):return
	var guest=_leaving(g,d)
	if guest.is_empty() or guest.departure_blocked:return
	var origin=Vector2(d.bounds.position)+Vector2(.5,.5)
	for k in ["clerk","guest"]:
		var seen=d.clerk_display if k=="clerk" else d.guest_display
		var goal=origin+Vector2(expected[k][0],expected[k][1])
		if seen.distance_to(goal)>.00001:return
	note=d
	note.at=at
	anchor=d.clerk_display

func advance(g):
	if not _same_site(g,note):clear();return
	var age=(g.animation_time-note.at)*60.
	if age>386.000001 or age<-.000001:clear();return
	var payer=g.Checkout.guest_by_id(g.model,note.guest)
	if payer.is_empty():
		if not moved:clear();return
	elif _leaving(g,note).is_empty() or payer.departure_blocked:
		clear()
		return
	elif not moved:
		var distance=g.Checkout.point(payer).distance_to(note.front)
		if age>.000001 and (float(payer.elapsed)<=0. or distance==0.):clear();return
		moved=distance>.01 and float(payer.elapsed)>0.
	flash=78.+age if age<=19.000001 else -1.
	if moved and age+.000001>=19.:flourish=minf(482.,96.+age)
	elif age>19.000001:clear()

func offer(g,natural):
	if not _same_site(g,note):clear();return
	var c=g.staff_states[note.slot]
	if c.art_action!="standby":return
	if not moved or not natural.has(subject) or natural[subject]!=Vector2.ZERO or g.illustration._render_position(subject,c.pos).distance_to(anchor)>.00001:
		clear();return
	# Request only the existing offset; never set c.pos, route, art_action, heading, or actor node.
	natural[subject]=anchor-c.pos
func resolve(g,shared,natural):
	if shared.has(subject):
		if g.staff_states[note.slot].art_action=="standby":natural[subject]=Vector2.ZERO
		clear()

func _append(out,t:float,accept:PackedStringArray,skip:PackedStringArray):
	var tick=2*floori((t+.000001)/2.)
	for name in bank.cells(turn,tick):
		if name in skip or (not accept.is_empty() and name not in accept):continue
		out.append([name,tick])

func request(g):
	if note.is_empty():return {}
	if not _same_site(g,note) or g.illustration._render_position(subject,g.staff_states[note.slot].pos).distance_to(anchor)>.00001:
		clear();return {}
	var phase=96.0+(g.animation_time-note.at)*60.
	var props=[]
	if flash>=0:
		_append(props,maxf(80,flash),["pouch"],[])
		_append(props,flash,["tender_glint"],[])
	if flourish>=0 and moved:_append(props,flourish,[],["tender_glint"])
	var even=2*floori((phase+.000001)/2)
	return {"key":[note.worker,note.register,note.guest,note.ticket,note.token],"slots":props,"phase":phase,"held_bank":even if even>=174 and even<=418 else -1}
