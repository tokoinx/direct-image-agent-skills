#!/usr/bin/env python3
"""Modified from Direct v0.1. Build the five Google-only ports from a pinned upstream checkout; never edits the checkout."""
import argparse, os, re, shutil, subprocess, tempfile, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
import rights
REPO='https://github.com/cheercheung/nano-banana-3-skills-for-production.git'
REV='0f2d641b0188be1c31142d5c596a187621cd23d5'
NAMES=list(rights.NAMES_BY_SOURCE.values())

def replace_block(s,start,end,new):
    if s.count(start)!=1 or s.count(end)!=1: raise ValueError(f'Upstream source changed: {start} / {end}')
    a=s.index(start); b=s.index(end,a); return s[:a]+new+'\n\n'+s[b:]

def replace_once(s,a,b):
    if s.count(a)!=1: raise ValueError(f'Upstream source changed: {a}')
    return s.replace(a,b)

PARALLAX='''export async function generateImage(prompt, outPath, refPaths = [], opts = {}) {
  const { model=DEFAULT_MODEL, aspectRatio='16:9', imageSize='4K', thinkingLevel='medium', background='auto' }=opts;
  const ledger=path.join(path.dirname(path.resolve(outPath)), 'google-nb3-tasks.jsonl');
  await googleGenerate(prompt,outPath,refPaths,{model,aspectRatio,imageSize,thinkingLevel,background,ledger});
  if(imageSize==='4K' && aspectRatio==='16:9') {
    const [w,h]=CANVAS_4K; const bytes=await fsp.readFile(outPath); const m=await sharp(bytes).metadata();
    if(m.width!==w || m.height!==h) { const tmp=outPath+'.'+process.pid+'.tmp'; await fsp.writeFile(tmp,await sharp(bytes).resize(w,h,{fit:'fill'}).png().toBuffer(),{flag:'wx'}); await fsp.rename(tmp,outPath); }
  }
  return outPath;
}'''
LIVE2D='''export async function generateImage(prompt,outPath,refPaths=[],opts={}) {
  const {model=DEFAULT_MODEL,ratio=MASTER_RATIO,quality=MASTER_QUALITY,background='auto',thinking='medium',ledger=path.join(path.dirname(path.resolve(outPath)),'google-nb3-tasks.jsonl')}=opts;
  const started=Date.now();
  await googleGenerate(prompt,outPath,refPaths,{model,ratio,quality,background,thinking,ledger});
  const meta=await sharp(outPath).metadata();
  return {outPath,seconds:Math.round((Date.now()-started)/1000),usd:null,width:meta.width,height:meta.height,channels:meta.channels};
}'''
LEDGER='''function ledgerSpend(ledgerPaths) {
  let n=0;
  for (const p of ledgerPaths) if(fs.existsSync(p)) for(const line of fs.readFileSync(p,'utf8').split('\\n')) if(line.trim()) {if(JSON.parse(line).status==='attempt')n++;}
  const per=Number(process.env.NB3_EST_USD_PER_CALL||'NaN');
  return {n,usd:Number.isFinite(per)&&per>0?n*per:NaN};
}'''
BATCH_HEADER='''from google_nb3 import generate, load_env_file, project_id, child, QuotaError
MAX_CONCURRENT = 1  # avoid surprise parallel billed requests
BACKGROUNDS = {"auto", "opaque", "transparent"}
THINKING = {"minimal", "medium", "high"}
'''
ECOM='''from pathlib import Path
from google_nb3 import generate, load_env_file, project_id, child

def load_env(path):
    if path and os.path.exists(path): load_env_file(path)
    return project_id()

def run(key, root, job):
    out=child(root,job['out'])
    if out.exists(): return job['id'], 'skip (exists)'
    try:
        generate(job['prompt'],out,[child(root,r) for r in job.get('refs',[])],ratio=job.get('size','3:4'),size=job.get('quality','2K'),background=job.get('background','auto'),ledger=Path(root)/'google-nb3-tasks.jsonl',label=job['id'])
        return job['id'],'ok'
    except Exception as e: return job['id'],'FAILED '+type(e).__name__

def cost(root='.'):
    p=Path(root)/'google-nb3-tasks.jsonl'
    records=[json.loads(x) for x in p.read_text().splitlines() if x.strip()] if p.exists() else []
    print(f'{sum(r['status']=="attempt" for r in records)} attempted calls; actual USD: Google Cloud Billing (not supplied by API)')
'''

