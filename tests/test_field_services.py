import unittest
from field_services import FieldServices, RetentionPolicy, demo
class T(unittest.TestCase):
 def test_register_health_potential(self):
  fs=FieldServices(); fs.register("E1","PhysioD")
  self.assertTrue(fs.health_check("E1")["healthy"])
  self.assertEqual(fs.service_potential("E1")["potential"],100.0)
 def test_replicate_wetware(self):
  fs=FieldServices(); fs.register("W1","Macro2+stim",kind="wetware_emulator",region="EMEA")
  fs.replicate("W1","APAC"); self.assertIn("W1@APAC",fs.endpoints)
 def test_missing_essential_lowers(self):
  fs=FieldServices(); fs.register("E2","Macro",essentials={"power":True})
  self.assertFalse(fs.health_check("E2")["healthy"])
  self.assertLess(fs.service_potential("E2")["potential"],100)
 def test_snapshot_simulated(self):
  s=demo(); self.assertEqual(s["data_state"],"SIMULATED"); self.assertFalse(s["external_actions_enabled"])
  self.assertEqual(len(s["endpoints"]),3)
if __name__=="__main__": unittest.main()
