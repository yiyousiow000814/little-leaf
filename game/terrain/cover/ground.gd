extends Node3D
# A paint page has exactly the same extent as the 768 m terrain mesh.
# Share it between soil, plot culling and grass, including atlas edge cells.
const DIR="res://terrain/cover/"
var pages:Dictionary
var images:Dictionary
var shared:Dictionary
var detail:int
var materials:Dictionary
@onready var quality=get_node("/root/Quality")
var tufts

func _image(name:String)->Image:
	var image:=Image.new()
	var result:=image.load_png_from_buffer(FileAccess.get_file_as_bytes(DIR+name+".bin"))
	assert(result==OK)
	return image

func setup(world):
	detail=quality.level.scenery
	quality.changed.connect(_quality_changed)
	pages=JSON.parse_string(FileAccess.get_file_as_string(DIR+"index.json"))
	var brush:=_image("brush")
	brush.generate_mipmaps()
	var region:=_image("region")
	var nature:=_image("nature")
	shared={"paint_map":ImageTexture.create_from_image(brush),
		"cv_region":ImageTexture.create_from_image(region),
		"cv_nature":ImageTexture.create_from_image(nature),
		"cover_detail":int(quality.number("scenery","ground"))}
	tufts=load(DIR+"tufts.gd").new()
	add_child(tufts)
	tufts.setup(world,region,nature)
	_verges(world.get_node_or_null("places"))

## Level shoulders of parking places (places/verge_paint.gd) use the same paint.
## One coarse map of kinds and one of colours cover the whole world.
func _verges(places):
	if places==null or places.verges.paint==null:return
	var kinds:=ImageTexture.create_from_image(_image("verge"))
	var paint:ShaderMaterial=places.verges.paint
	for key in shared:paint.set_shader_parameter(key,shared[key])
	paint.set_shader_parameter("cover_on",true)
	paint.set_shader_parameter("cover_rect",Vector4(0,0,28032,17616))
	paint.set_shader_parameter("cover_kind",kinds)
	paint.set_shader_parameter("cover_soft",kinds)
	paint.set_shader_parameter("earth_tint",ImageTexture.create_from_image(_image("verge_tint")))
	materials["verges"]=paint

func _quality_changed(keys:Array):
	if not "scenery" in keys:return
	detail=quality.level.scenery
	shared.cover_detail=int(quality.number("scenery","ground"))
	for material in materials.values():
		material.set_shader_parameter("cover_detail",shared.cover_detail)

func follow(eye:Vector3):
	tufts.focus(eye)

func release(origin:Vector2i):
	if images.erase(origin):
		materials.erase(origin)
		tufts.drop(origin)

func bind(id:String,origin:Vector2i,material:ShaderMaterial,lift:Image,tint:Image,mai_snapshot=null):
	if not pages.has(id):return
	var file=FileAccess.open(DIR+"pages/"+id,FileAccess.READ)
	var width=file.get_32()*768
	var raw=file.get_buffer(file.get_length()-4).decompress(width*width*4,FileAccess.COMPRESSION_DEFLATE)
	assert(raw.size()==width*width*4)
	var data=Image.create_from_data(width,width,false,Image.FORMAT_RGBA8,raw)
	if id=="12_12.bin":preload("res://terrain/places/terminal91.gd").east_lawn(origin,data)
	images[origin]=data
	materials[origin]=material
	var texture=ImageTexture.create_from_image(data)
	for key in shared:material.set_shader_parameter(key,shared[key])
	if get_parent().has_node("StationSurvey") and Rect2i(origin,Vector2i(769,769)).intersects(Rect2i(6070,10808,85,115)):
		material.set_shader_parameter("seaside_green",true)
	material.set_shader_parameter("cover_on",true)
	for i in range(0,raw.size(),388):
		if raw[i]==8:
			material.set_shader_parameter("cover_snow",true)
			break
	material.set_shader_parameter("cover_rect",Vector4(origin.x,origin.y,768.,768.))
	material.set_shader_parameter("cover_kind",texture)
	material.set_shader_parameter("cover_soft",texture)
	if id=="5_15.bin" or id=="5_14.bin":
		material.set_shader_parameter("cape_grass",preload("res://terrain/cape/lawn.gd").coverage(raw,width,origin))
		material.set_shader_parameter("cape_yards",true)
	tufts.page(origin,data,lift,tint,mai_snapshot)

# A 96 m meadow crosses up to four 768 m terrain pages. Composite only
# this small overlap at half-metre resolution, never a whole world mask.
func plot(origin:Vector2i)->Texture2D:
	var box=Rect2i(origin,Vector2i(96,96))
	var mask:Image
	for start:Vector2i in images:
		var overlap=box.intersection(Rect2i(start,Vector2i(768,768)))
		if not overlap.has_area():continue
		if mask==null:mask=Image.create(192,192,false,Image.FORMAT_RGBA8)
		var data:Image=images[start]
		var scale=2 if data.get_width()==1536 else 1
		var chunk=Rect2i((overlap.position-start)*scale,overlap.size*scale)
		var dest=(overlap.position-origin)*2
		if scale==1:
			var sub=data.get_region(chunk)
			sub.resize(overlap.size.x*2,overlap.size.y*2,Image.INTERPOLATE_NEAREST)
			mask.blit_rect(sub,Rect2i(Vector2i.ZERO,overlap.size*2),dest)
		else:
			mask.blit_rect(data,chunk,dest)
	return ImageTexture.create_from_image(mask) if mask else null
