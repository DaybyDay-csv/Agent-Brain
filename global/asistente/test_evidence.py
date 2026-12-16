import unittest
from evidence import validate
class EvidenceTests(unittest.TestCase):
    def test_valid(self):
        r={"facts":[{"project_id":"demo","text":"Example","evidence_ids":["e1"]}],"recommendations":[],"questions":[]}
        self.assertEqual(validate(r,{"e1":{"project_id":"demo"}},{"demo"})["reference_validation"],"passed")
    def test_unknown_reference(self):
        r={"facts":[{"project_id":"demo","text":"Example","evidence_ids":["missing"]}],"recommendations":[],"questions":[]}
        with self.assertRaises(ValueError): validate(r,{},{"demo"})
    def test_model_approval(self):
        r={"facts":[],"recommendations":[{"project_id":"demo","text":"Example","approved":True}],"questions":[]}
        with self.assertRaises(ValueError): validate(r,{},{"demo"})
if __name__=="__main__": unittest.main()
