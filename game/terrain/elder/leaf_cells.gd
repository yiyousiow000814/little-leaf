extends RefCounted
## One spatial index into the authored matrices, grouped by their original
## (branch, species, hi/lo). The index is built by homes/limbs/cells/bake.py.
var entries := {}

func open():
	var f := FileAccess.open("res://terrain/elder/leaf_cells.bin", FileAccess.READ)
	while f.get_position()<f.get_length():
		var offset := f.get_32()
		var count := f.get_32()
		var cells := f.get_32()
		var region := Region.new()
		region.lo=f.get_buffer(12*cells).to_vector3_array()
		region.hi=f.get_buffer(12*cells).to_vector3_array()
		region.begin=f.get_buffer(4*(cells+1)).to_int32_array()
		region.ids=f.get_buffer(4*count).to_int32_array()
		entries[offset]=region

class Region:
	var lo:PackedVector3Array
	var hi:PackedVector3Array
	var begin:PackedInt32Array
	var ids:PackedInt32Array

class Pair:
	# Slots run [medium -> | <- near]. Swap only with the boundary slot
	# to move one leaf. No rebuilding, no invisible duplicate shadow cast.
	var lookup:Region
	var data:PackedFloat32Array
	var size:int
	var boundary:int
	var id_to_slot:PackedInt32Array
	var slot_to_id:PackedInt32Array
	var medium:MultiMeshInstance3D
	var close:MultiMeshInstance3D
	var model:Mesh
	var occupied:PackedByteArray

	func _init(node:Node3D, region:Region, rows:PackedFloat32Array, full:Mesh, card:Mesh):
		lookup=region
		data=rows
		size=region.ids.size()
		assert(size*12==data.size())
		boundary=size
		model=full
		medium=_batch(node,card,false)
		medium.multimesh.buffer=data
		medium.multimesh.visible_instance_count=size
		occupied.resize(lookup.lo.size())

	func _batch(parent:Node3D, prototype:Mesh, near_leaf:bool)->MultiMeshInstance3D:
		var holder:=MultiMeshInstance3D.new()
		var mm:=MultiMesh.new()
		mm.transform_format=MultiMesh.TRANSFORM_3D
		mm.mesh=prototype
		mm.instance_count=size
		holder.multimesh=mm
		holder.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_ON if near_leaf else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		parent.add_child(holder)
		return holder

	func _matrix(id:int)->Transform3D:
		var i:=id*12
		return Transform3D(Vector3(data[i],data[i+4],data[i+8]),
				Vector3(data[i+1],data[i+5],data[i+9]),
				Vector3(data[i+2],data[i+6],data[i+10]),
				Vector3(data[i+3],data[i+7],data[i+11]))

	func _switch(id:int, near_leaf:bool):
		if not close:
			close=_batch(medium.get_parent(),model,true)
			close.multimesh.visible_instance_count=0
			slot_to_id=PackedInt32Array(range(size))
			id_to_slot=slot_to_id.duplicate()
		var slot:=id_to_slot[id]
		var edge:=boundary-1 if near_leaf else boundary
		if slot!=edge:
			var other:=slot_to_id[edge]
			if near_leaf:medium.multimesh.set_instance_transform(slot,_matrix(other))
			else:close.multimesh.set_instance_transform(size-1-slot,_matrix(other))
			id_to_slot[other]=slot
			slot_to_id[slot]=other
			id_to_slot[id]=edge
			slot_to_id[edge]=id
		if near_leaf:
			close.multimesh.set_instance_transform(size-1-edge,_matrix(id))
			boundary-=1
		else:
			medium.multimesh.set_instance_transform(edge,_matrix(id))
			boundary+=1

	func update(eye:Vector3, radius2:float):
		var previous:=boundary
		for cell in lookup.lo.size():
			if not occupied[cell] and eye.distance_squared_to(eye.clamp(lookup.lo[cell],lookup.hi[cell]))>=radius2:continue
			var has_near:=false
			for j in range(lookup.begin[cell],lookup.begin[cell+1]):
				var id:=lookup.ids[j]
				var i:=id*12
				var point:=Vector3(data[i+3],data[i+7],data[i+11])
				var wanted:=eye.distance_squared_to(point)<radius2
				var active:=close!=null and id_to_slot[id]>=boundary
				if wanted!=active:_switch(id,wanted)
				has_near=has_near or wanted
			occupied[cell]=int(has_near)
		if previous!=boundary:
			medium.multimesh.visible_instance_count=boundary
			medium.visible=boundary>0
			close.multimesh.visible_instance_count=size-boundary
			close.visible=boundary<size

func attach(piece:Dictionary,parent:Node3D,kit:Dictionary,folder:String):
	if piece.has("batches"):
		for pair in piece.batches:
			pair.medium.reparent(parent,false)
			if pair.close:pair.close.reparent(parent,false)
		return
	var batches:= []
	var stream:=FileAccess.open(folder+"leaves.bin",FileAccess.READ)
	var groups:Dictionary=piece.b["簇"]
	for key in groups:
		var src:Array=groups[key]
		var offset:=int(src[0])
		stream.seek(offset)
		var rows:=stream.get_buffer(int(src[1])).decompress(int(src[2])*48,FileAccess.COMPRESSION_DEFLATE).to_float32_array()
		var model:Mesh=kit[("hi" if key[1]=="1" else "lo")+key[0]]
		batches.append(Pair.new(parent,entries[offset],rows,model,kit["card"+key[0]]))
	piece.batches=batches

func update(piece:Dictionary, eye:Vector3, radius:float):
	var local:Vector3=eye-piece.node.position
	for pair in piece.batches:pair.update(local,radius*radius)
