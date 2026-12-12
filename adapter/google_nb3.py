"""Modified from Direct v0.1. Single-provider, single-attempt client."""
import argparse, base64, http.client, io, json, math, os, re, subprocess
import sys, tempfile, time, uuid
from pathlib import Path
from PIL import Image

MODEL = 'gemini-nano-banana-3'
HOST = 'aiplatform.googleapis.com'
LIMIT = 128 * 1024**2

class QuotaError(RuntimeError): pass
class AuthError(RuntimeError): pass

def load_env_file(path):
    for line in Path(path).read_text().splitlines():
        k, _, v = line.partition('=')
        if k.strip() in {'GOOGLE_CLOUD_PROJECT','NB3_EST_USD_PER_CALL'}:
            os.environ.setdefault(k.strip(),v.strip().strip('"').strip("'"))

def project_id():
    p=os.getenv('GOOGLE_CLOUD_PROJECT','')
    if not re.fullmatch(r'[a-z][a-z0-9-]{4,28}[a-z0-9]|[0-9]{6,20}',p):
        raise AuthError('invalid project')
    return p

def safe(p):
    p=Path(p)
    if '..' in p.parts or any(x.is_symlink() for x in (p,*p.parents)):
        raise ValueError('unsafe path')
    return p

def child(root,name):
    if Path(name).is_absolute(): raise ValueError('absolute job path')
    return safe(Path(root)/name)

DIMENSIONS={
 '1:1':[(1024,1024),(2048,2048),(4096,4096)],
 '2:3':[(832,1248),(1664,2496),(3328,4992)],
 '3:4':[(864,1152),(1752,2336),(3504,4672)],
 '4:5':[(895,1120),(1817,2272),(3634,4544)],
 '9:16':[(756,1344),(1530,2720),(3060,5440)],
 '21:9':[(1493,640),(3061,1312),(6122,2624)],
 '1:4':[(512,2048),(1024,4096),(2048,8192)],
 '1:8':[(352,2816),(704,5632),(1408,11264)]}
for key,values in list(DIMENSIONS.items()):
    if key not in ('1:1','21:9'):
        DIMENSIONS[':'.join(reversed(key.split(':')))]=[(h,w) for w,h in values]

def decode(data,transparent=False,size=None,ratio='auto',reference=False):
    try:
        with Image.open(io.BytesIO(data)) as im:
            fmt=im.format
            if fmt not in (('PNG','WEBP','JPEG') if reference else ('PNG',)):
                raise ValueError()
            w,h=im.size
            if w*h>36000000 or getattr(im,'n_frames',1)!=1: raise ValueError()
            if fmt=='PNG':
                if not data.endswith(b'IEND\xaeB\x60\x82'): raise ValueError()
                with Image.open(io.BytesIO(data)) as check: check.verify()
            im.load()
            if transparent:
                if im.mode!='RGBA': raise ValueError()
                low,high=im.getchannel('A').getextrema()
                if low==255 or high==0: raise ValueError()
            if size:
                tier=('1K','2K','4K').index(size)
                if ratio=='auto':
                    if not .8*(1024<<tier)**2 <= w*h <= 1.2*(1024<<tier)**2: raise ValueError()
                elif (w,h)!=DIMENSIONS[ratio][tier]: raise ValueError()
            return Image.MIME[fmt],w,h
    except Exception:
        raise RuntimeError('image decode, alpha or dimensions rejected') from None

def request_body(prompt,refs,ratio,size,background,thinking):
    if not prompt.strip() or len(refs)>14 or size not in ('1K','2K','4K'):
        raise ValueError('invalid prompt, reference count or size')
    if background not in ('auto','transparent','opaque') or thinking not in ('minimal','medium','high'):
        raise ValueError('invalid options')
    if ratio!='auto' and ratio not in DIMENSIONS:
        raise ValueError('invalid ratio')
    parts=[]
    remaining=14000000
    for ref in refs:
        p=safe(ref)
        if not p.is_file() or p.stat().st_size>remaining: raise ValueError('reference limit')
        data=p.read_bytes()
        remaining-=len(data)
        mime=decode(data,reference=True)[0]
        parts.append({'inlineData':{'mimeType':mime,'data':base64.b64encode(data).decode()}})
    parts.append({'text':prompt})
    cfg={'imageSize':size,'imageOutputOptions':{'mimeType':'image/png'}}
    if background!='auto': cfg['background']=background.upper()
    if ratio!='auto': cfg['aspectRatio']=ratio
    return {'contents':[{'role':'user','parts':parts}],'generationConfig':{
        'responseModalities':['TEXT','IMAGE'],'imageConfig':cfg,
        'thinkingConfig':{'thinkingLevel':thinking.upper(),'includeThoughts':False}}}

