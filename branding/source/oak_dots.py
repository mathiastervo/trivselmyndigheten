"""Oak seal with two leaf sizes: python3 oak_dots.py OUTDIR [tree seed] [large radius] [leaf seed] [softness] [base height] (needs shapely)"""
import math,random,sys
from shapely.geometry import Point,Polygon,box
from shapely.ops import unary_union
OUT=sys.argv[1];SEED=int(sys.argv[2]) if len(sys.argv)>2 else 2
rnd=random.Random(SEED);GREEN='#4f5e1c';CY,R=-40,165
# Foliage masses (x, y, rx, ry); the gaps between them show the limbs
LOBES=[(-14,-146,32,17),(16,-137,27,19),(-52,-128,27,18),(-80,-108,27,19),(50,-126,27,19),(78,-109,24,17),(-112,-79,25,19),(-92,-62,22,13),
       (106,-82,27,18),(84,-64,24,12),(-121,-39,21,15),(-100,-25,22,11),(120,-41,20,15),(98,-24,24,11),(-58,-76,24,17),(50,-79,25,17),(-4,-103,27,17),
       (-66,-28,15,8),(64,-25,14,8),(-30,-98,18,14),(27,-103,18,13),(-108,-8,15,7),(112,-7,14,7)]
inside=lambda x,y,k=1:any(((x-a)/(c*k))**2+((y-b)/(d*k))**2<1 for a,b,c,d in LOBES)
# Main limbs: hand-placed, crooked, each starting on an earlier one
LIMBS=[[(1,64),(-1,46),(1,28),(-1,10),(4,-8),(1,-28),(-6,-48),(-2,-70),(-9,-92),(-5,-114),(-13,-136),(-12,-150)],
 [(0,37),(-6,20),(-19,8),(-36,3),(-52,-7),(-70,-9),(-86,-20),(-104,-21),(-121,-36)],
 [(1,33),(7,14),(20,3),(37,1),(53,-10),(72,-8),(88,-19),(106,-22),(121,-38)],
 [(-1,16),(-9,-5),(-23,-19),(-33,-36),(-49,-45),(-61,-58),(-80,-62),(-96,-74),(-114,-79)],
 [(2,6),(10,-12),(24,-26),(33,-42),(50,-50),(64,-63),(82,-67),(96,-79),(112,-84)],
 [(2,-22),(-7,-46),(-20,-61),(-28,-79),(-43,-91),(-51,-107),(-55,-126)],
 [(27,-31),(31,-52),(30,-70),(42,-88),(44,-105),(53,-126)],
 [(-2,-58),(6,-78),(5,-94),(16,-110),(17,-134)],
 [(-38,-84),(-56,-90),(-68,-103),(-83,-109)],[(42,-88),(58,-96),(69,-108),(80,-110)],
 [(-52,-7),(-64,-20),(-68,-28)],[(53,-10),(62,-20),(66,-27)],[(-86,-20),(-98,-12),(-109,-9)],[(88,-19),(100,-12),(112,-8)],
 [(-33,-36),(-42,-56),(-57,-70),(-63,-82)],[(30,-66),(44,-74),(55,-82)],[(-61,-58),(-72,-74),(-86,-84),(-101,-90)],[(64,-63),(78,-78),(92,-92)]]
# Longer trunk: lift the crown and lower the base
LIFT=14
LOBES=[(a,b-LIFT,c,d) for a,b,c,d in LOBES]
LIMBS=[[(x,y-LIFT if y<=37 else 23+(y-37)*49/27) for x,y in l] for l in LIMBS]
# Low sweeping limbs that carry the crown round to about 45 degrees below horizontal on each side
LOBES+=[(-125,-14,17,14),(-122,10,18,14),(-111,33,18,14),(-94,52,17,12),(-88,22,16,10),(-68,33,12,8),
        (126,-10,16,14),(121,14,18,14),(109,37,18,14),(92,55,17,11),(86,25,16,10),(66,38,12,8)]