def patch_js(s,live):
    s=replace_block(s,'function evolinkKey() {','function ledgerSpend(ledgerPaths) {' if live else 'export async function exportBasePlate(',LIVE2D if live else PARALLAX)
    if live:
        s=replace_block(s,'function ledgerSpend(ledgerPaths) {','async function readRGBA(',LEDGER)
        s=replace_once(s,"const conc = Math.max(1, Number(v.concurrency || 4));","const conc = 1; // sequential: no in-flight budget overshoot")
        s=replace_once(s,"const budget = v.budget ? Number(v.budget) : Infinity;","const budget = v.budget ? Number(v.budget) : Infinity;\n  const estimate=Number(process.env.NB3_EST_USD_PER_CALL||'NaN');\n  if(v.budget && (!(estimate>0)||!Number.isFinite(estimate)||!(budget>0))) throw Error('Set NB3_EST_USD_PER_CALL to a conservative per-call estimate before --budget');")
        s=replace_once(s,'spent + 0.06 > budget','spent + estimate > budget')
        s=replace_once(s,'results.push({ id: l.id, ok: false, error: e.message });','results.push({ id: l.id, ok: false, error: e.message }); stop = true;')
        s=replace_once(s,'if (results.some((r) => !r.ok)) process.exitCode = 2;','if (queue.length || results.some((r) => !r.ok)) process.exitCode = 2;')
        s=s.replace('ledger total $','estimated ledger total $').replace('budget reached ($','estimated budget reached ($')
    s=re.sub(r'^const (EVOLINK_API_BASE|EVOLINK_FILES_BASE|THINKING_TO_EVOLINK) = .*?;\s*$', '',s,flags=re.M)
    s=s.replace('process.env.EVOLINK_IMAGE_MODEL || DEFAULT_MODEL','DEFAULT_MODEL')
    s=s.replace('EvoLink key: EVOLINK_API_KEY or EVOLINK_AI_API (node --env-file=.env ...).','Google Cloud: GOOGLE_CLOUD_PROJECT + gcloud ADC.')
    s=s.replace('needs EVOLINK_API_KEY','requires GOOGLE_CLOUD_PROJECT + ADC')
    s=s.replace('evolink-tasks.jsonl','google-nb3-tasks.jsonl').replace('via EvoLink API','via Google Cloud API').replace('EvoLink API','Google Cloud API')
    return "import {googleGenerate} from './google_nb3.mjs';\n"+s if not s.startswith('#!') else s.split('\n',1)[0]+"\nimport {googleGenerate} from './google_nb3.mjs';\n"+s.split('\n',1)[1]

def patch_batch(s):
    s=replace_block(s,'API_BASE = ','def run_batch(',BATCH_HEADER)
    s=replace_once(s,'    api_key()  # fail before any network call when the key is missing','    project_id()  # fail before any request when the project is missing')
    return s.replace('evolink-tasks.jsonl','google-nb3-tasks.jsonl').replace('EVOLINK_API_KEY / EVOLINK_AI_API','GOOGLE_CLOUD_PROJECT').replace('EVOLINK_API_KEY (or EVOLINK_AI_API)','GOOGLE_CLOUD_PROJECT').replace('EvoLink API','Google Cloud API').replace('standard library + curl','standard library + gcloud')

