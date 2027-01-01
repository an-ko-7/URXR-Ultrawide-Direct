"""Measure the actual projection shader on generated patterns via surfaceless EGL."""
from pathlib import Path
import subprocess as sp
import statistics
import runpy
import numpy as np
from PIL import Image,ImageDraw,ImageFont
root=Path(__file__).resolve().parents[1]
curve=runpy.run_path(str(root/'tools/clarity.py'))
def uv(xx,yy):
    # The mesh starts at its top edge. GL readback starts at the bottom.
    x,y=curve['uv'](xx,H-yy)
    return x,H-y
W,H=2560,1080
source=np.full((H,W),.125,dtype=np.float32)
regions=[]
# Use the inverse of the projected mesh to place equal source patterns.
for name,xc,yc in [('center',1280,540),('left',280,540),('right',2280,540),
                   ('upper left',280,210),('upper right',2280,210),
                   ('lower left',280,870),('lower right',2280,870)]:
    x,y=uv(xc,yc)
    ox,oy=round(x)-190,round(y)-110
    n=8
    img=Image.new('L',(380*n,220*n))
    pen=ImageDraw.Draw(img)
    for i,fs in enumerate((12,14,16,18,20,22,24)):
        font=ImageFont.truetype('/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf',fs*n)
        pen.text((5*n,(28+i*27)*n),'Il1O0  Wide  21:9  Νέα  Ctrl + A  6.7',255,font=font,anchor='ls')
    # Array row zero is the bottom edge in GL.
    hi=.125+.75*np.asarray(img,dtype=np.float32)[::-1]/255
    source[oy:oy+220,ox:ox+380]=hi.reshape(220,n,380,n).mean(axis=(1,3))
    regions.append((name,xc,yc,ox,oy,hi))
# Centered line pairs away from the text blocks.
for y,period in [(200,3),(330,4),(750,6)]:
    source[y-45:y+45,950:1610]=.5+.375*np.cos((np.arange(660)+.5)*2*np.pi/period)
run=sp.run([str(root/'kwin/build/filter-check-gl')],input=source.tobytes(),capture_output=True,timeout=20)
log=run.stderr.decode()
if run.returncode:raise SystemExit(log or 'EGL test failed')
print(log.splitlines()[0])
out=np.frombuffer(run.stdout,dtype=np.float32).reshape(2,H,W)
def bounds(xx,yy):
    x,y=uv(xx,yy)
    ix,iy=np.floor(x-.5).astype(int),np.floor(y-.5).astype(int)
    four=[source[iy+j,ix+i] for i in (0,1) for j in (0,1)]
    return np.minimum.reduce(four),np.maximum.reduce(four)
deltas=[]
for name,xc,yc,ox,oy,hi in regions:
    roi=np.s_[yc-68:yc+68,xc-144:xc+144]
    yy,xx=np.mgrid[roi]
    ref=np.zeros_like(xx,dtype=float)
    # Exact area estimates via 8x8 subsamples of the original glyph coverage.
    for j in range(n):
        for i in range(n):
            x,y=uv(xx+(i+.5)/n,yy+(j+.5)/n)
            ix=np.floor((x-ox)*n).astype(int)
            iy=np.floor((y-oy)*n).astype(int)
            assert ix.min()>=0 and iy.min()>=0 and ix.max()<hi.shape[1] and iy.max()<hi.shape[0]
            ref+=hi[iy,ix]/(n*n)
    err=[np.mean((frame[roi]-ref)**2)**.5 for frame in out]
    lo,up=bounds(xx+.5,yy+.5)
    excess=np.maximum(lo-out[1][roi],out[1][roi]-up)
    delta=100*(1-err[1]/err[0])
    deltas.append(delta)
    print(name,'RMSE',np.round(err,5),'reduction %',round(float(delta),2),'overshoot >1/255',np.count_nonzero(excess>1/255))
    print('max bound excess',float(excess.max()))
    assert np.max(excess)<1/255 and err[1]<err[0]
print('Median text error reduction %',round(float(statistics.median(deltas)),2))
for y,period in [(200,3),(330,4),(750,6)]:
    row=int(540+(y-540)*curve['z'])
    contrast=[np.std(frame[row-15:row+15,1110:1450])*(2**.5)/.375 for frame in out]
    print('Line period',period,'px, relative RMS contrast',np.round(contrast,4))
for i,name in enumerate(('linear','bounded cubic')):
    times=[int(l.split()[-1])/1e6 for l in log.splitlines() if l.startswith('time '+str(i)+' ')]
    print(name,'median draw time in ms',round(statistics.median(times),3),'range',round(min(times),3),round(max(times),3))
