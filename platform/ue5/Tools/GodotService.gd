extends SceneTree
class ReviewCafe extends "res://scripts/main.gd":
    func _load_startup():
        save_writes_suppressed=true
        fresh_start=false
        model.reset_new()
        paused=true
    func _save():return true
    func _setup_music():pass
    func _music_tick(_delta:float):pass
    func _switch_music(_state:String,_after_save:=false):pass
func _initialize():
    call_deferred("record")
func record():
    seed(7431)
    root.size=Vector2i(1280,800)
    var g=ReviewCafe.new()
    root.add_child(g)
    g.set_process(false)
    for j in 8:await process_frame
    var art=g.illustration
    art.zoom=1.58
    art.pan_offset=Vector2.ZERO
    art.update_projection(false)
    art.pan_offset+=Vector2(640,472)-art.iso(5.8,4.45)
    art.update_projection(false)
    g.paused=false
    if not g.model.set_operating_open(true):
        print(g.model.opening_readiness_error())
        quit(2)
        return
    g.model.first_guest_pending=true
    g.model.first_guest_start=Vector2(g.model.ARRIVAL_LANE_X,10.8)
    g.model._spawn_walkers(1)
    print("GUEST ",g.model.customers.size()," STAFF ",g.staff_states.size())
    var path=OS.get_cmdline_user_args()[-1]+"/"
    var detail=FileAccess.open(path+"service.csv",FileAccess.WRITE)
    var close=OS.get_cmdline_user_args().has("--details")
    # Each shot keeps the simulation and animation running continuously.
    var cameras={
        485:[8.5,1.66,412.,85.],1855:[3.5,3.6,354.,72.],
        1980:[9.5,1.86,330.,75.],2220:[3.5,3.6,354.,72.],
        3110:[6.45,4.5,432.,88.],3234:[3.61,3.5,391.,78.],
        3290:[6.60,4.5,410.,85.],3546:[10.5,1.68,355.,79.]
    }
    var prev=""
    var end=-1
    for i in 7200:
        if close and cameras.has(i):
            var c=cameras[i]
            art.zoom=1.58*1090./c[2]
            art.pan_offset=Vector2.ZERO
            art.update_projection(false)
            art.pan_offset+=Vector2(640,400+1280.*c[3]*sqrt(.75)/c[2])-art.iso(c[0],c[1])
            art.update_projection(false)
            print("DETAIL ",i," ",art.zoom," ",art.furniture_art.get_script().resource_path)
        g.model._arrival_elapsed=0
        g._process(1.0/30)
        var phase="outside"
        var row=[i]
        if not g.model.customers.is_empty():
            var c=g.model.customers[0]
            phase=c.phase
            row.append_array([phase,c.x,c.z])
        else:row.append_array([phase,0,0])
        var state=phase
        for staff in g.staff_states:
            state+=" "+staff.role+":"+staff.art_action
            row.append_array([staff.role,staff.art_action,staff.pos.x,staff.pos.y])
        detail.store_csv_line(PackedStringArray(row))
        if state!=prev:
            print("STATE ",i," ",state)
            prev=state
            detail.flush()
        if g.dishwashing.completed>0 and end<0:end=i+42
        await RenderingServer.frame_post_draw
        var img=root.get_texture().get_image()
        if img.save_jpg(path+"Godot-%05d.jpg"%i,.96)!=OK:quit(4);return
        if i==end:break
        await process_frame
    detail.close()
    print("WASHED ",g.dishwashing.completed)
    quit(0 if end>0 else 3)
