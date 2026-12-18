import os, sqlite3, secrets, re, shutil, subprocess, json, time
from contextlib import closing
from pathlib import Path
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from service.router import handler, AREAS, KINDS

ROOT=Path(__file__).resolve().parent
DB=ROOT/'local.sqlite'
KEY=secrets.token_urlsafe(12)
SAM=os.getenv('SAHAARA_SAM')=='1'
HAZARDS=['Dense fog','Blocked road','Closed facility']
SEED=[('Sunrise Desk','Patna Junction','Blankets',1),('River Hub','Gandhi Maidan','Blankets',12),
      ('East House','Kankarbagh','Shelter beds',6),('West House','Danapur','Shelter beds',10),
      ('Community Kitchen','Patna Junction','Meals',40)]

def init():
    with closing(sqlite3.connect(DB)) as db, db:
        db.executescript("""
        CREATE TABLE IF NOT EXISTS partners(id INTEGER PRIMARY KEY,name,area,kind,stock INTEGER CHECK(stock>=0));
        CREATE TABLE IF NOT EXISTS cases(id TEXT PRIMARY KEY,area,kind,qty,created,status,partner,km,flag);
        """)
        db.executemany("INSERT OR IGNORE INTO partners VALUES(?,?,?,?,?)",[(i,*r) for i,r in enumerate(SEED,1)])


AREA_NAMES = dict(zip(AREAS, ['पटना जंक्शन','गांधी मैदान','कंकड़बाग','दानापुर']))
SERVICES = {
    'Blankets': 'blanket blankets kambal कंबल कम्बल',
    'Meals': 'meal meals khana खाना भोजन',
    'Shelter beds': 'bed beds shelter आश्रय बिस्तर',
}
NUMBERS = {w:i for i,group in enumerate(
    ['','one एक ek','two दो do','three तीन teen','four चार chaar','five पांच पाँच paanch'])
    for w in group.split()}

def draft(message):
    text=' '.join(message.casefold().strip(' .!?।').split())
    def manual():
        raise ValueError('Choose one area, service and quantity manually. Check all fields.')
    if re.search(r'[-−/.,+–]',text):
        manual()
    areas=[]
    for area,hindi in AREA_NAMES.items():
        for name in (area.lower(),hindi):
            text,count=re.subn(r'(?<!\S)'+name+r'(?!\S)',' ',text)
            areas.extend([area]*count)
    tokens=text.split()
    kinds=[k for k,words in SERVICES.items() if set(words.split()).intersection(tokens)]
    allowed=set('par mein में पर needs need chahiye चाहिए please for at in'.split())
    numbers=[]
    for token in tokens:
        if token.isdecimal():
            numbers.append(int(token))
        elif token in NUMBERS:
            numbers.append(NUMBERS[token])
        elif token not in allowed and not any(token in words.split() for words in SERVICES.values()):
            manual()
    if len(areas)!=1 or len(kinds)!=1 or len(numbers)!=1 or not 1<=numbers[0]<=100:
        manual()
    return dict(area=areas[0],kind=kinds[0],qty=numbers[0])

def match(event):
    if not SAM:
        return handler(event,None)
    run=subprocess.run([shutil.which('sam') or 'sam','local','invoke','Match','-e','-'],
        input=json.dumps(event),text=True,capture_output=True,timeout=100,check=True,cwd=ROOT)
    return json.loads(run.stdout)

