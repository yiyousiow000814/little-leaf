extends SceneTree
## godot --headless --path game --script ../tools/country/mai_roofs_check.gd
const Panels=preload("res://terrain/hand/snowgate.gd")
const Places=preload("res://terrain/places/main.gd")

func _initialize():
	var selected:={}
	for id in preload("res://terrain/places/village_survey.gd").survey("wheat").ids:selected[id]=true
	var survey:=preload("res://terrain/places/village_survey.gd").new()
	survey.load_windows("wheat","wheat/homes.bin")
	var panels:=Panels.new()
	var materials:=[]
	panels.reserve(materials,null,"res://wheat/homes",selected,true)
	var file:=FileAccess.open("res://wheat/homes.bin",FileAccess.READ)
	var seen:={}
	var total:=0
	var patched:=0
	for key in panels.clay:
		var owner:String=panels.owners[key]
		assert(selected.has(owner) and not seen.has(owner),owner)
		seen[owner]=true
		file.seek(key)
		var data:=[Places.block(file),Places.block(file),Places.block(file)]
		# Use the same replacement packets as the connected game, including
		# the three houses moved to their new plots.
		assert(not survey.apply_windows("wheat/homes.bin",key,data,[]))
		var groups:={}
		assert(panels.take(key,data,[],groups))
		var slot:int=panels.slots[key]
		assert(materials[slot].get_shader_parameter("wheat_clay"))
		var heights:PackedVector2Array=groups[slot][4]
		var uv:PackedVector2Array=groups[slot][3]
		var n:PackedVector3Array=data[1].to_vector3_array()
		var count:int=Panels.REPAIRS.get(owner,0)
		var found:=false
		for i in range(0,uv.size(),3):
			if heights[i].y==0.:continue
			assert(count>0 and heights[i].y==count and n[i].y>.5,owner)
			var u:=Vector3.UP.cross(n[i]).normalized()
			var v:=n[i].cross(u)
			var corners:=[]
			for j in range(i,i+3):
				assert(heights[j].y==count,owner)
				var d:=Vector3(uv[j].x,heights[j].x,uv[j].y)
				corners.append(Vector2(d.dot(u),d.dot(v)))
			# A full 3x3 staggered repair patch must fit on one slope.
			var inside:=true
			for x in [-.30,.40]:
				for y in [-.28,.56]:
					if not Geometry2D.point_is_inside_triangle(Vector2(x,y),corners[0],corners[1],corners[2]):inside=false
			if inside:found=true
		assert(found==(count>0),owner)
		if found:patched+=1
		total+=count
	assert(seen.size()==63 and patched==34 and total==203)
	print("Wheat Hill roofs ",seen.size(),", repaired ",patched,", tiles ",total)
	quit()
