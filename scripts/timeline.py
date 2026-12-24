"""Draw one or more Markdown song timelines. Run python3 timeline.py --help."""
import argparse, re
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
plt.rcParams.update({'svg.fonttype':'none','font.family':'DejaVu Sans','text.parse_math':False})
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('songs',type=Path,nargs='+',help='Markdown files in top-to-bottom order')
p.add_argument('--preview',action='store_true',help='Mark as sample and allow runtime mismatch')
p.add_argument('-o','--output',help='Output path without extension')
p.add_argument('--validate-only', action='store_true',
               help='Validate inputs without generating graphics')
a=p.parse_args()
colors=dict(intro='#72549c',verse='#185f96',chorus='#b2393d',bridge='#916000',
            instrumental='#15705a',breakdown='#af4b16',outro='#66534a',dub='#226778')
def clock(s):
    m=re.fullmatch(r'(\d+)(?::|\s*min\s*)([0-5]?\d(?:\.\d+)?)(?:\s*sec)?',s,re.I)
    if not m: raise ValueError('Expected m:ss or m:ss.s, got '+s)
    return int(m[1])*60+float(m[2])
def read(f):
    body=f.read_text(encoding='utf-8-sig')
    title=re.search(r'^#\s+(.+)',body,re.M)
    rows=[]
    active=False
    has_number=False
    for line in body.splitlines():
        cells=[x.strip() for x in re.split(r'(?<!\\)\|',line.strip().strip('|'))]
        if not active:
            active=[x.lower() for x in cells[:2]]==['start','section']
            if active:
                has_number=len(cells)>2 and cells[2].lower()=='number'
            continue
        if re.fullmatch('[-: ]+',cells[0]): continue
        if len(cells)<3: break
        t=clock(cells[0])
        key=cells[1].lower()
        if not key or (not rows and t!=0) or (rows and t<=rows[-1][0]):
            raise ValueError('Use named sections starting at 0:00 with increasing times.')
        rows.append((t,key,' '.join(cells[1:3] if has_number else cells[1:2]).strip(),cells[0]))
        if key=='end': break
    if len(rows)<2 or rows[-1][1]!='end': raise ValueError('Expected Start, Section, Number table ending with End.')
    dur=re.search(r'Running time:\s*([^\n]+)',body,re.I)
    if dur and abs(clock(dur[1].split('(', 1)[0].strip())-rows[-1][0])>0.001:
        msg=f'End {rows[-1][3]} differs from running time {dur[1].strip()}.'
        if not a.preview: raise ValueError(msg+' Check your timings or use --preview.')
        print(msg)
    return title[1].strip() if title else f.stem,rows
tracks=[]
for f in a.songs:
    try: tracks.append(read(f))
    except (OSError,ValueError) as e: p.error(f'{f}: {e}')
if a.validate_only:
    for title, rows in tracks:
        print(f'{title}: {len(rows)-1} sections; duration {rows[-1][3]}')
    raise SystemExit(0)

end=max(r[-1][0] for _,r in tracks)
step=next((v for v in (5,10,15,20,30,45,60,90,120,180,300) if end/v<=11),600)
W=1080
colors.update({'vocal intro':'#514982','refrain':'#b5373c','interlude':'#146856',
               'vocal ad-lib':'#955208','spoken interruption':'#424858'})
codes={'intro':'In','vocal intro':'VI','verse':'V','refrain':'R','interlude':'I',
       'vocal ad-lib':'A','spoken interruption':'S','outro':'Out','chorus':'C',
       'instrumental':'Inst','dub':'D','bridge':'B','breakdown':'Br'}
colors.update({
    'main groove': '#226778',
    'main groove continued': '#226778',
    'breakdown continued': '#af4b16',
    'build-up': '#916000',
    'pickup': '#424858',
    'return of groove': '#226778',
    'vocal improvisation': '#955208',
    'fade-out': '#66534a',
})

