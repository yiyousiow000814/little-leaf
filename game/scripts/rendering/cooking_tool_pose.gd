extends RefCounted
## A compact forearm ends in a wrap grip, separate from the head silhouette.
## The hand follows the forearm; the utensil is held across the palm rather
## than forcing the wrist to point exactly along the steep cooking shaft.
const BACK_REACH=10.5
const UPPER_ARM=5.5
const FOREARM=6.5
const FRONT_REACH=8.5
const StoveLid=preload("res://scripts/gameplay/stove_lid.gd")
const FRY_SECONDS=StoveLid.STROKE

# Blender samples the two paw targets, torso and head at 24 Hz.
static var _keys:Array=[]
static func service_pose(seconds:float)->Array:
 if _keys.is_empty():
  _keys=JSON.parse_string(FileAccess.get_file_as_string("res://assets/furniture/kitchen/crew/cook.json"))
 var t=clampf((seconds+1.5)*24,0,_keys.size()-1)
 var i=floori(t)
 var a=_keys[i]
 var b=_keys[mini(i+1,_keys.size()-1)]
 var row=[]
 for k in 9:row.append(lerpf(a[k],b[k],t-i))
 return row

static func stroke(elapsed_seconds:float,high_pan=false,remaining_seconds=-1.0,strength=1.0)->Dictionary:
 var phase=fposmod(maxf(elapsed_seconds,0.0),FRY_SECONDS)/FRY_SECONDS
 var envelope=smoothstep(0.0,.4,maxf(elapsed_seconds,0.0))*clampf(strength,0.0,1.0)
 if remaining_seconds>=0:envelope*=smoothstep(0.0,.45,remaining_seconds)
 var wave=sin(phase*TAU)*envelope
 return {"phase":phase,"tip_y":.45+wave*.28,"rise":(.35 if high_pan else .38)+wave*.018,"reach":(BACK_REACH if high_pan else FRONT_REACH)+wave*.20,"blade_width":1.0,"load":0.0,"body":Vector2(wave*.16,wave*wave*.10),"stage":"settle","on_food_plane":true,"finish":1.0-envelope}

static func vessel(elapsed_seconds:float,remaining_seconds=-1.0,strength=1.0)->Dictionary:
 var motion=stroke(elapsed_seconds,false,remaining_seconds,strength)
 var envelope=1.0-float(motion.finish)
 var wave=sin(float(motion.phase)*TAU)
 # Pressure release uses the same cook clock and 7.8-second cadence.
 # The lid settles first; emitted steam keeps rising and dissipating.
 var release=StoveLid.vent_age(elapsed_seconds)
 var lift=0.0
 var tilt=0.0
 if release>=0.0 and release<.82:
  lift=smoothstep(0.0,.16,release)*(1.0-smoothstep(.43,.82,release))
  tilt=sin(clampf(release/.82,0.0,1.0)*TAU)*.065*lift
 var steam_age=maxf(elapsed_seconds,0.0) if envelope>0.0 else -1.0
 return {"pot":Vector2(wave*.22,-wave*wave*.35)*envelope,"lid":Vector2(-wave*.16,wave*wave*.18-lift*7.0)*envelope,"lid_tilt":tilt*envelope,"steam":envelope,"steam_age":steam_age,"steam_burst":lift*envelope,"steam_release_age":release}

static func body_weight(elapsed_seconds:float,remaining_seconds=-1.0,strength=1.0)->Vector2:
 return stroke(elapsed_seconds,false,remaining_seconds,strength).body

static func apply_body_weight(legs:Dictionary,elapsed_seconds:float,leg_length=9.5,remaining_seconds=-1.0,strength=1.0)->Dictionary:
 var weight=body_weight(elapsed_seconds,remaining_seconds,strength)
 legs.body+=weight
 for slot in ["near","far"]:
  var foot:Vector2=legs[slot+"_foot"]-weight
  var hip:Vector2=legs[slot+"_hip"]
  hip.y=foot.y-sqrt(maxf(0.0,leg_length*leg_length-pow(foot.x-hip.x,2)))
  legs[slot+"_foot"]=foot;legs[slot+"_hip"]=hip
 return legs

