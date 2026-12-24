extends RefCounted
static func rounded(points:Array,radius:float)->PackedVector2Array:
 var result=PackedVector2Array()
 for i in points.size():
  var vertex:Vector2=points[i];var previous:Vector2=points[(i+points.size()-1)%points.size()];var next:Vector2=points[(i+1)%points.size()]
  var start=vertex+(previous-vertex).normalized()*minf(radius,vertex.distance_to(previous)*.3)
  var finish=vertex+(next-vertex).normalized()*minf(radius,vertex.distance_to(next)*.3)
  for k in range(6):
   var t=float(k)/5.0;result.append((1-t)*(1-t)*start+2*(1-t)*t*vertex+t*t*finish)
 return result
