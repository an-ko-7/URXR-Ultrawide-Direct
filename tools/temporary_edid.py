#!/usr/bin/env python3
"""Advanced, opt-in. Runtime override only. Validate one active URXR for one reconnect."""
from pathlib import Path
import os,sys,subprocess as sp,time,runpy,secrets,fcntl
# Read trusted standard library only. Review both this file and timing.py before elevation.
timing=runpy.run_path(str(Path(__file__).resolve().with_name("timing.py")))
require=timing['require']
param=Path('/sys/module/drm/parameters/edid_firmware')
# Executed from memory by the independent system timer. No user-writable cleanup script.
CLEANUP=r"""
from pathlib import Path
import sys,hashlib,re
name,digest,connector=sys.argv[1:]
if not re.fullmatch(r'DP-[1-9][0-9]*',connector):sys.exit('invalid connector')
if not re.fullmatch(r'urxr-vic90-[a-f0-9]{16}\.bin',name):sys.exit("unexpected filename")
param=Path('/sys/module/drm/parameters/edid_firmware')
fw=Path('/usr/lib/firmware')/name
value=connector+':'+name
if param.read_text().strip()==value:
    param.write_bytes(b'\0')
if param.read_text().strip()==value:sys.exit("could not clear parameter")
if fw.exists() and not fw.is_symlink() and hashlib.sha256(fw.read_bytes()).hexdigest()==digest:
    fw.unlink()
if fw.exists():sys.exit("review the temporary file manually")
print("Trial assignment and temporary file absent")
"""
def prepare():
    import re
    root=Path('/sys/class/drm')
    ports=[p for p in root.glob('card*-*') if (p/'status').is_file()
           and (p/'status').read_text().strip()=='connected'
           and not p.name.endswith('-eDP-1')]
    require(len(ports)==1,'Connect only the URXR and laptop panel')
    port=ports[0]
    require(re.fullmatch(r'card[0-9]+-DP-[1-9][0-9]*',port.name),'Use direct DisplayPort')
    card,connector=port.name.split('-',1)
    require(len(list(root.glob('card*-'+connector)))==1,'Ambiguous display port')
    require((root/card/'device/driver').resolve().name=='amdgpu','Expected AMD display driver')
    require((port/'enabled').read_text().strip()=='enabled','Enable the glasses first')
    require(not param.read_text().strip(),"An override is already active. Leave it alone.")
    return port,timing['patch']((port/'edid').read_bytes())

def arm():
    import hashlib
    require(os.geteuid()==0,'Administrator access required only for --arm-once')
    lock=os.open('/run/urxr-wide-arm.lock',os.O_CREAT|os.O_RDWR|os.O_NOFOLLOW,0o600)
    fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    port,target=prepare()
    connector=port.name.split('-',1)[1]
    name='urxr-vic90-'+secrets.token_hex(8)+'.bin'
    firmware=Path('/usr/lib/firmware')/name
    value=connector+':'+name
    args=['/usr/bin/python3','-I','-S','-c',CLEANUP,name,hashlib.sha256(target).hexdigest(),connector]
    unit=name[:-4]
    sp.run(['/usr/bin/systemd-run','--quiet','--collect','--unit='+unit,'--on-active=110s',
            '--timer-property=AccuracySec=1s',*args],check=True,timeout=6)
    sp.run(['/usr/bin/systemctl','is-active',unit+'.timer'],check=True,timeout=4)
    os.umask(0o077)
    try:
        with firmware.open('xb') as f:f.write(target)
        require(prepare()==(port,target),'Setup changed. Stop.')
        param.write_bytes(value.encode())
        require(param.read_text().strip()==value,'Assignment failed')
        print('Reconnect only these glasses to '+connector+' within 90 seconds.',flush=True)
        end=time.monotonic()+90
        while time.monotonic()<end:
            require(param.read_text().strip()==value,"Override changed externally")
            try:current=(port/'edid').read_bytes()
            except OSError:current=None
            if current==target:
                print('Patched EDID observed. Check the mode list after cleanup.',flush=True)
                time.sleep(1)
                return
            if current and current!=target:
                require(timing['patch'](current)==target,'Display changed during setup')
            time.sleep(.25)
        raise ValueError('Reconnect timed out')
    finally:
        sp.run(args,check=True,timeout=5)
        sp.run(['/usr/bin/systemctl','stop',unit+'.timer'],timeout=4,check=False)
if __name__=='__main__':
    try:
        if sys.argv[1:]==['--arm-once']:arm()
        elif sys.argv[1:]==['--check']:
            prepare()
            print("Matched. No changes.")
        else:print("Read README.md. --check is read-only. --arm-once temporarily changes the port EDID.")
    except (ValueError,OSError) as exc:sys.exit(str(exc))
