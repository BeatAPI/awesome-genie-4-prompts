import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from validate import validate

def record():
    return {'id':'g4-001','model':'Genie 4','title':'Example','prompt':'A complete prompt',
            'source_url':'https://example.com/source','video_url':'https://example.com/video.webm',
            'video_sha256':'a'*64,'rights':'approved','source_type':'official'}

class ValidationTests(unittest.TestCase):
    def test_valid_record(self): self.assertEqual(validate([record()]), [])
    def test_unknown_rights_rejected(self):
        item=record(); item['rights']='unknown'
        self.assertTrue(validate([item]))
    def test_duplicates_rejected(self): self.assertTrue(validate([record(), record()]))
    def test_genie_3_rejected(self):
        item=record(); item['model']='Genie 3'
        self.assertTrue(validate([item]))
    def test_missing_prompt_rejected(self):
        item=record(); item['prompt']=' '
        self.assertTrue(validate([item]))

if __name__ == '__main__': unittest.main()
