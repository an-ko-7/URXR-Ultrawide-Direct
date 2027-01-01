#!/usr/bin/env python3
"""Load an already installed effect for 15 seconds only. No mode setting."""
import subprocess as sp, sys, time, uuid

BUS=['/usr/bin/busctl','--user','call','org.kde.KWin','/Effects','org.kde.kwin.Effects']
def run(*a):return sp.check_output(a,text=True,timeout=3).strip()
def effect(action):return run(*BUS,action,'s','urxrtext')
def report():return run(*BUS,'debug','ss','urxrtext','stats')
def main():
    if sys.argv[1:]!=['--trial']:
        print('Run with --trial on a compatible wide output after reviewing the effect.')
        return
    if effect('isEffectLoaded')!='b false' or effect('isEffectSupported')!='b true':
        sys.exit("Need a supported, installed, unloaded KWin effect")
    unit='urxr-flat-'+uuid.uuid4().hex[:8]
    run('systemd-run','--user','--quiet','--collect','--on-active=15s','--timer-property=AccuracySec=50ms',
        '--unit='+unit,*BUS,'unloadEffect','s','urxrtext')
    if run('systemctl','--user','is-active',unit+'.timer')!='active':
        sys.exit("No rollback timer")
    try:
        if effect('loadEffect')!='b true':sys.exit("Load refused")
        for _ in range(14):
            time.sleep(1)
            state=report()
            print(state,flush=True)
            if 'active=1 pointer=1' not in state:break
    finally:
        if effect('isEffectLoaded')=='b true':effect('unloadEffect')
        if effect('isEffectLoaded')!='b false':sys.exit("Check effect manually")
        print('Unloaded. Wait until the 15 s timer has expired before enabling again.')
if __name__=='__main__':main()
