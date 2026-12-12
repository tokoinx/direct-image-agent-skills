"""Build deterministic alpha archives from reviewed file lists."""
import sys,re,zipfile,hashlib,tempfile
from pathlib import Path
import build
R=build.ROOT
secret=re.compile(rb'-----BEGIN (?:[A-Z ]+ )?PRIVATE KEY-----|AIza[\w-]{35}|gh[pousr]_[\w]{30,}|github_pat_[\w]{30,}|ya29\.[\w-]{16,}|(?:/Users/|/home/)[a-zA-Z0-9_-]+/|"type"\s*:\s*"service_account"|AKIA[A-Z0-9]{16}')
def inventory(folder):
    for f in sorted(folder.rglob('*')):
        build.checked(f)
        if f.is_file(): yield f.relative_to(folder).as_posix(),f.read_bytes()
def check(name,data):
    p=Path(name)
    if p.is_absolute() or '..' in p.parts or any(v in p.parts for v in ['node_modules','.git','__pycache__','.env']) or secret.search(data):
        raise ValueError('Unsafe file '+name)
    if p.suffix in ('.png','.jpg','.webp','.mp4','.woff','.log','.jsonl','.pem','.zip','.pyc'): raise ValueError(name)
def pack(base,entries,prefix,out):
    with zipfile.ZipFile(out,'x',zipfile.ZIP_DEFLATED) as z:
        for path,data in entries.items():
            check(path,data)
            info=zipfile.ZipInfo(prefix+'/'+path,(2026,12,13,0,0,0))
            info.external_attr=0o100644<<16
            z.writestr(info,data,compress_type=zipfile.ZIP_DEFLATED)
    with zipfile.ZipFile(out) as z:
        assert z.testzip() is None and len(z.namelist())==len(entries)
        for path,data in entries.items():
            assert z.read(prefix+'/'+path)==data
    return build.digest(out.read_bytes())+'  '+out.name+'\n'
def main():
    source={}
    for name in (R/'source-files.txt').read_text().splitlines():
        check(name,b'')
        source[name]=build.checked(R/name).read_bytes()
        check(name,source[name])
    if sys.argv[1:]==['--check']:
        print('Scanned source paths:',len(source))
        return
    if len(sys.argv)!=3: sys.exit('release.py BUILT_DIRECTORY NEW_OUTPUT_DIRECTORY')
    units=Path(sys.argv[1])
    build.scan(units)
    built=dict(inventory(units))
    expected={n:h for h,n in (line.split('  ',1) for line in (R/'docs/built.sha256').read_text().splitlines())}
    if expected!={n:build.digest(d) for n,d in built.items()}: raise ValueError('Distribution changed; re-audit')
    out=Path(sys.argv[2])
    out.mkdir()
    sums=pack(R,source,'direct-image-agent-skills',out/'direct-image-agent-skills-v0.3.0-alpha.1-source.zip')
    sums+=pack(units,built,'skills',out/'direct-image-agent-skills-built-v0.3.0-alpha.1.zip')
    (out/'SHA256SUMS.txt').write_text(sums)
    print(sums)
if __name__=='__main__': main()
