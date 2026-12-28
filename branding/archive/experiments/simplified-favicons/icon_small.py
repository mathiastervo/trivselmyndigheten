"""Simplified small-size icon: python3 icon_small.py oak-dots-white.svg OUT.svg heart_width gap thicken dot_radius [dot count] (needs shapely)
dot_radius 0 leaves the leaves out"""
import math,re,sys
from shapely.geometry import Point,Polygon
from shapely.ops import unary_union
from shapely.affinity import scale
src=open(sys.argv[1]).read();OUT=sys.argv[2];W,GAP,FAT,DOT=map(float,sys.argv[3:7]);NUM=int(sys.argv[7]) if len(sys.argv)>7 else 14
GREEN,RED='#4f5e1c','#d64545'
wood=Polygon([[float(v) for v in q.split()] for q in re.search(r' d="M([^Z]+)Z',src)[1].split('L')]).buffer(0)
cx,cy,R=map(float,re.search(r'<circle cx="([^"]+)" cy="([^"]+)" r="([^"]+)"',src).groups())
wood=wood.buffer(-1.1).buffer(1.1+FAT)  # drop the hair-thin tips, thicken the rest
HX,HY=-.6,-1.6
a=W/(2*(1+math.sqrt(2)));r=a*math.sqrt(2);y=HY-(r+3*a)/2+r
heart=unary_union([Point(HX-a,y).buffer(r,64),Point(HX+a,y).buffer(r,64),Polygon([(HX-2*a,y+a),(HX+2*a,y+a),(HX,y+3*a)]),Polygon([(HX-2*a,y+a),(HX,y-a),(HX+2*a,y+a)])])
dots=[]
if DOT:
    ring=R-DOT-13
    for i in range(NUM):
        t=math.radians(135+270*i/(NUM-1));dots.append(Point(cx+ring*math.cos(t),cy+ring*math.sin(t)).buffer(DOT,64))
    inner=Point(cx,cy).buffer(ring-DOT-GAP,128)
    wood=wood.intersection(unary_union([inner,Polygon([(cx,cy),(cx-400,cy+420),(cx+400,cy+420)])]))
tree=wood.difference(heart.buffer(GAP,join_style='mitre',mitre_limit=5))
tree=unary_union([g for g in getattr(tree,'geoms',[tree]) if g.area>60]+dots)
if not DOT:  # no leaves: crop the circle in around the tree
    import shapely
    b=shapely.minimum_bounding_circle(tree);cx,cy=round(b.centroid.x,1),round(b.centroid.y,1);R=round(shapely.minimum_bounding_radius(tree)*1.1,1)
path=lambda g:''.join('M'+'L'.join('%.1f %.1f'%c for c in q.simplify(.1).coords[:-1])+'Z' for p in getattr(g,'geoms',[g]) for q in(p.exterior,*p.interiors))
open(OUT,'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{cx-R:.1f} {cy-R:.1f} {2*R:.1f} {2*R:.1f}"><circle cx="{cx}" cy="{cy}" r="{R}" fill="{GREEN}"/><path fill="#fff" fill-rule="evenodd" d="{path(tree)}"/><path fill="{RED}" d="{path(heart)}"/></svg>\n')
