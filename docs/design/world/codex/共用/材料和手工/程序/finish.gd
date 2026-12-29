extends RefCounted
# 样板：把房子和路的平颜色换成真的做法。finish.json / finish.bin 由 prep.py 算。
var index={};var blob:PackedByteArray;var slots={};var first=-1;var on=OS.get_environment("FINISH")=="1"
#       层 铺几米 凹凸 深浅 圆边 每块差 跟长边 凹处暗
const KIND={"抹平":[0,3.,.8,.5,.012,0.,0.,.03],"木抹灰泥":[1,2.6,.36,.55,.03,0.,0.,.04],"甩灰":[2,1.6,.6,.7,.03,0.,0.,.30],"石墙刷白灰":[3,2.6,.42,.8,.05,0.,0.,.22],"露石":[4,2.6,.8,1.,.05,0.,0.,.6],
"方石":[5,2.6,.8,1.,.03,0.,0.,.6],"木头":[10,1.6,.8,.5,.012,.26,1.,.2],"瓦":[11,3.,.9,1.,.0,0.,0.,.7],"石板地":[12,3.6,.7,1.,.02,0.,0.,.45],"雪":[13,4.,.45,.25,.0,0.,0.,.05],"路面":[14,3.,.2,.22,.0,0.,0.,.10],
"路缘":[1,2.,.8,.8,.02,.12,0.,.3],"漆木":[10,1.6,.4,.16,.012,.06,1.,.1],"木板墙":[15,2.4,.9,.7,.012,0.,0.,.8],"人字砖":[6,1.92,.8,1.,.0,0.,0.,.7]}
const NAME={"Timber":"木头","Joinery":"漆木","Roofs":"瓦","SnowDrift":"雪","Foothills":"雪","Herringbone":"人字砖","WetSetts":"石板地","Kerb":"路缘","Sidewalk":"石板地","Paving":"石板地","OldPavers":"石板地","SandRoad":"路面","Asphalt":"路面","Path":"路面","Stone":"方石","Paint":"漆木","Props":"漆木","Windows":"漆木"}
const WALLS={"coast":["木抹灰泥","石墙刷白灰","木抹灰泥","甩灰"],"snow":["木板墙"],"canopy":["木板墙"],"leaf":["木抹灰泥","木抹灰泥","抹平","木抹灰泥"],"oldcity":["方石"]}
func setup(host):
	index=JSON.parse_string(FileAccess.get_file_as_string("res://look/finish.json"))
	blob=FileAccess.get_file_as_bytes("res://look/finish.bin")
	var im=Image.load_from_file("res://look/finish_maps.png");var layers=[]
	for i in im.get_height()/512:
		var p=im.get_region(Rect2i(0,i*512,512,512));p.generate_mipmaps();layers.append(p)
	var arr=Texture2DArray.new();arr.create_from_images(layers)
	var sh=load("res://look/finish.gdshader")
	for k in KIND:
		var m=ShaderMaterial.new();m.shader=sh;var r=KIND[k]
		m.set_shader_parameter("maps",arr);m.set_shader_parameter("layer",r[0]);m.set_shader_parameter("size",r[1]);m.set_shader_parameter("relief",r[2]);m.set_shader_parameter("tint",r[3]);m.set_shader_parameter("edge",r[4]);m.set_shader_parameter("piece",r[5]);m.set_shader_parameter("swap",r[6]);m.set_shader_parameter("hollow",r[7])
		m.set_shader_parameter("detail",int(OS.get_environment("GROUND")) if OS.has_environment("GROUND") else 2)
		slots[k]=host.materials.size();host.materials.append(m)
func mesh(source,offset,geometry):
	if not index.has(source):return []
	var all=index[source].get(str(int(offset)));if all==null:return []
	var out=[]
	for r in all:
		var one=part(source,r,geometry)
		if one==null:return []
		out.append(one)
	return out
