extends RefCounted
# 用交出去的那一包（res://leaf_clock）在游戏里试
var box:Node3D
func run(w,root):
	if not root.has_meta("street"):
		var g:=GDScript.new();g.source_code=FileAccess.get_file_as_string("/tmp/g/v/edit5.gd");g.reload();var s=g.new();await s.run(w,root);root.set_meta("street",s)
	var cfg=JSON.parse_string(FileAccess.get_file_as_string("/tmp/k/cfg.json"));box=load("res://leaf_clock/clock_square.tscn").instantiate();w.add_child(box);box.position=Vector3(9056.,cfg.y,7131.);box.rotation.y=-.05
	box.set_time(cfg.hour);box.open_door(1. if cfg.get("door",0.)>0. else 0.);var night:bool=cfg.hour>18.9
	var D="/tmp/p740/docs/design/world/codex/共用/路灯/款式";OS.set_environment("LAMP4",D);var L=w.get_meta("lamp4") if w.has_meta("lamp4") else null
	if L==null:L=GDScript.new();L.source_code=FileAccess.get_file_as_string(D+"/lamp4.gd");L.reload();L.DIR=D;w.set_meta("lamp4",L)
	for m in box.get_node("Lamps").get_children():
		var o=L.make(m.get_meta("lamp"),false);m.add_child(o);tune(o,night)
	var P=JSON.parse_string(FileAccess.get_file_as_string("/tmp/k/out/place.json"))
	var d=GLTFDocument.new();var st=GLTFState.new();d.append_from_file("/tmp/ll3/game/zhima/zhima.glb",st);var k=d.generate_scene(st);box.add_child(k);k.position=Vector3(P.zm[0],P.zm[1],P.zm[2]);k.rotation.y=P.zm[3]
	var tr=w.get_tree()
	if not w.has_meta("noold"):
		w.set_meta("noold",1);tr.node_added.connect(func(q):if (str(q.name).begins_with("Interior_") and str(q.name).ends_with("411")) or str(q.name)=="Entry_411":q.set_deferred("visible",false))
	for q in tr.get_nodes_in_group("world_interiors"):
		if (str(q.name).begins_with("Interior_") and str(q.name).ends_with("411")):q.visible=false
	print("EDITED package")
func tune(o,night):
	for c in o.find_children("*","MeshInstance3D",true,false):
		c.layers=1
		for s in (c.mesh.get_surface_count() if c.material_override==null else 1):
			var m=c.material_override if c.material_override else c.mesh.surface_get_material(s)
			if m is ShaderMaterial:m.set_shader_parameter("lit",1. if night else 0.)
		if c.material_override and not night:c.visible=false
func undo():
	if box:box.get_parent().remove_child(box);box.queue_free()
