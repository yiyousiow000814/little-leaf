extends SceneTree
const Frames=preload("res://scripts/rendering/asset_frames.gd")
const Sprite=preload("res://scripts/rendering/atlas_sprite.gd")

var target=OS.get_environment("HEAT")+"/"
var summary={"status":"Isolated Godot import and replay of captured station state; no runtime activation.","runs":[]}
var spec
var stock
var lib=Frames.new()
var tex
var sprite=Sprite.new()
var metrics

func v(a):
	return Vector2(float(a[0]),float(a[1]))

func rect(a):
	return Rect2i(int(a[0]),int(a[1]),int(a[2]),int(a[3]))

func read(n):return JSON.parse_string(FileAccess.get_file_as_string(target+n+".json"))

func packit():
	var src=read("input-locations")
	var out=Image.create(int(spec.page[0]),int(spec.page[1]),false,Image.FORMAT_RGBA8)
	var atlas={}
	for name in spec.cells:
		var d=spec.cells[name]
		assert(FileAccess.get_sha256(src[name])==d.source_sha256)
		var cut=rect(d.crop)
		var region=rect(d.region)
		var img=Image.load_from_file(src[name])
		img.convert(Image.FORMAT_RGBA8)
		assert(img.get_size().x>=cut.end.x and img.get_size().y>=cut.end.y)
		assert(cut.encloses(img.get_used_rect()) and cut.size==region.size)
		out.blit_rect(img,cut,region.position)
		var anchors={}
		for a in d.anchors:anchors[a]=v(d.anchors[a])
		atlas[name]={"pivot":v(d.pivot),"pixels_per_unit":4.0,"region":Rect2(region),"anchors":anchors}
	var data=spec.assets.duplicate(true)
	for a in data:
		a.version=1
		a.footprint=Vector2i.ONE
		for t in a.directions:
			for state in t:
				for step in t[state].steps:step.duration=1.0
	var payload={"format":1,"pages":[{"png":out.save_png_to_buffer(),"cells":atlas}],"assets":data}
	var file=FileAccess.open(target+"stove_b.frames",FileAccess.WRITE);file.store_buffer(var_to_bytes(payload));file.close()

func step(clip,key,count):
	assert(key>=0 and key<count)
	return clip.sample((float(key)+.5)/float(count))

func draw_plate():
	var vector = FileAccess.get_file_as_string(target + "objects/Dish-T1-B.svg")
	assert(vector.contains("scale(1.1)") and not vector.contains("href="))
	var image = Image.new()
	if image.load_svg_from_string(vector) != OK or image.get_size() != Vector2i(512, 480):
		quit(2)
		return
	quit(image.save_png(target + "objects/Dish-T1-B.png"))

