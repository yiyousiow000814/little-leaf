"""Check the shipped White Crane pool and Hongyan suspension-bridge geometry."""
import json
import sys
from pathlib import Path

import numpy as np
import shapely as sh

import crane_moat
import topo
from audit import verify
from check_regions import check_ground
from replant import GAME,read_block


def triangles(folder,stream,material):
    meta=json.loads((folder/f'{stream}.json').read_bytes())
    for i,parts in enumerate(meta['streams']):
        with (folder/f'{stream}{i:02}.bin').open('rb') as fp:
            for k,_ in parts:
                v=read_block(fp,k!=material)
                for _ in range(3):
                    read_block(fp,True)
                if k==material:
                    yield v.reshape(-1,3,3).astype(float)


def check(design):
    for town in ['kiln','crane']:
        folder=GAME/'town'/town
        earth=verify(folder,'earth')
        doors=check_ground(folder,earth,verify(folder,'houses')['anchors'])
        for stream in ['yards','fixtures','town_traffic','leaves','streets']:
            verify(folder,stream)
        print(town,'entrances',doors)
    topo._dir=design/'白鹤城'/'地图'
    topo.bounds=(*earth['origin'],*np.add(earth['origin'],earth['size']))
    topo.plots=list(topo._rows('地块'))
    water=np.concatenate(list(triangles(folder,'earth','Water')))
    centres=water.mean(axis=1)
    reaches=list(crane_moat.reaches(topo))
    assert len(reaches)==13
    for polygon,elevation in reaches:
        inner=sh.contains_xy(polygon.buffer(-.025),centres[:,0],centres[:,2])
        faces=water[inner]
        assert len(faces) and np.max(abs(faces[:,:,1]-elevation))<.001
        print('moat',elevation,len(faces))
    deck=np.concatenate(list(triangles(GAME/'town/kiln','town_traffic','traffic')))
    deck=deck.reshape(-1,3)
    for y,z in [(6809.4,189.7),(6775.8,188.5),(6742.2,189.7)]:
        x=15168.4+(6809.4-y)/67.2
        near=deck[(abs(deck[:,0]-x)<1.22)&(abs(deck[:,2]-y)<.27)]
        assert len(near)>0 and np.min(abs(near[:,1]-z))<.01
        print('bridge',x,y,z)


if __name__=='__main__':
    check(Path(sys.argv[1]))
