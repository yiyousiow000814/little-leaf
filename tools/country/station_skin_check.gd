extends SceneTree
## Feed the production skin the live pre-cut batches recorded by station_scan.
func _initialize():
	var out:=OS.get_environment("CAFE_OUT")
	var skin=preload("res://terrain/places/station_skin.gd").new()
	var finishes=preload("res://terrain/places/station_finish.gd").new()
	var files:=0
	for offset in skin.owners:
		for kind in 4:
			var file:=out.path_join("%d-%d.raw"%[offset,kind])
			if not FileAccess.file_exists(file):continue
			var raw:=FileAccess.get_file_as_bytes(file)
			var count:=raw.size()/40
			var geometry:=[raw.slice(0,count*12),raw.slice(count*12,count*24),raw.slice(count*24)]
			var batch:=[]
			for i in 7:batch.append(PackedByteArray())
			if not skin.cut(batch,skin.SOURCE,offset,geometry,[],kind,finishes):
				push_error(file)
				quit(1)
				return
			var result:=FileAccess.open(file+".after",FileAccess.WRITE)
			for i in 3:result.store_buffer(batch[i])
			result.close()
			files+=1
	print("Station exterior finish batches ",files)
	quit(0 if files==48 else 1)
