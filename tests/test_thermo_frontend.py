import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from thermo_frontend_emulator import PhysioD, Macro, StimTrain, HardwareLimitError, ConfigError, ecg, FS, run_closed_loop
from thermo_ripple_profile import RippleProfile, StimLimits
from thermo_intent_training import NodeLock

class T(unittest.TestCase):
    def test_physiod(self):
        p=PhysioD(noise_uv=0.0); self.assertEqual(p.n,16); self.assertAlmostEqual(p.lsb_uv,0.022,delta=0.001)
        p.cm=lambda t:1.0; self.assertAlmostEqual(p.acquire(300,[1])[-1][0],3.162,delta=0.05)
    def test_leadoff_counted(self):
        d=PhysioD(noise_uv=0.0); d.fail(3); d.acquire(50,[3]); self.assertGreater(d.saturated,0)
    def test_ecg_beats(self):
        e=PhysioD(noise_uv=1.0,seed=1); e.attach(0,lambda t:ecg(t,60))
        s=[x[0] for x in e.acquire(5*FS,[0])]
        self.assertEqual(sum(1 for a,b in zip(s,s[1:]) if a<500<=b),5)
    def test_macro_no_stim(self):
        with self.assertRaises(HardwareLimitError): Macro().deliver(StimTrain((0,),100,100,100,1))
    def test_hw_limits(self):
        s=Macro(stim=True)
        for bad in (StimTrain((0,),0.5,100,100,1),StimTrain((0,),15001,100,100,1),StimTrain((0,),100,0.5,100,1),StimTrain((0,),100,100,15001,1),StimTrain((0,),100,40,15000,1)):
            with self.assertRaises(HardwareLimitError): s.deliver(bad)
        with self.assertRaises(ConfigError): s.set_compliance(31)
    def test_compliance_charge(self):
        s=Macro(stim=True); s.set_compliance(30); s.set_load(0,5000)
        r=s.deliver(StimTrain((0,),10000,100,100,1))["channels"][0]
        self.assertTrue(r["compliance_hit"]); self.assertAlmostEqual(r["delivered_ua"],6000)
        r=s.deliver(StimTrain(tuple(range(32)),500,100,100,1)); self.assertEqual(len(r["channels"]),32)
    def test_gate_and_fencing(self):
        gate=RippleProfile(channels=32,front_ends=("Macro2+stim",),stim_limits=StimLimits(2000,500,200,500,10)).validate().arm_stim()
        lock=NodeLock(); tok=lock.acquire("N1","w1"); fe=Macro(stim=True)
        ok=StimTrain((0,),1000,200,100,3)
        fe.deliver(ok,gate,lock,"N1",tok)
        with self.assertRaises(PermissionError): fe.deliver(StimTrain((0,),3000,200,100,3),gate,lock,"N1",tok)
        with self.assertRaises(PermissionError): fe.deliver(ok,gate,lock,"N1",tok+1)
        self.assertEqual(run_closed_loop(fe,["HOLD","COOL"],{"COOL":ok},gate,lock,"N1",tok),{"delivered":1,"blocked":0,"no_action":1})
    def test_exhaust_recovery(self):
        times=[]
        for ex in (None,0):
            m=Macro(stim=True,noise_uv=1.0); m.set_gain(1); m.set_exhaust(ex)
            m.deliver(StimTrain((0,),1000,200,100,1)); times.append(m.recovery_time_ms(0))
        self.assertLess(times[1],times[0]/3)
if __name__=="__main__": unittest.main()
