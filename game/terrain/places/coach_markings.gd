extends RefCounted
## #740 78116def6. Seven coach bays belong to the carriageway.
## Each row is [old centre, angle, new centre, angle, road heights].
## Samples run from -6.5 to +6.5 along the lane at half-metre intervals.
const BAYS = [
	[Vector2(7590.6, 8500.5), 5.999, Vector2(7556.3, 8511.5), 5.949, [72.9521, 72.9488, 72.945, 72.9408, 72.9365, 72.932, 72.9275, 72.923, 72.9186, 72.914, 72.9094, 72.9045, 72.8995, 72.8934, 72.8864, 72.8776, 72.8662, 72.8528, 72.8365, 72.8174, 72.7958, 72.7732, 72.7487, 72.7241, 72.6988, 72.6734, 72.6479]],
	[Vector2(7573.3, 8505.5), 5.999, Vector2(7573.3, 8505.5), 5.999, [72.3807, 72.3475, 72.3136, 72.2753, 72.2366, 72.1951, 72.1529, 72.1097, 72.0662, 72.0224, 71.9785, 71.9346, 71.8907, 71.8468, 71.8028, 71.7589, 71.7148, 71.6707, 71.6265, 71.5821, 71.5375, 71.4929, 71.448, 71.4032, 71.3583, 71.3133, 71.2684]],
	[Vector2(24015.87, 6637.05), 2.988, Vector2(24015.87, 6637.05), 2.988, [32.0801, 32.0853, 32.0906, 32.0959, 32.1013, 32.1067, 32.112, 32.1172, 32.1224, 32.1275, 32.1325, 32.1376, 32.1425, 32.1475, 32.1525, 32.1575, 32.1625, 32.1676, 32.1727, 32.1778, 32.1833, 32.1891, 32.1953, 32.2018, 32.2094, 32.2173, 32.226]],
	[Vector2(23998.08, 6639.8), 2.988, Vector2(24036.8, 6635.1), 3.088, [31.968, 31.9728, 31.9775, 31.982, 31.9861, 31.9897, 31.9929, 31.9954, 31.997, 31.9982, 31.9991, 31.9996, 31.9998, 31.9999, 32.0, 32.0, 32.0, 32.0, 32.0, 32.0001, 32.0001, 32.0003, 32.0007, 32.0013, 32.0023, 32.0038, 32.006]],
	[Vector2(5899.11, 10921.4), 6.252, Vector2(5899.11, 10921.4), 6.252, [7.3452, 7.3352, 7.3252, 7.315, 7.3042, 7.2941, 7.2839, 7.2735, 7.2636, 7.2538, 7.2442, 7.235, 7.2263, 7.2178, 7.2099, 7.2023, 7.1957, 7.1893, 7.1836, 7.1781, 7.1729, 7.1677, 7.1627, 7.1577, 7.1527, 7.1477, 7.1427]],
	[Vector2(5826.93, 10946.02), 5.452, Vector2(5826.93, 10946.02), 5.452, [6.901, 6.9254, 6.9497, 6.974, 6.9981, 7.0233, 7.0496, 7.0767, 7.104, 7.133, 7.1621, 7.1918, 7.2216, 7.2515, 7.2816, 7.3116, 7.3416, 7.3716, 7.4012, 7.4307, 7.4595, 7.4872, 7.513, 7.5377, 7.5578, 7.576, 7.5908]],
	[Vector2(25407.83, 11195.35), 4.615, Vector2(25407.83, 11195.35), 4.615, [11.4983, 11.4971, 11.4954, 11.4928, 11.4896, 11.4861, 11.4821, 11.4776, 11.4729, 11.468, 11.4631, 11.4582, 11.4532, 11.4482, 11.4433, 11.4383, 11.4334, 11.4285, 11.4239, 11.4192, 11.415, 11.4114, 11.4082, 11.4054, 11.4035, 11.4021, 11.401]],
]

static func align_paint(source: String, offset: int, packet: Array):
	var ids: Array
	match source:
		"wheat/village.bin":
			if offset != 21237359: return
			ids = [0,1]
		"town/maple/streets00.bin":
			if offset not in [17134707,17154736]: return
			ids = [2,3]
		"town/coast/streets00.bin":
			if offset != 3534400: return
			ids = [4,5]
		"town/star/streets00.bin":
			if offset not in [13833769,13881442]: return
			ids = [6]
		_: return
	var points: PackedVector3Array = packet[0].to_vector3_array()
	var paint: PackedColorArray = packet[2].to_color_array()
	for id in ids:
		var row: Array = BAYS[id]
		var center: Vector2 = row[0]
		var target: Vector2 = row[2]
		var samples: Array = row[4]
		var wheat: bool = id < 2
		for i in range(0,points.size(),3):
			if absf(points[i].x-center.x)>8. or absf(points[i].z-center.y)>8.: continue
			var mid := (points[i]+points[i+1]+points[i+2])/3.
			var local := (Vector2(mid.x,mid.z)-center).rotated(-row[1]).abs()
			if wheat:
				if paint[i].r < .99 or local.x>6.6 or local.y>1.82: continue
			elif local.x>6.02 or local.y>1.98 or (local.x<5.89 and local.y<1.84):
				continue
			for k in range(i,i+3):
				var q := (Vector2(points[k].x,points[k].z)-center).rotated(-row[1])
				# Keep the existing segmented paint and orientation arrow.
				q *= Vector2(6.5/6.58,1.7/1.78) if wheat else Vector2(13./12.,3.4/3.902)
				var t := clampf((q.x+6.5)*2.,0.,26.)
				var j := mini(floori(t),25)
				var h := lerpf(samples[j],samples[j+1],t-j)
				var p := target+q.rotated(row[3])
				points[k] = Vector3(p.x,h+.018,p.y)
	packet[0] = points.to_byte_array()
