extends RefCounted
## Fresh-game layout data only. Loading an existing save must never apply a
## preset or fill a deliberately empty cell. Lifecycle and economy stay in Model.
const Footprint=preload("res://scripts/gameplay/cafe_footprint.gd")
const Openings=preload("res://scripts/gameplay/cafe_wall_openings.gd")
const Walls=preload("res://scripts/gameplay/cafe_walls.gd")
const FLOOR_STYLE="warm_oak"
const WALL_MATERIAL="original"
# Order preserves the original furniture IDs and next-ID sequence.
const FURNITURE=[
	["stove",8,1,0],["beverage",9,1,0],["sink",10,1,0],
	["table",3,3,0],["chair",3,4,0],
	["table",6,5,0],["chair",6,6,0],
	["plant",1,1,0],["plant",10,6,0],
	["bookshelf",5,0,0],["lamp",1,7,0],
]
const PUBLIC_ITEM_IDS=[1,2,3,6,7]

static func furniture(public_layout:bool=false)->Array[Dictionary]:
	var result:Array[Dictionary]=[]
	for index in FURNITURE.size():
		var id=index+1 if index<3 else index+3 # Do not reuse retired pass IDs 4 and 5.
		var spec=FURNITURE[index]
		var item={"id":id,"kind":spec[0],"x":spec[1],"z":spec[2],"rot":spec[3]}
		result.append(item)
	return select_public_furniture(result) if public_layout else result

static func select_public_furniture(items:Array)->Array[Dictionary]:
	# Keep the same retained item records as the historical startup transition.
	var result:Array[Dictionary]=[]
	for item in items:
		if int(item.id) not in PUBLIC_ITEM_IDS:continue
		result.append(item)
	return result

static func floors()->Dictionary:
	var result={}
	for z in range(Footprint.DEPTH):
		for x in range(Footprint.WIDTH):
			result["%d,%d"%[x,z]]={"style":FLOOR_STYLE,"paid_cost":0}
	return result

# A replacement retains its installed ID. Keep legacy player purchases on
# previously vacant boundary cells independent of the included structure.
static func fixed_wall(wall:Dictionary)->bool:
	if wall.is_empty() or not Footprint.is_shell_edge(wall):return false
	var back=wall.axis=="x"
	var index=int(wall.x if back else wall.z)
	var id=Walls.identity(wall)
	return id=="wall:%d"%(index+1 if back else Footprint.WIDTH+index+1) or id==("shell:back#" if back else "shell:west#")+str(index)

static func structure()->Dictionary:
	var walls:Array[Dictionary]=[]
	for x in Footprint.WIDTH:
		walls.append(Walls.installed("wall:%d"%(walls.size()+1),Walls.make("x",x,0,"full",WALL_MATERIAL),0,0))
	for z in Footprint.DEPTH:
		walls.append(Walls.installed("wall:%d"%(walls.size()+1),Walls.make("z",0,z,"full",WALL_MATERIAL),0,0))
	var door_id="wall:%d"%(Footprint.WIDTH+int(Footprint.DOOR_START)+1)
	return {"walls":walls,"next_wall_id":walls.size()+1,"attachments":[{"id":1,"kind":"door","wall_ids":[door_id],"offset":.5,"width":Footprint.DOOR_WIDTH,"paid_cost":0}],"floors":floors()}
