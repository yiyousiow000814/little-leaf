extends SceneTree
func _initialize():
	var s=load("res://shell/market_audio.gd").new()
	for effect in ["curtain","lift"]:
		var t=s.sound(Vector3.ZERO,effect=="curtain")
		var f=FileAccess.open(OS.get_environment("DUO")+"/"+effect+".pcm",FileAccess.WRITE)
		f.store_buffer(t.stream.data)
		f.close()
	s.free()
	quit()
