extends SceneTree
const SteamLoader=preload("res://scripts/rendering/asset_steam.gd")
const Original=preload("res://scripts/rendering/illustrated_furniture.gd")
class Trace extends Node2D:
	var steps=[]
	var refs
	func col(c):return Color(c)
	func art_draw_mesh(mesh,_tex,placement,tint):
		steps.append([refs.find(mesh),placement,tint])
func _initialize():run.call_deferred()
func run():
	var path="res://steam.bin"
	var arrays=[]
	var origin=Original.new()
	origin._prepare_stove_steam_meshes()
	for i in 2:
		var mesh=load("res://steam-%d.res"%i)
		var data=mesh.surface_get_arrays(0)
		assert(data==origin._stove_steam_meshes[i].surface_get_arrays(0))
		print(i," ",typeof(data[Mesh.ARRAY_VERTEX])," ",data[Mesh.ARRAY_VERTEX].size())
		arrays.append(data)
	var f=FileAccess.open(path,FileAccess.WRITE)
	f.store_var(arrays,false)
	f.close()
	var digest=FileAccess.get_sha256(path)
	var test=Original.new()
	assert(not SteamLoader.install(test,false,path,digest))
	assert(not SteamLoader.install(test,true,path,"0".repeat(64)))
	assert(test._stove_steam_meshes.is_empty())
	assert(SteamLoader.install(test,true,path,digest))
	for i in 2:assert(test._stove_steam_meshes[i].surface_get_arrays(0)==arrays[i])
	var count=0
	for painter in [test,origin]:
		painter.a=Trace.new()
		painter.a.refs=painter._stove_steam_meshes
	for tick in range(-1,110):
		for painter in [test,origin]:
			painter.a.steps=[]
			painter._draw_stove_steam(Vector2(1,-30),5+tick/60.0,.83,.62,tick/60.0)
		assert(test.a.steps==origin.a.steps)
		assert(test.a.steps.size()==(12 if tick>=0 and tick<105 else 6))
		count+=test.a.steps.size()
	print("STEAM_OK ",count," ",digest)
	test.a.free()
	origin.a.free()
	quit()
