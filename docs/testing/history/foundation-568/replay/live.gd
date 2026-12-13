extends "res://tests/geometry_qa/capture_service_parts.gd"
func _initialize():
 var home=OS.get_environment("XDG_DATA_HOME")
 if not home.contains("saveguard"):quit(2);return
 var folder=home.get_base_dir().get_base_dir()
 var export_path=folder.get_base_dir()+"/parts565/export4/"
 var manifest=JSON.parse_string(FileAccess.get_file_as_string(export_path+"parts.json"))
 var frames=JSON.parse_string(FileAccess.get_file_as_string(folder+"/cycles.json"))
 var artist=Artist.new()
 var sample=ServiceSample.new()
 artist.game=sample
 var views=[]
 var errors=[]
 var counts={}
 var initial=OS.get_environment("LEAF_BAKE_REQUESTS")
 for bad in ['[["wear",0,true,1]]','[["body",0.5,true,"abcdef"]]','[["body",0,true,"../xxx"]]','[["wear",0,false,false]]','[["prop","idle",false,"none","none"]]']:
  OS.set_environment("LEAF_BAKE_REQUESTS",bad)
  if not requests(artist).is_empty():errors.append(bad)
 var old=JSON.parse_string(FileAccess.get_file_as_string(folder+"/shirts1/parts.json"))
 var wanted=[]
 for key in old.parts:
  var it=old.parts[key]
  wanted.append(["body",it.species,it.back,it.shirt])
 OS.set_environment("LEAF_BAKE_REQUESTS",JSON.stringify(wanted))
 var batch=requests(artist)
 if batch.size()!=28:errors.append("batch")
 for key in old.parts:
  if not batch.has(key):errors.append(key)
  else:
   for field in batch[key]:
    if old.parts[key][field]!=batch[key][field]:errors.append([key,field])
 OS.set_environment("LEAF_BAKE_REQUESTS",initial)
 for turn in 4:
  var bottom=artist._drink_surface_point(turn)
  var sequence=artist.furniture_art.part_sequence("beverage",turn)
  var keys=[]
  for part in sequence:
   if part=="payload":
    keys.append("@_station_payloads")
   else:keys.append(part+"-"+str(turn))
  var top="foreground-"+str(turn) if turn in [1,2] else ""
  for key in keys+([top] if top else []):
   if key.begins_with("@"):continue
   var entry=manifest.parts[key]
   if entry.turn!=turn or FileAccess.get_sha256(export_path+entry.file)!=entry.sha256:errors.append(key)
  views.append({"turn":turn,"layers":keys,"after_split_reach":top,"cup_bottom":[bottom.x,bottom.y],"interaction":"original station id, placement and artwork hit mask"})
 for r in frames:
  var t=int(r[0])
  var turn=int(r[1])
  var station=int(r[9])
  var staff={"art_target_id":station,"art_action":r[5],"art_phase":r[6],"art_guest_id":int(r[7]),"job_token":int(r[8])}
  sample.staff_states=[staff]
  var record={"drink_owner":r[3],"drink_target_id":int(r[4]),"drink_station_id":station,"guest":{"id":int(r[7])},"token":int(r[8])}
  var fill=artist._station_drink_fill(record,station)
  var expected=1.0 if r[3]=="station" else (-1.0 if r[3]=="staff" else clampf((r[6]-.15)/.7,0,1))
  if abs(fill-expected)>.00001 or artist._station_drink_fill(record,station+1)!=-1 or Vector2(r[2][0],r[2][1]).distance_to(artist._drink_surface_point(turn))>.0001:errors.append(t)
  if r[3]=="beverage":
   staff.job_token+=1
   if artist._station_drink_fill(record,station)!=-1:errors.append(t)
  var k="staff" if fill<0 else ("empty" if fill==0 else ("full" if fill==1 else ("flow" if turn in [0,3] else "hidden_flow")))
  counts[k]=counts.get(k,0)+1
 var file=FileAccess.open(folder+"/beverage.json",FileAccess.WRITE)
 file.store_string(JSON.stringify({"source":manifest.revision,"frames":frames.size(),"counts":counts,"views":views,"errors":errors}, "  ",true,true))
 file.close()
 artist.free()
 sample.free()
 print("SERVICE ",frames.size()," ",counts," ",errors.slice(0,4))
 quit(0 if errors.is_empty() and frames.size()==2016 else 2)
