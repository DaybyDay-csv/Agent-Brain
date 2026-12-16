import unittest,sqlite3,json,hmac,hashlib
from feedback import ingest
class FeedbackTests(unittest.TestCase):
    def setUp(self):
        self.db=sqlite3.connect(":memory:")
        self.raw=json.dumps({"entry":[{"changes":[{"value":{"metadata":{"phone_number_id":"123"},"messages":[{"id":"test","from":"456","type":"text","timestamp":"1","text":{"body":"Synthetic feedback"}}]}}]}]}).encode()
        self.sig="sha256="+hmac.new(b"test-secret",self.raw,hashlib.sha256).hexdigest()
    def tearDown(self): self.db.close()
    def test_dedup(self):
        self.assertEqual(ingest(self.db,self.raw,self.sig,"test-secret","456","123"),1)
        self.assertEqual(ingest(self.db,self.raw,self.sig,"test-secret","456","123"),0)
    def test_wrong_sender(self):
        self.assertEqual(ingest(self.db,self.raw,self.sig,"test-secret","999","123"),0)
    def test_wrong_signature(self):
        with self.assertRaises(ValueError): ingest(self.db,self.raw,"invalid","test-secret","456","123")
    def test_wrong_destination(self):
        self.assertEqual(ingest(self.db,self.raw,self.sig,"test-secret","456","999"),0)
if __name__=="__main__": unittest.main()
