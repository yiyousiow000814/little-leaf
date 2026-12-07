from pathlib import Path
from difflib import SequenceMatcher
import sys

root = Path(sys.argv[1])

def edit(relative, replacements):
    p = root / relative
    b = p.read_bytes()
    line_ending = "\r\n" if b"\r\n" in b else "\n"
    original_lines = b.decode().splitlines(keepends=True)
    a = [line.replace("\r\n", "\n") for line in original_lines]
    s = "".join(a)
    for before, after in replacements:
        assert s.count(before) == 1, relative
        s = s.replace(before, after)
    c = s.splitlines(keepends=True)
    result = []
    for kind, i0, i1, j0, j1 in SequenceMatcher(None, a, c, autojunk=False).get_opcodes():
        if kind == "equal":
            result.extend(original_lines[i0:i1])
        else:
            result.extend(line.replace("\n", line_ending) for line in c[j0:j1])
    assert "".join(result).replace("\r\n", "\n") == s
    p.write_bytes("".join(result).encode())

edit("scripts/world/exterior_environment.gd", [
    (
        'const TREES=[Vector3(-13.1,1.5,.86),Vector3(-.0,18.8,.95),Vector3(7.7,14.0,1.0),Vector3(16.0,-6.4,.90),Vector3(20.3,13.8,.85),Vector3(22.1,14.0,.62)]\nconst TREE_VARIANTS=["oak","airy","oak","columnar","airy","sapling"]',
        '''const TREES=[
	{"id":"street_oak","ground":Vector2(-13.1,1.5),"scale":.86,"variant":"oak","occlusion":"street"},
	{"id":"east_airy","ground":Vector2(-.0,18.8),"scale":.95,"variant":"airy","occlusion":"local"},
	{"id":"east_oak","ground":Vector2(7.7,14.0),"scale":1.0,"variant":"oak","occlusion":"local"},
	{"id":"parking_columnar","ground":Vector2(16.0,-6.4),"scale":.90,"variant":"columnar","occlusion":"local"},
	{"id":"east_airy_far","ground":Vector2(20.3,13.8),"scale":.85,"variant":"airy","occlusion":"local"},
	{"id":"east_sapling","ground":Vector2(22.1,14.0),"scale":.62,"variant":"sapling","occlusion":"local"},
]'''
    ),
])
edit("scripts/rendering/illustrated_cafe.gd", [
    ('func _draw_street_people(show_service:bool, scenery_tree:Dictionary={}):',
        'func _draw_street_people(show_service:bool, scenery_trees:Array=[]):'),
    (
        '''	# Merge the enrolled oak without changing the existing actor/car tie order.
	var tree_pending=not scenery_tree.is_empty()
	for entry in entries:
		if tree_pending and float(scenery_tree.depth)<=entry.position.x+entry.position.y:
			_scenery_tree(scenery_tree.position,float(scenery_tree.scale))
			tree_pending=false''',
        '''	# At a depth tie, trees precede street actors without changing actor/car ties.
	if scenery_trees.size()>1:
		scenery_trees.sort_custom(func(a,b):return a.depth<b.depth if a.depth!=b.depth else str(a.tree_id)<str(b.tree_id))
	var next_tree=0
	for entry in entries:
		while next_tree<scenery_trees.size() and float(scenery_trees[next_tree].depth)<=entry.position.x+entry.position.y:
			_draw_depth_tree(scenery_trees[next_tree])
			next_tree+=1'''
    ),
    (
        '	if tree_pending:_scenery_tree(scenery_tree.position,float(scenery_tree.scale))',
        '''	while next_tree<scenery_trees.size():
		_draw_depth_tree(scenery_trees[next_tree])
		next_tree+=1

func _draw_depth_tree(entry:Dictionary):
	var ground:Vector2=entry.position
	if entry.variant=="oak":_scenery_tree(ground,float(entry.scale))
	else:Neighborhood.greenery.draw_tree(self,iso(ground.x,ground.y),float(entry.scale)*ui_scale*zoom*(1.55 if game.wall_detail else 1.0),entry.variant)'''
    ),
    (
        '''	# This oak overlaps street actors. Partition once so it cannot draw twice.
	var street_tree={}
	var scenery_trees=[]
	for i in range(Neighborhood.TREES.size()):
		var tree=Neighborhood.TREES[i]
		var world=Vector2(tree.x,tree.y)
		if not _scenery_tree_visible_at(world):continue
		var descriptor={"depth":tree.x+tree.y,"type":"scenery_tree","entry":{"id":str(world)},"position":world,"scale":tree.z,"variant":Neighborhood.TREE_VARIANTS[i]}
		if world==Vector2(-13.1,1.5) and is_equal_approx(tree.z,.86) and descriptor.variant=="oak":street_tree=descriptor
		else:scenery_trees.append(descriptor)
	_draw_street_people(show_service,street_tree)''',
        '''	var street_trees=[]
	var scenery_trees=[]
	for tree in Neighborhood.TREES:
		var ground:Vector2=tree.ground
		if not _scenery_tree_visible_at(ground):continue
		var depth_entry={"depth":ground.x+ground.y,"type":"scenery_tree","entry":{"id":str(ground)},"tree_id":tree.id,"position":ground,"scale":tree.scale,"variant":tree.variant}
		if tree.occlusion=="street":street_trees.append(depth_entry)
		else:scenery_trees.append(depth_entry)
	_draw_street_people(show_service,street_trees)'''
    ),
    (
        '''		if e.type=="scenery_tree":
			if e.variant=="oak":_scenery_tree(e.position,float(e.scale))
			else:Neighborhood.greenery.draw_tree(self,iso(e.position.x,e.position.y),e.scale*ui_scale*zoom*(1.55 if game.wall_detail else 1.0),e.variant)
			continue''',
        '''		if e.type=="scenery_tree":
			_draw_depth_tree(e)
			continue'''
    ),
])
