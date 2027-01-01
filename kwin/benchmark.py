"""Private virtual session only. No desktop capture or interaction."""
import os,sys,subprocess as sp,time,statistics as stats
from pathlib import Path
if not (os.environ.get('XDG_RUNTIME_DIR','').startswith('/tmp/urxr-lab.') and os.environ.get('WAYLAND_DISPLAY')=='urxr-test' and os.environ.get('URXR_ISOLATED_TEST')=='1'):
    sys.exit('Only run via virtual-bench.sh in the isolated lab')
def panel():
    from PyQt6.QtWidgets import QApplication,QWidget
    from PyQt6.QtGui import QPainter,QColor
    from PyQt6.QtCore import QTimer
    app=QApplication(['test','-platform','wayland'])
    path=Path(os.environ['XDG_RUNTIME_DIR'])/'moving'
    class Scene(QWidget):
        count=0
        def paintEvent(self,e):
            p=QPainter(self)
            try:
                p.fillRect(self.rect(),QColor('#244459'))
                p.fillRect(0,0,self.width(),60,QColor('#40f2aa'))
                p.fillRect(0,self.height()-60,self.width(),60,QColor('#ff3060'))
                for x in range(0,self.width(),240):
                    for y in range(90,self.height()-60,100):
                        p.drawText(x+8,y,'Desktop text 12345 • ABC')
                p.fillRect(self.count*5%self.width(),240,125,150,QColor('#ffd506'))
            finally:p.end()
        def tick(self):
            if path.exists():
                self.count+=1
                self.update()
    w=Scene()
    w.showFullScreen()
    timer=QTimer()
    timer.timeout.connect(w.tick)
    timer.start(16)
    app.exec()
def cmd(*args):
    return sp.check_output(['busctl','--user','call','org.kde.KWin','/Effects','org.kde.kwin.Effects',*args],text=True,timeout=2).strip()
def measure():
    pid=sys.argv[1]
    if int(pid)<=1:sys.exit('Bad test PID')
    base=Path('/sys/class/drm/card1/device')
    power=next((base/'hwmon').glob('*/power1_average'))
    def cpu():
        return sum(map(int,Path('/proc',pid,'stat').read_text().split()[13:15]))/os.sysconf('SC_CLK_TCK')
    def info():return cmd('debug','ss','urxrtext','stats')
    path=Path(os.environ['XDG_RUNTIME_DIR'])/'moving'
    for mode in ('flat','curve','flat'):
        if mode=='curve':
            if cmd('loadEffect','s','urxrtext')!='b true':raise RuntimeError('Load failed')
        elif cmd('isEffectLoaded','s','urxrtext')=='b true':
            cmd('unloadEffect','s','urxrtext')
        for action in ('idle','moving'):
            if action=='moving':path.touch()
            elif path.exists():path.unlink()
            time.sleep(1.0)
            start=info()
            t0=time.monotonic();c0=cpu()
            gpu=[];pw=[]
            for n in range(36):
                gpu.append(float((base/'gpu_busy_percent').read_text()))
                pw.append(float(power.read_text())/1e6)
                time.sleep(.1)
            use=100*(cpu()-c0)/(time.monotonic()-t0)
            print(mode,action,'KWin %core',round(use,1),'GPU %busy',round(stats.mean(gpu),1),'APU W',round(stats.mean(pw),2),start,info(),flush=True)
if sys.argv[1]=='panel':panel()
else:measure()
