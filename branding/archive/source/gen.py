import math,sys,os
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
OUT=sys.argv[1]; os.makedirs(OUT,exist_ok=True)
INK,LEAF,GOLD='#24402f','#5f7d3a','#c98a2b'
def bez(a,b,c,d,n=40):
    return [tuple((1-t)**3*a[i]+3*(1-t)**2*t*b[i]+3*(1-t)*t*t*c[i]+t**3*d[i] for i in(0,1)) for t in(j/n for j in range(n+1))]
def smooth(p):  # Catmull-Rom to bezier
    s=''
    for i in range(len(p)-1):
        a=p[max(i-1,0)];b=p[i];c=p[i+1];d=p[min(i+2,len(p)-1)]
        s+='C%.1f %.1f %.1f %.1f %.1f %.1f'%(b[0]+(c[0]-a[0])/6,b[1]+(c[1]-a[1])/6,c[0]-(d[0]-b[0])/6,c[1]-(d[1]-b[1])/6,*c)
    return s
def resample(p,step):
    o=[p[0]];acc=0
    for a,b in zip(p,p[1:]):
        acc+=math.dist(a,b)
        if acc>=step:o.append(b);acc=0
    if o[-1]!=p[-1]:o.append(p[-1])
    return o
def norm(p,i):
    a=p[max(i-1,0)];b=p[min(i+1,len(p)-1)];l=math.dist(a,b) or 1
    return -(b[1]-a[1])/l,(b[0]-a[0])/l
def taper(p,w0,w1):
    p=resample(p,5);n=len(p)-1;L=[];R=[]
    for i,q in enumerate(p):
        w=(w1+(w0-w1)*(1-i/n)**1.25)/2;x,y=norm(p,i)
        L.append((q[0]+x*w,q[1]+y*w));R.append((q[0]-x*w,q[1]-y*w))
    R.reverse();r=w1/2
    return 'M%.1f %.1f'%L[0]+smooth(L)+'A%.1f %.1f 0 0 0 %.1f %.1f'%(r,r,*R[0])+smooth(R)+'A%.1f %.1f 0 0 0 %.1f %.1fZ'%(w0/2,w0/2,*L[0])
def curl(P,ang,C,R,phi,d,w0,w1=2.2,turns=1.35,k=.5):
    ph=math.radians(phi);E=(C[0]+R*math.cos(ph),C[1]+R*math.sin(ph))
    t=(-math.sin(ph)*d,math.cos(ph)*d);D=math.dist(P,E)*k;a=math.radians(ang)
    pts=bez(P,(P[0]+D*math.cos(a),P[1]+D*math.sin(a)),(E[0]-D*t[0],E[1]-D*t[1]),E)
    N=int(60*turns)
    for j in range(1,N+1):
        f=j/N;r=R*(1-.8*f);q=ph+d*f*turns*2*math.pi
        pts.append((C[0]+r*math.cos(q),C[1]+r*math.sin(q)))
    return pts,w0,w1
heart=(bez((0,10),(8,-6),(33,-22),(31,-44))+bez((31,-44),(29,-66),(5,-68),(0,-48))[1:],10.5,8.5)
snap=lambda P:min(heart[0],key=lambda q:math.dist(P,q))
crown=[
 curl((5.5,-61),-88,(31,-152),27,180,1,8),
 curl(snap((22,-62)),-65,(86,-117),28,190,1,8),
 curl(snap((27,-46)),-40,(122,-54),27,205,1,8),
 curl(snap((16,-6)),-35,(107,16),23,235,1,8),
 curl(snap((14,-64)),-75,(43,-103),14,20,-1,5,1.8,1.2),
 curl(snap((29,-36)),-20,(72,-56),14,60,-1,5,1.8,1.2),
 curl(snap((24,-14)),-20,(68,-6),12,250,1,5,1.8,1.2),
]
trunk=(bez((9,62),(5,45),(4,25),(1,2)),17,9)
roots=[
 curl((7,52),80,(27,90),13,180,-1,9,1.8,1.25),
 curl((9,50),50,(66,82),13,215,1,9,1.8,1.25),
 curl((9,48),25,(101,66),10,235,1,8,1.8,1.2),
]
wood=[trunk,heart]+crown+roots
# keep leaves clear of wood, each other and the mirror line
occ=[(x,y,(w0+w1)/4) for p,w0,w1 in wood for x,y in resample(p,2.5)]
leaves=[]
def leaf(b,a,l):
    c,s=math.cos(a),math.sin(a);f=lambda u,v:(b[0]+u*c-v*s,b[1]+u*s+v*c);h=l*.3
    return 'M%.1f %.1fC%.1f %.1f %.1f %.1f %.1f %.1fC%.1f %.1f %.1f %.1f %.1f %.1fZ'%(*b,*f(l*.25,-h*1.3),*f(l*.7,-h*1.1),*f(l,0),*f(l*.7,h*1.1),*f(l*.25,h*1.3),*b)
