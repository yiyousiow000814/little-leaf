extends SceneTree
## Offline-only Maiqiu replacement of eleven original material packets.
## The actual stock functions are used in their original order; a separate
## integer stream follows every original triangle through each operation.
## Never load this script during gameplay. Native Godot 4.6.3 is required.
const Author=preload("res://terrain/places/mai_author_legacy.gd")
const Snapshot=preload("res://terrain/places/mai_joint_snapshot.gd")
const Paving=preload("res://terrain/places/maiqiu_batch2_paving.gd")
const Verge=preload("res://terrain/places/mai_verges.gd")
const Sample=preload("res://terrain/places/mai_sample.gd")
const Slope=preload("res://terrain/places/mai_slope.gd")
const Stone=preload("res://terrain/places/mai_stone.gd")
const Survey=preload("res://terrain/places/village_survey.gd")
const Entries=preload("res://terrain/places/entries.gd")
const Lamps=preload("res://terrain/places/lamp_shifts.gd")
const Cars=preload("res://terrain/places/cars_fix.gd")
const Lane=preload("res://terrain/hand/lane.gd")
const PRIOR="res://terrain/places/mai_joint_prior.json"
const PRIOR_PAVING_SHA="6022ac58d45dca282544e4789643aea6724d4a6b11db0de1e5a21ee0bcf02697"
const W=[12,12,16]
const LW=[12,12,16,8,8]
var source_actions:Dictionary={}
var prior:Dictionary={}
var paving:Paving
var survey:Survey
var lamps:Lamps
var cars:Cars
var passage:Entries
var corridor:Entries
var lanes:Lane
var stage_rows:Array=[]
var stats:Dictionary={}
var failure:=""
var input_paths:Array[String]=[]
var qa_dir:=""

func fail(reason:String)->bool:
	failure=reason
	push_error("MAI JOINT BAKE HOLD "+reason)
	return false

func stage(st:Dictionary,label:String,expect:int=-1)->bool:
	var ids:PackedInt32Array=st.ids
	var geo:Array=st.geo
	if expect>=0 and ids.size()!=expect:return fail(label+" ordinal count "+str(ids.size())+" expected "+str(expect))
	for c in geo.size():
		var stride:int=(LW if geo.size()==5 else W)[c]*3
		if geo[c].size()!=ids.size()*stride:return fail(label+" channel/ordinal count mismatch")
	if st.has("seq") and st.seq.size()!=ids.size():return fail(label+" ordering sidecar")
	stage_rows.append([label,ids.size(),Snapshot.sha(ids.to_byte_array())])
	return true

static func block(f:FileAccess)->PackedByteArray:
	var n:=f.get_32()
	var z:=f.get_32()
	return f.get_buffer(z).decompress(n,FileAccess.COMPRESSION_DEFLATE) if n>0 else PackedByteArray()

static func all_ids(n:int)->PackedInt32Array:
	var ids:=PackedInt32Array();ids.resize(n)
	for i in n:ids[i]=i
	return ids

# Keep live IDs in their actual order, never sort by original raw ordinal.
static func cut_ids(ids:PackedInt32Array,spans:PackedInt32Array)->PackedInt32Array:
	var out:=PackedInt32Array()
	var start:=0
	for i in range(0,spans.size(),2):
		out.append_array(ids.slice(start,spans[i]))
		start=spans[i+1]
	out.append_array(ids.slice(start))
	return out

static func flat(ranges:Array)->PackedInt32Array:
	var out:=PackedInt32Array()
	for x in ranges:out.append_array(PackedInt32Array([int(x[0]),int(x[1])]))
	return out

