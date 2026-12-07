extends RefCounted

const Contract=preload("res://scripts/persistence/cafe_save_contract.gd")
const VERSION:=20
const FORMAT:="little_leaf.native_indoor_wait.v1"
const PATH:="user://little_leaf_cafe_native_indoor_wait_v20.json"
const MAX_BYTES:=1048576
const MAX_POINTS:=384
const FIELDS:=["id","phase","at","heading","wait_seconds","origin_z","entry_cell","entry_outside","entry_direction","route","route_index"]

static func _point(v:Variant)->Variant:
	if not v is Array or v.size()!=2:return null
	for n in v:
		if not (n is float or n is int) or not is_finite(float(n)) or absf(float(n))>128.0:return null
	return Vector2(float(v[0]),float(v[1]))

static func _array(p:Vector2)->Array:
	return [p.x,p.y]

static func _row_json(row:Dictionary)->Dictionary:
	var route:Array=[]
	for p in row.route:route.append(_array(p))
	return {"id":row.id,"phase":row.phase,"at":[row.x,row.z],"heading":_array(row.heading),
		"wait_seconds":row.wait_seconds,"origin_z":row.origin_z,"entry_cell":_array(Vector2(row.entry_cell)),
		"entry_outside":_array(Vector2(row.entry_outside)),"entry_direction":_array(Vector2(row.entry_direction)),
		"route":route,"route_index":row.route_index}

static func _decode_row(m, j:Variant)->Variant:
	if not j is Dictionary or j.size()!=FIELDS.size():return null
	for name in FIELDS:
		if not j.has(name):return null
	if not m._valid_int(j.id,1,m._next_customer_id-1) or not j.phase in ["walk_in","indoor_wait","walk_out"]:return null
	for row in m.customers+m.outside_queue+m.parking_visits:
		if int(row.id)==int(j.id):return null
	# The trial never admits a parking-linked guest. Persist only its supported world.
	if m.parking_owned:return null
	for n in [j.wait_seconds,j.origin_z]:
		if not (n is float or n is int) or not is_finite(float(n)):return null
	if float(j.wait_seconds)<0.0 or float(j.wait_seconds)>86400.0 or float(j.origin_z) not in [-m.OutsideQueue.END,m.OutsideQueue.END]:return null
	var p:Variant=_point(j.at)
	var h:Variant=_point(j.heading)
	var c:Variant=_point(j.entry_cell)
	var o:Variant=_point(j.entry_outside)
	var d:Variant=_point(j.entry_direction)
	if p==null or h==null or c==null or o==null or d==null:return null
	if h.length_squared()>1.001 or (h.length_squared()>.00001 and absf(h.length_squared()-1.0)>.001):return null
	if c!=Vector2(Vector2i(c)) or o!=Vector2(Vector2i(o)) or d!=Vector2(Vector2i(d)):return null
	var matched:=false
	for e in m.boundary_entries():
		if e.cell==Vector2i(c) and e.outside==Vector2i(o) and e.direction==Vector2i(d):matched=true
	if not matched:return null
	if not j.route is Array or j.route.is_empty() or j.route.size()>MAX_POINTS or not m._valid_int(j.route_index,0,j.route.size()):return null
	var route:Array[Vector2]=[]
	for raw in j.route:
		var pt:Variant=_point(raw)
		if pt==null:return null
		if not _supported_point(m,pt):return null
		route.append(pt)
	if not _supported_point(m,p):return null
	var index:int=int(j.route_index)
	var is_wait:bool=j.phase=="indoor_wait"
	if is_wait:
		if index!=route.size() or not p.is_equal_approx(route[-1]) or not _interior(m,p):return null
	else:
		if index==route.size():return null
		if index>0:
			var from:=route[index-1]
			var to:=route[index]
			if p.distance_to(Geometry2D.get_closest_point_to_segment(p,from,to))>.001:return null
		if not m._indoor_trial_route_clear(p,route.slice(index)):return null
	if j.phase=="walk_out":
		if not route[-1].is_equal_approx(Vector2(m.ARRIVAL_LANE_X,float(j.origin_z))):return null
	elif not _interior(m,route[-1]):return null
	return {"id":int(j.id),"phase":j.phase,"x":p.x,"z":p.y,"heading":h,"wait_seconds":float(j.wait_seconds),
		"origin_z":float(j.origin_z),"entry_cell":Vector2i(c),"entry_outside":Vector2i(o),"entry_direction":Vector2i(d),
		"route":route,"route_index":index,"seated":false,"waiting":is_wait,"table_id":-1,"chair_id":-1}

