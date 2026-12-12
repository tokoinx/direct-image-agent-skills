import io,json,base64,os,sys,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'adapter')]
import build,google_nb3 as g

def png(size=(1024,1024),alpha=0):
    im=Image.new('RGBA',size,(50,40,20,alpha))
    im.putpixel((0,0),(0,128,0,255))
    b=io.BytesIO()
    im.save(b,format='PNG')
    return b.getvalue()
def response(data):
    return {'candidates':[{'finishReason':'STOP','content':{'parts':[{'text':'ignored'},
        {'thought':True,'inlineData':{}},{'inlineData':{'mimeType':'image/png','data':base64.b64encode(data).decode()}}]}}]}
class Tests(unittest.TestCase):
    def setUp(self):
        d=tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.folder=Path(d.name).resolve()
        self.p=self.folder/'private.png'
        self.log=self.folder/'google-nb3-tasks.jsonl'
        for name,m in [('env',patch.dict(os.environ,dict(NB3_ALLOW_PAID='YES',GOOGLE_CLOUD_PROJECT='demo-project',NB3_EST_USD_PER_CALL='0.1'))),
                       ('auth',patch.object(g.subprocess,'run')),('conn',patch.object(g.http.client,'HTTPSConnection'))]:
            setattr(self,name,m.start())
            self.addCleanup(m.stop)
        self.auth.return_value.stdout='test'
        self.r=self.conn.return_value.getresponse.return_value
        self.r.status=200
        self.r.read.return_value=json.dumps(response(png())).encode()
    def go(self):
        g.generate('private phrase',self.p,[],ratio='1:1',size='1K',background='transparent')
    def test_direct(self):
        self.go()
        self.conn.assert_called_once_with('aiplatform.googleapis.com',timeout=300)
        args=self.conn.return_value.request.call_args.args
        self.assertEqual(args[1],'/v1/projects/demo-project/locations/global/publishers/google/models/gemini-nano-banana-3:generateContent')
        self.assertEqual(args[3]['Authorization'],'Bearer test')
        self.assertEqual(self.p.read_bytes(),png())
        self.assertNotIn('private',self.log.read_text())
        rows=list(map(json.loads,self.log.read_text().splitlines()))
        self.assertEqual([x['status'] for x in rows],['attempt','saved'])
        self.assertIsNone(rows[1]['usd'])
        self.assertEqual(rows[1]['id'],rows[0]['id'])
    def test_refs(self):
        self.p.write_bytes(png())
        body=g.request_body('x',[self.p,self.p],'3:4','2K','transparent','high')
        self.assertEqual(len(body['contents'][0]['parts']),3)
        self.assertEqual(body['generationConfig']['thinkingConfig']['thinkingLevel'],'HIGH')
        self.assertEqual(body['generationConfig']['imageConfig']['background'],'TRANSPARENT')
    def test_text(self):
        body=g.request_body('x',[],'auto','1K','auto','medium')
        self.assertEqual(body['contents'][0]['parts'],[{'text':'x'}])
        self.assertNotIn('aspectRatio',body['generationConfig']['imageConfig'])
    def test_invalid(self):
        for refs,ratio in [([],'oops'),([self.p]*15,'auto')]:
            with self.assertRaises(ValueError): g.request_body('x',refs,ratio,'1K','auto','medium')
    def test_bad_image(self):
        for b in [png()[:-16],png(alpha=255),png((2,3)),b'x']:
            with self.assertRaises(RuntimeError): g.image_result(response(b),True,'1K','1:1')
    def test_large(self):
        self.assertEqual(g.decode(png((5440,3060)),True,'4K','16:9')[1:],(5440,3060))
    def test_all_clear(self):
        b=io.BytesIO()
        Image.new('RGBA',(10,10)).save(b,'PNG')
        with self.assertRaises(RuntimeError): g.image_result(response(b.getvalue()),True)
    def test_empty(self):
        for r in [{},{'candidates':[]},response(b'invalid')]:
            with self.assertRaises(RuntimeError): g.image_result(r)
    def test_old(self):
        self.p.write_bytes(b'old')
        with self.assertRaises(FileExistsError): self.go()
        self.assertEqual(self.p.read_bytes(),b'old')
        self.auth.assert_not_called()
    def test_project(self):
        os.environ['GOOGLE_CLOUD_PROJECT']='../invalid'
        with self.assertRaises(g.AuthError): self.go()
        self.conn.assert_not_called()
    def test_auth(self):
        self.auth.side_effect=OSError()
        with self.assertRaises(g.AuthError): self.go()
        self.assertNotIn('attempt',self.log.read_text())
    def test_timeout(self):
        self.conn.return_value.request.side_effect=TimeoutError()
        with self.assertRaises(TimeoutError): self.go()
        self.assertIn('unknown',self.log.read_text())
        self.conn.return_value.request.assert_called_once()
    def test_http(self):
        for code,error in [(429,g.QuotaError),(503,g.QuotaError),(401,g.AuthError),(403,g.AuthError),(302,RuntimeError),(500,RuntimeError)]:
            self.r.status=code
            with self.assertRaises(error): self.go()
        self.assertEqual(self.conn.return_value.request.call_count,6)
        self.assertFalse(self.p.exists())
    def test_no_consent(self):
        os.environ.pop('NB3_ALLOW_PAID')
        with self.assertRaises(PermissionError): self.go()
        self.auth.assert_not_called()
    def test_ledger_symlink(self):
        self.log.symlink_to(self.folder/'else')
        with self.assertRaises(ValueError): self.go()
        self.auth.assert_not_called()
    def test_traversal(self):
        for x in ('../x','/x'):
            with self.assertRaises(ValueError): g.child(self.folder,x)
    def test_response_limit(self):
        with patch.object(g,'LIMIT',2):
            with self.assertRaises(RuntimeError): self.go()
        self.assertFalse(self.p.exists())
    def test_fail_closed(self):
        with self.assertRaises(ValueError): build.replace_block('a c','a','b','new')
        with self.assertRaises(ValueError): build.patch_js('x',False)
    def test_names(self):
        for n in build.NAMES: self.assertIn('name: '+n,(ROOT/'skills'/n/'SKILL.md').read_text())
    def test_provider(self):
        (self.folder/'template.html').write_text('EVOLINK_API_KEY')
        with self.assertRaises(ValueError): build.scan(self.folder)
    def test_conflict(self):
        (self.folder/build.NAMES[0]).mkdir()
        with self.assertRaises(FileExistsError): build.install(self.folder,[self.folder])
    def test_input_digest(self):
        (self.folder/'LICENSE').write_text('unexpected')
        with self.assertRaises(ValueError): build.build(self.folder,self.folder/'out')
        self.assertFalse((self.folder/'out').exists())