def tryleaf(p,i,side,w):
    x,y=norm(p,i);x*=side;y*=side;T=(p[min(i+1,len(p)-1)][0]-p[i][0],p[min(i+1,len(p)-1)][1]-p[i][1])
    a=math.atan2(y,x);t=math.atan2(T[1],T[0]);dl=(t-a+math.pi)%(2*math.pi)-math.pi;a+=dl*.42
    b=(p[i][0]+x*w*.3,p[i][1]+y*w*.3)
    for l in(19,16.5,14,11.5):
        body=[(b[0]+math.cos(a)*l*u,b[1]+math.sin(a)*l*u,l*.27*math.sin(math.pi*min(u,.93))) for u in(.6,.75,.9,1)]
        if all(q[0]-q[2]>1.5 and all(math.dist(q[:2],o[:2])>q[2]+o[2]+.6 for o in occ) for q in body):
            occ.extend(body);leaves.append(leaf(b,a,l));return True
for p,w0,w1 in crown:
    q=resample(p,3);n=len(q);i=5;side=1
    while i<n*.72:
        w=w1+(w0-w1)*(1-i/n)
        ok=tryleaf(q,i,side,w) or tryleaf(q,i,-side,w)
        i+=3 if ok else 1;side=-side
berries=[(p[-1],3.6 if w0>6 else 2.7) for p,w0,_ in crown]
def half(ink,lf,gold):
    return '<path fill="%s" d="%s"/><path fill="%s" d="%s"/><g fill="%s">%s</g>'%(ink,''.join(taper(*b) for b in wood),lf,''.join(leaves),gold,''.join('<circle cx="%.1f" cy="%.1f" r="%s"/>'%(*c,r) for c,r in berries))
def mark(*c):
    h=half(*c);return '<g>%s</g><g transform="scale(-1 1)">%s</g>'%(h,h)
f=TTFont('Marcellus-Regular.ttf');gs=f.getGlyphSet();cm=f.getBestCmap()
def text(s,size,track,x,y,center=False):
    k=size/f['head'].unitsPerEm;W=sum(gs[cm[ord(c)]].width*k+track for c in s)-track
    if center:x-=W/2
    pen=SVGPathPen(gs,ntos=lambda v:'%.1f'%v)
    for c in s:
        g=gs[cm[ord(c)]];g.draw(TransformPen(pen,(k,0,0,-k,x,y)));x+=g.width*k+track
    return pen.getCommands(),W
def write(n,vb,body):
    open(f'{OUT}/{n}.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}" role="img" aria-label="Trivselmyndigheten">{body}</svg>\n')
C=(INK,LEAF,GOLD)
write('mark','-170 -205 340 340',mark(*C))
d,W=text('TRIVSELMYNDIGHETEN',38,5,0,170,True)
write('logo-stacked','%.0f -205 %.0f 400'%(-W/2-24,W+48),mark(*C)+f'<path fill="{INK}" d="{d}"/>')
d,W=text('Trivselmyndigheten',76,0,185,-10)
write('logo-horizontal','-170 -205 %.0f 340'%(W+385),mark(*C)+f'<path fill="{INK}" d="{d}"/>')
write('mark-mono','-170 -205 340 340',mark(*['#000']*3))
# Seal: single-colour silhouette on a green disc, centred on the tree's smallest enclosing circle
pts=[(x,y,r) for x,y,r in occ]
rad=lambda cy:max(math.hypot(x,y-cy)+r for x,y,r in pts)
cy=min((v/2 for v in range(-200,50)),key=rad);R=rad(cy)*1.1
vb='%.1f %.1f %.1f %.1f'%(-R,cy-R,2*R,2*R);disc='<circle cy="%.1f" r="%.1f" fill="%%s"/>'%(cy,R)
write('seal-white',vb,disc%INK+mark(*['#fff']*3))
write('seal-transparent',vb,'<mask id="tree" maskUnits="userSpaceOnUse" x="%.1f" y="%.1f" width="%.1f" height="%.1f">'%(-R,cy-R,2*R,2*R)+disc%'#fff'+mark(*['#000']*3)+'</mask><g mask="url(#tree)">'+disc%INK+'</g>')
print(len(leaves),'leaves per half')
