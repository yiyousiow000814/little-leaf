extends RefCounted
## Dormant until an isolated model explicitly installs a reviewed policy.
## Money and guest identity remain owned by CafeModel.
const ESSENTIAL = ["stove", "beverage", "sink", "table_set"]
const MAX_VALUE = 1000000000
const PAYMENT_LIMIT = 50
const Dining=preload("res://scripts/gameplay/cafe_dining_sets.gd")

static func fresh(first:int, served:int)->Dictionary:
	return {"format":1, "first":first, "served":served, "xp":0, "manual":0,
		"pending":{}, "principal":0, "financed":[]}

static func integer(n, minimum:int=0)->bool:
	return (n is int or n is float) and is_finite(n) and n == floor(n) and n >= minimum and n <= MAX_VALUE

static func valid_policy(model, policy:Dictionary)->bool:
	# Former quotes come only from trusted policy, never from the incoming save.
	var history=policy.get("historical_dining",{})
	if not history is Dictionary:return false
	for kind in history:
		if not kind is String or not model.is_dining_product(kind) or not history[kind] is Array:return false
		for prior in history[kind]:
			if not integer(prior,1):return false
	for key in ["catalog", "floors"]:
		if not policy.get(key) is Dictionary:
			return false
		for price in policy[key].values():
			if not integer(price,1):
				return false
			var step = 5 if price < 100 else (50 if price < 1000 else (100 if price < 10000 else (500 if price < 100000 else 1000)))
			if int(price) % step != 0:
				return false
	var expected = 0
	for entry in model.catalog:
		if not entry.get("hidden",false) and entry.kind != "register":
			if not policy.catalog.has(entry.kind):
				return false
			expected += 1
	if expected != policy.catalog.size() or policy.floors.size() != model.FLOOR_COSTS.size():
		return false
	for key in model.FLOOR_COSTS:
		if not policy.floors.has(key):
			return false
	if not policy.get("curve") is Array or not policy.get("goals") is Array:
		return false
	if policy.curve.is_empty() or policy.curve.size() != policy.goals.size() or policy.curve[0] != 0 or policy.goals[0] != "starter":
		return false
	var last = -1
	var seen = {}
	for i in policy.curve.size():
		var goal = policy.goals[i]
		if not goal is String:return false
		if not integer(policy.curve[i]) or policy.curve[i] <= last or seen.has(goal):
			return false
		if not policy.catalog.has(goal) and goal not in ["starter","parcel"]:
			return false
		seen[goal] = true
		last = policy.curve[i]
	return integer(policy.get("reward"),1) and policy.reward <= 7

static func level(model)->int:
	var result = 0
	for threshold in model.review_policy.curve:
		if model.restaurant.xp >= threshold:
			result += 1
	return result

static func owns_product(model, key:String)->bool:
	if key=="starter":return true
	if key=="parcel":return not model.owned_parcels.is_empty()
	if model.is_dining_product(key):
		for group in model.dining_sets + model.storage.dining_sets:
			if group.variant==Dining.variant_for_product(key):return true
	else:
		for item in model.items + model.storage.items:
			if item.kind==key:return true
	return false

static func goals(model)->Array:
	var result = []
	for i in model.review_policy.goals.size():
		var key = model.review_policy.goals[i]
		var price = model.price_of(key)
		if key == "starter":
			price = 0
		if key == "parcel":
			price = int(model.next_parcel().get("cost",-1))
		var owned=owns_product(model,key)
		# Reaching a milestone and retaining an earlier purchase are independent.
		var unlocked=i < level(model)
		result.append({"goal":key, "owned":owned, "unlocked":unlocked, "accessible":owned or unlocked, "price":price,
			"affordable":price >= 0 and model.coins >= price})
	return result

static func recipe_available(required:Array, ingredients:Array, capabilities:Array, mastered:Array)->bool:
	return required.all(func(k):return k in capabilities) and ingredients.all(func(k):return k in mastered)

# One bounded snapshot per eligible active diner. The service codec owns paid
# state. IDs below the migration fence cannot earn a reward after upgrading.
static func admit(model, guest:Dictionary):
	var state = model.restaurant
	var key = str(int(guest.id))
	if int(guest.id) >= state.first and not guest.paid and not state.pending.has(key):
		state.pending[key] = int(model.review_policy.reward)

