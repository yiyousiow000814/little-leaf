extends Node2D
## Render once into a sky mask. Occlusion is automatic, even behind a
## forested ridge: no bolt is ever drawn in front of scene geometry.
var branches:Array=[]
var rng=RandomNumberGenerator.new()


func split(a:Vector2,b:Vector2) -> PackedVector2Array:
	var path=PackedVector2Array([a,b])
	for depth in 6:
		var more=PackedVector2Array()
		for j in path.size()-1:
			var u=path[j]
			var v=path[j+1]
			var point=u.lerp(v,rng.randf_range(.36,.64))+(v-u).orthogonal()*rng.randfn(0.,.17)
			more.append(u)
			more.append(point)
		more.append(b)
		path=more
	return path


func redraw(key:int):
	rng.seed=key
	var main=split(Vector2(256,4),Vector2(256+rng.randf_range(-55,55),513))
	branches=[main]
	for i in 6:
		var start=main[rng.randi_range(7,40)]
		var offset=Vector2(rng.randf_range(.45,1.4)*(-1. if i%2 else 1.),1.)
		var child=split(start,start+offset.normalized()*rng.randf_range(.10,.26)*505.)
		for j in child.size():child[j].y=minf(child[j].y,497.)
		branches.append(child)
	queue_redraw()


func _draw():
	for i in branches.size():
		var points=branches[i]
		for j in points.size()-1:
			var a=points[j]
			var b=points[j+1]
			var w=lerpf(3.2 if i==0 else 1.6,2. if i==0 else .5,j/64.)
			draw_line(a,b,Color.WHITE,w,true)
