extends RefCounted
func run(w,root):
	var L=JSON.parse_string(FileAccess.get_file_as_string("/tmp/g/v/cl.json"));var P=[]
	for q in L:P.append(Vector2(q[0],q[1]))
	var CE={};for q in JSON.parse_string(FileAccess.get_file_as_string("/tmp/g/v/cells.json")):CE[Vector2i(int(q[0]),int(q[1]))]=true
	var pl=w.get_node("places");var out=[];var seen={};var H={}
	for k in range(0,P.size(),15):
		var e=Vector3(P[k].x,w.height_at(P[k].x,P[k].y)+14.,P[k].y)
		w.cam.transform=Transform3D(Basis.IDENTITY,e).looking_at(e+Vector3(5,-5,0),Vector3.UP);w.update_lod(true);pl.focus(e)
		for i in 400:
			w.update_lod();await root.get_tree().process_frame
			if i%10==5:pl.focus(e)
			if i>20 and pl.active.size()>=pl.wanted.size():break
		for x in range(int(e.x)-48,int(e.x)+49):
			for z in range(int(e.z)-48,int(e.z)+49):
				if not H.has(Vector2i(x,z)):
					for q in range(maxi(0,k-14),mini(P.size(),k+15),2):
						if P[q].distance_to(Vector2(x,z))<47.:H[Vector2i(x,z)]=snappedf(w.height_at(x+.0001,z+.0001),.001);break
		var B=AABB(e-Vector3(48,24,48),Vector3(96,40,96));var s=[pl]
		while not s.is_empty():
			var n=s.pop_back()
			for c in n.get_children():s.append(c)
			if not (n is MeshInstance3D and n.mesh is ArrayMesh) or seen.has(n.mesh):continue
			var T=n.global_transform
			if not (T*n.get_aabb()).intersects(B) or '/tree_' in n.get_path().get_concatenated_names():continue
			seen[n.mesh]=true;var V=[]
			for i in n.mesh.get_surface_count():
				var A=n.mesh.surface_get_arrays(i);var v=A[0];var ix=A[12];var has=ix!=null and ix.size()>0;var m=ix.size() if has else v.size()
				for j in range(0,m,3):
					var a=T*v[ix[j] if has else j]
					if absf(a.x-e.x)>120. or absf(a.z-e.z)>120.:continue
					var b=T*v[ix[j+1] if has else j+1];var c=T*v[ix[j+2] if has else j+2];var nn=(b-a).cross(c-a)
					if nn.length()<.004 or absf(nn.normalized().y)<.3:continue
					var g=(a+b+c)/3.
					if not (CE.has(Vector2i(roundi(g.x),roundi(g.z))) or CE.has(Vector2i(roundi(a.x),roundi(a.z))) or CE.has(Vector2i(roundi(b.x),roundi(b.z))) or CE.has(Vector2i(roundi(c.x),roundi(c.z)))):continue
					if absf(g.y-w.height_at(g.x,g.z))>.6 and absf(nn.normalized().y)>.9 and nn.length()<.2:continue
					if g.y-w.height_at(g.x,g.z)>4.:continue
					for q in [a,b,c]:V.append_array([snappedf(q.x,.001),snappedf(q.y,.001),snappedf(q.z,.001)])
			if V.size()>0:out.append({n=String(n.get_path()).right(60),v=V})
		print("AT ",k," ",out.size())
	var h=[];for q in H:h.append([q.x,q.y,H[q]])
	var f=FileAccess.open("/tmp/g/v/side2.json",FileAccess.WRITE);f.store_string(JSON.stringify({m=out,h=h}));f.close();print("DUMPED2 ",out.size())
func undo():pass
