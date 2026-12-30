extends SceneTree
var world
var output=OS.get_environment("CAFE_OUT")
var clock:=0.
var meter:FileAccess
var bad:=0
var eyes={"h37":[Vector3(5042.471,3.081,1284.727),Vector3(5029.5,1.391,1280.87),57.],
"b37":[Vector3(5016.413,4.961,1277.425),Vector3(5029.5,1.391,1280.87),57.],
"h50":[Vector3(22726.519,2.004,14783.858),Vector3(22720.5,0.374,14778.6),57.],
"b50":[Vector3(22714.318,3.114,14773.535),Vector3(22720.5,0.374,14778.6),57.],
"h205":[Vector3(8620.814,48.757,7295.733),Vector3(8624.1,47.273,7290.4),57.],
"b205":[Vector3(8627.216,49.627,7284.966),Vector3(8624.1,47.273,7290.4),57.],
"h209":[Vector3(8619.914,48.757,7302.233),Vector3(8623.2,47.609,7296.9),57.],
"b209":[Vector3(8626.316,49.627,7291.466),Vector3(8623.2,47.609,7296.9),57.],
"h216":[Vector3(11141.716,2.525,10225.708),Vector3(11135.0,2.08,10234.0),57.],
"b216":[Vector3(11128.549,4.007,10242.5),Vector3(11135.0,2.08,10234.0),57.],
"h259":[Vector3(9872.074,2.5,748.483),Vector3(9879.01,1.326,756.42),57.],
"b259":[Vector3(9886.193,3.964,764.134),Vector3(9879.01,1.326,756.42),57.],
"h183":[Vector3(21590.939,2.947,11796.165),Vector3(21585.0,0.595,11807.55),57.],
"b183":[Vector3(21579.424,4.73,11819.117),Vector3(21585.0,0.595,11807.55),57.],
"h138":[Vector3(4545.802,1.964,12116.496),Vector3(4539.23,0.715,12112.32),57.],
"b138":[Vector3(4532.529,3.046,12108.354),Vector3(4539.23,0.715,12112.32),57.],
"h300":[Vector3(9975.66,52.352,8718.816),Vector3(10014.7,38.088,8656.6),57.],
"b300":[Vector3(10051.756,62.554,8593.181),Vector3(10014.7,38.088,8656.6),57.],
"h87":[Vector3(5631.978,74.984,5491.771),Vector3(5631.82,73.7,5485.12),57.],
"b87":[Vector3(5631.452,75.908,5478.477),Vector3(5631.82,73.7,5485.12),57.],
"h327":[Vector3(23474.946,2.04,12879.607),Vector3(23483.1,0.393,12880.2),57.],
"b327":[Vector3(23491.269,3.175,12880.535),Vector3(23483.1,0.393,12880.2),57.],
"h343":[Vector3(6985.919,1.781,15163.037),Vector3(6989.1,0.247,15169.1),57.],
"b343":[Vector3(6992.471,2.732,15175.06),Vector3(6989.1,0.247,15169.1),57.],
"h373":[Vector3(15603.435,2.878,8681.458),Vector3(15599.76,2.519,8693.39),57.],
"b373":[Vector3(15596.464,4.612,8705.432),Vector3(15599.76,2.519,8693.39),57.],
"h390":[Vector3(3415.421,6.248,10360.692),Vector3(3427.7,4.023,10357.9),57.],
"b390":[Vector3(3439.885,7.997,10354.721),Vector3(3427.7,4.023,10357.9),57.],
"h426":[Vector3(21292.396,2.345,8245.597),Vector3(21297.51,2.023,8237.3),57.],
"b426":[Vector3(21302.36,3.699,8228.845),Vector3(21297.51,2.023,8237.3),57.],
"h82":[Vector3(1351.963,4.31,10913.989),Vector3(1332.54,2.2,10909.89),57.],
"b82":[Vector3(1312.998,7.067,10906.406),Vector3(1332.54,2.2,10909.89),57.],
"h151":[Vector3(12007.474,3.896,10209.411),Vector3(11995.0,2.254,10222.0),57.],
"b151":[Vector3(11982.93,6.358,10234.977),Vector3(11995.0,2.254,10222.0),57.],
"h172":[Vector3(19647.863,2.487,7933.496),Vector3(19653.66,1.3,7924.77),57.],
"b172":[Vector3(19659.178,3.942,7915.865),Vector3(19653.66,1.3,7924.77),57.],
"h175":[Vector3(20321.334,4.297,7744.152),Vector3(20314.22,2.046,7725.69),57.],
"b175":[Vector3(20306.526,7.045,7707.462),Vector3(20314.22,2.046,7725.69),57.],
"h149":[Vector3(11789.333,21.817,10323.512),Vector3(11840.0,6.604,10226.0),57.],
"b149":[Vector3(11887.562,37.08,10126.936),Vector3(11840.0,6.604,10226.0),57.],
"h140":[Vector3(5818.37,6.666,13201.373),Vector3(5847.82,1.331,13213.81),57.],
"b140":[Vector3(5877.648,11.106,13225.31),Vector3(5847.82,1.331,13213.81),57.],
"a158":[Vector3(15542.684,3.114,13064.183),Vector3(15563.6,1.331,13102.0),57.],
"a196":[Vector3(24471.251,3.114,14459.294),Vector3(24435.78,1.331,14483.98),57.],
"a216":[Vector3(11147.221,1.339,10241.662),Vector3(11135.0,2.08,10234.0),57.],
"a209":[Vector3(8615.508,48.061,7293.359),Vector3(8623.2,47.609,7296.9),57.],
"a327":[Vector3(23482.567,1.131,12869.161),Vector3(23483.1,0.393,12880.2),57.],
"a87":[Vector3(5622.92,74.244,5486.416),Vector3(5631.82,73.7,5485.12),57.],
"a37":[Vector3(5026.437,1.578,1298.906),Vector3(5029.5,1.391,1280.87),57.],
"a183":[Vector3(21601.247,1.52,11813.665),Vector3(21585.0,0.595,11807.55),57.],
"a343":[Vector3(6996.719,1.021,15163.843),Vector3(6989.1,0.247,15169.1),57.],
"a1":[Vector3(16617.392,1.099,5444.844),Vector3(16609.43,0.715,5451.73),57.],
"v300_0":[Vector3(10017.703,41.062,8667.059),Vector3(10014.7,38.088,8656.6),57.],
"v300_1":[Vector3(10009.76,41.062,8646.904),Vector3(10014.7,38.088,8656.6),57.],
"v300_2":[Vector3(10023.564,41.062,8650.288),Vector3(10014.7,38.088,8656.6),57.],
"v37_0":[Vector3(5041.03,3.708,1273.785),Vector3(5029.5,1.391,1280.87),57.],
"v37_1":[Vector3(5019.53,3.708,1290.021),Vector3(5029.5,1.391,1280.87),57.],
"v37_2":[Vector3(5018.983,3.708,1272.355),Vector3(5029.5,1.391,1280.87),57.],
"v209_0":[Vector3(8624.978,49.047,7302.906),Vector3(8623.2,47.609,7296.9),57.],
"v209_1":[Vector3(8620.311,49.047,7291.342),Vector3(8623.2,47.609,7296.9),57.],
"v209_2":[Vector3(8628.273,49.047,7293.225),Vector3(8623.2,47.609,7296.9),57.],
"v50_0":[Vector3(22728.433,2.374,14777.627),Vector3(22720.5,0.374,14778.6),57.],
"v50_1":[Vector3(22712.898,2.374,14781.065),Vector3(22720.5,0.374,14778.6),57.],
"v50_2":[Vector3(22716.943,2.374,14771.443),Vector3(22720.5,0.374,14778.6),57.],
"v327_0":[Vector3(23477.216,2.418,12885.876),Vector3(23483.1,0.393,12880.2),57.],
"v327_1":[Vector3(23487.796,2.418,12873.507),Vector3(23483.1,0.393,12880.2),57.],
"v327_2":[Vector3(23490.411,2.418,12883.86),Vector3(23483.1,0.393,12880.2),57.],
"v138_0":[Vector3(4546.726,2.325,12110.213),Vector3(4539.23,0.715,12112.32),57.],
"v138_1":[Vector3(4532.272,2.325,12115.816),Vector3(4539.23,0.715,12112.32),57.],
"v138_2":[Vector3(4534.749,2.325,12105.952),Vector3(4539.23,0.715,12112.32),57.],
"v363_0":[Vector3(6909.155,4.028,15288.175),Vector3(6916.0,2.177,15288.0),57.],
"v363_1":[Vector3(6922.686,4.028,15286.525),Vector3(6916.0,2.177,15288.0),57.],
"v363_2":[Vector3(6918.443,4.028,15294.397),Vector3(6916.0,2.177,15288.0),57.],
"v149_0":[Vector3(11878.793,26.905,10328.815),Vector3(11840.0,6.604,10226.0),57.],
"v149_1":[Vector3(11782.338,26.905,10132.454),Vector3(11840.0,6.604,10226.0),57.],
"v149_2":[Vector3(11924.049,26.905,10155.207),Vector3(11840.0,6.604,10226.0),57.],
"v390_0":[Vector3(3421.583,6.831,10368.907),Vector3(3427.7,4.023,10357.9),57.],
"v390_1":[Vector3(3431.609,6.831,10345.929),Vector3(3427.7,4.023,10357.9),57.],
"v390_2":[Vector3(3440.116,6.831,10360.006),Vector3(3427.7,4.023,10357.9),57.],
"saloon":[Vector3(1330.9666,3.08,10904.266),Vector3(1333.3213,2.45,10912.6828),71.],
"seats":[Vector3(1333.1956,3.02,10913.5694),Vector3(1331.8398,2.19,10905.8285),73.],
"bridge":[Vector3(1332.7022,5.56,10911.3607),Vector3(1333.4426,5.04,10913.1161),79.],
"aft":[Vector3(1330.9945,3.12,10901.6933),Vector3(1331.6016,2.55,10903.1953),72.],
"aftOpen":[Vector3(1330.9945,3.12,10901.6933),Vector3(1331.6016,2.55,10903.1953),72.],
"board":[Vector3(1334.6502,2.96,10903.5884),Vector3(1333.0028,2.55,10903.6755),73.],
"boardOpen":[Vector3(1334.6502,2.96,10903.5884),Vector3(1333.0028,2.55,10903.6755),73.],
"right":[Vector3(1327.48,2.93,10905.5737),Vector3(1328.9196,2.55,10904.8179),73.],
"rightOpen":[Vector3(1327.48,2.93,10905.5737),Vector3(1328.9196,2.55,10904.8179),73.],
"deck":[Vector3(1330.6518,5.53,10904.5513),Vector3(1332.5251,4.78,10911.0987),70.],
"gate":[Vector3(1332.57,5.44,10909.9231),Vector3(1332.8633,4.97,10911.0456),78.],
"gateOpen":[Vector3(1332.57,5.44,10909.9231),Vector3(1332.8633,4.97,10911.0456),78.],
"bay":[Vector3(1350.118,5.0,10916.6749),Vector3(1332.54,3.0,10909.89),57.],
"star251":[Vector3(25254.664,13.874,10155.266),Vector3(25247.5,11.405,10160.6),57.],
"star254":[Vector3(25263.964,13.874,10155.266),Vector3(25256.8,11.405,10160.6),57.],
"star256":[Vector3(25220.884,13.874,10140.322),Vector3(25223.0,11.405,10149.0),57.],
"star257":[Vector3(25207.932,13.874,10172.911),Vector3(25199.0,11.405,10173.0),57.],
"busSea":[Vector3(24801.5643,4.0000,10388.7486),Vector3(24816.0400,2.0000,10403.2900),56.],
"busPort":[Vector3(24829.4518,6.0000,10415.8647),Vector3(24816.0400,2.0000,10403.2900),55.],
"busRow":[Vector3(24815.9301,3.0200,10409.1966),Vector3(24815.9756,2.4500,10401.2910),79.],
"busBow":[Vector3(24817.1425,2.9600,10399.0023),Vector3(24815.8168,2.4200,10406.2987),74.],
"busScreen":[Vector3(24817.4524,2.8700,10406.4462),Vector3(24816.2267,2.4500,10409.0870),74.],
"busGate":[Vector3(24816.8394,2.9700,10408.5370),Vector3(24818.4608,2.4500,10408.5548),73.],
"busGateOpen":[Vector3(24816.8394,2.9700,10408.5370),Vector3(24818.4608,2.4500,10408.5548),73.],
"busRear":[Vector3(24816.3027,2.9900,10411.4458),Vector3(24816.2557,2.3700,10409.9865),73.],
"busRearOpen":[Vector3(24816.3027,2.9900,10411.4458),Vector3(24816.2557,2.3700,10409.9865),73.],
"ferryApproach":[Vector3(11103.6000,4.4700,10331.6500),Vector3(11118.6000,3.3000,10331.0000),60.],
"ferrySea":[Vector3(11159.6000,8.0000,10355.0000),Vector3(11130.6000,5.0000,10331.0000),56.],
"ferryOver":[Vector3(11101.6000,20.0000,10350.0000),Vector3(11127.6000,3.0000,10331.0000),59.],
"ferryDeck":[Vector3(11115.3600,4.1800,10329.7000),Vector3(11133.6000,3.3400,10331.4000),73.],
"ferryTurn":[Vector3(11130.5500,4.2400,10329.5000),Vector3(11135.2800,2.7200,10331.0000),74.],
"ferryStair":[Vector3(11119.8000,4.1700,10331.5400),Vector3(11119.4000,4.3800,10334.0000),76.],
"ferrySofa":[Vector3(11121.2900,7.1400,10330.3700),Vector3(11133.9200,6.4100,10331.4700),72.],
"ferryBar":[Vector3(11135.4500,7.1900,10330.5000),Vector3(11123.7700,6.6800,10332.1800),76.],
"ferrySide":[Vector3(11120.9700,7.1300,10332.7500),Vector3(11120.9700,6.5500,10334.4000),74.],
"ferrySideOpen":[Vector3(11120.9700,7.1300,10332.7500),Vector3(11120.9700,6.5500,10334.4000),74.],
"busPier":[Vector3(24828.0338,16.0000,10402.9036),Vector3(24820.1345,0.0000,10406.1597),65.],
"ferryPier":[Vector3(11104.6000,14.0000,10347.0000),Vector3(11114.6000,1.4000,10331.0000),66.],
"ferryBoard":[Vector3(11118.6000,4.2300,10331.5800),Vector3(11112.6000,2.8500,10331.1500),65.],
"ferrySteps":[Vector3(11121.2200,4.2400,10331.2200),Vector3(11123.3500,5.4400,10334.0800),76.],
"ferryStairsTop":[Vector3(11126.1800,7.1000,10332.9900),Vector3(11123.4700,5.6600,10333.7100),68.]}
func _initialize():run.call_deferred()
func frame():
	clock+=.016
	world.atmosphere(clock)
	world.update_lod()
	await RenderingServer.frame_post_draw

