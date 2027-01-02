shader_type spatial;
#ifdef PANE
render_mode cull_disabled, diffuse_burley;
#else
render_mode cull_disabled, diffuse_burley, specular_disabled;
#endif
#include "res://terrain/places/mai_sun.gdshaderinc"
#include "res://town/relative.gdshaderinc"
#if !defined(PANE) && !defined(TUNNEL_ROAD) && !defined(B20_RECEIVER)
#define DD_ON
#define DD_SWITCH
#include "res://terrain/places/day.gdshaderinc"
#endif
#ifndef PANE
#include "res://town/surface_life.gdshaderinc"
#include "res://kit/thunder/wet.gdshaderinc"
uniform bool storm_windows=false;
varying vec3 place;
varying vec3 facing;
#endif

#ifdef TUNNEL_ROAD
#include "res://terrain/paving/grain.gdshaderinc"
#include "res://terrain/tunnels/light.gdshaderinc"
#endif
uniform vec4 tint : source_color;
uniform float surface_roughness;
uniform vec3 light_color : source_color = vec3(0.0);
uniform float energy = 0.0;
// Warm light sent back by sunlit ground, set with the sun. 0 at night.
uniform float bounce = 0.0;
varying vec4 paint;

void vertex() {
    // Match the sRGB vertex paint on the existing house and glass banks.
    paint = COLOR;
    if (!OUTPUT_IS_SRGB) {
        paint.rgb = mix(COLOR.rgb / 12.92, pow((COLOR.rgb + .055) / 1.055, vec3(2.4)), step(vec3(.04045), COLOR.rgb));
    }
#ifndef PANE
    place = (MODEL_MATRIX * vec4(VERTEX, 1.)).xyz;
    facing = mat3(MODEL_MATRIX) * NORMAL;
#endif
    POSITION = relative_clip(VERTEX, MODEL_MATRIX, INV_VIEW_MATRIX, VIEW_MATRIX, PROJECTION_MATRIX);
}
#ifdef B20_RECEIVER
#include "res://terrain/places/b20_receiver.gdshaderinc"
#endif
void fragment() {
#ifdef B20_RECEIVER
    b20_view0=b20_sample(place,b20_origin0,b20_axis0,mat3(VIEW_MATRIX));
    b20_view1=b20_sample(place,b20_origin1,b20_axis1,mat3(VIEW_MATRIX));
#endif
#ifdef PANE
    ALBEDO = paint.rgb * tint.rgb;
#else
    vec3 color = paint.rgb;
    // Some supplied walls are wound the other way round. The engine then
    // turns a correct normal inward and the sunny side goes black. Light
    // the side that is being looked at, whatever the winding says.
    vec3 seen = normalize(cross(dFdx(VERTEX), dFdy(VERTEX)));
    seen = mat3(INV_VIEW_MATRIX) * (dot(seen, VIEW) < 0. ? -seen : seen);
    vec3 n = dot(facing, facing) < .01 ? seen : normalize(facing);
    if (dot(n, seen) < 0.) n = -n;
    vec3 bent = n;
    surface_life(place, n, length(VERTEX), color, bent);
    ALBEDO = max(color, vec3(0.)) * tint.rgb;
    if(abs(place.x-10700.)<51. && abs(place.z-6867.)<12. && abs(n.y)>.96 && place.y<70.3 && paint.r>.73 && paint.g>.36){
        vec2 q=place.xz-vec2(10705.,6867.);
        float centre=q.y-.005*q.x*q.x;
        if(abs(centre)<6.2 && abs(centre)>3.2 && paint.b<.122)
            ALBEDO=paint.rgb*1.43;
    }
    NORMAL = normalize(mat3(VIEW_MATRIX) * bent);
#endif
    ROUGHNESS = surface_roughness;
    EMISSION = light_color * energy;
#ifndef PANE
    if(leaf_town>0.){
        vec3 a,b;
        vec3 rgb=OUTPUT_IS_SRGB?color:lin_hex(color);
        mai_pair(rgb*255.,rgb*vec3(176.,181.,211.),rgb*vec3(81.,99.,148.),1.,a,b);
        ALBEDO=mix(ALBEDO,a,leaf_town*(1.-mai_cycle.y));
        EMISSION=mix(EMISSION,b+light_color*energy,leaf_town);
    }
#ifdef DD_ON
    DD_FINISH(OUTPUT_IS_SRGB?hex_lin(color):color,n,1.,light_color*energy)
#endif
    if (storm_wet > 0. || storm_amount > 0.) {
        storm_finish(place, n, normalize(CAMERA_POSITION_WORLD - place), false, color.r, ALBEDO, ROUGHNESS);
    }
    if(storm_windows && storm_amount>0.){
        float start=120.+paint.a*56.;
        float lit=smoothstep(start,start+4.,storm_time)*(1.-smoothstep(340.,450.,storm_time));
        EMISSION+=.9*lit*vec3(1.,.638,.289);
    }
    // Walls see the bright street, roofs and roads see the sky.
    EMISSION += (1.-leaf_town)
#ifdef DD_ON
        *(1.-dd_look.x)
#endif
        *ALBEDO * mix(vec3(1., .88, .62) * 3.6, vec3(1., .80, .26) * 1.2, clamp(n.y, 0., 1.)) * bounce
        * mix(2.3, 1., smoothstep(.15, .62, dot(paint.rgb, vec3(.3, .59, .11))));
#ifdef TUNNEL_ROAD
    // The city and rural packs meet inside four bores. Use one road
    // material where they meet, but keep the authored street outside.
    int layer=int(round(UV.x));
    vec3 surface=ALBEDO;
    float noise_amount=pavement_noise(place.xz,1.-smoothstep(12.,68.,length(VERTEX)));
    if(layer==3) surface=pow(vec3(.473,.494,.508)+noise_amount,vec3(2.12));
    if(layer==6) surface=pow(vec3(.863,.818,.721),vec3(2.12));
    if(layer==10) surface=pow(vec3(.972,.961,.874),vec3(2.12));
    // The east approach to Dongwang changes road banks on a ragged
    // triangle edge. Continue the rural asphalt across that edge before
    // blending back to the town's lighter paving.
    if (layer==3 || layer==10) {
        float join=1.-smoothstep(18.,64.,distance(place.xz,vec2(14958.72,6841.77)));
        ALBEDO=mix(ALBEDO,surface,join);
        EMISSION*=1.-join;
        ROUGHNESS=mix(ROUGHNESS,.93,join);
    }
    illuminate(CAMERA_POSITION_WORLD,place,surface,ALBEDO,EMISSION);
#endif
#endif
#ifdef PANE
    ALPHA = paint.a * tint.a;
#endif
}
#if defined(DD_ON) && defined(DD_LIT)
void light(){DD_LIGHT(dd_burley(NORMAL,LIGHT,VIEW,ROUGHNESS)*ATTENUATION*LIGHT_COLOR/PI)}
#endif
