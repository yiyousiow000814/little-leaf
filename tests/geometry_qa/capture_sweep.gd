extends SceneTree
## #535. Pin only the starting approach. Production assignment, task clock,
## held state and removal are left to the cleaner and floor-task ledger.
const Fixture=preload("res://tests/fixtures/role_fixture.gd")
const Character=preload("res://scripts/rendering/directional_character_art.gd")
const Mess=preload("res://scripts/rendering/floor_mess_art.gd")
const STEP=1.0/60.0

class Ink extends "res://scripts/rendering/illustrated_cafe.gd":
	var shapes=[]

	func poly(points:Array,color):
		# Omit the translucent contact shadow and the bristle highlights.
		if color is Color and color.a<1.0:return
		var contour=[]
		for point in points:contour.append([point.x,point.y])
		shapes.append(contour)

	func line(_a:Vector2,_b:Vector2,_c,_width=1.0):
		pass

	func _dustpan(_at:Vector2,_grip:Vector2,_axis:Vector2,_loaded:bool):
		pass

func _initialize():
	_capture.call_deferred()

func _capture():
	var cases=[]
	for side in [Vector2i.DOWN,Vector2i.LEFT,Vector2i.UP,Vector2i.RIGHT]:
		cases.append(_sweep(side))
	print("GEOMETRY_SWEEP ",JSON.stringify({
		"source_revision":OS.get_environment("GEOMETRY_QA_SOURCE_REVISION"),
		"step":STEP,"cases":cases,
	},"",true,true))
	quit()

func _sweep(side):
	var game=Fixture.new()
	root.add_child(game)
	game.set_process(false)
	game.illustration.set_process(false)
	game.model.customers.clear()
	game.model.items.clear()
	game.model.built_walls.clear()
	game.model.revision+=1
	game.model.operating_open=false
	game.paused=false
	var worker=game.worker("cleaner")
	var cell=Vector2i(6,5)
	var id=game.floor_tasks.spawn(cell,"banana",1,3)
	if not game.floor_tasks.messes.has(id) or worker.is_empty():
		game.free()
		return {}
	var entry=game.floor_tasks.messes[id]
	entry.floor_work_cell=cell+side
	worker.pos=game.model.cell_center(cell+side)
	var ink=Ink.new()
	ink.game=game
	ink.origin=Vector2.ZERO
	Mess.draw(ink,entry)
	var report={"peel":ink.shapes,"frames":[]}
	var actor=Character.new()
	var index=game.staff_states.find(worker)
	var key="staff_%s"%index
	for tick in range(600):
		game.advance(STEP)
		if not game.floor_tasks.messes.has(id):
			report.removed=tick
			break
		if worker.art_action!="sweeping":continue
		game.illustration.update_motion(STEP)
		var facing=game.illustration.character_facings[key]
		var flip=Vector2(facing.mirror,1)
		var back=facing.back
		# Reconstruct the character-local contact from the rendered stance.
		# The assertion compares submitted fills, before pixel occlusion.
		var at=game.illustration._render_position(key,worker.pos)
		var origin=ink.iso(at.x,at.y)
		var ground=ink.iso(worker.art_target.x,worker.art_target.y)-origin
		var settings={
			"role":"cleaner","action":worker.art_action,"progress":worker.art_phase,
			"reach":ground*flip-Vector2(3,-3),"mirror":flip.x,
			"reach_overlay":true,"hide_reach":true,
		}
		var pose=actor.draw(ink,Vector2.ZERO,posmod(index,3),back,false,0.,true,false,settings)
		ink.shapes=[]
		ink._draw_floor_tools(pose.body,pose.cleaning_pose,"sweeping","none")
		var brush=[]
		for point in ink.shapes[0] if ink.shapes.size()==1 else []:
			var p=origin+Vector2(point[0],point[1])*flip
			brush.append([p.x,p.y])
		report.frames.append({"tick":tick,"phase":worker.art_phase,"back":back,
			"mirror":flip.x,"owner":entry.trash_owner,"brush":brush})
	ink.shapes=[]
	Mess.draw(ink,entry)
	report.after=ink.shapes
	report.completed=game.floor_tasks.completed
	report.owner=entry.trash_owner
	ink.free()
	game.free()
	return report
