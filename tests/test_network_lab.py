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
