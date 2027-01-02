extends SceneTree
# 外面 + 里面 合成一个场景
func _initialize() -> void:
	var r := Node3D.new(); r.name = "Teahouse2012"; r.set_script(load("res://rooms/qiaotou_2012/teahouse.gd"))
	for q in [["House2012", "res://qiaotou_houses/house_2012/house_2012.tscn"], ["Inside", "res://rooms/qiaotou_2012/inside_2012.tscn"]]:
		var n: Node3D = load(q[1]).instantiate(); n.name = q[0]; r.add_child(n); n.owner = r
	var p := PackedScene.new(); p.pack(r); print("存 ", ResourceSaver.save(p, "res://rooms/qiaotou_2012/teahouse_2012.tscn")); quit()
