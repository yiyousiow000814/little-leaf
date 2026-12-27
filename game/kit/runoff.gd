extends RefCounted
## Small near-camera catchment. Absolute bed elevation, depth and signed
## transport live together so splashes and the ground see the same surface.
const DT := .10
var bounds:Rect2
var pixels:Vector2i
var texture:ImageTexture
var cells:=PackedFloat32Array()
var incoming:=PackedFloat32Array()
var catchment:=PackedFloat32Array()
var soak:=PackedFloat32Array()
var roofs:Dictionary={}
var placements:Dictionary={}
var time_left:=0.
var remaining:=0.
var discharged:=0.
var absorbed:=0.
var supplied:=0.

func setup(rect:Rect2, size:Vector2i, sample:Callable):
	bounds=rect
	pixels=size
	var count:=pixels.x*pixels.y
	cells.resize(count*4)
	incoming.resize(count)
	catchment.resize(count)
	soak.resize(count)
	for i in count:
		var uv=(Vector2(i%size.x,i/size.x)+Vector2(.5,.5))/Vector2(size)
		var p:Vector3=sample.call(rect.position+uv*rect.size)
		cells[4*i]=p.x
		catchment[i]=p.y
		soak[i]=p.z
	clear()

# Rain sources are attached to actual roof nodes, not fixed plots. Inactive
# buildings leave their existing puddles but no longer supply water to them.
func shelter(root:Node3D,half_span:Vector2):
	roofs[root]=half_span
	placements.clear()

func refresh():
	var changed=placements.size()!=roofs.size()
	for house in roofs.keys():
		if not is_instance_valid(house) or not house.is_inside_tree():
			roofs.erase(house)
			placements.erase(house)
			changed=true
		elif placements.get(house)!=house.global_transform:
			placements[house]=house.global_transform
			changed=true
	if not changed:return
	catchment.fill(1.)
	for house in roofs:
		var inv:Transform3D=placements[house].affine_inverse()
		var span:Vector2=roofs[house]
		for i in catchment.size():
			var uv=(Vector2(i%pixels.x,i/pixels.x)+Vector2(.5,.5))/Vector2(pixels)
			var p=bounds.position+uv*bounds.size
			var q:Vector3=inv*Vector3(p.x,cells[i*4],p.y)
			if absf(q.x)>span.x or q.y>.19:continue
			var edge=absf(q.z)-span.y
			if edge<0.:
				catchment[i]=0.
			elif edge<.35 and (q.z<0. or absf(q.x)>1.04):
				catchment[i]+=3.65*exp(-pow((edge-.12)/.124,2.))

func upload():
	var image=Image.create_from_data(pixels.x,pixels.y,false,Image.FORMAT_RGBAF,cells.to_byte_array())
	if texture==null:texture=ImageTexture.create_from_image(image)
	else:texture.update(image)

func clear():
	for i in catchment.size():
		cells[i*4+1]=0.
		cells[i*4+2]=0.
		cells[i*4+3]=0.
	supplied=0.
	remaining=0.
	discharged=0.
	absorbed=0.
	time_left=0.
	upload()

func advance(dt:float,rain:float):
	if rain<=0. and remaining<=0.:return
	time_left+=minf(.4,dt)
	if time_left<DT:return
	refresh()
	while time_left>=DT:
		time_left-=DT
		step(rain)
	upload()

func step(rain:float):
	# Simultaneous four-neighbour fluxes. Limit outflows to the water
	# available before the step, even if all four neighbours are lower.
	var stride:=pixels.x
	var count:=catchment.size()
	incoming.fill(0.)
	for i in count:
		var n:=4*i
		var added:=rain*.000168*catchment[i]
		supplied+=added
		var water:=cells[n+1]+added
		var loss:=minf(water,soak[i]*.000064*(2.-rain))
		absorbed+=loss
		cells[n+1]=water-loss
	for i in count:
		var n:=i*4
		var quantity:=cells[n+1]
		if i<stride or i>=count-stride or i%stride==0 or i%stride==stride-1:
			discharged+=quantity
			incoming[i]-=quantity
			continue
		var level:=cells[n]+quantity
		var a:=minf(.236*quantity,.202*maxf(0.,level-cells[n-4]-cells[n-3]))
		var b:=minf(.236*quantity,.202*maxf(0.,level-cells[n+4]-cells[n+5]))
		var c:=minf(.236*quantity,.202*maxf(0.,level-cells[n-stride*4]-cells[n-stride*4+1]))
		var d:=minf(.236*quantity,.202*maxf(0.,level-cells[n+stride*4]-cells[n+stride*4+1]))
		incoming[i-1]+=a
		incoming[i+1]+=b
		incoming[i-stride]+=c
		incoming[i+stride]+=d
		incoming[i]-=a+b+c+d
		cells[n+2]=lerpf(cells[n+2],b-a,.35)
		cells[n+3]=lerpf(cells[n+3],d-c,.35)
	remaining=0.
	for i in count:
		cells[i*4+1]=maxf(0.,cells[i*4+1]+incoming[i])
		remaining+=cells[i*4+1]
