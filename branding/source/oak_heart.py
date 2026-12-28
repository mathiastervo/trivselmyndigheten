"""Cut a plain heart (two circles and a triangle) through the trunk:
python3 oak_heart.py LOGO-white.svg OUT_PREFIX [heart width, 0 for none] [border] [centre x] [centre y] [solid] (needs shapely)
Default: empty heart with a white border. With 'solid': white heart with a green gap (the border width) cut into the tree
With 'centred': the heart's centre of mass is placed on the centre of the circle, and leaves in its way are removed
Writes OUT_PREFIX-white.svg and OUT_PREFIX-transparent.svg"""
import math,re,sys
from shapely.geometry import Point,Polygon
from shapely.ops import unary_union
arg=lambda i,d:float(sys.argv[i]) if len(sys.argv)>i else d
src=open(sys.argv[1]).read();OUT=sys.argv[2];W=arg(3,30);BORDER=arg(4,3.6)
d=re.search(r' d="([^"]+)"',src)[1]
wood=Polygon([[float(v) for v in q.split()] for q in re.match(r'M([^Z]+)Z',d)[1].split('L')]).buffer(0)
view=re.search(r'viewBox="([^"]+)"',src)[1];x0,y0,w,h=map(float,view.split())
disc=re.search(r'<circle cx="([^"]+)" cy="([^"]+)" r="([^"]+)" fill="(#\w+)"/>',src).groups()
dots=re.search(r'<g fill="[^"]+">((?:<circle[^>]+/>)+)</g>',src)[1]
if W:
    CY=arg(6,46);row=wood.intersection(Polygon([(-60,CY-.5),(60,CY-.5),(60,CY+.5),(-60,CY+.5)])).bounds
    CX=arg(5,(row[0]+row[2])/2);print('trunk at heart: %.1f to %.1f'%(row[0],row[2]))
    a=W/(2*(1+math.sqrt(2)));r=a*math.sqrt(2)  # circles at +-a; straight sides meet at a right angle
    H=r+3*a;cy=CY-H/2+r
    heart=unary_union([Point(CX-a,cy).buffer(r,128),Point(CX+a,cy).buffer(r,128),Polygon([(CX-2*a,cy+a),(CX+2*a,cy+a),(CX,cy+3*a)]),Polygon([(CX-2*a,cy+a),(CX,cy-a),(CX+2*a,cy+a)])])
    if 'centred' in sys.argv:
        from shapely.affinity import translate
        m=heart.centroid;print('centre of mass above geometric middle by %.1f'%(CY-m.y))
        heart=translate(heart,float(disc[0])-m.x,float(disc[1])-m.y)
        keep=[t for t in re.findall(r'<circle[^>]+/>',dots) if heart.distance(Point(*(float(v) for v in re.findall(r'c[xy]="([^"]+)"',t))))-float(re.search(r' r="([^"]+)"',t)[1])>=BORDER*.8]
        print('leaves removed',dots.count('<circle')-len(keep));dots=''.join(keep)
    solid='solid' in sys.argv
    if solid:
        cut=wood.difference(heart.buffer(BORDER,join_style='mitre',mitre_limit=5))  # keeps the lower point sharp
        parts=[g for g in getattr(cut,'geoms',[cut]) if g.area>25]  # drop slivers
        print('tree pieces',len(parts),[round(g.area) for g in parts]);body=unary_union(parts)
    else:body=wood.union(heart.buffer(BORDER,64))
    near=min(Point(float(m[0]),float(m[1])).distance(body)-float(m[2]) for m in re.findall(r'cx="([^"]+)" cy="([^"]+)" r="([^"]+)"',dots));print('leaf gap %.2f'%near)
    if not solid:body=body.difference(heart)
else:body=wood
pieces=getattr(body,'geoms',[body])
outline=lambda pieces:''.join('M'+'L'.join('%.2f %.2f'%c for c in q.simplify(.015).coords[:-1])+'Z' for g in pieces for q in(g.exterior,*g.interiors))
path=outline(pieces)
# A solid heart is its own element, so its colour can be changed on its own
own=lambda c:f'<path id="heart" fill="{c}" d="{outline([heart])}"/>' if W and solid else ''
cx,cy_,R,green=disc
circle=lambda c:f'<circle cx="{cx}" cy="{cy_}" r="{R}" fill="{c}"/>'
art=lambda c:f'<path fill="{c}" fill-rule="evenodd" d="{path}"/><g fill="{c}">{dots}</g>'
head=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{view}" role="img" aria-label="Trivselmyndigheten">'
open(OUT+'-white.svg','w').write(head+circle(green)+art('#fff')+own('#fff')+'</svg>\n')
open(OUT+'-transparent.svg','w').write(head+f'<mask id="oak" maskUnits="userSpaceOnUse" x="{x0}" y="{y0}" width="{w}" height="{h}">'+circle('#fff')+art('#000')+own('#000').replace(' id="heart"','')+f'</mask><g mask="url(#oak)">{circle(green)}</g>'+own('none')+'</svg>\n')
