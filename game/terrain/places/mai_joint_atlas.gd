extends RefCounted
## The authored snapshot owns exactly these eleven original atlas records.
## Match the actual source name, raw offset, material, face count, region,
## cell kind and logical AABB. Do not freeze physical atlas byte addresses
## or path IDs, which unrelated district builds can legitimately renumber.
const WHEAT="wheat/village.bin"
const JUNCTIONS="terrain/places/junctions.bin"
const LENGTHS={WHEAT:25050289,JUNCTIONS:7131590}
# [source, kind, original face count, [cell position XYZ, cell size XYZ]]
# From exact index fb696b64089f67775376bf05f023b2dc454cf8ce and atlas
# 0dcbf277b8a495171c4abd67e783b52ec0ce8328, full 152419 record audit.
const EXPECTED={
	7010570:[JUNCTIONS,1,6099,[7050.,51.08,8351.33,582.84,25.83,463.18]],
	5008170:[WHEAT,1,33891,[7049.79,53.31,8285.79,672.42,23.51,530.99]],
	6514775:[JUNCTIONS,1,24361,[7165.87,60.15,8411.86,425.57,17.4,420.84]],
	4657422:[WHEAT,1,22502,[7050.,60.04,8415.34,672.,20.18,494.66]],
	5735881:[WHEAT,1,20142,[7050.,60.04,8415.34,672.,20.18,494.66]],
	21237359:[WHEAT,2,250582,[7049.39,53.24,8289.91,596.68,29.71,547.63]],
	7228955:[WHEAT,2,345716,[7157.1,58.08,8395.01,427.22,20.59,290.93]],
	5577270:[WHEAT,2,8212,[7048.82,53.17,8284.4,674.77,43.27,626.01]],
	11943514:[WHEAT,2,433734,[7048.82,53.17,8284.4,674.77,43.27,626.01]],
	5714268:[WHEAT,2,978,[7329.65,67.16,8477.98,262.94,3.45,115.8]],
	5676131:[WHEAT,2,3312,[7276.18,65.39,8518.42,309.79,11.04,217.73]],
}

static func _reject(reason:String)->Dictionary:
	return {"ok":false,"reason":reason}

static func verify(paths:Array,cells:Array,districts:Dictionary,facades:Dictionary,atlas_path:String)->Dictionary:
	var region:Array=districts.get("wheat",[])
	if region.size()!=3 or int(region[1])<0 or int(region[2])>cells.size() or int(region[1])>=int(region[2]):return _reject("Wheat logical region missing")
	var ids:Dictionary={}
	var known:Dictionary={}
	for i in paths.size():
		var path:Array=paths[i]
		if path.size()<2:return _reject("Malformed source path table")
		var name:String=path[0]
		if not LENGTHS.has(name):continue
		if known.has(name) or int(path[1])!=LENGTHS[name]:return _reject("Duplicate or changed authored source path "+name)
		known[name]=i
		ids[i]=name
	if known.size()!=LENGTHS.size():return _reject("Missing authored source path")
	var f:=FileAccess.open(atlas_path,FileAccess.READ)
	if f==null:return _reject("Missing atlas")
	var seen:Dictionary={}
	var scanned:=0
	var scanned_cells:=0
	var size:=f.get_length()
	# Scan all non-grove raw records, but reject only mismatches in the
	# eleven authored owners. An additional copy in another region cannot
	# silently restore an old surface alongside the new snapshot.
	for i in cells.size():
		var cell:Array=cells[i]
		if cell.size()<6:return _reject("Malformed atlas cell")
		if int(cell[1])==3:continue
		var at:=int(cell[2])+int(cell[3])
		var count:=int(cell[4])
		if at<0 or count<0 or at>size or count>(size-at)/16:return _reject("Unreadable raw atlas index")
		f.seek(at)
		var records:=f.get_buffer(count*16).to_int32_array()
		if records.size()!=count*4:return _reject("Truncated raw atlas index")
		scanned+=count
		scanned_cells+=1
		for j in range(0,records.size(),4):
			var path_id:=records[j]
			var off:=records[j+1]
			if not ids.has(path_id) or not EXPECTED.has(off):continue
			var want:Array=EXPECTED[off]
			if ids[path_id]!=want[0]:return _reject("Authored raw owner mismatch "+str(off))
			if seen.has(off):return _reject("Duplicate authored raw owner "+str(off))
			if i<int(region[1]) or i>=int(region[2]) or int(cell[1])!=int(want[1]):return _reject("Wrong authored region or cell kind "+str(off))
			if int(cell[3])!=0 or facades.has(int(cell[2])):return _reject("Unexpected far copy for authored owner "+str(off))
			if records[j+2]!=0 or records[j+3]!=int(want[2]):return _reject("Authored material or raw face count changed "+str(off))
			var q:Array=want[3]
			var box:=AABB(Vector3(q[0],q[1],q[2]),Vector3(q[3],q[4],q[5]))
			if cell[0]!=box:return _reject("Authored logical cell bounds changed "+str(off))
			seen[off]=true
	if seen.size()!=EXPECTED.size():return _reject("Missing authored raw owner")
	return {"ok":true,"owners":seen.size(),"cells":scanned_cells,"records":scanned}
