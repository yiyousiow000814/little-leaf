extends RefCounted

# The 2286 diagonal flight joins the existing 2285 landing. The 1 m
# height grid must stay below the lowest tread sharing each vertex.
static func grade(world,origin:Vector2i,im:Image):
	var clip:=Rect2i(14465,3167,15,19).intersection(Rect2i(origin,im.get_size()))
	var base:=Vector2(14479.42,3182.84)
	var foot:=Vector2(14471.4,3183.2)
	var dir:=(Vector2(14476.661,3178.335)-foot).normalized()
	for x in range(clip.position.x,clip.end.x):
		for z in range(clip.position.y,clip.end.y):
			var p:=Vector2(x,z)
			var u:=(p-base).dot(Vector2(.9525,.3047))
			var v:=(p-base).dot(Vector2(.3047,-.9525))
			var at:=Vector2i(x,z)-origin
			var h:float=world.height_at(x,z)
			var y:float=h+im.get_pixelv(at).r
			if u>=-14.5 and u<=-3.5 and v>-2.5 and v<12.0:
				var edge:=maxf(-8.62-u,maxf(1.62-v,v-9.67))
				y=lerpf(549.83+.08*(v-4.),y,smoothstep(-.25,3.5,edge))
			var d:=(p-foot).dot(dir)
			if d>=-1.5 and d<7.3 and absf((p-foot).cross(dir))<1.95:
				y=minf(y,547.33+clampf(d-.97,0.,5.88)*.58)
			im.set_pixelv(at,Color(y-h,0,0))
