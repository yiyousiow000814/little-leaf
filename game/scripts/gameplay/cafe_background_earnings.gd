extends RefCounted
## Observed operating income only. A hide is a transient same-session offer;
## a durable authority must accept the wallet change before it is spendable.
const FORMAT="little_leaf.background_earnings.v1"
const WINDOW_USEC=300000000
const MIN_ACTIVE_USEC=60000000
const CLOCK_DRIFT_USEC=2000000
const MAX_UNPAID_STEP_USEC=16667
const MAX_POINTS=96000
const MAX_COINS=1000000000
var _context=""
var _open:Dictionary={}
var _anchor_mono=-1
var _anchor_wall=-1
var _last_mono=-1
var _head=0
var _size=0
var _ends=PackedInt64Array()
var _active=PackedInt64Array()
var _receipts=PackedInt64Array()
var _cashiers=PackedInt32Array()
var _wages=PackedFloat64Array()

static func valid_receipt(value:Variant)->bool:
 if not value is Dictionary or value.size()!=3 or value.get("format")!=FORMAT:return false
 var id=value.get("id")
 var amount=value.get("amount")
 if not id is String or id.length()!=32 or id.to_lower()!=id:return false
 for index in 32:
  if not "0123456789abcdef".contains(id[index]):return false
 return (amount is int or amount is float) and is_finite(float(amount)) and floor(float(amount))==float(amount) and amount>0 and amount<=MAX_COINS

static func receipt(id:String,amount:int)->Dictionary:
 return {"format":FORMAT,"id":id,"amount":amount}

func _clear():
 _open.clear();_head=0;_size=0;_anchor_mono=-1;_anchor_wall=-1;_last_mono=-1

func bind(context:String):
 if _context==context:return
 _context=context
 _clear()

func cancel_interval():
 _open.clear()

func observe_clock(at:int,wall:int)->bool:
 if at<0 or wall<=0:return false
 if _last_mono>=0 and (at<_last_mono or wall<_anchor_wall or absi((wall-_anchor_wall)-(at-_anchor_mono))>CLOCK_DRIFT_USEC):
  _clear()
  _last_mono=at;_anchor_mono=at;_anchor_wall=wall
  return false
 _last_mono=at
 if _anchor_mono<0:
  _anchor_mono=at;_anchor_wall=wall
 return true

func _prune(cut:int):
 while _size>0 and _ends[_head]<=cut:
  _head=(_head+1)%MAX_POINTS;_size-=1

func record(at:int,wall:int,seconds:float,revenue:int,cashiers:int,incurred_wages:float,unpaid_usec:int=0):
 if _context=="" or not observe_clock(at,wall) or not _open.is_empty():return
 # Never manufacture play from clock gaps, malformed state or a long stall.
 if not is_finite(seconds) or seconds<=0.0 or seconds>1.0 or not is_finite(incurred_wages) or incurred_wages<0.0 or revenue<0 or cashiers<0 or (revenue==0)!=(cashiers==0):return
 # Observe the actual paired clocks above. Place the completed step on
 # its paid boundary, at most one engine tick before that observation; a
 # render callback can carry an unpaid fraction into the next frame.
 if unpaid_usec<0 or unpaid_usec>MAX_UNPAID_STEP_USEC or unpaid_usec>at:return
 var paid_end=at-unpaid_usec
 var active_us=roundi(seconds*1000000.0)
 if active_us<1:return
 if _ends.is_empty():
  _ends.resize(MAX_POINTS);_active.resize(MAX_POINTS);_receipts.resize(MAX_POINTS)
  _cashiers.resize(MAX_POINTS);_wages.resize(MAX_POINTS)
 _prune(at-WINDOW_USEC)
 if _size>0:
  var previous=_ends[(_head+_size-1)%MAX_POINTS]
  # No duplicated frame, compressed catch-up or overlapping time samples.
  if previous>=paid_end:return
  active_us=mini(active_us,paid_end-previous)
 if _size==MAX_POINTS:
  # The configured capacity covers up to 320 distinct measured frames/sec.
  # Missing evidence can never be substituted with an optimistic estimate.
  _clear()
  return
 var index=(_head+_size)%MAX_POINTS
 _ends[index]=paid_end;_active[index]=active_us;_receipts[index]=revenue
 _cashiers[index]=cashiers;_wages[index]=incurred_wages;_size+=1

func sample(at:int)->Dictionary:
 var cut=at-WINDOW_USEC
 _prune(cut)
 var time=0
 var revenue=0
 var cashiers=0
 var wages=0.0
 for index in _size:
  var i=(_head+index)%MAX_POINTS
  var end=_ends[i]
  if end>at:break
  # Cashier income is an actual ledger event at the sample's end; operating
  # time and wage cost are clipped to their overlap with the approval window.
  var eligible=mini(_active[i],end-cut)
  if eligible<=0:continue
  time+=eligible;revenue+=_receipts[i];cashiers+=_cashiers[i]
  wages+=_wages[i]*float(eligible)/float(_active[i])
 return {"active_usec":time,"cashier_revenue":revenue,"cashiers":cashiers,"wages":wages}

func hide(context:String,fence:String,at:int,wall:int)->bool:
 if not _open.is_empty():return false
 bind(context)
 if context=="" or fence=="" or not observe_clock(at,wall):return false
 var actual=sample(at)
 if actual.active_usec<MIN_ACTIVE_USEC or actual.cashiers<1:return false
 var net=float(actual.cashier_revenue)-float(actual.wages)
 if net<=0.0:return false
 _open={"context":context,"fence":fence,"mono":at,"wall":wall,"active_usec":int(actual.active_usec),"net":net}
 return true

func return_visible(context:String,fence:String,at:int,wall:int)->Dictionary:
 var previous=_open.duplicate()
 cancel_interval()
 if previous.is_empty() or context=="" or previous.context!=context or previous.fence!=fence or context!=_context:return {}
 var hidden=at-int(previous.mono)
 if hidden<=0 or wall<int(previous.wall) or absi((wall-int(previous.wall))-hidden)>CLOCK_DRIFT_USEC or not observe_clock(at,wall):return {}
 var award=float(hidden)*float(previous.net)*.75/float(previous.active_usec)
 if not is_finite(award) or award<1.0 or award>MAX_COINS:return {}
 var id=Crypto.new().generate_random_bytes(16).hex_encode()
 var mark=receipt(id,floori(award))
 if not valid_receipt(mark):return {}
 return {"receipt":mark,"context":context,"fence":fence}
