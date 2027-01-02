shader_type spatial;
render_mode unshaded, cull_disabled, depth_prepass_alpha;

uniform sampler2D grain : filter_linear_mipmap, repeat_enable;
uniform sampler2D elevation : filter_linear, repeat_disable;
uniform vec4 extent;
uniform float daylight;
uniform float dusk;
uniform float rain;
uniform vec3 sun_dir;
uniform int mode; // terraces / spills / floating motes

varying vec3 place;
varying vec2 wing;
varying float phase;
varying float pulse;
varying vec3 n_world;

void vertex() {
    place = (MODEL_MATRIX * vec4(VERTEX, 1.)).xyz;
    n_world = MODEL_NORMAL_MATRIX * NORMAL;
    if (mode == 2) {
        vec3 anchor = round(place * 2.) * .5;
        wing = sign(place.xy - anchor.xy);
        phase = fract(dot(mod(anchor, vec3(83.)), vec3(.315, .893, .079)));
        float beat = phase * 42. + TIME * (.64 + phase * .71);
        pulse = .5 + .5 * sin(beat);
        anchor += .41 * vec3(sin(beat * .57), .46 * sin(beat * 1.12), cos(beat * .83));
        float dist = distance(anchor, CAMERA_POSITION_WORLD);
        float radius = (.24 + min(.47, dist*.0042)) * (.76 + .6 * COLOR.r);
        vec3 corner = radius * (INV_VIEW_MATRIX[0].xyz * wing.x + INV_VIEW_MATRIX[1].xyz * wing.y);
        VERTEX = (inverse(MODEL_MATRIX) * vec4(anchor + corner, 1.)).xyz;
    }
}

void fragment() {
    float night = 1. - smoothstep(.09, .89, daylight);
    float fading_pool = mix(.47, 1., smoothstep(91.1, 92.9, place.y));
    vec2 p = place.xz;
    if (mode == 2) {
        float r = length(wing);
        float core = 1. - smoothstep(.026,.151,r);
        float halo = pow(max(1.-r,0.),3.);
        float intensity = (.3 + .7 * pulse) * (.06 + .94 * night) * fading_pool;
        vec3 light = mix(vec3(.12,1.26,1.12),vec3(.86,1.15,.34),smoothstep(.62,.86,phase));
        ALBEDO = mix(light,vec3(2.7,3.1,2.9),core);
        ALPHA = (core + .62 * halo) * intensity;
    } else if (mode == 3) {
        // Reflected light lifts the underside of each overhang. Streaks follow
        // the horizontal grain and stay anchored to the root during camera pans.
        vec2 uv = vec2((p.x+p.y*.54)*.009, place.y*.076);
        float knot = texture(grain,p*.011).r;
        float fibre = texture(grain,uv+vec2(.0,knot*.018)).r;
        float cut = smoothstep(.21,.31,fibre);
        vec3 normal = normalize(n_world);
        float top = max(normal.y, .0);
        float sheen = pow(1.-abs(dot(normalize(CAMERA_POSITION_WORLD-place),normal)),3.);
        vec3 tone = pow(COLOR.rgb,vec3(2.15)) * (.72+.48*cut);
        vec3 bounce = vec3(.008,.035,.043)*(.39+.61*knot)*(1.-top);
        float mossfestoon=smoothstep(.56,.68,.47*knot+.53*texture(grain,p*.034).r+.24*(fibre-.43));
        tone=mix(tone,vec3(.128,.256,.079)*(.76+fibre*.41),mossfestoon*.87);
        vec3 wood = tone * mix(vec3(.18,.21,.28),vec3(.79,.84,.72),daylight);
        ALBEDO = wood + bounce + vec3(.018,.044,.041)*sheen;
        ALPHA = 1.;
    } else if (mode == 1) {
        // Narrow rivulets crest a grooved root and accelerate down each face.
        vec2 uv = vec2(dot(p,vec2(.043,.071)),place.y*.014);
        float thread = texture(grain,uv + vec2(.0,.019)*TIME).r;
        float foam = smoothstep(.17,.85,thread);
        float band = sin(place.y*6. + TIME*8. + thread*3.)*.5+.5;
        vec3 light = mix(vec3(.121,.38,.42),vec3(.44,.78,.69),foam*.74+.26*band);
        ALBEDO = light * mix(.34*fading_pool,1.0,daylight);
        ALPHA = 1.;
    } else {
        // The top face remains flat. Two currents move through the reflected
        // canopy at different speeds, breaking thin highlights into crescents.
        vec2 wind = vec2(.0017,-.0008) * TIME;
        float fleck = texture(grain,p*.008+wind*.24).r;
        float broad = texture(grain,p*.0017+fleck*.004-wind*.09).r;
        vec2 ripple_uv = p*vec2(.012,.036)+wind+fleck*.024;
        float ripple = texture(grain,ripple_uv).r;
        float wake = texture(grain,p.yx*vec2(.027,.005)-wind*.82+ripple*.013).r;
        float shine = smoothstep(.55,.71,wake) * smoothstep(.54,.67,ripple);
        float stripe = 1.-smoothstep(.004,.039,abs(ripple - .56));
        float caustic = stripe * smoothstep(.43,.56,wake);
        vec3 eye = normalize(CAMERA_POSITION_WORLD-place);
        float edge = pow(1.-abs(eye.y),3.);
        float depth = place.y-texture(elevation,(p-extent.xy+.5)/(extent.zw+1.)).r;
        float shelf = 1.-smoothstep(.13,1.76,depth+.51*(fleck-.5));
        float sap = smoothstep(.14,.91, .68*broad+.32*fleck);
        vec3 sky = mix(vec3(.08,.28,.27),vec3(.22,.68,.51),sap);
        vec3 bed = mix(vec3(.049,.265,.275),vec3(.085,.425,.368),sap);
        vec3 lit = mix(bed,sky,.13+.65*edge) + shelf*vec3(.095,.135,.088);
        vec3 glow = mix(vec3(.009,.064,.099),vec3(.034,.295,.268),sap);
        glow += vec3(.015,.16,.13) * shelf;
        float horizon = pow(max(dot(reflect(-eye,vec3(0.,1.,0.)),sun_dir),0.),8.);
        vec3 tone = mix(lit,glow*fading_pool,night * smoothstep(.32,.57,COLOR.g));
        tone += vec3(.27,.66,.59)*(.27*shine+.13*caustic+.12*edge) * (1.-.5*night);
        tone += vec3(.45,.22,.1)*dusk*horizon*(.43+shine)*(1.-rain);
        float coast = 1.-smoothstep(.018,.052,abs(depth-.21+fleck*.09));
        ALBEDO = tone + vec3(.29,.56,.51)*coast*fading_pool;
        ALPHA = 1.;
    }
}
