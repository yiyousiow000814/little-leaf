extends RefCounted
## Presentation-only register and short gestures. Reads progress; never settles.
# Review candidate: lower the body three pixels, translating equipment intact.
const WORKTOP_HEIGHT=26.0
static func height(source_height:float)->float:
 return source_height*WORKTOP_HEIGHT/29.0 if source_height<29.0 else source_height-(29.0-WORKTOP_HEIGHT)
static func guest_action(guest:Dictionary,service:Dictionary={})->String:
 if not guest.get("mobility",{}).is_empty():return "walking"
 if guest.phase=="paying":return "paying"
 if guest.phase=="checkout_wait":return "idle"
 if not bool(guest.get("seated",false)):return "walking"
 # Service phases describe what the kitchen owes this guest, not a job
 # performed by the guest. Waiting diners must never inherit a chef tool.
 if guest.phase=="cooking":return "waiting_meal"
 if guest.phase=="drinking":
  var cup_ready=bool(service.get("drink_done",false)) and str(service.get("drink_owner",""))=="table" and not bool(service.get("dishes_collected",false))
  return "drinking" if cup_ready else "waiting_drink"
 if guest.phase=="eating":
  # Match the tabletop renderer's legacy fallback only when ownership is
  # absent. An explicit kitchen/staff/cleared owner must never look served.
  var plate_ready=str(service.get("plate_owner","table"))=="table" and not bool(service.get("dishes_collected",false))
  return "eating" if plate_ready else "waiting_meal"
 return str(guest.phase)
static func guest_progress(game,guest:Dictionary)->float:
 if guest.phase!="paying":return 0.0
 for staff in game.staff_states:
  if staff.job_kind=="take_payment" and int(staff.job_guest_id)==int(guest.id) and int(staff.job_token)==int(guest.checkout_token):return clampf(float(staff.job_elapsed)/game.Checkout.PAYMENT_SECONDS,0,1)
 return 0.0
# The immutable source is shared. Each live artist registers its own four directions.
const RegisterFrames=preload("res://scripts/rendering/asset_frames.gd")
const REGISTER_FILE="res://assets/furniture/daybook.frames"
const REGISTER_SHA="963b32b05bb483c93eb71ccb4303c11b1ab99f64ede43ae5eb972122d01ec34d"
static var _cabinet

static func prepare_register()->bool:
 if _cabinet!=null:return true
 if not FileAccess.file_exists(REGISTER_FILE) or FileAccess.get_sha256(REGISTER_FILE)!=REGISTER_SHA:return false
 var frames=RegisterFrames.new()
 var bundle=bytes_to_var(FileAccess.get_file_as_bytes(REGISTER_FILE))
 if not bundle is Dictionary or not frames.load_pack(bundle):return false
 var source=frames.assets.get("register")
 if source==null or source.footprint!=Vector2i.ONE or source.directions.size()!=4:return false
 for facing in source.directions:
  if not facing.has("idle"):return false
  var body=facing.idle.sample(0.0)
  if body.size()!=1 or body[0].slot!="body":return false
  var marks=body[0].cell.anchors
  if not marks.has("guest") or not marks.has("clerk"):return false
 _cabinet=source.directions
 return true

## Authenticated source for staging. Does not admit a cabinet into any artist.
static func prepared_daybook_cell(rotation:int):
 if rotation<0 or rotation>=4 or not prepare_register():return null
 return _cabinet[rotation].idle.frames[0][0].cell

static func install_register(artist:Node2D):
 if not artist.daybook_register_admitted or artist.installed_idle_layers.has("register"):return
 if prepare_register():artist.installed_idle_layers["register"]=_cabinet

static func daybook_cell(artist,rotation:int):
 if not is_instance_valid(artist) or not "installed_idle_layers" in artist:return null
 var cells=artist.installed_idle_layers.get("register")
 if cells==null:return null
 return cells[posmod(rotation,4)].idle.frames[0][0].cell

static func contact_surface(rotation:int,cashier:bool,artist=null)->Vector2:
 var cell=daybook_cell(artist,rotation)
 if cell!=null:return cell.anchors.clerk if cashier else cell.anchors.guest
 var q=Vector2(0,-.48 if cashier else .51).rotated(posmod(rotation,4)*PI/2)
 return Vector2((q.x-q.y)*34,(q.x+q.y)*17-height(30.0 if cashier else 31.2))
static func payment_inset(heading:Vector2,rotation:int,cashier:bool,artist=null)->float:
 # Solve short-arm contact by approaching the near counter edge, never by
 # stretching a limb. The pad remains inside the full-cell top. Choose
 # the outward quadratic root, and verify the actual shoe polygon in QA.
 var d=heading.normalized();var mirror=-1.0 if d.x-d.y<0 else 1.0;var back=d.x+d.y<0
 var axis=Vector2((d.x-d.y)*39*mirror,(d.x+d.y)*19.5)
 var surface=contact_surface(rotation,cashier,artist);surface.x*=mirror
 var near=Vector2(7,-24) if back else Vector2(-7,-24)
 var far=Vector2(-6,-26.5) if back else Vector2(6,-26.5)
 var best=.43
 var found=false
 for shoulder in [near,far]:
  var offset=surface-shoulder;var aa=axis.length_squared();var bb=2.0*axis.dot(offset);var cc=offset.length_squared()-10.5*10.5
  var disc=bb*bb-4.0*aa*cc
  if aa<.001 or disc<0:continue
  for t in [(-bb+sqrt(disc))/(2.0*aa),(-bb-sqrt(disc))/(2.0*aa)]:
   var inset=1.0-t
   if inset>=.10 and inset<=.43+0.001 and (not found or inset<best):best=inset;found=true
 return best
