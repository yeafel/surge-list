import importlib.util,unittest
from pathlib import Path
p=Path(__file__).resolve().parents[1]/'scripts/build-clash-adblock.py'
s=importlib.util.spec_from_file_location('adapter',p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
class AdapterTests(unittest.TestCase):
 def test_supported_order_unchanged(self):
  src='DOMAIN,a.example\nIP-CIDR,192.0.2.0/24,no-resolve\nDOMAIN-KEYWORD,example\n'
  out,meta=m.build(src);self.assertTrue(out.endswith(src));self.assertEqual(meta['kept_rules'],3)
 def test_url_not_widened(self):
  out,meta=m.build('URL-REGEX,^https://example.com/ad\nDOMAIN,allowed.example\n')
  self.assertNotIn('DOMAIN,example.com',out);self.assertEqual(meta['omitted_count'],1);self.assertNotIn('^https://',out)
 def test_user_agent_omitted(self):
  out,meta=m.build('USER-AGENT,Apple*\n');self.assertEqual(meta['kept_rules'],0);self.assertEqual(meta['omitted_count'],1)
 def test_unknown_fails_closed(self):
  with self.assertRaises(ValueError):m.build('NEW-TYPE,example.com\n')
 def test_deterministic(self):self.assertEqual(m.build('DOMAIN,a.example\n'),m.build('DOMAIN,a.example\n'))
 def test_comments_and_blank_lines(self):
  out,_=m.build('# upstream note\n\nDOMAIN,a.example\n');self.assertIn('# upstream note\n\nDOMAIN,a.example',out)
if __name__=='__main__':unittest.main()
