extends RefCounted
## All supported building formats become one installed grid before publication.
## Preserve original receipts, edge identity and the native recovery copy.
const Walls=preload("res://scripts/gameplay/cafe_walls.gd")
const Openings=preload("res://scripts/gameplay/cafe_wall_openings.gd")
const WallSupportValidation=preload("res://scripts/gameplay/cafe_wall_support_validation.gd")
const ShellSegments=preload("res://scripts/gameplay/cafe_shell_segments.gd")
const LegacyEdges=preload("res://scripts/gameplay/cafe_building_edges.gd")
const Runtime=preload("res://scripts/persistence/cafe_runtime_codec.gd")
const Contract=preload("res://scripts/persistence/cafe_save_contract.gd")
const Footprint=preload("res://scripts/gameplay/cafe_footprint.gd")
const FORMAT="little_leaf.grid_building.v2"
const WALL_FORMAT=4
const PREVIOUS_FORMAT="little_leaf.grid_building.v1"
const PREVIOUS_WALL_FORMAT=3
const ATTACHMENT_FORMAT=2
# Existing aggregate allocations include an odd credit and the historical
# nine-unit payment divided over eight active edges. New purchases still use
# the ordinary exact catalog price and floor(paid/2), never these import sums.
const RECEIPTS={"half":[[0,0],[35,17],[35,18],[39,19],[39,20],[40,20]],
	"full":[[0,0],[55,27],[55,28],[61,30],[61,31],[62,31]]}

static func identity_sequence(value)->int:
	if not value is String:return -1
	if value.begins_with("wall:"):
		var suffix=value.trim_prefix("wall:")
		if not suffix.is_valid_int():return -1
		var id=int(suffix)
		return id if id>=1 and id<=1000000000 and str(id)==suffix else -1
	for root in ["shell:back#","shell:west#"]:
		if not value.begins_with(root):continue
		var suffix=value.trim_prefix(root)
		if not suffix.is_valid_int():return -1
		var id=int(suffix);var limit=Footprint.WIDTH if root=="shell:back#" else Footprint.DEPTH
		return 0 if id>=0 and id<limit and str(id)==suffix else -1
	return -1

static func is_grid_format(value:int)->bool:
	return value in [PREVIOUS_WALL_FORMAT,WALL_FORMAT]

static func _placement(raw,previous:bool=false)->Dictionary:
	if not raw is Dictionary or raw.size()!=Walls.PLACEMENT.size():return {}
	var codec=Runtime.new();var result={}
	for field in Walls.PLACEMENT:
		if not codec._number(raw.get(field),-1.0,Footprint.WIDTH):return {}
		result[field]=float(raw[field])
	var centered=is_equal_approx(result.physical_back,-.08) and is_equal_approx(result.physical_front,.08) and is_equal_approx(result.visual_back,-.13) and is_equal_approx(result.visual_front,.13)
	var standard=is_equal_approx(result.physical_back,-.08) and is_equal_approx(result.physical_front,.08) and is_equal_approx(result.visual_back,-.18) and is_equal_approx(result.visual_front,.08)
	var outward=is_equal_approx(result.physical_back,-.26) and is_zero_approx(result.physical_front) and is_equal_approx(result.visual_back,-.26) and is_zero_approx(result.visual_front)
	if not (standard or outward) if previous else not centered:return {}
	if not codec._integer(result.pattern_offset,0,Footprint.WIDTH-1):return {}
	return result

