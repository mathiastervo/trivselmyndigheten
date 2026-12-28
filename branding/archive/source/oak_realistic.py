"""Realistic oak seal: python3 oak_realistic.py OUTDIR [seed] [leaf density] (standard library only)"""
import math,random,sys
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
# Space colonisation: twigs grow towards free points in the foliage
att=[]
while len(att)<1500:
    q=(rnd.uniform(-145,145),rnd.uniform(-165,5))
    if inside(*q):att.append(q)
for _ in range(70):
    pull={}
    for a in att:
        i=min((i for i in range(len(N)) if N[i][1]<8),key=lambda i:math.dist(N[i],a));d=math.dist(N[i],a)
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
    y=N[i][1];t=min(1,max(0,(y+42)/64));t=t*t*(3-2*t);rad[i]+=(16.5+max(0,y-20)**2*.0025-rad[i])*t
def smooth(p):
    s=''
    for i in range(len(p)-1):
        a=p[max(i-1,0)];b=p[i];c=p[i+1];d=p[min(i+2,len(p)-1)]
        s+='C%.1f %.1f %.1f %.1f %.1f %.1f'%(b[0]+(c[0]-a[0])/6,b[1]+(c[1]-a[1])/6,c[0]-(d[0]-b[0])/6,c[1]-(d[1]-b[1])/6,*c)
    return s
wood=[]
def ribbon(p,w):
    L=[];M=[]
    for i,q in enumerate(p):
        u=p[max(i-1,0)];v=p[min(i+1,len(p)-1)];l=math.dist(u,v) or 1;x,y=-(v[1]-u[1])/l*w[i],(v[0]-u[0])/l*w[i]
        L.append((q[0]+x,q[1]+y));M.append((q[0]-x,q[1]-y))
    M.reverse()
    wood.append('M%.1f %.1f'%L[0]+smooth(L)+'A%.1f %.1f 0 0 0 %.1f %.1f'%(w[-1],w[-1],*M[0])+smooth(M)+'A%.1f %.1f 0 0 0 %.1f %.1fZ'%(w[0],w[0],*L[0]))
drawn=set()
def chain(i,start=None):
    c=[i] if start is None else [start,i]
    while kids[c[-1]]:
        k=sorted(kids[c[-1]],key=lambda k:-rad[k]);prev=c[-1];c.append(k[0])
        for o in k[1:]:chain(o,prev)
    if start is not None and len(c)<6:return  # skip stubs, which read as thorns
    drawn.update(c)
    w=[rad[j] for j in c]
    if start is not None and rad[start]>9:w=[v*(1+.7*math.exp(-j/5)) for j,v in enumerate(w)]  # limb collar
    if start is not None:w[0]=min(w[0],w[1]*1.08)
    w=[(w[max(j-1,0)]+w[j]+w[min(j+1,len(w)-1)])/3 for j in range(len(w))]
    p=[N[j] for j in c]
    for _ in range(2):
        p=[p[0]]+[tuple((p[j-1][k]+2*p[j][k]+p[j+1][k])/4 for k in(0,1)) for j in range(1,len(p)-1)]+[p[-1]]
        w=[(w[max(j-1,0)]+2*w[j]+w[min(j+1,len(w)-1)])/4 for j in range(len(w))]
    ribbon(p,w)
chain(0)
ROOTS=[([(-2,26),(-7,52),(-21,70),(-41,75),(-58,83),(-80,86)],14,1),([(-39,75),(-52,86),(-68,95)],4,.8),([(-5,50),(-13,72),(-28,85),(-39,100)],10,1),([(-25,83),(-24,94),(-29,105)],3,.8),
 ([(1,54),(-1,78),(5,92),(2,109)],10,1),([(5,48),(12,70),(24,82),(31,96),(45,104)],10,1),([(3,26),(8,52),(24,69),(43,73),(64,83),(88,84)],14,1),([(45,74),(57,86),(71,93)],4,.8)]
for p,a,b in ROOTS:
    s=spline(p,5);n=len(s)-1;ribbon(s,[b+(a-b)*(1-i/n)**1.3 for i in range(n+1)])
# Leaves: small dots clustered on the twigs, with a few sky holes, leaving the heavier limbs visible
occ=[(N[i],rad[i]) for i in range(len(N)) if rad[i]>1.3]
twig=[N[i] for i in range(len(N)) if i in drawn and rad[i]<1.6 and inside(*N[i],1.05)]
holes=[(*rnd.choice(twig),rnd.uniform(3,6.5)) for _ in range(16)]
D=float(sys.argv[3]) if len(sys.argv)>3 else 1.5  # leaf density
grid={};leaves=[]
for r0,tries in((3.1,int(1500*D)),(2.4,int(1500*D)),(1.7,int(1300*D))):
    for _ in range(tries):
        r=r0*rnd.uniform(.85,1.12);q=rnd.choice(twig);x,y=rnd.gauss(q[0],4.6),rnd.gauss(q[1],4.2)
        if math.hypot(x,y-CY)+r>R*.925 or any(math.dist((x,y),h[:2])<h[2] for h in holes):continue
        g=(int(x//6),int(y//6));near=[o for i in(-1,0,1) for j in(-1,0,1) for o in grid.get((g[0]+i,g[1]+j),())]
        if all(math.dist((x,y),o[:2])>r+o[2]+1 for o in near) and all(math.dist((x,y),q)>r+w+.55 for q,w in occ):
            leaves.append((x,y,r));grid.setdefault(g,[]).append((x,y,r))
def dot(x,y,r):return 'M%.2f %.2fa%.2f %.2f 0 1 0 %.2f 0a%.2f %.2f 0 1 0 %.2f 0'%(x-r,y,r,r,2*r,r,r,-2*r)
def art(c):return f'<path fill="{c}" d="{"".join(wood)}"/><path fill="{c}" d="{"".join(dot(*l) for l in leaves)}"/>'
def disc(c):return f'<circle cy="{CY}" r="{R}" fill="{c}"/>'
def write(n,b):open(f'{OUT}/{n}.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{-R} {CY-R} {2*R} {2*R}" role="img" aria-label="Trivselmyndigheten">{b}</svg>\n')
write('oak-realistic-white',disc(GREEN)+art('#fff'))
write('oak-realistic-transparent',f'<mask id="oak" maskUnits="userSpaceOnUse" x="{-R}" y="{CY-R}" width="{2*R}" height="{2*R}">'+disc('#fff')+art('#000')+f'</mask><g mask="url(#oak)">{disc(GREEN)}</g>')
print(len(N),'nodes',len(leaves),'leaves')
