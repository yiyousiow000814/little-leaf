extends RefCounted
# 收起 11202 旧的房子和门前，放上新的
var made=[];var old=[];var mm=[]
var O=Vector2(10082.93,8557.39);var R=Vector2(-.1522,-.9883);var I=Vector2(-.9883,.1522)
func uv(p:Vector3)->Vector2:
	var d=Vector2(p.x,p.z)-O;return Vector2(d.dot(R),d.dot(I))
func hit(p:Vector3)->bool:
	var q=uv(p)
	return (q.x>-11.1 and q.x<8.02 and q.y>-3.4 and q.y<13.7) or (q.x>-31. and q.x<25. and q.y>-18.0 and q.y<-3.19)
func walk(n,f):
	f.call(n)
	for c in n.get_children():walk(c,f)
func run(w,root):
	root.size=Vector2i(1600,1000);var box=AABB(Vector3(10035,20,8510),Vector3(95,80,105));var cnt={}
	var todo=[];walk(w,func(n):if n is MeshInstance3D or n is MultiMeshInstance3D:todo.append(n))
	for n in todo:
		if n is MultiMeshInstance3D:
			var m=n.multimesh
			if m==null or m.transform_format!=MultiMesh.TRANSFORM_3D or m.instance_count>60000:continue
			if not (n.global_transform*n.get_aabb()).intersects(box):continue
			var dup=null
			for i in m.instance_count:
				var t=m.get_instance_transform(i)
				if hit((n.global_transform*t).origin):
					if dup==null:dup=m.duplicate();mm.append([n,m])
					dup.set_instance_transform(i,Transform3D(Basis.from_scale(Vector3.ONE*.0001),t.origin-Vector3(0,40,0)))
			if dup:n.multimesh=dup;cnt[n.name]=1
			continue
		if n.mesh==null or not (n.global_transform*n.get_aabb()).intersects(box):continue
		var am=ArrayMesh.new();var did=0;var t2=n.global_transform;var mats=[]
		for s in n.mesh.get_surface_count():
			var A=n.mesh.surface_get_arrays(s);var V=A[0];var ix=A[12]
			if V==null:continue
			if ix==null or ix.size()==0:ix=PackedInt32Array(range(V.size()))
			var K=PackedInt32Array();var todo2=[]
			for i in range(0,ix.size()-2,3):todo2.append([ix[i],ix[i+1],ix[i+2],0])
			A[12]=null
			var by=false
			for q in A:
				if q is PackedByteArray:by=true
			while todo2.size():
				var t3=todo2.pop_back();var p0=t2*A[0][t3[0]];var p1=t2*A[0][t3[1]];var p2=t2*A[0][t3[2]];var c=(p0+p1+p2)/3.
				if c.x<10035 or c.x>10130 or c.z<8510 or c.z>8615 or c.y>90:K.append_array([t3[0],t3[1],t3[2]]);continue
				var e=maxf(p0.distance_to(p1),maxf(p1.distance_to(p2),p0.distance_to(p2)))
				if e>.9 and not by and t3[3]<6:
					var bb=AABB(p0,Vector3.ZERO).expand(p1).expand(p2);var q=uv(c)
					if q.x+e>-31. and q.x-e<25. and q.y+e>-18. and q.y-e<13.7:
						var k0=mid(A,t3[0],t3[1]);var k1=mid(A,t3[1],t3[2]);var k2=mid(A,t3[2],t3[0]);var d=t3[3]+1
						todo2.append([t3[0],k0,k2,d]);todo2.append([k0,t3[1],k1,d]);todo2.append([k2,k1,t3[2],d]);todo2.append([k0,k1,k2,d]);continue
				if hit(c):did+=1
				else:K.append_array([t3[0],t3[1],t3[2]])
			if K.size()==0:continue
			A[12]=K;am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,A);mats.append(n.get_active_material(s))
		if did>0:
			cnt[n.name]=did;old.append([n,n.mesh]);
			for k in mats.size():am.surface_set_material(k,mats[k])
			n.mesh=am
	print("CUT ",cnt.size())
	var H=load("res://maiqiu_houses/house_11202/house_11202.tscn").instantiate();w.add_child(H);H.global_position=Vector3(10082.93,51.85,8557.39);H.rotation.y=deg_to_rad(98.755);made.append(H)
	var z=load('res://zhima/zhima.tscn').instantiate();H.add_child(z);z.position=Vector3(.30,0,.78);z.rotation.y=-.35;z.set_exposure(.725);z.face()
	print("HGT ",w.height_at(10089.5,8557.)," ",w.height_at(10086.,8557.)," ",w.height_at(10084.,8565.)," ",w.height_at(10094.,8556.))
func mid(A,a,b)->int:
	var n=A[0].size()
	for k in A.size():
		if A[k]==null or k==12:continue
		var w=A[k].size()/n
		if w==1 and not(A[k] is PackedFloat32Array) and not(A[k] is PackedByteArray) and not(A[k] is PackedInt32Array):A[k].append((A[k][a]+A[k][b])*.5)
		else:
			for j in w:A[k].append(A[k][a*w+j])
	return n
func undo():
	for o in old:if is_instance_valid(o[0]):o[0].mesh=o[1]
	for o in mm:if is_instance_valid(o[0]):o[0].multimesh=o[1]
	for m in made:m.queue_free()
