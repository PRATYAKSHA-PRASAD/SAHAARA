import os, sqlite3, secrets, re, shutil, subprocess, json, time
from contextlib import closing
from pathlib import Path
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from service.router import handler, AREAS, KINDS, MAX_QUANTITY
from context_local import weather, capabilities, infer
from service import referral
from service.router import LOCAL, INDIA, distance
import conversations as chat
import outreach
from service.civic import handler as route, DESKS
import groq_guide

ROOT=Path(__file__).resolve().parent
groq_guide.load_dotenv(ROOT)
DB=ROOT/'local.sqlite'
KEY=os.environ.get('SAHAARA_DESK_KEY') or secrets.token_urlsafe(12)
if not KEY.isascii() or not KEY.isprintable() or KEY.strip()!=KEY or len(KEY)<12:
    raise SystemExit('Use a private desk key with at least 12 printable ASCII characters and no surrounding spaces.')
SAM=os.getenv('SAHAARA_SAM') in ('1','wsl')
WSL=os.getenv('SAHAARA_SAM')=='wsl'
HAZARDS=list(DESKS)
BULK_THRESHOLD=100
MAX_SAFE_INTEGER=2**53-1  # Exact integer range in the browser.
SEED=[('Sunrise Desk','Patna Junction','Blankets',1),('River Hub','Gandhi Maidan','Blankets',12),
      ('East House','Kankarbagh','Shelter beds',6),('West House','Danapur','Shelter beds',10),
      ('Community Kitchen','Patna Junction','Meals',40),
      ('Night Outreach','Gandhi Maidan','Welfare check',4)]

