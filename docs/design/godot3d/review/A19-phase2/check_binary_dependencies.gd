extends SceneTree
# Read-only binary resource-header witness. No ResourceLoader.load, import or activation.
# Example: godot --headless --path game --script /path/to/check_binary_dependencies.gd -- res://relative/file.res ...
func _initialize() -> void:
    for p in OS.get_cmdline_user_args():
        var deps = ResourceLoader.get_dependencies(p)
        print("A19_DEP ", JSON.stringify([p, Array(deps)]))
    quit(0)
