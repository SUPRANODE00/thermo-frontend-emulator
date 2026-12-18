"""Auto-tailor + RF embedded + workflow pack tests.

Config generation only: tx_enabled hard False, UNSET placeholders,
no transmission/network/hardware calls anywhere in the new files.
"""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import auto_tailor  # noqa: E402


class TestAutoTailor(unittest.TestCase):
    def test_profiles_per_device(self):
        self.assertEqual(auto_tailor.profile_for("PhysioD")["channels"], 16)
        self.assertTrue(auto_tailor.profile_for("physiod")["differential"])
        self.assertEqual(auto_tailor.profile_for("Macro")["channels"], 32)
        self.assertFalse(auto_tailor.profile_for("Macro")["stim_capable"])
        m2 = auto_tailor.profile_for("Macro2+stim")
        self.assertTrue(m2["stim_capable"])
        self.assertEqual((m2["stim_max_ma"], m2["compliance_max_v"]), (15, 30))
        with self.assertRaises(ValueError):
            auto_tailor.profile_for("Nope")

    def test_rf_placeholders_never_guessed(self):
        for dev in auto_tailor.PROFILES:
            p = auto_tailor.profile_for(dev)
            self.assertIs(p["rf_tx_enabled"], False)
            self.assertEqual(p["rf_region"], "UNSET")
            self.assertEqual(p["rf_channel_plan"], "UNSET")
            self.assertEqual(p["rf_tx_power_cap_dbm"], "UNSET")
            self.assertFalse(p["external_actions_enabled"])
            self.assertFalse(p["is_real_hardware"])

    def test_render_all_formats(self):
        for dev in auto_tailor.PROFILES:
            files = auto_tailor.render(dev)
            self.assertEqual(len(files), 3)
            header = next(v for k, v in files.items() if k.endswith(".h"))
            self.assertIn("THERMO_RF_TX_ENABLED        0", header)
            self.assertIn("do not hand-edit", header)
            payload = json.loads(next(v for k, v in files.items()
                                      if k.endswith(".json")))
            self.assertEqual(payload["profile"]["device"], dev)
            self.assertEqual(payload["profile"]["data_state"], "SIMULATED")
        macro_h = auto_tailor.render("Macro")["macro_config.h"]
        self.assertIn("THERMO_STIM_CAPABLE         0", macro_h)
        m2_h = auto_tailor.render("Macro2+stim")["macro2_stim_config.h"]
        self.assertIn("THERMO_STIM_CAPABLE         1", m2_h)
        self.assertIn("THERMO_STIM_MAX_MA          15", m2_h)

    def test_generate_and_check_roundtrip(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            written = auto_tailor.generate(out_dir=out)
            self.assertEqual(len(written), 9)
            self.assertEqual(auto_tailor.check(out_dir=out), [])
            (out / "macro_config.h").write_text("tampered")
            self.assertEqual(auto_tailor.check(out_dir=out), ["macro_config.h"])

    def test_committed_generated_current(self):
        self.assertEqual(auto_tailor.check(), [],
                         "rf/generated stale — run scripts/auto_tailor.py")

    def test_embedded_stub_completed_and_disabled(self):
        c = (ROOT / "rf/embedded/rf_link_stub.c").read_text()
        h = (ROOT / "rf/embedded/rf_link_stub.h").read_text()
        for fn in ("rf_crc8", "rf_frame_build", "rf_frame_verify",
                   "rf_link_transmit"):
            self.assertIn(fn, c)
            self.assertIn(fn, h)
        self.assertIn("return RF_LINK_DISABLED", c)
        for banned in ("socket", "send(", "write(", "ioctl", "spi_", "uart_"):
            self.assertNotIn(banned, c)

    def test_embedded_stub_compiles_if_cc_available(self):
        cc = subprocess.run(["which", "cc"], capture_output=True, text=True)
        if cc.returncode != 0:
            self.skipTest("no C compiler here")
        with tempfile.TemporaryDirectory() as tmp:
            main = Path(tmp) / "main.c"
            main.write_text(
                '#include "rf_link_stub.h"\n#include <assert.h>\n'
                'int main(void){uint8_t out[64];uint8_t p[3]={1,2,3};'
                'int n=rf_frame_build(7,42,p,3,out,sizeof out);'
                'assert(n==9);assert(rf_frame_verify(out,n)==RF_LINK_OK);'
                'out[5]^=1;assert(rf_frame_verify(out,n)!=RF_LINK_OK);'
                'assert(rf_link_transmit(out,n)==RF_LINK_DISABLED);'
                'return 0;}\n')
            exe = Path(tmp) / "t"
            build = subprocess.run(
                ["cc", "-std=c11", "-Wall", "-Wextra", "-Werror",
                 f"-I{ROOT/'rf/embedded'}", str(main),
                 str(ROOT / "rf/embedded/rf_link_stub.c"), "-o", str(exe)],
                capture_output=True, text=True)
            self.assertEqual(build.returncode, 0, build.stderr)
            self.assertEqual(subprocess.run([str(exe)]).returncode, 0)

    def test_workflow_pack_present_and_safe(self):
        wf = ROOT / "docs/workflows"
        for name in ("ci.yml", "pages.yml", "release.yml", "codeql.yml",
                     "README.md"):
            self.assertTrue((wf / name).exists(), name)
        ci = (wf / "ci.yml").read_text()
        self.assertIn("unittest discover", ci)
        self.assertIn("auto_tailor.py --check", ci)
        self.assertIn("contents: read", ci)
        for yml in wf.glob("*.yml"):
            text = yml.read_text()
            self.assertIn("permissions:", text, yml.name)
            self.assertNotIn("secrets.", text, yml.name)

    def test_no_network_calls_in_tailor(self):
        src = (ROOT / "scripts/auto_tailor.py").read_text()
        for banned in ("socket", "urllib", "requests", "http://", "https://"):
            self.assertNotIn(banned, src)


if __name__ == "__main__":
    unittest.main()