def image_result(response,transparent=False,size=None,ratio='auto'):
    try:
        c=response['candidates'][0]
        if c['finishReason']!='STOP': raise ValueError()
        parts=[p['inlineData'] for p in c['content']['parts'] if 'inlineData' in p and not p.get('thought')]
        if len(parts)!=1 or parts[0]['mimeType']!='image/png': raise ValueError()
        data=base64.b64decode(parts[0]['data'],validate=True)
    except Exception:
        raise RuntimeError('no single completed PNG') from None
    decode(data,transparent,size,ratio)
    return data

def call_google(body,before_send):
    project=project_id()
    payload=json.dumps(body,ensure_ascii=False).encode()
    if len(payload)>20000000: raise ValueError('local request limit')
    try:
        token=subprocess.run(['gcloud','auth','application-default','print-access-token'],
            capture_output=True,text=True,check=True,timeout=60).stdout.strip()
        if not token: raise ValueError()
    except Exception:
        raise AuthError('ADC unavailable') from None
    conn=http.client.HTTPSConnection(HOST,timeout=300)
    try:
        before_send()
        conn.request('POST',f'/v1/projects/{project}/locations/global/publishers/google/models/{MODEL}:generateContent',
                     payload,{'Authorization':'Bearer '+token,'Content-Type':'application/json'})
        r=conn.getresponse()
        if r.status in (429,503): raise QuotaError('quota or capacity')
        if r.status in (401,403): raise AuthError('access denied')
        if r.status!=200: raise RuntimeError('HTTP '+str(r.status))
        data=r.read(LIMIT+1)
        if len(data)>LIMIT: raise RuntimeError('response limit')
        return json.loads(data)
    finally: conn.close()

def append_record(p,record):
    if p.suffix!='.jsonl': raise ValueError('ledger extension')
    p.parent.mkdir(parents=True,exist_ok=True)
    with os.fdopen(os.open(p,os.O_WRONLY|os.O_APPEND|os.O_CREAT|os.O_NOFOLLOW,0o600),'a') as f:
        if os.fstat(f.fileno()).st_nlink!=1: raise ValueError('shared ledger')
        f.write(json.dumps(record)+'\n')
        f.flush()
        os.fsync(f.fileno())

def generate(prompt,out,refs,*,ratio='3:4',size='2K',background='auto',thinking='medium',ledger=None,label=''):
    out=safe(out)
    ledger=safe(ledger or out.parent/'google-nb3-tasks.jsonl')
    if out.suffix.lower()!='.png' or out.exists(): raise FileExistsError('new PNG required')
    body=request_body(prompt,refs,ratio,size,background,thinking)
    if os.getenv('NB3_ALLOW_PAID')!='YES': raise PermissionError('paid generation disabled')
    estimate=float(os.getenv('NB3_EST_USD_PER_CALL') or '0')
    if not math.isfinite(estimate) or estimate<0: raise ValueError('invalid estimate')
    record=dict(id=uuid.uuid4().hex,at=int(time.time()),model=MODEL,size=size,usd=None)
    def start():
        append_record(ledger,dict(record,status='attempt',estimated_usd=estimate or None))
    status='preflight'
    try:
        def dispatch():
            nonlocal status
            start()
            status='unknown'
        response=call_google(body,dispatch)
        status='invalid_output'
        data=image_result(response,background=='transparent',size,ratio)
        status='storage_error'
        out.parent.mkdir(parents=True,exist_ok=True)
        with tempfile.NamedTemporaryFile(dir=out.parent) as tmp:
            tmp.write(data)
            tmp.flush()
            os.fsync(tmp.fileno())
            os.link(tmp.name,out)
        status='saved'
        return out
    except QuotaError:
        status='capacity'
        raise
    except AuthError:
        status='auth'
        raise
    finally:
        append_record(ledger,dict(record,status=status))

def main():
    p=argparse.ArgumentParser()
    for key,default in [('env-file',None),('prompt',None),('out',None),('ratio','3:4'),('size','2K'),
                        ('background','auto'),('thinking','medium'),('ledger',None)]:
        p.add_argument('--'+key,default=default,required=key=='out')
    p.add_argument('--dry-run',action='store_true')
    p.add_argument('--ref',action='append',default=[])
    a=p.parse_args()
    if a.env_file: load_env_file(safe(a.env_file))
    prompt=a.prompt or sys.stdin.read()
    if a.dry_run:
        print(json.dumps(request_body(prompt,a.ref,a.ratio,a.size,a.background,a.thinking)['generationConfig']))
        return
    generate(prompt,a.out,a.ref,ratio=a.ratio,size=a.size,background=a.background,thinking=a.thinking,ledger=a.ledger)

if __name__=='__main__':
    try: main()
    except Exception as e: sys.exit('Generation stopped: '+type(e).__name__)
