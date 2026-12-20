import tempfile,unittest,json,threading
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from urllib.request import Request,urlopen
from urllib.error import HTTPError
from unittest.mock import patch
import app

class Flow(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.host=app.ThreadingHTTPServer(('127.0.0.1',0),app.Web)
        threading.Thread(target=cls.host.serve_forever,daemon=True).start()
    @classmethod
    def tearDownClass(cls):
        cls.host.shutdown()
        cls.host.server_close()
    def setUp(self):
        # Never reach the live Groq API from tests, even when a local .env has a key.
        env=patch.dict('os.environ',{'GROQ_API_KEY':''})
        env.start()
        self.addCleanup(env.stop)
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        patcher=patch.multiple(app,DB=Path(tmp.name)/'db',SAM=False)
        patcher.start()
        self.addCleanup(patcher.stop)
        app.init()
    def post(self,op,d=None,auth=False):
        req=Request('http://127.0.0.1:%d/%s'%(self.host.server_port,op),json.dumps(d or {}).encode(),
                    {'Content-Type':'application/json','X-Desk':app.KEY if auth else ''})
        try:
            with urlopen(req,timeout=120) as response:
                return json.load(response)
        except HTTPError as error:
            error.close()
            raise
    def new(self,kind='Blankets',qty=3):
        return {'id':self.post('new',dict(kind=kind,area='Patna Junction',qty=qty))['id']}
    def test_pickup_private(self):
        for bad in ['Exact street 42',None,'25.6,85.1']:
            with self.assertRaises(HTTPError):self.post('offer',dict(kind='Blankets',qty=2,pickup=bad))
        o=self.post('offer',dict(kind='Blankets',qty=2,pickup='Danapur'))
        self.assertEqual(self.post('desk',{},True)[0]['pickup'],'Danapur')
        self.assertNotIn('pickup',json.dumps(self.post('public')))
        self.assertEqual(self.post('track',dict(id=o['id']))['area'],'Patna Junction')
        self.post('credit',dict(id=o['id']),True)
        self.assertEqual(self.post('inventory',{},True)[0]['stock'],3)

    def test_verification_hold(self):
        for kind,op in [('Blankets','accept'),('Street waste','publish')]:
            c=self.new(kind)
            with self.assertRaises(HTTPError):self.post('hold',c)
            self.post('hold',c,True)
            with self.assertRaises(HTTPError):self.post(op,c,True)
            self.assertEqual(self.post('track',c)['status'],'Checking')
            self.post('resume',c,True)
            self.post('hold',c,True)
            self.post('dismiss',c,True)
            self.assertEqual(self.post('track',c)['status'],'Dismissed')
        self.assertFalse(self.post('public')['alerts'])
        self.assertEqual(self.post('inventory',{},True)[1]['stock'],12)

    def test_observations(self):
        for phrase,kind in [('Rajendra Nagar mein bahut logon ko kapde chahiye','Warm clothing'),
                            ('कुछ लोगों को कपड़े चाहिए','Warm clothing'),
                            ('a child is unwell','Child unwell'),('a dog is sick','Animal in distress'),
                            ('someone is bullying him','Bullying'),('people need food','Meals')]:
            draft=self.post('suggest',dict(message=phrase))
            self.assertEqual(draft['kind'],kind)
            self.assertIsNone(draft['qty'])
        self.assertEqual(self.post('suggest',dict(message='बोरिंग रोड पर कुछ लोगों को गर्म कपड़े चाहिए।'))['area'],'Boring Road')
        self.assertEqual(self.post('suggest',dict(message='I saw a group near Digha')),{'area':'Digha'})
        self.assertFalse(self.post('suggest',dict(message='no clothes or food needed')))
        self.assertFalse(self.post('suggest',dict(message='blankets or clothes')))

    def test_referral_consent(self):
        for kind in app.referral.DESKS:
            c={'id':self.post('new',dict(kind=kind,area='Digha',qty=None))['id']}
            for op in ['accept','publish','ask']:
                with self.assertRaises(HTTPError):self.post(op,c,True)
            with self.assertRaises(HTTPError):self.post('refer',c)
            self.assertEqual(self.post('refer',c,True)['desk'],app.referral.DESKS[kind])
            with self.assertRaises(HTTPError):self.post('refer',c,True)
            self.post('ack',c,True)
            with self.assertRaises(HTTPError):self.post('publish',c,True)
            self.assertEqual(self.post('public')['alerts'],[])
        self.assertIsNone(app.referral.handler(dict(kind='Child safety',area='Digha',phone='x'),None)['desk'])

    def test_question_and_reopen(self):
        case=dict(kind='Meals',area='Digha',qty=None,consent=True)
        for bad in [dict(consent=1),dict(band='exact address'),dict(area='some home')]:
            with self.assertRaises(HTTPError):self.post('new',case|bad)
        c={'id':self.post('new',case)['id']}
        with self.assertRaises(HTTPError):self.post('ask',c)
        self.post('ask',c,True)
        with self.assertRaises(HTTPError):self.post('answer',c|dict(band='phone'))
        self.post('answer',c|dict(band='11+'))
        self.assertEqual(self.post('desk',{},True)[0]['band'],'11+')
        self.post('refer',c,True)
        self.post('ack',c,True)
        self.post('close',c,True)
        self.post('feedback',c|dict(outcome='Still needed'))
        self.assertEqual(self.post('track',c)['status'],'Acknowledged')
        self.assertEqual(self.post('inventory',{},True)[4]['stock'],40)
        self.assertNotIn('band',json.dumps(self.post('public')['alerts']))

    def test_hold_during_referral(self):
        c={'id':self.post('new',dict(kind='Warm clothing',area='Danapur'))['id']}
        def delayed(fn,policy,event):
            self.assertEqual(set(event),{'kind','area'})
            self.post('hold',c,True)
            return policy(event,None)
        with patch('app.invoke',side_effect=delayed):
            with self.assertRaises(HTTPError):self.post('refer',c,True)
        self.assertEqual(self.post('track',c)['status'],'Checking')

    def test_private_handoff(self):
        case=dict(kind='Warm clothing',needs=['Warm clothing','Meals','Drinking water','Shelter beds'],
                  area='Mumbai',description='Fictional late evening request',locality='Demo park',
                  consent=True,sharePin=True,pin=[19.0721,72.8833])
        c={'id':self.post('new',case)['id']}
        for op,auth in [('pin',False),('pin',True),('publish',True),('accept',True),('question',True)]:
            with self.assertRaises(HTTPError):self.post(op,c,auth)
        with patch('app.invoke',wraps=app.invoke) as call:
            self.assertEqual(self.post('refer',c,True)['desk'],'Joint support desk')
            self.assertEqual(set(call.call_args.args[2]),{'area','kind','needs'})
        self.assertNotIn('pin',self.post('track',c))
        self.assertEqual(self.post('pin',c,True)['pin'],case['pin'])
        self.post('revoke',c)
        with self.assertRaises(HTTPError):self.post('pin',c,True)
        self.post('ack',c,True)
        for bad in ['5555555555','example@invalid','https://example.org','']:
            with self.assertRaises(HTTPError):self.post('question',c|dict(text=bad),True)
        with self.assertRaises(HTTPError):self.post('question',c|dict(text='Question'))
        self.post('question',c|dict(text='What is needed first?'),True)
        with self.assertRaises(HTTPError):self.post('close',c,True)
        self.post('reply',c|dict(text='Water please'))
        self.post('question',c|dict(text='How many people?'),True)
        with self.assertRaises(HTTPError):self.post('verify',c)
        self.post('verify',c,True)
        self.assertEqual(self.post('track',c)['status'],'Acknowledged')
        self.assertEqual([m['role'] for m in self.post('thread',c)],['Team','Reporter','Team','System'])
        self.post('close',c,True)
        for value in ['Water please',case['locality'],case['description'],c['id'],'19.0721']:
            self.assertNotIn(value,json.dumps(self.post('public')))

    def test_pin_expiry_and_consent(self):
        import conversations
        req=dict(kind='Meals',area='Mumbai',pin=[19.073,72.883])
        for invalid in [dict(qty=3),dict(needs=['Meals','Street waste']),dict(needs=['Meals','Meals']),
                        dict(sharePin=True,pin=[10,79]),dict(description='1234567890')]:
            with self.assertRaises(HTTPError):self.post('new',req|invalid)
        c={'id':self.post('new',req)['id']}
        self.post('refer',c,True)
        for op in ['thread','pin','question']:
            with self.assertRaises(HTTPError):self.post(op,c,True)
        with patch.object(conversations.time,'monotonic',return_value=5000):
            item=app.action('new',req|dict(sharePin=True))
            self.assertTrue(item['shared'])
        with patch.object(conversations.time,'monotonic',return_value=6801):
            self.assertFalse(app.action('track',dict(id=item['id']))['shared'])

    def test_invitation_rotation(self):
        initial=self.post('inventory',{},True)
        c={'id':self.post('new',dict(kind='Warm clothing',area='Patna Junction',consent=True))['id']}
        self.post('invite',c,True)
        a=self.post('track',c)
        self.assertEqual(a['target'],'Aangan Circle')
        with self.assertRaises(HTTPError):self.post('close',c,True)
        with self.assertRaises(HTTPError):self.post('take',c|dict(target=a['target']))
        self.post('pass',c|dict(target=a['target']),True)
        with self.assertRaises(HTTPError):self.post('take',c|dict(target=a['target']),True)
        b=self.post('track',c)
        self.assertEqual(b['target'],'Dawn Collective')
        self.post('take',c|dict(target=b['target']),True)
        self.assertEqual(self.post('track',c)['status'],'Acknowledged')
        self.assertEqual(initial,self.post('inventory',{},True))

    def test_one_invitation_at_a_time(self):
        self.assertNotIn('partners',self.post('public'))
        with self.assertRaises(HTTPError):self.post('inventory')
        place='Delhi'
        names=[p[0] for p in self.post('public',dict(city=place))['directory']]
        self.assertEqual(len(names),2)
        c={'id':self.post('new',dict(kind='Blankets',area=place,qty=None))['id']}
        self.post('invite',c,True)
        with self.assertRaises(HTTPError):self.post('invite',c,True)
        for name in names:
            item=self.post('track',c)
            self.assertEqual(item['target'],name)
            self.post('pass',dict(**c,target=name),True)
            with self.assertRaises(HTTPError):self.post('take',dict(**c,target=name),True)
        last=self.post('track',c)
        self.assertEqual(last['status'],'Needs coordinator')
        self.assertEqual(last['declined'],names)
        self.assertIsNone(last['target'])
        local=self.new(qty=30)
        self.post('invite',local,True)
        self.assertEqual(self.post('track',local)['target'],'Aangan Circle')

    def test_city_supply_demand(self):
        c={'id':self.post('new',dict(area='Delhi',kind='Meals'))['id']}
        self.post('invite',c,True)
        team=self.post('track',c)['target']
        flag=dict(**c,target=team,kind='Meals')
        with self.assertRaises(HTTPError):self.post('requestSupplies',flag,True)
        self.post('take',flag,True)
        self.post('requestSupplies',flag,True)
        offer=self.post('offer',dict(kind='Meals',qty=4,pickup='Delhi'))
        other=self.post('offer',dict(kind='Meals',qty=4,pickup='Mumbai'))
        pending={x['id']:x for x in self.post('desk',{},True)}
        self.assertNotIn('requestedBy',pending[other['id']])
        self.assertEqual(pending[offer['id']]['requestedBy'],team)
        with self.assertRaises(HTTPError):self.post('credit',offer,True)
        self.post('credit',dict(**offer,requestedBy=team),True)
        self.assertEqual(self.post('track',offer)['recipient'],team)
        self.assertNotIn(c['id'],str(self.post('track',offer)))
        self.assertEqual(self.post('track',c)['status'],'Acknowledged')

    def test_offer_routing(self):
        self.post('new',dict(area='Gandhi Maidan',kind='Blankets',qty=20))
        item=self.post('offer',dict(kind='Blankets',qty=3,note='Fictional wool'))
        row=self.post('desk',{},True)[0]
        self.assertEqual((row['partner'],row['reason']),(2,'Stock shortage'))
        for op in ('public','track'):
            self.assertNotIn('Fictional wool',str(self.post(op,item)))
        with self.assertRaises(HTTPError):self.post('offer',dict(kind='Blankets',qty=3,partner=1))
        with self.assertRaises(HTTPError):self.post('offer',dict(kind='Other supplies',qty=1))
        old=self.post('inventory',{},True)
        for kind in ['Warm clothing','Other supplies']:
            offer=self.post('offer',dict(kind=kind,qty=2,note='Scarves'))
            self.post('credit',offer,True)
        self.assertEqual(old,self.post('inventory',{},True))

    def test_fresh_fog(self):
        from datetime import datetime,timezone,timedelta
        now=datetime.now(timezone(timedelta(hours=5,minutes=30))).replace(tzinfo=None)
        c=self.new('Dense fog')
        for code,age in [(0,0),(95,0),(45,35)]:
            with patch.object(app,'city_weather',return_value=dict(code=code,at=(now-timedelta(minutes=age)).isoformat())):
                with self.assertRaises(HTTPError):self.post('publish',c,True)
        with patch.object(app,'city_weather',return_value=dict(code=45,at=now.isoformat())):
            self.assertFalse(self.post('public')['alerts'])
            self.post('publish',c,True)
            self.assertTrue(self.post('public')['alerts'])

    @patch.object(app,'city_weather',return_value={'unavailable':True})
    def test_fog_corroboration(self,_):
        c=self.new('Dense fog')
        self.new('Dense fog')
        with self.assertRaises(HTTPError):self.post('publish',c,True)
        self.post('new',dict(kind='Dense fog',area='Patna Junction',qty=1,source='another-session'))
        self.assertFalse(self.post('public')['alerts'])
        self.post('publish',c,True)

    def test_private(self):
        c=self.new()
        with self.assertRaises(HTTPError):self.post('desk')
        with self.assertRaises(HTTPError):self.post('publish',c,True)
        self.assertNotIn(c['id'],json.dumps(self.post('public')))
        self.assertEqual(self.post('public')['alerts'],[])
    def test_alert(self):
        c=self.new('Dense fog')
        self.post('new',dict(kind='Dense fog',area='Patna Junction',qty=1,source='other-session'))
        self.assertEqual(self.post('public')['alerts'],[])
        self.post('publish',c,True)
        self.assertEqual(self.post('public')['alerts'],[dict(kind='Dense fog',area='Patna Junction')])
    def test_flow(self):
        d=self.post('draft',{'message':'Patna Junction par 3 kambal chahiye'})
        self.assertEqual(d,dict(area='Patna Junction',kind='Blankets',qty=3))
        c=self.new()
        self.post('accept',c,True)
        self.assertEqual(self.post('desk',{},True)[0]['partner'],2)
        self.post('resolve',c,True)
        self.assertEqual(self.post('track',c)['status'],'Resolved')
    def test_duplicate(self):
        self.new()
        self.new()
        self.assertEqual(sum(c['flag'] for c in self.post('desk',{},True)),1)
    def test_race(self):
        c=self.new()
        def reserve(_):
            try:self.post('accept',c,True);return 1
            except HTTPError:return 0
        with ThreadPoolExecutor(2) as pool:
            self.assertEqual(sum(pool.map(reserve,range(2))),1)
        self.assertEqual(self.post('inventory',{},True)[1]['stock'],9)
    def test_shortage(self):
        c=self.new(qty=13)
        with self.assertRaises(HTTPError):self.post('accept',c,True)
        self.assertEqual(self.post('track',c)['status'],'Review')
    def test_invalid(self):
        with self.assertRaises(HTTPError):self.new(qty=-1)
    def test_lambda_handler(self):
        self.assertEqual(app.handler(json.loads((app.ROOT/'event.json').read_text()),None)['partner'],2)

    def test_extraction(self):
        from benchmark import CLEAR,UNCLEAR,predict
        for m,a,k,q in CLEAR:
            self.assertEqual(predict(m),dict(area=a,kind=k,qty=q),m)
        for m in UNCLEAR:
            self.assertIsNone(predict(m),m)

    def test_offer(self):
        for partner,stock in [(1,1),(5,40)]:
            item={'id':self.post('offer',dict(kind='Blankets' if partner==1 else 'Meals',qty=5))['id']}
            def inventory():
                return self.post('inventory',{},True)[partner-1]['stock']
            self.assertEqual(inventory(),stock)
            self.assertNotIn(item['id'],json.dumps(self.post('public')))
            with self.assertRaises(HTTPError):self.post('credit',item)
            with self.assertRaises(HTTPError):self.post('publish',item,True)
            def accept(_):
                try:
                    self.post('credit',item,True)
                    return 1
                except HTTPError:
                    return 0
            with ThreadPoolExecutor(2) as pool:
                self.assertEqual(sum(pool.map(accept,range(2))),1)
            self.assertEqual(inventory(),stock+5)
            self.assertEqual(self.post('track',item)['status'],'Accepted')

    def test_decline(self):
        item=self.post('offer',dict(kind='Meals',qty=10))
        self.post('decline',item,True)
        with self.assertRaises(HTTPError):self.post('credit',item,True)
        self.assertEqual(self.post('inventory',{},True)[4]['stock'],40)

    def test_tutorial_seek(self):
        for lang in ('en','hi'):
            name=f'winter-{lang}.mp4'
            url=f'http://127.0.0.1:{self.host.server_port}/{name}'
            data=(app.ROOT/name).read_bytes()
            for span,expected in [('100-199',data[100:200]),('-16',data[-16:]),(f'{len(data)-10}-',data[-10:])]:
                with urlopen(Request(url,headers={'Range':'bytes='+span}),timeout=10) as reply:
                    self.assertEqual(reply.status,206)
                    self.assertEqual(reply.headers['Accept-Ranges'],'bytes')
                    self.assertEqual(reply.read(),expected)
            with self.assertRaises(HTTPError) as failure:
                urlopen(Request(url,headers={'Range':f'bytes={len(data)}-'}),timeout=10)
            self.assertEqual(failure.exception.code,416)
            failure.exception.close()

    def test_large_requests_and_offers(self):
        for n in (101,3000,1000000):
            event=app.draft(f'Patna Junction par {n} kambal chahiye')
            self.assertEqual(event['qty'],n)
            case=self.post('new',event)
            with self.assertRaises(HTTPError):self.post('accept',case,True)
            self.assertEqual(self.post('track',case)['status'],'Review')
            offer=self.post('offer',dict(kind='Blankets',qty=n))
            self.assertEqual(offer['status'],'Verify quantity')
            self.post('verifyOffer',offer,True)
            self.post('decline',offer,True)
        for n in (0,-5,2.5,'',1000001):
            with self.assertRaises(HTTPError):self.new(qty=n)
            with self.assertRaises(HTTPError):self.post('offer',dict(kind='Meals',qty=n))
        self.assertEqual(self.new(qty=None).keys(),{'id'})
        stock=[dict(id=1,area='Danapur',kind='Blankets',stock=1000000)]
        self.assertEqual(app.handler(event|dict(partners=stock),None)['partner'],1)
        self.assertIsNone(app.handler(event|dict(qty=1000001,partners=stock),None)['partner'])

    def test_bulk_offer(self):
        body=dict(kind='Meals',pickup='Patliputra Kurji Road',qty=30000)
        def stock():return self.post('inventory',{},True)[4]['stock']
        initial=stock()
        self.assertEqual(self.post('offer',body|dict(qty=100))['status'],'Review')
        item=self.post('offer',body)
        self.assertEqual(item['status'],'Verify quantity')
        self.assertNotIn(item['id'],str(self.post('public')))
        for op in ['credit','verifyOffer']:
            with self.assertRaises(HTTPError):self.post(op,item)
        with self.assertRaises(HTTPError):self.post('credit',item,True)
        self.assertEqual(stock(),initial)
        self.post('verifyOffer',item,True)
        self.assertEqual(self.post('track',item)['status'],'Review')
        with self.assertRaises(HTTPError):self.post('verifyOffer',item,True)
        self.assertEqual(stock(),initial)
        self.post('credit',item,True)
        with self.assertRaises(HTTPError):self.post('credit',item,True)
        self.assertEqual(stock(),initial+30000)
        big=self.post('offer',body|dict(qty=101))
        self.assertEqual(big['status'],'Verify quantity')
        self.post('decline',big,True)
        with self.assertRaises(HTTPError):self.post('verifyOffer',big,True)
        self.assertEqual(stock(),initial+30000)

    def test_offer_errors(self):
        for q in (None,0,-1,2.5,True):
            with self.assertRaisesRegex(ValueError,'whole number'):
                app.action('offer',dict(kind='Meals',qty=q))
        with self.assertRaisesRegex(ValueError,'pickup area'):
            app.action('offer',dict(kind='Meals',qty=30000,pickup='unknown city'))
        with self.assertRaisesRegex(ValueError,'too large'):
            app.action('offer',dict(kind='Meals',qty=2**53))

    def test_invalid_offer(self):
        for p,q in [(3,2),(99,1),(1,0),(5,-1),(1,True),(1,101)]:
            with self.assertRaises(HTTPError):self.post('offer',dict(partner=p,qty=q))

    def test_nearest(self):
        c=self.new(qty=1)
        self.post('accept',c,True)
        self.assertEqual(self.post('desk',{},True)[0]['partner'],1)

    def test_all_private_kinds(self):
        for kind in app.KINDS:
            c=self.new(kind,1)
            with self.assertRaises(HTTPError):self.post('publish',c,True)
        self.assertFalse(self.post('public')['alerts'])

    def test_expiry(self):
        import time
        c=self.new('Dense fog')
        self.post('new',dict(kind='Dense fog',area='Patna Junction',qty=1,source='other-session'))
        self.post('publish',c,True)
        with patch('app.time.time',return_value=time.time()+7201):
            self.assertFalse(self.post('public')['alerts'])

    def test_sam_failure(self):
        c=self.new()
        with patch.object(app,'SAM',True),patch('app.subprocess.run',side_effect=OSError):
            with self.assertRaises(HTTPError):self.post('accept',c,True)
        self.assertEqual(self.post('track',c)['status'],'Review')
        self.assertEqual(self.post('inventory',{},True)[1]['stock'],12)

    def test_pending_match_does_not_block(self):
        case=self.new()
        started,release=threading.Event(),threading.Event()
        def slow(event):
            started.set()
            if not release.wait(8):
                raise TimeoutError()
            return app.handler(event,None)
        with patch.object(app,'match',side_effect=slow), ThreadPoolExecutor(4) as pool:
            reserve=pool.submit(self.post,'accept',case,True)
            try:
                self.assertTrue(started.wait(3))
                self.assertEqual(pool.submit(self.post,'track',case).result(2)['status'],'Review')
                self.assertEqual(pool.submit(self.post,'inventory',{},True).result(2)[1]['stock'],12)
                pool.submit(self.post,'dismiss',case,True).result(2)
            finally:
                release.set()
            with self.assertRaises(HTTPError):
                reserve.result()
        self.assertEqual(self.post('track',case)['status'],'Dismissed')
        self.assertEqual(self.post('inventory',{},True)[1]['stock'],12)

    def test_competing_cases(self):
        cases=[self.new(qty=8) for _ in range(2)]
        barrier=threading.Barrier(2,timeout=5)
        def concurrent(event):
            barrier.wait()
            return app.handler(event,None)
        def reserve(case):
            try:
                self.post('accept',case,True)
                return 200
            except HTTPError as exc:
                return exc.code
        with patch.object(app,'match',side_effect=concurrent), ThreadPoolExecutor(2) as pool:
            self.assertEqual(sorted(pool.map(reserve,cases)),[200,400])
        self.assertEqual(sorted(self.post('track',c)['status'] for c in cases),['Reserved','Review'])
        self.assertEqual(self.post('inventory',{},True)[1]['stock'],4)

    def test_new_nearer_stock(self):
        case=self.new()
        def donate(event):
            offer=app.action('offer',dict(kind='Blankets',qty=2))
            app.action('credit',offer,app.KEY)
            return app.handler(event,None)
        with patch.object(app,'match',side_effect=donate):
            with self.assertRaises(HTTPError):self.post('accept',case,True)
        self.assertEqual(self.post('track',case)['status'],'Review')
        self.assertEqual(self.post('inventory',{},True)[1]['stock'],12)
        self.post('accept',case,True)
        self.assertEqual(self.post('desk',{},True)[0]['partner'],1)

    def test_bad_events(self):
        event=json.loads((app.ROOT/'event.json').read_text())
        for bad in [dict(qty=0),dict(qty=True),dict(qty=1000001),dict(area='unknown'),
                    dict(kind='Dense fog'),dict(partners=[{},None])]:
            self.assertIsNone(app.handler(event|bad,None)['partner'])

    def test_sam_errors(self):
        from subprocess import CalledProcessError,TimeoutExpired,CompletedProcess
        case=self.new()
        for effect in [CalledProcessError(1,'sam'),TimeoutExpired('sam',100),
                       CompletedProcess([],0,'bad JSON'),CompletedProcess([],0,'{}')]:
            with self.subTest(effect=effect), patch.object(app,'SAM',True), patch(
                    'app.subprocess.run',side_effect=[effect]):
                with self.assertRaises(HTTPError) as err:self.post('accept',case,True)
                self.assertEqual(err.exception.code,400)
                self.assertEqual(self.post('track',case)['status'],'Review')
                self.assertEqual(self.post('inventory',{},True)[1]['stock'],12)

    def test_offer_fields(self):
        offer=self.post('offer',dict(kind='Blankets',qty=2))
        for record in (offer,self.post('track',offer)):
            self.assertEqual(set(record),{'offer','id','area','kind','qty','status'})

    def test_origins(self):
        port=self.host.server_port
        for origin in [f'http://localhost:{port}',f'http://127.0.0.1:{port}','https://example.org','http://localhost:1']:
            req=Request('http://127.0.0.1:%d/public'%self.host.server_port,b'{}',
                        {'Content-Type':'application/json','Origin':origin})
            if origin.startswith('https') or origin.endswith(':1'):
                with self.assertRaises(HTTPError) as err:urlopen(req)
                err.exception.close()
                self.assertEqual(err.exception.code,400)
            else:
                with urlopen(req) as res:
                    self.assertEqual(res.headers['X-Frame-Options'],'DENY')
                    self.assertEqual(res.status,200)

    def test_natural_drafts(self):
        for phrase,qty in [('Patna Junction, 3 blankets',3),
                           ('Patna Junction ke liye char kambal chaiye',4),
                           ('पटना जंक्शन पर पांच कंबल चाहिए',5)]:
            self.assertEqual(app.draft(phrase),dict(area='Patna Junction',kind='Blankets',qty=qty))
        for phrase in ['Danapur, 2,5 meals','Danapur 2, 3 meals','Danapur: no 2 meals',
                       'दानापुर में तीन या चार कंबल','Danapur, -3 meals']:
            with self.assertRaises(ValueError):app.draft(phrase)

    def test_civic_routing(self):
        for issue,desk in app.DESKS.items():
            with self.subTest(issue=issue):
                case=self.new(issue,1)
                if issue in ('Dense fog','Thunderstorm','Felt shaking'):self.post('new',dict(kind=issue,area='Patna Junction',qty=1,source='other-session'))
                self.assertEqual(self.post('public')['alerts'],[])
                with self.assertRaises(HTTPError):self.post('publish',case)
                self.assertEqual(self.post('publish',case,True)['desk'],desk)
                self.assertEqual(self.post('track',case)['desk'],desk)
                self.assertEqual(self.post('ack',case,True)['status'],'Acknowledged')
                self.assertEqual(self.post('public')['alerts'],[dict(kind=issue,area='Patna Junction')])
                self.assertEqual(self.post('close',case,True)['status'],'Resolved')
                self.assertEqual(self.post('public')['alerts'],[])

    def test_no_private_publication_after_ack(self):
        case=self.new('Welfare check',1)
        self.post('accept',case,True)
        for op in ['history','ack','close']:
            with self.assertRaises(HTTPError):self.post(op,case)
        self.post('ack',case,True)
        with self.assertRaises(HTTPError):self.post('publish',case,True)
        self.assertEqual(self.post('public')['alerts'],[])
        self.assertEqual(self.post('history',{},True)[0]['desk'],'Night Outreach')
        self.post('close',case,True)
        self.assertNotIn(case['id'],json.dumps(self.post('public')))

    def test_minimal_civic_payload(self):
        event=dict(area='Danapur',kind='Road damage')
        self.assertEqual(app.route(event,None)['desk'],'Road maintenance desk')
        for extra in [dict(kind='Blankets'),dict(media='data'),dict(name='sample'),dict(area='Elsewhere')]:
            self.assertIsNone(app.route(event|extra,None)['desk'])

    def test_civic_failure(self):
        case=self.new('Street waste')
        with patch.object(app,'SAM',True),patch('app.subprocess.run',side_effect=OSError):
            with self.assertRaises(HTTPError):self.post('publish',case,True)
        self.assertEqual(self.post('track',case)['status'],'Review')
        self.assertEqual(self.post('public')['alerts'],[])

    def test_civic_dismiss_race(self):
        case=self.new('Road damage')
        def external(fn,policy,event):
            self.assertEqual(set(event),{'area','kind'})
            self.post('dismiss',case,True)
            return policy(event,None)
        with patch('app.invoke',side_effect=external):
            with self.assertRaises(HTTPError):self.post('publish',case,True)
        self.assertEqual(self.post('track',case)['status'],'Dismissed')
        self.assertEqual(self.post('public')['alerts'],[])

    def test_suggestions(self):
        for message,kind in [('Danapur mein kachra hai','Street waste'),
                             ('गांधी मैदान में घना कोहरा','Dense fog'),
                             ('Road damage near Patna Junction','Road damage'),
                             ('they are sleeping outdoors in Danapur','Welfare check')]:
            self.assertEqual(self.post('suggest',dict(message=message))['kind'],kind)
        for phrase in ['accident on road','घायल','ambulance chahiye']:
            self.assertEqual(self.post('suggest',dict(message=phrase)),dict(urgent=True))
        for phrase in ['no garbage','no road damage','road damage or waste']:
            self.assertFalse(self.post('suggest',dict(message=phrase)))
        self.assertEqual(self.post('desk',{},True),[])

    def test_media_limits(self):
        for mode,n in [('vision',12),('voice',700000),('voice',3201)]:
            req=Request('http://127.0.0.1:%d/%s'%(self.host.server_port,mode),b'a'*n,
                        {'Content-Type':'application/octet-stream'})
            with patch('app.infer') as process, self.assertRaises(HTTPError) as err:
                urlopen(req,timeout=5)
            process.assert_not_called()
            self.assertEqual(err.exception.code,400)
            err.exception.close()

    def test_weather_opt_in(self):
        import context_local
        with patch.dict(context_local._cache,{},clear=True),patch('context_local.urlopen',side_effect=OSError) as get:
            self.post('public')
            self.post('suggest',dict(message='cold night'))
            get.assert_not_called()
            self.assertEqual(self.post('weather',dict(area='fictional')),{'unavailable':True})
            get.assert_called_once_with(context_local.URL,timeout=6)

    def test_spa_routes_and_enriched_public(self):
        for route in ('/report','/donate','/track','/help','/desk','/report?type=civic&step=2'):
            html=urlopen(f'http://127.0.0.1:{self.host.server_port}{route}',timeout=5).read().decode('utf-8')
            self.assertIn('Outfit',html)
            self.assertIn('Noto+Sans+Devanagari',html)
        pub=self.post('public')
        self.assertTrue(pub['hubs'])
        self.assertIn('hours',pub['hubs'][0])
        self.assertTrue(any(s['area']=='Patna Junction' for s in pub['shortages']))

    def test_blind_drop_handoff_and_seed_demo(self):
        drop=self.post('offer',dict(kind='Blankets',qty=4,note='Four wool blankets',pickup='Gandhi Maidan',handoffMode='dropoff',handoffWindow='Today · 6:00–8:00 PM'))
        self.assertTrue(drop['bagTag'].startswith('BAG-'))
        self.assertEqual(drop['handoffMode'],'dropoff')
        self.assertNotIn('relayPin',drop)
        relay=self.post('offer',dict(kind='Meals',qty=20,note='Packed hot meals',pickup='Patna Junction',handoffMode='relay',handoffWindow='Today · 7:00–7:30 PM'))
        self.assertTrue(relay['bagTag'].startswith('BAG-'))
        self.assertEqual(len(relay['relayPin']),4)
        self.assertEqual(self.post('track',dict(id=relay['id']))['relayPin'],relay['relayPin'])
        self.assertEqual(self.post('seedDemo',{},True),dict(seeded=True))
        rows=self.post('desk',{},True)
        self.assertGreaterEqual(len(rows),4)
        self.assertTrue(any(r.get('flag') for r in rows))

    def test_hub_stock_is_per_kind(self):
        hubs={h['area']:h for h in self.post('public',{})['hubs']}
        junction={s['kind']:s['stock'] for s in hubs['Patna Junction']['stock']}
        self.assertEqual(junction,{'Blankets':1,'Meals':40})
        maidan={s['kind']:s['stock'] for s in hubs['Gandhi Maidan']['stock']}
        self.assertEqual(maidan,{'Blankets':12})  # Welfare checks are not stock.

    def test_cluster_brief_validates_input(self):
        for bad in [dict(area='Nowhere',kind='Blankets',count=2),dict(area='Patna Junction',kind='<b>',count=2),
                    dict(area='Patna Junction',kind='Blankets',count=[1]),dict(area='Patna Junction',kind='Blankets',count=2,totalQty='9')]:
            with self.assertRaises(HTTPError) as err:self.post('clusterBrief',bad,True)
            self.assertEqual(err.exception.code,400)
        self.assertFalse(self.post('public',{})['ai'])

    def test_guide_groq_and_safety(self):
        import os
        urgent=self.post('guide',dict(query='An accident happened on the road',lang='en'))
        self.assertTrue(urgent['urgent'])
        self.assertEqual(urgent['provider'],'safety-rule')
        self.assertIn('112',urgent['reply'])
        child=self.post('guide',dict(query='एक बच्चा खो गया है',lang='hi'))
        self.assertTrue(child['urgent'])
        self.assertIn('1098',child['reply'])
        mock_payload=json.dumps({
            'model':'openai/gpt-oss-120b',
            'choices':[{'message':{'content':json.dumps({
                'reply':'Open Private assistance to request blankets near Patna Junction.',
                'routes':['private'],
                'kind':'Blankets',
                'area':'Patna Junction'
            })}}]
        }).encode('utf-8')
        fake_resp=type('Resp',(),{'__enter__':lambda s:s,'__exit__':lambda *a:None,'read':lambda s:mock_payload})()
        with patch.dict(os.environ,{'GROQ_API_KEY':'test-key'}),patch('groq_guide.urllib.request.urlopen',return_value=fake_resp) as req_mock:
            res=self.post('guide',dict(query='Someone needs blankets at Patna Junction',lang='en'))
        req_mock.assert_called_once()
        self.assertEqual(res['provider'],'groq')
        self.assertEqual(res['model'],'openai/gpt-oss-120b')
        self.assertEqual(res['routes'],['private'])
        self.assertEqual(res['kind'],'Blankets')
        self.assertEqual(res['area'],'Patna Junction')

    def test_hackathon_ai_intake_cluster_and_blind_impact(self):
        import os
        # 1. Groq Hinglish intake parsing (mocked) while negations stay local
        self.assertEqual(self.post('suggest',dict(message='no garbage',ai=True)),{})
        intake_payload=json.dumps({
            'model':'openai/gpt-oss-120b',
            'choices':[{'message':{'content':json.dumps({
                'kind':'Blankets',
                'area':'Patna Junction',
                'qty':4,
                'band':'Two to five'
            })}}]
        }).encode('utf-8')
        fake_resp=type('Resp',(),{'__enter__':lambda s:s,'__exit__':lambda *a:None,'read':lambda s:intake_payload})()
        with patch.dict(os.environ,{'GROQ_API_KEY':'test-key'}),patch('groq_guide.urllib.request.urlopen',return_value=fake_resp):
            parsed=self.post('suggest',dict(message='Patna Jn gate 2 pe 4 buzurg bina kambal thand me baithe hain',ai=True,channel='private'))
        self.assertEqual(parsed['provider'],'groq')
        self.assertEqual(parsed['kind'],'Blankets')
        self.assertEqual(parsed['area'],'Patna Junction')
        self.assertEqual(parsed['qty'],4)

        # 2. Cluster merge + brief + Blind Impact delivery
        self.post('seedDemo',{},True)
        brief=self.post('clusterBrief',dict(area='Patna Junction',kind='Blankets',count=2,totalQty=7,lang='en'),True)
        self.assertIn('Patna Junction',brief['brief'])
        merged=self.post('mergeCluster',dict(area='Patna Junction',kind='Blankets'),True)
        self.assertEqual(merged['mergedCount'],1)
        self.assertEqual(merged['qty'],7)
        accepted=self.post('acceptedOffers',{},True)
        self.assertTrue(any(o['id']=='offer-demo-accepted' for o in accepted))
        delivered=self.post('deliverOffer',dict(id='offer-demo-accepted'),True)
        self.assertEqual(delivered['status'],'Delivered')
        self.assertIn('Distributed locally',delivered['deliveredNote'])
        tracked=self.post('track',dict(id='offer-demo-accepted'))
        self.assertEqual(tracked['status'],'Delivered')
        self.assertIn('Distributed locally',tracked['deliveredNote'])