static func state_select(st:Dictionary,flags:PackedByteArray,which:bool)->Dictionary:
	var ids:PackedInt32Array=st.ids
	var widths:Array=LW if st.geo.size()==5 else W
	var dest:Dictionary={"geo":[],"ids":PackedInt32Array()}
	for ch in widths.size():dest.geo.append(PackedByteArray())
	if st.has("seq"):dest["seq"]=PackedInt32Array()
	var first:=-1
	for i in range(ids.size()+1):
		var keep:=i<ids.size() and (flags[i]!=0)==which
		if keep and first<0:first=i
		elif not keep and first>=0:
			dest.ids.append_array(ids.slice(first,i))
			if st.has("seq"):dest.seq.append_array(st.seq.slice(first,i))
			for c in widths.size():
				var stride:int=widths[c]*3
				dest.geo[c].append_array(st.geo[c].slice(first*stride,i*stride))
			first=-1
	return dest

func original_span(ids:PackedInt32Array,start:int,end:int)->int:
	var at:=ids.find(start)
	if at<0 or at+end-start>ids.size():return -1
	for k in range(end-start):
		if ids[at+k]!=start+k:return -1
	return at

func actual_old_remove(st:Dictionary,off:int,method:Script,label:String)->bool:
	var spec=method.CUTS.get(off)
	if spec==null:return true
	if st.ids.size()!=int(spec[0]):return fail(label+" original preimage count")
	var spans:=PackedInt32Array(spec.slice(1))
	method.remove_old(off,st.geo)
	st.ids=cut_ids(st.ids,spans)
	if st.has("seq"):st.seq=cut_ids(st.seq,spans)
	return stage(st,label)

# The entry bank stores original live cut spans and tagged appended meshes.
# Passage Fences/Shrubs fragments are all descendants of removed author owners
# (source generator entry_passage.py); -2 is a bake-only deletion descendant.
# Corridor Shrubs is the proven one-to-one original owner rewrite.
func bank_patch(st:Dictionary,source:String,off:int,bank:Entries,rewrite:bool)->bool:
	if not bank.banks.has(source) or not bank.banks[source][3].has(off):return true
	var page:Array=bank.banks[source]
	var f:FileAccess=page[0]
	var position:int=page[3][off]
	if position<0:return fail("unexpected whole-bank entry deletion")
	f.seek(page[1]+position)
	var packet:=block(f)
	var n:=int(packet.decode_u32(0))
	var items:=packet.slice(4,4+n*4).to_int32_array()
	var split:=items.find(-2)
	if split<0:return fail("entry packet split marker")
	var spans:=items.slice(split+1)
	var taken:=PackedInt32Array()
	for k in range(0,spans.size(),2):
		if spans[k]<0 or spans[k+1]>st.ids.size() or spans[k]>=spans[k+1]:return fail("entry span out of range")
		taken.append_array(st.ids.slice(spans[k],spans[k+1]))
	var appended:=0
	for k in range(0,split,2):
		if items[k]!=-1:return fail("unexpected moving entry inside joint packet")
		appended+=items[k+1]
	var carried:=cut_ids(st.ids,spans)
	if rewrite:
		if off!=11943514 or taken.size()!=396 or appended!=396 or taken[0]!=81591 or taken[-1]!=81986:return fail("corridor derived lineage")
		for k in taken.size():
			if taken[k]!=81591+k:return fail("corridor ordered raw lineage")
		carried.append_array(taken)
	else:
		var expected_parent_counts:Dictionary={7228955:[742,640],11943514:[65,30],21237359:[1738,0]}
		if not expected_parent_counts.has(off) or taken.size()!=expected_parent_counts[off][0] or appended!=expected_parent_counts[off][1]:return fail("passage derived lineage count")
		for id in taken:
			var a:=Author.action_for(source,off,id,source_actions)
			if not a.get("ok",false) or not a.delete:return fail("passage parent not author DELETE")
		var descendants:=PackedInt32Array()
		descendants.resize(appended)
		descendants.fill(-2)
		carried.append_array(descendants)
		stats["passage_derived"]=appended
	var moving:Dictionary={}
	st.geo=bank.patch(source,off,st.geo,moving,0)
	if not moving.is_empty():return fail("entry generated unexpected moving stream")
	st.ids=carried
	return stage(st,"corridor" if rewrite else "passage")

