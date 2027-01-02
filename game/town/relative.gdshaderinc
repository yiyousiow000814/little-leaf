global uniform vec3 leaf_eye_base;
global uniform vec3 leaf_eye_residual;
// First form the difference in metres. Multiplying the view matrix by
// kilometre-scale coordinates before subtracting the eye makes nearby
// silhouettes hop between pixels. Use the current pass origin (also for
// reflections), regardless of whether the mesh is local or map-baked.
vec4 relative_clip(vec3 vertex, mat4 model, mat4 inv_view, mat4 view, mat4 projection) {
    // Keep reflection, light and other viewport origins independent.
    bool primary = distance(leaf_eye_base, inv_view[3].xyz) < 0.04;
    vec3 offset = model[3].xyz - (primary ? leaf_eye_base : inv_view[3].xyz);
    vec3 delta = offset + mat3(model) * vertex;
    return projection * vec4(mat3(view) * (primary ? delta - leaf_eye_residual : delta), 1.);
}
