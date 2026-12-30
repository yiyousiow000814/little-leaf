extends SceneTree
## Run from game/ with --headless --script <absolute path to this script>.
## Surveyed street trees only. Keep the source assets and their UVs intact.
const DIR := "res://town/station/meshes/"
var a: Array
var p := PackedVector3Array()
var n := PackedVector3Array()
var uv := PackedVector2Array()
var color := PackedColorArray()
var triangles := PackedInt32Array()

func corner(i:int, point:Vector3):
	p.append(point)
	n.append(a[Mesh.ARRAY_NORMAL][i])
	uv.append(a[Mesh.ARRAY_TEX_UV][i])
	color.append(a[Mesh.ARRAY_COLOR][i])

func sprays():
	# Every twig supports twelve curved sprays. The UV seam divides each
	# spray into two quads. Retain five differently directed planes on
	# every twig, each with its complete atlas cell. Prefer the periphery.
	var pos:PackedVector3Array=a[Mesh.ARRAY_VERTEX]
	assert(pos.size()==335*12*8)
	for start in range(0,pos.size(),96):
		var centers:=[]
		var normals:=[]
		var middle:=Vector3.ZERO
		for i in range(start,start+96,8):
			assert(pos[i+1]==pos[i+4] and pos[i+2]==pos[i+7])
			var c:Vector3=(pos[i]+pos[i+3]+pos[i+5]+pos[i+6])*.25
			middle+=c/12.
			centers.append(c)
			normals.append((pos[i+3]-pos[i]).cross(pos[i+5]-pos[i]).normalized())
		var chosen:=[]
		for k in 5:
			var best:=-1
			var score:=-1.
			for j in 12:
				if j in chosen:continue
				var gap:=.32
				for m in chosen:
					var angle:float=1.-absf(normals[j].dot(normals[m]))
					gap=minf(gap,centers[j].distance_to(centers[m])+.24*angle)
				var merit:float=gap+.2*middle.distance_to(centers[j])
				if merit>score:
					best=j
					score=merit
			chosen.append(best)
			var base:=p.size()
			for off in [0,5,6,3]:
				var i:int=start+8*best+off
				# Keep thin outer sprays close to their authored silhouette.
				corner(i,centers[best]+(pos[i]-centers[best])*1.30)
			triangles.append_array(PackedInt32Array([base,base+1,base+2,base,base+2,base+3]))

func tube(start:int,sides:int,rows:Array,samples:Array):
	var pos:PackedVector3Array=a[Mesh.ARRAY_VERTEX]
	var base:=p.size()
	var width:=samples.size()
	for row in rows:
		for sample in samples:
			# First two rings are interleaved in the importer, followed
			# by complete rings including the seam duplicate.
			var k:int=row*(sides+1)+sample
			if row<=1:k=row if sample==0 else 2*sample+1-row
			corner(start+k,pos[start+k])
	for j in rows.size()-1:
		for i in width-1:
			var b:=base+width*j+i
			triangles.append_array(PackedInt32Array([b,b+width,b+width+1,b,b+width+1,b+1]))

func branches():
	# Preserve all 414 continuous stems with fewer rings along each.
	tube(0,20,[0,2,5,6,7,8,10,12,14],[0,2,4,6,8,10,12,14,16,18,20])
	var off:=315
	var count:={}
	while off<a[0].size():
		var sides:=0
		for x in [4,6,10]:
			if a[Mesh.ARRAY_TEX_UV][off+2*x+2].x<.0001:
				sides=x
				break
		assert(sides>0)
		count[sides]=count.get(sides,0)+1
		if sides==4:tube(off,4,[0,7],[0,1,2,3,4])
		elif sides==6:tube(off,6,[0,3,7],[0,2,4,6])
		else:tube(off,10,[0,2,4,6,7],[0,2,4,6,8,10])
		off+=(sides+1)*8
	assert(count[4]==335 and count[6]==67 and count[10]==11)

func _initialize():
	for model in 3:
		for kind in ["leaf","wood"]:
			var file:=DIR+"tree%d_%s"%[model,kind]
			a=load(file+".res").surface_get_arrays(0)
			if kind=="leaf":sprays()
			else:branches()
			var b:=[]
			b.resize(Mesh.ARRAY_MAX)
			b[Mesh.ARRAY_VERTEX]=p
			b[Mesh.ARRAY_NORMAL]=n
			b[Mesh.ARRAY_TEX_UV]=uv
			b[Mesh.ARRAY_COLOR]=color
			b[Mesh.ARRAY_INDEX]=triangles
			var mesh=ArrayMesh.new()
			mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,b)
			print(file," ",a[Mesh.ARRAY_INDEX].size()/3," -> ",triangles.size()/3," ",mesh.get_aabb())
			var err:=ResourceSaver.save(mesh,file+"_far.res",ResourceSaver.FLAG_COMPRESS)
			if err!=OK:quit(1);return
			p.clear()
			n.clear()
			uv.clear()
			color.clear()
			triangles.clear()
	quit()