func lamp_apply(st:Dictionary,source:String,off:int,table:Dictionary,label:String)->bool:
	if not table.has(source) or not table[source].has(off):return true
	var record:Array=table[source][off]
	if st.ids.size()!=int(record[0]):return fail(label+" input count")
	var spans:=PackedInt32Array()
	for row in record[1]:
		if row[3]==null:spans.append_array(PackedInt32Array([int(row[0]),int(row[0]+row[1])]))
	lamps.apply_page(table,source,off,st.geo)
	st.ids=cut_ids(st.ids,spans)
	return stage(st,label)

func load_lane_bank()->bool:
	var f:=FileAccess.open("res://terrain/hand/lane26.bin",FileAccess.READ)
	if f==null:return fail("missing original lane26")
	var table=JSON.parse_string(f.get_buffer(f.get_32()).get_string_from_utf8())
	var base:=f.get_position()
	lanes=Lane.new()
	lanes.slot=0
	for source in table:
		lanes.pages[source]={}
		for key in table[source]:
			if not Snapshot.SOURCES.has(int(key)) or Snapshot.SOURCES[int(key)]!=source:continue
			var row:Array=table[source][key]
			f.seek(base+int(row[2]))
			var n:=int(row[1])
			var b:=f.get_buffer(int(row[3])).decompress(n*52,FileAccess.COMPRESSION_DEFLATE)
			if b.size()!=n*52:return fail("lane raw payload")
			lanes.pages[source][int(key)]=[int(row[0]),b.slice(0,4*n).to_int32_array(),b.slice(4*n,28*n).to_vector2_array(),b.slice(28*n).to_vector2_array()]
	return true

func old_paving(st:Dictionary,source:String,off:int,is_lane:bool)->bool:
	if not paving.covers(source,off):return true
	var page:Dictionary=paving.pages[str(off)]
	var rows:Array=page.lane if is_lane else page.late
	var count:=int(page.lane_input_faces if is_lane else page.late_input_faces)
	if count==0 and is_lane:return true
	if st.ids.size()!=count:return fail("aafa prior pavement stage count")
	var ids:PackedInt32Array=st.ids
	var final:=PackedInt32Array()
	var cursor:=0
	for row in rows:
		var index:=int(row[0])
		if index<cursor or index>=count or ids[index]!=int(row[1]):return fail("aafa prior pavement raw lineage")
		final.append_array(ids.slice(cursor,index))
		for fragment in row[4]:final.append(ids[index])
		cursor=index+1
	final.append_array(ids.slice(cursor))
	if not Paving._cut(st.geo,PackedInt32Array(LW if is_lane else W),count,rows):return fail("aafa prior exact pavement fingerprint")
	st.ids=final
	return stage(st,"aafa lane fragments" if is_lane else "aafa late paving fragments")

func split_lane(st:Dictionary,source:String,off:int)->Dictionary:
	if not lanes.pages.has(source) or not lanes.pages[source].has(off):return {"ok":true,"geo":[],"ids":PackedInt32Array()}
	var page:Array=lanes.pages[source][off]
	if st.ids.size()!=int(page[0]):fail("original lane stage count");return {}
	var selected:PackedInt32Array=page[1]
	var flags:=PackedByteArray();flags.resize(st.ids.size())
	for i in selected:
		if i<0 or i>=flags.size() or flags[i]!=0:fail("original lane ID order");return {}
		flags[i]=1
	var old_ids:PackedInt32Array=st.ids
	var ids:=PackedInt32Array()
	var rest:=PackedInt32Array()
	for i in old_ids.size():
		if flags[i]!=0:ids.append(old_ids[i])
		else:rest.append(old_ids[i])
	var meshes:Array=[]
	lanes.take(source,off,st.geo,meshes)
	if meshes.size()!=1:fail("original lane mesh extraction");return {}
	var panel:Array=meshes[0][0]
	st.ids=rest
	var lane:Dictionary={"ok":true,"ids":ids,"geo":[panel[Mesh.ARRAY_VERTEX].to_byte_array(),panel[Mesh.ARRAY_NORMAL].to_byte_array(),panel[Mesh.ARRAY_COLOR].to_byte_array(),panel[Mesh.ARRAY_TEX_UV].to_byte_array(),panel[Mesh.ARRAY_TEX_UV2].to_byte_array()]}
	if not stage(st,"stock lane remainder") or not stage(lane,"stock lane stream") or not old_paving(lane,source,off,true):return {}
	return lane

