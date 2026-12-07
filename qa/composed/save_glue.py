from pathlib import Path
import sys
root=Path(sys.argv[1])
def patch(path,pairs):
 p=root/path
 s=p.read_text()
 for a,b in pairs:
  assert s.count(a)==1,(path,a)
  s=s.replace(a,b,1)
 p.write_text(s)
patch("scripts/core/cafe_model.gd",[
 ("func _encode_stock_save_data()->Dictionary:","func _encode_stock_save_data(parking_writer:Callable=Callable())->Dictionary:"),
 ('''	var parking=codec.encode({"format":Parking.FORMAT,"owned":parking_owned,"paid_cost":parking_paid_cost,"visits":parking_visits})
	var parking_check=Parking.validate(parking,customers,outside_queue,_next_customer_id,operating_open)
	if not parking_check.ok:return _save_data_error(str(parking_check.error))''','''	var parking:Dictionary
	if parking_writer.is_valid():
		var native_parking:Dictionary=parking_writer.call(self,codec)
		if not native_parking.ok:return _save_data_error(str(native_parking.error))
		parking=native_parking.encoded
	else:
		parking=codec.encode({"format":Parking.FORMAT,"owned":parking_owned,"paid_cost":parking_paid_cost,"visits":parking_visits})
		var parking_check=Parking.validate(parking,customers,outside_queue,_next_customer_id,operating_open)
		if not parking_check.ok:return _save_data_error(str(parking_check.error))'''),
 ("func _load_stock_save_data(data:Dictionary, original_payload:String, allow_enclosed_staff:bool=false)->bool:","func _load_stock_save_data(data:Dictionary, original_payload:String, allow_enclosed_staff:bool=false,parking_reader:Callable=Callable())->bool:"),
 ('''	var parking_check=Parking.validate(data.get("parking",Parking.empty_state()),runtime_state.customers,queue_check.visitors,int(runtime_state.next_customer_id),saved_open)
	if not parking_check.ok:return _fail(str(parking_check.error))''','''	var parking_check:Dictionary={}
	if not parking_reader.is_valid():
		parking_check=Parking.validate(data.get("parking",Parking.empty_state()),runtime_state.customers,queue_check.visitors,int(runtime_state.next_customer_id),saved_open)
		if not parking_check.ok:return _fail(str(parking_check.error))'''),
 ('''	# Imported openings keep their exact saved aperture and complete support.
	finish_decoration_session()''','''	if parking_reader.is_valid():
		# Do not use live-room geometry for the proposed file's visitors.
		# This shadow is populated only with stock-validated loaded topology.
		geometry.items=validated.duplicate(true)
		geometry.built_walls.assign(checked_walls.walls)
		geometry.wall_attachments.assign(checked_attachments.attachments)
		geometry.owned_parcels=saved_parcels.duplicate(true)
		geometry._sync_floor_bounds()
		parking_check=parking_reader.call(data.get("parking"),geometry,runtime_state.customers,queue_check.visitors,int(runtime_state.next_customer_id),saved_open)
		if not parking_check.ok:return _fail(str(parking_check.error))
	# Imported openings keep their exact saved aperture and complete support.
	finish_decoration_session()'''),
 ('''	parking_owned=parking_check.state.owned;parking_paid_cost=int(parking_check.state.paid_cost);parking_visits.assign(parking_check.state.visits)''','''	parking_owned=parking_check.state.owned;parking_paid_cost=int(parking_check.state.paid_cost);parking_visits.assign(parking_check.state.visits)
	indoor_trial=parking_check.get("indoor",{})''')
])
patch("scripts/persistence/native_indoor_trial_save.gd",[
 ('\tfor row in m.customers+m.outside_queue+m.parking_visits:', '\tfor row in m.customers+m.outside_queue+([] if linked else m.parking_visits):'),
 ('const Contract=preload("res://scripts/persistence/cafe_save_contract.gd")','''const Contract=preload("res://scripts/persistence/cafe_save_contract.gd")
const Party=preload("res://parking_native_pack.gd")
const PartyCodec=preload("res://parking_v2.gd")'''),
 ('''	return {"id":row.id,"phase":row.phase,"at":[row.x,row.z],"heading":_array(row.heading),''','''	var encoded={"id":row.id,"phase":row.phase,"at":[row.x,row.z],"heading":_array(row.heading),'''),
 ('''		"route":route,"route_index":row.route_index}

static func _decode_row(m, j:Variant)->Variant:''','''		"route":route,"route_index":row.route_index}
	if row.has("parking_car_id"):encoded.parking_car_id=row.parking_car_id
	return encoded

static func _decode_row(m, j:Variant, composed:bool=false)->Variant:'''),
 ('''	if not j is Dictionary or j.size()!=FIELDS.size():return null''','''	if not j is Dictionary:return null
	var linked:bool=j.has("parking_car_id")
	if j.size()!=FIELDS.size()+int(linked) or (linked and (not composed or not m._valid_int(j.parking_car_id,1,2147483647))):return null'''),
 ('''	if m.parking_owned:return null''','''	if m.parking_owned and not composed:return null'''),
 ('''		if m._indoor_trial_exit_route(p,float(j.origin_z)).is_empty():return null''','''		if m._indoor_trial_exit_route(p,float(j.origin_z),linked).is_empty():return null'''),
 ('''		if not route[-1].is_equal_approx(Vector2(m.ARRIVAL_LANE_X,float(j.origin_z))):return null''','''		var goal:Vector2=m.Parking.HANDOFF if linked else Vector2(m.ARRIVAL_LANE_X,float(j.origin_z))
		if not route[-1].is_equal_approx(goal):return null'''),
 ('''	return {"id":int(j.id),"phase":j.phase,"x":p.x,"z":p.y,"heading":h,"wait_seconds":float(j.wait_seconds),''','''	var result={"id":int(j.id),"phase":j.phase,"x":p.x,"z":p.y,"heading":h,"wait_seconds":float(j.wait_seconds),'''),
 ('''		"route":route,"route_index":index,"seated":false,"waiting":is_wait,"table_id":-1,"chair_id":-1}

static func _interior''','''		"route":route,"route_index":index,"seated":false,"waiting":is_wait,"table_id":-1,"chair_id":-1}
	if linked:result.parking_car_id=int(j.parking_car_id)
	return result

static func _interior'''),
 ('''		if _decode_row(model,encoded)==null:''','''		if _decode_row(model,encoded,model.parking_owned)==null:'''),
 ('''	var b:Dictionary=model._encode_stock_save_data()''','''	var b:Dictionary=model._encode_stock_save_data(Callable(Party,"pack") if model.parking_owned else Callable())'''),
 ('''	if not model._load_stock_save_data(obj.base,JSON.stringify(obj.base,"\\t",true,true)):return null
	if not obj.indoors.is_empty():''','''	var raw:Variant=obj.base.get("parking")
	var composed:bool=raw is Dictionary and raw.get("format")==PartyCodec.FORMAT
	var parking_reader:=_read_clean_parking.bind(obj.indoors) if composed else Callable()
	if not model._load_stock_save_data(obj.base,JSON.stringify(obj.base,"\\t",true,true),false,parking_reader):return null
	if not composed and not obj.indoors.is_empty():'''),
])
with (root/"scripts/persistence/native_indoor_trial_save.gd").open("a") as f:
 f.write('''

static func _read_clean_parking(raw:Variant,geometry,customers:Array,queue:Array,next:int,open:bool,rows:Array)->Dictionary:
	var indoor:Dictionary={}
	geometry.customers.assign(customers)
	geometry.outside_queue.assign(queue)
	geometry._next_customer_id=next
	if not rows.is_empty():
		var decoded:Variant=_decode_row(geometry,rows[0],true)
		if decoded==null:return {"ok":false,"error":"Invalid joined native indoor route"}
		indoor=decoded
	return Party.load_checked(raw,geometry,customers,queue,next,open,indoor)
''')
patch("scripts/main.gd",[
 ('	if not model.save(SAVE_FILE):','''	var wrote:bool=IndoorTrialSave.save_trial(model,true) if model.indoor_trial_enabled else model.save(SAVE_FILE)
	if not wrote:''')
])
