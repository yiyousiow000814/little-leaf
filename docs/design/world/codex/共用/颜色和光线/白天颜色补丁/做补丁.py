# 从 765 的原文件做出 A11 补丁：python3 make.py <原 game> <输出 game>
import sys,os,re
S,O=sys.argv[1:3]
def rd(f):return open(f'{S}/{f}').read()
def wr(f,s):
    os.makedirs(os.path.dirname(f'{O}/{f}'),exist_ok=True);open(f'{O}/{f}','w').write(s)
def rep(s,a,b,n=1):
    assert s.count(a)==n,(a[:60],s.count(a));return s.replace(a,b)
INC='#include "res://terrain/places/day.gdshaderinc"\n'
LAM='clamp(dot(NORMAL,LIGHT),0.,1.)*ATTENUATION*LIGHT_COLOR/PI'
BUR='dd_burley(NORMAL,LIGHT,VIEW,ROUGHNESS)*ATTENUATION*LIGHT_COLOR/PI'
# 换掉最后一个 }，前面加一行
def tail(s,line,light=None):
    i=s.rindex('}');s=s[:i]+line+'\n}\n'
    return s+(light or '')
f='town/shell.gdshader';s=rd(f)
s=rep(s,'#include "res://town/relative.gdshaderinc"\n','#include "res://town/relative.gdshaderinc"\n#if !defined(PANE) && !defined(TUNNEL_ROAD) && !defined(B20_RECEIVER)\n#define DD_ON\n'+INC+'#endif\n')
s=rep(s,'    if (storm_wet > 0. || storm_amount > 0.) {','#ifdef DD_ON\n    DD_FINISH(OUTPUT_IS_SRGB?hex_lin(color):color,n,1.,light_color*energy)\n#endif\n    if (storm_wet > 0. || storm_amount > 0.) {')
s=rep(s,'    EMISSION += (1.-leaf_town)*ALBEDO *','    EMISSION += (1.-leaf_town)\n#ifdef DD_ON\n        *(1.-dd_look.x)\n#endif\n        *ALBEDO *')
s=s.rstrip()+'\n#ifdef DD_ON\nvoid light(){DD_LIGHT('+BUR+')}\n#endif\n';wr(f,s)
f='terrain/places/distant.gdshader';s=rd(f)
s=rep(s,'#include "res://town/relative.gdshaderinc"\n','#include "res://town/relative.gdshaderinc"\n'+INC)
s=tail(s,'    DD_FINISH(OUTPUT_IS_SRGB?hex_lin(paint):paint,normalize(mat3(INV_VIEW_MATRIX)*NORMAL),1.,vec3(0.))','void light(){DD_LIGHT('+BUR+')}\n');wr(f,s)
f='terrain/places/street_stone.gdshader';s=rd(f)
i=s.index('varying');s=s[:i]+INC+s[i:]
s=rep(s,' if(storm_wet>0. || storm_amount>0.)storm_finish(',' DD_FINISH(hex_lin(rgb),n,1.,vec3(0.))\n if(storm_wet>0. || storm_amount>0.)storm_finish(')
s=s.rstrip()+'\nvoid light(){DD_LIGHT('+BUR+')}\n';wr(f,s)
for f in('terrain/places/ferry_finish.gdshader','terrain/places/lake_board.gdshader','terrain/places/bridge_tea.gdshader'):
    s=rd(f);s=rep(s,'#include "res://town/relative.gdshaderinc"\n','#include "res://town/relative.gdshaderinc"\n#include "res://look/palette.gdshaderinc"\n'+INC)
    i=s.index('void light(){');body=s[i:];s=s[:i].rstrip()
    c='ochre' if 'bridge_tea' in f else 'hue/255.'
    s=tail(s,f' DD_FINISH(pow({c},vec3(2.2)),normalize(face),1.,vec3(0.))')
    m=re.search(r'if\(LIGHT_IS_DIRECTIONAL\)\{\s*(float sun=[^;]*;)\s*DIFFUSE_LIGHT\+=(.*?);\s*\}else DIFFUSE_LIGHT\+=(.*?);',body,re.S);assert m,f
    s+='void light(){\n '+m[1]+'\n DD_LIGHT((LIGHT_IS_DIRECTIONAL?'+m[2]+':'+m[3]+'))\n}\n';wr(f,s)