def action(op,d,key=''):
    if op in ('desk','accept','resolve','publish','dismiss') and key!=KEY:
        raise ValueError('Enter the desk key printed in your terminal.')
    if op=='draft':
        return draft(str(d.get('message','')))
    with closing(sqlite3.connect(DB,timeout=110)) as db, db:
        db.row_factory=sqlite3.Row
        db.execute('BEGIN IMMEDIATE')
        def rows(sql,args=()):
            return [dict(r) for r in db.execute(sql,args)]
        partners=rows('SELECT * FROM partners')
        if op=='public':
            return dict(areas=list(AREAS),kinds=KINDS,hazards=HAZARDS,partners=partners,
                        alerts=rows("SELECT area,kind FROM cases WHERE status='Published' AND created>?",(time.time()-7200,)),
                        engine='AWS SAM local' if SAM else 'Local Python')
        if op=='desk':
            return rows("SELECT * FROM cases WHERE status IN ('Review','Reserved') ORDER BY created DESC")
        ident=d.get('id','')
        if op=='new':
            area,kind,qty=d.get('area'),d.get('kind'),d.get('qty')
            if area not in AREAS or kind not in KINDS+HAZARDS or type(qty)!=int or not 1<=qty<=100:
                raise ValueError('Select an area, service and quantity from 1 to 100.')
            if kind in HAZARDS:
                qty=1
            duplicate=bool(rows("SELECT id FROM cases WHERE area=? AND kind=? AND created>? AND status!='Dismissed'",(area,kind,time.time()-1800)))
            ident=secrets.token_urlsafe(16)
            db.execute("INSERT INTO cases VALUES(?,?,?,?,?,'Review',NULL,NULL,?)",(ident,area,kind,qty,time.time(),duplicate))
        found=rows('SELECT * FROM cases WHERE id=?',(ident,))
        if not found:
            raise ValueError('Check your tracking code.')
        c=found[0]
        if op in ('track','new'):
            return {k:c[k] for k in ('id','area','kind','qty','status')}
        if op=='resolve' and c['status']=='Reserved':
            status='Resolved'
        elif c['status']=='Review' and op=='dismiss':
            status='Dismissed'
        elif c['status']=='Review' and op=='publish' and c['kind'] in HAZARDS:
            status='Published'
        elif c['status']=='Review' and op=='accept' and c['kind'] in KINDS:
            result=match(dict(area=c['area'],kind=c['kind'],qty=c['qty'],partners=partners))
            if not result['partner']:
                raise ValueError('No single partner has enough capacity. Case stays open for review.')
            db.execute('UPDATE partners SET stock=stock-? WHERE id=?',(c['qty'],result['partner']))
            db.execute('UPDATE cases SET partner=?,km=? WHERE id=?',(result['partner'],result['km'],ident))
            status='Reserved'
        else:
            raise ValueError('Action unavailable. Reload the desk.')
        db.execute('UPDATE cases SET status=? WHERE id=?',(status,ident))
        return dict(status=status)

class Web(BaseHTTPRequestHandler):
    def reply(self,code,body,mime='application/json'):
        self.send_response(code)
        self.send_header('Content-Type',mime+'; charset=utf-8')
        self.send_header('Cache-Control','no-store')
        self.end_headers()
        self.wfile.write(body)
    def do_GET(self):
        if self.path=='/':
            self.reply(200,(ROOT/'index.html').read_bytes(),'text/html')
        else:
            self.send_error(404)
    def do_POST(self):
        try:
            n=int(self.headers.get('Content-Length',0))
            if self.headers.get_content_type()!='application/json' or not 0<n<=4096 or self.headers.get('Origin') not in (None,'http://127.0.0.1:8765'):
                raise ValueError('Use the local app.')
            d=json.loads(self.rfile.read(n))
            if not isinstance(d,dict):
                raise ValueError('Invalid data.')
            result=action(self.path[1:],d,self.headers.get('X-Desk',''))
            self.reply(200,json.dumps(result).encode())
        except ValueError as err:
            self.reply(400,json.dumps({'error':str(err)}).encode())
        except Exception:
            self.reply(500,b'{"error":"Check your local setup and SAM configuration."}')

if __name__=='__main__':
    init()
    print('Open http://127.0.0.1:8765   |   Desk key:',KEY,flush=True)
    ThreadingHTTPServer(('127.0.0.1',8765),Web).serve_forever()
