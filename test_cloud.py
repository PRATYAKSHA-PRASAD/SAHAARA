"""No account, credentials or network required. Optional SDK tests use fictional keys."""
import json
import os
from pathlib import Path
import unittest
from unittest.mock import patch
from importlib.util import find_spec
import app
import cloud_client as client
from service import url_adapter as adapter

URLS = {"SAHAARA_"+n.upper()+"_URL": "https://"+n.lower()*5+".lambda-url.ap-south-1.on.aws/"
        for n in client.NAMES}
SAMPLE = json.loads(Path(__file__).with_name("event.json").read_text())
FIXTURES = [
    ("Match", adapter.match, SAMPLE, {"partner": 2, "km": 2.05}),
    ("Route", adapter.route, {"area":"Danapur", "kind":"Fallen tree"}, {"desk":"Road access desk"}),
    ("Refer", adapter.refer, {"area":"Delhi", "kind":"Meals"}, {"desk":"Food support desk"}),
]


def envelope(data):
    return dict(version="2.0", rawPath="/", isBase64Encoded=False, body=json.dumps(data),
                requestContext={"http":{"method":"POST"}, "authorizer":{"iam":{"userArn":"fixture"}}})


class Cloud(unittest.TestCase):
    def test_adapters(self):
        for name, handler, event, expected in FIXTURES:
            self.assertEqual(handler(event, None), expected)
            result=handler(envelope(event), None)
            self.assertEqual(result["statusCode"], 200)
            self.assertEqual(json.loads(result["body"]), expected)
            self.assertEqual(handler(dict(envelope(event),requestContext={}), None)["statusCode"],403)
            self.assertEqual(handler(dict(envelope(event),body="{"),None)["statusCode"],400)

    def test_private_fields_never_signed(self):
        for name, handler, event, expected in FIXTURES:
            for field in ("description","pin","locality","note","id","source"):
                with self.assertRaises(ValueError):
                    client.payload(name,dict(event,**{field:"private"}))
        with self.assertRaises(ValueError):
            client.payload("Match",dict(SAMPLE,partners=[dict(SAMPLE["partners"][0],contact="private")]))

    @patch.dict(os.environ, URLS)
    def test_host_and_mismatch(self):
        with patch.object(client,"post",return_value={"partner":1}) as post:
            with self.assertRaises(ValueError):
                client.invoke("Match",SAMPLE,FIXTURES[0][-1])
            post.assert_called_once()
            os.environ["SAHAARA_MATCH_URL"]="https://example.invalid/"
            with self.assertRaises(ValueError):
                client.invoke("Match",SAMPLE,FIXTURES[0][-1])
            post.assert_called_once()

    def test_default(self):
        with patch.object(app,"SAM",False),patch.object(app,"CLOUD",False),patch.object(client,"post") as post:
            self.assertEqual(app.invoke("Match",app.handler,SAMPLE),FIXTURES[0][-1])
            post.assert_not_called()

    @unittest.skipUnless(find_spec("boto3"),"optional SDK unavailable")
    @patch.dict(os.environ, URLS)
    @patch.object(app,"CLOUD",True)
    def test_mock_http(self):
        from botocore.credentials import Credentials
        with patch("boto3.Session") as session,patch("http.client.HTTPSConnection") as https:
            session.return_value.get_credentials.return_value=Credentials("fixture","test","fake-session")
            conn=https.return_value
            resp=conn.getresponse.return_value
            resp.status=200
            for name,handler,event,expected in FIXTURES:
                resp.read.return_value=handler(envelope(event),None)["body"].encode()
                self.assertEqual(app.invoke(name,handler,event),expected)
                method,path,body,headers=conn.request.call_args.args
                self.assertEqual((method,path),("POST","/"))
                self.assertEqual(event,json.loads(body))
                self.assertIn("/ap-south-1/lambda/aws4_request",headers["Authorization"])
                self.assertIn("X-Amz-Security-Token",headers)
            for code in (301,403,500):
                resp.status=code
                with self.assertRaises(ValueError):
                    app.invoke("Match",app.handler,SAMPLE)
