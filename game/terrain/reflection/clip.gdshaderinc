global uniform float leaf_water_height;

bool water_cut(uint layers, float world_y) {
    return layers == 16384u && world_y < leaf_water_height;
}
