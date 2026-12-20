"""Offline routing policy for human-reviewed public infrastructure issues."""
if __package__:
    from .router import AREAS
else:
    from router import AREAS

DESKS = {
    'Fallen tree': 'Road access desk',
    'Road closure': 'Road access desk',
    'Construction': 'Road maintenance desk',
    'Open manhole': 'Sanitation desk',
    'Thunderstorm': 'Travel advisory desk',
    'Felt shaking': 'Safety review desk',
    'Dense fog': 'Travel advisory desk',
    'Blocked road': 'Road access desk',
    'Closed facility': 'Service directory desk',
    'Street waste': 'Sanitation desk',
    'Overflowing drain': 'Sanitation desk',
    'Waterlogging': 'Drainage desk',
    'Broken streetlight': 'Street lighting desk',
    'Unsafe footpath': 'Road maintenance desk',
    'Road damage': 'Road maintenance desk'
}

def handler(event, context):
    # Reject anything outside the public schema, even a valid issue with extra data.
    if not isinstance(event,dict) or set(event) != {'area','kind'}:
        return {'desk':None}
    area,kind=event['area'],event['kind']
    if not isinstance(area,str) or area not in AREAS or not isinstance(kind,str):
        return {'desk':None}
    return {'desk':DESKS.get(kind)}
