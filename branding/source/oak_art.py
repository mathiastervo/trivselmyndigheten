"""Artistic variations on the main logo: python3 oak_art.py oak-dots-white.svg OUTDIR (needs shapely)"""
import math,re,sys
import numpy as np,shapely
from shapely.geometry import Point,Polygon,LineString
from shapely.ops import unary_union
src=open(sys.argv[1]).read();OUT=sys.argv[2];GREEN='#4f5e1c'
base=np.array([[float(v) for v in q.split()] for q in re.search(r' d="M([^Z]+)Z',src)[1].split('L')])
C=np.array([0,-40.])
def swirl(p,a,k):
    """Turn points around the crown centre: a in the middle, fading to nothing at the edge, plus a slow S-wave k"""
    p=np.asarray(p,float);d=p-C;r=np.hypot(*d.T);f=np.clip(1-(r/150)**2,0,1);t=a*f+k*np.sin(r/150*2*math.pi)*f
    return C+np.stack([d[:,0]*np.cos(t)-d[:,1]*np.sin(t),d[:,0]*np.sin(t)+d[:,1]*np.cos(t)],1)
def dense(p):return np.array(Polygon(p).exterior.segmentize(.7).coords)[:-1]
crown=Point(0,-40).buffer(147,128).difference(Polygon([(0,-40),(300,260),(-300,260)])).difference(Point(0,-4).buffer(48,64)).buffer(-17).buffer(17,64)
BIG,SMALL=6.2,3.1
class Leaves(list):
    def __init__(s,wood):s.wood=wood
    def put(s,x,y,r,clear=1.5,gap=1.4):
        q=Point(x,y)
        if crown.buffer(.5).contains(q) and crown.exterior.distance(q)>r-.4 and s.wood.distance(q)>r+clear and all(math.hypot(x-a,y-b)>r+c+gap for a,b,c in s):s.append((x,y,r));return True
def scatter(wood,seed):
    L=Leaves(wood);rng=np.random.default_rng(seed)
    for r,g in((BIG,1.9),(SMALL,1.5)):
        for x,y in rng.uniform((-155,-195),(155,80),(16000,2)):L.put(x,y,r,1.6,g)
    return L
def rings(wood):
    """Dots in concentric arcs, alternating rows of large and small"""
    L=Leaves(wood);R=140.6;k=0
    rows=[]
    while R>30:rows.append((R,BIG if k%2==0 else SMALL));R-=BIG+SMALL+1.7;k+=1
    for size in(BIG,SMALL):
        for R,r in rows:
            if size==BIG and r!=BIG:continue
            pitch=(2*BIG+2.2) if r==BIG else (2*SMALL+3.2)
            n=int(2*math.pi*R/pitch);n-=n%2
            m=n if size==r else n*2
            for j in range(m):
                a=math.pi/2+(j+.5)*2*math.pi/m;L.put(R*math.cos(a),-40+R*math.sin(a),size)
    return L
def spline(p,n=10):
    o=[p[0]]
    for i in range(len(p)-1):
        a=p[max(i-1,0)];b=p[i];c=p[i+1];d=p[min(i+2,len(p)-1)]
        for j in range(1,n+1):
            t=j/n;o.append(tuple(.5*(2*b[k]+(c[k]-a[k])*t+(2*a[k]-5*b[k]+4*c[k]-d[k])*t*t+(3*b[k]-a[k]-3*c[k]+d[k])*t**3) for k in(0,1)))
    return o
# Carved lines that rise from the roots and follow the limbs
FLOW=[[(-34,79),(-19,70),(-14,52),(-14,34),(-24,14),(-42,13),(-58,8)],[(-11,82),(-11,58),(-10,32),(-13,8),(-24,-6),(-38,-11),(-53,-20),(-68,-23)],
 [(-5,76),(-5,46),(-5,18),(-9,-12),(-23,-32),(-34,-49),(-49,-59)],[(1,90),(1,56),(0,24),(1,-10),(1,-38),(-5,-60),(-3,-80)],
 [(7,78),(7,48),(6,18),(9,-14),(22,-37),(31,-54),(31,-68)],[(13,82),(13,58),(12,32),(13,4),(24,-10),(38,-13),(54,-23),(70,-23)],
 [(34,79),(20,70),(16,54),(16,36),(27,17),(43,18),(58,12)]]
def carve(wood,warp):
    cuts=[]
    for l in FLOW:
        p=warp(spline(l));n=len(p)-1
        cuts+=[LineString([p[i],p[i+1]]).buffer(.15+.75*math.sin(math.pi*(i+.5)/n)**.7) for i in range(n)]
    return unary_union(cuts).intersection(wood.buffer(-1.9)).buffer(-.12).buffer(.12)
def path(g):
    g=g.simplify(.03);s=''
    for q in getattr(g,'geoms',[g]):
        for ring in(q.exterior,*q.interiors):s+='M'+'L'.join('%.2f %.2f'%c for c in ring.coords[:-1])+'Z'
    return s
def write(name,wood,leaves,cuts=None):
    shape=wood.difference(cuts) if cuts else wood
    g=unary_union([wood]+[Point(x,y).buffer(r) for x,y,r in leaves]);x0,y0,x1,y1=g.bounds
    cx,cy,R=(x0+x1)/2,(y0+y1)/2,max(x1-x0,y1-y0)/2+19
    open(f'{OUT}/{name}.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{cx-R:.1f} {cy-R:.1f} {2*R:.1f} {2*R:.1f}" role="img" aria-label="Trivselmyndigheten"><circle cx="{cx:.1f}" cy="{cy:.1f}" r="{R:.1f}" fill="{GREEN}"/><path fill="#fff" fill-rule="evenodd" d="{path(shape)}"/><g fill="#fff">'+''.join('<circle cx="%.2f" cy="%.2f" r="%.2f"/>'%l for l in leaves)+'</g></svg>\n')
    print(name,len(leaves),'leaves, gap to wood %.2f'%min(wood.distance(Point(x,y))-r for x,y,r in leaves),'pieces',len(getattr(shape,'geoms',[shape])))
still=Polygon(base).buffer(0);p=dense(base)
w1=lambda q:swirl(q,.38,.16);w3=lambda q:swirl(q,.24,.12)
moved=Polygon(w1(p)).buffer(0);soft=Polygon(w3(p)).buffer(0)
write('art-1-movement',moved,scatter(moved,2))
write('art-2-rhythm',still,rings(still))
write('art-3-carved',soft,rings(soft),carve(soft,w3))
