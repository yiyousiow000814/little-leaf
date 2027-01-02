// Shared across the coast and island/river shader. All radii are in metres.
uniform float storm_amount = 0.;
uniform float storm_time = 0.;
void storm_water(inout vec3 sea, vec2 p, float ds, float t, float horizon, float ridge, float lilt, float rain, float daylight) {
 if(storm_amount>0.){
    float shade=storm_amount*smoothstep(60.,120.,storm_time)*(1.-smoothstep(340.,450.,storm_time));
    vec3 reflection=mix(vec3(.115,.163,.259),vec3(.365,.424,.566),horizon*.51+.52*ridge);
    reflection+=vec3(.06,.08,.09)*smoothstep(.53,.68,lilt);
    sea=mix(sea,reflection*mix(.43,1.,daylight),.9*shade);
    if(ds<60. && rain>0.){
       vec2 cell=p/.44;
       // Shift individual impacts within the cell. Keep the ring inside it.
       vec2 seed=floor(cell);
       vec2 shift=fract(sin(vec2(dot(seed,vec2(11.29,43.73)),dot(seed,vec2(63.92,17.35))))*7123.1);

       float rnd=fract(sin(dot(floor(cell),vec2(57.2,41.8)))*4231.32);
       float age=fract(t*1.72+rnd);
       float r=length(fract(cell)-(.26+.48*shift));
       float ring=1.-smoothstep(.02,.062,abs(r-age*.154));
       sea+=ring*.14*rain*(1.-age)*(1.-smoothstep(22.,60.,ds));
    }
 }
}
