extends "boot.gd"

# Diagnostic only. Instrument the exact review commit in memory. Leave guards and cuts intact.
var target_script
func _initialize():
	var path="res://terrain/places/main.gd"
	target_script=load(path)
	var source=target_script.source_code
	if not source.contains("retired!=7616"):quit(3);return
	var lines=source.split("\n")
	var labels={
		876:"rawPacket",902:"beds",904:"wear",947:"station",949:"lining",966:"entries",
		999:"tables",1002:"passages",1004:"corridors",1006:"starOpen",1008:"starFronts",
		1010:"cloud",1012:"flight",1014:"wells",1019:"landings",1021:"decks",1022:"lookout",1024:"forecourts",1025:"terrace",1027:"steps",
		1040:"stationOutside",1042:"lampShifts",1045:"signalMoves",1047:"power",
		1054:"halls",1224:"before",1227:"pumpkin",1319:"sample",1321:"cards1",
		1326:"slope",1327:"stone",1330:"late",1335:"cards2"}
	for i in labels:
		var tab=lines[i-1].left(lines[i-1].length()-lines[i-1].strip_edges(true,false).length())
		var buf="packet" if i<=902 else "raw" if i<=947 else "parts" if i==949 else "geometry"
		lines[i-1]+="\n"+tab+'if source=="wheat/village.bin" and rows[i+1]==11943514:_trace_hedge("'+labels[i]+'",'+buf+')'
	target_script.source_code="\n".join(lines)+"""
func _trace_hedge(label,geo):
	var v=geo[0].to_vector3_array()
	var hits=0
	for j in range(0,v.size(),3):
		if A12Hedges.matches(v,j,mai_batch2_hedge_mask):hits+=1
	print("OWNER ",label," faces ",v.size()/3," targets ",hits)
"""
	if target_script.reload()!=OK:quit(3);return
	super._initialize()
