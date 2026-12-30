# 着色器：坐标换成 y 朝上，颜色开方存
import re,shutil
D='/tmp/pk/station/shaders/';INC='#include "/tmp/k/lib.gdshaderinc"';OUT='#include "res://town/station/shaders/light.gdshaderinc"'
open(D+'light.gdshaderinc','w').write(open('lib.gdshaderinc').read())
def rd(n):return open(n+'.gdshader').read().replace(INC,OUT)
SW='vec3 hs(vec3 a){return vec3(a.x,-a.z,a.y);} // 房子坐标：x 往右，y 往屋里，z 往上\n'
def w(n,s):open(D+n+'.gdshader','w').write(s)
s=rd('trim').replace('vec3 c=COLOR.rgb*lum','vec3 c=COLOR.rgb*COLOR.rgb*lum');assert 'COLOR.rgb*COLOR' in s;w('trim',s)
s=rd('soft').replace('vec3 c=COLOR.rgb*mix','vec3 c=COLOR.rgb*COLOR.rgb*mix');assert 'COLOR.rgb*COLOR' in s;w('soft',s)
s=rd('inside').replace('varying vec3 wn;',SW+'varying vec3 wn;',1).replace('lp=VERTEX;ln=NORMAL;','lp=hs(VERTEX);ln=hs(NORMAL);').replace('c=COLOR.rgb;','c=COLOR.rgb*COLOR.rgb;').replace('if(c.r>2.){ALBEDO=vec3(0.);EMISSION=c*.42;}','if(UV2.y>1.5){ALBEDO=vec3(0.);EMISSION=c*UV2.y*.42;}').replace('normalize(inverse(mat3(MODEL_MATRIX))*(CAMERA_POSITION_WORLD-(MODEL_MATRIX*vec4(lp,1.)).xyz))','normalize(hs(inverse(MODEL_MATRIX)*vec4(CAMERA_POSITION_WORLD,1.)).xyz)-lp)')
s=s.replace('normalize(hs(inverse(MODEL_MATRIX)*vec4(CAMERA_POSITION_WORLD,1.)).xyz)-lp)','normalize(hs((inverse(MODEL_MATRIX)*vec4(CAMERA_POSITION_WORLD,1.)).xyz)-lp)');assert 'UV2.y>1.5' in s and 'hs((inverse' in s;w('inside',s)
s=rd('stone').replace('varying vec3 wn;',SW+'varying vec3 wn;',1).replace('lp=VERTEX;','lp=hs(VERTEX);').replace('(MODEL_MATRIX*vec4(lp,1.)).xyz','(MODEL_MATRIX*vec4(lp.x,lp.z,-lp.y,1.)).xyz').replace('length(lp-(inverse(MODEL_MATRIX)*vec4(CAMERA_POSITION_WORLD,1.)).xyz)','length(lp-hs((inverse(MODEL_MATRIX)*vec4(CAMERA_POSITION_WORLD,1.)).xyz))').replace('vec3(g0-gx,g0-gy,0.)','vec3(g0-gx,0.,gy-g0)').replace('vec3 c=COLOR.rgb*(','vec3 c=COLOR.rgb*COLOR.rgb*(');assert s.count('hs(')==3;w('stone',s)
s=rd('glass').replace('sz=COLOR.rg;shop=COLOR.b;','sz=UV2;shop=COLOR.r;');assert 'sz=UV2' in s;w('glass',s)
w('steam',rd('steam'))
s=rd('dark').replace('varying vec3 lp;',SW+'varying vec3 lp;',1).replace('lp=VERTEX;le=(inverse(mat3(MODEL_MATRIX))*(CAMERA_POSITION_WORLD-MODEL_MATRIX[3].xyz));','lp=hs(VERTEX);le=hs((inverse(MODEL_MATRIX)*vec4(CAMERA_POSITION_WORLD,1.)).xyz);');assert 'le=hs' in s;w('dark',s)
s=rd('bark').replace('varying vec3 wn;',SW+'varying vec3 wn;',1).replace('lp=VERTEX;','lp=hs(VERTEX);').replace('vec3 c=COLOR.rgb*','vec3 c=COLOR.rgb*COLOR.rgb*');w('bark',s)
s=rd('leaf').replace('COLOR.r*.45','COLOR.r*COLOR.r*.45').replace('(COLOR.g-.5)','(COLOR.g*COLOR.g-.5)');w('leaf',s)
for a,b in(('out/wood.png','wood'),('out/stone.png','stone'),('/tmp/w/out/spray_f.png','leaf_spray')):shutil.copy(a,f'/tmp/pk/station/textures/{b}.png')
