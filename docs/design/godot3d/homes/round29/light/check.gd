extends SceneTree
## Verify authored emitters independently of the renderer and mesh batches.
const Lamps=preload("res://terrain/places/world_lamps.gd")
const Models=preload("res://terrain/petals/models.gd")
const DATA="res://terrain/places/lamp_styles.json"
# From b081c648 light_0 / light_1 nodes, local Y, +Z, colour, energy, range.
const EXPECT={
	"小叶镇_大街_高":[[5.10,.125,"ffdca0",4.46,15.3]],
	"小叶镇_大街_低":[[3.75,.1,"ffdca0",2.77,11.8]],
	"星川_步行街_高":[[6.862947598,1.339272836,"ffeacb",6.27,13.4],[3.125196507,.111968909,"ffeacb",2.09,7.4]],
	"星川_步行街_低":[[4.3,1.,"ffeacb",3.,9.],[2.,.1,"ffeacb",1.,5.]]
}
var errors:=0

func _initialize():call_deferred("run")

func check(ok:bool,why:String):
	if ok:return
	errors+=1
	push_error(why)

func count(rig)->int:
	var n:=0
	for l in rig.get_children():
		if not l is Light3D or not l.visible:continue
		n+=1
		check(l in rig.pool and not l.shadow_enabled,"Leaked light")
	check(n<=rig.budget,"Exceeded quality budget")
	return n

func verify_source(rig,origin:Vector3,color:Color,power:float,reach:float,id:int):
	var n:=0
	for l in rig.pool:
		if not l.visible or l.position.distance_to(origin)>.008:continue
		n+=1
		check(l is OmniLight3D and is_equal_approx(l.omni_range,reach),"Wrong range "+str(id))
		check(is_equal_approx(l.light_energy,power),"Wrong power "+str(id))
		check(l.light_color.is_equal_approx(color),"Wrong tint "+str(id))
	check(n==1,"Missing / duplicate source "+str(id))

func density():
	var rig:=Lamps.new()
	root.add_child(rig)
	rig.models=Models.new()
	var rows:=[]
	var change:={}
	for i in 35:
		rows.append([i*3.,1.,1.,0,0.,1.,"test",i*3.,4.,1.,float(i)])
		if i%3!=0:change[i]=[EXPECT.keys()[i%4],0.]
	rig.setup({"new":rows,"old":[]},change)
	for q in ["high","medium","low","best"]:
		root.get_node("Quality").use_preset(q,false)
		var peak:=0
		for j in range(-20,400):
			rig.update(Vector3(.45*j,2.,1.),18.8)
			var n:=count(rig)
			peak=maxi(peak,n)
			for slot in rig.nearby:
				var light:Light3D=rig.pool[rig.nearby.keys().find(slot)]
				if not light.visible:continue
				var owner:int=rig.owner_index[slot]
				var target:Vector3=rig.emitters[slot]
				var power:=Lamps.POWER
				var reach:=6.9
				var hue:=Lamps.WARM
				if change.has(owner):
					var e=EXPECT[change[owner][0]][int(owner!=slot)]
					power=e[3]
					reach=e[4]
					hue=Color(e[2])
				else:target.y-=.37
				verify_source(rig,target,hue,power*rig.nearby[slot],reach,owner)
		check(peak==rig.budget,"Unused slots")
		print(q," 420 mixed positions peak=",peak)
	rig.free()