LIMBS+=[[(0,36),(-9,21),(-24,11),(-42,12),(-59,6),(-77,13),(-91,28),(-99,47)],[(1,41),(10,25),(26,15),(43,18),(60,10),(78,19),(89,34),(97,52)],
 [(-59,6),(-80,-2),(-100,1),(-124,-4)],[(60,10),(82,3),(103,6),(125,2)],[(-42,12),(-55,22),(-68,34)],[(43,18),(55,28),(66,40)],
 [(-91,28),(-104,31),(-118,28)],[(78,19),(98,22),(117,31)]]
def spline(p,n=7):
    o=[p[0]]
    for i in range(len(p)-1):
        a=p[max(i-1,0)];b=p[i];c=p[i+1];d=p[min(i+2,len(p)-1)]
        for j in range(1,n+1):
            t=j/n;o.append(tuple(.5*(2*b[k]+(c[k]-a[k])*t+(2*a[k]-5*b[k]+4*c[k]-d[k])*t*t+(3*b[k]-a[k]-3*c[k]+d[k])*t**3) for k in(0,1)))
    return o
N=[];par=[]
def node(q,p):N.append(q);par.append(p);return len(N)-1
for l in LIMBS:
    s=spline(l);k=node(s[0],-1) if not N else min(range(len(N)),key=lambda i:math.dist(N[i],s[0]))
    for q in s[1:]:
        j=.5 if q[1]<20 else 0
        k=node((q[0]+rnd.uniform(-j,j),q[1]+rnd.uniform(-j,j)),k)
LIMB_NODES=len(N)
# Space colonisation: twigs grow towards free points in the foliage
att=[]
while len(att)<2000:
    q=(rnd.uniform(-145,145),rnd.uniform(-182,68))
    if inside(*q):att.append(q)
for _ in range(70):
    pull={}
    for a in att:
        i=min((i for i in range(len(N)) if N[i][1]<-6 or abs(N[i][0])>34),key=lambda i:math.dist(N[i],a));d=math.dist(N[i],a)
        if d<45:v=pull.setdefault(i,[0,0]);v[0]+=(a[0]-N[i][0])/d;v[1]+=(a[1]-N[i][1])/d
    new=[]
    for i,v in pull.items():
        a=math.atan2(v[1],v[0])+rnd.uniform(-.45,.45);q=(N[i][0]+3*math.cos(a),N[i][1]+3*math.sin(a))
        if all(math.dist(q,n)>1.9 for n in N):new.append(node(q,i))
    if not new:break
    att=[a for a in att if all(math.dist(a,N[i])>5 for i in new)]
kids=[[] for _ in N]
for i,p in enumerate(par):
    if p>=0:kids[p].append(i)
E=2;rad=[0]*len(N)
for i in reversed(range(len(N))):rad[i]=(sum(rad[k]**E for k in kids[i])+.3)**(1/E)
m=min(rad);S=11.5/(max(rad)-m);rad=[.42+(r-m)*S for r in rad]
for i in range(len(spline(LIMBS[0]))):  # the trunk is much heavier than any limb, then eases into the leader
    y=N[i][1];t=min(1,max(0,(y+58)/66));t=t*t*(3-2*t);rad[i]+=(19+max(0,y-30)**2*.0025-rad[i])*t
def smooth(p):
    s=''
    for i in range(len(p)-1):
        a=p[max(i-1,0)];b=p[i];c=p[i+1];d=p[min(i+2,len(p)-1)]
        s+='C%.1f %.1f %.1f %.1f %.1f %.1f'%(b[0]+(c[0]-a[0])/6,b[1]+(c[1]-a[1])/6,c[0]-(d[0]-b[0])/6,c[1]-(d[1]-b[1])/6,*c)
    return s
wood=[];heavy=[]
def ribbon(p,w):
    L=[];M=[]
    for i,q in enumerate(p):
        u=p[max(i-1,0)];v=p[min(i+1,len(p)-1)];l=math.dist(u,v) or 1;x,y=-(v[1]-u[1])/l*w[i],(v[0]-u[0])/l*w[i]
        L.append((q[0]+x,q[1]+y));M.append((q[0]-x,q[1]-y))
    M.reverse()
    if w[0]>2.6:heavy.extend([Polygon(spline(L,4)+spline(M,4)).buffer(0),Point(p[0]).buffer(w[0]),Point(p[-1]).buffer(w[-1])]);return
    wood.append('M%.1f %.1f'%L[0]+smooth(L)+'A%.1f %.1f 0 0 0 %.1f %.1f'%(w[-1],w[-1],*M[0])+smooth(M)+'A%.1f %.1f 0 0 0 %.1f %.1fZ'%(w[0],w[0],*L[0]))
