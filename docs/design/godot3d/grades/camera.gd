extends SceneTree

func _initialize():
    call_deferred("capture")

func capture():
    var base = OS.get_environment("STREET_CAMERA")
    var mode = OS.get_environment("STREET_STATE")
    var source
    if mode == "before":
        # Redirect only the baked data directory for the previous geometry.
        var copy = GDScript.new()
        var body = FileAccess.get_file_as_string("res://town/district.gd")
        copy.source_code = body.replace('folder="res://town/"+district+"/"', 'folder=OS.get_environment("STREET_CAMERA")+"/snow/"')
        if copy.reload()!=OK:
            quit(2)
            return
        source = copy.new()
        source.district = "snow"
    else:
        source = load("res://town/snow.tscn").instantiate()
    root.add_child(source)
    source.preview = true
    var output = base.path_join(mode)
    DirAccess.make_dir_recursive_absolute(output)
    var targets = JSON.parse_string(FileAccess.get_file_as_string(base.path_join("poses_"+mode+".json")))
    for i in 12: await RenderingServer.frame_post_draw
    for label in targets:
        var pose = targets[label]
        source.info.shots[label] = [pose[0],pose[1]]
        source.frame(label)
        source.cam.fov = pose[2]
        for i in 10: await RenderingServer.frame_post_draw
        var result = root.get_texture().get_image().save_jpg(output.path_join(label+".jpg"),.976)
        if result!=OK:
            quit(3)
            return
        print("captured ",label)
    source.queue_free()
    for i in 3: await process_frame
    quit()
