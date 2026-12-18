import json
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from datetime import datetime
from geocapt.ppp_frames import transform, year_fraction
from geocapt.pos_frame import detect_frame, resolve_conversion


class TestPosFrame(unittest.TestCase):
    def setUp(self):
        self.temp=TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path=Path(self.temp.name)/'solution.pos'
        self.path.write_text('% pos mode : PPP Static\n2025/03/01 12:00:00.000 1 2 3 6\n', encoding='ascii')
        self.report=self.path.parent/'processing'/'report.json'
        self.report.parent.mkdir()
    def write_report(self, source='IGb20', digest=None):
        self.report.write_text(json.dumps({
            'coordinates': {'source':source,'frame':'SIRGAS2000','native_llh':[1,2,3]},
            'pos_sha256':digest or sha256(self.path.read_bytes()).hexdigest(),
            'start_gpst':'2025-03-01 12:00:00'}))
    def test_igb20(self):
        p=(4000000,-4000000,-3000000)
        expected=(3999999.99862,-4000000.00472,-3000000.00954)
        for a,b in zip(transform(p,'IGb20','SIRGAS2000',2025.2),expected):
            self.assertAlmostEqual(a,b,places=7)
        with self.assertRaises(ValueError):
            transform(p,'IGb20','SIRGAS2000',year_fraction(datetime(2025,2,1)))
    def test_json_uses_source_not_target(self):
        self.write_report()
        self.assertEqual(detect_frame(self.path),('IGb20','report.json'))
        self.assertEqual(resolve_conversion('auto','IGb20',True,True),'IGb20')
    def test_stale_json(self):
        self.write_report(digest='wrong')
        with self.assertRaises(ValueError):
            detect_frame(self.path)
    def test_manual_json(self):
        self.write_report()
        self.assertEqual(detect_frame(self.path,self.report)[0],'IGb20')
    def test_static(self):
        self.write_report()
        static=self.path.with_name('static.pos')
        static.write_bytes(self.path.read_bytes())
        static.write_text('% test\n2025/03/01 12:00:00.000 1 2 3 6\n')
        self.assertEqual(detect_frame(static)[0],'IGb20')
    def test_static_hash_takes_precedence(self):
        self.write_report()
        static = self.path.with_name('static.pos')
        static.write_bytes(self.path.read_bytes())
        data = json.loads(self.report.read_text())
        data['static_pos_sha256'] = sha256(static.read_bytes()).hexdigest()
        self.report.write_text(json.dumps(data))
        self.assertEqual(detect_frame(static)[0], 'IGb20')
        static.write_bytes(static.read_bytes() + b'\n')
        with self.assertRaises(ValueError):
            detect_frame(static)

    def test_header_and_conflict(self):
        self.path.write_text('% reference frame : IGc20\n2026/03/01 12:00:00 1 2 3 6\n')
        self.assertEqual(detect_frame(self.path)[0],'IGc20')
        self.write_report()
        with self.assertRaises(ValueError):
            detect_frame(self.path)
    def test_missing_metadata_no_date_guess(self):
        self.assertEqual(detect_frame(self.path),(None,''))
        with self.assertRaises(ValueError):
            resolve_conversion('auto',None,True,False)
        self.assertIsNone(resolve_conversion(None,None,True,False))
    def test_manual_conflicts(self):
        with self.assertRaises(ValueError):
            resolve_conversion('IGc20','IGb20',True,True)
        with self.assertRaises(ValueError):
            resolve_conversion(None,'IGb20',True,False)
        with self.assertRaises(ValueError):
            resolve_conversion('auto','BRDC-experimental',True,False)
        self.assertIsNone(resolve_conversion(None,'BRDC-experimental',False,False))
    def test_ibge(self):
        self.assertEqual(detect_frame(self.path,ibge_frames={'SIRGAS2000'})[0],'SIRGAS2000')
        self.assertIsNone(resolve_conversion('auto','SIRGAS2000',True,True,True))
        with self.assertRaises(ValueError):
            resolve_conversion('auto','SIRGAS2000',False,False,True)
        with self.assertRaises(ValueError):
            resolve_conversion('IGb20','SIRGAS2000',True,True,True)

if __name__=='__main__':
    unittest.main()
