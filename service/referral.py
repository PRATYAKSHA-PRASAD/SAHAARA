"""Fictional referral destinations. No contacts or delivery side effects."""
if __package__:
    from .router import AREAS
else:
    from router import AREAS

GROUPS = {
    'Clothing & shelter': ('Winter outreach', ['Warm clothing','Blankets','Shelter beds','Welfare check']),
    'Food & water': ('Food support desk', ['Meals','Drinking water']),
    'Health & access': ('Care navigation desk', ['Health support','Mobility assistance','Hygiene supplies']),
    'Child welfare': ('Child support desk', ['Child unwell','Child safety']),
    'Personal safety': ('Safeguarding desk', ['Bullying','Harassment','Unsafe surroundings']),
    'Animal welfare': ('Animal care desk', ['Animal in distress','Animal shelter','Animal food or water']),
    'Community support': ('Community help desk', ['Older person needs help','Other assistance'])
}
DESKS={kind:desk for desk,items in GROUPS.values() for kind in items}
BANDS=('One','2–5','6–10','11+','Unsure')

def handler(event,context):
    if isinstance(event,dict) and set(event)=={'area','kind','needs'}:
        needs=event['needs']
        if (isinstance(needs,list) and 1<len(needs)<=len(DESKS) and all(isinstance(n,str) and n in DESKS for n in needs)
                and len(set(needs))==len(needs) and event['kind']==needs[0]
                and isinstance(event['area'],str) and event['area'] in AREAS):
            desks=list(dict.fromkeys(DESKS[n] for n in needs))
            return {'desk':desks[0] if len(desks)==1 else 'Joint support desk','teams':desks}
        return {'desk':None}
    if (isinstance(event,dict) and set(event)=={'area','kind'}
            and isinstance(event['area'],str) and event['area'] in AREAS
            and isinstance(event['kind'],str)):
        return {'desk':DESKS.get(event['kind'])}
    return {'desk':None}
