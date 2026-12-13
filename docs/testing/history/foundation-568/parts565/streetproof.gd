extends SceneTree
const Art=preload("res://scripts/world/exterior_environment.gd")
const Shelter=preload("res://scripts/rendering/bus_stop_shelter_art.gd")
class Strip extends RefCounted:
	var ui_scale=1.0
	var zoom=1.0
	var tile=Vector2(39,19.5)
	var ops=[]
	var painter
	func iso(x,z,h=0.0):
		return Vector2(39*(x-z),19.5*(x+z)-h)
	func get_viewport_rect():
		return Rect2(-30000,-30000,60000,60000)
	func col(c):return Color(c)
	func point(p):return [p.x,p.y]
	func poly(points,c):
		if painter:painter.poly(points,c);return
		var pts=[]
		for p in points:pts.append(point(p))
		ops.append(["poly",col(c).to_html(),pts])
	func line(a,b,c,width=1.0):
		if painter:painter.line(a,b,c,width);return
		ops.append(["line",col(c).to_html(),point(a),point(b),width])
	func art_draw_texture_rect_region(tex,rect,src,tint,transpose,clip_uv):
		ops.append(["texture",tex.resource_path,point(rect.position),point(rect.size),point(src.position),point(src.size),tint.to_html(),transpose,clip_uv])
	func take():
		var result=ops
		ops=[]
		return result


class Canvas extends "res://scripts/rendering/illustrated_cafe.gd":
	var doc={}
	var layer=""
	var reference=true
	func _ready():
		set_process(false)
		origin=Vector2.ZERO
		use_screen_culling=false
		use_retained_geometry=false
		use_native_object_nodes=false
	func v(p):return Vector2(p[0],p[1])
	func _draw():
		if layer.is_empty():return
		art_transform(Vector2.ZERO)
		if reference:
			var strip=Strip.new()
			strip.painter=self
			match layer:
				"ordinary","parking":Art.draw_ground(strip,layer=="parking")
				"kerb":Art.draw_kerb(strip)
				"crossing":Art.draw_crossing(strip,true)
				"front","back":Shelter.draw(self,layer=="front")
			return
		for row in doc[layer]:
			match row[0]:
				"line":line(v(row[2]),v(row[3]),row[1],row[4])
				"poly":
					var points=[]
					for p in row[2]:points.append(v(p))
					poly(points,row[1])
				"texture":art_draw_texture_rect_region(load(row[1]),Rect2(v(row[2]),v(row[3])),Rect2(v(row[4]),v(row[5])),Color(row[6]),row[7],row[8])
func _initialize():
	run.call_deferred()
func run():
	var path=OS.get_environment("LEAF_PARTS_DIR")
	var viewport=SubViewport.new()
	viewport.transparent_bg=true
	viewport.size=Vector2i(1800,1280)
	viewport.render_target_update_mode=SubViewport.UPDATE_DISABLED
	root.add_child(viewport)
	var actor=Canvas.new()
	viewport.add_child(actor)
	actor.doc=JSON.parse_string(FileAccess.get_file_as_string(path.path_join("ground.json")))
	var samples=0
	for layer in ["ordinary","parking","kerb","crossing","front","back"]:
		actor.layer=layer
		for factor in [1.0,1.75]:
			actor.scale=Vector2.ONE*factor
			actor.position=Vector2(900,640)-factor*(Vector2(245,-70) if layer in ["crossing","parking"] else Vector2(-800,-150))
			var src
			for mode in [true,false]:
				actor.reference=mode
				actor.queue_redraw()
				viewport.render_target_update_mode=SubViewport.UPDATE_ONCE
				await RenderingServer.frame_post_draw
				var img=viewport.get_texture().get_image()
				if mode:src=img
				else:
					if img.get_used_rect().has_area() and img.get_data()==src.get_data():
						print("MATCH ",layer," ",factor)
						samples+=1
						if factor==1.0:img.save_png(path.path_join(layer+".png"))
					else:printerr("MISMATCH ",layer," ",factor)
	quit(0 if samples==12 else 1)