static func read_walls(data:Dictionary,max_width:int,max_depth:int,owned:Callable,floor_styles:Array)->Dictionary:
	var bad={"ok":false,"error":"Invalid unified building data"};var codec=Runtime.new()
	var previous=data.get("wall_format")==PREVIOUS_WALL_FORMAT
	if not codec._integer(data.get("version"),Contract.VERSION,Contract.STORAGE_VERSION) or not Contract.accepts_header(data) or not codec._integer(data.get("wall_format"),PREVIOUS_WALL_FORMAT,WALL_FORMAT) or data.get("building_format")!=(PREVIOUS_FORMAT if previous else FORMAT):return bad
	if not codec._integer(data.get("wall_attachment_format"),ATTACHMENT_FORMAT,ATTACHMENT_FORMAT) or not codec._integer(data.get("starter_geometry_version"),Footprint.SAVE_REVISION,Footprint.SAVE_REVISION):return bad
	for obsolete in ["shell_products","shell_segment_products","shell_segment_format","shell_material"]:
		if data.has(obsolete):return bad
	if data.get("floor_style") not in floor_styles or not data.get("built_walls") is Array or data.built_walls.size()>max_width*(max_depth+1)+(max_width+1)*max_depth:return bad
	var walls:Array[Dictionary]=[];var ids={};var edges={};var highest=0
	for raw in data.built_walls:
		if not raw is Dictionary or raw.size()!=(9 if raw.has("placement") else 8) or not Walls.valid_shape(raw,max_width,max_depth):return bad
		var sequence=identity_sequence(raw.get("id"))
		if sequence<0 or ids.has(raw.id) or edges.has(Walls.key_of(raw)):return bad
		if not codec._integer(raw.get("paid_cost"),0,62) or not codec._integer(raw.get("refund_credit"),0,31) or [int(raw.paid_cost),int(raw.refund_credit)] not in RECEIPTS[raw.height]:return bad
		var sides=Walls.adjacent_cells(raw)
		if not owned.call(sides[0]) and not owned.call(sides[1]):return bad
		var placement={}
		if raw.has("placement"):
			placement=_placement(raw.placement,previous)
			if placement.is_empty():return bad
		walls.append(Walls.installed(str(raw.id),raw,int(raw.paid_cost),int(raw.refund_credit),placement))
		ids[raw.id]=true;edges[Walls.key_of(raw)]=true;highest=maxi(highest,sequence)
	if not codec._integer(data.get("next_wall_id"),highest+1,1000000001):return bad
	return {"ok":true,"walls":walls,"next_wall_id":int(data.next_wall_id),"floor_style":str(data.floor_style)}

static func read_openings(data:Dictionary,walls:Array)->Dictionary:
	var bad={"ok":false,"error":"Invalid unified door/window data"};var codec=Runtime.new()
	if not codec._integer(data.get("wall_attachment_format"),ATTACHMENT_FORMAT,ATTACHMENT_FORMAT) or not data.get("wall_attachments") is Array or data.wall_attachments.size()>300:return bad
	var attachments:Array[Dictionary]=[];var ids={};var highest=0
	for raw in data.wall_attachments:
		if not raw is Dictionary or raw.size()!=6 or not codec._integer(raw.get("id"),1,1000000000) or ids.has(int(raw.id)) or raw.get("kind") not in Openings.PRICES:return bad
		if not raw.get("wall_ids") is Array or raw.wall_ids.is_empty() or raw.wall_ids.size()>18:return bad
		for id in raw.wall_ids:
			if identity_sequence(id)<0:return bad
		if not codec._number(raw.get("offset"),0,18) or not codec._number(raw.get("width"),.01,18):return bad
		var width=float(raw.width)
		if not is_equal_approx(width,float(Openings.WIDTHS[raw.kind])) and not (raw.kind=="door" and (is_equal_approx(width,.76) or is_equal_approx(width,Footprint.LEGACY_DOOR_WIDTH) or is_equal_approx(width,Footprint.DOOR_WIDTH))):return bad
		if not codec._integer(raw.get("paid_cost"),0,int(Openings.PRICES[raw.kind])) or int(raw.paid_cost) not in [0,int(Openings.PRICES[raw.kind])]:return bad
		attachments.append({"id":int(raw.id),"kind":str(raw.kind),"wall_ids":raw.wall_ids.duplicate(),"offset":float(raw.offset),"width":width,"paid_cost":int(raw.paid_cost)})
		ids[int(raw.id)]=true;highest=maxi(highest,int(raw.id))
	if not codec._integer(data.get("next_attachment_id"),highest+1,1000000001):return bad
	var error=WallSupportValidation.error(walls,attachments)
	if error!="":return {"ok":false,"error":error}
	return {"ok":true,"attachments":attachments,"next_attachment_id":int(data.next_attachment_id)}

