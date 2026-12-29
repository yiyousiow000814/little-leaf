extends RefCounted
## SceneTree --script preloads are parsed before the autoload names exist.
## Resolve the same instance at runtime, including in non-Node helpers.
static func current() -> Node:
	return Engine.get_main_loop().root.get_node("Quality")
