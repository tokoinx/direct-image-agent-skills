"""Print a reviewed inventory and checksums without updating release baselines."""
from pathlib import Path
import sys, ast, json
import build, rights, release

def audit(source, units):
    build.scan(units)
    mapping={}
    for rel,sha in build.manifest().items():
        data=build.checked(source/rel).read_bytes()
        if build.digest(data)!=sha: raise ValueError(rel)
        if rel.startswith('skills/') and Path(rel).name not in ('LICENSE','NOTICE','SKILL.md'):
            target=rights.public_path(rel)
            mapping[target.as_posix()]=(rel,data)
            text=(units/target).read_text()
            if data!=text.encode() and build.MARK not in text: raise ValueError('Unmarked '+rel)
    for name in ('LICENSE','NOTICE'):
        for folder in ('parallax','25d-poster'):
            mapping_key='skills/nano-banana-'+folder+'/'+name
            if (source/mapping_key).read_bytes()!=(build.ROOT/'licenses'/folder/name).read_bytes():
                raise ValueError('Notice changed '+mapping_key)
    def prompts(script):
        return {node.targets[0].id:ast.literal_eval(node.value) for node in ast.parse(script).body
            if isinstance(node,ast.Assign) and isinstance(node.targets[0],ast.Name)
            and node.targets[0].id in {'OFF_PROMPT','MAP_PROMPTS'}}
    old=prompts((source/'skills/nano-banana-relighting/scripts/relight_build.py').read_text())
    new=prompts((units/'direct-relighting/scripts/relight_build.py').read_text())
    expected=json.loads((build.ROOT/'adapter/lighting.json').read_text())
    if new!={'OFF_PROMPT':expected.pop('off'),'MAP_PROMPTS':expected}: raise ValueError('Lighting changes lost')
    blocked=[old['OFF_PROMPT'],*old['MAP_PROMPTS'].values()]
    rows=['unit_path\torigin\tterms (see THIRD_PARTY_NOTICES.md)\tchanges\tSHA256']
    sums=[]
    for path,data in release.inventory(units):
        release.check(path,data)
        if any(x.encode() in data for x in blocked): raise ValueError('Old prompt '+path)
        unit,rel=path.split('/',1)
        terms='Apache-2.0 / Direct (where licensable)'
        change='Direct'
        origin=rel
        if path in mapping:
            origin,raw=mapping[path]
            terms='MIT' if unit=='direct-motion-poster' else 'Apache-2.0'
            change='modified' if data!=raw else 'unchanged'
        elif rel=='scripts/package-lock.json':
            origin='skills/nano-banana-relighting/scripts/package-lock.json'
            terms='Apache-2.0'
            change='modified'
        elif rel.startswith('licenses/'):
            terms='original notices and license texts'
            change='unchanged'
        elif rel=='scripts/licenses.fragment':
            terms='applicable notices and license texts'
            change='compiled and escaped'
        elif rel.startswith('scripts/'): origin='adapter/'+Path(rel).name
        elif rel=='SKILL.md': origin='skills/'+path
        h=build.digest(data)
        rows.append('\t'.join([path,origin,terms,change,h]))
        sums.append(h+'  '+path)
    return '\n'.join(rows)+'\n','\n'.join(sums)+'\n'

if __name__=='__main__':
    a,b=audit(Path(sys.argv[1]),Path(sys.argv[2]))
    for name,value in [('inventory.tsv',a),('built.sha256',b)]:
        if (build.ROOT/'docs'/name).read_text()!=value: raise SystemExit('Review required for '+name)
    print('PASS inventory, licenses, modification notices, lighting and checksums')
