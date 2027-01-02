extends RefCounted
## The section key is a named house/material archive record. All attributes
## are authored after cutting open the doors. No coordinate-based selection.
const DIR="res://terrain/hand/"
var lo:int
var clear_slot:int
var index:Dictionary
var maps:=Texture2DArray.new()
var spans:={}
var capture:Callable
var buffers:={}
var material:ShaderMaterial

func reserve(materials):
	var file:=FileAccess.open(DIR+"courses.bin",FileAccess.READ)
	var pixels:=file.get_buffer(file.get_length()).decompress(512*512*4*6,FileAccess.COMPRESSION_DEFLATE)
	var layers:Array[Image]=[]
	for i in 6:
		var image:=Image.create_from_data(512,512,false,Image.FORMAT_RGBA8,pixels.slice(i*1048576,(i+1)*1048576))
		image.generate_mipmaps()
		layers.append(image)
	maps.create_from_images(layers)
	material=ShaderMaterial.new()
	material.shader=preload("res://terrain/hand/lime.gdshader")
	material.set_shader_parameter("courses",maps)
	lo=materials.size()
	materials.append(material)
	# Small village openings have a pane on both faces of the reveal.
	# Use a single softer tint for these panes in full sun.
	clear_slot=materials.size()
	materials.append(preload("res://town/shell_paint.gd").make(Color(.65,.74,.80,.214),.48))
	index=JSON.parse_string(FileAccess.get_file_as_string(DIR+"streets.json"))
	for street in index:
		var path=DIR+street+".bin"
		if not FileAccess.file_exists(path):continue
		var f=FileAccess.open(path,FileAccess.READ)
		var info=JSON.parse_string(f.get_buffer(f.get_32()).get_string_from_utf8())
		spans[street]=info
		buffers[street]=[f,f.get_position()]

func take(source,offset,geometry,edges,batches)->bool:
	if not source.begins_with("wheat/"):return false
	var key:=str(int(offset))
	for street in index:
		var spec=index[street]
		if source!=spec.file or not spec.rows.has(key):continue
		var row=spec.rows[key]
		if not edges.is_empty():
			for i in 3:geometry[i].append_array(edges[i])
			edges.clear()
		if capture.is_valid():
			capture.call(street,key,geometry)
			return false
		if not spans.has(street) or not spans[street].has(key):return false
		var piece=spans[street][key]
		var count:int=geometry[0].size()/12
		if count!=int(piece[2]):
			push_error("Changed village archive, recheck house "+str(row[0])+" part "+key)
			return false
		var bin:FileAccess=buffers[street][0]
		bin.seek(buffers[street][1]+int(piece[0]))
		var data=bin.get_buffer(int(piece[1])).decompress(int(piece[3]),FileAccess.COMPRESSION_DEFLATE)
		if not batches.has(lo):batches[lo]=[PackedByteArray(),PackedByteArray(),PackedByteArray(),PackedByteArray(),PackedByteArray(),PackedByteArray(),PackedByteArray()]
		var batch=batches[lo]
		var extra:int=int(piece[4])
		var replace_faces:bool=piece.size()>5
		if replace_faces:
			count=0
			extra=int(piece[5])
		var cursor:=0
		for i in 3:
			if not replace_faces:batch[i].append_array(geometry[i])
			var length:int=extra*(16 if i==2 else 12)
			batch[i].append_array(data.slice(cursor,cursor+length))
			cursor+=length
		for i in 4:
			var length:int=(count+extra)*(8 if i<2 else 12)
			batch[i+3].append_array(data.slice(cursor,cursor+length))
			cursor+=length
		assert(cursor==data.size())
		return true
	return false

# Old village glass was archived as Windows, not as WindowGlass.
func glazing(source:String,key:int)->int:
	if source.begins_with("wheat/"):
		for street in index:
			var spec=index[street]
			if spec.file==source and float(key) in spec.glass:
				return 1 if street in ["mai","luoyu"] else clear_slot
	return -1
