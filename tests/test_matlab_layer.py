import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MATLAB = ROOT / "matlab"
FILES = ["thermo_detect_services.m", "thermo_sync_timestamps.m",
         "thermo_closed_loop_gate.m", "thermo_matlab_mobile_demo.m", "README.md"]

def read(name): return (MATLAB / name).read_text(encoding="utf-8")

class TestMatlabLayer(unittest.TestCase):
    def test_files_exist(self):
        for f in FILES: self.assertTrue((MATLAB / f).is_file(), f)

    def test_services_detected(self):
        src = read("thermo_detect_services.m")
        for svc in ("PhysioD", "Macro", "Macro2+stim", "Micro2",
                    "AnalogDigitalIO", "Summit"):
            self.assertIn(svc, src)
        self.assertIn("SIMULATED", src)
        self.assertIn("external_actions_enabled = false", src)

    def test_sync_rates(self):
        src = read("thermo_sync_timestamps.m")
        self.assertIn("7500", src); self.assertIn("30000", src)
        self.assertIn("ratio", src); self.assertIn("SIMULATED", src)

    def test_gate_fail_closed_no_hardware(self):
        src = read("thermo_closed_loop_gate.m")
        self.assertIn("DENIED", src)
        self.assertIn("'hardware_command_sent', false", src)
        self.assertIn("PLACEHOLDER", src)

    def test_no_network_or_hardware_calls(self):
        banned = ("tcpclient", "udpport", "webwrite", "webread", "urlread",
                  "serialport", "bluetooth", "http://", "https://")
        for f in FILES:
            src = read(f).lower()
            for b in banned:
                self.assertNotIn(b, src, f"{b} in {f}")

    def test_readme_mobile_steps(self):
        src = read("README.md")
        for phrase in ("MATLAB Mobile", "MATLAB Drive", "SIMULATED",
                       "external_actions_enabled=false"):
            self.assertIn(phrase, src)
        self.assertIn("matlab/", (ROOT / "README.md").read_text(encoding="utf-8"))

if __name__ == "__main__":
    unittest.main()
