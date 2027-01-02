extends RefCounted
## Keep the original broad branches and bridge collision surfaces fixed.
## The leaf length is in COLOR.g, with a zero at the stem.
static func adapt(code:String)->String:
	return code.replace("void vertex(){", '#include "res://kit/breeze.gdshaderinc"\nvoid vertex(){').replace(
		"norm=MODEL_NORMAL_MATRIX*NORMAL;", """norm=MODEL_NORMAL_MATRIX*NORMAL;
 if(mode==6||mode==8){
   float tip=mode==6 ? .055*smoothstep(.0,1.,COLOR.g) : .022;
   vec2 drift=breeze_plant(world,MAIN_CAM_INV_VIEW_MATRIX[3].xyz,2.)*tip;
   VERTEX+=inverse(mat3(MODEL_MATRIX))*vec3(drift.x,0.,drift.y);
 }""")
