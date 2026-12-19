"""Private case notes and simulated two-way follow-up. No external delivery."""
import json, re, time, math, threading
from service.referral import DESKS
from service.router import AREAS

_pins={}
_lock=threading.Lock()
SCHEMA="""
CREATE TABLE IF NOT EXISTS reports(id TEXT PRIMARY KEY, needs TEXT, description TEXT, locality TEXT, pending INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS messages(seq INTEGER PRIMARY KEY, id TEXT, role TEXT, body TEXT, stamp REAL);
CREATE INDEX IF NOT EXISTS messages_case ON messages(id,seq);
"""

def clean(value,limit):
    if not isinstance(value,str) or len(value)>limit or re.search(r'@|https?://|www\.|(?:\d[\s.+()-]*){7}|\d{1,3}\.\d{3,}',value,re.I):
        raise ValueError('Use a short fictional description without contacts, coordinates or links.')
    return ' '.join(value.split())

def create(db,ident,d):
    kind=d['kind']
    if kind not in DESKS:return
    needs=d.get('needs',[kind])
    if (not isinstance(needs,list) or not 1<=len(needs)<=len(DESKS) or needs[0]!=kind
        or not all(isinstance(n,str) and n in DESKS for n in needs)
        or len(set(needs))!=len(needs) or (len(needs)>1 and d.get('qty') is not None)):
        raise ValueError('Select distinct private needs for one assessment.')
    db.execute('INSERT INTO reports(id,needs,description,locality) VALUES(?,?,?,?)',
        (ident,json.dumps(needs),clean(d.get('description',''),480),clean(d.get('locality',''),80)))
    if d.get('sharePin') is True:
        pin=d.get('pin')
        if (not isinstance(pin,list) or len(pin)!=2 or not all(type(n) in (float,int) and math.isfinite(n) for n in pin)
            or not 6<=pin[0]<=37.7 or not 68<=pin[1]<=97.6):
            raise ValueError('Choose a valid demo pin in India.')
        lat,lon=AREAS[d['area']]
        if math.hypot(lat-pin[0],lon-pin[1])>1:raise ValueError('Check the pin and area.')
        with _lock:
            expire()
            _pins[ident]=(time.monotonic()+1800,pin)

def expire():
    for k in list(_pins):
        if _pins[k][0]<=time.monotonic():_pins.pop(k,None)

def forget(ident):
    with _lock:_pins.pop(ident,None)

def details(db,ident):
    r=db.execute('SELECT * FROM reports WHERE id=?',(ident,)).fetchone()
    if not r:return {}
    with _lock:
        expire()
        shared=ident in _pins
    return dict(needs=json.loads(r['needs']),description=r['description'],locality=r['locality'],
                pending=r['pending'],shared=shared)

def thread(db,c,op,d,obs):
    ident=c['id']
    if op=='revoke':
        forget(ident)
        return {'shared':False}
    if op=='pin':
        with _lock:
            expire()
            if c['status'] not in ('Referred','Acknowledged','Reserved') or ident not in _pins:
                raise ValueError('No active location for this assignment.')
            end,pin=_pins[ident]
            return {'pin':pin,'seconds':int(end-time.monotonic())}
    if not obs or not obs[0]['consent']:raise ValueError('Messaging is off.')
    if op=='thread':
        return [dict(r) for r in db.execute('SELECT role,body,stamp FROM messages WHERE id=? ORDER BY seq',(ident,))]
    if c['status'] not in ('Referred','Reserved','Acknowledged'):
        raise ValueError('Messages require an active assignment.')
    if op=='verify':
        if not details(db,ident).get('pending') and not obs[0]['question']:
            raise ValueError('No unanswered request.')
        role,body,pending='System','Simulated team verification completed without a reporter response.',0
    else:
        role='Team' if op=='question' else 'Reporter'
        body=clean(d.get('text'),360)
        if not body:raise ValueError('Write a short message.')
        pending=int(role=='Team')
    db.execute('INSERT INTO messages(id,role,body,stamp) VALUES(?,?,?,?)',(ident,role,body,time.time()))
    db.execute('UPDATE reports SET pending=? WHERE id=?',(pending,ident))
    db.execute('UPDATE observations SET question=0 WHERE id=?',(ident,))
    return {'saved':True}