func transitions():
	for style in EXPECT:
		var rig:=Lamps.new()
		root.add_child(rig)
		rig.models=Models.new()
		rig.setup({"new":[[0.,0.,0.,0,0.,1.,"test",0.,20.,0.,1.]],"old":[]},{1:[style,PI/2.]})
		check(rig.dots.multimesh.instance_count==1,"Duplicate far dot")
		check(rig.emitters.size()==EXPECT[style].size(),"Unexpected emitter count")
		for i in rig.emitters.size():
			var e:Array=EXPECT[style][i]
			var expected:=Vector3(0.,e[0],e[1])
			check(rig.emitters[i].distance_to(expected)<.001,"Emitter position")
			var patch:Array=rig.ground_patches[i]
			var frame:Transform3D=patch[0]
			var rgba:Color=patch[1]
			var height:float=e[0]
			var radius:float=frame.basis.x.length()*5.4
			check(absf(Vector2(height,radius).length()-e[4])<.001,"Floor footprint radius")
			check(absf(frame.origin.z-e[1])<.001 and absf(rgba.a*20.-height)<.001,"Projection origin")
			var energy:float=e[3]*pow(3./height,1.15)/Lamps.POWER
			check(absf(energy-rgba.r)<.001,"Projection attenuation")
			print(style," source=",i," height=",height," xz radius=",snappedf(radius,.001)," weight=",snappedf(energy,.001))
		for d in [1.,37.,41.,45.,90.,142.,146.,150.,160.]:
			var cam:Vector3=rig.points[0]+Vector3.RIGHT*d
			rig.update(cam,18.8)
			var ground:=0.
			for i in rig.emitters.size():
				var dist:float=rig.emitters[i].distance_to(cam)
				var real:=smoothstep(0.,8.,45.-dist)
				var weight:float=rig.nearby.get(i,0.)
				check(absf(real-weight)<.0001,"Live fade")
				ground+=(1.-real)*(1.-smoothstep(142.,150.,dist))
			check(absf(ground-rig.ground_strength)<.0001,"Ground fade")
			print(style," d=",d," live=",count(rig)," patches=",rig.visible_ground," ground_sum=",snappedf(ground,.001))
		rig.free()

func run():
	var indexed:Dictionary=JSON.parse_string(FileAccess.get_file_as_string(DATA))
	var data:Dictionary=JSON.parse_string(FileAccess.get_file_as_string(Lamps.DATA))
	for path in [Lamps.DATA,DATA,Models.DATA]:print(path," ",FileAccess.get_sha256(path))
	var rows:Array=(data["new"]+data["old"]).filter(func(row):return not row[10] in data.skip)
	var rig:=Lamps.new()
	root.add_child(rig)
	rig.install()
	var fixtures:=0
	var styles:={}
	var lows:=[]
	var nodes:=0
	var near:=0
	var mode:="baseline" if OS.get_cmdline_user_args().has("--lamp-baseline") else ("preview" if OS.get_cmdline_user_args().has("--lamp-star-preview") else "public")
	for i in rows.size():
		var r:Array=rows[i]
		var id:=int(r[10])
		var entry:Array=indexed.get(str(id),[])
		var enabled:bool=not entry.is_empty() and mode!="baseline" and (mode=="preview" or entry[0].begins_with("小叶镇_大街_"))
		check(enabled==rig.styles.has(id),"Style mismatch "+str(id))
		var legacy:=Vector3(r[7],r[8],r[9])
		if not enabled:
			check(rig.points[i]==legacy and not rig.photometry.has(i),"Unlisted light changed "+str(id))
			continue
		fixtures+=1
		styles[entry[0]]=styles.get(entry[0],0)+1
		if entry[0]=="小叶镇_大街_低":lows.append(id)
		var axis:=Vector3(cos(entry[1]),0.,sin(entry[1]))
		var cam:Vector3=rig.feet[i]+Vector3.UP*1.7+axis*2.
		rig.update(cam,14.)
		check(count(rig)==0 and not rig.dots.visible and rig.visible_ground==0,"Daylight leak")
		rig.update(cam,18.8)
		near=maxi(near,count(rig))
		var specs:Array=EXPECT[entry[0]]
		for k in specs.size():
			var ref:Array=specs[k]
			var p:Vector3=rig.feet[i]+Vector3.UP*ref[0]+axis*ref[1]
			if k==0:check(rig.points[i].distance_to(p)<.008,"Far dot mismatch")
			verify_source(rig,p,Color(ref[2]),ref[3]*rig.strengths[i],ref[4],id)
			nodes+=1
		for l in rig.pool:
			if l.visible:check(l.position.distance_to(legacy-Vector3.UP*.37)>.01,"Legacy active "+str(id))
	check(rig.dots.multimesh.instance_count==rows.size(),"Far buffer mismatch")
	check(fixtures==rig.styles.size() and nodes==rig.photometry.size(),"Unmatched fixture")
	print(styles," low station IDs=",lows)
	print(mode," fixtures=",fixtures," sources=",nodes," distant dots=",rig.points.size()," sampled peak=",near)
	rig.free()
	if mode=="preview":
		transitions()
		density()
	print("errors=",errors)
	quit(int(errors!=0))
