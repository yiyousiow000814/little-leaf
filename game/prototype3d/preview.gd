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
    var args=OS.get_cmdline_user_args()
    var cooking=args.has("--cooking")
    var inspect=args.has("--inspect-stove")
    var detail=args.has('--service-details')
    var probe=args.has("--probe")
    var capture=args.has("--record")
    var bench=args.has("--bench")
    var dest=OS.get_environment("CAFE_OUT")
    if dest!="":DirAccess.make_dir_recursive_absolute(dest)
    if not args.has("--original"):
        root.disable_3d=false
        root.msaa_3d=Viewport.MSAA_4X
        var stage=preload("res://prototype3d/cafe.gd").new()
        root.add_child(stage)
        g.illustration.shared_stage=stage
    Engine.max_fps=0 if probe or capture or bench else 30
    for j in 8:await process_frame
    var art=g.illustration
    art.zoom=3.85 if cooking else 1.58
    art.pan_offset=Vector2.ZERO
    art.update_projection(false)
    if cooking:art.pan_offset+=Vector2(640,552)-art.iso(8.5,1.95)
    else:art.pan_offset+=Vector2(640,472)-art.iso(5.8,4.45)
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
    var tour=args.has("--tour")
    var trace=FileAccess.open(dest+"/service.csv",FileAccess.WRITE) if dest!="" else null
    var prev=""
    var end=-1
    var times=[]
    var start=Time.get_ticks_usec()
    for i in 7200:
        g.model._arrival_elapsed=0
        g._process(1.0/30)
        var state="outside" if g.model.customers.is_empty() else g.model.customers[0].phase
        for staff in g.staff_states:state+=" "+staff.art_action
        if trace:
            var row=[i]
            if not g.model.customers.is_empty():
                var c=g.model.customers[0]
                row.append_array([c.phase,c.x,c.z])
            else:row.append_array(["outside",0,0])
            for staff in g.staff_states:row.append_array([staff.role,staff.art_action,staff.pos.x,staff.pos.y])
            trace.store_csv_line(PackedStringArray(row))
        if detail and art.shared_stage!=null:
            var eye=art.shared_stage
            eye.zoom=3.2
            eye.rise=.8
            eye.focus=Vector2(9.5,1.95) if i<2190 else (Vector2(3.5,3.68) if i<3410 else Vector2(10.5,1.85))
            if i<2190:eye.yaw=-.12
            elif i<3100:eye.yaw=.08
            elif i<3410:eye.yaw=2.25
            else:eye.yaw=lerpf(-.61,.98,smoothstep(3470.,3530.,i))
        elif inspect and art.shared_stage!=null:
            var stove=art.shared_stage
            stove.focus=Vector2(8.5,1.91)
            stove.rise=.86
            stove.zoom=1.08
            stove.yaw=lerpf(1.96,3.38,smoothstep(420.,1170.,i))-1.23*smoothstep(1180.,1710.,i)
        elif tour and art.shared_stage!=null:
            tour_camera(art.shared_stage,i,g.staff_states[1].pos)
        elif not (capture or probe or bench) and art.shared_stage!=null:
            var stage=art.shared_stage
            stage.yaw+=.015*(int(Input.is_key_pressed(KEY_E))-int(Input.is_key_pressed(KEY_Q)))
            stage.zoom=clampf(stage.zoom+.03*(int(Input.is_key_pressed(KEY_W))-int(Input.is_key_pressed(KEY_S))),.8,3.)
            if Input.is_key_pressed(KEY_R):
                stage.zoom=1.
                stage.yaw=0.
        if state!=prev:
            print("STATE ",i," ",state)
            prev=state
        if g.dishwashing.completed>0 and end<0:end=i+42
        if cooking and i==1889:end=i
        var samples=[0,380,415,476,586,590,598,603,616,1750,1760,1766,1771,1774,1775,1776,1777,1778,1780,1783,1786,1791,1802,1824,1836,1841,1851]
        var detail_frame=detail and ((i>=2010 and i<2190) or (i>=2220 and i<2340) or (i>=3230 and i<3290) or (i>=3405 and i<4080))
        # Run every presentation frame. Skipping draws changes the smoothed
        # employee position even with the same simulation trace.
        if probe and i%5!=0 and i!=end and not (cooking and i in samples):continue
        await RenderingServer.frame_post_draw
        var now=Time.get_ticks_usec()
        times.append((now-start)/1000.)
        start=now
        if detail_frame or (cooking and probe and i in samples) or (capture and not detail and (not tour or (i>=415 and i<=785) or (i>=1810 and i<=2420) or (i>=2540 and i<=2800) or (i>=3220 and i<=3700))) or (probe and i in [60,160,235,280,330,500,1000,1620,1775,1830,1910,1980,2050,2110,2150,2200,2300,2400,2600,3145,3245,3300,3450,3520,3660,3800,3950,4070,4116]):
            if root.get_texture().get_image().save_jpg(dest+"/%05d.jpg"%i,.96)!=OK:
                quit(4)
                return
        if i==end or (args.has("--short") and i>=510):break
        await process_frame
    if trace:trace.close()
    times.sort()
    print("WASHED ",g.dishwashing.completed," frames ",times.size()," median, p95, max ms ",times[times.size()/2]," ",times[int(times.size()*.95)]," ",times.back())
    # Release offscreen viewports after the final capture has been consumed.
    g.queue_free()
    await process_frame
    await process_frame
    quit(0 if end>0 or args.has("--short") else 3)


func tour_camera(stage,i,waiter):
    stage.rise=.92
    stage.zoom=2.14
    if i<1810:
        stage.focus=Vector2(8.5,1.84)
        stage.yaw=lerpf(2.06,3.45,smoothstep(415.,785.,i))
    elif i<1970:
        stage.focus=Vector2(8.5,1.5).lerp(waiter,smoothstep(1830.,1852.,i)).lerp(Vector2(3.5,3.5),smoothstep(1890.,1918.,i))
        stage.yaw=2.22
        stage.zoom=1.78
    elif i<2210:
        stage.focus=Vector2(9.5,1.67)
        stage.yaw=lerpf(.13,-.19,smoothstep(1970.,2210.,i))
    elif i<3220:
        stage.focus=Vector2(3.5,3.87)
        stage.yaw=lerpf(3.34,1.89,smoothstep(2220.,2800.,i))
        stage.zoom=2.3
    else:
        stage.focus=Vector2(3.5,3.55).lerp(waiter,smoothstep(3260.,3300.,i)).lerp(Vector2(10.5,1.81),smoothstep(3410.,3444.,i))
        stage.yaw=lerpf(2.3,2.05,smoothstep(3240.,3690.,i))
        stage.zoom=1.75
