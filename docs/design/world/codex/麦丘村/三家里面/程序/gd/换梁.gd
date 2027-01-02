extends SceneTree
# 屋里的梁跟天花板同色：换成天花板的材质，再把颜色压到跟天花板一样亮，靠天花板那一边暗一点（梁的影子）。
# 形状、位置、远处的简单版都不动。用法：godot --headless --path 项目 -s beams.gd -- 梁的文件夹 天花板的材质
# 已经换过的不会再换第二次
const DIM := .965      # 整根
const TOP := .86       # 贴着天花板的那条边
func _init() -> void:
	var a := OS.get_cmdline_user_args(); var n := 0; var to: Material = load(a[1])
	for f in DirAccess.get_files_at(a[0]):
		if not f.ends_with(".res") or not (f.begins_with("梁_") or f.begins_with("大梁")): continue
		var m: ArrayMesh = load(a[0] + "/" + f); var o := ArrayMesh.new(); var hit := false; o.resource_name = m.resource_name
		for i in m.get_surface_count():
			var s := m.surface_get_arrays(i); var mt := m.surface_get_material(i); var low := -m.get_aabb().size.y
			var lod := {}
			for l in RenderingServer.mesh_get_surface(m.get_rid(), i).get("lods", []):
				var b: PackedByteArray = l["index_data"]; var ix := PackedInt32Array()
				if s[Mesh.ARRAY_VERTEX].size() < 65536: for k in b.size() / 2: ix.append(b.decode_u16(k * 2))
				else: ix = b.to_int32_array()
				lod[l["edge_length"]] = ix
			if mt.resource_path.get_file() == "darkoak.tres":
				hit = true; mt = to
				for k in s[Mesh.ARRAY_COLOR].size():
					var q: Color = s[Mesh.ARRAY_COLOR][k]; var g := DIM * lerpf(TOP, 1.0, clampf(s[Mesh.ARRAY_VERTEX][k].y / (low * .8), 0, 1))
					s[Mesh.ARRAY_COLOR][k] = Color(q.r * g, q.g * g, q.b * g, q.a)
			o.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, s, [], lod, m.surface_get_format(i) & Mesh.ARRAY_FLAG_COMPRESS_ATTRIBUTES); o.surface_set_material(i, mt); o.surface_set_name(i, m.surface_get_name(i))
		if hit: n += 1; ResourceSaver.save(o, a[0] + "/" + f, ResourceSaver.FLAG_COMPRESS)
	print("换了 ", n); quit()