drawn=set()
def chain(i,start=None):
    c=[i] if start is None else [start,i]
    while kids[c[-1]]:
        k=sorted(kids[c[-1]],key=lambda k:-rad[k]);prev=c[-1];c.append(k[0])
        for o in k[1:]:chain(o,prev)
    if start is not None and len(c)<6:return  # skip stubs, which read as thorns
    c=[j for j in c if j<LIMB_NODES]  # end each limb where its twigs would begin
    if len(c)<6:return
    drawn.update(c)
    w=[rad[j] for j in c]
    if start is not None:  # limbs swell towards the base, but stay thinner than what they grow from
        g,l,top=(1.9,15,.68) if rad[start]>9 else (.55,8,.85) if rad[start]>2.5 else (0,1,1)
        w=[min(v*(1+g*math.exp(-j/l)),max(v,rad[start]*top)) for j,v in enumerate(w)]
    if start is not None:w[0]=min(w[0],w[1]*1.08)
    w=[(w[max(j-1,0)]+w[j]+w[min(j+1,len(w)-1)])/3 for j in range(len(w))]
    p=[N[j] for j in c]
    w=[max(.75,v*min(1,(len(w)-1-j)/16)**.7) for j,v in enumerate(w)]  # taper to a point
    for _ in range(2):
        p=[p[0]]+[tuple((p[j-1][k]+2*p[j][k]+p[j+1][k])/4 for k in(0,1)) for j in range(1,len(p)-1)]+[p[-1]]
        w=[(w[max(j-1,0)]+2*w[j]+w[min(j+1,len(w)-1)])/4 for j in range(len(w))]
    ribbon(p,w)
chain(0)
ROOTS=[([(-2,26),(-7,52),(-21,70),(-41,75),(-58,83),(-80,86)],14,1),([(-39,75),(-52,86),(-68,95)],4,.8),([(-5,50),(-13,72),(-28,85),(-39,100)],10,1),([(-25,83),(-24,94),(-29,105)],3,.8),
 ([(1,54),(-1,78),(5,92),(2,109)],10,1),([(5,48),(12,70),(24,82),(31,96),(45,104)],10,1),([(3,26),(8,52),(24,69),(43,73),(64,83),(88,84)],14,1),([(45,74),(57,86),(71,93)],4,.8)]
for p,a,b in ROOTS:
    s=spline([(x*.86,78+(y-70)*.8) for x,y in p],5);n=len(s)-1;ribbon(s,[b+(a-b)*(1-i/n)**1.3 for i in range(n+1)])
# Blend trunk, limbs and roots into one shape: growing then shrinking it rounds the inner corners
raw=unary_union(heavy);close=lambda d:raw.buffer(d).buffer(-d)
body=unary_union([raw,close(1.6),close(9).intersection(box(-45,24,45,84))]).buffer(-.5).buffer(.5).simplify(.03)
wood=[]  # drop the thinnest generation of branches
# Take the edge off sharp corners, least on thin branches; SOFT sets how much. Leaves are placed against the unsmoothed shape
import numpy as np,shapely
sharp=body;SOFT=int(sys.argv[5]) if len(sys.argv)>5 else 8
def relax(ring):
    n=int(ring.length/.5);p=np.array([ring.interpolate(k/n,normalized=True).coords[0] for k in range(n)])
    d=np.hypot(p[:,0],(p[:,1]-20)*.75);a=np.clip((95-d)/50,.16,1)[:,None]
    for _ in range(SOFT):p=p+a*((np.roll(p,1,0)+np.roll(p,-1,0))/2-p)/2
    return p
