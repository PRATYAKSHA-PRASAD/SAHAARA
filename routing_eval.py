"""Compare nearest-only and capacity-aware choices on deterministic synthetic data."""
from itertools import product
from collections import Counter
from service.router import handler, distance, HUB_AREAS as AREAS

def evaluate():
    outcomes=Counter()
    for area,need,a,b in product(AREAS,range(1,16),[0,1,3,6,12],[0,2,4,8,12]):
        hubs=[dict(id=i,area=place,kind='Blankets',stock=stock)
              for i,(place,stock) in enumerate([('Patna Junction',a),('Gandhi Maidan',b)],1)]
        nearest=min(hubs,key=lambda p:(distance(area,p['area']),p['id']))
        picked=handler(dict(area=area,qty=need,kind='Blankets',partners=hubs),None)['partner']
        eligible=[p for p in hubs if p['stock']>=need]
        outcomes['requests']+=1
        outcomes['nearest_has_capacity']+=int(nearest['stock']>=need)
        if not eligible:
            assert picked is None
            outcomes['unfillable']+=1
        else:
            assert picked is not None
            chosen=hubs[picked-1]
            assert chosen in eligible
            assert distance(area,chosen['area'])==min(distance(area,p['area']) for p in eligible)
            outcomes['eligible_selected']+=1
            outcomes['nearest_short_but_other_eligible']+=int(nearest['stock']<need)
    return dict(outcomes)

if __name__=='__main__':
    for metric,count in sorted(evaluate().items()):print(metric,count)
