"""Repeat the full-world diagnostic shots, controls, physics and timings.
Use a separate imported project. Does not edit production, push or grant approval.
"""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

HERE=Path(__file__).resolve().parent


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('godot',type=Path)
    ap.add_argument('checkout',type=Path)
    ap.add_argument('output',type=Path)
    ap.add_argument('--steps',nargs='+',default=['joint','approach-new','multi','gates','detail','all-open','neighbor','seams'])
    args=ap.parse_args()
    root=args.output.resolve()
    game=args.checkout.resolve()/'game'
    assert (game/'project.godot').exists() and (game/'.godot/imported').is_dir()
    if game in root.parents or game==root:ap.error('Keep outputs outside game')
    expected=json.loads((HERE/'v7/expected.json').read_text())
    if 'paving-v8' in args.steps:
        import prepare_v8
        revision=subprocess.check_output(['git','-C',game,'rev-parse','HEAD'],text=True).strip()
        prepare_v8.check('origin/audit740',revision)
        subprocess.run(['git','-C',game,'diff','--exit-code','--quiet',revision,'--',*prepare_v8.FILES],check=True)
        root.mkdir(parents=True,exist_ok=True)
        with (root/'walk80-v8.json').open('x',encoding='utf8') as f:
            json.dump(prepare_v8.prepare(),f,ensure_ascii=False)
    jobs={
        'paving-v8':('v7/walk80',[root/'walk80-v8.json']),
        'neighbor':('compare',[HERE/'neighbors.json','approaches']),
        'nborig':('compare',[HERE/'neighbors.json','approaches']),
        'corner':('v7/bypass',[HERE/'v7/walk80.json',HERE/'v7/blocked.json','short']),
        'bypass':('v7/bypass',[HERE/'v7/walk80.json',HERE/'v7/blocked.json']),
        'deck':('v7/walk80',[HERE/'v7/walk80.json',root/'paving/trace.log']),
        'paving':('v7/walk80',[HERE/'v7/walk80.json']),
        'seams':('v7/seams',[]),
        'joint':('compare',[HERE/'shots.json']),
        'approach-new':('compare',[HERE/'approaches.json','approaches']),
        'multi':('multimesh',['-',len(expected)]),
        'gates':('v7/v7',[]),
        'detail':('v7/detail',[HERE/'shots.json']),
        'all-open':('open',[HERE/'shots.json'])
    }
    issues=[]
    for step in args.steps:
        script,extra=jobs[step]
        dest=root/step
        dest.mkdir(exist_ok=False,parents=True)
        if step=='gates':shutil.copyfile(HERE/'v7/expected.json',dest/'expected.json')
        if step=='detail' and not (root/'gates/trace.log').is_file():
            ap.error('detail needs gates/trace.log from this candidate')
        env=dict(os.environ)
        for k,name in [('APPDATA','roaming'),('LOCALAPPDATA','local')]:
            (dest/name).mkdir()
            env[k]=str(dest/name)
        resolution={'paving-v8':'960x540','corner':'960x540','bypass':'960x540','deck':'960x540','paving':'960x540','gates':'960x540','seams':'960x540','multi':'800x450'}.get(step,'1920x1080')
        argv=[args.godot.resolve(),'--path',game,'--windowed','--resolution',resolution,
              '--disable-vsync','--script',HERE/(script+'.gd'),'--']
        if step!='multi':argv.append(dest)
        argv.extend(map(str,extra))
        trace=dest/'trace.log'
        with trace.open('wb') as f:
            result=subprocess.run(argv,cwd=game.parent,env=env,stdout=f,stderr=subprocess.STDOUT,timeout=900)
        lines=trace.read_text(encoding='utf8',errors='replace').splitlines()
        errors=[l for l in lines if 'ERROR:' in l or l.startswith(('FAIL ','BLOCK ','ROUND_STOP '))]
        print(step,'exit',result.returncode,'review lines',len(errors),flush=True)
        if errors or result.returncode:issues.append(step)
    if issues:sys.exit('Inspect logs before approval: '+', '.join(issues))


if __name__=='__main__':main()