static func payment_pose(near:Vector2,far:Vector2,reach:Vector2,progress:float,cashier:bool)->Dictionary:
 var use_near=absf(near.distance_to(reach)-10.5)<=absf(far.distance_to(reach)-10.5)
 var shoulder=near if use_near else far
 var rest=Vector2(1,10).angle();var aim=(reach-shoulder).angle()
 var raised=smoothstep(.06,.32,progress)*(1.0-smoothstep(.78,.98,progress))
 var tap=sin(clampf((progress-.40)/.24,0,1)*TAU)*.035 if cashier else 0.0
 var hand=shoulder+Vector2.from_angle(lerp_angle(rest,aim,raised)+tap)*10.5
 return {"use_near":use_near,"hand":hand,"contact":progress>=.32 and progress<=.78,"target":reach,"length":10.5}
static func hand_prop(artist,hand:Vector2,progress:float,cashier:bool):
 if cashier or progress<.12 or progress>.88:return
 # A refused live pose cannot mix old paper with the signed cabinet family.
 if daybook_cell(artist,0)!=null:return
 var corners=[hand+Vector2(-2.5,-1.5),hand+Vector2(2.5,-1.5),hand+Vector2(2.5,1.5),hand+Vector2(-2.5,1.5)]
 artist.rounded_poly(corners,.6,"e5c889")
 artist.line(hand+Vector2(-1.8,-.4),hand+Vector2(1.8,-.4),"889e82",.65)
static func draw_register(f,artist:Node2D,p:Vector2,rotation:int,id:int):
 var cell=daybook_cell(artist,rotation)
 if cell!=null and artist.has_method("art_draw_texture_rect_region"):
  var rect=Rect2(p+cell.bounds.position,cell.bounds.size)
  artist.art_draw_texture_rect_region(cell.texture,rect,cell.region,Color(1,1,1,artist.opacity))
  return true
 f.a=artist;f.origin=p;f.turn=posmod(rotation,4);f.checkout_height=true
 # Checkout uses a plain customer-facing panel, not the generic storage
 # cabinet's doors/handles. Keep its palette and terminal orientation;
 # no drawer seam is painted through the rear views either.
 f.box(0,0,f.CABINET_TILE_SPAN,f.CABINET_TILE_SPAN,0,29,"e7d7ad","b7a77e","968965","b7a77e")
 f.box(0,-.10,.43,.38,29,33,"8faaa0","759487","637f73")
 f.box(0,-.47,.22,.08,29,30,"c8d5bc","8ca092","728a7d")
 f.top_ellipse(0,-.48,30,.037,.020,"e4d99e")
 f.box(0,.48,.22,.12,29,31,"d4c995","a2976c","8b835f")
 f.top_ellipse(0,.51,31.2,.045,.024,"779d88")
 var state=register_visual_state(artist,id)
 var light=state.light;var recent=state.recent
 # Local -Z is the employee side. Keep the keys on that side of the
 # employee-facing screen, with both seated on the existing till base.
 # The receipt leaves the customer side of the terminal. In employee views
 # it is behind the tall screen, just as the keys are on its near side.
 # Keep those pieces in depth order instead of painting the paper last.
 var employee_visible=Vector2(0,-1).rotated(f.turn*PI/2).dot(Vector2.ONE)>0
 var parts=["receipt","screen","keys"] if employee_visible else ["keys","screen","receipt"]
 for part in parts:
  if part=="keys":
   for x in [-.085,0,.085]:
    for z in [-.22,-.15]:
     # A shallow side and smaller face separate the keys from the till base
     # without changing their centers or the short cashier contact gesture.
     f.top_ellipse(x,z,33.15,.027,.020,"637f73")
     f.top_ellipse(x,z,33.4,.024,.017,"eee1bd")
     f.top_ellipse(x-.004,z-.003,33.43,.012,.006,"f6eaca")
   f.top_ellipse(.145,-.1,33.3,.024,.024,light)
  elif part=="receipt":
   if recent:
    var extension=.12
    f.face([f.point(-.05,.15,33.25),f.point(.07,.15,33.25),f.point(.07,.15+extension,33.25),f.point(-.05,.15+extension,33.25)],"fff5d8",.25)
  else:
   f.box(0,.035,.34,.10,33,39,"a4bbb0","668476","567064")
   if employee_visible:
    f.face([f.point(-.13,-.021,34),f.point(.13,-.021,34),f.point(.13,-.021,37.8),f.point(-.13,-.021,37.8)],"526f62",.5)
    f.face([f.point(-.112,-.022,34.45),f.point(.112,-.022,34.45),f.point(.112,-.022,37.35),f.point(-.112,-.022,37.35)],"d4e1b7",.35)
    for x in [-.075,-.015,.045]:
     f.edge(f.point(x,-.023,36.45),f.point(x+.038,-.023,36.45),"779d88",.65)
    f.edge(f.point(-.075,-.023,35.3),f.point(.075,-.023,35.3),"a4bbb0",.45)
 f.checkout_height=false
 return true

static func register_visual_state(artist:Node2D,id:int)->Dictionary:
 if daybook_cell(artist,0)!=null:return {"daybook":true}
 var recent=false;var paying=false
 if "game" in artist and is_instance_valid(artist.game):
  var game=artist.game
  for staff in game.staff_states:
   if staff.job_kind=="take_payment" and int(staff.station_id)==id and staff.art_action=="taking_payment":paying=true
  for guest in game.model.customers:
   if guest.paid and int(guest.get("checkout_register_id",-1))==id and guest.phase=="leaving" and float(guest.elapsed)<1.2:recent=true
 var light="79ac78" if recent else ("e2c973" if paying else "526f62")
 return {"light":light,"recent":recent}
