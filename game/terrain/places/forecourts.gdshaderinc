// Exact openings in the connected terrain beneath the new stone stairs.
// The stair rim overlaps each cut. Keep the soil under the walls and street.
bool court_cut(vec2 relative, vec2 right, vec3 half_depth_reach) {
    vec2 q=vec2(dot(relative,right),dot(relative,vec2(-right.y,right.x)));
    return q.y>-.03 && ( (abs(q.x)<half_depth_reach.x && q.y<half_depth_reach.y)
        || (abs(q.x)<.87 && q.y<half_depth_reach.z) );
}

bool leaf_stairs(vec2 loc) {
    if(all(lessThan(abs(loc-vec2(9360.,7108.9)),vec2(4.99,7.99))))return true;
    if(loc.x>=9364.98 && loc.x<9367.095 && abs(loc.y-7108.9)<1.405)return true;
    if(any(greaterThan(abs(loc-vec2(9300.,7160.)),vec2(270.,230.))))return false;
    return court_cut(loc-vec2(9556.04,7367.43),vec2(-.9942,-.1078),vec3(2.46,2.48,4.89))
        || court_cut(loc-vec2(9519.59,7278.91),vec2(-.9952,-.0978),vec3(2.46,2.48,4.73))
        || court_cut(loc-vec2(9055.9166,6960.3266),vec2(-.7377,.6752),vec3(1.,1.58,3.73));
}
