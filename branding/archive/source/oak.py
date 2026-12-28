"""Oak seal: python3 oak.py OUTDIR [seed] (standard library only)"""
import math,random,sys
OUT=sys.argv[1];SEED=int(sys.argv[2]) if len(sys.argv)>2 else 1
rnd=random.Random(SEED);GREEN='#24402f';CY,R=-40,165
# Foliage masses (x, y, rx, ry); the gaps between them show the limbs
LOBES=[(-8,-141,39,22),(-66,-119,35,23),(54,-123,37,23),(-109,-77,28,24),(103,-83,30,24),(-116,-31,25,18),(116,-33,25,18),
       (-62,-68,26,20),(53,-72,27,20),(-4,-94,27,18),(-76,-14,24,13),(77,-13,24,13)]
inside=lambda x,y,k=1:any(((x-a)/(c*k))**2+((y-b)/(d*k))**2<1 for a,b,c,d in LOBES)
# Main limbs: hand-placed, crooked, each starting on an earlier one
LIMBS=[[(0,64),(1,46),(0,24),(-4,-4),(5,-28),(-4,-54),(3,-84),(-8,-110),(-6,-134)],
 [(0,30),(-20,9),(-45,5),(-68,-9),(-96,-13),(-113,-29)],
 [(1,24),(22,5),(43,1),(66,-9),(90,-13),(113,-31)],
 [(-20,9),(-31,-15),(-53,-31),(-61,-58),(-85,-70),(-105,-78)],
 [(-2,-10),(18,-29),(33,-46),(53,-58),(75,-75),(100,-83)],
 [(-4,-54),(-25,-73),(-38,-96),(-64,-116)],
 [(33,-46),(34,-74),(48,-96),(54,-120)]]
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
while len(att)<900:
    q=(rnd.uniform(-145,145),rnd.uniform(-165,5))
    if inside(*q):att.append(q)
for _ in range(70):
    pull={}
    for a in att:
        i=min((i for i in range(len(N)) if N[i][1]<8),key=lambda i:math.dist(N[i],a));d=math.dist(N[i],a)
        if d<45:v=pull.setdefault(i,[0,0]);v[0]+=(a[0]-N[i][0])/d;v[1]+=(a[1]-N[i][1])/d
    new=[]
    for i,v in pull.items():
        a=math.atan2(v[1],v[0])+rnd.uniform(-.45,.45);q=(N[i][0]+3.6*math.cos(a),N[i][1]+3.6*math.sin(a))
        if all(math.dist(q,n)>2.2 for n in N):new.append(node(q,i))
    if not new:break
    att=[a for a in att if all(math.dist(a,N[i])>6.5 for i in new)]
kids=[[] for _ in N]
for i,p in enumerate(par):
    if p>=0:kids[p].append(i)
E=1.85;rad=[0]*len(N)
for i in reversed(range(len(N))):rad[i]=max(.55,sum(rad[k]**E for k in kids[i])**(1/E))
S=17/rad[14];rad=[.55+(r-.55)*S for r in rad]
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
def chain(i,start=None):
    c=[i] if start is None else [start,i]
    while kids[c[-1]]:
        k=sorted(kids[c[-1]],key=lambda k:-rad[k]);prev=c[-1];c.append(k[0])
        for o in k[1:]:chain(o,prev)
    w=[rad[j] for j in c]
    if start is not None:w[0]=min(w[0],w[1]*1.08)
    w=[(w[max(j-1,0)]+w[j]+w[min(j+1,len(w)-1)])/3 for j in range(len(w))]
    ribbon([N[j] for j in c],w)
chain(0)
ROOTS=[([(-7,50),(-15,66),(-33,77),(-55,79),(-82,87)],12,1.6),([(-36,77),(-50,87),(-60,97)],4.5,1.2),([(-5,58),(-13,78),(-26,90),(-34,104)],11,1.5),
 ([(2,60),(1,84),(6,97),(3,110)],11,1.5),([(6,58),(15,78),(29,88),(40,102)],11,1.5),([(8,50),(17,66),(36,75),(58,80),(86,85)],12,1.6),([(40,76),(55,87),(68,95)],4.5,1.2)]
for p,a,b in ROOTS:
    s=spline(p,5);n=len(s)-1;ribbon(s,[b+(a-b)*(1-i/n)**1.3 for i in range(n+1)])
# Leaves: tightly packed dots in the foliage, clear of all but the finest twigs
occ=[(N[i],rad[i]) for i in range(len(N)) if rad[i]>1.5]
leaves=[]
for r0,tries in((5,5000),(4.1,12000),(3.2,24000),(2.4,36000),(1.8,30000)):
    for _ in range(tries):
        r=r0*rnd.uniform(.88,1.08);x,y=rnd.uniform(-150,150),rnd.uniform(-170,8)
        if inside(x,y,1.1) and math.hypot(x,y-CY)+r<R*.92 and all(math.dist((x,y),o[:2])>r+o[2]+.65 for o in leaves) and all(math.dist((x,y),q)>r+w+.7 for q,w in occ):leaves.append((x,y,r))
BARK=[[(-7,66),(-6,48),(-9,32)],[(0,72),(2,52),(-1,38)],[(8,64),(7,46),(9,30)],[(-1,30),(1,14),(-2,2)],[(4,26),(5,18),(5,10)]]
def art(c,cut):
    b=''
    for p in BARK:
        n=len(wood);s=spline(p,4);m=len(s)-1;ribbon(s,[.15+.75*math.sin(math.pi*i/m) for i in range(m+1)]);b+=wood.pop()
    return f'<g fill="{c}"><path d="{"".join(wood)}"/>'+''.join('<circle cx="%.1f" cy="%.1f" r="%.1f"/>'%l for l in leaves)+f'</g><path fill="{cut}" d="{b}"/>'
def disc(c):return f'<circle cy="{CY}" r="{R}" fill="{c}"/>'
def write(n,b):open(f'{OUT}/{n}.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{-R} {CY-R} {2*R} {2*R}" role="img" aria-label="Trivselmyndigheten">{b}</svg>\n')
write('oak-seal-white',disc(GREEN)+art('#fff',GREEN))
write('oak-seal-transparent',f'<mask id="oak" maskUnits="userSpaceOnUse" x="{-R}" y="{CY-R}" width="{2*R}" height="{2*R}">'+disc('#fff')+art('#000','#fff')+f'</mask><g mask="url(#oak)">{disc(GREEN)}</g>')
print(len(N),'nodes',len(leaves),'leaves')
