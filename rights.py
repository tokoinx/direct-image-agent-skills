"""Release rules for the five Direct overlays."""
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
NAMES_BY_SOURCE = {
    'nano-banana-parallax': 'direct-parallax',
    'nano-banana-live2d': 'direct-web-avatar',
    'nano-banana-25d-poster': 'direct-motion-poster',
    'nano-banana-ecom-layers': 'direct-product-images',
    'nano-banana-relighting': 'direct-relighting',
}

def public_path(rel):
    _, name, *parts = Path(rel).parts
    return Path(NAMES_BY_SOURCE[name], *parts).with_name(
        parts[-1].replace('live2d_pipeline.mjs','avatar_pipeline.mjs'))

def fragment(unit):
    files = ['LICENSE','NOTICE','licenses/cheercheung.NOTICE']
    if unit.name == 'direct-motion-poster':
        files += ['licenses/25d-poster/LICENSE','licenses/25d-poster/NOTICE',
                  'licenses/banana3-25d-parallax.LICENSE','licenses/banana3-3d-poster.LICENSE']
    if unit.name == 'direct-parallax':
        files += ['licenses/parallax/NOTICE']
    sections = ['Direct Image Agent Skills v0.3 / '+unit.name,
                'HTML output includes local rendering code. Licenses below concern code. '
                'Input media, text and separately installed components retain their own terms.']
    for name in files:
        sections.append(name+'\n'+(unit/name).read_text(encoding='utf-8'))
    return ('<aside id="direct-licenses" aria-label="Software licenses">'
            '<style>#direct-licenses{display:none!important}#direct-licenses:target{display:block!important;'
            'position:fixed!important;inset:0!important;background:white!important;color:black!important;'
            'overflow:auto!important;z-index:2147483647!important;padding:24px!important;text-align:left!important}'
            '#direct-licenses pre{white-space:pre-wrap!important;overflow-wrap:anywhere;font:14px/1.5 monospace!important;'
            'color:black!important}#direct-licenses a{color:navy!important}</style>'
            '<a href="#">Close licenses</a><pre>'+html.escape('\n\n'.join(sections),quote=False)+'</pre></aside>')

def adapt(rel, text, once, block):
    fn = Path(rel).name
    for source, public in NAMES_BY_SOURCE.items():
        text = text.replace(source,public)
    text = text.replace('live2d_pipeline.mjs','avatar_pipeline.mjs')
    text = text.replace('direct-live2d/v1','direct-web-avatar/v1')
    text = text.replace('Live2D-style','WebGL').replace('Live2D-Style','Web Avatar')
    text = text.replace('Live2D 风格绑定查看器','网页角色查看器').replace('Live2D 風リグビューア','Web アバター')
    text = text.replace('类 Live2D 网页绑定','网页角色绑定').replace('Live2D 風 Web リグ','Web アバター')
    text = text.replace('Live2D rigging reference','layered web avatar reference').replace('WebGL WebGL','WebGL')
    if fn in ('build_poster.py','render_parallax.py'):
        text = once(text,'MIT, see ../LICENSE','MIT, see ../licenses/25d-poster/LICENSE')
    if fn == 'relight_build.py':
        p = json.loads((ROOT/'adapter/lighting.json').read_text())
        off = p.pop('off')
        if set(p) != {'normal','roughness','albedo','depth'} or off.count('{what}') != 1:
            raise ValueError('Unexpected light instructions')
        text = block(text,'OFF_PROMPT = ','def write_prompts(',
                     'OFF_PROMPT = '+repr(off)+'\nMAP_PROMPTS = '+repr(p))
    if 'nano-banana-relighting/references/' in rel:
        if fn == 'how-it-works.md':
            text = text[:text.index('## Prior art')] + """## Method credits

The upstream notes credit @KanaWorks_AI for isolating the contribution of individual
lights, @m4lkxx for material passes, @xikhar for depth-aware shadows and @neviannn
for interface ideas. Direct supplies fresh instructions for all five kinds of edit.
The gallery posts and media are not part of this package.
"""
        if fn == 'prompts.md':
            text = """# Lighting jobs

Start with a photo you may process. Save it as src/base.png and create scene.json.
Use distinct light IDs. Each off_hint identifies a single fixture by position and type.
Write the scene description yourself. Do not copy sample prompts from the gallery.

```json
{"lights":[{"id":"desk","off_hint":"the lamp by the blue book"},
           {"id":"door","off_hint":"the ceiling fixture above the exit"}]}
```

Run relight_build.py prompts locally. Inspect prompts.json before authorizing any
requests. Each job reads the same original. For N lights the plan has N+4 edits.
Use original map_hints only. The four extra images encode pigment, orientation,
distance and finish. Check silhouette registration and normal directions before
export. Ghost edges indicate a shifted comparison frame. Never resubmit automatically.
See how-it-works.md for method credits and viewer.md for the controls.
"""
    py = {'relight_build.py':('p.write_text(html,','p.write_text(with_notices(html),'),
          'build_set.py':('.write(html)','.write(with_notices(html))'),
          'build_poster.py':('f.write(html_out)','f.write(with_notices(html_out))')}
    if fn in py:
        a,b = py[fn]
        text = once(text,a,b)
        text = once(text,'import json','from html_notice import with_notices\nimport json')
    if fn in ('live2d_pipeline.mjs','render.mjs'):
        anchor = 'await fsp.writeFile(out, html);' if fn.startswith('live') else "fs.writeFileSync(path.join(OUT, 'html/overview.html'), html);"
        text = once(text,anchor,anchor.replace(', html);',', withNotices(html));'))
        at = text.index('\n')+1 if text.startswith('#!') else 0
        text = text[:at]+"import {withNotices} from './html_notice.mjs';\n"+text[at:]
    return text
