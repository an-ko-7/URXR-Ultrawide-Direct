"""Only synthetic bytes and math. No system devices, D-Bus or network."""
import unittest, runpy
from pathlib import Path
root=Path(__file__).resolve().parents[1]
t=runpy.run_path(str(root/'tools/timing.py'))

def synthetic():
    b=bytearray(128)
    b[:8]=bytes.fromhex("00ffffffffffff00")
    b[18:20]=bytes([1,4])
    b[54:108]=t['PREFERRED']+t['ORIGINAL']+t['FALLBACK']
    b[108:126]=b"\0\0\0\xfc\0URXR ONE\n    "
    b[127]=-sum(b[:127])%256
    return bytes(b)

class Checks(unittest.TestCase):
    def test_patch(self):
        old=synthetic()
        new=t['patch'](old)
        self.assertEqual(len(new),128)
        self.assertEqual(sum(new)%256,0)
        self.assertEqual(new[:72]+new[90:127],old[:72]+old[90:127])
        self.assertEqual(new[72:90].hex(),"584d00b8a1381440f82c450040846300001e")
        self.assertRaises(ValueError,t['patch'],new)
    def test_reject(self):
        for i in (0,18,54,72,90,116,126):
            b=bytearray(synthetic())
            b[i]^=1
            b[127]=-sum(b[:127])%256
            self.assertRaises(ValueError,t['patch'],b)
        self.assertRaises(ValueError,t['patch'],synthetic()[:-1])
        self.assertRaises(ValueError,t['patch'],synthetic()[:127]+b'\xff')
    def test_timing(self):
        self.assertEqual(t['describe'](t['WIDE']),"2560x1080 @ 60.000000 Hz | 198.000 MHz | totals 3000x1100")
    def test_curve(self):
        f=t['project']
        self.assertEqual(f(.5,.5),(.5,.5))
        self.assertAlmostEqual(f(.5,0)[1]*1080,69.8996368,5)
        last=-1
        for i in range(513):
            x,y=f(i/512,0)
            self.assertTrue(last<x<1)
            self.assertTrue(-1e-10<=y<.14)
            a,b=f(1-i/512,1)
            self.assertAlmostEqual(a+x,1)
            self.assertAlmostEqual(b+y,1)
            last=x
    def test_mode_targets(self):
        wrapper=runpy.run_path(str(root/'launcher/urxr-wide'))
        d=dict(id=2,timing=(2560,1080,60),scale=1.125,replicationSource=0,pos=dict(x=0,y=0))
        panel=dict(id=1,replicationSource=2,pos=dict(x=0,y=0))
        self.assertTrue(wrapper['matches'](d,panel,True))
        self.assertTrue(wrapper['matches'](d,None,True))
        self.assertFalse(wrapper['matches'](dict(d,timing=(2560,1080,59.978)),panel,True))
        self.assertFalse(wrapper['matches'](d,dict(panel,replicationSource=0),True))
        self.assertRaises(RuntimeError,wrapper['mode'],{'modes':[]},wrapper['wide'])
    def test_mock_override_cleanup(self):
        # Substitute temporary files before executing the timer payload.
        from tempfile import TemporaryDirectory
        import hashlib,subprocess,sys
        lab=runpy.run_path(str(root/'tools/temporary_edid.py'))
        name='urxr-vic90-0123456789abcdef.bin'
        with TemporaryDirectory() as work:
            folder=Path(work)
            code=lab['CLEANUP'].replace('/usr/lib/firmware',work).replace(str(lab['param']),str(folder/'param'))
            self.assertNotIn('/sys/',code)
            self.assertNotIn('/usr/lib/firmware',code)
            for connector,original,expected in [('DP-1','DP-1:'+name,bytes([0])),
                                                ('DP-2','DP-2:'+name,bytes([0])),
                                                ('DP-2','DP-1:'+name,('DP-1:'+name).encode()),
                                                ('DP-1','other',b'other')]:
                (folder/name).write_bytes(synthetic())
                (folder/'param').write_text(original)
                subprocess.run([sys.executable,'-I','-S','-c',code,name,hashlib.sha256(synthetic()).hexdigest(),connector],check=True,capture_output=True)
                self.assertEqual((folder/'param').read_bytes(),expected)
                self.assertFalse((folder/name).exists())
if __name__=='__main__':unittest.main()
