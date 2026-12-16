extends RefCounted
## Only direct children of this single parent participate. The active prefix
## is the actual native painter order. Dormant pool nodes follow the prefix.
## Godot y-sort alone cannot express foreground hands or the lexical tie.

class Entry:
 var depth:float
 var tie:String
 var node:Node2D
 var serial:int

var parent:Node2D
var by_node:Dictionary={}
var next_serial=0
var crossings=0
var inserts=0
var removes=0
var comparisons=0

func _init(host:Node2D):
 parent=host

func before(a:Entry,b:Entry)->bool:
 comparisons+=1
 if not is_equal_approx(a.depth,b.depth):return a.depth<b.depth
 return a.tie<b.tie if a.tie!=b.tie else a.serial<b.serial

func entry_at(i:int)->Entry:
 return by_node[parent.get_child(i)]

func place(node:Node2D,depth:float,tie:String):
 assert(node.get_parent()==parent and node.z_index==0 and is_finite(depth))
 var e:Entry=by_node.get(node)
 var n=by_node.size()
 var i:int
 if e==null:
  e=Entry.new()
  e.node=node
  e.serial=next_serial
  next_serial+=1
  by_node[node]=e
  inserts+=1
  i=n
 else:
  if e.depth==depth and e.tie==tie:return
  i=node.get_index()
  n-=1
 e.depth=depth
 e.tie=tie
 var destination=i
 while destination>0 and before(e,entry_at(destination-1)):
  destination-=1
 if destination==i:
  while destination<n and before(entry_at(destination+1),e):
   destination+=1
 if destination!=node.get_index():
  parent.move_child(node,destination)
  crossings+=1

func retire(node:Node2D):
 if by_node.erase(node):
  parent.move_child(node,parent.get_child_count()-1)
  removes+=1

func valid()->bool:
 for i in by_node.size():
  var e=entry_at(i)
  if e==null or e.node.get_index()!=i:return false
  if i>0 and before(e,entry_at(i-1)):return false
 return true

func visible_owner(point:Vector2,accept:Callable)->Node2D:
 for i in range(by_node.size()-1,-1,-1):
  var owner=parent.get_child(i)
  if owner.is_visible_in_tree() and accept.call(owner,point):return owner
 return null
