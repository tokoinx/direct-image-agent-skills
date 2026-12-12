"""Offline renderer smoke tests. Use a fresh output directory."""
from pathlib import Path
import json, subprocess,sys
from PIL import Image,ImageDraw
base=Path(sys.argv[1]).resolve()
work=Path(sys.argv[2]).resolve()
work.mkdir()
def save(name,obj): (work/name).write_text(json.dumps(obj))
def run(skill,script,*args):
    cmd='node' if script.endswith('.mjs') else sys.executable
    subprocess.run([cmd,*([] if cmd=='node' else ['-B']),str(base/('direct-'+skill)/'scripts'/script),*args],cwd=work,check=True)
def box(size,color,shapes):
    im=Image.new('RGBA',size,color)
    for coords,fill in shapes: ImageDraw.Draw(im).ellipse(coords,fill)
    return im
def poster():
    (work/'layers').mkdir()
    Image.new('RGB',(180,320),'navy').save(work/'layers/L1.png')
    box((180,320),0,[((55,125,120,190),'orange')]).save(work/'layers/L2.png')
    save('scene.json',dict(width=180,height=320,fps=60,duration=1,layers=[dict(file='L1.png',z=2000),dict(file='L2.png',z=1200)]))
    save('text.json',dict(headline=dict(left='TEST',right='01')))
    run('motion-poster','render_parallax.py','--config','scene.json')
    run('motion-poster','build_poster.py','--config','text.json')
    assert (work/'video-demo/index.html').is_file()
    probe=subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=r_frame_rate,nb_frames','-of','json',work/'output/parallax_25d.mp4'])
    assert json.loads(probe)['streams'][0]==dict(r_frame_rate='60/1',nb_frames='60')
def relight():
    for d in ('src','maps','off'): (work/d).mkdir()
    lights=[dict(id='a',off_hint='left'),dict(id='b',off_hint='right')]
    save('scene.json',dict(lights=lights))
    shapes=[((90,120,168,198),'gold'),((425,120,503,198),'pink')]
    for file,items in [('src/base',shapes),('off/a',shapes[1:]),('off/b',shapes[:1])]:
        box((640,360),'#242530',items).convert('RGB').save(work/(file+'.png'))
    for name in ['albedo','depth','normal','roughness']:
        Image.new('RGB',(640,360),(126,127,255)).save(work/('maps/'+name+'.png'))
    for c in ['prompts','all']: run('relighting','relight_build.py',c,'--task-dir','.','--width','640')
    assert (work/'dist/index.html').stat().st_size>10000
def ecom():
    Image.new('RGB',(300,400),'midnightblue').save(work/'image.png')
    save('kit.json',dict(images={'x':'image.png'},pages=[dict(type='hero',title=str(i),image='x') for i in range(12)],
        ads=dict(price='123',backgrounds={'B':dict(image='x')},headlines={str(i):['Test '+str(i),'DEMO'] for i in range(10)},
        variants=[[['1x1','3x4','9x16'][i%3],'B',str(i),'P0'] for i in range(10)])))
    run('product-images','build_set.py','kit.json')
    for group,count in [('page',12),('ad',10)]: assert len(list((work/'out/html').glob(group+'-*.html')))==count
def live():
    def do(*a): run('web-avatar','avatar_pipeline.mjs',*a)
    do('plan','--out','plan.json')
    (work/'layers/locked').mkdir(parents=True)
    for item in json.loads((work/'plan.json').read_text())['layers']:
        name=item['id']
        shapes=[((570,480,710,595),'white'),((1000,480,1140,595),'white')]
        if name=='head_base': shapes=[((340,110,1400,1130),'wheat')]
        if 'mouth' in name: shapes=[((796,812,962,880),'pink')]
        if name=='body': shapes=[((290,1060,1460,2300),'green')]
        box((1752,2336),0,shapes).save(work/('layers/locked/'+name+'.png'))
    do('calibrate','--plan','plan.json')
    do('build','--dir','.','--height','640')
    assert (work/'dist/index.html').stat().st_size>10000
def scroll():
    Image.new('RGB',(3840,2160),'navy').save(work/'base.png')
    box((3840,2160),0,[((1200,510,2100,1410),'gold')]).save(work/'plane.png')
    for cmd,name in [('export-base','base'),('clean-rgba','plane')]:
        run('parallax','layer_pipeline.mjs',cmd,'--src',name+'.png','--out',name+'.webp')
    run('parallax','site.py','index.html','base.webp','plane.webp')
    assert (work/'index.html').read_text().count('data:image/webp')==2
root=work
failed=[]
for case in [poster,relight,ecom,live,scroll]:
    work=root/case.__name__
    work.mkdir()
    try: case()
    except Exception as e:
        print(case.__name__,type(e).__name__,flush=True)
        failed.append(case.__name__)
if failed: sys.exit(str(failed))
print('PASS 5 renderer smoke tests')

# Inspect all independently distributed pages, not just the containing ZIP.
from html.parser import HTMLParser
class Credits(HTMLParser):
    def __init__(self):
        super().__init__()
        self.seen=0
        self.in_notice=False
        self.text=''
    def handle_starttag(self,tag,attrs):
        if tag=='aside' and dict(attrs).get('id')=='direct-licenses':
            self.seen+=1
            self.in_notice=True
    def handle_data(self,data):
        if self.in_notice: self.text+=data
    def handle_endtag(self,tag):
        if tag=='aside': self.in_notice=False

files=list(root.rglob('*.html'))
assert len(files)==26,len(files)
for document in files:
    page=Credits()
    page.feed(document.read_text())
    assert page.seen==1 and not page.in_notice,document
    expected=['LICENSE','NOTICE','licenses/cheercheung.NOTICE']
    if document.is_relative_to(root/'poster'):
        expected+=['licenses/25d-poster/LICENSE','licenses/25d-poster/NOTICE',
                   'licenses/banana3-25d-parallax.LICENSE','licenses/banana3-3d-poster.LICENSE']
    for name in expected:
        assert (Path(__file__).resolve().parents[1]/name).read_text() in page.text,(document,name)
spec=json.loads((root/'relight/prompts.json').read_text())
prompts=json.loads((Path(__file__).resolve().parents[1]/'adapter/lighting.json').read_text())
assert len(spec['layers'])==6
for i,job in enumerate(spec['layers']):
    if i<2:
        assert job['prompt']==prompts['off'].format(what=['left','right'][i])
    else:
        assert job['prompt']==prompts[job['id']]
print('PASS 26 HTML notice checks and 6 offline lighting jobs')
