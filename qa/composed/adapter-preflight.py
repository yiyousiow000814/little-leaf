from pathlib import Path
import sys
r=Path(sys.argv[1])
def edit(path, changes):
 p=r/path
 s=p.read_text()
 for a,b in changes:
  assert s.count(a)==1,(path,a)
  s=s.replace(a,b,1)
 p.write_text(s)
persist='scripts/persistence/native_indoor_trial_save.gd'
src=(r/persist).read_text()
start=src.index("static func save_trial(")
end=src.index('\tvar tmp:=PATH+".tmp"',start)
edit(persist,[
 ('\tif not _supported_point(m,p):return null','\tif not _supported_point(m,p) or m._furniture_body_error(m.items,[p])!="":return null'),
 ('\t\tif index!=route.size() or not p.is_equal_approx(route[-1]) or not _interior(m,p):return null','\t\tif index!=route.size() or not p.is_equal_approx(route[-1]) or not _interior(m,p):return null\n\t\tif m._indoor_trial_exit_route(p,float(j.origin_z)).is_empty():return null'),
 (src[start:end],'''static func preflight(model)->Dictionary:
	if OS.has_feature("web") or model.decoration_session_active:return {}
	var rows:Array=[]
	if not model.indoor_trial.is_empty():
		var encoded:=_row_json(model.indoor_trial)
		if _decode_row(model,encoded)==null:
			model.last_error="Indoor guest needs a clear body position and an outdoor exit"
			return {}
		rows.append(encoded)
	var b:Dictionary=model._encode_stock_save_data()
	if not _stock_ok(b):return {}
	var obj={"schema":Contract.SCHEMA,"version":VERSION,"new_reconstruction":true,"indoor_wait_format":FORMAT,"base":b,"indoors":rows}
	var payload:=JSON.stringify(obj,"\\t",true,true)
	if payload.to_utf8_buffer().size()>MAX_BYTES:
		model.last_error="Indoor save exceeds the original safe file limit"
		return {}
	return {"payload":payload,"format":FORMAT}

static func save_trial(model,allow:bool)->bool:
	if not _native(allow) or not model.indoor_trial_enabled:return false
	return write_preflight(preflight(model),allow)

static func write_preflight(receipt:Dictionary,allow:bool)->bool:
	if not _native(allow) or receipt.get("format")!=FORMAT or not receipt.get("payload") is String:return false
	var payload:String=receipt.payload
	if payload.to_utf8_buffer().size()>MAX_BYTES:return false
''')
])

