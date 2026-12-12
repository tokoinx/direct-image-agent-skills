"""Exercise all five installed generation entry points with no credentials."""
import json,sys,tempfile,subprocess,os
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import build
src=Path(sys.argv[1]).resolve()
with tempfile.TemporaryDirectory() as d:
    root=Path(d).resolve()
    homes=[root/'codex',root/'claude']
    build.install(src,homes)
    def tree(p): return {x.relative_to(p):x.read_bytes() for x in p.rglob('*') if x.is_file()}
    assert tree(src)==tree(homes[0])==tree(homes[1])
    try: build.install(src,homes)
    except FileExistsError: pass
    else: raise RuntimeError('conflict guard failed')
    for n in build.NAMES:
        s=src/n/'scripts'
        assert all((src/n/p).is_file() for p in ['NOTICE','LICENSE','licenses/LICENSE','licenses/NOTICE','SKILL.md'])
        env=dict(os.environ,GOOGLE_CLOUD_PROJECT='demo-project',NB3_ALLOW_PAID='NO',PYTHONDONTWRITEBYTECODE='1')
        args=['--prompt','offline','--out','test.png']
        if n.endswith('parallax') or n.endswith('web-avatar'):
            cmd=['node',next(s.glob('*_pipeline.mjs')),'generate',*args]
        elif n.endswith('product-images'):
            (root/'jobs.json').write_text(json.dumps([dict(id='one',prompt='offline',out='test.png')]))
            cmd=[sys.executable,s/'nb3.py','jobs.json']
        else:
            cmd=[sys.executable,s/'nb3_generate.py','one',*args]
        r=subprocess.run(cmd,cwd=root,env=env,capture_output=True,text=True,timeout=20)
        assert r.returncode and 'PermissionError' in r.stdout+r.stderr and not (root/'test.png').exists(),(n,r.stderr[:350])
print('PASS 5 disabled generation paths, 2 installation trees and conflict check')

import rights
for unit in build.NAMES:
    u=src/unit
    assert (u/'scripts/licenses.fragment').read_text()==rights.fragment(u)
    for filename in ['cheercheung.LICENSE','cheercheung.NOTICE','25d-poster/LICENSE','25d-poster/NOTICE','parallax/NOTICE']:
        assert (u/'licenses'/filename).read_bytes()==(build.ROOT/'licenses'/filename).read_bytes()
    if (u/'scripts/package.json').exists():
        pkg=json.loads((u/'scripts/package.json').read_text())
        lock=json.loads((u/'scripts/package-lock.json').read_text())
        assert pkg['name']==lock['name']==lock['packages']['']['name']==unit+'-scripts'
        assert pkg['dependencies']==lock['packages']['']['dependencies']
for script in ['build_poster.py','render_parallax.py']:
    p=src/'direct-motion-poster/scripts'/script
    assert 'MIT, see ../licenses/25d-poster/LICENSE' in p.read_text()
    assert (p.parent/'../licenses/25d-poster/LICENSE').is_file()
js=(src/'direct-product-images/scripts/html_notice.mjs').as_uri()
subprocess.run(['node','--input-type=module','-e',
    'import {withNotices} from '+json.dumps(js)+';if(!withNotices("<html><body></body></html>").includes("Apache License"))process.exit(1);'],check=True)
print('PASS unit credits, MIT paths, package lock parity and JS notice helper')
