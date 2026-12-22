extends RefCounted
const Frames=preload("res://scripts/rendering/asset_frames.gd")
const Part=preload("res://scripts/rendering/stove_part_reader.gd")
var expected:String
var pack:Dictionary={}
var pages:Array[Frames.DecodedPage]=[]
var parts:Array=[]
var _task:=-1
var _ok:=false
var _cancel:=false
var _lock:=Mutex.new()
func start(is_traffic:bool):
	_task=WorkerThreadPool.add_task(_prepare_traffic if is_traffic else _prepare_details,false,"cafe art preparation")
func stop():
	_lock.lock();_cancel=true;_lock.unlock()
func stopped()->bool:
	_lock.lock();var value=_cancel;_lock.unlock();return value
func join()->bool:
	if _task<0:return false
	var id=_task;_task=-1
	return WorkerThreadPool.wait_for_task_completion(id)==OK and _ok
func drop():
	pack={};pages.clear();parts.clear()
func _prepare_traffic():
	if stopped() or expected.length()!=64:return
	var file=FileAccess.open("res://traffic.bin",FileAccess.READ)
	if file==null or file.get_length()<4 or file.get_length()>32*1024*1024:return
	var bytes=file.get_buffer(file.get_length())
	var hash=HashingContext.new()
	if hash.start(HashingContext.HASH_SHA256)!=OK or hash.update(bytes)!=OK or hash.finish().hex_encode()!=expected:return
	if bytes.size()<4 or bytes.decode_u32(0)!=bytes.size()-4:return
	var source=bytes_to_var(bytes.slice(4))
	bytes.clear()
	if not source is Dictionary or source.get("format")!=1 or not source.get("pages") is Array:return
	if source.pages.is_empty() or source.pages.size()>64:return
	var used:=0
	var built:Array[Frames.DecodedPage]=[]
	for cell in source.pages:
		if stopped() or not cell is Dictionary or not cell.get("png") is PackedByteArray:return
		var size=Frames.page_size(cell.png)
		used+=size.x*size.y
		if size==Vector2i.ZERO or used>Frames.MAX_PIXELS:return
		var page=Frames.DecodedPage.new()
		page.rgba=Frames.decode_rgba(cell.png,size)
		if page.rgba==null:return
		page.alpha=page.rgba.duplicate()
		page.alpha.convert(Image.FORMAT_LA8)
		built.append(page)
	pack=source;pages=built;_ok=true
func _prepare_details():
	var f=FileAccess.open("res://assets/furniture/kitchen/crew/stove_detail.bin",FileAccess.READ)
	if f==null:return
	var result=[]
	var retained:=0
	while f.get_position()<f.get_length():
		if stopped() or result.size()>=157:return
		var row=Part.next(f)
		if row.size()!=3:return
		retained+=row[2].get_data_size()
		if retained>36*1024*1024:return
		result.append(row)
	if result.size()!=157:return
	parts=result;_ok=true
