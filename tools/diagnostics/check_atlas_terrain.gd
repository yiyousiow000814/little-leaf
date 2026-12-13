extends SceneTree
## Disposable imported game with the W terrain pack. Never load a save.
const Terrain = preload("res://scripts/rendering/asset_terrain.gd")
const Artist = preload("res://scripts/rendering/illustrated_cafe.gd")
const SETTING = "little_leaf/render/terrain_sha256"

class Probe extends Artist:
	var parking := false
	func _parking_owned()->bool:return parking
	func _ready():set_process(false)
	func _draw():pass

func _initialize():
	run.call_deferred()

func run():
	var artist := Probe.new()
	root.add_child(artist)
	artist.ground_art.prepare(CafeModel.new())
	var original = artist.background_cache
	Terrain.install(artist)
	assert(artist.background_cache == original)
	ProjectSettings.set_setting(SETTING,"0".repeat(64))
	Terrain.install(artist)
	assert(artist.background_cache == original)
	var path := "res://terrain.bin"
	var file := FileAccess.open(path,FileAccess.READ)
	assert(file != null)
	var pack: Array = file.get_var(false)
	file.close()
	var digest := FileAccess.get_sha256(path)
	ProjectSettings.set_setting(SETTING,digest)
	artist.parking = not pack[1]
	Terrain.install(artist)
	assert(artist.background_cache == original)
	artist.parking = pack[1]
	var damaged = pack.duplicate(true)
	damaged[2][1].append(damaged[2][1][0])
	assert(not Terrain.new()._prepare(artist,damaged,Vector2(39,19.5)))
	assert(artist.get_child_count() == 0)
	for cycle in 3:
		Terrain.install(artist)
		var current = artist.background_cache
		assert(current != original and current.original == original)
		var n: int = current.chunks.get_child_count()
		assert(n == pack[2][1].size() and current.pages.size() == pack[2][0].size())
		var owned := []
		for sprite in current.chunks.get_children():
			assert(sprite is Sprite2D and sprite.texture in current.pages)
			assert(sprite.region_enabled and not sprite.region_filter_clip_enabled)
			owned.append(sprite.get_instance_id())
		var page: WeakRef = weakref(current.pages[0])
		artist.origin = root.get_visible_rect().size*.5 - current.extent.get_center()
		var scale := maxf(1.0,maxf(root.size.x/current.extent.size.x,root.size.y/current.extent.size.y)*1.1)
		artist.tile = current.axes * scale
		artist.origin = root.get_visible_rect().size*.5 - current.extent.get_center()*scale
		for step in 1200:
			if step % 100 == 0:artist.origin.x += 1
			assert(current.update(artist))
		assert(current.transforms == 12 and current.presented == 1200 and current.rejected == 0)
		await process_frame
		assert(current.chunks.is_visible_in_tree() and current.chunks.get_child_count()==n)
		for j in n:assert(current.chunks.get_child(j).get_instance_id()==owned[j])
		artist.parking = not artist.parking
		current.update(artist)
		assert(current.rejected == 1 and not current.chunks.visible)
		artist.parking = pack[1]
		assert(current.update(artist))
		artist.background_cache = original
		current.release()
		current.release()
		await process_frame
		await process_frame
		assert(artist.get_child_count() == 0 and not current.canvas.is_valid() and current.pages.is_empty())
		assert(page.get_ref()==null)
	ProjectSettings.set_setting(SETTING,null)
	artist.free()
	print("TERRAIN PASS ",digest," pages ",pack[2][0].size()," chunks ",pack[2][1].size())
	quit()
