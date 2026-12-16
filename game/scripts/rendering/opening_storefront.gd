extends RefCounted
## A leaf crosses the lens between the title sky and the live room.
const LEAF = preload("res://assets/effects/opening_leaf.png")
const CLOSE = preload("res://assets/effects/leaf_close.png")
const CUT = 4.22
const END = 5.14


# Wind carries the blade into a single bank. Keep the same position,
# angle and projected velocity through the atlas-to-near handoff.
const RELEASE = 1.25
const NEAR = 2.88
const TURN = 3.07

func pass_pose(view: Vector2,time: float,stem = null) -> Transform2D:
	var dt = time-CUT
	var fly = clampf((time-RELEASE)/(TURN-RELEASE),0,1)
	var start = Vector2(.72,.61) if stem == null else stem/view
	var turn = Vector2(.225,.423)
	var center: Vector2
	if time<TURN:
		center = start.bezier_interpolate(Vector2(.64,.80),Vector2(.225,.595),turn,fly)
	else:
		var u = (time-TURN)/(CUT-TURN)
		# Extrapolate past the lens in the same direction.
		center = turn.bezier_interpolate(Vector2(.225,.423-.172*(CUT-TURN)/(TURN-RELEASE)),Vector2(.273,.195),Vector2(.5,.5),minf(1,u))
		if dt>0: center += Vector2(.681,.915)*dt/(CUT-TURN)+Vector2(.41,.92)*dt*dt
	var bank = smoothstep(RELEASE,TURN,time)
	var angle = -.38+.39*sin(2*PI*fly-.42)*(1-bank)+.49*sin(PI*bank)
	angle += .19*sin(PI*(CUT-time)/(CUT-TURN))*smoothstep(2.42,3.29,time)
	var initial = minf(view.x*.084,view.y*.092)
	var diameter = maxf(view.x*2.87,view.y*4.48)
	var depth = pow(smoothstep(RELEASE,CUT,time),2.05)
	var span = initial*pow(diameter/initial,depth)/(1+2.9*maxf(dt,0)*maxf(dt,0))
	# Gentle foreshortening as the blade rolls. At the cut it is broadside.
	var roll = .49*sin(PI*dt/.93)*smoothstep(NEAR,3.48,time)
	var axes = Vector2(span,span*cos(roll))
	var pivot = center*view+Vector2(0,.095*axes.y).rotated(angle)
	return Transform2D(angle,axes,0,pivot)

func focus_amount(time: float) -> float:
	return smoothstep(3.48,CUT,time)*(1.0-smoothstep(CUT,5.03,time))

func make_sprite(trial: bool) -> Sprite2D:
	var blade = Sprite2D.new()
	blade.texture = CLOSE
	blade.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	blade.hide()
	if trial:
		var shader = Shader.new()
		shader.code = """
shader_type canvas_item;
render_mode unshaded;
uniform float radius;
void fragment() {
	// Sample only the leaf mip chain. No readback or full-screen filter.
	float lod = log2(max(1.0,radius*1.65));
	vec2 d = TEXTURE_PIXEL_SIZE * radius;
	vec2 a = d*vec2(0.78,0.32);
	vec2 b = d*vec2(-0.32,0.78);
	vec4 soft = textureLod(TEXTURE,UV,lod)*0.32;
	soft += (textureLod(TEXTURE,UV+a,lod)+textureLod(TEXTURE,UV-a,lod)
		+textureLod(TEXTURE,UV+b,lod)+textureLod(TEXTURE,UV-b,lod))*0.17;
	COLOR = mix(texture(TEXTURE,UV),soft,smoothstep(0.0,1.0,radius));
}
"""
		var mat = ShaderMaterial.new()
		mat.shader = shader
		blade.material = mat
	return blade

func place_sprite(blade: Sprite2D,view:Vector2,time:float):
	blade.visible = time>=NEAR and time<END
	if not blade.visible:return
	var flight = pass_pose(view,time)
	var width = float(CLOSE.get_width())
	blade.transform = flight*Transform2D(0,Vector2.ONE/width,0,Vector2.ZERO)
	if blade.material != null:
		var pixels = minf(view.x,view.y)*.008*focus_amount(time)
		blade.material.set_shader_parameter("radius",pixels*width/maxf(flight.x.length(),1.0))

func draw_leaf(canvas,view:Vector2,time:float,stem:Vector2):
	var flight = pass_pose(view,time,stem)
	canvas.draw_set_transform_matrix(flight)
	var dest = Rect2(-.5,-.5,1,1)
	var t = clampf((time-RELEASE)/(NEAR-RELEASE),0,1)
	var pose = roundi(14+12*sin(TAU*t-.5)*(1-smoothstep(.38,.96,t)))
	var tile = Vector2(pose%6,floori(pose/6.0))*128
	var alpha = smoothstep(0,.14,t)
	canvas.draw_texture_rect_region(LEAF,dest,Rect2(tile,Vector2(128,128)),Color(1,1,1,alpha))
	canvas.draw_set_transform_matrix(Transform2D.IDENTITY)
