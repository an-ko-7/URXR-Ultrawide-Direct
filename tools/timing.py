#!/usr/bin/env python3
"""Read-only unless an explicit output file is requested. No serials in stdout."""
from pathlib import Path
import argparse, math, sys

ORIGINAL = bytes.fromhex("0357801871382d40582c4500c06c0000001e")
WIDE = bytes.fromhex("584d00b8a1381440f82c450040846300001e")
PREFERRED = bytes.fromhex("a89300f0a0a03c5050504a0400901000001e")
FALLBACK = bytes.fromhex("023a801871382d40582c4500c06c0000001e")

def require(test, message):
    if not test:
        raise ValueError(message)

def inspect_block(b):
    require(len(b)==128 and b[:8]==bytes.fromhex("00ffffffffffff00")
            and b[126]==0 and sum(b)%256==0,"Invalid or different EDID structure")
    require(b[18:20]==bytes([1,4]) and b[108:126]==b"\0\0\0\xfc\0URXR ONE\n    ",
            "Not the tested URXR ONE profile")
    require(b[54:72]==PREFERRED and b[90:108]==FALLBACK
            and b[72:90] in (ORIGINAL,WIDE),"Different detailed timings. Stop and review.")
    return "wide" if b[72:90]==WIDE else "original"

def patch(b):
    require(inspect_block(b)=="original","Already patched")
    edited=bytearray(b)
    edited[72:90]=WIDE
    edited[127]=(-sum(edited[:127]))%256
    require(inspect_block(edited)=="wide","Postcondition failed")
    return bytes(edited)

def describe(v):
    clock=int.from_bytes(v[:2],"little")*10000
    w=v[2]+((v[4]>>4)<<8)
    h=v[5]+((v[7]>>4)<<8)
    ht=w+v[3]+((v[4]&15)<<8)
    vt=h+v[6]+((v[7]&15)<<8)
    return f"{w}x{h} @ {clock/(ht*vt):.6f} Hz | {clock/1e6:.3f} MHz | totals {ht}x{vt}"

def project(u,v):
    """Normalized input to normalized output, identical to the effect."""
    b=math.radians(35)
    a=b-math.asin(math.sin(b)/3)
    near=1000-1500*(1-math.cos(a))
    theta=(2*u-1)*a
    scale=near/(1000-1500*(1-math.cos(theta)))
    return (.5+.5*math.sin(theta)*scale/a,.5+(v-.5)*scale)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--edid",type=Path,help="Local 128-byte EDID to validate")
    parser.add_argument("--export",type=Path,help="Create a private patched copy, never overwrite")
    args=parser.parse_args()
    if args.export and not args.edid:parser.error("--export requires --edid")
    print("Reference DTD 2:",describe(WIDE))
    print("H 2560 2808 2852 3000   V 1080 1084 1089 1100   +HSync +VSync")
    print("1500R center inset per edge: %.2f px"%(1080*project(.5,0)[1]))
    if args.edid:
        raw=args.edid.read_bytes()
        print("Profile:",inspect_block(raw))
        for i in [54,72,90]:print(describe(raw[i:i+18]))
        if args.export:
            import os
            data=patch(raw)
            with os.fdopen(os.open(args.export,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600),"wb") as f:
                f.write(data)
            print("Created private copy. It can contain identifiers. Do not share it.")

if __name__=="__main__":
    try:main()
    except (ValueError,OSError) as exc:sys.exit(str(exc))