static func _interior(m,p:Vector2)->bool:
	var cell:=Vector2i(floori(p.x),floori(p.y))
	if not m.is_floor_owned(cell):return false
	var item:Dictionary=m.item_at(cell.x,cell.y)
	return item.is_empty() or item.kind=="rug"

static func _supported_point(m,p:Vector2)->bool:
	# Prototype accepts the existing west approach only; other corridors need a
	# validated topology receipt rather than permissive coordinate bounds.
	if p.x>=0.0:return _interior(m,p)
	return p.x>=m.ARRIVAL_LANE_X-.001 and absf(p.y)<=m.OutsideQueue.END

static func _stock_ok(b:Variant)->bool:
	if not b is Dictionary or not b.get("schema") is String or b.schema!=Contract.SCHEMA:return false
	if not b.get("new_reconstruction") is bool or not b.new_reconstruction or not Contract.accepts_header(b):return false
	if int(b.version) not in [Contract.VERSION,Contract.LAYOUT_HOLD_VERSION,Contract.STORAGE_VERSION]:return false
	for k in ["base","indoors","indoor_wait_format","reception","reception_format","reception_review_format"]:
		if b.has(k):return false
	return true

static func _native(allow:bool)->bool:
	return allow and not OS.has_feature("web")

static func save_trial(model, allow:bool)->bool:
	if not _native(allow) or not model.indoor_trial_enabled or model.decoration_session_active:return false
	var b:Dictionary=model._encode_stock_save_data()
	if not _stock_ok(b):return false
	var rows:Array=[]
	if not model.indoor_trial.is_empty():
		var encoded:=_row_json(model.indoor_trial)
		if _decode_row(model,encoded)==null:return false
		rows.append(encoded)
	var obj={"schema":Contract.SCHEMA,"version":VERSION,"new_reconstruction":true,"indoor_wait_format":FORMAT,"base":b,"indoors":rows}
	var payload:=JSON.stringify(obj,"\t",true,true)
	if payload.to_utf8_buffer().size()>MAX_BYTES:return false
	var tmp:=PATH+".tmp"
	var f:=FileAccess.open(tmp,FileAccess.WRITE)
	if f==null:return false
	f.store_string(payload)
	f.flush()
	var err:=f.get_error()
	f.close()
	if err!=OK:
		DirAccess.remove_absolute(tmp)
		return false
	if DirAccess.rename_absolute(tmp,PATH)!=OK:
		DirAccess.remove_absolute(tmp)
		return false
	return true

static func open_trial(factory:Script, allow:bool)->Variant:
	if not _native(allow):return null
	var f:=FileAccess.open(PATH,FileAccess.READ)
	if f==null:return null
	if f.get_length()>MAX_BYTES:
		f.close()
		return null
	var input:=f.get_as_text()
	f.close()
	var reader:=JSON.new()
	if reader.parse(input)!=OK:return null
	var obj:Variant=reader.data
	if not obj is Dictionary or obj.size()!=6:return null
	if obj.get("schema")!=Contract.SCHEMA or obj.get("version")!=VERSION or obj.get("indoor_wait_format")!=FORMAT:return null
	if not obj.get("new_reconstruction") is bool or not obj.new_reconstruction:return null
	if not obj.get("indoors") is Array or obj.indoors.size()>1 or not _stock_ok(obj.get("base")):return null
	# No live model is passed to this function. A failed candidate is discarded
	# before any caller can publish it or touch existing stock/profile bytes.
	var model:Variant=factory.new()
	if not model._load_stock_save_data(obj.base,JSON.stringify(obj.base,"\t",true,true)):return null
	if not obj.indoors.is_empty():
		var row:Variant=_decode_row(model,obj.indoors[0])
		if row==null:return null
		model.indoor_trial=row
	model.indoor_trial_enabled=true
	return model

