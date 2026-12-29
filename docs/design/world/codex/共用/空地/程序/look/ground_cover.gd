extends Node3D
# 空地上的草。读 cover.png，在镜头四周一格一格（8 米）种；走远的格子收掉。
# amount 是疏密（画质设置用）：高 1，中 .55，低 .25；0 就只剩地面的笔触，不种草。
const CELL=8.
var world;var img:Image;var rect:Rect2;var amount=1.;var m_grass=true;var reach=60.;var per=2.
var broad=FastNoiseLite.new();var clump=FastNoiseLite.new();var region:Image;var nature:Image;var pages={};var cells={};var meshes=[];var mat:ShaderMaterial
var tone={"straw":Color(.80,.76,.47),"flowers":[]}

func setup(w,dir,density=1.):
	world=w;amount=density;broad.frequency=.045;broad.fractal_octaves=2
	img=Image.load_from_file(dir+"/cover.png")
	var m=JSON.parse_string(FileAccess.get_file_as_string(dir+"/cover.json"))
	per=float(m.per_metre);rect=Rect2(m.origin[0],m.origin[1],m.size[0]/m.per_metre,m.size[1]/m.per_metre)
	m_grass=m.look.kind=="grass";tone.flowers=[]
	for i in 4:tone.flowers.append(Color(m.look.flowers[i%m.look.flowers.size()]))
	region=Image.load_from_file(dir+"/../空地底色.png");nature=Image.load_from_file(dir+"/../空地性质.png")
	clump.frequency=.34;clump.fractal_octaves=2;clump.seed=9
	var t=ImageTexture.create_from_image(img)
	var brush=Image.load_from_file(dir+"/ground_paint.png");brush.generate_mipmaps()
	var b=ImageTexture.create_from_image(brush)
	var all=[world.mats[0]]
	for i in world.loaded:all.append(world.tiles[i].material_override)
	for k in all:
		k.set_shader_parameter("cover_on",true);k.set_shader_parameter("cover_detail",int(OS.get_environment("GROUND")) if OS.has_environment("GROUND") else 2)
		k.set_shader_parameter("cover_rect",Vector4(rect.position.x,rect.position.y,rect.size.x,rect.size.y))
		k.set_shader_parameter("cv_region",ImageTexture.create_from_image(region));k.set_shader_parameter("cv_nature",ImageTexture.create_from_image(nature))
		k.set_shader_parameter("cover_kind",t);k.set_shader_parameter("cover_soft",t);k.set_shader_parameter("paint_map",b)
	mat=ShaderMaterial.new();mat.shader=load("res://look/tuft.gdshader")
	mat.set_shader_parameter("reach",reach)
	for v in [[9,.16,0],[5,.22,0],[4,.10,1],[3,.12,2]]:meshes.append(tuft(v[0],v[1],v[2]))

func tuft(n,spread,head):
	# 高 1 米的一簇，种的时候再缩。head：0 只有叶，1 小花，2 草穗
	var r=RandomNumberGenerator.new();r.seed=41+n+head*7
	var s=SurfaceTool.new();s.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in n:
		var a=i*2.4+r.randf_range(-.3,.3);var d=Vector3(cos(a),0,sin(a));var side=Vector3(-d.z,0,d.x)
		var o=d*spread*r.randf_range(.1,1.);var h=r.randf_range(.55,1.);var lean=r.randf_range(.12,.42);var w=r.randf_range(.045,.075)
		if head:h=r.randf_range(.8,1.1);w=.018;lean*=.5
		var m=o+d*lean*.35*h+Vector3.UP*h*.58;var e=o+d*lean*h+Vector3.UP*h
		var pts=[[o-side*w*.8,0.],[o+side*w*.8,0.],[m-side*w,.58],[m+side*w,.58],[e,1.]]
		for k in [0,1,2,1,3,2,2,3,4]:
			s.set_normal(Vector3.UP);s.set_uv(Vector2(0,pts[k][1]));s.set_color(Color.WHITE);s.add_vertex(pts[k][0])
		if head:
			var q=.075 if head==1 else .035;var tall=.03 if head==1 else .24
			for k in 5 if head==1 else 2:
				var b=k*TAU/5. if head==1 else k*PI*.5
				var u=Vector3(cos(b),0,sin(b))
				var tri=[e,e+u*q+Vector3.UP*tall,e+Vector3(cos(b+1.1),0,sin(b+1.1))*q+Vector3.UP*tall] if head==1 else [e-u*q,e+u*q,e+Vector3.UP*tall]
				for p in tri:s.set_normal(Vector3.UP);s.set_uv(Vector2(1,1));s.set_color(Color.WHITE);s.add_vertex(p)
	s.set_material(mat);return s.commit()

