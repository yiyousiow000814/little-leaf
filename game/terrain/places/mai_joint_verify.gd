extends SceneTree
const Snapshot=preload("res://terrain/places/mai_joint_snapshot.gd")
const PIN="faf103d31b0384781c247c55fedb91de0dfd1dcfd824f515c98d84acd06ec477"
const COUNTS={11943514:[341901,0],21237359:[165573,0],4657422:[22500,0],5008170:[8956,579],5577270:[2000,0],5676131:[2010,0],5714268:[758,0],5735881:[13993,986],6514775:[21720,1824],7010570:[6264,0],7228955:[2145,0]}
var checked:=0
var failures:=0
func check(ok:bool,label:String):
	checked+=1
	if not ok:failures+=1;print("FAIL ",label)
func _initialize():
	var s=Snapshot.new()
	check(not s.prepare(""),"missing compiled pin")
	check(not s.valid,"missing pin no install")
	check(not s.prepare("0".repeat(64)),"wrong manifest pin")
	check(not s.valid,"wrong pin no install")
	if OS.get_cmdline_user_args().has("reject"):
		check(not s.prepare(PIN),"missing/corrupt bank closed")
		check(not s.valid and s.pages.is_empty(),"reject no pages")
		print("MAI JOINT SNAPSHOT GUARD ",checked," checks ",failures," fail")
		quit(failures);return
	check(s.prepare(PIN),"exact manifest, bank and dependency preflight")
	check(s.valid and s.pages.size()==11,"complete pages")
	for off in Snapshot.SOURCES:
		check(s.covers(Snapshot.SOURCES[off],off),"source ownership")
		check(not s.covers("wrong/source.bin",off),"wrong source")
		var p:Dictionary=s.read(Snapshot.SOURCES[off],off)
		check(not p.is_empty(),"decode "+str(off))
		if p.is_empty():continue
		check(p.geometry.size()==3,"all XYZ,N,RGBA streams")
		check(p.geometry[0].size()==COUNTS[off][0]*36,"geometry expected face count")
		check(p.geometry[1].size()==COUNTS[off][0]*36,"normal expected face count")
		check(p.geometry[2].size()==COUNTS[off][0]*48,"color expected face count")
		if COUNTS[off][1]>0:
			check(p.lane.size()==5,"lane all five buffers")
			if p.lane.size()==5:
				for ch in 5:check(p.lane[ch].size()==COUNTS[off][1]*[36,36,48,24,24][ch],"lane stride")
		else:check(p.lane.is_empty(),"no extra lanes")
		check(s.read("wrong/source.bin",off).is_empty(),"wrong owner read blocked")
	check(s.read("wheat/village.bin",-1).is_empty(),"unknown raw offset blocked")
	check(not s.prepare("bad"),"revoked pin")
	check(s.read("wheat/village.bin",11943514).is_empty(),"invalid preflight no geometry")
	print("MAI JOINT SNAPSHOT GUARD ",checked," checks ",failures," fail")
	quit(failures)
