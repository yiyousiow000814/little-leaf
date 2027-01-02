extends SceneTree
const Candidate=preload("res://terrain/places/village_survey.gd")
const Stock=preload("res://terrain/places/stock_village_survey.gd")
const DELETE=[10,16,18,21,22,24,25,26,29,30,32,33,34,35,36,37,38,39,40,41,42,43]
const MOVE={12:Vector3(0,.125,0),14:Vector3(-.02,.004,-.02),15:Vector3(-.03,0,0),17:Vector3(0,-.021,0),19:Vector3(-.07,.114,-.19),20:Vector3(0,.56,0),23:Vector3(-.02,-1.417,0)}
const BASE=4500
var checks:=0
var failures:=0
class Fault:
	extends RefCounted
	var runtime_fault:=false
	var count:=0
	func reject_entries(_reason):
		runtime_fault=true
		count+=1
class TestWorld:
	extends Node3D
	var sky=null
	var mai_batch2=Fault.new()
class TestPlaces:
	extends Node3D
	var mai_batch2_install_ready:=false
	var mai_joint_snapshot={"valid":true}
	var mai_batch2_pair_ready:=false
func ck(ok:bool,label:String):
	checks+=1
	if not ok:failures+=1;print("FAIL ",label)
func _initialize():call_deferred("run")
func by_id(node:Node3D,base:int)->Dictionary:
	var d={}
	for car in node.get_children():
		var k:int=car.registration-base
		ck(not d.has(k),"unique registration "+str(k))
		d[k]=car
	return d
func check_pair(a:Node3D,b:Node3D,delta:Vector3,msg:String):
	ck(a.get_script()==b.get_script() and a.fleet_paint==b.fleet_paint and a.registration==b.registration and a.lamps_auto==b.lamps_auto,msg+" visual identity/registration")
	ck(a.transform.basis==b.transform.basis and (a.transform.origin+delta).distance_to(b.transform.origin)<.00001,msg+" exact pose")
	var ba:StaticBody3D=a.get_child(0);var bb:StaticBody3D=b.get_child(0)
	var sa:CollisionShape3D=ba.get_child(0);var sb:CollisionShape3D=bb.get_child(0)
	ck(ba.collision_layer==16 and ba.collision_mask==0 and bb.collision_layer==ba.collision_layer and bb.collision_mask==ba.collision_mask and sa.shape.size==sb.shape.size and sa.transform==sb.transform and ba.transform==bb.transform,msg+" unmodified collider")
	var ca:Transform3D=a.transform*ba.transform*sa.transform;var cb:Transform3D=b.transform*bb.transform*sb.transform
	ck((ca.origin+delta).distance_to(cb.origin)<.001 and ca.basis==cb.basis,msg+" collider follows same whole root")
func mount_physics(cars:Dictionary,name:String)->Node3D:
	var scene:=Node3D.new();scene.name=name
	for id in cars:
		var car:Node3D=cars[id];var body:StaticBody3D=car.get_child(0)
		car.remove_child(body);body.transform=car.transform*body.transform
		body.set_meta("row_id",id);scene.add_child(body)
	root.add_child(scene);return scene
func ray(pos:Vector3)->Dictionary:
	var world:World3D=root.world_3d
	return world.direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(pos+Vector3.UP*4,pos-Vector3.UP*4,16))
