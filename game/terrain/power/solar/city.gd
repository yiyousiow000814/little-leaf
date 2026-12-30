extends RefCounted
## Retail and town shelters share cells with vehicles, markings and lamps.
## Match sub-runs of the original material by first/last vertex, not cell size.
const BIN:="res://terrain/power/solar/streets.bin"
var data:={}

func _init():
	var f:=FileAccess.open(BIN,FileAccess.READ)
	while f.get_position()<f.get_length():
		var path:=f.get_pascal_string()
		var records:={}
		for i in f.get_32():
			var offset:=f.get_32()
			var spans:=[]
			for j in f.get_32():
				var indices:=f.get_32()
				var count:=f.get_32()
				var expected:=f.get_buffer(72)
				spans.append([indices,count,expected])
			var added:=[]
			for j in 3:
				var n:=f.get_32()
				var packed:=f.get_32()
				added.append(f.get_buffer(packed).decompress(n,FileAccess.COMPRESSION_DEFLATE) if n else PackedByteArray())
			records[offset]=[spans,added]
		data[path]=records

func _match(vertices:PackedByteArray,index:int,span:Array)->bool:
	if index<0 or (index+span[1])*36>vertices.size():return false
	var edge:int=(index+span[1]-1)*36
	return vertices.slice(index*36,(index+1)*36)+vertices.slice(edge,edge+36)==span[2]

func fix(path:String,offset:int,geometry:Array):
	if not data.has(path) or not data[path].has(offset):return
	var row:Array=data[path][offset]
	var ranges:=[]
	var delta:=0
	var vertices:PackedByteArray=geometry[0]
	for span in row[0]:
		var index:int=span[0]+delta
		if not _match(vertices,index,span):
			index=-1
			var px:float=span[2].decode_float(0)
			for i in vertices.size()/36:
				if vertices.decode_float(i*36)==px and _match(vertices,i,span):
					index=i
					break
			if index<0:
				push_error("Solar canopy insert needs resurvey: %s / %d"%[path,offset])
				return
		delta=index-int(span[0])
		ranges.append([index,index+span[1]])
	for c in 3:
		var stride:=48 if c==2 else 36
		var original:PackedByteArray=geometry[c]
		var kept:=PackedByteArray()
		var start:=0
		for r in ranges:
			var at:int=r[0]*stride
			if at>start:kept.append_array(original.slice(start,at))
			start=r[1]*stride
		if start<original.size():kept.append_array(original.slice(start))
		kept.append_array(row[1][c])
		geometry[c]=kept
