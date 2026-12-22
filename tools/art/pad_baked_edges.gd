extends SceneTree
## Run after Blender exports, before Godot import. Fill only zero-coverage
## texels so straight-alpha mipmaps cannot average the silhouette with black.
## Three filter footprints at the authored 16 texels per screen pixel.
const PAD := 48

const ROOTS := ["res://assets/furniture", "res://assets/exterior"]
const RECALL := "res://assets/effects/CupRecall.png"
const MUSIC := "res://assets/ui/wood_hud/music.png"
const FILTERS := {
	"compress/mode": 0,
	"mipmaps/generate": true,
	"mipmaps/limit": -1,
	"process/size_limit": 0,
	"process/fix_alpha_border": true,
	"process/premult_alpha": false,
}
var write := false
var repaired := 0

func pad(image:Image) -> int:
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
	if changed:
		image.set_data(w,image.get_height(),false,Image.FORMAT_RGBA8,data.to_byte_array())
	return changed

func finish(path:String, standalone:bool) -> bool:
	var file := ProjectSettings.globalize_path(path)
	var image := Image.new()
	if image.load(file)!=OK or image.get_format()!=Image.FORMAT_RGBA8:
		printerr("Expected an RGBA8 PNG: ",path)
		return false
	if not standalone and (not write or FileAccess.file_exists(path+".import")):
		var config := ConfigFile.new()
		if config.load(path+".import")!=OK:
			printerr("Missing import settings: ",path)
			return false
		# The original music painting is read as bytes and mipmapped by the game.
		if path==MUSIC:
			if config.get_value("remap","importer","")!="keep":
				printerr("Music source must be kept as PNG: ",path)
				return false
		else:
			for key in FILTERS:
				if config.get_value("params",key,null)!=FILTERS[key]:
					printerr(path,".import requires ",key,"=",FILTERS[key])
					return false
	var changed := 0
	if path.begins_with("res://assets/exterior/blossom/"):
		const Cars = preload("res://scripts/rendering/car_frames.gd")
		var turns := path.ends_with("Turn.png")
		if image.get_size()!=(Cars.TURN_SIZE if turns else Cars.SIZE):return false
		var page := Cars.Page.ROAD
		if turns:page=Cars.Page.DEPARTURE if path.ends_with("ExitTurn.png") else Cars.Page.ARRIVAL
		for index in Cars.COUNT:
			if Cars.page(index)!=page:continue
			var rect := Cars.region(index)
			var frame := image.get_region(rect)
			changed+=pad(frame)
			image.blit_rect(frame,Rect2i(Vector2i.ZERO,rect.size),rect.position)
	elif path.begins_with("res://assets/exterior/bus_stop_c/") and path.get_basename().right(2).is_valid_int():
		var size := Vector2i(480,384)
		if image.get_size()!=size*Vector2i(6,1):return false
		for col in 6:
			var at := Vector2i(col,0)*size
			var frame := image.get_region(Rect2i(at,size))
			changed+=pad(frame)
			image.blit_rect(frame,Rect2i(Vector2i.ZERO,size),at)
	elif path==RECALL:
		# A glow in one animation cell must never tint its neighbour.
		var size := Vector2i(256,320)
		if image.get_size()!=size*Vector2i(8,6):
			printerr("Unexpected cup recall sheet size: ",path)
			return false
		for row in 6:
			for col in 8:
				var at := Vector2i(col,row)*size
				var frame := image.get_region(Rect2i(at,size))
				changed+=pad(frame)
				image.blit_rect(frame,Rect2i(Vector2i.ZERO,size),at)
	else:
		changed=pad(image)
	if not changed:return true
	if not write:
		printerr("Missing or stale transparent RGB padding: ",path," (",changed," texels)")
		return false
	var temp := file+".padding.tmp"
	if image.save_png(temp)!=OK or DirAccess.rename_absolute(temp,file)!=OK:
		printerr("Could not install padded PNG: ",path)
		return false
	print("Padded ",path," (",changed," transparent texels)")
	repaired+=1
	return true

func collect(folder:String, paths:Array[String]) -> bool:
	var dir := DirAccess.open(folder)
	if dir==null:
		printerr("Cannot scan baked art: ",folder)
		return false
	for name in dir.get_files():
		if name.get_extension().to_lower()=="png":paths.append(folder.path_join(name))
	for name in dir.get_directories():
		if not collect(folder.path_join(name),paths):return false
	return true

# The guard must still catch an unpadded export if the algorithm changes.
# Use a coloured, partially covered pixel against transparent black. A row
# boundary between it and a far-away pixel must not shortcut the padding.
func regression_check() -> bool:
	var image := Image.create(64,2,false,Image.FORMAT_RGBA8)
	var edge := Color8(232,208,186,127)
	image.set_pixel(0,1,edge)
	var original := image.get_pixel(0,1)
	if pad(image)==0 or image.get_pixel(0,1)!=original:return false
	if image.get_pixel(63,0)!=Color(0,0,0,0) or pad(image)!=0:return false
	if image.generate_mipmaps()!=OK:return false
	var data := image.get_data()
	var offset := image.get_mipmap_offset(1)
	return (data[offset+3]>0 and data[offset+3]<127
			and data[offset]==232 and data[offset+1]==208 and data[offset+2]==186)

func _initialize():
	var args := OS.get_cmdline_user_args()
	if args.is_empty() or args[0] not in ["--check","--write"]:
		printerr("Use --check or --write, optionally followed by absolute standalone PNG paths")
		quit(2)
		return
	if not regression_check():
		printerr("Baked edge regression: coverage, row boundary, repeatability or mip colour")
		quit(1)
		return
	write=args[0]=="--write"
	var paths:Array[String]=[]
	var standalone := args.size()>1
	if standalone:
		for path in args.slice(1):
			if not path.is_absolute_path() or path.get_extension().to_lower()!="png":
				printerr("Expected absolute PNG path: ",path)
				quit(2)
				return
			paths.append(path)
	else:
		for folder in ROOTS:
			var before := paths.size()
			if not collect(folder,paths) or before==paths.size():
				printerr("No baked images found in ",folder)
				quit(2)
				return
		paths.append(RECALL)
		paths.append(MUSIC)
	var failed := 0
	for path in paths:
		if not finish(path,standalone):failed+=1
	print("BAKED_EDGES files=",paths.size()," repaired=",repaired," failed=",failed)
	if failed:printerr("Run tools/art/pad_baked_edges.gd with --write, then verify import settings and recheck.")
	quit(1 if failed else 0)
