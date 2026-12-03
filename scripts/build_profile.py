"""Rebuild the profile's SVG layouts from the original custom artwork (stdlib only)."""
from pathlib import Path
from copy import deepcopy as cp
import xml.etree.ElementTree as E

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / 'assets'
NS = 'http://www.w3.org/2000/svg'
E.register_namespace('', NS)
def tag(t): return f'{{{NS}}}{t}'
def node(t, **attrs): return E.Element(tag(t), {k.replace('_','-'):str(v) for k,v in attrs.items()})
def text(parent, x, y, value, size, color, weight=600, **attrs):
    e=node('text', x=x,y=y,font_size=size,fill=color,font_weight=weight,**attrs);e.text=value;parent.append(e);return e

def load(pattern): return E.parse(next(ASSETS.glob(pattern))).getroot()
def base(w,h,title,bg,stroke):
    r=node('svg',width=w,height=h,viewBox=f'0 0 {w} {h}',font_family="-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif",role='img')
    t=node('title');t.text=title;r.append(t)
    r.append(node('rect',x=1,y=1,width=w-2,height=h-2,rx=24,fill=bg,stroke=stroke,stroke_width=1.5))
    return r

def save(r,name):
    seen=set()
    for parent in list(r.iter()):
        for child in list(parent):
            ident=child.get('id')
            if ident and ident in seen: parent.remove(child)
            elif ident: seen.add(ident)
    # The surviving motion is CSS, so prefers-reduced-motion stops every animation.
    # Original SMIL progress/typewriter sequences are replaced by stable text.
    for parent in r.iter():
        for e in list(parent):
            if any(c.tag == tag('animateMotion') for c in e): parent.remove(e)
            elif e.tag in {tag('animate'),tag('animateMotion'),tag('animateTransform')}:parent.remove(e)
    for e in r.iter(tag('text')):
        if name.endswith('light.svg') and e.text in ['PLAN','TOOLS','MEMORY','GUARDRAILS']:
            e.set('fill', {'PLAN':'#7645ba','TOOLS':'#9a580c','MEMORY':'#315fc1','GUARDRAILS':'#0f7f70'}[e.text])
    E.indent(r,space='  ')
    (ASSETS/name).write_text(E.tostring(r,encoding='unicode')+'\n')

for theme in ['light','dark']:
    dark=theme=='dark'; bg='#10131d' if dark else '#ffffff'; border='#30364b' if dark else '#dce0ee'; fg='#f0f3fa' if dark else '#171c2e'; muted='#b9c2d6' if dark else '#505d75'; accent='#b2a3ff' if dark else '#5946c7'
    src=load('top-night-*.svg' if dark else 'top-0*.svg')
    # Desktop: retain the complete circuit / robot scene; make the role permanent.
    hero=cp(src)
    for e in list(hero):
        if e.tag==tag('g') and 'opacity' in e.attrib: hero.remove(e)
    text(hero,46,166,'Agentic AI',60,accent,800,letter_spacing='-2')
    text(hero,46,232,'Engineer',60,fg,800,letter_spacing='-2')
    text(hero,48,274,'AI Solutions Engineer',24,muted,600)
    # Retain the glass status panel, replacing tiny cycling status with one clear line.
    for e in list(hero):
        if e.tag==tag('clipPath') and e.get('id','').startswith('ty'):hero.remove(e)
    text(hero,101,423,'GOAL  /  PLAN  /  BUILD',19,accent,700,letter_spacing='1')
    title=node('title'); title.text='Shashwat Saxena — Agentic AI Engineer & AI Solutions Engineer';hero.insert(0,title)
    save(hero,f'hero-{theme}.svg')
    # Phone: recompose the same artwork underneath readable type, never shrink a desktop banner.
    mobile=base(440,670,'Shashwat Saxena — Agentic AI Engineer & AI Solutions Engineer',bg,border)
    mobile.append(cp(src[0]));mobile.append(cp(src[1]))
    text(mobile,28,48,'Shashwat Saxena',23,muted,700)
    text(mobile,26,102,'Agentic AI',43,accent,800,letter_spacing='-1.4')
    text(mobile,26,151,'Engineer',43,fg,800,letter_spacing='-1.4')
    text(mobile,28,188,'AI Solutions Engineer',23,muted)
    text(mobile,28,232,'I turn business problems into',21,muted)
    text(mobile,28,262,'agents that finish the work.',21,muted)
    art=node('g',transform='translate(-386 276) scale(.9)')
    for e in list(src)[98:135]:art.append(cp(e))
    mobile.append(art)
    save(mobile,f'hero-mobile-{theme}.svg')
    # Toolkit: retain all the original icons and technologies, with larger desktop labels.
    kit=load('toolkit-night-*.svg' if dark else 'toolkit-49*.svg')
    for e in kit.iter(tag('text')):
        if e.get('font-size')=='17':e.set('font-size','19')
    save(cp(kit),f'toolkit-{theme}.svg')
    mk=base(440,500,'Toolkit — agents, models & knowledge, build & ship',bg,border)
    mk.append(cp(kit[0]))
    for group,start in enumerate([2,16,30]):
        y=group*160
        color=[accent,'#91d6c9' if dark else '#0f7f70','#e5a9cb' if dark else '#a8487a'][group]
        text(mk,24,y+34,kit[start+1].text,15,color,800,letter_spacing='1.5')
        for j in range(4):
            left=24+(j%2)*204;top=y+51+(j//2)*49
            oldx=[36,328,620][group]; oldy=60+j*44
            g=node('g',transform=f'translate({left-oldx} {top-oldy})')
            for e in list(kit)[start+2+j*3:start+5+j*3]:
                c=cp(e)
                if c.tag==tag('text'): c.set('font-size','18');c.set('x',str(oldx+43))
                g.append(c)
            mk.append(g)
    save(mk,f'toolkit-mobile-{theme}.svg')
    for key,name in [('buddy','Buddy'),('rag','RAG Shopper'),('reveal','DataReveal'),('focus','FocusMate')]:
        card=load(f'work-{key}-night-*.svg' if dark else f'work-{key}-[!n]*.svg')
        banner=base(600,140,name,bg,border)
        banner.append(cp(card[0]))
        title_i=next(i for i,e in enumerate(card) if e.tag==tag('text') and e.text==name)
        defs=node('defs')
        for e in card.iter():
            if e.tag in {tag('linearGradient'),tag('radialGradient'),tag('clipPath')}:defs.append(cp(e))
        banner.append(defs)
        # Copy the custom icon's vector primitives, without its old large side panel.
        icon=node('g',transform='translate(-8 -24) scale(.8)')
        for e in list(card)[18:title_i]:icon.append(cp(e))
        banner.append(icon)
        text(banner,132,65,name,34,fg,800,letter_spacing='-1')
        techs=[e.text for e in card if e.tag==tag('text') and e.get('font-size')=='13' and e.get('y')=='247']
        text(banner,134,100,' · '.join(techs),20,accent)
        robot=next(e for e in card if e.tag==tag('g') and e.get('transform','').startswith('translate(830'))
        robot=cp(robot);robot.set('transform','translate(546 72) scale(.34)');banner.append(robot)
        save(banner,f'project-{key}-{theme}.svg')