def patch_ecom(s):
    s=replace_block(s,'API = ','def main():',ECOM)
    s=replace_once(s,"        with ThreadPoolExecutor(6) as ex:\n            for jid, msg in ex.map(lambda j: run(key, root, j), batch):\n                print(jid, msg, flush=True)","        for job in batch:\n            jid,msg=run(key,root,job)\n            print(jid,msg,flush=True)\n            if msg.startswith('FAILED'): raise SystemExit(1)")
    return s.replace('evolink-tasks.jsonl','google-nb3-tasks.jsonl').replace('EvoLink API','Google Cloud API')

import hashlib,json
MARK='Modified for Direct v0.3 (Google Cloud port, provider cleanup or local rendering).'
def checked(p):
    if '..' in p.parts or any(x.is_symlink() for x in (p,*p.parents)): raise ValueError('Unsafe path')
    return p

def digest(data): return hashlib.sha256(data).hexdigest()
def manifest():
    entries=json.loads((ROOT/'inputs.json').read_text())
    for name in entries:
        if Path(name).is_absolute() or '..' in Path(name).parts or not (name in ('LICENSE','NOTICE') or name.startswith('skills/')):
            raise ValueError('Invalid upstream path')
    return entries

def convert(rel,s):
    fn=Path(rel).name
    old=s
    if fn.endswith('_pipeline.mjs'):
        live=fn.startswith('live')
        s=patch_js(s,live)
        if live:
            s=replace_block(s,'function cmdCost(v) {','const HELP =',"""function cmdCost(v) {
  const {n,usd}=ledgerSpend(v.ledger?v.ledger.split(','):[]);
  console.log(n,'attempts, estimated USD',Number.isFinite(usd)?usd:'unknown','actual: Cloud Billing');
}""")
            s=s.replace('concurrency 4','concurrency 1').replace('budget 1.5','budget USD')
            s=s.replace('budget $'+'$'+'{budget}', 'estimated budget $'+'$'+'{budget}')
            s=s.replace('!(budget>0)','!(budget>0)||!Number.isFinite(budget)')
        else:
            s=replace_block(s,'// Modified 2026-12','/**','// Prior modifications by EvoLink, see NOTICE.')
            s=s.replace('// Gemini thinking levels -> EvoLink model_params.thinking_level','')
    if fn=='nb3_generate.py':
        s=patch_batch(s)
        s='"""Sequential Google Cloud layer jobs."""\n'+s[s.index('from __future__'):]
        s=s.replace('root / j["out"]','child(root,j["out"])').replace('root / r for','child(root,r) for')
        s=s.replace('Batches of at most 3','Sequential jobs').replace('failed.append(jid)\n                    print(f"[{jid}] FAILED: {e}", file=sys.stderr)','return 1')
        s=s.replace('Re-run the same command to retry only those','Check billing before retry')
    if fn=='nb3.py':
        s=patch_ecom(s)
        s='"""Sequential Google Cloud jobs."""\n'+s[s.index('import argparse'):]
    if fn=='relight_build.py':
        s=replace_once(s,', about ${len(jobs) * 0.058:.2f}',', actual charges unknown')
    if fn=='build_set.py':
        s=replace_block(s,'FONTS = (','CSS = f','FONTS = ""')
        s=s.replace("return 'file://' + os.path.join(ROOT, IMG[key])","return os.path.relpath(os.path.join(ROOT, IMG[key]), OUT)")
    if fn=='build_poster.py':
        s=s.replace('https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js','gsap.min.js')
        s=re.sub(r'    return "https://fonts.googleapis.com/.*','    return "data:text/css,"',s)
    s=s.replace('endpoint, which EvoLink does not expose','endpoint').replace('evolink-live2d','direct-live2d')
    s=s.replace('evolink-tasks.jsonl','google-nb3-tasks.jsonl').replace('($0.54)','')
    s=s.replace('Modified 2026-12 by EvoLink','Modified 2026-12 by EvoLink')
    s=s.replace('Prior modifications by EvoLink','Prior modifications by @ORIGIN@')
    s=s.replace('EvoLink','Google Cloud').replace('@ORIGIN@','EvoLink')
    s=s.replace('parallel, budget-capped','sequential, estimated budget').replace('npx -y hyperframes@0.10.33','hyperframes')
    s=s.replace('npm install && npx playwright','npm ci --ignore-scripts && ./node_modules/.bin/playwright')
    s=s.replace('uv run $S/', 'python3 $S/').replace('Then delete `poster_draft.mp4`.','Keep the draft until approved.')
    if fn in ('nb3.py','nb3_generate.py'):
        s=s.replace(', urllib.request','').replace('import urllib.request\n','').replace('import urllib.error\n','')
        s=s.replace("default='.env'","default=None")
    s=re.sub(r'Example: \[\.\./examples/.*','Use a locally authored kit.',s)
    s=re.sub(r' The full,\nreal prompts of the candle example.*','',s)
    s=s.replace('All taken from the test runs; see [evals.md](evals.md).','Historical examples only. Recheck locally.')
    s=s.replace('node --env-file=.env $P','node "$P"')
    s=s.replace('const force = Boolean(v.force);',"if(v.force) throw Error('Use a new work folder'); const force = false;").replace(' [--force]','')
    if fn=='build_set.py':
        s=s.replace("os.makedirs(OUT, exist_ok=True)","os.makedirs(OUT, exist_ok=False)")
        s=s.replace("    html = (f'<!doctype", """    import re
    if not re.fullmatch(r'[A-Za-z0-9_-]+',name): raise ValueError('unsafe page ID')
    html = (f'<!doctype""")
        s=s.replace("    return os.path.relpath", """    from google_nb3 import child
    child(ROOT,IMG[key])
    return os.path.relpath""")
    if fn=='render_parallax.py':
        s=s.replace('    out_mp4 = out_dir / out_name',"""    if Path(out_name).name != out_name or not out_name.endswith('.mp4'): raise ValueError('invalid output')
    out_mp4 = out_dir / out_name
    if out_mp4.exists(): raise FileExistsError('new output required')""")
        s=s.replace('"ffmpeg", "-y"', '"ffmpeg", "-n", "-loglevel", "error"')
    if fn=='relight_build.py':
        s=s.replace('    ids = [l["id"] for l in scene["lights"]]',"""    ids = [l["id"] for l in scene["lights"]]
    if any(not i.replace('_','').replace('-','').isalnum() for i in ids): raise ValueError('invalid light ID')""")
    s=rights.adapt(rel,s,replace_once,replace_block)
    if s!=old:
        if fn.endswith('.json'):
            j=json.loads(s);j['directModification']=MARK;s=json.dumps(j,indent=2)+'\n'
        else:
            tag={'py':'# '+MARK,'js':'// '+MARK,'mjs':'// '+MARK}.get(fn.split('.')[-1],'<!-- '+MARK+' -->')
            i=s.index('\n')+1 if s.startswith('#!') else 0
            s=s[:i]+tag+'\n'+s[i:]
    return s

