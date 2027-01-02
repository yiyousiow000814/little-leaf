shader_type spatial;
render_mode cull_disabled, specular_disabled;
#include "res://terrain/places/mai_sun.gdshaderinc"
#include "res://town/relative.gdshaderinc"
#define DD_SWITCH
#include "res://terrain/places/day.gdshaderinc"

// Source paint, including the actual openings. No procedural facade grid.
varying vec3 paint;

void vertex() {
	paint = COLOR.rgb;
	if (!OUTPUT_IS_SRGB) {
		paint = mix(paint / 12.92, pow((paint + .055) / 1.055, vec3(2.4)), step(vec3(.04045), paint));
	}
	POSITION = relative_clip(VERTEX, MODEL_MATRIX, INV_VIEW_MATRIX, VIEW_MATRIX, PROJECTION_MATRIX);
}

void fragment() {
	// The two-sided architecture contains mixed winding. Match the near shell.
	vec3 n = normalize(cross(dFdx(VERTEX), dFdy(VERTEX)));
	NORMAL = dot(n, VIEW) < 0. ? -n : n;
	ALBEDO = paint * vec3(.565, .565, .575);
	if(leaf_town>0.){
        vec3 a,b;
        vec3 rgb=OUTPUT_IS_SRGB?paint:lin_hex(paint);
        mai_pair(rgb*255.,rgb*vec3(176.,181.,211.),rgb*vec3(81.,99.,148.),1.,a,b);
        ALBEDO=mix(ALBEDO,a,leaf_town*(1.-mai_cycle.y));
        EMISSION=b*leaf_town;
    }
    ROUGHNESS = .92;
    DD_FINISH(OUTPUT_IS_SRGB?hex_lin(paint):paint,normalize(mat3(INV_VIEW_MATRIX)*NORMAL),1.,vec3(0.))
}
#ifdef DD_LIT
void light(){DD_LIGHT(dd_burley(NORMAL,LIGHT,VIEW,ROUGHNESS)*ATTENUATION*LIGHT_COLOR/PI)}
#endif
