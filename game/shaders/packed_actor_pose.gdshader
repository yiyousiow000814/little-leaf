shader_type canvas_item;

uniform sampler2D pose_table : filter_nearest, repeat_disable;

void vertex() {
	if (VERTEX.x < -65536.0) {
		int address = int(-VERTEX.x - 65537.0);
		VERTEX = texelFetch(pose_table, ivec2(address & 1023, address >> 10), 0).rg;
	}
}
