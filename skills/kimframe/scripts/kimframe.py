"""KimFrame. Python 3.9+, standard library. All generation requests are opt-in."""
import argparse, json, math, os, shutil, subprocess as sp, tempfile
from pathlib import Path
from preflight import probe, compile_renderer
import art, media, intake

ROOT=Path(__file__).resolve().parent
def save(path,obj):
    path.write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding='utf8')

def check(ok,reason):
    if not ok:
        raise ValueError(reason)

def point(a):
    check(isinstance(a,list) and len(a)==3 and all(type(v) in (float,int) and abs(v)<10000 for v in a),'invalid vector')
    return a

def interp(pair,t):
    a,b=pair
    return [x+(y-x)*t for x,y in zip(point(a),point(b))]

def pose(s,t):
    u=t*t*(3-2*t) if s.get("ease",True) else t
    eye=interp(s["eye"],u)
    eye[0]+=s.get("turn",0)*math.sin(math.pi*u)
    light=interp(s["light"],u)
    light[1]+=4*s.get("arc",0)*u*(1-u)
    return u,eye,interp(s["aim"],u),light

def validate(p):
    a=p['answers']
    check(isinstance(a,list) and len(a)==10 and all(isinstance(v,str) and v.strip() for v in a),'complete the 10 answers or mark delegated items')
    check(all(name in p for name in ("size","world","shots","look","fps","total_frames")),
          "Incomplete film.json. Add the scene fields described in references/format.md.")
    w,h=p['size']
    check(all(type(x)==int and 64<=x<=1920 and x%2==0 for x in (w,h)),'even dimensions required')
    check(p['fps'] in (24,25,30) and type(p['fps'])==int,'fps')
    check(0<len(p['world'])<=512 and p['shots'],'empty film or world too large')
    for obj in p['world'].values():
        check(obj['shape'] in ('sphere','box') and min(point(obj['half']))>0,'shape')
        point(obj['at'])
        check(min(point(obj['color']))>=0 and 0<=obj.get('glow',0)<=100,'material')
    for s in p['shots']:
        check(type(s['frames'])==int and 2<=s['frames']<=3600 and 5<=s['vfov']<=130,'frames or lens')
        check(set(s['motion'])<=set(p['world']),'unknown actor')
        check(0<=s['power']<=500 and min(point(s['tint']))>=0,'light')
        for key in ("turn","arc"):
            check(type(s.get(key,0)) in (float,int) and abs(s.get(key,0))<10000,"invalid camera offset")
        art.fields(s,"action camera purpose sound cut")
        for i in range(s['frames']):
            u=i/(s['frames']-1)
            _,e,t,_=pose(s,u)
            check(math.hypot(e[0]-t[0],e[2]-t[2])>.0001,'degenerate camera')
        for pair in [s['light'],*s['motion'].values()]:
            interp(pair,0)
    check(sum(s['frames'] for s in p['shots'])==p['total_frames'],'duration mismatch')

def stream(p,s):
    yield p['size']
    for i in range(s['frames']):
        t=i/(s['frames']-1)
        u,eye,aim,light=pose(s,t)
        yield [*eye,*aim,s['vfov'],*light,*s['tint'],s['power'],len(p['world'])]
        for name,b in p['world'].items():
            pos=interp(s['motion'][name],u) if name in s['motion'] else b['at']
            if b.get('follow_light') is True: pos=light
            yield [int(b['shape']=='box'),*pos,*b['half'],*b['color'],b.get('glow',0)]

