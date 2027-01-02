LM_=sorted({re.sub('_(玻璃|灯)$','',k) for k in M if k.startswith('lm_')})
os.makedirs(OUTD+'/../动',exist_ok=True);_od=OUTD;OUTD=OUTD+'/../动'
for k in LM_:glb(k[3:],S_(k+'(_玻璃|_灯)?'))
OUTD=_od;json.dump({k[3:]:[round(float(v),3) for v in (-LMOVE[k][2],LMOVE[k][1],LMOVE[k][0])] if k in LMOVE else None for k in LM_},open(OUTD+'/../lift_move.json','w'),ensure_ascii=False)
