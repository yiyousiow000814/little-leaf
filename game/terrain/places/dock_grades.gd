extends RefCounted
## Only grade the old inner kerb and paving where they would cover
## a surveyed loading threshold. The street and the façade stay fixed.
const ENTRIES := {
	3484:[Vector3(10934.06,14.7,10090.37),Vector3(-0.7172,0.,-0.6969),-1],
	3485:[Vector3(10953.02,12.5,10109.33),Vector3(-0.6946,0.,-0.7194),0.147606],
	3486:[Vector3(10967.2,11.8,10124.89),Vector3(-0.6372,0.,-0.7707),0.117324],
	3487:[Vector3(10980.61,11.4,10139.37),Vector3(-0.557,0.,-0.8305),0.099366],
	3508:[Vector3(10935.13,15.9,10069.43),Vector3(0.7172,0.,0.6969),0.15993],
	3509:[Vector3(10948.91,14.2,10082.74),Vector3(0.7172,0.,0.6969),-1],
	3510:[Vector3(10961.86,12.9,10095.52),Vector3(0.6974,0.,0.7167),-1],
	3511:[Vector3(10974.72,12.0,10108.93),Vector3(0.666,0.,0.746),0.092113],
	3512:[Vector3(10989.0,11.5,10126.13),Vector3(0.5954,0.,0.8034),0.073873],
	3515:[Vector3(11022.45,8.26,10200.2),Vector3(0.2598,0.,0.9657),-1],
	3516:[Vector3(11027.54,6.48,10221.49),Vector3(0.2122,0.,0.9772),-1],
	3517:[Vector3(11031.14,4.83,10238.9),Vector3(0.1896,0.,0.9819),-1],
	3527:[Vector3(11013.8,2.95,10674.26),Vector3(-0.4761,0.,0.8794),0.097183],
	3528:[Vector3(11001.45,2.85,10694.6),Vector3(-0.6297,0.,0.7768),0.102817],
	3529:[Vector3(10979.32,2.3,10706.71),Vector3(-0.9988,0.,-0.0496),0.183803],
}
const GROUPS := {
	4076113:[3508], 13206815:[3508], 125810:[3508], 2218995:[3508],
	4101754:[3484,3485,3486,3487,3509,3510,3511,3512,3515,3516,3517],
	13248085:[3484,3485,3486,3487,3509,3510,3511,3512,3515,3516,3517],
	15883147:[3485,3486,3509,3511,3512,3515,3517],
	166596:[3484,3485,3486,3487,3509,3510,3511,3512,3515,3516,3517],
	2229270:[3484,3485,3486,3487,3509,3510,3511,3512,3515,3516,3517],
	4187073:[3517],13380062:[3517],
	4367424:[3527,3528,3529],13631653:[3527,3528,3529],16166070:[3528,3529],
	260538:[3527,3528,3529],2323929:[3527,3528,3529]
}

static func fit(source:String,offset:int,g:Array):
	if not (source=="town/oldcity/earth00.bin" or source=="town/oldcity/streets00.bin"):return
	if not GROUPS.has(offset):return
	var v:PackedVector3Array=g[0].to_vector3_array()
	var n:PackedVector3Array=g[1].to_vector3_array()
	var changed:={}
	for uid in GROUPS[offset]:
		var site:Array=ENTRIES[uid]
		var origin:Vector3=site[0]
		var right:Vector3=site[1]
		var out:=right.cross(Vector3.UP)
		var grade:float=site[2]
		for i in v.size():
			var delta:=v[i]-origin
			if absf(delta.z)>3.8 or absf(delta.x)>3.8 or absf(delta.y)>.56:continue
			var u:=absf(delta.dot(right))
			var d:=delta.dot(out)
			if u>=2.8 or d<-.39 or d>=2.08:continue
			var limit:float=-.083 if grade<0 else grade*maxf(d,0.)-.035
			if delta.y<=limit:continue
			var fade:=(1.-smoothstep(1.74,2.8,u))*(1.-smoothstep(1.37,2.08,d))
			v[i].y=lerpf(v[i].y,origin.y+limit,fade)
			changed[i-i%3]=true
	if changed.is_empty():return
	for f in changed:
		var norm:Vector3=(v[f+2]-v[f]).cross(v[f+1]-v[f])
		if norm.length_squared()<1.e-11:continue
		norm=norm.normalized()
		if norm.dot(n[f])<0.:norm=-norm
		for i in range(f,f+3):n[i]=norm
	g[0]=v.to_byte_array()
	g[1]=n.to_byte_array()