func _initialize():
	if OS.get_environment("BAKE") == "dish":
		draw_plate()
		return
	spec=read("layers");metrics=read("measurements")
	if OS.get_environment("BAKE")=="yes":packit()
	var sha=FileAccess.get_sha256(target+"stove_b.frames")
	var expected=OS.get_environment("EXPECTED")
	if expected!="" and sha!=expected:quit(3);return
	stock=bytes_to_var(FileAccess.get_file_as_bytes(target+"stove_b.frames"))
	if not lib.load_pack(stock) or lib.load_pack(stock):quit(4);return
	summary["bin_sha256"]=sha;summary["png_surface_pixels"]=lib.pixels;summary["steps"]=lib.steps
	summary["engine"]=Engine.get_version_info().string;summary["cells"]=lib.cells.size()
	tex=Image.new()
	assert(tex.load_png_from_buffer(stock.pages[0].png)==OK)
	tex.convert(Image.FORMAT_RGBA8)
	for id in spec.cells:
		var c=lib.cells[id]
		var code=HashingContext.new()
		code.start(HashingContext.HASH_SHA256)
		code.update(tex.get_region(Rect2i(c.region)).get_data())
		assert(code.finish().hex_encode()==spec.cells[id].rgba_x4_crop)
		assert(c.anchors.origin.length()<.00001)
		c.bind_to(sprite)
		assert(sprite.scale==Vector2(.25,.25) and sprite.region_rect==c.region and not sprite.centered and sprite.region_filter_clip_enabled)
	var count=0
	var n_knobs=0
	var count_hot=0
	var count_wisp=0
	var mx=0.0
	for t in range(4):
		var gas=lib.assets["study.b3.terminal"].directions[t]
		for group in ["ports","vent"]:
			var clip=gas[group]
			var steps=44 if group=="ports" else 26
			assert(clip.frames.size()==steps)
			for i in steps:
				var frame=step(clip,i,steps)
				assert(frame[0].slot=="body" and frame[0].cell==gas.idle.sample(0)[0].cell)
				if group=="ports" and i==0:
					assert(frame.size()==1)
				else:
					assert(frame.size()==2 and frame[1].slot==("ports" if group=="ports" else "lid"))
					assert(frame[1].cell==lib.cells["t%d-%s-%02d"%[t,group,i]])
		var plate=lib.assets["study.b3.output"].directions[t]
		var proof=metrics.state_sampling[str(t)]
		var front=(t==0 or t==3)
		var idle=gas.idle.sample(0.)
		assert(idle.size()==(2 if front else 1))
		if front:assert(idle[1].slot=="dial")
		var h=gas.steady.sample(0.)
		var w=gas.held_unlit.sample(0.)
		assert(h[1].slot=="ports" and h.size()==w.size()+1)
		assert(h[2].slot==("pan" if front else "handle"))
		assert(w[1].slot==("pan" if front else "handle"))
		var prior_hot=false
		var sealed=false
		var releases=0
		var prefix=-1
		for k in range(32):
			var stamp=proof.rows[k]
			var st=[]
			var dis=[]
			var seconds=stamp[1]
			var remaining=stamp[2]
			if remaining!=null:
				assert(not sealed and stamp[3]=="kitchen" and stamp[4]=="cooking" and stamp[5]>0 and stamp[6]>0)
				assert(absf(seconds+remaining-45.)<.00001 and remaining>0. and remaining<=.400001)
				var tick=floori((.4-float(remaining))*60.+.000001)
				assert(tick==k)
				prior_hot=true
				st=step(gas.last24,tick,24)
				assert(st.size()==idle.size()+1 and st[0].cell==idle[0].cell)
				assert(st[1].slot=="vessel" and st[1].cell==lib.cells["t%d-heat-%02d"%[t,tick]])
				mx=maxf(mx,st[1].cell.anchors.reach.distance_to(v(stamp[7])))
				assert(st[1].cell.anchors.pan.distance_to(v(stamp[8]))<.00001)
				count_hot+=1
			else:
				assert(stamp[3]=="station" and stamp[4]=="idle" and stamp[5]==-1 and stamp[6]==-1 and v(stamp[7]).distance_to(Vector2(0,-25))<.0001)
				st=idle
				if prior_hot and not sealed:
					assert(k==24)
					prefix=int(stamp[0])
					releases+=1
					prior_hot=false
					sealed=true
				var age=int(stamp[0])-prefix
				if age>=0 and age<7 and sealed:
					dis=step(plate.residual,age,7)
					assert(dis.size()==2 and dis[1].slot=="rim" and dis[1].cell==lib.cells["pearl-%d"%age])
					count_wisp+=1
				else:dis=plate.idle.sample(0.)
				assert(dis[0].cell==lib.cells.plate and dis[0].cell.anchors.reach==Vector2.ZERO and dis[0].cell.anchors.carry==Vector2(-4,2))
			if front:
				assert(st[-1].slot=="dial" and st[-1].cell==idle[1].cell)
				n_knobs+=1
			else:
				for r in st:assert(r.slot!="dial")
			var changed=[]
			for s in st+dis:changed.append(s.slot)
			summary.runs.append([t,k,changed])
			count+=1
		assert(releases==1)
		# A cold station without a verified edge must sample idle alone, never residual.
		assert(plate.idle.sample(.99).size()==1 and plate.idle.sample(.99)[0].cell==lib.cells.plate)
	assert(count==128 and count_hot==96 and count_wisp==28 and n_knobs==64 and mx<.00001)
	summary["critical"]={"samples":count,"hot":count_hot,"carryover":count_wisp,"front_control":n_knobs,"max_grip_anchor_error":mx}
	var file=FileAccess.open(target+"transport.json",FileAccess.WRITE);file.store_string(JSON.stringify(summary," "));file.close()
	print("VALIDATED B station + plate archive only: ",summary.critical," unique ",lib.cells.size()," atlas ",lib.pixels," hash ",sha)
	sprite.free()
	quit(0)
