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
    def test_private(self):
        c=self.new()
        with self.assertRaises(HTTPError):self.post('desk')
        with self.assertRaises(HTTPError):self.post('publish',c,True)
        self.assertNotIn(c['id'],json.dumps(self.post('public')))
        self.assertEqual(self.post('public')['alerts'],[])
    def test_alert(self):
        c=self.new('Dense fog')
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
        self.assertEqual(self.post('public')['partners'][1]['stock'],9)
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
            item={'id':self.post('offer',dict(partner=partner,qty=5))['id']}
            def inventory():
                return self.post('public')['partners'][partner-1]['stock']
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
        item=self.post('offer',dict(partner=5,qty=10))
        self.post('decline',item,True)
        with self.assertRaises(HTTPError):self.post('credit',item,True)
        self.assertEqual(self.post('public')['partners'][4]['stock'],40)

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
        self.post('publish',c,True)
        with patch('app.time.time',return_value=time.time()+7201):
            self.assertFalse(self.post('public')['alerts'])

    def test_sam_failure(self):
        c=self.new()
        with patch.object(app,'SAM',True),patch('app.subprocess.run',side_effect=OSError):
            with self.assertRaises(HTTPError):self.post('accept',c,True)
        self.assertEqual(self.post('track',c)['status'],'Review')
        self.assertEqual(self.post('public')['partners'][1]['stock'],12)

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
                self.assertEqual(pool.submit(self.post,'public').result(2)['partners'][1]['stock'],12)
                pool.submit(self.post,'dismiss',case,True).result(2)
            finally:
                release.set()
            with self.assertRaises(HTTPError):
                reserve.result()
        self.assertEqual(self.post('track',case)['status'],'Dismissed')
        self.assertEqual(self.post('public')['partners'][1]['stock'],12)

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
        self.assertEqual(self.post('public')['partners'][1]['stock'],4)

    def test_new_nearer_stock(self):
        case=self.new()
        def donate(event):
            offer=app.action('offer',dict(partner=1,qty=2))
            app.action('credit',offer,app.KEY)
            return app.handler(event,None)
        with patch.object(app,'match',side_effect=donate):
            with self.assertRaises(HTTPError):self.post('accept',case,True)
        self.assertEqual(self.post('track',case)['status'],'Review')
        self.assertEqual(self.post('public')['partners'][1]['stock'],12)
        self.post('accept',case,True)
        self.assertEqual(self.post('desk',{},True)[0]['partner'],1)

    def test_bad_events(self):
        event=json.loads((app.ROOT/'event.json').read_text())
        for bad in [dict(qty=0),dict(qty=True),dict(qty=101),dict(area='unknown'),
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
                self.assertEqual(self.post('public')['partners'][1]['stock'],12)

    def test_offer_fields(self):
        offer=self.post('offer',dict(partner=1,qty=2))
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
