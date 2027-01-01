"""Install a reviewed, self-contained helper. Does not arm the override."""
import hashlib
from pathlib import Path
import subprocess as sp

TARGET = Path('/usr/local/libexec/urxr-wide-adaptive')
INSTALL = """
import os,hashlib,sys
data=sys.stdin.buffer.read(64000)
if hashlib.sha256(data).hexdigest()!=sys.argv[1]:
    sys.exit('Helper integrity check failed')
dst='/usr/local/libexec/urxr-wide-adaptive'
fd=os.open(dst,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
with os.fdopen(fd,'wb') as f:
    f.write(data)
    f.flush()
    os.fsync(fd)
    os.fchmod(fd,0o755)
"""
if __name__ == '__main__':
    data=sp.check_output(['/usr/bin/python3','-ISB',str(Path(__file__).with_name('build_helper.py'))])
    compile(data,'helper','exec')
    if not TARGET.exists():
        sp.run(['/usr/bin/pkexec','--disable-internal-agent','/usr/bin/python3','-ISB','-c',INSTALL,
                hashlib.sha256(data).hexdigest()],input=data,check=True)
    if TARGET.is_symlink() or TARGET.stat().st_uid or TARGET.stat().st_mode & 0o022 or TARGET.read_bytes()!=data:
        sys.exit('Existing helper differs. Review before changing any installed file.')
    print('Verified system helper, no display change.')
