"""Compile art direction, continuity and timed performances before rendering."""
from pathlib import Path
from html import escape
import json
import re

def require(condition, message):
    if not condition:
        raise ValueError(message)

def fields(obj, names):
    for key in names.split():
        require(isinstance(obj.get(key), str) and obj[key].strip(), 'Missing '+key)

def ids(mapping):
    require(isinstance(mapping, dict), 'Expected named records')
    for key in mapping:
        require(re.fullmatch(r'[a-z][a-z0-9_]{0,39}',key), 'Use lowercase ASCII IDs')

def compile_art(film):
    if 'art' not in film:
        require(not any('stage' in s for s in film['shots']), 'Missing art bible')
        return None
    art=film['art']
    fields(art,'palette texture light avoid')
    cast,sets=art['cast'],art['sets']
    ids(cast)
    ids(sets)
    style=f"{film['look']} Palette {art['palette']}. Surface {art['texture']}. Light {art['light']}. Avoid {art['avoid']}."
    sheets={'style':style+' Create a material and lighting study, color swatches, value range and one detail crop.'}
    for key,place in sets.items():
        fields(place,'layout landmarks mood')
        sheets['set-'+key]=style+f" Empty establishing view of {place['layout']}. {place['landmarks']}. {place['mood']}. Clear foreground, middle and background. No people."
    for key,c in cast.items():
        fields(c,'name identity gesture')
        ids(c['faces'])
        ids(c['looks'])
        require(len(c['faces'])>=3 and c['looks'], 'Need at least three expressions and one costume')
        base=style+' '+c['name']+'. '+c['identity']+'. '+c['gesture']+'. '
        sheets['cast-'+key]=base+'Full body front, three-quarter, profile and back, one scale and neutral background. '+next(iter(c['looks'].values()))
        for group in ['looks','faces']:
            for name in c[group]:
                fields(c[group],name)
        sheets['faces-'+key]=base+'Same face and lens in a grid. '+'. '.join(k+' — '+v for k,v in c['faces'].items())
        for name,value in c['looks'].items():
            sheets[f'look-{key}-{name}']=base+'Costume front and back, fasteners, fabrics and prop details. '+value
    previous={}
    shots=[]
    for n,s in enumerate(film['shots'],1):
        stage=s['stage']
        fields(stage,'set framing')
        loc=stage['set']
        require(loc in sets, 'Unknown location '+loc)
        place=sets[loc]
        refs=['style','set-'+loc]
        directions=[style,place['layout'],place['landmarks'],place['mood'],stage['framing']]
        ids(stage['players'])
        for key,actor in stage['players'].items():
            require(key in cast,'Unknown character '+key)
            c=cast[key]
            fields(actor,'look want obstacle position')
            look=actor['look']
            require(look in c['looks'],'Unknown wardrobe for '+key)
            require(not ({'identity','wardrobe','costume','name'} & actor.keys()),'Keep appearance in the cast bible')
            cues=actor['beats']
            require(isinstance(cues,list) and cues,'Missing beats')
            refs.extend(['cast-'+key,'look-'+key+'-'+look,'faces-'+key])
            directions.append(f"{c['name']} ({key}), {c['identity']}. Wear {c['looks'][look]}. {c['gesture']}. {actor['position']}. Wants {actor['want']} despite {actor['obstacle']}.")
            last=-1
            for cue in cues:
                fields(cue,'face eyes body')
                frame=cue['frame']
                require(type(frame) is int and last<frame<s['frames'] and (last!=-1 or frame==0),'Start at frame zero and order beats inside shot')
                last=frame
                face=cue['face']
                require(face in c['faces'],'Unknown expression '+face)
                directions.append(f"At {frame/film['fps']:.3f}s {c['name']}: {c['faces'][face]}. Eyes {cue['eyes']}. {cue['body']}.")
            if key in previous:
                prior,prior_face,prior_shot=previous[key]
                if prior!=look or (n==prior_shot+1 and prior_face!=cues[0]['face']):
                    fields(actor,'change_reason')
            previous[key]=(look,face,n)
        shots.append(dict(refs=refs,direction=' '.join(directions),
                          board=f"One storyboard panel, no lettering. {stage['framing']}. {s['action']}. {s['camera']}. "+' '.join(directions)))
    return sheets,shots

def write_art(out,film,compiled):
    sheets,shots=compiled
    root=out/'art'
    root.mkdir()
    (root/'bible.json').write_text(json.dumps(film['art'],ensure_ascii=False,indent=2),encoding='utf8')
    cards=[]
    def card(key,prompt):
        (root/(key+'.txt')).write_text(prompt,encoding='utf8')
        cards.append(f'<article><h2>{escape(key)}</h2><img src="{key}.png" alt="◇ {key}"><p dir="auto">{escape(prompt)}</p></article>')
    for key,prompt in sheets.items():
        card(key,prompt)
    for i,s in enumerate(shots,1):
        card(f'board-{i:02}',s['board'])
    html="""<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width">
    <title>KimFrame · Art direction</title><style>body{background:#171522;color:#f2edf7;margin:5%;font:16px/1.55 system-ui}
    main{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(320px,100%),1fr));gap:24px}
    article{border-top:1px solid #796791}h2{color:#d1b5ff;font-size:18px}img{width:100%;max-height:520px;object-fit:contain;background:#272138;display:block}
    </style><h1>KimFrame / Art direction</h1><main>"""
    (root/'index.html').write_text(html+''.join(cards)+'</main>',encoding='utf8')


def write_story(out, film):
    """Write the writer's pages before visual development, including in plan mode."""
    if "production" not in film:
        return []
    production = film["production"]
    fields(production, "title logline intention")
    pages = [production["title"], production["logline"]]
    beats = []
    start = 0
    for i, shot in enumerate(film["shots"], 1):
        fields(shot, "heading screenplay lighting")
        end = start + shot["frames"]
        pages.append(f'{i:02}  {shot["heading"]}\n\n{shot["screenplay"]}\n\nSound — {shot["sound"]}')
        beats.append(dict(shot=f"shot-{i:02}", start=start, end=end, heading=shot["heading"],
                          purpose=shot["purpose"], action=shot["action"], camera=shot["camera"],
                          lighting=shot["lighting"], sound=shot["sound"], cut=shot["cut"]))
        start = end
    (out/"screenplay.txt").write_text("\n\n\n".join(pages)+"\n", encoding="utf8")
    (out/"shotlist.json").write_text(json.dumps(beats, ensure_ascii=False, indent=2), encoding="utf8")
    return ["screenplay.txt", "shotlist.json"]
