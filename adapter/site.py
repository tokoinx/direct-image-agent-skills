"""Create a self-contained scroll preview from aligned 4K WebP planes."""
import base64,sys
from pathlib import Path
from PIL import Image
from html_notice import with_notices

def site(out,planes):
    if len(planes)<2: raise ValueError('Need background and at least one foreground')
    tags=[]
    for p in planes:
        with Image.open(p) as im:
            im.load()
            if im.size!=(3840,2160) or im.format!='WEBP': raise ValueError('4K WebP required')
        tags.append('<img alt="" src="data:image/webp;base64,'+base64.b64encode(Path(p).read_bytes()).decode()+'">')
    with Path(out).open('x') as f:
        f.write(with_notices("""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Scroll study</title><style>body{margin:0;background:#111;height:300vh}main{position:sticky;top:0;height:100vh;overflow:hidden}
img{position:absolute;top:-10%;width:100%;height:120%;object-fit:cover}</style><main>"""+''.join(tags)+"""</main>
<script>function paint(){let layers=document.images,t=matchMedia('(prefers-reduced-motion: reduce)').matches?0:scrollY/(document.body.scrollHeight-innerHeight)-.5;
Array.from(layers).forEach((el,i)=>el.style.transform='translateY('+(-16*t*(i+1)/layers.length)+'%)')}
addEventListener('scroll',paint,{passive:true});addEventListener('resize',paint);paint()</script></html>"""))
if __name__=='__main__': site(sys.argv[1],sys.argv[2:])
