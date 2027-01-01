"""Generate one auditable, self-contained privileged helper on stdout."""
from pathlib import Path
root = Path(__file__).resolve().parent
timing = (root/'timing.py').read_text()
arm = (root/'temporary_edid.py').read_text()
print('#!/usr/bin/python3 -ISB')
print('from pathlib import Path')
print('import os,sys,subprocess as sp,time,secrets,fcntl')
print(timing[timing.index('ORIGINAL ='):timing.index('def describe(')])
print(arm[arm.index('param=Path('):].replace("timing['patch']", 'patch'), end='')