codes.update({
    'main groove': 'G',
    'main groove continued': 'G+',
    'breakdown continued': 'Br+',
    'build-up': 'Bu',
    'pickup': 'P',
    'return of groove': 'RG',
    'vocal improvisation': 'Imp',
    'fade-out': 'F',
})

colors.update({
    'post-refrain passage': '#315b91',
    'extended dub passage': '#226778',
    'fade-out begins': '#596579',
    'piano-only outro': '#66534a',
})

codes.update({
    'post-refrain passage': 'PR',
    'extended dub passage': 'D',
    'fade-out begins': 'F',
    'piano-only outro': 'Out',
})

keys=list(dict.fromkeys(k for _,rows in tracks for _,k,_,_ in rows[:-1]))
for i,k in enumerate(keys):
    codes.setdefault(k,'X'+str(i+1))
legend=39*((len(keys)+3)//4)+24
H=92+165*len(tracks)+legend
fig=plt.figure(figsize=(W/72,H/72),dpi=144,facecolor='#faf9f5')
ax=fig.add_axes([0,0,1,1],xlim=(0,W),ylim=(H,0))
ax.axis('off')
ink='#172537'
def label(x,y,s,size=13,c=ink,align='left',bold=False,limit=None):
    obj=ax.text(x,y,s,fontsize=size,color=c,ha=align,va='center',weight='bold' if bold else 'normal')
    if limit:
        for n in range(size,8,-1):
            obj.set_fontsize(n)
            if obj.get_window_extent(fig.canvas.get_renderer()).width<=limit*2: break
        else: obj.remove()
def X(t): return 45+990*t/end
label(45,29,'THE CLASH    /    SONG STRUCTURE',13,bold=True)
label(1035,29,'PREVIEW   /   EXAMPLE TIMINGS' if a.preview else 'ELAPSED TIME    /    MIN : SEC',13,'#aa352d' if a.preview else ink,'right',True)
ax.plot([45,1035],[51,51],c=ink,lw=1)
for i,(title,rows) in enumerate(tracks):
    y=82+165*i
    label(45,y,title,22,bold=True,limit=880)
    label(1035,y,rows[-1][3],17,align='right',bold=True)
    ax.add_patch(Rectangle((45,y+24),990,55,color='#ecebe7',lw=0))
    levels=[-100,-100]
    for j,((t,k,s,stamp),following) in enumerate(zip(rows,rows[1:])):
        x=X(t)
        width=X(following[0])-x
        ax.add_patch(Rectangle((x,y+24),width,55,fc=colors.get(k,'#465367'),lw=0))
        ax.plot([x,x],[y+24,y+79],color='white',lw=.7)
        if k == 'pickup' and width < 24:
            ax.plot(x, y+24, marker='v', markersize=6,
                    color=colors[k], zorder=5)

        short=codes[k]+s[len(k):].strip()
        level=j%2
        if width>=24:
            label(x+width/2,y+51,short,16,'white','center',True,width-2)
        else:
            print('Narrow section:',stamp,s)
            stamp+=' '+short
        if x-levels[level]>46 or width<24:
            yy=y+96+level*21
            ax.plot([x,x],[y+79,yy-9],color='#a3a7ac',lw=.7)
            label(x,yy,stamp,12,'#455266','center')
            levels[level]=x
ax.plot([45,1035],[H-legend]*2,c='#a3a7ac',lw=.8)
for j,k in enumerate(keys):
    x=45+250*(j%4)
    y=H-legend+27+39*(j//4)
    ax.add_patch(Rectangle((x,y-13),46,26,fc=colors.get(k,'#465367'),lw=0))
    label(x+23,y,codes[k],13,'white','center',True,43)
    label(x+56,y,k.title(),15,limit=180)
base=a.output or str(a.songs[0].with_suffix(''))+('-comparison' if len(tracks)>1 else '-timeline')
for ext in ['png','svg']:
    path=Path(base+('-preview' if a.preview else '')+'.'+ext)
    path.parent.mkdir(parents=True,exist_ok=True)
    fig.savefig(path,dpi=144)
    print(path)
