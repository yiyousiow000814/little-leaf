"""Boulevard's numbered designs in metres. Overall length, body width and equipped height."""
names="Honey Heather Brioche Cherry Harvest Mochi Juniper Buttercab Tide Rosemary Petal Lagoon Plum Alpine Basil Pearl Dusk Postbox Gelato Florist Dairy Timber Toolbox Parcel Sorbet Fawn Lychee Comet Gull Stream Auburn Woody Campfire Sunday River Checkers Scout Sunbeam Harbor Ember Clover Hook Quarry Mixer Bales Soda Melon Citrus Nectar Marina Pretzel Roast Matcha Library Mist".split()
sizes=[
 (3.76,1.72,1.53),(4.21,1.79,1.61),(4.4,1.85,1.98),(3.46,1.66,1.49),(4.46,1.83,1.83),
 (3.55,1.69,1.64),(4.12,1.80,1.82),(4.28,1.8,1.68),(4.39,1.85,1.97),(3.48,1.66,1.56),
 (3.66,1.75,1.39),(3.66,1.72,1.51),(4.23,1.8,1.54),(4.38,1.82,1.86),(3.47,1.67,1.61),
 (3.31,1.65,1.55),(4.27,1.82,1.75),(4.24,1.82,1.89),(4.3,1.82,2.15),(4.34,1.81,1.86),
 (4.38,1.81,1.88),(4.53,1.84,1.89),(4.26,1.81,2.02),(4.4,1.83,1.93),(3.82,1.79,1.39),
 (4.37,1.83,1.57),(3.29,1.64,1.53),(3.45,1.7,1.47),(4.24,1.81,1.49),(4.40,1.84,1.63),
 (4.12,1.78,1.49),(4.39,1.82,1.69),(4.47,1.86,2.09),(3.98,1.77,1.86),(4.41,1.81,1.84),
 (4.3,1.8,1.68),(4.16,1.82,1.94),(4.35,1.83,1.96),(4.27,1.80,1.75),(4.48,1.87,2.02),
 (4.46,1.85,1.99),(4.48,1.85,1.97),(4.45,1.86,1.91),(4.53,1.87,1.96),(4.38,1.83,1.86),
 (4.32,1.82,1.85),(4.36,1.82,1.87),(4.42,1.82,1.86),(4.33,1.82,1.89),(4.35,1.84,1.91),
 (4.38,1.84,2.08),(4.31,1.82,2.11),(4.37,1.83,2.10),(4.39,1.83,2.04),(4.11,1.76,1.55)]
# Stable survey order. Avoid emergency vehicles and construction machinery in residential courts.
placement=[9,32,33,20,6,8,5,17,2,36,31,48,13,35,7,18,11,34,47,39,38,45,3,46,16,55,53,30,49,26,12,37,21,19,1,25,24,29,14,50,27,4,15,10,28]
assert len(set(placement))==len(placement)==45 and len(names)==len(sizes)==55
def variant(kind,i,compact):return names[placement[i]-1]
def measured():
 import json
 from pathlib import Path
 return json.loads(Path(__file__).with_name('axles.json').read_bytes())
specs={} if 'bpy' in __import__('sys').modules else measured()