static func pose(shoulder:Vector2,pan:Vector2,elapsed_seconds:float,remaining_seconds=-1.0,strength=1.0)->Dictionary:
 var high_pan=pan.y<shoulder.y-6.0
 var motion=stroke(elapsed_seconds,high_pan,remaining_seconds,strength)
 var neutral_pan:Vector2=pan+motion.body
 var aim=(neutral_pan-shoulder).normalized()
 var facing=signf(aim.x)
 var neutral_rise=.35 if high_pan else .38
 var neutral_reach=BACK_REACH if high_pan else FRONT_REACH
 var neutral_hand=shoulder+Vector2(sqrt(1.0-neutral_rise*neutral_rise)*facing,neutral_rise)*neutral_reach
 # The physical-looking handle no longer grows and shrinks with the tip.
 # A rigid projected spatula pivots from the attached hand; the working edge
 # scrapes the food plane, lifts a small fold, and returns to the same pan.
 var tool_length=neutral_hand.distance_to(neutral_pan+Vector2(0,.45))
 var rise=float(motion.rise)
 var arm_axis=Vector2(sqrt(maxf(0.0,1.0-rise*rise))*facing,rise)
 var reach=float(motion.reach)
 var hand=shoulder+arm_axis*reach
 # A compact bent arm extends for the scrape rather than stretching a rigid
 # rod-like limb. Both anatomical segments keep fixed lengths throughout.
 var along=(UPPER_ARM*UPPER_ARM-FOREARM*FOREARM+reach*reach)/(2.0*reach)
 var bend=sqrt(maxf(0.0,UPPER_ARM*UPPER_ARM-along*along))
 var below=Vector2(-arm_axis.y*facing,absf(arm_axis.x))
 var elbow=shoulder+arm_axis*along+below*bend
 arm_axis=(hand-elbow).normalized()
 var dy=pan.y+float(motion.tip_y)-hand.y
 var contact=hand+Vector2(sqrt(maxf(0.0,tool_length*tool_length-dy*dy))*facing,dy)
 var axis=(contact-hand).normalized()
 var across=Vector2(-axis.y,axis.x)
 var wrist=hand-arm_axis*2.0
 return {"shoulder":shoulder,"elbow":elbow,"hand":hand,"wrist":wrist,"arm_axis":arm_axis,"contact":contact,"pan":pan,"axis":axis,"across":across,"butt":hand-axis*3.2,"neck":contact-axis*2.1,"thumb":hand+axis*.55-across*.95,"motion":motion,"tool_length":tool_length,"neutral_pan":neutral_pan,"high_pan":high_pan}

const WORK_INSET=.32
# The upright rig reaches the lowered grip from inside the same work tile.
const LIVE_WORK_INSET=.39
static func advance(action:String,phase:float)->float:
 if action=="preparing_food":return smoothstep(.04,.49,phase)
 if action=="cooking":return 1.0
 if action=="leaving_stove":return 1.0-smoothstep(0.0,1.0,phase)
 return 0.0

static func grip_pose(near_shoulder:Vector2,far_shoulder:Vector2,target:Vector2,elapsed_seconds:float,remaining_seconds=-1.0,strength=1.0)->Dictionary:
 # Choose the anatomically nearer arm instead of stretching across the torso.
 var use_near=near_shoulder.distance_squared_to(target)<=far_shoulder.distance_squared_to(target)
 var shoulder=near_shoulder if use_near else far_shoulder
 var offset=target-shoulder
 var reach=clampf(offset.length(),absf(UPPER_ARM-FOREARM)+.001,UPPER_ARM+FOREARM-.001)
 var axis=offset.normalized() if offset.length_squared()>.000001 else Vector2.RIGHT
 var hand=shoulder+axis*reach
 var along=(UPPER_ARM*UPPER_ARM-FOREARM*FOREARM+reach*reach)/(2.0*reach)
 var bend=sqrt(maxf(0.0,UPPER_ARM*UPPER_ARM-along*along))
 var side=Vector2(-axis.y,axis.x)
 if side.y<0:side=-side
 var elbow=shoulder+axis*along+side*bend
 var arm_axis=(hand-elbow).normalized()
 var across=Vector2(-arm_axis.y,arm_axis.x)
 return {"use_near":use_near,"shoulder":shoulder,"elbow":elbow,"hand":hand,"wrist":hand-arm_axis*2.0,"arm_axis":arm_axis,"contact":hand,"pan":target,"axis":arm_axis,"across":across,"thumb":hand+arm_axis*.55-across*.95,"motion":stroke(elapsed_seconds,false,remaining_seconds,strength),"grip_target":target,"grip_error":hand.distance_to(target)}
