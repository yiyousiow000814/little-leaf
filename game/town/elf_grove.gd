extends "res://town/reg_grove.gd"

# Match the footprint in the tree inventory. Each variant shares branches in both LODs.
func _deciduous(kind:String, variant:int):
	var hue=Color("68533b").lerp(Color("584134"),.24*variant)
	var thick=.106 if kind=="ancient" else .083
	var h=2.7+.17*variant
	var bend=_dir(TURN*variant)
	var base=-UP*.15
	var fork=bend*.072+UP*h*.39
	var mid=-bend*.056+UP*h*.72
	var tip=UP*h+bend*.156
	var n=6 if _far else 11
	_stem(base,fork,thick*1.38,thick*.85,hue,n)
	_stem(fork,mid,thick*.9,thick*.6,hue,n)
	_stem(mid,tip,thick*.62,.022,hue,n)
	if not _far:
		for i in 8:
			var a=i*TAU/8.
			var d=_dir(a)
			var ridge=d*.123+UP*(.103+.065*cos(i*1.7))
			var foot=d*(.274+.044*sin(i*3.543))-UP*.045
			_stem(fork*(.19+.19*abs(cos(a))),ridge,thick*.42,thick*.58,hue,6)
			_stem(ridge,foot,thick*.62,.018,hue.lerp(_palette[1],.22),6)
	for i in 14:
		var r=i/13.
		var a=i*TURN+variant*.5
		var d=_dir(a)
		var t=r*.94
		var start=fork.lerp(mid,t*2.) if t<.5 else mid.lerp(tip,t*2.-1.)
		var joint=start+d*(.31+.082*sin(i*5.7))+UP*.23
		var end=joint+d*(.26-.164*t)+UP*(.205+.095*cos(i*7.47))
		_stem(start,joint,.045-.02*r,.027-.01*r,hue,4 if _far else 7)
		_stem(joint,end,.029-.01*r,.012,hue,4 if _far else 6)
		_crown(end,.461+.077*sin(i*1.31),.79,a,i+.45*variant,r)
		if not _far and i%3!=1:
			var bud=joint+_dir(a+.96)*.329+UP*.09
			_stem(joint,bud,.023,.007,hue,5)
			_crown(bud,.242,.75,a+.96,i+.53,r*.8)
	_crown(tip+UP*.23,.52,.93,2.7,13.,1.)