def init():
    with closing(sqlite3.connect(DB)) as db, db:
        db.executescript(chat.SCHEMA+outreach.SCHEMA)
        db.executescript("""
        CREATE TABLE IF NOT EXISTS partners(id INTEGER PRIMARY KEY,name,area,kind,stock INTEGER CHECK(stock>=0));
        CREATE TABLE IF NOT EXISTS decisions(id TEXT PRIMARY KEY,desk TEXT,engine TEXT,changed REAL);
        CREATE TABLE IF NOT EXISTS observations(id TEXT PRIMARY KEY, band TEXT, consent INTEGER, question INTEGER DEFAULT 0, outcome TEXT DEFAULT '');
        CREATE TABLE IF NOT EXISTS requested_supplies(id TEXT, kind TEXT, PRIMARY KEY(id,kind));
        CREATE TABLE IF NOT EXISTS allocated_offers(id TEXT PRIMARY KEY, team TEXT);
        CREATE TABLE IF NOT EXISTS offer_details(id TEXT PRIMARY KEY, kind TEXT, note TEXT, reason TEXT);
        CREATE TABLE IF NOT EXISTS offer_handoffs(id TEXT PRIMARY KEY, mode TEXT, window TEXT, bag_tag TEXT, relay_pin TEXT);
        CREATE TABLE IF NOT EXISTS offer_impacts(id TEXT PRIMARY KEY, note TEXT, delivered_at REAL);
        CREATE TABLE IF NOT EXISTS pickups(id TEXT PRIMARY KEY, area TEXT NOT NULL);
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
    allowed=set('par mein me ko ke liye hai chaiye में पर है को के लिए near send to needs need chahiye चाहिए please for at in'.split())
    numbers=[]
    for token in tokens:
        if token.isdecimal():
            numbers.append(int(token))
        elif token in NUMBERS:
            numbers.append(NUMBERS[token])
        elif token not in allowed and not any(token in words.split() for words in SERVICES.values()):
            manual()
    if len(areas)!=1 or len(kinds)!=1 or len(numbers)!=1 or not 1<=numbers[0]<=MAX_QUANTITY:
        manual()
    return dict(area=areas[0],kind=kinds[0],qty=numbers[0])

def suggest(message):
    text=' '+message.casefold().strip(' .!?।')+' '
    if re.search(r'trapped|pinned under|दबा हुआ|फँस|फंस|ambulance|accident|crash|bleeding|injured|unconscious|emergency|दुर्घटना|हादसा|घायल|बेहोश|एम्बुलेंस|एक्सीडेंट|खून|चोट|behosh|hadsa|ghayal',text):
        return {'urgent':True}
    try:
        return draft(message)
    except ValueError:
        pass
    if re.search(r'(?<!\S)(?:no|not|or|ya|या|nahi|nahin|नहीं|शायद|maybe)(?!\S)',text):
        return {}
    if re.search(r'(?<!\w)(?:no|not|nahi|nahin|नहीं|without need)(?!\w)',text):return {}
    vocabulary={
        'Welfare check':['sleeping','outdoors','cold','thand','ठंड','सो रहा','बेघर','सो रहे','homeless'],
        'Shelter beds':['shelter','आश्रय','रैन बसेरा','rain basera'],
        'Overflowing drain':['overflowing drain','blocked drain','नाली'],
        'Waterlogging':['waterlogging','waterlogged','जलभराव'],
        'Broken streetlight':['broken streetlight','streetlight out','खराब स्ट्रीट लाइट'],
        'Unsafe footpath':['unsafe footpath','broken pavement','टूटा फुटपाथ'],
        'Street waste':['garbage','waste','rubbish','trash','kachra','kooda','कचरा','कूड़ा'],
        'Road damage':['pothole','damaged road','road damage','gaddha','गड्ढा','गड्ढे','सड़क टूटी','सड़क टूटी'],
        'Road closure':['road closed','road closure','road is closed','रास्ता बंद'],
        'Fallen tree':['fallen tree','tree fell','tree has fallen','tree is down','tree down','tree blocking','ped gir','ped gira','पेड़ गिरा','पेड़ गिर','गिरा पेड़'],
        'Construction':['construction','roadwork','roadworks','निर्माण','सड़क बन रही है'],
        'Open manhole':['open manhole','खुला मैनहोल'],
        'Thunderstorm':['thunderstorm','storm','आंधी','आँधी'],
        'Felt shaking':['earthquake','tremors','भूकंप'],
        'Blocked road':['road blocked','road is blocked','blocked road','sadak band','road band','सड़क बंद'],
        'Dense fog':['fog','kohra','कोहरा']}
    vocabulary.update({
        'Warm clothing':['clothing','winter wear','sweaters','sweater','clothes','kapde','kapda','kapdon','kapdey','kapre','कपड़े','कपड़े','कपड़ों','कपडे','स्वेटर'],
        'Blankets':['blankets','blanket','kambal','कंबल','कम्बल'],
        'Meals':['food','hungry','meals','meal','khana','bhookhe','bhookh','भूखे','भोजन','खाना'],
        'Drinking water':['drinking water','paani','पानी'],
        'Bullying':['bully','bullying','बदमाशी','धमका रहे'],
        'Harassment':['harassment','harassing','छेड़छाड़'],
        'Health support':['healthcare','unwell','sick','बीमार','bimar'],
        'Mobility assistance':['wheelchair','व्हीलचेयर'],
        'Animal in distress':['animal','dog','puppy','cat','cow','जानवर','कुत्ता','बिल्ली','गाय','kutta','billi'],
        'Child safety':['child','children','बच्चे','बच्चा','बच्ची','bachcha','bachche']
    })
    labels=[k for k,words in vocabulary.items() if any(re.search(r'(?<!\w)'+re.escape(w)+r'(?!\w)',text) for w in words)]
    if re.search(r'(?<!\w)(tree|trees|ped|पेड़|पेड़|पेड़ो|पेड़़)(?!\w)',text) and re.search(r'fallen|fell|down across|uproot|block|gir[ae]?|गिर|उखड़',text):
        if 'Fallen tree' not in labels:labels.append('Fallen tree')
    if 'Fallen tree' in labels:labels=[k for k in labels if k not in ('Blocked road','Road closure')]
    areas=[a for a,h in AREA_NAMES.items() if a.casefold() in text or h in text]
    areas.extend(a for a in LOCAL if a not in AREA_NAMES and a.casefold() in text)
    if 'Welfare check' in labels and len(labels)>1:labels.remove('Welfare check')
    if set(labels)=={'Health support','Child safety'}:labels=['Child unwell']
    if set(labels)=={'Health support','Animal in distress'}:labels=['Animal in distress']
    for alias,place in [('बोरिंग रोड','Boring Road'),('राजेन्द्र नगर','Rajendra Nagar'),('राजेंद्र नगर','Rajendra Nagar'),('दीघा','Digha'),('खगौल','Khagaul'),('बेली रोड','Bailey Road')]:
        if alias in text:areas.append(place)
    if not areas:
        words=set(re.findall(r"[a-z]+",text))
        areas=[a for a in INDIA if len(a)>=5 and a.lower() in words]
    if not labels and len(areas)==1:return dict(area=areas[0])
    if len(labels)!=1 or len(areas)>1:return {}
    return dict(kind=labels[0],area=areas[0] if areas else None,qty=None)

def match(event):
    return invoke('Match',handler,event)

def invoke(function,policy,event):
    if not SAM:
        return policy(event,None)
    # A Windows SAM process cannot see the Linux daemon's Unix socket.
    cmd=['sam','local','invoke',function,'-e','-']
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
    if result!=policy(event,None):
        raise ValueError('Unexpected SAM result. Case stays open.')
    print('SAM local',function,'verified',result,flush=True)
    return result

def receipt(db,ident,desk):
    engine='SAM local verified' if SAM else 'Local Python'
    db.execute('INSERT INTO decisions VALUES(?,?,?,?)',(ident,desk,engine,time.time()))
    return engine

WEATHER_CODES={'Dense fog':{45,48},'Thunderstorm':{95,96,99}}

def weather_city(area):
    return 'Patna' if area in LOCAL else area

def requested_team(db,offer):
    # Recheck the team's outstanding request while accepting, under the same write lock.
    origin=offer['pickup'] or offer['area']
    if origin not in AREAS:return None
    requests=db.execute('''SELECT c.id,c.area,o.target FROM requested_supplies s
        JOIN cases c ON s.id=c.id JOIN outreach o ON o.id=c.id
        WHERE c.status='Acknowledged' AND s.kind=? ORDER BY c.created''',(offer['kind'],))
    return next((dict(row) for row in requests if weather_city(row['area'])==weather_city(origin)
                 and distance(origin,row['area'])<=45),None)

def donation_match(db,partners,kind,pickup):
    # Assign each open request to its closest compatible demo desk for demand estimation.
    hubs=[p for p in partners if p['kind']==kind]
    demand={p['id']:0 for p in hubs}
    if not hubs:return None,'Manual review'
    for area,qty in db.execute("SELECT area,qty FROM cases WHERE kind=? AND status IN ('Review','Needs coordinator') AND qty IS NOT NULL",(kind,)):
        nearest=min(hubs,key=lambda p:distance(area,p['area']))
        if distance(area,nearest['area'])<=25:demand[nearest['id']]+=qty
    eligible=[p for p in hubs if not pickup or distance(pickup,p['area'])<=25]
    if not eligible:return None,'Outside pilot area'
    def priority(p):
        need=demand[p['id']]
        return (-max(0,need-p['stock']),-need,p['stock'],distance(pickup,p['area']) if pickup else 0,p['id'])
    best=min(eligible,key=priority)
    gap,need=priority(best)[:2]
    return best['id'],('Stock shortage' if gap else 'Open requests' if need else 'Lowest available stock')

def city_weather(city):
    return weather() if city=='Patna' else weather(*INDIA[city])

def supports_hazard(kind,reading):
    if kind not in WEATHER_CODES or reading.get('code') not in WEATHER_CODES[kind]:return False
    # Open-Meteo timestamps are requested in India Standard Time.
    from datetime import datetime,timezone,timedelta
    try:
        stamp=datetime.fromisoformat(reading['at'])
        if stamp.tzinfo is None:stamp=stamp.replace(tzinfo=timezone(timedelta(hours=5,minutes=30)))
        return 0<=time.time()-stamp.timestamp()<=1800
    except (TypeError,ValueError,KeyError):return False

def publish(db,ident):
    # Fetch at most once outside the write transaction. Never accept client weather as proof.
    initial=db.execute("SELECT area,kind FROM cases WHERE id=? AND status='Review'",(ident,)).fetchone()
    reading={}
    if initial and initial['kind'] in WEATHER_CODES and outreach.confirmations(db,initial['area'],initial['kind'])<2:
        reading=city_weather(weather_city(initial['area']))
    def check():
        row=db.execute("SELECT area,kind,created FROM cases WHERE id=? AND status='Review'",(ident,)).fetchone()
        if not row or row['kind'] not in DESKS:
            raise ValueError('Only an open public hazard can be published.')
        area,kind=row['area'],row['kind']
        if kind in (*WEATHER_CODES,'Felt shaking'):
            match=initial and (area,kind)==tuple(initial) and supports_hazard(kind,reading)
            if row['created']<=time.time()-1800:
                raise ValueError('This sighting is over 30 minutes old. A fresh report is required.')
            if not match and outreach.confirmations(db,area,kind)<2:
                raise ValueError('No matching current conditions. Wait for a second session in the same area within 30 minutes.')
        return dict(area=area,kind=kind)
    event=check()
    desk=invoke('Route',route,event)['desk']
    db.execute('BEGIN IMMEDIATE')
    if check()!=event or not desk:
        raise ValueError('Issue changed. Reload the desk.')
    db.execute("UPDATE cases SET status='Published' WHERE id=?",(ident,))
    return dict(status='Published',desk=desk,engine=receipt(db,ident,desk))

def refer(db,ident,invite=False):
    def check():
        row=db.execute("SELECT area,kind FROM cases WHERE id=? AND status='Review' AND (qty IS NULL OR ? )",(ident,invite)).fetchone()
        if not row or row['kind'] not in referral.DESKS:
            raise ValueError('Only a private assessment can be referred.')
        event=dict(row)
        needs=chat.details(db,ident).get('needs',[])
        if len(needs)>1:event['needs']=needs
        return event
    event=check()
    desk=invoke('Refer',referral.handler,event)['desk']
    db.execute('BEGIN IMMEDIATE')
    if check()!=event or not desk:raise ValueError('Review changed. Please retry.')
    if invite:
        state=outreach.send(db,ident,event['area'],desk)
        return dict(status=state,desk=desk,engine=receipt(db,ident,desk))
    db.execute("UPDATE cases SET status='Referred' WHERE id=?",(ident,))
    return dict(status='Referred',desk=desk,engine=receipt(db,ident,desk))

def match_input(db,ident):
    case=db.execute("SELECT area,kind,qty,status FROM cases WHERE id=?",(ident,)).fetchone()
    if not case or case['qty'] is None or case['status']!='Review' or case['kind'] not in KINDS:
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
    desk=db.execute('SELECT name FROM partners WHERE id=?',(result['partner'],)).fetchone()[0]
    return dict(status='Reserved',engine=receipt(db,ident,desk))

def action(op,d,key=''):
    if op in ('mergeCluster','clusterBrief','acceptedOffers','deliverOffer','seedDemo','requestSupplies','inventory','invite','take','pass','pin','question','verify','refer','ask','hold','resume','desk','accept','resolve','publish','dismiss','credit','verifyOffer','decline','history','ack','close') and not (isinstance(key,str) and key.isascii() and secrets.compare_digest(key,KEY)):
        raise ValueError('Enter the private desk key configured by the person running the demo.')
    if op=='guide':
        return groq_guide.ask_groq(str(d.get('query','')), str(d.get('lang','en')), list(LOCAL)+['Patna','Delhi','Mumbai','Bengaluru','Kolkata'], KINDS, HAZARDS)
    if op=='clusterBrief':
        area,kind,count,total=d.get('area'),d.get('kind'),d.get('count',2),d.get('totalQty')
        if area not in AREAS or kind not in KINDS+HAZARDS+[i for _,items in referral.GROUPS.values() for i in items]:
            raise ValueError('Choose a listed area and need.')
        if not isinstance(count,int) or isinstance(count,bool) or not 2<=count<=500:
            raise ValueError('Check the cluster size.')
        if total is not None and (not isinstance(total,int) or isinstance(total,bool) or not 0<=total<=MAX_QUANTITY):
            raise ValueError('Check the cluster quantity.')
        return groq_guide.cluster_brief(area, kind, count, total, 'hi' if d.get('lang')=='hi' else 'en')
    if op=='weather':
        city=d.get('city','Patna')
        if not isinstance(city,str) or city not in INDIA:raise ValueError('Choose a weather city.')
        return city_weather(city)
    if op=='suggest':
        msg=str(d.get('message',''))
        res=suggest(msg)
        if d.get('ai') and not res.get('urgent') and not res.get('kind') and not re.search(r'(?<!\S)(?:no|not|or|ya|या|nahi|nahin|नहीं)(?!\S)', ' '+msg.casefold()+' '):
            all_private_kinds=KINDS+[item for _,items in referral.GROUPS.values() for item in items]
            ai_res=groq_guide.parse_intake(msg, str(d.get('channel','private')), list(LOCAL)+['Patna','Delhi','Mumbai','Bengaluru','Kolkata'], all_private_kinds, HAZARDS, referral.BANDS)
            if ai_res:
                return res | ai_res
        return res
    if op=='draft':
        return draft(str(d.get('message','')))
    with closing(sqlite3.connect(DB,timeout=110)) as db, db:
        db.row_factory=sqlite3.Row
        if op=='invite':return refer(db,d.get('id',''),True)
        if op=='refer':return refer(db,d.get('id',''))
        if op=='publish':
            return publish(db,d.get('id',''))
        if op=='accept':
            return reserve(db,d.get('id',''))
        db.execute('BEGIN' if op in ('public','desk','track','history') else 'BEGIN IMMEDIATE')
        def rows(sql,args=()):
            return [dict(r) for r in db.execute(sql,args)]
        partners=rows('SELECT * FROM partners')
        if op=='inventory':return partners
        if op=='public':
            city=d.get('city') if isinstance(d.get('city'),str) and d.get('city') else 'Patna'
            dir_rows=outreach.directory(city)
            # Several pilot partners can share an area, so keep stock per kind.
            stock_by_area={}
            for p in partners:
                if p['kind'] in ('Blankets','Meals','Shelter beds'):
                    stock_by_area.setdefault(p['area'],[]).append(dict(kind=p['kind'],stock=p['stock']))
            hub_hours={'Patna Junction':'Open 6 PM – 8 AM','Gandhi Maidan':'Open 5 PM – 9 PM','Kankarbagh':'Open 24 hrs · Kitchen 7–10 PM','Danapur':'Open 6 PM – 10 PM'}
            hub_accepts={'Patna Junction':['Blankets','Meals'],'Gandhi Maidan':['Blankets','Warm clothing'],'Kankarbagh':['Meals','Shelter beds'],'Danapur':['Blankets','Warm clothing','Shelter beds']}
            hubs=[dict(name=n,area=a,kind=k,hours=hub_hours.get(a,'Open 6 PM – 9 PM'),accepts=hub_accepts.get(a,['Blankets','Warm clothing']),stock=stock_by_area.get(a,[])) for n,a,k,_ in dir_rows]
            shortages=[dict(area=p['area'],name=p['name'],kind=p['kind'],stock=p['stock'],need=max(0,5-p['stock'])) for p in partners if p['kind'] in ('Blankets','Meals') and p['stock']<=4]
            return dict(maxQuantity=MAX_QUANTITY,bulkThreshold=BULK_THRESHOLD,directory=dir_rows,hubs=hubs,shortages=shortages,areas=LOCAL,points={a:AREAS[a] for a in LOCAL},groups=referral.GROUPS,bands=referral.BANDS,kinds=KINDS,hazards=HAZARDS,models=capabilities(),desks=DESKS,ai=groq_guide.enabled(),
                        alerts=rows("SELECT DISTINCT area,kind FROM cases WHERE status IN ('Published','Acknowledged') "
                                    "AND kind IN ("+','.join('?' for _ in HAZARDS)+") AND created>? AND (kind NOT IN ('Dense fog','Thunderstorm','Felt shaking') OR created>?)",(*HAZARDS,time.time()-7200,time.time()-1800)),
                        engine='AWS SAM local (configured)' if SAM else 'Local Python')
        if op=='seedDemo':
            now=time.time()
            demo_cases=[
                ('demo-case-1','Patna Junction','Blankets',4,now-420,'Review',None,None,0),
                ('demo-case-2','Patna Junction','Blankets',3,now-180,'Review',None,None,1),
                ('demo-case-3','Gandhi Maidan','Warm clothing',None,now-600,'Invited',None,0.0,0),
            ]
            for cid,ca,ck,cq,ct,cs,cp,ckm,cf in demo_cases:
                db.execute("INSERT OR IGNORE INTO cases VALUES(?,?,?,?,?,?,?,?,?)",(cid,ca,ck,cq,ct,cs,cp,ckm,cf))
            db.execute("INSERT OR IGNORE INTO observations VALUES('demo-case-1','Two to five',1,0,'')")
            db.execute("INSERT OR IGNORE INTO observations VALUES('demo-case-3','One',1,0,'')")
            db.execute("INSERT OR IGNORE INTO outreach VALUES('demo-case-3','Dawn Collective','Winter outreach','',0)")
            db.execute("INSERT OR IGNORE INTO offers VALUES('offer-demo-bulk',2,120,?,'Verify quantity')",(now-240,))
            db.execute("INSERT OR IGNORE INTO offer_details VALUES('offer-demo-bulk','Blankets','120 woollen blankets packed in 6 sealed sacks','Stock shortage')")
            db.execute("INSERT OR IGNORE INTO offer_handoffs VALUES('offer-demo-bulk','relay','Today 7:00–7:30 PM','BAG-94B2','4821')")
            db.execute("INSERT OR IGNORE INTO pickups VALUES('offer-demo-bulk','Gandhi Maidan')")
            db.execute("INSERT OR IGNORE INTO offers VALUES('offer-demo-accepted',1,6,?,'Accepted')",(now-900,))
            db.execute("INSERT OR IGNORE INTO offer_details VALUES('offer-demo-accepted','Blankets','6 fleece blankets in sealed carry bag','Stock shortage')")
            db.execute("INSERT OR IGNORE INTO offer_handoffs VALUES('offer-demo-accepted','dropoff','Today · 6:00–8:00 PM','BAG-6C11','')")
            db.execute("INSERT OR IGNORE INTO pickups VALUES('offer-demo-accepted','Patna Junction')")
            return dict(seeded=True)
        if op=='mergeCluster':
            area,kind=d.get('area',''),d.get('kind','')
            cluster=rows("SELECT id,qty FROM cases WHERE area=? AND kind=? AND status='Review' ORDER BY created ASC",(area,kind))
            if len(cluster)<2:
                raise ValueError('Need at least two open Review reports in the same area to merge.')
            primary=cluster[0]
            qtys=[c['qty'] for c in cluster if c['qty'] is not None]
            merged_qty=sum(qtys) if qtys and len(qtys)==len(cluster) else primary['qty']
            db.execute('UPDATE cases SET qty=?,flag=0 WHERE id=?',(merged_qty,primary['id']))
            for dup in cluster[1:]:
                db.execute("UPDATE cases SET status='Dismissed' WHERE id=?",(dup['id'],))
            return dict(primaryId=primary['id'],mergedCount=len(cluster)-1,qty=merged_qty,status='Merged')
        ident=d.get('id','')
        if op=='offer':
            kind,qty,pickup,note=(d.get('kind'),d.get('qty'),d.get('pickup',''),d.get('note',''))
            explicit_handoff='handoffMode' in d or 'handoffWindow' in d
            handoff_mode=d.get('handoffMode') or ('relay' if pickup else 'dropoff')
            handoff_window=str(d.get('handoffWindow') or ('Today 6:00–8:00 PM' if handoff_mode=='dropoff' else 'Today 7:00–7:30 PM'))[:60]
            if explicit_handoff and handoff_mode not in ('dropoff','relay'):
                raise ValueError('Choose Drop-off Box or Landmark Relay.')
            if 'partner' in d or kind not in ('Blankets','Meals','Warm clothing','Other supplies'):
                raise ValueError('Choose a supply type. Sahaara selects the desk.')
            if type(qty)!=int or qty<1:
                raise ValueError('Enter a whole number of at least 1 for the donation.')
            if qty>MAX_QUANTITY:
                raise ValueError('This quantity is too large. Split the offer into quantities of 1,000,000 or fewer.')
            if not isinstance(pickup,str) or (pickup and pickup not in AREAS):
                raise ValueError('Choose a pickup area from the map or select drop-off.')
            if kind=='Other supplies' and isinstance(note,str) and not note.strip():
                raise ValueError('Describe the other supplies you want to donate.')
            if not isinstance(note,str) or len(note)>200 or (kind=='Other supplies' and not note.strip()) or re.search(r'@|https?://|(?:\d[ .+-]*){7}',note):
                raise ValueError('Describe the items only. Leave out contact details and addresses.')
            partner,reason=donation_match(db,partners,kind,pickup)
            ident='offer-'+secrets.token_urlsafe(16)
            state='Verify quantity' if qty>BULK_THRESHOLD else 'Review'
            db.execute("INSERT INTO offers VALUES(?,?,?,?,?)",(ident,partner,qty,time.time(),state))
            db.execute('INSERT INTO offer_details VALUES(?,?,?,?)',(ident,kind,note.strip(),reason))
            if explicit_handoff:
                bag_tag='BAG-'+secrets.token_hex(2).upper()
                relay_pin=''.join(str(secrets.randbelow(10)) for _ in range(4)) if handoff_mode=='relay' else ''
                db.execute('INSERT INTO offer_handoffs VALUES(?,?,?,?,?)',(ident,handoff_mode,handoff_window,bag_tag,relay_pin))
            if pickup:db.execute('INSERT INTO pickups VALUES(?,?)',(ident,pickup))
        offers_sql="""SELECT o.*,COALESCE(d.kind,p.kind) AS kind,COALESCE(p.area,x.area,'Coordinator') AS area,
                      d.note,d.reason,1 AS offer,x.area AS pickup,h.mode AS handoffMode,h.window AS handoffWindow,h.bag_tag AS bagTag,h.relay_pin AS relayPin FROM offers o
                      LEFT JOIN pickups x ON x.id=o.id LEFT JOIN offer_details d ON d.id=o.id
                      LEFT JOIN offer_handoffs h ON h.id=o.id
                      LEFT JOIN partners p ON p.id=o.partner"""
        if op=='history':
            return rows('SELECT c.status,c.kind,c.area,c.qty,d.desk,d.engine,c.km,d.changed FROM decisions d JOIN cases c ON c.id=d.id ORDER BY d.changed DESC LIMIT 20')
        if op=='acceptedOffers':
            return rows(offers_sql+" WHERE o.status='Accepted' ORDER BY o.created DESC")
        if op=='desk':
            pending=rows(offers_sql+" WHERE o.status IN ('Review','Verify quantity') ORDER BY o.created DESC")
            entries=rows("SELECT c.*,o.band,o.consent,o.question,o.outcome,d.engine,d.desk FROM cases c LEFT JOIN observations o ON o.id=c.id LEFT JOIN decisions d ON d.id=c.id WHERE status IN ('Review','Checking','Invited','Needs coordinator','Reserved','Referred','Published','Acknowledged') ORDER BY created DESC")
            for offer in pending:
                team=requested_team(db,offer)
                if team:offer['requestedBy']=team['target']
            for item in entries:
                item['requested']=[row[0] for row in db.execute('SELECT kind FROM requested_supplies WHERE id=?',(item['id'],))]
                item.update(chat.details(db,item['id']))
                item.update(outreach.details(db,item['id']))
                if item['kind'] in ('Thunderstorm','Dense fog','Felt shaking'):
                    item['weatherCity']=weather_city(item['area'])
                    item['sightings']=outreach.confirmations(db,item['area'],item['kind'])
            return pending+entries
        if op in ('track','offer','credit','verifyOffer','decline','deliverOffer') and str(ident).startswith('offer-'):
            found=rows(offers_sql+' WHERE o.id=?',(ident,))
            if not found:
                raise ValueError('Check your tracking code.')
            offer=found[0]
            if op in ('track','offer'):
                allocated=db.execute('SELECT team FROM allocated_offers WHERE id=?',(ident,)).fetchone()
                impact=db.execute('SELECT note,delivered_at FROM offer_impacts WHERE id=?',(ident,)).fetchone()
                handoff={k:offer[k] for k in ('handoffMode','handoffWindow','bagTag','relayPin') if offer.get(k)}
                if impact:handoff['deliveredNote']=impact[0]
                return (dict(recipient=allocated[0]) if allocated else {}) | (dict(pickup=offer['pickup']) if offer['pickup'] else {}) | handoff | {k:offer[k] for k in ('id','area','kind','qty','status','offer')}
            if op=='deliverOffer':
                if offer['status']!='Accepted':
                    raise ValueError('Only an Accepted offer can be marked Delivered.')
                from datetime import datetime,timezone,timedelta
                ist_now=datetime.now(timezone(timedelta(hours=5,minutes=30))).strftime('%I:%M %p IST').lstrip('0')
                area_label=offer['pickup'] or offer['area']
                impact_note=f"Distributed locally at {area_label} · {ist_now}"
                db.execute("UPDATE offers SET status='Delivered' WHERE id=?",(ident,))
                db.execute('INSERT OR REPLACE INTO offer_impacts VALUES(?,?,?)',(ident,impact_note,time.time()))
                return dict(status='Delivered',deliveredNote=impact_note)
            if offer['status']=='Verify quantity':
                if op=='verifyOffer':
                    db.execute("UPDATE offers SET status='Review' WHERE id=?",(ident,))
                    return dict(status='Review')
                if op!='decline':
                    raise ValueError('Verify the bulk quantity before accepting this offer.')
            elif op=='verifyOffer' or offer['status']!='Review':
                raise ValueError('Offer already reviewed.')
            status='Accepted' if op=='credit' else 'Declined'
            if op=='credit':
                team=requested_team(db,offer)
                if d.get('requestedBy')!=(team and team['target']):
                    raise ValueError('Demand changed. Reload the response desk before accepting.')
                if team:
                    db.execute('INSERT INTO allocated_offers VALUES(?,?)',(ident,team['target']))
                    db.execute('DELETE FROM requested_supplies WHERE id=? AND kind=?',(team['id'],offer['kind']))
            if op=='credit' and offer['partner'] is not None:
                updated=db.execute('UPDATE partners SET stock=stock+? WHERE id=? AND stock<=?',
                    (offer['qty'],offer['partner'],MAX_SAFE_INTEGER-offer['qty']))
                if not updated.rowcount:raise ValueError('This offer would exceed the exact stock range. Split the quantity.')
            db.execute('UPDATE offers SET status=? WHERE id=?',(status,ident))
            return dict(status=status)
        if op=='new':
            area,kind,qty=d.get('area'),d.get('kind'),d.get('qty')
            assessment=qty is None and kind in list(referral.DESKS)
            if not isinstance(area,str) or area not in AREAS:
                raise ValueError('Choose a report area on the map or in the list.')
            if not assessment:
                if kind not in KINDS+HAZARDS:raise ValueError('Choose a need or public hazard.')
                if type(qty)!=int or qty<1:raise ValueError('Enter a whole number of 1 or more.')
                if qty>MAX_QUANTITY:raise ValueError('This quantity is too large. Use 1,000,000 or fewer per request.')
            if kind in HAZARDS:
                qty=1
            if area not in LOCAL and kind not in HAZARDS and qty is not None:
                raise ValueError('Outside the Patna inventory pilot, use assessment.')
            band=d.get('band','Unsure')
            consent=d.get('consent',False)
            if band not in referral.BANDS or type(consent)!=bool:
                raise ValueError('Select a group size or unsure.')
            duplicate=bool(rows("SELECT id FROM cases WHERE area=? AND kind=? AND created>? AND status!='Dismissed'",(area,kind,time.time()-1800)))
            ident=secrets.token_urlsafe(16)
            db.execute("INSERT INTO cases VALUES(?,?,?,?,?,'Review',NULL,NULL,?)",(ident,area,kind,qty,time.time(),duplicate))
            if kind in ('Dense fog','Thunderstorm','Felt shaking'):
                source=d.get('source','')
                if not isinstance(source,str) or not re.fullmatch(r'[a-zA-Z0-9-]{8,64}',source):source='anonymous'
                db.execute('INSERT INTO sightings VALUES(?,?)',(ident,source))
            if kind in referral.DESKS:
                chat.create(db,ident,d)
                db.execute('INSERT INTO observations(id,band,consent) VALUES(?,?,?)',(ident,band,consent))
        found=rows('SELECT * FROM cases WHERE id=?',(ident,))
        if not found:
            raise ValueError('Check your tracking code.')
        c=found[0]
        if op=='requestSupplies':
            team=outreach.details(db,ident).get('target')
            kind=d.get('kind')
            if not team or team!=d.get('target') or c['status']!='Acknowledged' or kind not in ('Blankets','Meals','Warm clothing') or kind not in chat.details(db,ident).get('needs',[]):
                raise ValueError('Only an accepting demo team can flag a matching supply need.')
            db.execute('INSERT OR IGNORE INTO requested_supplies VALUES(?,?)',(ident,kind))
            return {'requested':kind}
        if op in ('take','pass'):return outreach.respond(db,c,d,op=='take')
        observation=rows('SELECT band,consent,question,outcome FROM observations WHERE id=?',(ident,))
        if op in ('pin','revoke','thread','question','reply','verify'):
            return chat.thread(db,c,op,d,observation)
        if op in ('ask','answer','feedback'):
            if not observation or not observation[0]['consent']:
                raise ValueError('Private follow-up was not enabled.')
            obs=observation[0]
            if op=='feedback' and c['status']=='Resolved' and d.get('outcome') in ('Still needed','Help received','Unsure') and not obs['outcome']:
                db.execute('UPDATE observations SET outcome=? WHERE id=?',(d['outcome'],ident))
                if d['outcome']=='Still needed':
                    db.execute("UPDATE cases SET status='Acknowledged' WHERE id=?",(ident,))
            elif c['status'] in ('Review','Referred','Acknowledged','Reserved') and op=='ask' and not obs['question']:
                db.execute('UPDATE observations SET question=1 WHERE id=?',(ident,))
            elif c['status'] in ('Review','Referred','Acknowledged','Reserved') and op=='answer' and obs['question'] and d.get('band') in referral.BANDS:
                db.execute('UPDATE observations SET question=0,band=? WHERE id=?',(d['band'],ident))
            else:raise ValueError('Follow-up unavailable. Refresh status.')
            return {'saved':True}
        if op in ('track','new'):
            info={k:c[k] for k in ('id','area','kind','qty','status')}
            if observation:info.update(observation[0]);info.update(chat.details(db,ident));info.update(outreach.details(db,ident))
            decision=rows('SELECT desk,engine FROM decisions WHERE id=?',(ident,))
            if decision:
                info.update(decision[0])
            return info
        if op=='resolve' and c['status']=='Reserved':
            status='Resolved'
        elif c['status']=='Review' and op=='hold':
            status='Checking'
        elif c['status']=='Checking' and op=='resume':
            status='Review'
        elif c['status'] in ('Checking','Review') and op=='dismiss':
            status='Dismissed'
        elif op=='ack' and c['status'] in ('Reserved','Referred','Published'):
            status='Acknowledged'
        elif op=='close' and c['status']=='Acknowledged':
            status='Resolved'
        else:
            raise ValueError('Action unavailable. Reload the desk.')
        if status in ('Resolved','Dismissed') and observation:
            if observation[0]['question'] or chat.details(db,ident).get('pending'):
                raise ValueError('An unanswered question requires a reply or team verification first.')
            db.execute('DELETE FROM requested_supplies WHERE id=?',(ident,))
            chat.forget(ident)
        if status in ('Resolved','Dismissed'):
            db.execute("UPDATE observations SET question=0,outcome='' WHERE id=?",(ident,))
        db.execute('UPDATE cases SET status=? WHERE id=?',(status,ident))
        return dict(status=status)

class Web(BaseHTTPRequestHandler):
    def video_range(self,path):
        # Browser chapter seeking uses one HTTP byte range at a time.
        size=path.stat().st_size
        first,last=0,size-1
        requested=self.headers.get('Range','')
        match=re.fullmatch(r'bytes=(\d{0,18})-(\d{0,18})',requested)
        partial=bool(match and any(match.groups()))
        if partial:
            start,end=match.groups()
            if start:
                first=int(start)
                if end:last=min(last,int(end))
            else:
                first=max(0,size-int(end))
        if first>last:
            self.send_response(416)
            self.send_header('Content-Range',f'bytes */{size}')
            self.send_header('Content-Length','0')
            self.end_headers()
            return
        with path.open('rb') as video:
            video.seek(first)
            self.reply(206 if partial else 200,video.read(last-first+1),'video/mp4',
                       f'bytes {first}-{last}/{size}' if partial else None)

    def reply(self,code,body,mime='application/json',byte_range=None):
        self.send_response(code)
        if mime=='video/mp4':
            self.send_header('Accept-Ranges','bytes')
            self.send_header('Content-Length',str(len(body)))
            if byte_range:self.send_header('Content-Range',byte_range)
        self.send_header('Content-Type',mime if mime in ('image/png','video/mp4') else mime+'; charset=utf-8')
        self.send_header('Cache-Control','no-store')
        self.send_header('Referrer-Policy','strict-origin-when-cross-origin')
        self.send_header('Permissions-Policy','geolocation=(self), camera=(), microphone=(self)')
        self.send_header('X-Content-Type-Options','nosniff')
        self.send_header('X-Frame-Options','DENY')
        self.end_headers()
        self.wfile.write(body)
    def do_GET(self):
        assets={'/india.json':('service/india.json','application/json')}
        for photo in ('shawl.png','reunion.png','follow.png','blankets.png','fog.png'):
            assets['/'+photo]=(photo,'image/png')
        for file in ('leaflet.js','leaflet.css','portal.css'):
            assets['/'+file]=(file,'text/css' if file.endswith('css') else 'text/javascript')
        for name in ('winter.js','guide-ai.js','season.js','near.js','winter.css','tools.js','winter-en.mp4','winter-hi.mp4'):
            assets['/'+name]=(name,'video/mp4' if name.endswith('.mp4') else 'text/css' if name.endswith('.css') else 'text/javascript')
        for font in ('gotu.ttf','berkshireswash.ttf'):
            assets['/'+font]=(font,'font/ttf')
        req_path=self.path.split('?',1)[0]
        if req_path in assets:
            name,mime=assets[req_path]
            if mime=='video/mp4' and (ROOT/name).is_file():self.video_range(ROOT/name)
            elif (ROOT/name).is_file():self.reply(200,(ROOT/name).read_bytes(),mime)
            else:self.send_error(404)
        elif req_path=='/street-index.json':
            self.reply(200,(ROOT/'street-index.json').read_bytes())
        elif req_path=='/roads.json':
            self.reply(200,(ROOT/'roads.json').read_bytes())
        elif req_path=='/sample-street.png':
            self.reply(200,(ROOT/'sample-street.png').read_bytes(),'image/png')
        elif req_path=='/favicon.ico':
            self.reply(204,b'')
        elif req_path in ('/theme.css','/patna.svg','/skyline.svg'):
            self.reply(200,(ROOT/req_path[1:]).read_bytes(),'text/css' if req_path.endswith('.css') else 'image/svg+xml')
        elif req_path in ('/','/report','/track','/help','/desk','/donate'):
            self.reply(200,(ROOT/'winter.html').read_bytes(),'text/html')
        else:
            self.send_error(404)
    def do_POST(self):
        try:
            length=self.headers.get('Content-Length','')
            if not length.isascii() or not length.isdigit() or len(length)>7:
                raise ValueError('Invalid request.')
            n=int(length)
            origins=(None, f'http://127.0.0.1:{self.server.server_port}', f'http://localhost:{self.server.server_port}')
            if self.headers.get('Origin') not in origins:
                raise ValueError('Use the local app.')
            if self.path in ('/vision','/voice'):
                kind=self.path[1:]
                valid=(n in (150528,451584)) if kind=='vision' else (3200<=n<=640000 and n%2==0)
                if not valid or self.headers.get_content_type()!='application/octet-stream':
                    # Closing with unread bytes can reset the Windows socket before
                    # the client receives the error. Drain only bounded local uploads.
                    if n<=1024*1024:
                        self.connection.settimeout(3)
                        remaining=n
                        while remaining:
                            chunk=self.rfile.read(min(32768,remaining))
                            if not chunk:break
                            remaining-=len(chunk)
                    raise ValueError('Check the sample format or length.')
                raw=self.rfile.read(n)
                if len(raw)!=n:raise ValueError('Incomplete sample.')
                result=infer(kind,raw,self.headers.get('X-Language','auto'))
                self.reply(200,json.dumps(result).encode())
                return
            if self.headers.get_content_type()!='application/json' or not 0<n<=12288:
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

def open_window(port):
    # Use an existing browser installation without installing extensions.
    for base,exe in [('PROGRAMFILES',r'Google\Chrome\Application\chrome.exe'),
                     ('PROGRAMFILES(X86)',r'Microsoft\Edge\Application\msedge.exe'),
                     ('LOCALAPPDATA',r'Google\Chrome\Application\chrome.exe')]:
        if not os.getenv(base):continue
        path=Path(os.environ[base])/exe
        if path.is_file():
            subprocess.Popen([str(path),f'--app=http://127.0.0.1:{port}/','--window-size=1280,900'])
            return
    print('Open the local address in your browser.')

def serve(port=8765,window=False):
    try:
        server=ThreadingHTTPServer(('127.0.0.1',port),Web)
        server.daemon_threads=False
    except OSError as err:
        raise SystemExit(f'Cannot bind to 127.0.0.1:{port}. Check for another running demo.') from err
    with server:
        init()
        print('Simulation inventory:',[(p['name'],p['stock']) for p in action('inventory',{},KEY)])
        print(f'Open http://127.0.0.1:{port}   |   Desk key:', 'from SAHAARA_DESK_KEY' if os.environ.get('SAHAARA_DESK_KEY') else KEY,flush=True)
        if window:open_window(port)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass

if __name__=='__main__':
    import argparse
    import tempfile
    parser=argparse.ArgumentParser()
    parser.add_argument('--fresh',action='store_true',help='Use a temporary rehearsal database')
    parser.add_argument('--port',type=int,default=8765,help='Local port for a second isolated preview')
    parser.add_argument('--window',action='store_true')
    args=parser.parse_args()
    if not 1024<=args.port<=65535:parser.error('Choose a port from 1024 to 65535.')
    if args.fresh:
        with tempfile.TemporaryDirectory() as folder:
            DB=Path(folder)/'rehearsal.sqlite'
            print('Temporary rehearsal. Changes expire on exit. Existing local.sqlite stays untouched.')
            serve(args.port,args.window)
    else:
        serve(args.port,args.window)
