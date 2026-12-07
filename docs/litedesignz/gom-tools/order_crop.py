import os,sys
from PIL import Image, ImageOps, ImageStat
src,dst=sys.argv[1],sys.argv[2]
K=4
def longest(v):
    best=(0,0);s=None
    for i,x in enumerate(list(v)+[False]):
        if x and s is None: s=i
        if not x and s is not None:
            if i-s>best[1]-best[0]: best=(s,i)
            s=None
    return best
def ok(st): return st.stddev[0]>14 or st.mean[0]>45
for f in sorted(os.listdir(src)):
    if not f.startswith('Screenshot'): continue
    im=ImageOps.exif_transpose(Image.open(os.path.join(src,f))).convert('RGB')
    g=im.convert('L').resize((im.width//K,im.height//K))
    rows=[ok(ImageStat.Stat(g.crop((0,y,g.width,y+1)))) for y in range(g.height)]
    r0,r1=longest(rows)
    cols=[ok(ImageStat.Stat(g.crop((x,r0,x+1,r1)))) for x in range(g.width)]
    c0,c1=longest(cols)
    box=((c0+1)*K,(r0+1)*K,(c1-1)*K,(r1-1)*K)
    im.crop(box).save(os.path.join(dst,f),quality=95)
    print(f[11:30],box,(box[2]-box[0],box[3]-box[1]))
