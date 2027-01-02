extends SceneTree

func _initialize():
    call_deferred("capture")

func capture():
    var base = OS.get_environment("STREET_CAMERA")
    var mode = "movie"
    var source = load("res://town/snow.tscn").instantiate()
    root.add_child(source)
    source.preview = true
    var output = base.path_join(mode)
    DirAccess.make_dir_recursive_absolute(output)
    for i in 12: await RenderingServer.frame_post_draw
    for i in 360:
        var u = smoothstep(0., 319., float(i))
        var v = smoothstep(190.,359.,float(i))
        var eye = Vector3(11591,384,2845).lerp(Vector3(11599.15,372.53,2837.85),u)+Vector3(1.38*v,0.,-.34*v)
        var aim = Vector3(11602,371.65,2841).lerp(Vector3(11603.7,371.5,2834.6),u)+Vector3(.31*v,.07*v,0.)
        source.info.shots["Corner"] = [[eye.x,eye.y,eye.z],[aim.x,aim.y,aim.z]]
        source.frame("Corner")
        source.cam.fov = 58.-6.*u
        await RenderingServer.frame_post_draw
        var result = root.get_texture().get_image().save_jpg(output.path_join("%04d.jpg"%i),.974)
        if result!=OK:
            quit(3)
            return
    source.queue_free()
    for i in 3: await process_frame
    quit()
