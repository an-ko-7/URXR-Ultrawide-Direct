"""Offline text simulation. Requires NumPy, Pillow and Noto Sans. No desktop access.
Compare the existing linear filter and the mathematical equivalent of
the bounded cubic shader against 6x6 subpixel coverage of a 12x source.
Synthetic coverage only. Does not model optics, gamma, hinting or head motion.
"""
import numpy as np
from math import sin, asin,cos,radians
b=radians(35); a=b-asin(sin(b)/3)
z=1-1.5*(1-cos(a))
u=np.linspace(0,1,513); theta=(2*u-1)*a
s=z/(1-1.5*(1-np.cos(theta)))
x=(.5+.5*np.sin(theta)*s/a)*2560
print("center scale",z, "center height",1080*z, "visible width",x[-1]-x[0])
def uv(xx,yy):
    i=np.searchsorted(x,xx)-1
    r=(xx-x[i])/(x[i+1]-x[i]); height=(1-r)*s[i]+r*s[i+1]
    # mesh triangle strip top-left bottom-left top-right bottom-right. normalized vertical distance
    f=(yy-540)/1080+height*.5
    v=np.where(f<=(1-r)*s[i],f/s[i],1-(height-f)/s[i+1])
    return ((i+r)*5,v*1080)
from PIL import Image,ImageDraw,ImageFont
def text(n,fs):
    img=Image.new("L",(420*n,180*n))
    font=ImageFont.truetype('/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf',fs*n)
    d=ImageDraw.Draw(img)
    for i,words in enumerate(("URXR  Wide   21:9   60 Hz  1080p", "Il1  0O  8B   Geometry  αβγ  x += 2", "The screen is sharp. Fine detail.", "KDE • Νέα καρτέλα    123 × 456", "fontSize = 14    Ctrl + Shift + A", "Horizontal / vertical 01:23.456", "Glasses   screen clarity   1234")):
        d.text((n*8,n*(25+23*i)),words,255,font=font,anchor='ls')
    return np.asarray(img,dtype=np.float32)/255
def ip(img,axes,scale,cubic=0):
    def w(coord,origin):
        t=(coord-origin)*scale-.5
        i=np.floor(t).astype(int);r=t-i
        f=cubic*r*(1-r)*.5
        if not cubic:return [(i,1-r),(i+1,r)]
        return [(i-1,-f*(1-r)),(i,1-r+f*(2-3*r)),(i+1,r+f*(3*r-1)),(i+2,-f*r)]
    xs,ys=w(axes[0],1070),w(axes[1],450)
    q=sum(img[j,i]*xw*yw for i,xw in xs for j,yw in ys)
    if not cubic:return q
    neighborhood=[img[j,i] for i,_ in xs[1:3] for j,_ in ys[1:3]]
    return np.clip(q,np.minimum.reduce(neighborhood),np.maximum.reduce(neighborhood))
def av(src,n):
    k=12//n
    return src.reshape(180*n,k,420*n,k).mean(axis=(1,3))
if __name__=='__main__':
    xx,yy=np.meshgrid(np.arange(1110,1450)+.5,np.arange(476,604)+.5)
    axes=uv(xx,yy)
    hi=[uv(xx+j,yy+k) for j in (np.arange(6)+.5)/6-.5 for k in (np.arange(6)+.5)/6-.5]
    for fs in (12,14,16,18,20):
        tmp=text(12,fs)
        ref=np.mean([ip(tmp,t,12) for t in hi],axis=0)
        orig=av(tmp,1)
        errors=[np.mean((ref-ip(orig,axes,1,k))**2)**.5 for k in (0,1)]
        print(fs,'px, RMS linear and bounded cubic', np.round(errors,5),'reduction %', round(float(100*(1-errors[1]/errors[0])),2))
        assert errors[1]<errors[0]