# Exact stock hedge raw selection ONLY. Never call mai_verges.hedge,
# create a Grove card, or draw RNG. MOVE owners must be preserved.
func hedge_flags(st:Dictionary,back_corner:bool)->PackedByteArray:
	var v:PackedVector3Array=st.geo[0].to_vector3_array()
	var colors:PackedColorArray=st.geo[2].to_color_array()
	var flags:=PackedByteArray();flags.resize(st.ids.size())
	for i in st.ids.size():
		var at:int=i*3
		var a:Vector3=v[at]
		if back_corner and (a.x<7428. or a.x>7441. or a.z<8531. or a.z>8541.):continue
		if a.x<7331. or a.x>7526. or a.z<8508. or a.z>8630.:continue
		var color:Color=colors[at]
		if color.g<color.r*1.09 or color.b>color.g*.52:continue
		var group:=-1
		if back_corner:group=3
		for center:Vector2 in Verge.PLOTS:
			if Vector2(a.x,a.z).distance_squared_to(center)<196.:
				group=Verge.PLOTS.find(center)
				break
		if group>=0:flags[i]=1
	return flags

func retire_hedge(st:Dictionary,source:String,off:int,back:bool)->Dictionary:
	var flags:=hedge_flags(st,back)
	var count:=0
	var stash_flags:=PackedByteArray();stash_flags.resize(flags.size())
	var retained:=0
	for i in flags.size():
		if flags[i]==0:continue
		count+=1
		var id:int=st.ids[i]
		if id==-2:continue
		var act:=Author.action_for(source,off,id,source_actions)
		if not act.get("ok",false):fail("hedge stock unknown original identity");return {}
		if act.delete:continue
		if back or (act.move.is_empty() and act.slant.is_empty()):fail("hedge stock selected unaffected author owner");return {}
		stash_flags[i]=1;retained+=1
	if count!=(1058 if back else 39169) or retained!=(0 if back else 2755):fail("exact stock hedge owner selection count");return {}
	var stash:=state_select(st,stash_flags,true)
	var keep:=state_select(st,flags,false)
	st.geo=keep.geo;st.ids=keep.ids;st.seq=keep.seq
	stats["hedge_"+str(back)]={"selected":count,"move_stash":retained}
	if not stage(st,"stock hedge raw count "+str(back)):return {}
	return stash

# Both input streams carry their exact PRE-FIRST-HEDGE order key. Merge in
# that order, not by original ordinal (corridors previously appended rows).
func restore_stash(st:Dictionary,stash:Dictionary)->bool:
	var q:=hedge_flags(stash,true)
	var overlap:=0
	for f in q:
		if f!=0:overlap+=1
	if overlap!=151:return fail("first hedge MOVE sidecar exact back-selector overlap")
	stats["stash_geometric_back_overlap"]=overlap
	var result:Dictionary={"geo":[PackedByteArray(),PackedByteArray(),PackedByteArray()],"ids":PackedInt32Array(),"seq":PackedInt32Array()}
	var streams:Array=[st,stash]
	var cursor:=[0,0]
	while cursor[0]<st.ids.size() or cursor[1]<stash.ids.size():
		var which:=0
		if cursor[0]>=st.ids.size() or (cursor[1]<stash.ids.size() and stash.seq[cursor[1]]<st.seq[cursor[0]]):which=1
		var other:=1-which
		var stream:Dictionary=streams[which]
		var first:int=cursor[which]
		var end:=first+1
		while end<stream.ids.size() and (cursor[other]>=streams[other].ids.size() or stream.seq[end]<streams[other].seq[cursor[other]]):end+=1
		for ch in 3:
			var stride:int=W[ch]*3
			result.geo[ch].append_array(stream.geo[ch].slice(first*stride,end*stride))
		result.ids.append_array(stream.ids.slice(first,end))
		result.seq.append_array(stream.seq.slice(first,end))
		cursor[which]=end
	st.geo=result.geo;st.ids=result.ids;st.erase("seq")
	return stage(st,"restore exact MOVE owner rows")

