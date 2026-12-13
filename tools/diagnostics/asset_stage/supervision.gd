extends RefCounted
## Replay-only evidence. Never sample the GPU or compress a frame during timing.
var stamps=[]
var frozen={}
var ticks=0
var montage:Image
var arm=""
var replay=false
var fault=false
var overlay:CanvasLayer
var failures=[]
var probes={}
var full=[]
var revision=""
var details={}
var nonce=""

func phase(label):
 var now=Time.get_unix_time_from_system()
 stamps.append([label,now,Engine.get_frames_drawn()])
 print("LEAF_PHASE ",arm," ",label," ",now," ",revision)
 if not OS.has_feature("web"):
  DisplayServer.window_set_title("Little Leaf · "+arm+" · "+label)

func setup(controller,mode):
 nonce=Crypto.new().generate_random_bytes(16).hex_encode()
 arm=mode
 revision=FileAccess.get_file_as_string("res://candidate.sha").strip_edges()
 replay=arm.begins_with("watch_") or arm.begins_with("fault_")
 fault=arm.begins_with("fault_")
 phase("preparation")
 var names=[]
 var stem=arm.split("_")[-1]
 var live=stem.contains("L")
 var suffix="_live.bin" if live else ".bin"
 if stem.begins_with("G") and not stem.ends_with("Z") and not stem.ends_with("bake"):
  for key in ["ground_scene","terrain","detail","dining","ground"]:names.append(key+suffix)
 elif stem=="JEi":names=["joint.bin","terrain.bin","detail.bin","dining.bin"]
 elif stem in ["W104Ek","W104Vk"]:names=["land104.bin","terrain.bin"]
 elif stem.begins_with("W") and stem.ends_with("Ek"):
  names=["land"+suffix,"terrain"+suffix]
 elif stem in ["QE","QLE"]:names=["shift.bin" if live else "world.bin"]
 if arm.contains("planes_"):names.append_array(["cafe_planes.bin","steam.bin"])
 if arm.contains("sheets_"):names.append("traffic.bin")
 if arm.contains("native_"):names.append("terrain"+suffix)
 if arm.contains("steam_"):names.append("steam.bin")
 if arm.contains("split_"):names.append("exterior"+("_live" if live else "")+".json")
 for name in names:
  details[name]=FileAccess.get_sha256("res://"+name)
  controller.require(details[name].length()==64,"Missing asset "+name)
 if replay:montage=Image.create_empty(1700,1650,false,Image.FORMAT_RGB8)

func prepare(controller):
 phase("service pre-roll · hidden art")
 overlay=CanvasLayer.new()
 overlay.layer=120
 controller.add_child(overlay)
 var curtain=ColorRect.new()
 curtain.color=Color("23382c")
 curtain.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
 overlay.add_child(curtain)
 var text=Label.new()
 text.text="Little Leaf   /   "+arm+"\nPreparing service   ·   1,410 setup frames\nArtwork hidden   ·   timing disabled"
 text.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
 text.vertical_alignment=VERTICAL_ALIGNMENT_CENTER
 text.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
 text.add_theme_font_size_override("font_size",24)
 overlay.add_child(text)

func restore():
 overlay.hide()
 overlay.queue_free()
 phase("service pre-roll · restore 30")

func check(controller):
 ticks+=1
 var i=controller.tick-48
 if i<0:return
 if controller.job in ["E","V"]:
  if not controller.stage.is_visible_in_tree() or (controller.terrain and not controller.terrain.root.is_visible_in_tree()):
   failures.append(i)
 if not fault:return
 # One deliberately broken frame per class. Establish the pixel footprint
 # against the matching replay. No timing receipt may use these modes.
 if i in [23,24]:
  controller.stage.modulate.a=0.0 if i==23 else 1.0
  controller.terrain.root.modulate.a=controller.stage.modulate.a
 if i in [42,43]:
  for id in controller.roster:controller.roster[id][0].modulate.a=0.0 if i==42 else 1.0
 if i in [67,68,86,87]:
  for row in controller.order:
   var name=row[1]
   if i in [67,68] and (name.begins_with("item") or name.begins_with("chair_back")):
    row[2].modulate.a=0.0 if i==67 else 1.0
   if i in [86,87] and name.begins_with("built_wall"):
    row[2].modulate.a=0.0 if i==86 else 1.0
 if i in [101,102]:controller.terrain.root.modulate.a=0.0 if i==101 else 1.0
 if i==20:
  for car in controller.cars:car.hide()
 if i==110:
  for id in controller.roster:frozen[id]=controller.roster[id][0].transform
 if i==111:
  for id in controller.roster:
   if id in frozen:controller.roster[id][0].transform=frozen[id]
 if i in [120,121]:
  for id in controller.roster:controller.roster[id][17].modulate.a=0.0 if i==120 else 1.0

func sample(controller,i):
 var image=controller.get_viewport().get_texture().get_image()
 if i in [0,74,149]:
  var bytes=image.save_png_to_buffer()
  if OS.has_feature("web"):probes[str(i+48)]=Marshalls.raw_to_base64(bytes)
  else:image.save_png(OS.get_environment("PERF_OUTPUT")+"/"+str(i+48)+".png")
 # Full-resolution evidence is independent of the review montage.
 # Keep even a single off-grid changed pixel. The only variable UI is FPS.
 image.convert(Image.FORMAT_RGB8)
 var label=image.get_region(Rect2i(0,100,110,60))
 image.fill_rect(Rect2i(0,100,110,60),Color.BLACK)
 var context=HashingContext.new()
 context.start(HashingContext.HASH_SHA256)
 context.update(image.get_data())
 full.append(context.finish().hex_encode())
 image.blit_rect(label,Rect2i(0,0,110,60),Vector2i(0,100))
 image.resize(170,110,Image.INTERPOLATE_NEAREST)
 montage.blit_rect(image,Rect2i(0,0,170,110),Vector2i((i%10)*170,(i/10)*110))

func finish(report):
 phase("finished")
 report["end_ticks"]=ticks
 report["supervision"]={"run_id":nonce,"scenario":arm,"source":revision,"phases":stamps,"hidden":failures,"assets":details}
 if replay:
  report["full"]=full
  report["captures"]=probes
  var png=montage.save_png_to_buffer()
  if OS.has_feature("web"):report["film"]=Marshalls.raw_to_base64(png)
  else:montage.save_png(OS.get_environment("PERF_OUTPUT")+"/film.png")
