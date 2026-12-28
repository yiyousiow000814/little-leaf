"""Eye-level and elevated review cameras, in source coordinates."""
ANGLES={
 4:[('Main',10694,6822,10697,6817,1.73,1.34),('Market',10746,6880,10722,6833,36,0),('Fruit',10691,6836,10695,6841,1.64,1.35),('School',10664,6770,10655,6754,3,4),('Fuel',10873,6796,10867,6811,2,2.7),('Road',10721,6871,10673,6860,2,2.8),('Clinic',10716,6920,10737,6917,1.7,3.4)],
 3:[('Main',7769,5024,7755,5038,1.75,3.8),('Hive',7842,5225,7812,5188,7.2,.9),('School',7764,5082,7746,5071,2.1,3.8),('Fish',7786,5007,7791,5016,1.72,2.11),('Tea',7758,5024,7757,5035,1.68,2.5),('Cherry',7882,5122,7820,5130,32,1)],
 2:[('Main',6474,7026,6482,7013,1.73,3.4),('Pond',6474,7002,6443,6971,5,1),('School',6361,6918,6351,6897,2,3),('Orchard',6570,6795,6460,6850,29,2)]
}

def frames(region,area,houses,objects,z,hard,occupied):
    a,b,c,d=area.bounds
    x,y=area.centroid.coords[0]
    r=max(c-a,d-b)
    rows=[('Village',x+.06*r,y+.42*r,x,y,r*.61,0),('Survey',x,y,x,y,630,0)]
    rows+=ANGLES[region]
    rows.append(('Night',*rows[2][1:]))
    return {key:[[x,z(x,y)+h,y],[u,z(u,v)+k,v]] for key,x,y,u,v,h,k in rows}
