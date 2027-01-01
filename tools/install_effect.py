"""Install a new build alongside the previous effect. Never overwrite a loaded plugin."""
import hashlib
from pathlib import Path
import subprocess as sp
import sys

name='urxrtext.so'
plugin=Path(__file__).resolve().parents[1]/'kwin/build/plugins/kwin/effects/plugins'/name
dest=Path('/usr/lib/x86_64-linux-gnu/qt6/plugins/kwin/effects/plugins')/name
if len(sys.argv)!=2 or not plugin.is_file():
    sys.exit('Build the effect and supply the reviewed SHA256 sum.')
data=plugin.read_bytes()
digest=hashlib.sha256(data).hexdigest()
if digest!=sys.argv[1] or dest.exists() or dest.is_symlink():
    sys.exit('Unexpected build or installed file. No change.')
if ':6.6.7-' not in sp.check_output(['dpkg-query','-W','-f=${Version}','libkwin6'],text=True):
    sys.exit('Requires KWin 6.6.7')
code="""
import sys,os,hashlib
data=sys.stdin.buffer.read(2000000)
if hashlib.sha256(data).hexdigest()!=sys.argv[1]:sys.exit('Wrong build')
dest='/usr/lib/x86_64-linux-gnu/qt6/plugins/kwin/effects/plugins/urxrtext.so'
fd=os.open(dest,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
with os.fdopen(fd,'wb') as f:
    f.write(data)
    f.flush()
    os.fsync(fd)
    os.fchmod(fd,0o644)
"""
sp.run(['/usr/bin/pkexec','--disable-internal-agent','/usr/bin/python3','-ISB','-c',code,digest],input=data,check=True)
if dest.stat().st_uid or dest.stat().st_mode & 0o022 or dest.read_bytes()!=data:
    sys.exit('Installed file verification failed.')
print('Verified effect',digest)