func prior_masks(st:Dictionary,source:String,off:int)->bool:
	var ranges:Array=[]
	for part in ["a12","a08"]:
		ranges.append_array(prior[part].get(str(off),[]))
	var raw_count:int=source_actions[source+":"+str(off)].count
	var raw_mask:=PackedByteArray();raw_mask.resize(raw_count)
	for span in ranges:
		for i in range(int(span[0]),int(span[1])):raw_mask[i]=1
	var flags:=PackedByteArray();flags.resize(st.ids.size())
	var dropped:=0
	var derived:=0
	for i in st.ids.size():
		var id:int=st.ids[i]
		if id==-2:flags[i]=1;derived+=1
		elif id>=0 and raw_mask[id]!=0:flags[i]=1;dropped+=1
	var keep:=state_select(st,flags,false)
	st.geo=keep.geo;st.ids=keep.ids
	stats["prior_exact_owner_retired"]=dropped
	stats["passage_derived_retired"]=derived
	return stage(st,"aafa prior exact owners and deleted descendants")

func bake_page(source:String,off:int)->Dictionary:
	stage_rows=[];stats={}
	var f:=FileAccess.open("res://"+source,FileAccess.READ)
	if f==null:fail("raw source missing");return {}
	f.seek(off)
	var geo:=[block(f),block(f),block(f)]
	if not Author.verify_source(source,off,geo[0],source_actions):fail("author raw SHA mismatch "+source+":"+str(off));return {}
	var st:Dictionary={"geo":geo,"ids":all_ids(geo[0].size()/36)}
	geo=[]
	var raw_count:int=st.ids.size()
	if not stage(st,"original"):return {}
	# Stock paint reconstructions are unchanged author owners.
	if off==5714268:
		Verge.shop_crossing(st.geo)
		var new_ids:PackedInt32Array=st.ids.slice(0,542)
		var generated:=PackedInt32Array();generated.resize(216);generated.fill(-1)
		new_ids.append_array(generated);st.ids=new_ids
		if not stage(st,"stock crossing paint",758):return {}
	if off in [11943514,21237359]:
		Verge.beds(off,st.geo)
		if off==11943514:st.ids=cut_ids(st.ids,PackedInt32Array([235283,235835]))
		if not stage(st,"stock beds"):return {}
		if off==21237359:
			Verge.crossing_piece(st.geo,true)
			for i in range(172086,172278):st.ids[i]=-1
			if not stage(st,"stock refuge replacement",250582):return {}
	if not bank_patch(st,source,off,passage,false):return {}
	if not bank_patch(st,source,off,corridor,true):return {}
	if not lamp_apply(st,source,off,lamps.index,"stock lamp edits"):return {}
	if off==6514775:
		Verge.aprons(st.geo)
		if not stage(st,"stock apron fit"):return {}
	var lane:=split_lane(st,source,off)
	if lane.is_empty():return {}
	# Exact original survey changes (Y, rail and old static car cuts).
	if source=="wheat/village.bin" or source=="terrain/places/junctions.bin":
		var record:Dictionary=survey.props["wheat/village.bin"]
		var before:int=st.ids.size()
		if off==7228955:
			var spans:=PackedInt32Array()
			for r in record.rails[2]:spans.append_array(PackedInt32Array([int(r[0]),int(r[0]+r[1])]))
			if before!=int(record.rails[1]):fail("stock rail preimage");return {}
			st.ids=cut_ids(st.ids,spans)
		if off==21237359:
			var spans:=PackedInt32Array()
			for r in record.cars:
				if int(r[8])>0:spans.append_array(PackedInt32Array([int(r[7]),int(r[7]+r[8])]))
			if before!=int(record.count):fail("stock car preimage");return {}
			st.ids=cut_ids(st.ids,spans)
		if survey.take(source,off,st.geo,[],{}):fail("unexpected survey consumed whole stream");return {}
		if not stage(st,"stock village survey"):return {}
	if off==11943514:
		# Existing selector locates exactly three original capped hedge runs.
		# Resolve by the pinned raw ordinal span, not by positions.
		var at:=original_span(st.ids,33051,33390)
		if at<0:fail("pumpkin original span missing");return {}
		Verge.pumpkin_path(st.geo)
		st.ids=cut_ids(st.ids,PackedInt32Array([at,at+339]))
		if not stage(st,"stock pumpkin",432808):return {}
	if off==21237359:
		var at:=original_span(st.ids,23097,23319)
		if at<0:fail("stock awning raw span missing");return {}
		Verge.retire_awning(st.geo)
		st.ids=cut_ids(st.ids,PackedInt32Array([at,at+222]))
		if not stage(st,"stock awning"):return {}
		at=original_span(st.ids,44262,44702)
		if at<0:fail("stock bale raw span missing");return {}
		for i in range(44262,44702):
			var action:=Author.action_for(source,off,i,source_actions)
			if not action.get("ok",false) or action.delete or action.move!=[0.0,-.091,0.0] or not action.slant.is_empty():fail("bale owner not uniform author move");return {}
		var before:int=st.ids.size()
		Verge.replace_bale(st.geo)
		var count:int=int(st.geo[0].size()/36)-before+440
		if count!=5292:fail("stock bale replacement face count");return {}
		var derived:=PackedInt32Array();derived.resize(count);derived.fill(44262)
		st.ids=st.ids.slice(0,at)+derived+st.ids.slice(at+440)
		stats["bale_generated_move"]=count
		if not stage(st,"stock bale replacement"):return {}
	if not lamp_apply(st,source,off,lamps.district_cuts,"stock district lamp edits"):return {}
	if off==21237359:
		var row=cars.clearances.get(source,{}).get(str(off))
		if row!=null:
			if st.ids.size()!=int(row[0]):fail("stock door clearance count");return {}
			for span in row[1]:
				if int(span[2])!=0:fail("unexpected stock door clearance deletion");return {}
			cars.free_entrance(source,off,st.geo)
			if not stage(st,"stock door clearance"):return {}
	if not actual_old_remove(st,off,Sample,"old mai_sample"):return {}
	var stash:Dictionary={}
	if off==11943514:
		st.seq=all_ids(st.ids.size())
		stash=retire_hedge(st,source,off,false)
		if stash.is_empty():return {}
	if not actual_old_remove(st,off,Slope,"old mai_slope"):return {}
	if not actual_old_remove(st,off,Stone,"old mai_stone"):return {}
	if off==11943514:
		if retire_hedge(st,source,off,true).is_empty():return {}
		if st.ids.size()!=391509:fail("original stock Shrubs final count");return {}
		if not restore_stash(st,stash):return {}
		stash={}
	if not old_paving(st,source,off,false):return {}
	if not prior_masks(st,source,off):return {}
	if not write_ids(off,"late_input",st.ids):return {}
	var late:=Author.apply(source,off,st.geo,st.ids,source_actions)
	if not late.ok:fail("author final "+str(late.get("reason","")));return {}
	if not write_ids(off,"late_output",late.raw_ids):return {}
	if off==21237359:
		late.stats["derived_bale_moved"]=5292
		late.stats["moved_live"]-=5292
		late.stats["unique_raw_moved"]-=1
		late.stats["unique_raw_seen"]-=1
		late.stats["moved_raw_absent"]+=1
	var lane_out:Array=[]
	var lane_stats:Dictionary={}
	if not lane.geo.is_empty():
		if not write_ids(off,"lane_input",lane.ids):return {}
		var done:=Author.apply(source,off,lane.geo,lane.ids,source_actions,PackedInt32Array(LW))
		if not done.ok:fail("author final lane "+str(done.get("reason","")));return {}
		if not write_ids(off,"lane_output",done.raw_ids):return {}
		lane_out=done.geo
		lane_stats=done.stats
	return {"geometry":late.geo,"lane":lane_out,"raw_count":raw_count,"stats":stats.duplicate(true),"late_stats":late.stats,"lane_stats":lane_stats,"stages":stage_rows.duplicate(true),"lineage_sha":Snapshot.sha(late.raw_ids.to_byte_array())}

