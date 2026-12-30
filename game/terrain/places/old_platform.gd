extends RefCounted
## Station 91. The old three platforms top out 63 cm above the new
## survey floor. Retain the platform edges and existing warning tiles.
static func align(offset:int, raw:Array):
	if offset!=1223748 and offset!=1289321:return
	# Deck, stairs and railings are surveyed in house 91. Only keep the
	# old bridge piers and the platforms from these two geometry chunks.
	var west:=offset==1223748
	if raw[0].size()!=36*(5191 if west else 1753):return
	for channel in 3:
		var stride:=36 if channel<2 else 48
		var kept:PackedByteArray=raw[channel].slice((8 if west else 4)*stride,(32 if west else 28)*stride)
		if west:kept.append_array(raw[channel].slice(68*stride,92*stride))
		kept.append_array(raw[channel].slice((1246 if west else 1092)*stride))
		raw[channel]=kept
	var vertices:PackedVector3Array=raw[0].to_vector3_array()
	var moved:=true
	for i in vertices.size():
		var v=vertices[i]
		if i<(144 if west else 72):
			vertices[i].y=88.27 if v.y<89. else 93.43
			continue
		var across:float=-(v.x-9881.99)*.3429-(v.z-9859.27)*.9394
		if not ((across>12.16 and across<17.64) or (across>22.56 and across<30.84) or (across>39.55 and across<47.84)):continue
		var level:float=v.y-88.3
		if level<.48 or level>.66:continue
		# Bed sits below the stone floor. Tactile strips remain visible.
		vertices[i].y=88.278 if absf(level-.63)<.003 else v.y-.631
		moved=true
	if moved:raw[0]=vertices.to_byte_array()
