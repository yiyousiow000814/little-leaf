extends RefCounted
func run(w,root):
	var C=JSON.parse_string(FileAccess.get_file_as_string("/tmp/g/v/hp.json"));var out=[]
	var pl=w.get_node("places")
	for g in C:
		var p=Vector3(g.c[0],0,g.c[1]);p.y=w.height_at(p.x,p.z)+20.
		w.cam.transform=Transform3D(Basis.IDENTITY,p);w.update_lod(true)
		for i in 400:
			w.update_lod();await root.get_tree().process_frame
			if i%10==5:pl.focus(p)
			if i>20 and pl.active.size()>=pl.wanted.size():break
		var r=[]
		for q in g.p:r.append(snappedf(w.height_at(q[2],q[3]),.001))
		out.append(r);print("H ",g.c)
	FileAccess.open("/tmp/g/v/hall.json",FileAccess.WRITE).store_string(JSON.stringify(out));print("HALL")
func undo():pass
