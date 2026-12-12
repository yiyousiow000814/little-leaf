extends "res://tests/service/service_clock_replay.gd"
## Matched interventions. All times in this suite are 1/120 second ticks.

func first_difference(a:Array,b:Array)->int:
 for i in mini(a.size(),b.size()):
  if a[i]!=b[i]:return i
 return -1 if a.size()==b.size() else mini(a.size(),b.size())

func matched(simulation:int,presentation:int)->Dictionary:
 var r=await replay(simulation,presentation)
 check(r.commands==[[9000,"close"],[9600,"pause, save and reload"],[10200,"open"]],"exact command boundaries")
 check(r.presentation_contacts==["collecting_plate","collecting_drink"],"both pickup contacts sampled at "+str([simulation,presentation]))
 return r

func run():
 var profile=OS.get_environment("XDG_DATA_HOME")
 var args=OS.get_cmdline_user_args()
 if profile=="" or not OS.get_user_data_dir().begins_with(profile+"/") or not args.has("--fresh-review") or not args.has("--visual-qa") or not args.has("--skip-intro") or not args.has("--skip-tutorial"):
  printerr("Requires a disposable profile and review-only launch flags");quit(2);return
 root.size=Vector2i(1360,880)
 var control=await matched(60,60)
 var observations=[]
 var previous_mixed={}
 for rate in [15,120,0,0]:
  var sample=await matched(60,rate)
  var first=first_difference(control.steps,sample.steps)
  check(first<0 and control.initial==sample.initial and control.events==sample.events and control.payments==sample.payments,"presentation changed simulation at frame "+str(first))
  if rate==0:
   if not previous_mixed.is_empty():check(sample==previous_mixed,"mixed presentation replay")
   previous_mixed=sample
  observations.append([rate,sample.presentation_updates,sample.payment_tick,first])
 var variation=[]
 for rate in [15,120,0]:
  var sample=await matched(rate,60)
  check(sample.initial==control.initial and sample.payments==control.payments,"same starting state and settlement")
  if rate==0:
   var repeat=await matched(rate,60)
   check(sample==repeat,"mixed simulation replay at frame "+str(first_difference(sample.steps,repeat.steps)))
  var first=first_difference(control.events,sample.events)
  var difference=[]
  if first>=0:
   for stream in [control.events,sample.events]:
    difference.append(stream[first] if first<stream.size() else null)
  variation.append({"simulation_hz":rate,"payment_tick":sample.payment_tick,"first_difference":difference,"phases":sample.phases})
 print("CLOCK_SEPARATION_RESULT ",JSON.stringify({"checks":checks,"failures":failures,"seed":REPLAY_SEED,"tick_hz":120,"control_digest":control.digest,"control_payment":control.payment_tick,"presentation":observations,"variation":variation}))
 quit(0 if failures.is_empty() else 1)
