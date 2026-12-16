extends RefCounted
## Offline writer. Sample the terrain artist in world coordinates. No scene
## readback or camera screenshots. Foreground objects cannot enter the tiles.
const Units=preload("res://art_units.gd")
const SIDE=1024
const BORDER=2
const CORE=256
var base=Vector2.ZERO
var parking=false

static func envelope(art)->Rect2:
 var zoom=art.zoom
 var pan=art.pan_offset
 var limits=art.camera_zoom_limits()
 var bounds=Rect2()
 # At each clamp edge the corner is affine in inverse scale. The min/max
 # ordering swaps where the safe viewport and content size intersect.
 for scale in [limits.x,limits.y]:
  for sign in [-1,1]:
   art.zoom=scale
   art.pan_offset=Vector2.ONE*sign*1e7
   art.update_projection()
   var view=preload("res://projected_world.gd").projection(art).affine_inverse()*art.get_viewport_rect()
   bounds=view if not bounds.has_area() else bounds.merge(view)
 art.zoom=zoom
 art.pan_offset=pan
 art.update_projection()
 return bounds.grow(BORDER)

func paint(a):
 a.origin=Vector2.ONE*BORDER-base
 a.ui_scale=1.0
 a.zoom=1.0
 a.tile=Units.TILE
 a.art_transform(Vector2.ZERO)
 # Build contours once in the author's local coordinates. Projecting
 # the tiny curved stop intersections first can collapse narrow polygons.
 var cache=a.background_cache
 if not cache.update(a,a.origin) or not cache.screen_canvas.is_valid():
  push_error("Original terrain painter unavailable")
  return
 RenderingServer.canvas_item_set_visible(cache.screen_canvas,false)

func cut(image:Image,tiles):
 var region=image.get_used_rect()
 if not region.has_area():return
 for y in range(0,SIDE,CORE):
  for x in range(0,SIDE,CORE):
   var key=Vector2i(x,y)
   var core=Rect2i(key+Vector2i.ONE*BORDER,Vector2i.ONE*CORE)
   var outer=core.grow(BORDER)
   if not region.intersects(outer):continue
   var used=image.get_region(outer).get_used_rect()
   if not used.has_area():continue
   var clipped=Rect2i(outer.position+used.position,used.size).grow(1).intersection(core)
   if not clipped.has_area():continue
   var page=image.get_region(clipped.grow(BORDER))
   var offset=base+Vector2(clipped.position)-Vector2.ONE*BORDER
   tiles.append([offset,clipped.size,page.save_png_to_buffer()])

func write(controller,path):
 var art=controller.art
 parking=art._parking_owned()
 var coverage=envelope(art)
 var start=(coverage.position/SIDE).floor()*SIDE
 var end=(coverage.end/SIDE).ceil()*SIDE
 var viewport=SubViewport.new()
 viewport.disable_3d=true
 viewport.transparent_bg=true
 viewport.size=Vector2i.ONE*(SIDE+2*BORDER)
 viewport.render_target_update_mode=SubViewport.UPDATE_DISABLED
 controller.add_child(viewport)
 var artist=art.get_script().new()
 artist.use_retained_geometry=false
 artist.sheet_callback=paint
 artist.ground_art.prepare(controller.game.model)
 viewport.add_child(artist)
 artist.game=controller.game
 var tiles=[]
 for y in range(int(start.y),int(end.y),SIDE):
  for x in range(int(start.x),int(end.x),SIDE):
   base=Vector2(x,y)
   viewport.render_target_update_mode=SubViewport.UPDATE_ONCE
   artist.queue_redraw()
   await RenderingServer.frame_post_draw
   cut(viewport.get_texture().get_image(),tiles)
 artist.sheet_callback=Callable()
 viewport.queue_free()
 var file=FileAccess.open(path,FileAccess.WRITE)
 var packed=preload("res://sprite_pages.gd").build(tiles,true)
 if packed.is_empty() or tiles.is_empty():
  push_error("Terrain packing failed")
  return
 file.store_var([Rect2(start,end-start),parking,packed,Units.TILE])
 file.close()
 print("LAND ",tiles.size()," ",start," ",end)