func write_ids(off:int,label:String,ids:PackedInt32Array)->bool:
	var f:=FileAccess.open(qa_dir.path_join(str(off)+"-"+label+".i32.deflate"),FileAccess.WRITE)
	if f==null:return fail("QA ordinal sidecar output")
	f.store_32(ids.size())
	f.store_buffer(ids.to_byte_array().compress(FileAccess.COMPRESSION_DEFLATE))
	f.close()
	return true

static func file_git_blob(path:String)->String:
	var f:=FileAccess.open(path,FileAccess.READ)
	if f==null:return ""
	var h:=HashingContext.new()
	h.start(HashingContext.HASH_SHA1)
	h.update(("blob "+str(f.get_length())).to_utf8_buffer())
	h.update(PackedByteArray([0]))
	while f.get_position()<f.get_length():
		h.update(f.get_buffer(mini(1<<20,f.get_length()-f.get_position())))
	return h.finish().hex_encode()

func write_stream(bank:FileAccess,geo:Array)->Array:
	var meta:Array=[]
	for channel:PackedByteArray in geo:
		var n:=channel.size()
		var zipped:=channel.compress(FileAccess.COMPRESSION_DEFLATE) if n>0 else PackedByteArray()
		bank.store_32(n)
		bank.store_32(zipped.size())
		bank.store_buffer(zipped)
		meta.append({"raw":n,"sha256":Snapshot.sha(channel)})
	return meta

