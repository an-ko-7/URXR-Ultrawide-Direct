"""Measure offscreen rendering on the synthetic test display only."""
import os,subprocess as sp,sys,time
from pathlib import Path
if not (os.environ.get('XDG_RUNTIME_DIR','').startswith('/tmp/urxr-lab.') and os.environ.get('WAYLAND_DISPLAY')=='urxr-test' and os.environ.get('URXR_ISOLATED_TEST')=='1'):
    sys.exit('Use the isolated virtual test.')
from PIL import Image,ImageChops
def call(*args):
    return sp.check_output(['busctl','--user','call','org.kde.KWin','/Effects','org.kde.kwin.Effects',*args],text=True,timeout=3).strip()
def shot(name):
    file=Path(os.environ['XDG_RUNTIME_DIR'])/(name+'.png')
    sp.run(['/usr/bin/spectacle','-b','-n','-f','-o',str(file)],env=dict(os.environ,QT_QPA_PLATFORM='wayland'),check=True,timeout=10)
    with Image.open(file) as im:return im.convert('RGB')
baseline=shot('flat')
assert call('loadEffect','s','urxrtext')=='b true'
time.sleep(1)
print(call('debug','ss','urxrtext','stats'))
result=shot('projected')
time.sleep(.35)
status=call('debug','ss','urxrtext','stats')
print(status)
print('size',result.size,'sample',result.getpixel((1280,12)),'diff',ImageChops.difference(baseline,result).getbbox())
assert 'filter=cubic' in status and 'active=1 pointer=1' in status and 'captures=0' not in status and 'frames=0 ' not in status
assert result.size==baseline.size==(2560,1080)
assert result.getpixel((1280,12))[1]>150
assert not ImageChops.difference(baseline,result).getbbox()
call('unloadEffect','s','urxrtext')
print('Flat capture matches original pixel for pixel.')
