extends SceneTree
const Art=preload("res://scripts/world/exterior_environment.gd")
const Shelter=preload("res://scripts/rendering/bus_stop_shelter_art.gd")
class Strip extends RefCounted:
	var ui_scale=1.0
	var zoom=1.0
	var tile=Vector2(39,19.5)
	var ops=[]
	func iso(x,z,h=0.0):
		return Vector2(39*(x-z),19.5*(x+z)-h)
	func get_viewport_rect():
		return Rect2(-30000,-30000,60000,60000)
	func col(c):return Color(c)
	func point(p):return [p.x,p.y]
	func poly(points,c):
		var pts=[]
		for p in points:pts.append(point(p))
		ops.append(["poly",col(c).to_html(),pts])
	func line(a,b,c,width=1.0):ops.append(["line",col(c).to_html(),point(a),point(b),width])
	func art_draw_texture_rect_region(tex,rect,src,tint,transpose,clip_uv):
		ops.append(["texture",tex.resource_path,point(rect.position),point(rect.size),point(src.position),point(src.size),tint.to_html(),transpose,clip_uv])
	func take():
		var result=ops
		ops=[]
		return result

func _initialize():
	var folder=OS.get_environment("LEAF_PARTS_DIR")
	if not folder.is_absolute_path() or DirAccess.dir_exists_absolute(folder) or DirAccess.make_dir_recursive_absolute(folder)!=OK:
		quit(1)
		return
	var a=Strip.new()
	var data={"revision":OS.get_environment("GEOMETRY_QA_SOURCE_REVISION"),"tile":[39,19.5]}
	for owned in [false,true]:
		Art.draw_ground(a,owned)
		data["parking" if owned else "ordinary"]=a.take()
	Art.draw_crossing(a,true)
	data.crossing=a.take()
	Art.draw_kerb(a)
	data.kerb=a.take()
	for front in [false,true]:
		if not Shelter.draw(a,front):
			quit(1)
			return
		data["front" if front else "back"]=a.take()
	data.shelter={"pivot":a.point(Shelter.PIVOT),"anchor":a.point(Shelter.ANCHOR),
		"material":Shelter.BACK_MATERIAL.resource_path,"sampling":Shelter.SAMPLING_ID,
		"back_sha256":Shelter.BACK_ID,"front_sha256":Shelter.FRONT_ID}
	var f=FileAccess.open(folder.path_join("ground.json"),FileAccess.WRITE)
	f.store_string(JSON.stringify(data,"",true,true))
	f.close()
	print("STREET_OPS ",data.ordinary.size()," ",data.parking.size())
	quit()
