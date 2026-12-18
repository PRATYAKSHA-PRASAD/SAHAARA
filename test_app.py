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
