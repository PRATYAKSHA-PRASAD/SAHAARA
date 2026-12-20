"""Simulated inbox routing. All names and .invalid contacts are fictional."""
from service.router import distance, LOCAL, INDIA
import time
DIRECTORY=[
 ('Aangan Circle','Patna Junction','Winter outreach','aangan@example.invalid'),
 ('Dawn Collective','Gandhi Maidan','Any','dawn@example.invalid'),
 ('Shared Table','Kankarbagh','Food support desk','table@example.invalid'),
 ('West Neighbours','Danapur','Any','west@example.invalid'),
 ('Capital Care','Delhi','Any','capital@example.invalid'),
 ('Harbour Circle','Mumbai','Any','harbour@example.invalid'),
 ('Lake Friends','Bengaluru','Any','lake@example.invalid'),
 ('East Reach','Kolkata','Any','east@example.invalid')]
SCHEMA="""
CREATE TABLE IF NOT EXISTS outreach(id TEXT PRIMARY KEY, target TEXT, team TEXT, rejected TEXT DEFAULT '', priority INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS sightings(id TEXT PRIMARY KEY, source TEXT);
"""

def directory(area):
    city='Patna' if area in LOCAL else area
    if city not in INDIA and city!='Patna':return []
    local=[entry for entry in DIRECTORY if (entry[1] in LOCAL if city=='Patna' else entry[1]==city)]
    # Synthetic second inbox for a decline demonstration, never a real directory.
    if not local:local.append((city+' Neighbours',city,'Any',''))
    if len(local)==1:local.append((city+' Winter Circle',city,'Any',''))
    return local

def candidates(area,team,skip=()):
    found=[]
    for name,base,scope,address in directory(area):
        km=distance(area,base)
        if scope in ('Any',team) and km<=45 and name not in skip:
            found.append(dict(name=name,base=base,km=round(km,2),address=address))
    return sorted(found,key=lambda p:(p['km'],p['name']))

def send(db,ident,area,team,rejected=''):
    possible=candidates(area,team,rejected.split('|'))
    partner=possible[0] if possible else None
    name=partner['name'] if partner else None
    status='Invited' if partner else 'Needs coordinator'
    db.execute('INSERT OR REPLACE INTO outreach(id,target,team,rejected) VALUES(?,?,?,?)',(ident,name,team,rejected))
    db.execute('UPDATE cases SET status=?,km=? WHERE id=?',(status,partner and partner['km'],ident))
    return status

def respond(db,c,d,accept):
    r=db.execute('SELECT * FROM outreach WHERE id=?',(c['id'],)).fetchone()
    if not r or c['status']!='Invited' or d.get('target')!=r['target']:
        raise ValueError('The invitation changed. Reload the desk.')
    if accept:
        db.execute("UPDATE cases SET status='Acknowledged' WHERE id=?",(c['id'],))
        return {'status':'Acknowledged'}
    return {'status':send(db,c['id'],c['area'],r['team'],r['rejected']+'|'+r['target'])}

def details(db,ident):
    r=db.execute('SELECT target,rejected FROM outreach WHERE id=?',(ident,)).fetchone()
    if not r:return {}
    area=db.execute('SELECT area FROM cases WHERE id=?',(ident,)).fetchone()[0]
    base=next((p[1] for p in directory(area) if p[0]==r['target']),None)
    return dict(target=r['target'],base=base,declined=[n for n in r['rejected'].split('|') if n])

def confirmations(db,area,kind):
    return db.execute("""SELECT COUNT(DISTINCT s.source) FROM cases c JOIN sightings s ON c.id=s.id
         WHERE c.area=? AND c.kind=? AND c.created>? AND c.status IN ('Review','Published','Acknowledged')""",
         (area,kind,time.time()-1800)).fetchone()[0]
