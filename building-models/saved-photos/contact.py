"""Contact sheets of the prepared rows, 12 to a page: PY contact.py ROWS.json  -> OC_BATCH/contact0.jpg ..."""
import json, sys
from PIL import Image, ImageOps, ImageDraw
from concurrent.futures import ThreadPoolExecutor
from common import B, K
R={r['row']:r for r in json.load(open(B/'match.json'))}
rows=[r for r in json.load(open(sys.argv[1])) if (K/f'work/{r}/facts.json').exists()]
def tile(r):
    w=K/f'work/{r}'; n=len(json.load(open(w/'facts.json'))['photos']); T=Image.new('RGB',(640,500),'white')
    im=ImageOps.exif_transpose(Image.open(w/'photo-0-full.jpg')).convert('RGB'); im.thumbnail((636,476)); T.paste(im,(0,20))
    ImageDraw.Draw(T).text((4,4),f"{r} {R[r]['addr']} {R[r]['sqft']} sq ft, peak {R[r]['peak']}, {n} photo(s)",fill='red'); return T
with ThreadPoolExecutor(6) as e: ts=list(e.map(tile,rows))
for i in range(0,len(ts),12):
    o=Image.new('RGB',(2560,1500),'white')
    for j,t in enumerate(ts[i:i+12]): o.paste(t,(j%4*640,j//4*500))
    o.save(B/f'contact{i//12}.jpg',quality=85)
print(len(ts),'photos')