def scan(path):
    for p in path.rglob('*'):
        checked(p)
        if p.is_dir(): continue
        s=p.read_text()
        if p.name=='licenses.fragment':
            if s!=rights.fragment(p.parent.parent): raise ValueError('Incorrect embedded licenses')
            continue
        if 'licenses' not in p.relative_to(path).parts and p.name not in ('NOTICE','THIRD_PARTY_NOTICES.md'):
            if re.search(r'evolink|\bmcp\b|/v1/images/generations|\$0\.\d+|GEMINI_API_KEY',s.replace('Prior modifications by EvoLink','').replace('Google, EvoLink, Live2D Inc.',''),re.I):
                raise ValueError('provider residue '+str(p))
        if p.suffix=='.py': compile(s,str(p),'exec')
        if p.suffix in ('.mjs','.js'): subprocess.run(['node','--check',str(p)],check=True)
        if p.name=='package-lock.json':
            for k,v in json.loads(s)['packages'].items():
                if k and (not v.get('resolved','').startswith('https://registry.npmjs.org/') or not v.get('integrity','').startswith('sha512-')):
                    raise ValueError('unlocked package')

def build(source,dest):
    checked(dest)
    if dest.exists(): raise FileExistsError(dest)
    for name in ('LICENSE','NOTICE'):
        data=checked(ROOT/'licenses'/('cheercheung.'+name)).read_bytes()
        if digest(data)!=manifest()[name]:
            raise ValueError('Upstream notice mismatch')
    dest.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
        work=Path(tmp)/'skills'
        for rel,expected in manifest().items():
            p=checked(source/rel)
            data=p.read_bytes()
            if digest(data)!=expected: raise ValueError('Upstream mismatch '+rel)
            if not rel.startswith('skills/') or Path(rel).name in ('LICENSE','NOTICE','SKILL.md'): continue
            target=work/rights.public_path(rel)
            target.parent.mkdir(parents=True,exist_ok=True)
            target.write_text(convert(rel,data.decode()))
        for name in NAMES:
            unit=work/name
            for f in ('SKILL.md',):
                shutil.copyfile(checked(ROOT/'skills'/name/f),unit/f)
            for f in ['google_nb3.py','google_nb3.mjs']:
                shutil.copyfile(checked(ROOT/'adapter'/f),unit/'scripts'/f)
            for f in ('LICENSE','NOTICE','THIRD_PARTY_NOTICES.md','GOOGLE_SETUP.md','SECURITY.md','DISCLAIMER.md','requirements.txt'):
                shutil.copyfile(checked(ROOT/f),unit/f)
            for f in (ROOT/'licenses').rglob('*'):
                checked(f)
                if f.is_file():
                    destfile=unit/f.relative_to(ROOT)
                    destfile.parent.mkdir(parents=True,exist_ok=True)
                    shutil.copyfile(f,destfile)
            if name.endswith("parallax"): shutil.copyfile(checked(ROOT/"adapter/site.py"),unit/"scripts/site.py")
            if name.endswith('product-images'):
                data=json.loads((work/'direct-relighting/scripts/package-lock.json').read_text())
                data['name']=data['packages']['']['name']=name+'-scripts'
                data['packages']['']['engines']={'node':'>=20.0.0'}
                data['directModification']=MARK
                (unit/'scripts/package-lock.json').write_text(json.dumps(data,indent=2)+'\n')
            for bridge in ['html_notice.py','html_notice.mjs']:
                shutil.copyfile(checked(ROOT/'adapter'/bridge),unit/'scripts'/bridge)
            (unit/'scripts/licenses.fragment').write_text(rights.fragment(unit),encoding='utf-8')
        scan(work)
        work.rename(dest)