f='terrain/hand/snowgate.gdshader';s=rd(f)
i=s.index('varying');s=s[:i]+'#ifndef MAI_COLOUR\n'+INC+'#endif\n'+s[i:]
a='		EMISSION=shade*leaf_town;\n	}\n';s=rep(s,a,a+'	DD_FINISH(col,n,1.,vec3(0.))\n')
s=s.rstrip()+'\n#if !defined(MAI_COLOUR) && !defined(MAI_LIGHT)\nvoid light(){DD_LIGHT('+BUR+')}\n#endif\n';wr(f,s)
f='terrain/hand/lime.gdshader';s=rd(f)
i=s.index('varying');s=s[:i]+INC+s[i:]
s=tail(s,'	DD_FINISH(hex_lin(COLOR.rgb)*l*(k==9||k==12?vec3(1.):mix(vec3(.71,.73,.81),vec3(1.),smoothstep(.0,.22,UV2.y))),n,1.,vec3(0.))','void light(){DD_LIGHT('+BUR+')}\n');wr(f,s)
f='town/station/shaders/light.gdshaderinc';s=rd(f)
s=rep(s,'#include "res://town/relative.gdshaderinc"\n','#include "res://town/relative.gdshaderinc"\n'+INC)
a='void town_finish(vec3 dye, float ao, inout vec3 base, inout vec3 glow){\n'
s=rep(s,a,a+'#ifndef DD_OWN\n if(dd_look.x>0.){vec3 e,b;dd_anime(dye,mix(dd_shade_low,dd_shade_sky,.6)*mix(.72,1.,ao),e,b);base=mix(base,b,dd_look.x);glow=mix(glow,e,dd_look.x);}\n#endif\n');wr(f,s)
for f in('town/homes/shaders/wall.gdshader','town/homes/shaders/tiles.gdshader','town/station/shaders/stone.gdshader'):
    s=rd(f);s=rep(s,'#include "res://town/station/shaders/light.gdshaderinc"' if 'res://town/station/shaders/light.gdshaderinc' in s else '#include "light.gdshaderinc"','#define DD_OWN\n#include "res://town/station/shaders/light.gdshaderinc"')
    m=re.search(r'town_finish\(([^,]+), ?([^,]+), ?ALBEDO, ?EMISSION\);',s);assert m,f
    s=s.replace(m[0],m[0]+f'\n DD_FINISH({m[1]},wn,{m[2]},vec3(0.))')
    if 'wall' in f:s=rep(s,' NORMAL=n;ROUGHNESS=1.;',' // 凹凸只留 .15 给太阳那一步，留满的话斜照的墙会变花\n NORMAL=normalize(mix(n,normalize(NORMAL+(T*n2.x+B*n2.y)*.15),dd_look.x));ROUGHNESS=1.;')
    i=s.index('void light(){');b=s[i:].strip();m=re.match(r'void light\(\)\{(.*?)DIFFUSE_LIGHT\+=(.*);\}$',b,re.S);assert m,(f,b)
    s=s[:i]+'void light(){'+m[1]+'DD_LIGHT('+m[2]+')}\n';wr(f,s)
f='terrain/land.gdshader';s=rd(f)
i=s.index('void light(){');
s=rep(s,' EMISSION=value*(1.-direct);\n ALBEDO=value*direct;\n',''' EMISSION=value*(1.-direct);
 ALBEDO=value*direct;
 if(dd_look.x>0. && layer==0 && OUTPUT_IS_SRGB){ // 影子在线性里变暗，草地的影子不会接近黑
  float k=receive_canopy?sun_share*(1.-smoothstep(160.,250.,dist)):0.;
  vec3 dark=mix(value,pow(pow(max(value,vec3(0.)),vec3(2.2))*vec3(.50,.52,.80),vec3(1./2.2)),k);
  EMISSION=mix(EMISSION,dark,dd_look.x);ALBEDO=mix(ALBEDO,max(value-dark,vec3(0.)),dd_look.x);
 }
''')
i=s.index('varying');s=s[:i]+'global uniform vec4 dd_look;\n'+s[i:];wr(f,s)
f='project.godot';s=rd(f);s=rep(s,'[shader_globals]\n','[shader_globals]\n\ndd_look={\n"type": "vec4",\n"value": Vector4(0, 0.8, 1, 0)\n}\n');wr(f,s)
f='terrain/worldlight.gd';s=rd(f)
s=rep(s,'var wheat_region:=Rect2()\n','var wheat_region:=Rect2()\nvar day_regions:={}\n')
s=rep(s,'	wheat_region=places.regions.get("wheat",Rect2())\n','	wheat_region=places.regions.get("wheat",Rect2())\n	day_regions=places.regions\n')
s=rep(s,'	var grove=preload("res://look/grove.gd")\n','	day_colour(town)\n	var grove=preload("res://look/grove.gd")\n')
s=rep(s,'func wheat_night()->float:\n','''# A11 的白天颜色，只在这几个地方、只在白天开。检查好一个地方就加一行。
# x 开多少（0 = 完全是旧的算法），y 曝光，z 是不是 ACES，w 傍晚
const DAY_COLOUR:=["fogport","dukou","huwei","qiaotou","dongcha","crane"]
func day_colour(town:float):
	var here:=Vector2(last_eye.x,last_eye.z)
	var open:=0.
	for key in DAY_COLOUR:
		if day_regions.has(key):open=maxf(open,1.-smoothstep(0.,125.,palette.signed_gap(here,day_regions[key])))
	open*=smoothstep(7.,8.5,hour)*(1.-smoothstep(16.5,18.,hour))*(1.-smoothstep(0.,.35,rain))*(1.-town)
	if wheat_region.has_area():open*=smoothstep(0.,100.,palette.signed_gap(here,wheat_region))
	RenderingServer.global_shader_parameter_set("dd_look",Vector4(open,env.tonemap_exposure,1. if env.tonemap_mode==Environment.TONE_MAPPER_ACES else 0.,dusk))

func wheat_night()->float:
''');wr(f,s)
# 共用的算法
wr('terrain/places/day.gdshaderinc',open('game/terrain/places/day.gdshaderinc').read())