func shot(id:String,measure:bool):
	var view=eyes[id]
	var cam=world.cam
	cam.fov=view[2]
	var shift:=0.
	if id.begins_with("tram") or id.begins_with("lot"):
		shift=world.height_at(view[1].x,view[1].z)
		print("Floor ",id," ",shift)
	cam.position=view[0]+Vector3.UP*shift
	cam.look_at(view[1]+Vector3.UP*shift)
	world.update_lod(true)
	var places=world.get_node("places")
	for i in 900:
		await frame()
		if i%15!=14:continue
		places.focus(cam.position)
		if i>=29 and places.active.size()>=places.wanted.size() and world.cover.tufts.settled():break
		if i==899:bad+=1
	if id.trim_suffix("Open") in ["gate","board","aft","right","busGate","busRear","ferrySide"]:
		var ferry=world.get_node("boats").afloat[248 if id.begins_with("bus") else (225 if id.begins_with("ferry") else 82)].cabin
		var index={"gate":3,"aft":2,"board":0,"right":1,"busGate":2,"busRear":4,"ferrySide":1}[id.trim_suffix("Open")]
		var target=id.ends_with("Open")
		if ferry.doors[index].open!=target:
			if not ferry.toggle(cam.position,-cam.global_basis.z):bad+=1
			for i in 61:await physics_frame
			if ferry.doors[index].open!=target:bad+=1
	for state in ["day","dusk","rain"] if measure else ["day"]:
		world.sky.hour={"day":14.,"morning":8.,"dusk":18.25,"rain":15.}.get(state,21.)
		world.sky.target_rain=1. if state=="rain" else 0.
		world.sky.rain=world.sky.target_rain

		for i in 8:await frame()
		print("Shot ",id," ",state," ships ",world.get_node("boats").afloat.size()," reflection ",world.get_node("WaterReflection").anchor)
		var img=root.get_texture().get_image()
		var err=img.save_jpg(output+"/"+id+"-"+state+".jpg",.94)
		if err!=OK:bad+=1
		if measure:
			for i in 15:await frame()
			var t=Time.get_ticks_usec()
			var rows=[]
			for i in 101:
				await frame()
				var now=Time.get_ticks_usec()
				rows.append("%s,%s,%s,%s,%s"%[id,state,i,now-t,int(DisplayServer.window_is_focused())])
				t=now
			for row in rows:meter.store_line(row)
			meter.flush()
	world.sky.target_rain=0.
	world.sky.rain=0.


func run():
	seed(765)
	Engine.max_fps=0
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	world=load("res://terrain/world.tscn").instantiate()
	root.add_child(world)
	world.set_process(false)
	world.manual=true
	world.cam.near=.047
	world.sky.rate=0.

	print(RenderingServer.get_video_adapter_name()," ",root.size," ",root.scaling_3d_scale)
	var measure=OS.get_environment("BENCH")=="yes"
	if measure:
		meter=FileAccess.open(output+"/walk.csv",FileAccess.WRITE)
		meter.store_line("id,weather,i,us,focus")
	var subset=OS.get_environment("TARGETS")
	for id in (eyes.keys()):
		if subset=="" or id in subset.split(","):await shot(id,measure)
	if meter:meter.close()
	world.queue_free()
	for i in 6:await process_frame
	print("FAILED ",bad)
	quit(1 if bad else 0)