# Old shell roots and segment ledgers exist only while decoding a validated
# import. Keep the original walls for support checks until projection succeeds.
static func decode_walls(data:Dictionary,max_width:int,max_depth:int,owned:Callable,floor_styles:Array)->Dictionary:
	if data.has("building_format") and not Runtime.new()._integer(data.get("wall_format"),PREVIOUS_WALL_FORMAT,WALL_FORMAT):
		return {"ok":false,"error":"Invalid unified building format marker"}
	if is_grid_format(int(data.get("wall_format",0))):
		return read_walls(data,max_width,max_depth,owned,floor_styles)
	var codec=Runtime.new()
	var walls:Array[Dictionary]=[]
	var fail_result:Dictionary={"ok":false,"error":"Invalid saved wall or finish data"}
	if int(data.version)>=4 and (not data.has("wall_format") or not data.has("built_walls") or not data.has("floor_style") or not data.has("shell_material")):return fail_result
	if data.has("wall_format") and (not codec._integer(data.wall_format,1,2)):return fail_result
	if int(data.get("wall_format",1))==2 and int(data.version) not in [Contract.VERSION,Contract.LAYOUT_HOLD_VERSION,Contract.STORAGE_VERSION]:return fail_result
	if data.has("built_walls") and (not data.built_walls is Array or data.built_walls.size()>(262 if int(data.version)<6 else max_width*(max_depth+1)+(max_width+1)*max_depth)):return fail_result
	if data.has("built_walls") and not data.has("wall_format"):return fail_result
	var keys:Dictionary={};var wall_ids={};var highest_wall_id=0
	for raw in data.get("built_walls",[]):
		if not Walls.valid_shape(raw,max_width,max_depth):return fail_result
		var wall:=Walls.make(str(raw.axis),int(raw.x),int(raw.z),str(raw.height),str(raw.material))
		var sides=Walls.adjacent_cells(wall)
		var shell_key=ShellSegments.edge_key(wall)
		var saved_segments=data.get("shell_segment_products",{})
		if not saved_segments is Dictionary:return fail_result
		var saved_segment=saved_segments.get(shell_key,{})
		if not saved_segment is Dictionary:return fail_result
		var removed=saved_segment.get("removed",false)
		var edge_error="" if (owned.call(sides[0]) or owned.call(sides[1])) and (shell_key=="" or removed) else "Invalid wall edge"
		# Preserve historical doorway overlays and player walls on the former
		# starter gap. The latter replace, rather than overlap, the default edge.
		var legacy_overlay=(wall.axis=="z" and int(wall.x)==0 and int(wall.z)==5) or Footprint.is_extension_wall(wall)
		if (edge_error!="" and not legacy_overlay) or keys.has(Walls.key_of(wall)):return fail_result
		var id=int(raw.get("id",walls.size()+1))
		if int(data.version)>=5 and not codec._integer(raw.get("id"),1,1000000000):return fail_result
		if wall_ids.has(id):return fail_result
		wall["id"]=id
		for field in ["paid_cost","refund_credit","origin_shell"]:
			if raw.has(field):wall[field]=raw[field]
		wall_ids[id]=true;highest_wall_id=maxi(highest_wall_id,id)
		keys[Walls.key_of(wall)]=true;walls.append(wall)
	var saved_floor=data.get("floor_style","warm_oak")
	var saved_shell=data.get("shell_material","original")
	if saved_floor not in floor_styles or (saved_shell!="original" and saved_shell not in Walls.MATERIALS):return fail_result
	var products=_validated_shell_products(data,codec)
	if products.is_empty():return fail_result
	var segments=ShellSegments.from_save(data,walls,products)
	if not segments.ok:return {"ok":false,"error":str(segments.error)}
	var origins={}
	for wall in walls:
		if wall.has("paid_cost")!=wall.has("refund_credit"):return fail_result
		if wall.has("origin_shell"):
			if not wall.origin_shell is String or origins.has(wall.origin_shell):return fail_result
			var original=segments.state.segments.get(wall.origin_shell,{})
			if original.is_empty() or not original.get("removed",false):return fail_result
			for field in ["paid_cost","refund_credit"]:
				if wall.get(field)!=original[field]:return fail_result
			origins[wall.origin_shell]=true
		elif wall.has("paid_cost"):
			if not codec._integer(wall.paid_cost,0,int(Walls.PRICES[wall.height])) or int(wall.paid_cost)!=int(Walls.PRICES[wall.height]) or not codec._integer(wall.refund_credit,0,int(Walls.PRICES[wall.height])/2) or int(wall.refund_credit)!=int(wall.paid_cost)/2:return fail_result
		elif wall.material=="original":return fail_result
	var next_id=highest_wall_id+1
	if int(data.version)>=5:
		if not codec._integer(data.get("next_wall_id"),next_id,1000000001):return fail_result
		next_id=int(data.next_wall_id)
	return {"ok":true,"walls":walls,"floor_style":saved_floor,"shell_material":saved_shell,"shell_products":products,"shell_segment_products":segments.state.segments,"next_wall_id":next_id}

