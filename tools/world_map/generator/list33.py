# every place with vehicles on it (fire engines, snow ploughs, ambulances, lorries, buses) has a way in from the road
import re as _re
_s=open('/tmp/h/late27.py').read();_s=_re.search(r'^def _lotway\(.*?(?=^\S)',_s,_re.S|_re.M).group(0).replace("'van','truck')","'van','truck','plow','firetruck','ambulance','gtruck','lorry','bus','cranecar','cartrans')").replace("if n<2 or","if n<1 or").replace("if d>45","if d>32").replace("def _lotway","def _lotway2")
exec(_s,globals())
_Q27['ways into car places']=0
try: _lotway2(False)
except Exception as _e: import traceback;print('list33 failed',traceback.format_exc()[-500:])
print('list33',_Q27['ways into car places'])
