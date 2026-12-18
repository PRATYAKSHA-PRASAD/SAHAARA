"""Input is deliberately restricted to a coarse area, service and quantity."""
import math

AREAS = {'Patna Junction': (25.603,85.137), 'Gandhi Maidan': (25.620,85.145),
         'Kankarbagh': (25.594,85.161), 'Danapur': (25.620,85.050)}
KINDS = ['Blankets','Shelter beds','Meals']

def distance(a,b):
    x,y = AREAS[a]
    i,j = AREAS[b]
    return round(111*math.hypot(x-i,(y-j)*math.cos(math.radians((x+i)/2))),2)

def handler(event, context):
    """Closest partner that can serve the full request. Break ties by stock."""
    choices=[]
    for p in event['partners']:
        if p['kind']==event['kind'] and p['stock']>=event['qty']:
            choices.append((distance(event['area'],p['area']),-p['stock'],p['id']))
    if not choices:
        return {'partner':None,'km':None}
    km,_,partner=min(choices)
    return {'partner':partner,'km':km}
