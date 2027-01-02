extends RefCounted
## 城市旁边的小村把同一个院子又画了一遍，车也跟着重复。这里只拿掉小村那一辆，城市的留着给 road.gd 换新车。
## 照位置找，不照三角形编号找，所以前面的路灯剪掉多少都没有关系。
var rows:Dictionary=JSON.parse_string(FileAccess.get_file_as_string("res://terrain/fleet/twin_cars.json"))

func drop(source:String,offset:int,geo:Array)->int:
	if not rows.has(source):return 0
	var spans=rows[source].get(str(offset))
	if spans==null:return 0
	var pts:PackedVector3Array=geo[0].to_vector3_array()
	var gone:=[]
	for span in spans:
		var first:=Vector3(span[2],span[3],span[4])
		var last:=Vector3(span[5],span[6],span[7])
		var size:=int(span[1])*3
		# 前面只会剪掉，不会加，所以从原来的编号往回找
		var at:=mini(int(span[0])*3,pts.size()-size)
		while at>=0 and (pts[at].distance_squared_to(first)>.0001 or pts[at+size-3].distance_squared_to(last)>.0001):at-=3
		if at<0:
			print_verbose("twin_cars: %s / %d 已经没有 %s"%[source,offset,first])
			continue
		gone.append([at,size])
	gone.sort_custom(func(a,b):return a[0]>b[0])
	for span in gone:
		for channel in 3:
			var width:=16 if channel==2 else 12
			geo[channel]=geo[channel].slice(0,span[0]*width)+geo[channel].slice((span[0]+span[1])*width)
	return gone.size()
