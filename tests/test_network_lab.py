import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'scripts'))
from network_lab import validate,analyze,report_markdown,render_svg
SPEC={"devices":[{"name":"R1","type":"router","x":100,"y":100},{"name":"PC1","type":"pc","ip":"192.168.1.10","subnet":"255.255.255.0","gateway":"192.168.1.1"}],"links":[{"a":"R1","a_port":"GigabitEthernet0/0","b":"PC1","b_port":"FastEthernet0"}]}
class Tests(unittest.TestCase):
 def test_valid(self): self.assertTrue(validate(SPEC)["valid"])
 def test_duplicate_ip(self):
  s={"devices":[{"name":"A","type":"pc","ip":"10.0.0.2"},{"name":"B","type":"pc","ip":"10.0.0.2"}],"links":[]};self.assertFalse(validate(s)["valid"])
 def test_gateway_outside(self):
  s={"devices":[{"name":"A","type":"pc","ip":"10.0.0.2","gateway":"192.168.1.1"}],"links":[]};self.assertFalse(validate(s)["valid"])
 def test_report_and_svg(self):
  self.assertIn("Network Lab Report",report_markdown(SPEC));self.assertIn("<svg",render_svg(SPEC))
 def test_spof(self): self.assertIn("single_points_of_failure",analyze(SPEC))
if __name__=='__main__':unittest.main()

class V21Tests(unittest.TestCase):
 def test_generators(self):
  from network_lab import ping_matrix,routing_template,acl_template,nat_template,redundant_core_template,render_drawio,export_configs,service_template
  self.assertEqual(ping_matrix(SPEC)["count"],0)
  self.assertIn("router ospf",routing_template("ospf")["config"][0])
  self.assertTrue(acl_template()["config"]);self.assertTrue(nat_template()["config"])
  self.assertIn("core1",redundant_core_template());self.assertIn("mxfile",render_drawio(SPEC))
  self.assertIn("R1",export_configs(SPEC));self.assertEqual(service_template("dhcp")["service"],"dhcp")

class V3Tests(unittest.TestCase):
 def test_intelligence(self):
  from network_lab import subnet_plan,security_audit,failure_simulation,bill_of_materials,multivendor_export,auto_layout
  self.assertEqual(len(subnet_plan("10.0.0.0/24",[{"name":"LAN","hosts":50},{"name":"DMZ","hosts":10}])["allocations"]),2)
  self.assertIn("summary",security_audit(SPEC));self.assertIn("components",failure_simulation(SPEC,"R1"))
  self.assertEqual(bill_of_materials(SPEC)["total_devices"],2);self.assertIn("mikrotik_routeros",multivendor_export(SPEC))
  self.assertIn("x",auto_layout(SPEC)["devices"][0])