func run():
	var c=Candidate.new();var old=Stock.new();var info=Candidate.survey("wheat")
	c.props[Candidate.MAI_PARKING_SOURCE]=info
	ck(c.mai_author_parking_ready(),"all exact44 preflight")
	var bad=info.duplicate(true);bad.cars[0][1]+=.001
	c.props[Candidate.MAI_PARKING_SOURCE]=bad;ck(not c.mai_author_parking_ready(),"modified row rejected")
	c.props[Candidate.MAI_PARKING_SOURCE]=info
	var badroot:=Node3D.new();ck(not c.park(badroot,bad,null,BASE,true) and badroot.get_child_count()==0,"modified active input mounts nothing");badroot.free()
	var a:=Node3D.new();var b:=Node3D.new();var f:=Node3D.new()
	old.park(a,info,null,BASE);ck(c.park(b,info,null,BASE,true),"candidate whole mount");ck(c.park(f,info,null,BASE,false),"invalid/legacy mode unchanged")
	var A=by_id(a,BASE);var B=by_id(b,BASE);var F=by_id(f,BASE)
	ck(A.size()==43 and B.size()==21 and F.size()==43,"43 original / 21 author / 43 fallback")
	for id in range(44):
		if id==28:ck(not A.has(id) and not B.has(id) and not F.has(id),"historical A07 skip")
		else:
			check_pair(A[id],F[id],Vector3.ZERO,"fallback "+str(id))
			if id in DELETE:ck(not B.has(id),"full absent root + collider "+str(id))
			else:check_pair(A[id],B[id],MOVE.get(id,Vector3.ZERO),"author "+str(id))
	# Compare exact original and authored real StaticBody3D/BoxShape3D in
	# native physics. The Car roots were constructed out of tree because the
	# local fixture lacks stock car0/1/2.res; physical shapes are actual.
	var orig_scene=mount_physics(A,"OldCollision")
	await physics_frame;await physics_frame
	for id in A:
		var hit=ray(A[id].transform.origin)
		ck(not hit.is_empty() and hit.collider.get_meta("row_id")==id,"old native hull ray "+str(id))
	root.remove_child(orig_scene);orig_scene.free()
	var new_scene=mount_physics(B,"NewCollision")
	await physics_frame;await physics_frame
	for id in DELETE:ck(ray(A[id].transform.origin).is_empty(),"retired native hull ray clear "+str(id))
	for id in B:
		var hit=ray(B[id].transform.origin)
		ck(not hit.is_empty() and hit.collider.get_meta("row_id")==id,"authored native hull ray "+str(id))
	root.remove_child(new_scene);new_scene.free();a.free();b.free();f.free()
	# Actual focus lifecycle in an out-of-tree host: same root only, authored
	# generation changes once, other source default doesn't change its mode.
	var W=TestWorld.new();var P=TestPlaces.new();W.add_child(P)
	var C=Candidate.new();C.props[Candidate.MAI_PARKING_SOURCE]=info
	var eye:=Vector3(7380,69,8530)
	C.focus(P,eye);ck(P.get_child_count()==1 and C.live[Candidate.MAI_PARKING_SOURCE].get_child_count()==43,"legacy initial")
	var legacy_id=C.live[Candidate.MAI_PARKING_SOURCE].get_instance_id()
	P.mai_batch2_install_ready=true;P.mai_batch2_pair_ready=true;C.focus(P,eye)
	ck(P.get_child_count()==1 and C.live[Candidate.MAI_PARKING_SOURCE].get_child_count()==21 and not is_instance_id_valid(legacy_id),"author sync switches no old")
	var author_id=C.live[Candidate.MAI_PARKING_SOURCE].get_instance_id();C.focus(P,eye);ck(C.live[Candidate.MAI_PARKING_SOURCE].get_instance_id()==author_id,"same generation no rebuild")
	P.mai_batch2_pair_ready=false;C.focus(P,eye);ck(P.get_child_count()==1 and C.live[Candidate.MAI_PARKING_SOURCE].get_child_count()==43 and not is_instance_id_valid(author_id),"published stock fallback")
	C.props[Candidate.MAI_PARKING_SOURCE]=bad;P.mai_batch2_pair_ready=true;C.focus(P,eye)
	ck(P.get_child_count()==0 and not C.live.has(Candidate.MAI_PARKING_SOURCE) and W.mai_batch2.runtime_fault and W.mai_batch2.count==1 and C.mai_parking_failed,"active invalid sticky HOLD no legacy duplicate")
	C.focus(P,eye);ck(P.get_child_count()==0 and W.mai_batch2.count==1,"sticky refuses remount")
	W.free()
	print("MAI_PARKING_NATIVE old=43 new=21 deleted=22 moved=7 legacy=43 native_old_rays=43 native_deleted_clear=22 native_new_rays=21 checks=",checks," failures=",failures)
	quit(0 if failures==0 else 1)