def render(p,s,exe,folder):
    w,h=p['size']

    ff=['ffmpeg','-nostdin','-loglevel','error']
    with sp.Popen([str(exe)],stdin=sp.PIPE,stdout=sp.PIPE,env={**os.environ,'OMP_NUM_THREADS':'4'}) as r:
        # B-frames let MP4 round a clip's duration down to whole milliseconds, which shifts the next shot in the concat.
        enc=sp.Popen(ff+['-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r',str(p['fps']),'-i','-','-c:v','libx264','-crf','16','-bf','0','-pix_fmt','yuv420p','reference.mp4'],stdin=r.stdout,cwd=folder)
        r.stdout.close()
        try:
            with r.stdin:
                for line in stream(p,s):
                    r.stdin.write((' '.join(map(str,line))+'\n').encode())
        finally:
            status=enc.wait()
        check(r.wait()==0 and status==0,'renderer or encoder failed')
    media.verify(folder/'reference.mp4',p['size'],s['frames'],p['fps'],False)
    for name,n in [('first',0),('mid',s['frames']//2),('last',s['frames']-1)]:
        sp.run(ff+['-i','reference.mp4','-vf',f'select=eq(n\\,{n})','-frames:v','1',name+'.png'],cwd=folder,check=True)
        check((folder/(name+'.png')).exists(),'missing frame')

def build(p,out,plan=False,art_from=None,*,brief=None,demo=False):
    intake.check(p,brief,demo)
    validate(p)
    compiled=art.compile_art(p)
    out=out.resolve()
    check(not out.exists(),"Output already exists. Use a new directory.")
    out.parent.mkdir(parents=True,exist_ok=True)
    # Failed renders must leave the intended output path available for a safe retry.
    with tempfile.TemporaryDirectory(dir=out.parent) as staging:
        work=Path(staging)/"export"
        work.mkdir()
        build_files(p,work,plan,art_from,brief,demo,compiled)
        check(not out.exists(),"Output appeared during build. Use a new directory.")
        work.rename(out)

def build_files(p,out,plan,art_from,brief,demo,compiled):
    save(out/'film.json',p)
    if demo:
        save(out/'demo.json',{'purpose':'installation check only'})
    else:
        save(out/'brief.json',brief)
    story_files=art.write_story(out,p)
    if story_files:
        # A geometry-only view avoids exposing the user's interview in the screening links.
        geometry={key:p[key] for key in ("size","fps","world","total_frames")}
        keys=("frames","motion","eye","aim","vfov","light","power","tint","turn","arc","ease")
        geometry["shots"]=[{key:s[key] for key in keys if key in s} for s in p["shots"]]
        save(out/"scene.json", geometry)
        story_files.append("scene.json")
    if compiled:
        art.write_art(out,p,compiled)
        if art_from:
            check(p==media.read(art_from/"film.json"),"Art source belongs to another revision")
            for sheet in (out/"art").glob("*.txt"):
                prior=art_from/"art"/sheet.name
                png=prior.with_suffix(".png")
                check(prior.read_bytes()==sheet.read_bytes(),"Art brief changed")
                if png.is_file():
                    shutil.copyfile(png,sheet.with_suffix(".png"))
    timeline=[]
    with tempfile.TemporaryDirectory() as temp:
        exe=Path(temp)/('render.exe' if os.name=='nt' else 'render')
        if not plan:
            check(shutil.which("ffmpeg") and shutil.which("ffprobe"),"Missing FFmpeg or FFprobe. Run doctor.")
            check(compile_renderer(exe)[0],"C++ renderer unavailable. Check CXX or PATH and run doctor.")
        start=0
        cue_sheet=[]
        camera=[]
        if not plan:
            shutil.copyfile(ROOT/'scene.cpp',out/'scene.cpp')
            shutil.copyfile(Path(__file__).resolve(),out/'camera.py')
            for helper in ('art.py','preflight.py','media.py','intake.py'):
                shutil.copyfile(ROOT/helper,out/helper)
        for i,s in enumerate(p['shots'],1):
            folder=out/f'shot-{i:02}'
            folder.mkdir()
            prompt=(f"{p['look']} {s['action']} {s['camera']}. Match the reference framing, movement and timing. "
                    f"Vertical field of view {s['vfov']} degrees. One continuous take. {s['sound']}")
            if compiled:
                design=compiled[1][i-1]
                save(folder/'references.json',design['refs'])
                prompt=design['direction']+' '+prompt.removeprefix(p['look']+' ')
            (folder/'prompt.txt').write_text(prompt,encoding='utf8')
            timeline.append(dict(shot=folder.name,start=start,end=start+s['frames'],purpose=s['purpose'],cut=s['cut']))
            cue_sheet.append(f"{folder.name} [{start},{start+s['frames']}) | {s['purpose']}\n{s['action']}\n{s['camera']} | {s['sound']} | {s['cut']}\n")
            for n in range(s["frames"]):
                _,eye,aim,light=pose(s,n/(s['frames']-1))
                camera.append(dict(frame=start+n,shot=folder.name,eye=eye,aim=aim,light=light,vfov=s["vfov"]))
            start+=s['frames']
            if not plan:
                render(p,s,exe,folder)
        save(out/'timeline.json',timeline)
        save(out/'camera.json',camera)
        (out/'script.txt').write_text('\n'.join(cue_sheet),encoding='utf8')
        if not plan:
            (out/'edit.txt').write_text(''.join("file '"+x['shot']+"/reference.mp4'\n" for x in timeline))
            sp.run(['ffmpeg','-v','error','-f','concat','-i','edit.txt','-c','copy','-movflags','+faststart','preview.mp4'],cwd=out,check=True)
            media.verify(out/'preview.mp4',p['size'],p['total_frames'],p['fps'],False)
            files=['film.json','timeline.json','camera.json','script.txt','preview.mp4','scene.cpp','camera.py','art.py','preflight.py','media.py','intake.py']
            files.extend(story_files)
            files.append('demo.json' if demo else 'brief.json')
            for row in timeline:
                files.extend(row['shot']+'/'+k for k in ('reference.mp4','first.png','mid.png','last.png','prompt.txt'))
                if compiled: files.append(row['shot']+'/references.json')
            if compiled:
                files.extend('art/'+q.name for q in sorted((out/'art').glob('*.txt')))
            save(out/'render.json',{k:media.sha(out/k) for k in files})

if __name__=='__main__':
    cli=argparse.ArgumentParser()
    subs=cli.add_subparsers(dest='action',required=True)
    subs.add_parser('doctor').add_argument('--host',choices=['cloud','local','unknown'],default='unknown')
    new=subs.add_parser('start',help='Ask ten questions and pause before design')
    new.add_argument('project',type=Path)
    new.add_argument('--idea',required=True)
    new.add_argument('--language',default='auto')
    subs.add_parser('answer',help='Validate a later user reply').add_argument('project',type=Path)
    for mode in ['plan','previs']:
        sub=subs.add_parser(mode)
        sub.add_argument('film',type=Path)
        sub.add_argument('--demo',action='store_true',help='Unchanged bundled examples only')
        sub.add_argument('out',type=Path)
        if mode=='previs': sub.add_argument('--art-from',type=Path)
    args=cli.parse_args()
    try:
        if args.action=='doctor':
            print(json.dumps(probe(args.host)))
        elif args.action=='start':
            prompts=intake.start(args.project,args.idea,args.language)
            print("WAITING_FOR_USER - localize and ask these questions together, then stop.")
            for n,prompt in enumerate(prompts,1):
                print(f"{n}. {prompt}")
        elif args.action=='answer':
            intake.complete(args.project)
            print("Interview recorded. Complete film.json before planning. No spending authorized.")
        else:
            brief=None if args.demo else intake.load_brief(args.film.parent)
            build(media.read(args.film),args.out,args.action=='plan',getattr(args,'art_from',None),
                  brief=brief,demo=args.demo)
            if not args.demo:
                if args.action == "plan":
                    print("Check screenplay, shot list and artwork. Complete visual sheets before screening.")
                else:
                    print("3D blocking only. Inspect it, then use studio.py review before offering MCP video.")
            if args.demo:
                print("DEMO ONLY. Treat the next film idea as a new project. Ask ten questions and wait.")
    except (OSError, ValueError, KeyError, TypeError, IndexError, sp.SubprocessError) as error:
        cli.error(str(error))
