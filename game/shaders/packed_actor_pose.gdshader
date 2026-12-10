shader_type canvas_item;

uniform sampler2D pose_table : filter_nearest, repeat_disable;
uniform int pose_offset = 0;

vec2 read_pose(int address) {
	return texelFetch(pose_table, ivec2(address & 1023, address >> 10), 0).rg;
}

void vertex() {
	int address = pose_offset + int(CUSTOM0.x);
	vec2 origin = read_pose(address);
	vec2 axis = read_pose(address + 1);
	if (CUSTOM0.y > 1.5) {
		UV += read_pose(address + 2);
	} else if (CUSTOM0.y > 0.5) {
		VERTEX.x += read_pose(address + 2).x;
	}
	VERTEX = origin + axis * VERTEX.x + vec2(-axis.y, axis.x) * VERTEX.y;
}
