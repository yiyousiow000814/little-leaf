extends RefCounted
## Loaded once under the shared world transform. Native CanvasItem culling
## selects the visible subset. Terrain never participates in actor sorting.
var bytes=0
var tiles=0
var page_count=0
var backdrop:ColorRect
var root:Node2D
var material=CanvasItemMaterial.new()

func _init():
 material.blend_mode=CanvasItemMaterial.BLEND_MODE_PREMULT_ALPHA

func load_pages(controller,pngs):
 var textures=[]
 for png in pngs:
  var texture=controller.decode(png,false)
  bytes+=texture.get_width()*texture.get_height()*4
  textures.append(texture)
 page_count+=textures.size()
 return textures

func bind(sprite,ref,textures,terrain):
 sprite.texture=textures[ref[0]]
 sprite.region_enabled=true
 sprite.region_rect=ref[1]
 sprite.region_filter_clip_enabled=not terrain
 sprite.material=material

func install(controller,source):
 var world=controller.world
 var data=source.get_var()
 if not controller.require(data[3]==preload("res://art_units.gd").TILE and data[1]==controller.art._parking_owned(),"Terrain contract mismatch"):return
 var textures=load_pages(controller,data[2][0])
 backdrop=ColorRect.new()
 backdrop.mouse_filter=Control.MOUSE_FILTER_IGNORE
 backdrop.color=preload("res://art_units.gd").GRASS
 backdrop.size=controller.get_viewport().get_visible_rect().size
 controller.add_child(backdrop)
 controller.move_child(backdrop,controller.stage.get_index())
 root=Node2D.new()
 controller.add_child(root)
 controller.move_child(root,controller.stage.get_index())
 world.captured=data[0]
 for row in data[2][1]:
  var sprite=Sprite2D.new()
  sprite.centered=false
  sprite.position=row[0]
  bind(sprite,row[1],textures,true)
  root.add_child(sprite)
  tiles+=1
 world.chunks=tiles

func update(projection):
 if root.transform!=projection:root.transform=projection