static func _validated_shell_products(data:Dictionary,codec)->Dictionary:
	var legacy=str(data.get("shell_material","original"))
	if not data.has("shell_products"):
		return Openings.initial_shell_products(legacy) if int(data.get("version",0))<=10 else {}
	var raw=data.shell_products
	if not raw is Dictionary or raw.size()!=Openings.SHELL_HOSTS.size():return {}
	var result={}
	for key in Openings.SHELL_HOSTS:
		if not raw.get(key) is Dictionary:return {}
		var product=raw[key]
		if product.get("height") not in Walls.HEIGHTS:return {}
		if product.get("material")!="original" and product.get("material") not in Walls.MATERIALS:return {}
		var price=int(ShellSegments.LEGACY_PRICES[product.height])*(Footprint.WIDTH if key=="shell:back" else Footprint.DEPTH)
		var legacy_price=int(ShellSegments.LEGACY_PRICES[product.height])*(Footprint.WIDTH if key=="shell:back" else Footprint.LEGACY_DEPTH)
		# Keep the exact amount previously paid; extending the included shell
		# must neither charge the player nor invent refundable value.
		if not codec._integer(product.get("paid_cost"),0,price) or int(product.paid_cost) not in [0,legacy_price,price]:return {}
		result[key]={"height":str(product.height),"material":str(product.material),"paid_cost":int(product.paid_cost)}
	return result

static func decode_openings(data:Dictionary,checked:Dictionary)->Dictionary:
	if is_grid_format(int(data.get("wall_format",0))):
		var result=read_openings(data,checked.walls)
		if result.ok:result.walls=checked.walls
		return result
	var hosted=_hosted_openings(data,checked)
	if not hosted.ok:return hosted
	var imported=import_validated(checked.shell_products,checked.shell_segment_products,checked.walls,hosted.attachments)
	if not imported.ok:return {"ok":false,"error":"Could not import existing building: "+str(imported.error)}
	return {"ok":true,"walls":imported.walls,"attachments":imported.attachments,"next_attachment_id":hosted.next_attachment_id}

