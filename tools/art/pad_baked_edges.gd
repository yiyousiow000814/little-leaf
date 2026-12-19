extends SceneTree
## Run after Blender exports, before Godot import. Fill only zero-coverage
## texels so straight-alpha mipmaps cannot average the silhouette with black.
## Three filter footprints at the authored 16 texels per screen pixel.
const PAD := 48

func pad(path:String) -> bool:
	var image := Image.new()
	if image.load(ProjectSettings.globalize_path(path))!=OK or image.get_format()!=Image.FORMAT_RGBA8:
		push_error("Expected RGBA8: "+path)
		return false
	var w := image.get_width()
	var data := image.get_data().to_int32_array()
	var count := data.size()
	var seen := PackedByteArray()
	seen.resize(count)
	var queue := PackedInt32Array()
	# Seed the transition, not every opaque pixel. Use a separate visit map
	# so that no stage rounds or rewrites antialiased alpha or contact shadows.
	for i in count:
		if data[i]>>24==0:continue
		seen[i]=1
		if (i>=w and data[i-w]>>24==0 or i+w<count and data[i+w]>>24==0
				or i%w>0 and data[i-1]>>24==0 or i%w<w-1 and data[i+1]>>24==0):
			queue.append(i)
	var start := 0
	var changed := 0
	var offsets := PackedInt32Array([-w,w,-1,1])
	for step in PAD:
		var end := queue.size()
		if start==end:break
		for cursor in range(start,end):
			var i := queue[cursor]
			for delta in offsets:
				var k := i+delta
				if k<0 or k>=count or seen[k]:continue
				if (delta==-1 and i%w==0) or (delta==1 and k%w==0):continue
				var rgb := data[i]&0xffffff
				if data[k]!=rgb:
					data[k]=rgb
					changed+=1
				seen[k]=1
				queue.append(k)
		start=end
	print(path," changed=",changed)
	if changed==0:return true
	image.set_data(w,image.get_height(),false,Image.FORMAT_RGBA8,data.to_byte_array())
	return image.save_png(ProjectSettings.globalize_path(path))==OK

func _initialize():
	for folder in ["furniture/kitchen","furniture/retro","furniture/oak","furniture/bookcase","exterior/bus_stop_c"]:
		var root_path:String = "res://assets/"+folder+"/"
		for file in DirAccess.get_files_at(root_path):
			if file.ends_with(".png") and not pad(root_path+file):
				quit(1)
				return
	quit()
