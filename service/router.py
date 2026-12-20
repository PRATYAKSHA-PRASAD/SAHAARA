"""Input is deliberately restricted to a coarse area, service and quantity."""
import math

AREAS = {'Patna Junction': (25.603,85.137), 'Gandhi Maidan': (25.620,85.145),
         'Kankarbagh': (25.594,85.161), 'Danapur': (25.620,85.050)}
HUB_AREAS=tuple(AREAS)
from pathlib import Path
import json
AREAS.update(json.loads(Path(__file__).with_name('districts.json').read_text()))
# Coarse cells cover parts of the offline map without named localities.
for row in range(6):
    for col in range(10):
        AREAS[f'Patna zone {chr(65+row)}{col+1}']=(25.655-(row+.5)/60,85.015+(col+.5)*.019)
LOCAL=tuple(AREAS)
INDIA=json.loads(Path(__file__).with_name('india.json').read_text())
AREAS.update({k:v for k,v in INDIA.items() if k not in AREAS})
MAX_QUANTITY = 1_000_000
KINDS = ['Blankets','Shelter beds','Meals','Welfare check']

def distance(a,b):
    x,y = AREAS[a]
    i,j = AREAS[b]
    return 111*math.hypot(x-i,(y-j)*math.cos(math.radians((x+i)/2)))

def handler(event, context):
    """Closest partner that can serve the full request. Break ties by stock."""
    none={'partner':None,'km':None}
    if (not isinstance(event,dict) or not isinstance(event.get('area'),str)
            or event['area'] not in LOCAL or event.get('kind') not in KINDS
            or type(event.get('qty')) is not int or not 1<=event['qty']<=MAX_QUANTITY
            or not isinstance(event.get('partners'),list)):
        return none
    choices=[]
    for p in event['partners']:
        if (isinstance(p,dict) and p.get('kind')==event['kind']
                and isinstance(p.get('area'),str) and p['area'] in AREAS
                and type(p.get('id')) is int and p['id']>0
                and type(p.get('stock')) is int and p['stock']>=event['qty']):
            choices.append((distance(event['area'],p['area']),-p['stock'],p['id']))
    if not choices:
        return none
    km,_,partner=min(choices)
    return {'partner':partner,'km':round(km,2)}
