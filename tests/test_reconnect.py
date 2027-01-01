"""Simulate display changes and user responses without touching a desktop."""
import runpy
import unittest
import subprocess
from unittest.mock import Mock, patch
from pathlib import Path
src=Path(__file__).resolve().parents[1]/'launcher/urxr-wide'
app=runpy.run_path(str(src))['toggle'].__globals__
def mode(i,x,y,hz):
    return dict(id=str(i),size=dict(width=x,height=y),refreshRate=hz)
def state(exact=True,wide=False,panel=True):
    d=dict(id=2,name="DP-2",timing=app['wide' if wide else 'normal'],exact=exact,scale=1.125 if wide else 1.5,
           modes=[mode(1,2560,1440,90),mode(2,2560,1080,60 if exact else 59.978)],
           rotation=1,replicationSource=0 if wide or not panel else 1,pos=dict(x=0,y=0))
    l=dict(id=1,replicationSource=2 if wide else 0,rotation=1,pos=dict(x=0,y=0)) if panel else None
    return d,l
class Scenario(unittest.TestCase):
    def setUp(self):
        self.state=state()
        self.mocks={k:Mock() for k in ('read','change','unlocked','cmd','restore','dialog','enable_curve','preferred','param','sp','clear_curve','doctor')}
        self.mocks['param'].read_text.return_value=''
        self.mocks['sp'].SubprocessError=subprocess.SubprocessError
        self.mocks['read'].side_effect=lambda:self.state
        def change(d,l,active):
            self.state=state(True,active,bool(l))
        self.mocks['change'].side_effect=change
        override=patch.dict(app,self.mocks)
        override.start()
        self.addCleanup(override.stop)
    def test_open_lid(self):
        app['toggle']()
        self.mocks['enable_curve'].assert_called_once()
        self.assertIn('--on-active=15s',self.mocks['cmd'].call_args_list[0].args)
        self.mocks['restore'].assert_not_called()
    def test_closed_lid(self):
        self.state=state(panel=False)
        app['toggle']()
        self.assertTrue(app['matches'](*self.state,True))
    def test_wide_only_ready(self):
        self.state=state(panel=False)
        with patch.dict(app,prepare=Mock(side_effect=AssertionError)):
            app['toggle'](wide_only=True)
        self.assertIn('--on-active=15s',self.mocks['cmd'].call_args_list[0].args)
        self.mocks['enable_curve'].assert_called_once()
        self.assertTrue(app['matches'](*self.state,True))
    def test_wide_only_unprepared(self):
        self.state=state(False,panel=False)
        with patch.dict(app,prepare=Mock(side_effect=AssertionError)):
            self.assertRaisesRegex(RuntimeError,'one reconnect',app['toggle'],wide_only=True)
        self.mocks['dialog'].assert_not_called()
        self.mocks['sp'].Popen.assert_not_called()
        self.mocks['change'].assert_not_called()
        self.mocks['restore'].assert_not_called()
    def test_wide_only_already_wide(self):
        self.state=state(True,True,False)
        app['toggle'](wide_only=True)
        self.mocks['change'].assert_not_called()
        self.mocks['restore'].assert_not_called()
    def test_read_only_info(self):
        for exact,active,note in [(False,False,'one reconnect'),(True,False,'ready'),(True,True,'ready')]:
            self.assertIn(note,app['connection_info'](*state(exact,active,False)))
        self.mocks['param'].read_text.return_value='busy'
        self.assertIn('in progress',app['connection_info'](*state()))
        self.mocks['cmd'].assert_not_called()
        self.mocks['change'].assert_not_called()
    def test_decline_reconnect_before_admin(self):
        self.state=state(False,panel=False)
        self.mocks['dialog'].return_value=False
        app['toggle']()
        self.mocks['sp'].Popen.assert_not_called()
        self.mocks['change'].assert_not_called()
        self.mocks['restore'].assert_not_called()
    def test_factory_with_old_scale(self):
        self.state=state(False)
        d,l=self.state
        d.update(scale=1.125,replicationSource=0)
        l.update(replicationSource=2)
        def reconnect():
            self.state=state()
            return True
        with patch.dict(app,prepare=Mock(side_effect=reconnect)):
            app['toggle']()
        self.assertTrue(app['matches'](*self.state,True))
    def test_closed_lid_reconnect(self):
        self.state=state(False,panel=False)
        def reconnect():
            self.state=state(panel=False)
            return True
        with patch.dict(app,prepare=Mock(side_effect=reconnect)):
            app['toggle']()
        self.assertTrue(app['matches'](*self.state,True))
        self.assertEqual(self.mocks['dialog'].call_count,2)
    def test_cancel(self):
        self.mocks['dialog'].return_value=False
        app['toggle']()
        self.mocks['restore'].assert_called_once()
        self.mocks['enable_curve'].assert_not_called()
    def test_no_curve(self):
        self.mocks['preferred'].return_value=False
        app['toggle']()
        self.mocks['enable_curve'].assert_not_called()
    def test_other_override(self):
        self.mocks['param'].read_text.return_value='other'
        self.assertRaises(RuntimeError,app['toggle'])
        self.mocks['change'].assert_not_called()
    def test_lost_timer(self):
        self.mocks['cmd'].side_effect=RuntimeError('timer failed')
        self.assertRaises(RuntimeError,app['toggle'])
        self.mocks['change'].assert_not_called()
    def test_unplug_before_change(self):
        self.mocks['read'].side_effect=[state(),state(False)]
        self.assertRaises(RuntimeError,app['toggle'])
        self.mocks['change'].assert_not_called()
        self.mocks['restore'].assert_called_once()
    def test_toggle_back(self):
        self.state=state(True,True)
        app['toggle']()
        self.mocks['restore'].assert_called_once()
        self.mocks['change'].assert_not_called()
    def test_stale_factory_scale(self):
        self.state=state(False,panel=False)
        self.state[0]['scale']=1.125
        app['sync_layout']()
        self.mocks['doctor'].assert_called_once_with('output.DP-2.scale.1.5')
        self.mocks['change'].assert_not_called()

    def test_never_rewrite_other_scales_or_extended(self):
        for panel,scale,exact in [(False,1.25,False),(True,1.125,False),(False,1.125,True)]:
            self.state=state(exact,panel=panel)
            self.state[0].update(scale=scale,replicationSource=0)
            app['sync_layout']()
        self.mocks['doctor'].assert_not_called()

    def test_sync_curve_after_lid_change(self):
        self.state=state(True,True,False)
        app['sync_layout']()
        self.mocks['enable_curve'].assert_called_once()
        self.mocks['doctor'].assert_not_called()

    def test_reject_connector_change(self):
        swapped=state()
        swapped[0]['name']='DP-1'
        self.mocks['read'].side_effect=[state(),swapped]
        self.assertRaises(RuntimeError,app['toggle'])
        self.mocks['change'].assert_not_called()

    def test_hotplug_settles(self):
        self.mocks['read'].side_effect=[RuntimeError('updating'),state()]
        with patch('time.sleep'):
            self.assertEqual(app['settled'](),state())

    def test_prepare_closed_lid_real_flow(self):
        helper=Mock()
        helper.is_symlink.return_value=False
        helper.stat.return_value.st_uid=0
        helper.stat.return_value.st_mode=0o755
        proc,notice=Mock(),Mock()
        proc.stdout=['Reconnect only these glasses to DP-2 within 90 seconds.']
        proc.wait.return_value=0
        notice.poll.return_value=None
        self.mocks['sp'].Popen.side_effect=[proc,notice]
        normal=state(False,panel=False)
        ready=state(panel=False)
        self.mocks['read'].side_effect=[normal,normal,RuntimeError('link down'),
                                        ready,ready,ready,state(True,True,False)]
        with patch.dict(app,helper=helper),patch('time.sleep'):
            app['toggle']()
        notice.terminate.assert_called_once()
        self.assertEqual(self.mocks['dialog'].call_count,2)
        self.mocks['enable_curve'].assert_called_once()

    def test_dialog_timeout_restores(self):
        real_dialog=runpy.run_path(str(src))['dialog']
        with patch('subprocess.run',side_effect=subprocess.TimeoutExpired('kdialog',15)):
            self.mocks['dialog'].side_effect=real_dialog
            app['toggle']()
        self.mocks['restore'].assert_called_once()
        self.mocks['enable_curve'].assert_not_called()

    def test_dynamic_mirroring(self):
        change=runpy.run_path(str(src))['change']
        for port in ['DP-1','DP-2']:
            for active in (True,False):
                d,l=state(True,not active)
                d['name']=port
                new,panel=state(True,active)
                new['name']=port
                doctor=Mock()
                with patch.dict(change.__globals__,param=self.mocks['param'],doctor=doctor,
                                read=Mock(return_value=(new,panel))),patch('time.sleep'):
                    change(d,l,active)
                self.assertIn('output.'+port+'.mode.'+('2' if active else '1'),doctor.call_args.args)
                target='eDP-1.mirror.'+port if active else port+'.mirror.eDP-1'
                self.assertIn('output.'+target,doctor.call_args.args)

    def test_cancel_admin(self):
        self.state=state(False,panel=False)
        helper=Mock()
        helper.is_symlink.return_value=False
        helper.stat.return_value.st_uid=0
        helper.stat.return_value.st_mode=0o755
        proc=self.mocks['sp'].Popen.return_value
        proc.stdout=[]
        proc.wait.return_value=126
        with patch.dict(app,helper=helper):
            app['toggle']()
        self.mocks['dialog'].assert_called_once()
        self.assertEqual(self.mocks['dialog'].call_args.args[1],'Start setup')
        self.mocks['change'].assert_not_called()

    def test_unverified_timing(self):
        self.state[0]['modes'][1]['refreshRate']=59.978
        self.assertRaises(RuntimeError,app['toggle'])
        self.mocks['change'].assert_not_called()
if __name__=='__main__':unittest.main()