func follow(at:Vector3,now=false):
	mat.set_shader_parameter("wind",Time.get_ticks_msec()*.001 if not now else 3.)
	var want={};var n=ceili(reach/CELL)
	var c=Vector2i(floori(at.x/CELL),floori(at.z/CELL))
	for i in range(-n,n+1):for j in range(-n,n+1):
		var k=c+Vector2i(i,j);var d=Vector2((k.x+.5)*CELL-at.x,(k.y+.5)*CELL-at.z).length()
		if d<reach+6.:want[k]=0 if d<20. else (1 if d<40. else 2)
	for k in cells.keys():
		if not want.has(k) or cells[k][0]!=want[k]:
			if cells[k][1]:cells[k][1].queue_free()
			cells.erase(k)
	var made=0
	for k in want:
		if cells.has(k):continue
		cells[k]=[want[k],grow(k,want[k])];made+=1
		if made>=2 and not now:break

func under(x,z):
	# 脚下那一页地图的底色；草的颜色里有四成是它
	var i=-1
	for t in world.loaded:
		var o=world.tiles[t].position
		if x>=o.x and z>=o.z and x<o.x+768. and z<o.z+768.:i=t;break
	if i<0:return null
	if not pages.has(i):pages[i]=world.tiles[i].material_override.get_shader_parameter("local_tint").get_image()
	var q=pages[i].get_pixel(int(x-world.tiles[i].position.x),int(z-world.tiles[i].position.z))
	return q if q.a>.5 else null

func grow(k,far):
	var base=under((k.x+.5)*CELL,(k.y+.5)*CELL)
	var q0=Vector2i(clampi(int((k.x+.5)*CELL/48.),0,region.get_width()-1),clampi(int((k.y+.5)*CELL/48.),0,region.get_height()-1))
	var c0=region.get_pixelv(q0);var n0=nature.get_pixelv(q0);var tuft_n=amount*n0.g*2.
	var mid=Color(c0.r*.90,c0.g,c0.b*.78);var low=Color(c0.r*.62,c0.g*.80,c0.b*.62)
	if not m_grass:mid=Color("b0a663");low=Color("85874f")      # 干地、雪地上的草丛自己有颜色
	# 远一级就少种、种大一点，看上去一样密
	var each=[32.,12.,4.6][far]*tuft_n;var fat=[1.,1.45,2.2][far]
	var r=RandomNumberGenerator.new();r.seed=hash(k)
	var bag=[[],[],[],[]]
	for q in int(CELL*CELL*each):
		var x=(k.x+r.randf())*CELL;var z=(k.y+r.randf())*CELL;var u=r.randf();var pick=r.randf();var turn=r.randf()*TAU;var v=r.randf()
		var px=int((x-rect.position.x)*per);var pz=int((z-rect.position.y)*per)
		if px<0 or pz<0 or px>=img.get_width() or pz>=img.get_height():continue
		var c=img.get_pixel(px,pz);var h=c.g8*.01
		if c.r8==0 or h<.035:continue
		var lump=clampf(1.+clump.get_noise_2d(x,z)*3.2,.08,1.5)      # 一丛一丛，中间留空
		if u>clampf((.42+h*2.2)*lump,.0,1.)*(1.-smoothstep(.25,.7,c.b)):continue
		var fl=(255-c.a8)/255.
		var kind=0 if pick<.6 else 1
		if pick<fl*.24:kind=2
		elif h>.24 and pick>.93:kind=3
		var tall=h*lerpf(.62,1.35,v)*lerpf(.75,1.12,lump/1.5)*(1.25 if kind==3 else 1.)
		if kind==2:tall=maxf(.13,h*1.05)
		var wide=clampf(tall*1.15,.13,.42)*fat
		var y=world.height_at(x,z)
		if absf(world.height_at(x+.7,z)-y)>.45 or absf(world.height_at(x,z+.7)-y)>.45:continue   # 太陡，露石头
		var b=Basis(Vector3.UP,turn).scaled(Vector3(wide,tall,wide))
		var g=low.lerp(mid,.45+.75*v).lerp(tone.straw,.0 if v<1.-n0.b*.8 else .6)
		var tide=1. if not m_grass else clampf(broad.get_noise_2d(x,z)*1.7+.5,0.,1.)
		if base!=null and m_grass:g=g.lerp(Color(base.r,base.g,base.b)*(.78+.24*v),.36)
		g=Color(g.r*lerpf(.74,1.04,tide),g.g*lerpf(.88,1.,tide),g.b*lerpf(.80,.96,tide))
		var f=tone.straw if kind==3 else tone.flowers[(int(floor(x/5.))*7+int(floor(z/5.))*13)&3]
		bag[kind].append([Transform3D(b,Vector3(x,y-.015,z)),g,f])
	var box=Node3D.new()
	for i in 4:
		if bag[i].is_empty():continue
		var mm=MultiMesh.new();mm.transform_format=MultiMesh.TRANSFORM_3D;mm.use_colors=true;mm.use_custom_data=true
		mm.mesh=meshes[i];mm.instance_count=bag[i].size()
		for j in bag[i].size():
			mm.set_instance_transform(j,bag[i][j][0]);mm.set_instance_color(j,bag[i][j][1]);mm.set_instance_custom_data(j,bag[i][j][2])
		var node=MultiMeshInstance3D.new();node.multimesh=mm;node.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		box.add_child(node)
	add_child(box);return box
