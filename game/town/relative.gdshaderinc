// First form the difference in metres. Multiplying the view matrix by
// kilometre-scale coordinates before subtracting the eye makes nearby
// silhouettes hop between pixels. Use the current pass origin (also for
// reflections), regardless of whether the mesh is local or map-baked.
vec4 relative_clip(vec3 vertex, mat4 model, mat4 inv_view, mat4 view, mat4 projection) {
    vec3 offset = model[3].xyz - inv_view[3].xyz;
    vec3 delta = offset + mat3(model) * vertex;
    return projection * vec4(mat3(view) * delta, 1.);
}