static func _hosted_openings(data:Dictionary,checked:Dictionary)->Dictionary:
	var codec=Runtime.new()
	if int(data.version)<5:
		var legacy=Openings.initial_attachments();legacy[0].width=Footprint.LEGACY_DOOR_WIDTH
		return {"ok":true,"attachments":legacy,"next_attachment_id":2}
	var bad={"ok":false,"error":"Invalid hosted door/window data"}
	if not codec._integer(data.get("wall_attachment_format"),1,1) or not data.get("wall_attachments") is Array or data.wall_attachments.size()>300:return bad
	var attachments:Array[Dictionary]=[];var ids={};var highest=0
	for raw in data.wall_attachments:
		if not raw is Dictionary or not codec._integer(raw.get("id"),1,1000000000) or ids.has(int(raw.id)):return bad
		if raw.get("kind") not in Openings.PRICES or not raw.get("host_id") is String or raw.host_id.length()>80:return bad
		var width=raw.get("width");var offset=raw.get("offset")
		if not (width is int or width is float) or not (offset is int or offset is float) or not is_finite(float(width)) or not is_finite(float(offset)):return bad
		if not is_equal_approx(float(width),float(Openings.WIDTHS[raw.kind])) and not (raw.kind=="door" and (is_equal_approx(float(width),.76) or is_equal_approx(float(width),Footprint.LEGACY_DOOR_WIDTH) or is_equal_approx(float(width),Footprint.DOOR_WIDTH))):return bad
		if not codec._integer(raw.get("paid_cost"),0,int(Openings.PRICES[raw.kind])) or int(raw.paid_cost) not in [0,int(Openings.PRICES[raw.kind])]:return bad
		attachments.append({"id":int(raw.id),"kind":str(raw.kind),"host_id":str(raw.host_id),"offset":float(offset),"width":float(width),"paid_cost":int(raw.paid_cost)})
		ids[int(raw.id)]=true;highest=maxi(highest,int(raw.id))
	if not codec._integer(data.get("next_attachment_id"),highest+1,1000000001):return bad
	var state=ShellSegments.state(checked.shell_products,checked.shell_segment_products)
	var reason=ShellSegments.support_error(state,checked.walls,attachments)
	if reason!="":return {"ok":false,"error":reason}
	return {"ok":true,"attachments":attachments,"next_attachment_id":int(data.next_attachment_id)}

static func import_validated(products:Dictionary,segments:Dictionary,old_walls:Array,old_openings:Array)->Dictionary:
	var projection=LegacyEdges.project_validated_legacy(products,segments,old_walls,old_openings)
	if not projection.ok:return projection
	var walls:Array[Dictionary]=[];var by_id={}
	for edge in projection.edges.values():
		var phase=Openings.axis_value(edge.a-edge.pattern_origin,edge.axis)
		var placement={}
		# The strict old projection remains read-only evidence. Normalize only
		# the installed body's normal profile, never its edge, receipts or phase.
		if not is_zero_approx(phase):
			placement=Walls.PLACEMENT.duplicate();placement.pattern_offset=phase
		var wall=Walls.installed(str(edge.id),edge,int(edge.paid_cost),int(edge.refund_credit),placement)
		walls.append(wall);by_id[wall.id]=wall
	var openings:Array[Dictionary]=[]
	for opening in projection.openings:
		var first:Dictionary=by_id[opening.wall_ids[0]]
		var offset=Openings.axis_value((opening.a+opening.b)*.5-Vector2(first.x,first.z),first.axis)
		openings.append({"id":int(opening.id),"kind":str(opening.kind),"wall_ids":opening.wall_ids.duplicate(),"offset":offset,"width":float(opening.width),"paid_cost":int(opening.paid_cost)})
	var error=WallSupportValidation.error(walls,openings)
	if error!="":return {"ok":false,"error":error}
	return {"ok":true,"walls":walls,"attachments":openings,"migration_report":projection.migration_report}

static func preserve_original(original:PackedByteArray,destination:String)->String:
	# The isolated candidate cannot replace an imported payload unless its exact
	# original bytes have a verified content-addressed recovery copy. Existing
	# recovery files are only read; a conflicting copy stops the entire save.
	if original.is_empty():return ""
	var context:=HashingContext.new()
	if context.start(HashingContext.HASH_SHA256)!=OK or context.update(original)!=OK:
		return "Could not verify original building backup; save left unchanged"
	var digest:=context.finish().hex_encode()
	if digest.length()!=64:return "Could not verify original building backup; save left unchanged"
	var path=destination+".pre-grid-"+digest+".json"
	if FileAccess.file_exists(path):
		return "" if FileAccess.get_sha256(path)==digest else "Original building backup differs; save left unchanged"
	var file=FileAccess.open(path,FileAccess.WRITE)
	if file==null:return "Could not preserve original building save; save left unchanged"
	file.store_buffer(original);file.flush();var error=file.get_error();file.close()
	if error!=OK or FileAccess.get_sha256(path)!=digest:return "Could not verify original building backup; save left unchanged"
	return ""