func _initialize():call_deferred("run")

func run():
	var args:=OS.get_cmdline_user_args()
	if args.size()<1 or args.size()>2:
		fail("usage: Godot --headless --path game --script terrain/places/mai_joint_bake.gd -- OUTPUT_DIR [one-offset-trial]")
		quit(2);return
	for flag in ["--lamp-baseline","--district-lamp-baseline"]:
		if flag in OS.get_cmdline_args() or flag in args:fail("stock lamp edits must be active");quit(2);return
	var out:=args[0]
	if DirAccess.dir_exists_absolute(out):
		fail("use new empty output directory");quit(2);return
	DirAccess.make_dir_recursive_absolute(out)
	qa_dir=out.path_join("qa-ordinals")
	DirAccess.make_dir_recursive_absolute(qa_dir)
	var trial:=int(args[1]) if args.size()==2 else -1
	# These files are exact original bake inputs; the final runtime bank
	# manifest freezes actual current game dependencies independently.
	var lock_file="res://terrain/places/mai_joint_stock_lock.json"
	var lock=JSON.parse_string(FileAccess.get_file_as_string(lock_file))
	if not lock is Dictionary or lock.is_empty():fail("missing exact stock input lock");quit(2);return
	var inputs:Dictionary={}
	for path:String in lock:
		var expected:String=lock[path]
		if file_git_blob(path)!=expected:
			fail("stock dependency Git blob mismatch "+path);quit(2);return
		# Prior-only recipe files are reproducible from aafa; no second old
		# pavement data bank is required in the live game.
		if not path.ends_with("mai_joint_prior_paving.bin") and not path.ends_with("mai_joint_bake.gd") and not path.ends_with("mai_joint_prior.json") and not path.ends_with("mai_author_legacy.gd"):
			inputs[path]=FileAccess.get_sha256(path)
	source_actions=Author.prepare()
	if source_actions.is_empty():fail("exact author data preflight");quit(2);return
	prior=JSON.parse_string(FileAccess.get_file_as_string(PRIOR))
	if not prior is Dictionary or prior.get("format")!="mai_joint_prior_raw_ids_v1":fail("prior owner manifest");quit(2);return
	var old_path="res://terrain/places/mai_joint_prior_paving.bin"
	if FileAccess.get_sha256(old_path)!=PRIOR_PAVING_SHA:fail("exact aafa prior pavement preimage");quit(2);return
	paving=Paving.new(old_path)
	if not paving.valid:fail("aafa prior pavement bundle");quit(2);return
	survey=Survey.new()
	survey.props["wheat/village.bin"]=Survey.survey("wheat")
	lamps=Lamps.new()
	cars=Cars.new()
	passage=Entries.new();passage.load_bank("res://terrain/places/passage.bin")
	corridor=Entries.new();corridor.load_bank("res://terrain/places/corridors.bin")
	if not load_lane_bank():quit(2);return
	var bank_path:=out.path_join("mai_joint_snapshot.bin")
	var bank:=FileAccess.open(bank_path,FileAccess.WRITE)
	if bank==null:fail("output bank unavailable");quit(2);return
	bank.store_buffer("MJ01".to_ascii_buffer())
	var pages:Dictionary={}
	var reports:Dictionary={}
	var keys:Array=[]
	for off in Snapshot.SOURCES:keys.append(str(off))
	keys.sort()
	for key in keys:
		var off:=int(key)
		if trial>=0 and trial!=off:continue
		var source:String=Snapshot.SOURCES[off]
		var result:=bake_page(source,off)
		if result.is_empty():
			bank.close()
			fail("page "+key+" did not bake");quit(2);return
		var address:=bank.get_position()
		var page:Dictionary={"source":source,"address":address,"raw_count":result.raw_count}
		page["geometry"]=write_stream(bank,result.geometry)
		page["lane"]=write_stream(bank,result.lane)
		page["bytes"]=bank.get_position()-address
		pages[key]=page
		reports[key]={"stock_stages":result.stages,"prior_stats":result.stats,"author_late":result.late_stats,"author_lane":result.lane_stats,"lineage_sha":result.lineage_sha,"geometry":page.geometry,"lane":page.lane}
		print("MAI JOINT PAGE ",key," final ",result.geometry[0].size()/36," lane ",0 if result.lane.is_empty() else result.lane[0].size()/36," bytes ",page.bytes," author ",result.late_stats," prior ",result.stats)
		# Preserve only hashes/metadata in the loop, not packet channels.
		result.clear()
	bank.close()
	var report:=FileAccess.open(out.path_join("bake-report.json"),FileAccess.WRITE)
	report.store_string(JSON.stringify(reports,"  "))
	report.close()
	if trial>=0:
		print("MAI JOINT TRIAL ONLY ",trial," no live manifest")
		quit();return
	if pages.size()!=11:fail("no partial live snapshot");quit(2);return
	var file:=FileAccess.open(bank_path,FileAccess.READ)
	var size:=file.get_length();file.close()
	var manifest:Dictionary={"format":Snapshot.FORMAT,"pages":pages,"bank_sha256":FileAccess.get_sha256(bank_path),"bank_bytes":size,"inputs":inputs}
	var manifest_path:=out.path_join("mai_joint_snapshot.json")
	var m:=FileAccess.open(manifest_path,FileAccess.WRITE)
	m.store_string(JSON.stringify(manifest,"",true))
	m.close()
	print("MAI JOINT BAKE COMPLETE 11 pages ",size," manifest SHA256 ",FileAccess.get_sha256(manifest_path))
	quit()
