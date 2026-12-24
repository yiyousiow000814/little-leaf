extends RefCounted
## Fresh-game layout data only. Loading an existing save must never apply a
## preset or fill a deliberately empty cell. Lifecycle and economy stay in Model.
const Footprint=preload("res://scripts/gameplay/cafe_footprint.gd")
const Openings=preload("res://scripts/gameplay/cafe_wall_openings.gd")
const Walls=preload("res://scripts/gameplay/cafe_walls.gd")
const FLOOR_STYLE="warm_oak"
const WALL_MATERIAL="original"
# IDs 4 and 5 belonged to the retired pass. Keep 8–13 reserved for the
# historical two-table simulation fixture even when those items are absent.
const PUBLIC_FURNITURE=[
	[1,"stove",8,1],[2,"beverage",9,1],[3,"sink",10,1],
	[6,"table",3,3],[7,"chair",3,4],
]
const SIMULATION_EXTRAS=[
	[8,"table",6,5],[9,"chair",6,6],[10,"plant",1,1],
	[11,"plant",10,6],[12,"bookshelf",5,0],[13,"lamp",1,7],
]
const NEXT_ITEM_ID=14

static func furniture(public_layout:bool=false)->Array[Dictionary]:
	var result:Array[Dictionary]=[]
	var specs=PUBLIC_FURNITURE if public_layout else PUBLIC_FURNITURE+SIMULATION_EXTRAS
	for spec in specs:
		result.append({"id":spec[0],"kind":spec[1],"x":spec[2],"z":spec[3],"rot":0})
	return result

static func register()->Dictionary:
	return {"id":NEXT_ITEM_ID,"kind":"register","x":6,"z":4,"rot":1}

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