func part(source,r,geometry):
	var town=source.split("/")[1];var kind=NAME.get(r[0],"")
	if r[0]=="Walls":var w=WALLS.get(town,["木抹灰泥"]);kind=w[absi(hash(int(r[3])))%w.size()]
	if town=="snow" and r[0]=="SandRoad":kind="雪"
	if town=="leaf" and r[0]=="Stone" and geometry[2].size()>=16:
		var q=geometry[2].slice(0,16).to_float32_array()
		if q[0]>q[2]*1.35:kind="人字砖"                            # 红的是砖，不是石头
	if kind=="":return null
	var n=int(r[2]);var v:PackedVector3Array;var nn:PackedVector3Array;var c:PackedColorArray
	var at=int(r[1])*40
	v=geometry[0].to_vector3_array();nn=geometry[1].to_vector3_array();c=geometry[2].to_color_array()
	if r.size()>4:                                             # 重新做过形状的（雪堆）
		var q=int(r[4]);v=blob.slice(q,q+n*12).to_vector3_array();nn=blob.slice(q+n*12,q+n*24).to_vector3_array();c=blob.slice(q+n*24,q+n*40).to_color_array()
	var plain=v.size()!=n
	if plain:n=v.size()
	var f=blob.slice(at,at+n*40).to_float32_array()
	var uv=PackedVector2Array();var uv2=PackedVector2Array();var c0=PackedFloat32Array();var c1=PackedFloat32Array()
	uv.resize(n);uv2.resize(n);c0.resize(n*4);c1.resize(n*4)
	if plain and kind in ["木头","漆木"]:                         # 开过门洞的木板：第二长的边就是木板的方向
		for t in range(0,n,3):
			var e=[v[t+1]-v[t],v[t+2]-v[t+1],v[t]-v[t+2]];e.sort_custom(func(x,y):return x.length_squared()>y.length_squared())
			var a=e[1].normalized();a=a if a.dot(Vector3(.31,.9,.29))>0. else -a;var b=nn[t].cross(a).normalized()
			if e[1].length()<e[2].length()*6. and absf(nn[t].y)<.5:        # 叠原木：一根一根横着
				a=Vector3.UP.cross(nn[t]).normalized();b=nn[t].cross(a).normalized()
			var lo=1e9;for j in 3:lo=minf(lo,v[t+j].dot(b))
			var seed=fposmod(sin(roundf(lo*50.)*12.9898+roundf(nn[t].dot(Vector3(3.,5.,7.))*9.))*43758.5453,1.)
			for j in 3:
				var i=t+j;uv[i]=Vector2(v[i].dot(a),v[i].dot(b));uv2[i]=Vector2(seed,.2)
				for q in 3:c0[i*4+q]=9.;c1[i*4+q]=a[q]
	elif plain:                                                  # 开过门洞的墙：顶点变了，照朝向铺
		for i in n:
			var a=Vector3.UP.cross(nn[i]);a=a.normalized() if a.length()>.25 else Vector3.RIGHT
			var b=nn[i].cross(a);uv[i]=Vector2(v[i].dot(a),v[i].dot(b));uv2[i]=Vector2(.5,1.)
			for j in 3:c0[i*4+j]=9.;c1[i*4+j]=a[j]
	else: for i in n:
		var o=i*10;uv[i]=Vector2(f[o],f[o+1]);uv2[i]=Vector2(f[o+2],f[o+3])
		for j in 3:c0[i*4+j]=f[o+4+j];c1[i*4+j]=f[o+7+j]
	var d=[];d.resize(Mesh.ARRAY_MAX);d[Mesh.ARRAY_VERTEX]=v;d[Mesh.ARRAY_NORMAL]=nn;d[Mesh.ARRAY_COLOR]=c;d[Mesh.ARRAY_TEX_UV]=uv;d[Mesh.ARRAY_TEX_UV2]=uv2;d[Mesh.ARRAY_CUSTOM0]=c0;d[Mesh.ARRAY_CUSTOM1]=c1
	return [d,slots[kind],0,0]
func who(source,offset,geometry):
	var v=geometry[0].to_vector3_array();var c=geometry[2].to_color_array();var n=0;var top=0.
	for i in v.size():
		if v[i].x>11367. and v[i].x<11372. and v[i].z>3059.5 and v[i].z<3064.5 and v[i].y>276. and v[i].y<278.4 and minf(c[i].r,c[i].g)>.75:n+=1;top=maxf(top,v[i].y)
	if n:print("在 ",source," ",offset," ",n," 高 ",top," 有做法 ",index.has(source) and index[source].has(str(int(offset))))