def fetch(path):
    # No checkout, filters, hooks, archives or submodules. Read only pinned blobs.
    repo=path/'objects.git'
    def git(*args):
        return subprocess.check_output(['git','-c','core.hooksPath=/dev/null','-C',str(repo),*args])
    repo.mkdir()
    git('init','--bare','--quiet')
    git('remote','add','origin',REPO)
    git('fetch','--depth=1','--filter=blob:none','--no-tags','origin',REV)
    for rel in manifest():
        p=checked(path/rel)
        p.parent.mkdir(parents=True,exist_ok=True)
        p.write_bytes(git('show',REV+':'+rel))

def install(out,homes):
    for h in homes:
        for name in NAMES:
            if checked(h/name).exists(): raise FileExistsError('Existing skill')
    scan(out)
    for h in homes:
        h.mkdir(parents=True,exist_ok=True)
        for n in NAMES: shutil.copytree(out/n,h/n)

if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('--source',type=Path)
    a.add_argument('--out',type=Path,default=ROOT/'built-skills')
    a.add_argument('--install',choices=['codex','claude','both'])
    args=a.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        if not args.source: fetch(Path(tmp).resolve())
        build(args.source or Path(tmp).resolve(),args.out)
    if args.install:
        install(args.out,[Path.home()/d/'skills' for app,d in [('codex','.agents'),('claude','.claude')] if args.install in (app,'both')])
