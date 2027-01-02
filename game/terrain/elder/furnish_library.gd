extends "res://town/furnish.gd"
## Same indoor renderer and source PBR shader, with a small standalone palette
## for the forest. No need to hold the mainland's whole palette or mesh banks.

func _init(catalog: Dictionary):
	models = catalog
	banks[0] = FileAccess.open("res://terrain/elder/furnish.bin",FileAccess.READ)

func _palette():
	var quality = preload("res://quality/access.gd").current()
	var file := FileAccess.open("res://terrain/elder/furnish_palette.bin",FileAccess.READ)
	var rows := file.get_32()
	var count := file.get_32()
	var entries := file.get_buffer(rows*48)
	var layers: Array[Image] = []
	for n in count:
		var data := file.get_buffer(file.get_32())
		var image := Image.new()
		var error := image.load_jpg_from_buffer(data) if data[0]==255 else image.load_png_from_buffer(data)
		assert(error == OK)
		image.convert(Image.FORMAT_RGBA8)
		image.generate_mipmaps()
		layers.append(quality.fit_texture(image))
	var palette := ImageTexture.create_from_image(Image.create_from_data(3,rows,false,Image.FORMAT_RGBAF,entries))
	var textures := Texture2DArray.new()
	var status := textures.create_from_images(layers)
	assert(status == OK)
	var glass := Shader.new()
	glass.code = "#define TRANSLUCENT\n"+PAINT.code
	for shader in [PAINT,glass]:
		var mat := ShaderMaterial.new()
		mat.shader = shader
		mat.set_shader_parameter("pbr",palette)
		mat.set_shader_parameter("prints",textures)
		paints.append(mat)
