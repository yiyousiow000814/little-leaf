shader_type spatial;
uniform float glow=0.;
varying vec3 local;
varying vec3 gaze;
void vertex(){ local=VERTEX; gaze=(vec4(-MODELVIEW_MATRIX[3].xyz,0.)*MODELVIEW_MATRIX).xyz; }
void fragment(){
 // An inner curtain sits behind the pane. Parallax is evaluated in frame space.

 vec2 p=local.xy-.14*gaze.xy/max(abs(gaze.z),.35);
 float drape=smoothstep(.395,.432,abs(p.x)+.29*pow(abs(p.y-.53),1.53));
 float pleat=.68+.21*cos(p.x*61.-p.y*p.y*5.)+.103*sin(p.x*104.);
 float bounce=1.-smoothstep(.1,.95,length((p-vec2(-.12,.71))*vec2(1.,.79)));
 float light=smoothstep(.06,.95,local.y);
 vec3 sky=mix(vec3(.028,.089,.101),vec3(.175,.331,.441),light);
 sky+=.043*smoothstep(.39,.44,p.y-.32*p.x)*(1.-smoothstep(.46,.51,p.y-.32*p.x));
 ALBEDO=mix(sky,vec3(.422,.321,.221)*pleat,drape)*(1.-glow*.86);
 EMISSION=glow*mix(vec3(1.18,.574,.152)*(.52+.54*bounce),vec3(.97,.382,.112)*pleat,drape);
 ROUGHNESS=.28;
 SPECULAR=.31;
}
