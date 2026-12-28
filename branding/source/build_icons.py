"""Build the Trivselmyndigheten icon set: python3 build_icons.py BRANDING_DIR (needs pillow and Google Chrome)"""
import math,re,subprocess,sys,tempfile,os
from PIL import Image
B=os.path.abspath(sys.argv[1]);I=B+'/icons';tmp=tempfile.mkdtemp()
def render(svg,size=1024):
    open(tmp+'/i.svg','w').write(svg);open(tmp+'/r.html','w').write(f'<body style="margin:0;background:transparent"><img src="i.svg" width={size} height={size} style="display:block">')
    subprocess.run(['/Applications/Google Chrome.app/Contents/MacOS/Google Chrome','--headless',f'--user-data-dir={tmp}/prof','--allow-file-access-from-files','--default-background-color=00000000',f'--window-size={size},{size}',f'--screenshot={tmp}/r.png',f'file://{tmp}/r.html'],capture_output=True,check=True)
    return Image.open(tmp+'/r.png').convert('RGBA').crop((0,0,size,size))
small=lambda im,n:im.resize((n,n),Image.LANCZOS)
logo=open(B+'/oak-heart-hub-red.svg').read()
cx,cy,R=map(float,re.search(r'<circle cx="([^"]+)" cy="([^"]+)" r="([^"]+)"',logo).groups())
def square(zoom):
    """Full-bleed green square; zoom is the logo's size relative to the canvas"""
    r=R/zoom;s=re.sub(r'viewBox="[^"]+"',f'viewBox="{cx-r:.1f} {cy-r:.1f} {2*r:.1f} {2*r:.1f}"',logo,count=1)
    return re.sub(r'<circle cx="[^"]+" cy="[^"]+" r="[^"]+" fill="#4f5e1c"/>',f'<rect x="{cx-r:.1f}" y="{cy-r:.1f}" width="{2*r:.1f}" height="{2*r:.1f}" fill="#4f5e1c"/>',s,count=1)
def rounded(zoom,corner=.225):
    """Square with rounded corners and transparent outside"""
    r=R/zoom;return re.sub(r'(<rect [^>]*)fill=',lambda m:f'{m[1]}rx="{2*r*corner:.1f}" fill=',square(zoom),count=1)
# Main icon: the full logo on a rounded green square
open(I+'/favicon.svg','w').write(rounded(1.06));main=render(rounded(1))
for n in(192,512):small(main,n).save(f'{I}/icon-{n}.png')
main.save(I+'/icon-1024.png')
fav=render(rounded(1.06))
small(fav,48).save(I+'/favicon.ico',sizes=[(16,16),(32,32),(48,48)],append_images=[small(fav,16),small(fav,32)])
# Platforms that apply their own corners get a full-bleed square
full=render(square(1))
small(full,180).convert('RGB').save(I+'/apple-touch-icon.png');full.convert('RGB').save(I+'/app-icon-square-1024.png')
small(render(square(.88)),512).convert('RGB').save(I+'/icon-maskable-512.png')
render(logo).save(I+'/icon-round-1024.png')