# Pull the base up into arches between the roots, instead of ending the trunk in a round cap
roots=unary_union(heavy[-3*len(ROOTS):])
BASE=float(sys.argv[6]) if len(sys.argv)>6 else 76
under=box(-26,BASE,26,140)
raw=unary_union([unary_union(heavy[:-3*len(ROOTS)]).difference(under),roots]);close=lambda d:raw.buffer(d).buffer(-d)
body=unary_union([raw,close(1.6),close(9).intersection(box(-45,9,0,84)).difference(under),close(9).intersection(box(0,24,45,84)).difference(under)])
body=body.union(body.buffer(2.6).buffer(-2.6).intersection(under)).buffer(-.5).buffer(.5)
body=Polygon(relax(body.exterior),[relax(q) for q in body.interiors]).buffer(0)
for ring in(body.simplify(.02).exterior,*body.simplify(.02).interiors):wood.append('M'+'L'.join('%.2f %.2f'%c for c in ring.coords[:-1])+'Z')
wood_heavy=''.join(wood)
# Leaves: two dot sizes, the small one 25% of the large one's area (half its diameter), never touching anything
BIG=float(sys.argv[3]) if len(sys.argv)>3 else 6.2
SMALL=BIG*.5;rng=np.random.default_rng(int(sys.argv[4]) if len(sys.argv)>4 else 2)
# Crown outline: a 270-degree arc with rounded lower ends, kept clear of the trunk
crown=Point(0,-40).buffer(147,128).difference(Polygon([(0,-40),(300,260),(-300,260)])).difference(Point(0,-4).buffer(50,64)).buffer(-17).buffer(17,64)
def scatter(r,n,clear,gap,same,leaves):
    """clear: gap to wood, gap: to other-sized dots, same: to equal dots"""
    p=rng.uniform((-155,-195),(155,80),(n,2));p=p[shapely.contains(crown.buffer(-r),shapely.points(p))]
    p=p[shapely.distance(sharp,shapely.points(p))>r+clear]
    for x,y in p:
        if all(math.hypot(x-a,y-b)>r+q+(same if q==r else gap) for a,b,q in leaves):leaves.append((x,y,r))
    return leaves
leaves=scatter(BIG,60000,1.8,0,1.9,[])
nbig=len(leaves);leaves=scatter(SMALL,60000,1.5,1.4,1.8,leaves)
geo=[Point(x,y).buffer(q,64) for x,y,q in leaves]
print(nbig,'large',len(leaves)-nbig,'small; smallest gap to wood %.2f, between dots %.2f'%(min(g.distance(body) for g in geo),min(math.dist(a[:2],b[:2])-a[2]-b[2] for i,a in enumerate(leaves) for b in leaves[:i])))
# Centre the disc on the tree with equal margins left/right and top/bottom
tree=unary_union([body]+geo)
x0,y0,x1,y1=tree.bounds
CX,CY,R=round((x0+x1)/2,1),round((y0+y1)/2,1),round(max(x1-x0,y1-y0)/2+19,1)
print('margins L/R/T/B',*(round(v,1) for v in(x0-CX+R,CX+R-x1,y0-CY+R,CY+R-y1)),'closest to edge',round(R-tree.hausdorff_distance(Point(CX,CY)),1))
def art(c):return f'<path fill="{c}" fill-rule="evenodd" d="{wood_heavy}"/><g fill="{c}">'+''.join('<circle cx="%.2f" cy="%.2f" r="%.2f"/>'%l for l in leaves)+'</g>'
def disc(c):return f'<circle cx="{CX}" cy="{CY}" r="{R}" fill="{c}"/>'
def write(n,b):open(f'{OUT}/{n}.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{CX-R:.1f} {CY-R:.1f} {2*R:.1f} {2*R:.1f}" role="img" aria-label="Trivselmyndigheten">{b}</svg>\n')
write('oak-dots-white',disc(GREEN)+art('#fff'))
write('oak-dots-transparent',f'<mask id="oak" maskUnits="userSpaceOnUse" x="{CX-R:.1f}" y="{CY-R:.1f}" width="{2*R:.1f}" height="{2*R:.1f}">'+disc('#fff')+art('#000')+f'</mask><g mask="url(#oak)">{disc(GREEN)}</g>')
print(len(N),'nodes')

