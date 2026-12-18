import os, sqlite3, secrets, re, shutil, subprocess, json, time
from contextlib import closing
from pathlib import Path
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from service.router import handler, AREAS, KINDS

ROOT=Path(__file__).resolve().parent
DB=ROOT/'local.sqlite'
KEY=secrets.token_urlsafe(12)
SAM=os.getenv('SAHAARA_SAM') in ('1','wsl')
WSL=os.getenv('SAHAARA_SAM')=='wsl'
HAZARDS=['Dense fog','Blocked road','Closed facility']
SEED=[('Sunrise Desk','Patna Junction','Blankets',1),('River Hub','Gandhi Maidan','Blankets',12),
      ('East House','Kankarbagh','Shelter beds',6),('West House','Danapur','Shelter beds',10),
      ('Community Kitchen','Patna Junction','Meals',40)]

def init():
    with closing(sqlite3.connect(DB)) as db, db:
        db.executescript("""
        CREATE TABLE IF NOT EXISTS partners(id INTEGER PRIMARY KEY,name,area,kind,stock INTEGER CHECK(stock>=0));
        CREATE TABLE IF NOT EXISTS offers(id TEXT PRIMARY KEY, partner INTEGER, qty INTEGER, created REAL, status TEXT);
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
    ['','one एक ek','two दो do','three तीन teen','four चार chaar char','five पांच पाँच paanch panch'])
    for w in group.split()}

def draft(message):
    text=' '.join(message.casefold().strip(' .!?।').split())
    def manual():
        raise ValueError('Choose one area, service and quantity manually. Check all fields.')
    # Preserve signed numbers, ranges and decimals as reasons to defer.
    text=re.sub(r'(?<=[^\d\s])[,ः:](?=\s)', ' ', text)
    if re.search(r'[-−/.,+–]',text):
        manual()
    areas=[]
    for area,hindi in AREA_NAMES.items():
        for name in (area.lower(),hindi):
            text,count=re.subn(r'(?<!\S)'+re.escape(name)+r'(?!\S)',' ',text)
            areas.extend([area]*count)
    tokens=text.split()
    kinds=[k for k,words in SERVICES.items() if set(words.split()).intersection(tokens)]
    allowed=set('par mein me ko ke liye hai chaiye में पर है को के लिए near needs need chahiye चाहिए please for at in'.split())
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
    # A Windows SAM process cannot see the Linux daemon's Unix socket.
    cmd=['sam','local','invoke','Match','-e','-']
    env=dict(os.environ,SAM_CLI_TELEMETRY='0',AWS_EC2_METADATA_DISABLED='true')
    if WSL:
        distro=os.getenv('SAHAARA_WSL_DISTRO','Ubuntu-20.04')
        user=os.getenv('SAHAARA_WSL_USER','root')
        identity=['-u',user] if user else []
        cmd=['wsl.exe','-d',distro,*identity,'--','env',
             'SAM_CLI_TELEMETRY=0','AWS_EC2_METADATA_DISABLED=true']+cmd
    else:
        cmd[0]=shutil.which('sam') or 'sam'
    try:
        run=subprocess.run(cmd,input=json.dumps(event),text=True,capture_output=True,
                           timeout=100,check=True,cwd=ROOT,env=env)
        result=json.loads(run.stdout)
    except (OSError, subprocess.SubprocessError, ValueError) as err:
        raise ValueError('SAM failed. Check Docker and run the sample invocation. Case stays open.') from err
    if result!=handler(event,None):
        raise ValueError('Unexpected SAM result. Case stays open.')
    print('SAM local Match verified',result,flush=True)
    return result

def match_input(db,ident):
    case=db.execute("SELECT area,kind,qty,status FROM cases WHERE id=?",(ident,)).fetchone()
    if not case or case['status']!='Review' or case['kind'] not in KINDS:
        raise ValueError('Action unavailable. Reload the desk.')
    return dict(area=case['area'],kind=case['kind'],qty=case['qty'],
                partners=[dict(r) for r in db.execute('SELECT id,kind,stock,area FROM partners')])

def reserve(db,ident):
    # Release the read snapshot before starting the potentially slow container.
    db.execute('BEGIN')
    snapshot=match_input(db,ident)
    db.commit()
    result=match(snapshot)

    # A dismissal, competing reservation or closer donation may have won the race.
    db.execute('BEGIN IMMEDIATE')
    current=match_input(db,ident)
    if handler(current,None)!=result:
        raise ValueError('Availability changed. Reload the desk and retry matching.')
    if result['partner'] is None:
        raise ValueError('No single partner has enough capacity. Case stays open for review.')
    qty=current['qty']
    changed=db.execute('UPDATE partners SET stock=stock-? WHERE id=? AND kind=? AND stock>=?',
                       (qty,result['partner'],current['kind'],qty))
    if changed.rowcount!=1:
        raise ValueError('Stock changed. Reload the desk.')
    db.execute("UPDATE cases SET partner=?,km=?,status='Reserved' WHERE id=?",
               (result['partner'],result['km'],ident))
    return dict(status='Reserved',engine='SAM local verified' if SAM else 'Local Python')

def action(op,d,key=''):
    if op in ('desk','accept','resolve','publish','dismiss','credit','decline') and not (isinstance(key,str) and key.isascii() and secrets.compare_digest(key,KEY)):
        raise ValueError('Enter the desk key printed in your terminal.')
    if op=='draft':
        return draft(str(d.get('message','')))
    with closing(sqlite3.connect(DB,timeout=110)) as db, db:
        db.row_factory=sqlite3.Row
        if op=='accept':
            return reserve(db,d.get('id',''))
        db.execute('BEGIN' if op in ('public','desk','track') else 'BEGIN IMMEDIATE')
        def rows(sql,args=()):
            return [dict(r) for r in db.execute(sql,args)]
        partners=rows('SELECT * FROM partners')
        if op=='public':
            return dict(areas=list(AREAS),kinds=KINDS,hazards=HAZARDS,partners=partners,
                        alerts=rows("SELECT area,kind FROM cases WHERE status='Published' AND created>?",(time.time()-7200,)),
                        engine='AWS SAM local (configured)' if SAM else 'Local Python')
        ident=d.get('id','')
        if op=='offer':
            partner,qty=d.get('partner'),d.get('qty')
            if (type(qty)!=int or not 1<=qty<=100 or type(partner)!=int or
                not any(p['id']==partner and p['kind'] in ('Blankets','Meals') for p in partners)):
                raise ValueError('Choose a donation hub and 1 to 100 units.')
            ident='offer-'+secrets.token_urlsafe(16)
            db.execute("INSERT INTO offers VALUES(?,?,?,?,'Review')",(ident,partner,qty,time.time()))
        offers_sql='''SELECT o.*,p.kind,p.area,1 AS offer FROM offers o
                      JOIN partners p ON p.id=o.partner'''
        if op=='desk':
            pending=rows(offers_sql+" WHERE o.status='Review' ORDER BY o.created DESC")
            return pending+rows("SELECT * FROM cases WHERE status IN ('Review','Reserved') ORDER BY created DESC")
        if op in ('track','offer','credit','decline') and str(ident).startswith('offer-'):
            found=rows(offers_sql+' WHERE o.id=?',(ident,))
            if not found:
                raise ValueError('Check your tracking code.')
            offer=found[0]
            if op in ('track','offer'):
                return {k:offer[k] for k in ('id','area','kind','qty','status','offer')}
            if offer['status']!='Review':
                raise ValueError('Offer already reviewed.')
            status='Accepted' if op=='credit' else 'Declined'
            if op=='credit':
                db.execute('UPDATE partners SET stock=stock+? WHERE id=?',(offer['qty'],offer['partner']))
            db.execute('UPDATE offers SET status=? WHERE id=?',(status,ident))
            return dict(status=status)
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
        else:
            raise ValueError('Action unavailable. Reload the desk.')
        db.execute('UPDATE cases SET status=? WHERE id=?',(status,ident))
        return dict(status=status)

class Web(BaseHTTPRequestHandler):
    def reply(self,code,body,mime='application/json'):
        self.send_response(code)
        self.send_header('Content-Type',mime+'; charset=utf-8')
        self.send_header('Cache-Control','no-store')
        self.send_header('X-Content-Type-Options','nosniff')
        self.send_header('X-Frame-Options','DENY')
        self.end_headers()
        self.wfile.write(body)
    def do_GET(self):
        if self.path=='/favicon.ico':
            self.reply(204,b'')
        elif self.path=='/':
            self.reply(200,(ROOT/'index.html').read_bytes(),'text/html')
        else:
            self.send_error(404)
    def do_POST(self):
        try:
            length=self.headers.get('Content-Length','')
            if not length.isascii() or not length.isdigit() or len(length)>4:
                raise ValueError('Invalid request.')
            n=int(length)
            origins=(None, f'http://127.0.0.1:{self.server.server_port}', f'http://localhost:{self.server.server_port}')
            if self.headers.get_content_type()!='application/json' or not 0<n<=4096 or self.headers.get('Origin') not in origins:
                raise ValueError('Use the local app.')
            try:
                d=json.loads(self.rfile.read(n))
            except ValueError as err:
                raise ValueError('Invalid request.') from err
            if not isinstance(d,dict):
                raise ValueError('Invalid data.')
            result=action(self.path[1:],d,self.headers.get('X-Desk',''))
            self.reply(200,json.dumps(result).encode())
        except ValueError as err:
            self.reply(400,json.dumps({'error':str(err)}).encode())
        except Exception:
            self.reply(500,b'{"error":"Check your local setup and SAM configuration."}')

def serve():
    try:
        server=ThreadingHTTPServer(('127.0.0.1',8765),Web)
    except OSError as err:
        raise SystemExit('Cannot bind to 127.0.0.1:8765. Check for another running demo.') from err
    with server:
        init()
        print('Simulation inventory:',[(p['name'],p['stock']) for p in action('public',{})['partners']])
        print('Open http://127.0.0.1:8765   |   Desk key:',KEY,flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass

if __name__=='__main__':
    import argparse
    import tempfile
    parser=argparse.ArgumentParser()
    parser.add_argument('--fresh',action='store_true',help='Use a temporary rehearsal database')
    if parser.parse_args().fresh:
        with tempfile.TemporaryDirectory() as folder:
            DB=Path(folder)/'rehearsal.sqlite'
            print('Temporary rehearsal. Changes expire on exit. Existing local.sqlite stays untouched.')
            serve()
    else:
        serve()
