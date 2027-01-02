"""Paired door detail, corridor and return shots for all three pilot homes."""
from inside_views import pair,views,dst,json
views.clear()
for home,x,v,sign in [(12102,1.7,5.67,1),(12157,-2.2,6.35,-1),(12157,-.4,6.35,1),(12157,1.35,6.35,1),(12109,-3,5.75,-1)]:
 for eye,aim,lens in [
  ((x-sign*.22,v-1.68,1.45),(x,v,1.13),74),
  ((x+sign*.07,v+1.42,1.52),(x,v+.13,1.14),85),
  ((x-sign*.345,v+.791,1.24),(x-sign*.553,v+.098,1.068),29)]:
  pair(home,eye,aim,lens,(0.,.44,1.))
for eye,aim,lens in [
 ((.156,4.772,1.412),(1.543,4.65,1.19),82),
 ((3.35,5.231,1.4),(1.55,5.245,1.36),73),
 ((2.49,5.487,1.83),(1.71,5.17,2.168),50)]:
 pair(12109,eye,aim,lens,(0.,.44,1.))
pair(12157,(-.42,4.03,1.42),(-.44,6.5,1.24),68,(0.,.51,1.))
pair(12102,(2.034,4.91,1.17),(2.125,5.67,1.03),24,(0.,.26,1.))
pair(12109,(2.38,5.16,.21),(1.71,5.194,.041),26,(0.,.55,1.))
pair(12109,(-3.24,5.02,.64),(-3,5.78,.455),39,(0.,.25,1.))
# Keep the filming camera outside the door arc even on the close-up.
pair(12102,(.994,6.997,1.383),(1.138,5.783,1.064),15,(0.,.48,1.))
(dst/'rooms.json').write_text(json.dumps(views))
