extends RefCounted

# The ordinary contract checks the real card and world input paths. The
# extensions share existing artwork and never enter the shipped catalog.
static func install(model,markup:int=0)->Array:
 var variants=[]
 for source in model.catalog.duplicate():
  if source.kind not in ["plant","lamp","bookshelf","divider"]:continue
  var finishes=["ash","walnut"]
  if source.kind in ["plant","lamp"]:finishes.append("oak")
  for finish in finishes:
   var entry=source.duplicate(true)
   entry.kind="fixture_"+source.kind+"_"+finish
   entry.name=finish.capitalize()+" "+source.kind.capitalize()
   entry.price=41+variants.size()+markup
   entry.decor_art=source.kind
   model.catalog.append(entry)
   variants.append(entry)
 return variants

static func reveal(suite,kind):
 var game=suite.game
 var shop=game.compact_ui.shop_ui
 var index=game.catalog_products.find(kind)
 suite.check(index>=0,kind+" indexed in active shelf")
 game.catalog_scroll.scroll_horizontal=roundi(index*shop.product_stride)
 await suite.process_frame
 var card=game.catalog_cards.get(kind)
 suite.check(card!=null and game.catalog_scroll.get_global_rect().grow(.5).encloses(card.get_global_rect()),kind+" fully visible after scrolling")
 return card

static func verify(suite):
 var game=suite.game
 var model=game.model
 suite.fixture([])
 game._set_catalog_mode("Shop")
 game._set_catalog_category("Decor")
 game._update_ui()
 for frame in 5:await suite.process_frame
 var bounds={}
 for kind in ["plant","lamp","bookshelf","divider"]:
  var original=await reveal(suite,kind)
  if original==null:return
  bounds[kind]=original.get_child(0).get_child(0).get_child(0).get_meta("thumbnail_visual_bounds")
 var first=model._next_item_id
 for spec in game.variants:
  var card=await reveal(suite,spec.kind)
  if card==null:return
  var icon=card.get_child(0).get_child(0).get_child(0)
  suite.check(card.visible and card.accessibility_name==spec.name and icon.icon_kind==spec.decor_art,spec.kind+" Shop appearance and identity")
  suite.check(icon.has_meta("thumbnail_visual_bounds") and icon.get_meta("thumbnail_visual_bounds")==bounds[spec.decor_art],spec.kind+" thumbnail fit")
  card.pressed.emit()
  suite.check(game.selected_kind==spec.kind,spec.kind+" exact Shop choice")
  game._cancel_selection()
  var id=model._next_item_id
  suite.check(model.place(spec.kind,4,4),spec.kind+" purchased")
  for turn in 4:
   suite.check(model.move(id,4,4,turn),spec.kind+" rotate "+str(turn))
   var point=game.illustration.iso(4.5,4.5)
   var body=game.illustration.iso(4.5,4.5,12)
   suite.check(model.item_at(4,4).id==id and game.interaction.pick_furniture(body)==id,spec.kind+" placement and body "+str(turn))
   # The pot covers the pivot. A wall-aligned shelf exposes it on two facings.
   var clear=spec.decor_art=="divider" or (spec.decor_art=="bookshelf" and turn in [0,3])
   suite.check(game.interaction.pick_furniture(point)==(-1 if clear else id) and game.illustration.hit_item(point-Vector2(0,52)*game.illustration.ui_scale*game.illustration.zoom)==id,spec.kind+" floor and raised hit "+str(turn))
  suite.check(model.store_item(id),spec.kind+" owned stock")
 game._set_catalog_mode("Storage")
 game._update_ui()
 for frame in 5:await suite.process_frame
 for index in game.variants.size():
  var spec=game.variants[index]
  var card=await reveal(suite,spec.kind)
  if card==null:return
  var icon=card.get_child(0).get_child(0).get_child(0)
  suite.check(card.visible and card.accessibility_name==spec.name and icon.icon_kind==spec.decor_art and game.catalog_stock[spec.kind]==1,spec.kind+" Storage appearance and unique quantity")
  card.pressed.emit()
  suite.check(game.selected_kind==spec.kind and game.selected_stored_id==first+index and game.rotation_step==3,spec.kind+" exact owned ID and angle")
  game._cancel_selection()
 var cosmetic=game.variants[0]
 for unsupported in ["stove","beverage","rug","table",game.variants[1].kind,42]:
  cosmetic.decor_art=unsupported
  suite.check(model.furniture_art_kind(cosmetic.kind)==cosmetic.kind and model.service_kind(cosmetic.kind)==cosmetic.kind,"decor cannot impersonate "+str(unsupported))
 cosmetic.decor_art="plant"
 cosmetic.workstation="stove"
 suite.check(model.furniture_art_kind(cosmetic.kind)=="stove" and model.service_kind(cosmetic.kind)=="stove","station contact and thumbnail take precedence")
 cosmetic.erase("workstation")
