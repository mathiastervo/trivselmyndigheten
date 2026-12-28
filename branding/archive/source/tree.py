"""Branching tree seal: python3 tree.py OUTDIR [seed] (standard library only)"""
import math,random,sys
OUT=sys.argv[1];SEED=int(sys.argv[2]) if len(sys.argv)>2 else 3
rnd=random.Random(SEED)
GREEN='#24402f';CY,R=-40,165
def bez(a,b,c,d,n):
    return [tuple((1-t)**3*a[i]+3*(1-t)**2*t*b[i]+3*(1-t)*t*t*c[i]+t**3*d[i] for i in(0,1)) for t in(j/n for j in range(n+1))]
def smooth(p):
    s=''
    for i in range(len(p)-1):
        a=p[max(i-1,0)];b=p[i];c=p[i+1];d=p[min(i+2,len(p)-1)]
        s+='C%.1f %.1f %.1f %.1f %.1f %.1f'%(b[0]+(c[0]-a[0])/6,b[1]+(c[1]-a[1])/6,c[0]-(d[0]-b[0])/6,c[1]-(d[1]-b[1])/6,*c)
    return s
wood=[];occ=[];tips=[];twigs=[]
def limb(P,a,Q,b,w0,w1):
    D=math.dist(P,Q)*.4;p=bez(P,(P[0]+D*math.cos(a),P[1]+D*math.sin(a)),(Q[0]-D*math.cos(b),Q[1]-D*math.sin(b)),Q,6)
    L=[];S=[]
    for i,q in enumerate(p):
        u=p[max(i-1,0)];v=p[min(i+1,6)];l=math.dist(u,v) or 1;x,y=-(v[1]-u[1])/l,(v[0]-u[0])/l
        w=(w1+(w0-w1)*(1-i/6)**2)/2;L.append((q[0]+x*w,q[1]+y*w));S.append((q[0]-x*w,q[1]-y*w))
        occ.append((*q,w))
    occ.extend(((u[0]+v[0])/2,(u[1]+v[1])/2,w1/2) for u,v in zip(p,p[1:]))
    S.reverse();r,s=w1/2,w0/2
    wood.append('M%.1f %.1f'%L[0]+smooth(L)+'A%.1f %.1f 0 0 0 %.1f %.1f'%(r,r,*S[0])+smooth(S)+'A%.1f %.1f 0 0 0 %.1f %.1fZ'%(s,s,*L[0]))
    return p
def reach(O,a,rad):  # distance from O to the crown circle in direction a
    dx,dy=math.cos(a),math.sin(a);oy=O[1]-CY;b=oy*dy+O[0]*dx
    return -b+math.sqrt(b*b-(O[0]**2+oy*oy-rad*rad))
def grow(O,P,a,w,lo,hi,lev,levels,rad,width,leafy):
    """Split the sector lo..hi between its children, so branches never cross"""
    if lev:cuts=[lo,lo+(hi-lo)*rnd.uniform(.38,.62),hi]
    else:cuts=[lo,lo+(hi-lo)*rnd.uniform(.31,.37),lo+(hi-lo)*rnd.uniform(.63,.69),hi]
    for s,e in zip(cuts,cuts[1:]):
        m=(s+e)/2+(e-s)*rnd.uniform(-.1,.1);last=lev==len(levels)-1
        if not lev:  # main limbs rise before spreading, the side ones leaving the trunk at different heights
            up=-math.pi/2;m=up+(m-up)*.68;P=(O[0],O[1]+(9 if m<up-.4 else 1 if m>up+.4 else 0))
        d=reach(O,m,rad)*levels[lev]*rnd.uniform(.92,1.04 if not last else 1)
        Q=(O[0]+d*math.cos(m),O[1]+d*math.sin(m))
        chord=math.atan2(Q[1]-P[1],Q[0]-P[0]);b=m+math.remainder(chord-m,2*math.pi)*.5
        w1=width[lev];p=limb(P,a+math.remainder(chord-a,2*math.pi)*(.45 if lev else .3),Q,b,min(w*.85,w1*1.5),w1)
        if leafy and lev>=1:twigs.append(p)
        if last:
            if leafy:tips.append(Q)
        else:grow(O,Q,b,w1,s,e,lev+1,levels,rad,width,leafy)
rd=math.radians
limb((1,74),rd(-95),(0,16),rd(-88),27,17)
grow((0,16),(0,16),rd(-88),17,rd(-194),rd(14),0,[.33,.56,.75,.89,1],138,[10,6.4,4.2,2.8,1.8],True)
for x,y,X,Y,w in((-3,54,-66,86,13),(-3,62,-33,99,12),(1,68,3,103,13),(4,62,36,98,12),(4,54,69,85,13)):  # roots
    a=math.atan2(Y-y,X-x);k=1 if X>0 else -1
    p=limb((x,y),rd(90),(X,Y),a-k*rd(12),w,2)
    q=p[4];limb(q,a,(q[0]+(X-x)*.2+k*3,q[1]+15),rd(80),3.6,1.6)
leaves=[]
def dot(x,y,r,gap=1.3):
    if math.hypot(x,y-CY)+r>R*.93 or any(math.dist((x,y),o[:2])<r+o[2]+gap for o in leaves):return False
    leaves.append((x,y,r));return True
for x,y in tips:
    for r in(5,4.3,3.6,3):
        if dot(x,y,r):break
for _ in range(9000):  # leaves beside the finer twigs, clear of the wood
    p=rnd.choice(twigs);q=rnd.choice(p);a=rnd.uniform(0,2*math.pi);r=rnd.choice((4.4,3.8,3.2,2.6));d=r+rnd.uniform(1.8,5)
    x,y=q[0]+d*math.cos(a),q[1]+d*math.sin(a)
    if all(math.dist((x,y),o[:2])>r+o[2]+.9 for o in occ):dot(x,y,r)
def art(c):return f'<g fill="{c}"><path d="{"".join(wood)}"/>'+''.join('<circle cx="%.1f" cy="%.1f" r="%.1f"/>'%l for l in leaves)+'</g>'
def disc(c):return f'<circle cy="{CY}" r="{R}" fill="{c}"/>'
def write(n,b):open(f'{OUT}/{n}.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{-R} {CY-R} {2*R} {2*R}" role="img" aria-label="Trivselmyndigheten">{b}</svg>\n')
write('tree-seal-white',disc(GREEN)+art('#fff'))
write('tree-seal-transparent',f'<mask id="tree" maskUnits="userSpaceOnUse" x="{-R}" y="{CY-R}" width="{2*R}" height="{2*R}">'+disc('#fff')+art('#000')+f'</mask><g mask="url(#tree)">{disc(GREEN)}</g>')
print(len(wood),'limbs',len(leaves),'leaves')
