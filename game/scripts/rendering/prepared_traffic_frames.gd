extends "res://scripts/rendering/asset_frames.gd"
func install_traffic(pack:Dictionary,pages:Array[DecodedPage])->bool:
	if pages.is_empty() or OS.get_thread_caller_id()!=OS.get_main_thread_id():return false
	return _install(pack,true,pages)
