extends RefCounted
## Cached tree and bin passes.
const BAKE_SCALE=4
const WIDTH=1024
var state="cold"
var texture:Texture2D
var size=Vector2i(WIDTH,0)
var entries:Array=[]
var regions={}
var rectangles={}
var bases={}
var stats={"state":"cold","bake_scale":4,"conversion":"Native4x original geometry, straight-alpha conversion, alpha-edge repair; level-zero filtering"}
var _bake_viewports: Array = []
var _started_us=0
func _init():
	add_part("tree",Rect2(-55,-141,110,148),{"type":"tree"})
	for rotation in range(4):add_part("bin/%d"%rotation,Rect2(-21,-37,42,51),{"type":"bin","rotation":rotation})
	entries.sort_custom(func(a,b):return a.bounds.size.y>b.bounds.size.y if a.bounds.size.y!=b.bounds.size.y else a.key<b.key)
	var x=0;var y=0;var row_height=0;var area=0
	for entry in entries:
		var pixels=Vector2i(entry.bounds.size*BAKE_SCALE)
		if x+pixels.x>WIDTH:y+=row_height;x=0;row_height=0
		regions[entry.key]=Rect2(x,y,pixels.x,pixels.y);x+=pixels.x;row_height=maxi(row_height,pixels.y);area+=pixels.x*pixels.y
	size.y=y+row_height
	stats.merge({"parts":entries.size(),"width":size.x,"height":size.y,"retained_rgba_bytes_estimate":size.x*size.y*4,"packing_utilization":float(area)/(size.x*size.y)},true)
func add_part(key:String,bounds:Rect2,data:Dictionary):
	data["key"]=key;data["bounds"]=bounds;entries.append(data);rectangles[key]=bounds
func is_ready()->bool:return state=="ready" and texture!=null
func request(artist:Node2D):
	if state!="cold" or not artist.is_inside_tree():return
	if DisplayServer.get_name()=="headless":state="headless_fallback";stats.state=state;return
	if preload("res://scripts/rendering/cafe_prebaked_atlas.gd").try_load(self,"moving",size):return
	state="warming";stats.state=state;_started_us=Time.get_ticks_usec();_build.call_deferred(artist.get_tree())
func _viewport(tree:SceneTree)->SubViewport:
	var v=SubViewport.new();v.size=size;v.disable_3d=true;v.transparent_bg=true
	v.render_target_update_mode=SubViewport.UPDATE_ONCE;v.render_target_clear_mode=SubViewport.CLEAR_MODE_ALWAYS;tree.root.add_child(v);_bake_viewports.append(v);return v
func _build(tree:SceneTree):
	if state != "warming":return
	var script=load("res://scripts/rendering/moving_art_painter.gd")
	if script==null:_fail("Painter unavailable");return
	var viewport=_viewport(tree);var painter=script.new();painter.atlas=self;viewport.add_child(painter)
	await RenderingServer.frame_post_draw
	if state != "warming":return
	await tree.process_frame
	if state != "warming":return
	var straight=_viewport(tree);var converter=TextureRect.new();converter.texture=viewport.get_texture();converter.size=Vector2(size);converter.texture_filter=CanvasItem.TEXTURE_FILTER_NEAREST
	var shader=Shader.new();shader.code="shader_type canvas_item; render_mode unshaded, blend_disabled; void fragment(){vec4 c=texture(TEXTURE,UV);COLOR=vec4(c.a>0.0?c.rgb/c.a:vec3(0.0),c.a);}"
	var material=ShaderMaterial.new();material.shader=shader;converter.material=material;straight.add_child(converter)
	await RenderingServer.frame_post_draw
	if state != "warming":return
	var image=straight.get_texture().get_image()
	if image==null or image.is_empty() or image.get_size()!=size:viewport.queue_free();straight.queue_free();_fail("Empty native readback");return
	image.convert(Image.FORMAT_RGBA8);image.fix_alpha_edges();texture=ImageTexture.create_from_image(image)
	stats["retained_image_bytes"]=image.get_data().size();stats["warmup_ms"]=(Time.get_ticks_usec()-_started_us)/1000.0;stats["bake_draws"]=int(painter.bake_draws)
	state="ready";stats.state=state;viewport.queue_free();straight.queue_free()
func cancel_prepare(reason: String):
	if state not in ["cold","warming"]:return
	state = "failed_fallback";stats.state = state;stats["reason"] = reason
	for viewport in _bake_viewports:
		if is_instance_valid(viewport) and not viewport.is_queued_for_deletion():viewport.queue_free()
	_bake_viewports.clear()

func _fail(reason:String):
	state="failed_fallback";stats.state=state;stats["reason"]=reason;push_warning("Moving art cache uses original fallback: "+reason)
func draw_part(artist:Node2D,key:String,p:Vector2,scale=1.0):
	var rect:Rect2=rectangles[key]
	preload("res://scripts/rendering/cafe_canvas_draw.gd").draw_texture_rect_region(artist,texture,Rect2(p+rect.position*scale,rect.size*scale),regions[key])
