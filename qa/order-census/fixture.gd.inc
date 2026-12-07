func build_fixture()->bool:
 # Same retained control construction order and values; no business shortcuts.
 game.cafe_intro.finish()
 game.paused = true;game.model.coins = 10000000
 game.model.items = game.model.items.filter(func(item):return item.kind not in ["table","chair"])
 while not game.model.next_parcel().is_empty():
  if not require(game.model.expand(),"Expansion: " + game.model.last_error): return false
 var cells = []
 for z in [3,6,9,12,15]:
  for x in [2,5,11]: cells.append(Vector2i(x,z))
 for z in [3,6,9,12,15]: cells.append(Vector2i(14,z))
 for z in [3,6,9,12,15]: cells.append(Vector2i(17,z))
 for x in [2,5,11,14,17]: cells.append(Vector2i(x,0))
 for index in REQUESTED.seats:
  if not require(game.model.place("table_set",cells[index].x,cells[index].y,0,[]),"Seat setup: " + game.model.last_error): return false
 for pos in [Vector2i(13,1),Vector2i(15,1)]:
  if not require(game.model.place("stove",pos.x,pos.y,0,[]),"Stove setup: " + game.model.last_error): return false
 for item in game.model.items:
  if item.kind=="register":
   if not require(game.model.move(int(item.id),7,7,0,[]),"Register setup: " + game.model.last_error): return false
 game.model.rebuild_dining_sets();game.model._notify();game._rebuild_room();game._rebuild_furniture();game._update_people();game._sync_staff_duty()
 report["layout_access_issues"] = game.model.layout_access_issues()
 if not require(report.layout_access_issues.is_empty(),"Layout contains inaccessible station/seat"): return false
 var reachable = 0
 for pair in game.model._seating_pairs():
  if not game.model.guest_access_for(int(pair.chair_id),true,Vector2(-1.5,12.5),12.5,int(pair.table_id)).is_empty(): reachable += 1
 report["reachable_seats"] = reachable
 if not require(reachable==REQUESTED.seats,"Not all seating routes reachable"): return false
 for role in ["chef","chef","waiter","waiter","waiter","cleaner","cleaner"]:
  if not require(game.model.hire_staff(role),"Staff setup: " + game.model.last_error): return false
 game.model.cooks = 6;game.model.waiters = 8;game.model.cleaners = 7
 game.model.duty_targets = {"chef":6,"waiter":8,"cleaner":7,"cashier":1};game.model.duty_counts = game.model.duty_targets.duplicate()
 game._update_people();game._sync_staff_duty()
 game.model.customers.clear();game.model.outside_queue.clear();game.model.operating_open = true
 for batch in int(ceil(REQUESTED.guests/2.0)):
  game.model._spawn_walkers(mini(2,REQUESTED.guests-game.model.customers.size()))
  for guest in game.model.customers:
   var chair = game.model.get_item(int(guest.chair_id));var table = game.model.get_item(int(guest.table_id))
   guest.phase = "ordering";guest.elapsed = 0.0;guest.duration = game.model.ORDER_TAKING_SECONDS;guest.x = chair.x+.5;guest.z = chair.z+.5
   guest.seated = true;guest.admitted = true;guest.waiting = false;guest.route = [];guest.route_index = 0;guest.heading = Vector2(table.x-chair.x,table.z-chair.z);guest.dismounting = false
 if not require(game.model.customers.size()==REQUESTED.guests,"Population setup failed"): return false
 game.model.operating_open = false
 game.model.first_guest_pending = false;game._sync_service_guests();game._update_people()
 for z in range(18):
  for x in range(18):
   if game.floor_tasks.messes.size()<REQUESTED.litter: game.floor_tasks.spawn(Vector2i(x,z),"banana" if (x+z)%2==0 else "crumbs")
 if not require(game.floor_tasks.messes.size()==REQUESTED.litter,"Litter spawn setup failed"): return false
 var traffic = game.illustration.road_traffic
 while traffic.cars.size()<REQUESTED.cars:
  var index = traffic.cars.size();traffic.cars.append({"position":Vector2(traffic.LANES[index%2],-65.0+fmod(index*19.0,140.0)),"direction":1 if index%2==0 else -1,"color":"a2b3b3"})
 game.illustration.zoom = 1.0;game.illustration.pan_offset = Vector2.ZERO;game.illustration.update_projection(false)
 report["setup"] = {"customers":game.model.customers.size(),"staff":game.staff_states.size(),"roster":game.model.staff_roster(),"items":game.model.items.size(),"tables":game.model._seating_pairs().size(),"litter":game.floor_tasks.messes.size(),"ambient_cars":traffic.cars.size(),"width":game.model.width,"depth":game.model.depth,"operating_open":false,"road_visible":traffic.road_visible(game.illustration.origin,game.illustration.tile,game.illustration.render_view_rect())}
 return require(report.setup=={"customers":30,"staff":22,"roster":{"cashier":1,"chef":6,"cleaner":7,"waiter":8},"items":67,"tables":30,"litter":12,"ambient_cars":64,"width":18,"depth":18,"operating_open":false,"road_visible":true},"Setup differs from retained high-load fixture")

