"""Render NASA's linear radiance field and Natural Earth raster data.
python -m pip install numpy Pillow OpenEXR
Download and process independently of the web build.
"""
from pathlib import Path
from zipfile import ZipFile
import urllib.request
import numpy as np
from PIL import Image, ImageFilter
import OpenEXR

root = Path('.cache/media')
root.mkdir(parents=True, exist_ok=True)
out = Path('public/maps')
out.mkdir(parents=True, exist_ok=True)

def download(name,url):
    path = root/name
    if not path.exists():
        urllib.request.urlretrieve(url,path)
    return path

def sky():
    path=download('stars.exr','https://svs.gsfc.nasa.gov/vis/a000000/a004800/a004851/starmap_2020_4k.exr')
    p=OpenEXR.File(str(path)).channels()['RGB'].pixels.astype('float32').mean(axis=2)
    t = p**1.36
    rgb = np.array([5,10,19]) + t[:,:,None]*[156,193,225] + p[:,:,None]*[34,56,90]
    img=Image.fromarray(np.uint8(rgb.clip(0,255)))
    img.resize((2560,1280),Image.Resampling.LANCZOS).save(out/'stars.webp',quality=88)
    img.resize((1000,500)).save(root/'sky.png')

def raster(key, name):
    path = download(key+'.zip','https://naturalearth.s3.amazonaws.com/50m_raster/'+name+'.zip')
    with ZipFile(path) as data:
        name = next(x for x in data.namelist() if x.lower().endswith('.tif'))
        with data.open(name) as stream:
            return Image.open(stream).resize((6144,3072),Image.Resampling.LANCZOS)

if __name__=='__main__':
    sky()

def world():
    # Render land and shaded submarine relief in distinct palettes. The red/blue
    # difference lets the globe shader modulate overlays near the coastline.
    data=np.asarray(raster('terrain','NE1_50M_SR_W')).astype(np.float32)
    shade=np.asarray(raster('relief','SR_50M')).astype(np.float32)
    r,g,b=data.transpose(2,0,1)
    sea=np.clip((b-r-35)/33,0,1)
    shelf=np.clip((g-134)/49,0,1)**2.1
    slope=(shade-206)*1.09
    gray=(g-210)*.54+(r-190)*.17
    texture=np.random.default_rng(43).normal(0,3,gray.shape)
    outmap=np.zeros_like(data)
    for i,(base,tint) in enumerate([(15,24),(49,65),(84,70)]):
        water=base+tint*shelf+(g-152)*.31
        land=[158,150,119][i]+slope+gray+(data[:,:,i]-g)*.38
        outmap[:,:,i]=sea*water+(1-sea)*land+texture
    globe=Image.fromarray(np.uint8(outmap.clip(1,255)))
    globe.save(out/'world.webp',quality=83,method=4)
    globe.resize((3072,1536),Image.Resampling.LANCZOS).save(out/'world-small.webp',quality=83)

if __name__=='__main__':
    world()