static func settle(model, guest:Dictionary):
	var state = model.restaurant
	if not guest.paid or model.served != state.served + 1:
		return
	state.served = model.served
	var key = str(int(guest.id))
	state.xp += int(state.pending.get(key,0))
	state.pending.erase(key)
	# Payroll arrears have priority. Never use a settlement to compound wage debt.
	var available = maxi(0, model.coins-model.wages_due-ceili(model.payroll_accrued))
	var paid = mini(PAYMENT_LIMIT,mini(state.principal,available))
	model.coins -= paid
	state.principal -= paid
	if state.principal == 0:
		state.financed.clear()

static func checked(raw, guests:Array, next:int, served:int, owned:Array)->Dictionary:
	if not raw is Dictionary or raw.size()!=8 or raw.get("format")!=1:
		return {}
	for key in ["first","served","xp","manual","principal"]:
		if not integer(raw.get(key)):
			return {}
	if raw.first < 1 or raw.first > next or raw.served != served or raw.manual > raw.xp or raw.xp-raw.manual > 7*served:
		return {}
	if not raw.get("pending") is Dictionary or not raw.get("financed") is Array:
		return {}
	var result = fresh(int(raw.first),served)
	for key in ["xp","manual","principal"]:
		result[key] = int(raw[key])
	for guest in guests:
		if guest.paid or int(guest.id) < raw.first:
			continue
		var key = str(int(guest.id))
		var reward = raw.pending.get(key)
		if not integer(reward,1) or reward > 7:
			return {}
		result.pending[key] = int(reward)
	if result.pending.size()!=raw.pending.size():
		return {}
	var basis = 0
	var replacements = {}
	for id in raw.financed:
		if not integer(id,1) or int(id) in result.financed:
			return {}
		var matches = owned.filter(func(item):return int(item.id)==int(id) and item.has("paid_cost"))
		if matches.size()!=1:
			return {}
		# Only replace_missing can originate collateral. A paid receipt alone
		# does not make decoration, upgraded seating or duplicate loans valid.
		var item=matches[0]
		var kind=item.get("kind","")
		if item.get("variant","")==Dining.variant_for_product("table_set"):
			kind="table_set"
		if kind not in ESSENTIAL or replacements.has(kind) or not integer(item.paid_cost,1):
			return {}
		replacements[kind]=true
		basis += int(item.paid_cost)
		result.financed.append(int(id))
	if (raw.principal == 0) != result.financed.is_empty() or raw.principal > basis:
		return {}
	return result

static func role(model, kind:String)->String:
	if model.is_dining_product(kind):
		return "table_set"
	return model.service_kind(kind) if model.has_method("service_kind") else kind

static func other_owned(model, kind:String, ignored:int=-1)->bool:
	if kind=="table_set":
		for group in model.dining_sets + model.storage.dining_sets:
			if int(group.id)!=ignored:
				return true
	else:
		for item in model.items + model.storage.items:
			if int(item.id)!=ignored and role(model, item.kind)==kind:
				return true
	return false

static func sale_error(model, id:int)->String:
	var kind = role(model,model.logical_kind(id))
	if id in model.restaurant.financed:
		return "Finish paying for this replacement before selling"
	if kind in ESSENTIAL and not other_owned(model,kind,id):
		return "Store the last service fixture instead of selling it"
	return ""

# Explicit opt-in on a closed, drained draft. The caller confirms the exact
# principal. A normal placement on a detached planner is the only source of
# furniture and paid basis. No borrowed cash ever enters the live wallet.
static func replace_missing(model, kind:String, cell:Vector2i, rot:int, confirmed:int)->bool:
	if model.review_policy.is_empty() or kind not in ESSENTIAL or not model.decoration_session_active or not model.closed_build_ready():
		return false
	var price = model.price_of(kind)
	if confirmed <= 0 or confirmed != price-model.coins or other_owned(model,kind):
		return false
	var shadow = preload("res://scripts/gameplay/cafe_furniture_motion.gd").copy_model(model)
	shadow.coins = price
	var id = model._next_item_id
	if not shadow.place(kind,cell.x,cell.y,rot) or shadow.coins!=0:
		return false
	model.items.assign(shadow.items)
	model.dining_sets.assign(shadow.dining_sets)
	model._next_item_id = shadow._next_item_id
	model.coins = 0
	model.restaurant.principal += confirmed
	model.restaurant.financed.append(id)
	model.last_error = ""
	model.last_event = "Replacement · %d coins due"%model.restaurant.principal
	model._notify()
	return true
