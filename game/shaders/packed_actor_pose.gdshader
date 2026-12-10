shader_type canvas_item;

uniform sampler2D pose_table : filter_nearest, repeat_disable;
uniform int pose_offset = 0;

vec2 read_pose(int address) {
	return texelFetch(pose_table, ivec2(address & 1023, address >> 10), 0).rg;
}

vec2 pan_corner(int corner, vec2 axis) {
	bool inner = corner >= 4;
	int index = corner & 3;
	bool back = index >= 2;
	float width = back ? (inner ? 3.0 : 4.0) : (inner ? 5.0 : 6.0);
	float side = (index == 1 || index == 2) ? 1.0 : -1.0;
	vec2 across = vec2(-axis.y, axis.x) * vec2(1.0, 0.42);
	return axis * (back ? 3.5 : -3.5) + across * (width * side) + vec2(0.0, back ? (inner ? -1.2 : -2.0) : 0.0);
}

vec2 pan_vertex(vec2 code, vec2 axis) {
	int corner = int(code.x);
	vec2 point = pan_corner(corner, axis);
	if (code.y != 0.0) {
		int contour = corner & 4;
		vec2 edge = normalize(pan_corner(contour + ((corner + 1) & 3), axis) - point);
		vec2 previous = normalize(point - pan_corner(contour + ((corner + 3) & 3), axis));
		vec2 bisector = normalize(previous * length(edge) - edge * length(previous));
		float sine = bisector.x * previous.y - bisector.y * previous.x;
		vec2 join = vec2(-edge.y, edge.x);
		if (abs(sine) > 0.00001 && distance(edge, previous) > 0.00001) {
			join = bisector * clamp(1.0 / sine, -3.0, 3.0);
		}
		point += join * code.y;
	}
	return point;
}

void vertex() {
	int address = pose_offset + int(CUSTOM0.x);
	vec2 origin = read_pose(address);
	vec2 axis = read_pose(address + 1);
	if (CUSTOM0.y > 2.5) {
		VERTEX = pan_vertex(VERTEX, read_pose(address + 2));
	} else if (CUSTOM0.y > 1.5) {
		UV += read_pose(address + 2);
	} else if (CUSTOM0.y > 0.5) {
		VERTEX.x += read_pose(address + 2).x;
	}
	VERTEX = origin + axis * VERTEX.x + vec2(-axis.y, axis.x) * VERTEX.y;
}
