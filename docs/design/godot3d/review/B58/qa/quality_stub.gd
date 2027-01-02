extends Node
# Isolated test only. Exact current renderer-specific visibility logic is not
# needed to exercise mesh loading or collision pose; this stub sets the passed range.
func distance(node, _quality, near, far):
	node.visibility_range_begin=near
	node.visibility_range_end=far
