shader_type canvas_item;
uniform float inverse_scale = 1.0;

void vertex() {
    VERTEX.y *= inverse_scale;
}
