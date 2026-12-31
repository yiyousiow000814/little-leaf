extends "res://town/reg_grove.gd"
# Common silhouette for town and wild trees around Forest Station.
# Each spray folds across its spine. Small tips fall away with distance,
# but the stem, crown envelope and growth rings stay in the same place.
func _conifer(_kind:String,variant:int):
	var bark=Color("705443")
	var h=4.7+variant*.17
	var phase=variant*1.95
	_stem(-UP*.12,UP*h,.074,.013,bark,5 if _far else 8)
	if not _far:
		for i in 6:
			_stem(UP*.32,_dir(i*TAU/6.)*.185-UP*.06,.049,.016,bark,4)
	var foot=.20+.02*sin(phase)
	for tier in 12:
		var t=tier/11.
		var y=h*lerpf(foot,.955,t)+.053*sin(phase+tier*3.9)
		var base=UP*y
		var r=(.96-.77*pow(t,1.55))*(.95+.076*sin(tier*4.3+phase))
		var tilt=tier*TURN+phase
		var n=7 if _far else 10
		for i in n:
			var a=TAU*i/n+tilt+.126*sin(i*6.9+tilt)
			var radial=_dir(a)
			var side=radial.cross(UP)
			var turn=sin(a*3.+tier*1.4)
			var reach=r*(.82+.18*turn)
			var bend=side*reach*.10*turn
			var end=base+radial*reach+bend-UP*reach*(.27+.17*cos(a*5.))
			var bud=base+UP*minf(.41,h-y)
			var spine=base.lerp(end,.61)+UP*.20*reach
			var normal=(UP+radial*.86).normalized()
			var tint=Color("294748").lerp(Color("789554"),.25+.38*t+.27*turn)
			var shadow=tint.lerp(Color("213e3d"),.48)
			for sign_x in [-1.,1.]:
				var wing=base.lerp(end,.58)+side*sign_x*reach*(.295 if _far else .205)
				_tri(base,wing,end,shadow,radial-UP*.32,.033)
				_tri(bud,wing,spine,tint.darkened(.085),normal,.04)
				_tri(spine,wing,end,tint,normal,.04)
				var count=1 if _far else 4
				for j in count:
					var u=.49 if _far else .24+.165*j
					var start=base.lerp(end,u)+UP*reach*(.32-.22*u)
					var tip=base.lerp(end,u+.26)+side*sign_x*reach*(.455-.29*u)-UP*(.22+.075*cos(a*7.+j))*reach
					var inner=start.lerp(tip,.55)+UP*reach*.056
					var edge=base.lerp(end,u+.24)
					var light=tint.lightened(.08+.07*sin(j*2.+a))
					_tri(start,tip,inner,light,normal,.058)
					_tri(inner,edge,tip,tint,normal,.06)
					_tri(start,edge,inner,tint,normal,.045)
