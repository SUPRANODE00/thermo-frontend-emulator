import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from device_substitute import open_device, list_devices, DeviceSubstitute
from thermo_frontend_emulator import StimTrain, HardwareLimitError, ecg
from thermo_ripple_profile import RippleProfile, StimLimits
from thermo_intent_training import NodeLock

class T(unittest.TestCase):
    def test_list_and_status_labelling(self):
        self.assertEqual(list_devices(), ["PhysioD", "Macro", "Macro2+stim"])
        d = open_device("Macro2+stim")
        s = d.connect()
        self.assertEqual(s["role"], "device_substitute")
        self.assertEqual(s["data_state"], "SIMULATED")
        self.assertFalse(s["is_real_hardware"])
        self.assertFalse(s["hardware_command_sent"])
        self.assertFalse(s["external_actions_enabled"])
        self.assertEqual(s["channels"], 32); self.assertTrue(s["stim_capable"])
    def test_lifecycle_enforced(self):
        d = open_device("PhysioD")
        with self.assertRaises(RuntimeError): d.acquire(10)
        d.connect(); d.attach(0, lambda t: ecg(t, 60))
        self.assertEqual(len(d.acquire(100, [0])), 100)
        d.disconnect()
        with self.assertRaises(RuntimeError): d.acquire(10)
    def test_record_only_refuses_stim(self):
        for name in ("PhysioD", "Macro"):
            d = open_device(name); d.connect()
            with self.assertRaises(HardwareLimitError):
                d.deliver(StimTrain((0,), 100, 100, 100, 1))
    def test_deliver_report_labelled_and_limited(self):
        d = open_device("Macro2+stim"); d.connect()
        d.set_compliance(30); d.set_load(0, 5000)
        r = d.deliver(StimTrain((0,), 10000, 100, 100, 1))
        self.assertAlmostEqual(r["channels"][0]["delivered_ua"], 6000)
        self.assertEqual(r["data_state"], "SIMULATED")
        self.assertFalse(r["hardware_command_sent"])
    def test_gate_before_hardware(self):
        gate = RippleProfile(channels=32, front_ends=("Macro2+stim",),
            stim_limits=StimLimits(2000, 500, 200, 500, 10)).validate().arm_stim()
        lock = NodeLock(); tok = lock.acquire("N1", "w1")
        d = open_device("Macro2+stim"); d.connect()
        d.deliver(StimTrain((0,), 1000, 200, 100, 3), gate=gate, lock=lock, node="N1", token=tok)
        with self.assertRaises(PermissionError):
            d.deliver(StimTrain((0,), 3000, 200, 100, 3), gate=gate, lock=lock, node="N1", token=tok)
        with self.assertRaises(PermissionError):
            d.deliver(StimTrain((0,), 1000, 200, 100, 3), gate=gate, lock=lock, node="N1", token=tok+1)
    def test_unknown_device(self):
        with self.assertRaises(ValueError): open_device("Nope")
    def test_no_simulator_wording(self):
        root = Path(__file__).resolve().parent.parent
        for p in list(root.glob("*.md")) + list(root.glob("*.html")) + \
                 list(root.glob("*.py")) + list((root/"matlab").glob("*")):
            if p.is_file():
                self.assertNotIn("simulator", p.read_text(encoding="utf-8").lower(), str(p))
if __name__ == "__main__": unittest.main()
