import gzip
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch
from geocapt.resource_manager import ResourceManager, Cancelled
from geocapt.rinex import convert, options


def sample():
    def header(data, label):
        return data.ljust(60) + label
    return ('\n'.join([
        header('     3.04           OBSERVATION DATA    G', 'RINEX VERSION / TYPE'),
        header('G    1 C1C', 'SYS / # / OBS TYPES'),
        header('', 'END OF HEADER'),
        '> 2024 01 01 00 00  0.0000000  0  1',
        'G01  21456789.125',
    ]) + '\n').encode()


class RinexTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix='GNSS São ')
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.mgr = ResourceManager(self.root)
        self.src = self.root / 'Base.rnx'
        self.src.write_bytes(sample())
        self.out = self.root / 'result'

    def test_preserve_no_engine(self):
        one, report = convert(self.mgr, self.src, self.out)
        two, _ = convert(self.mgr, self.src, self.out)
        self.assertNotEqual(one, two)
        self.assertEqual((one / 'Base.obs').read_bytes(), sample())
        self.assertEqual(report['engines'], {})
        self.assertEqual(self.src.read_bytes(), sample())

    def test_gzip_and_header(self):
        src = self.root / 'Base.rnx.gz'
        src.write_bytes(gzip.compress(sample()))
        out, report = convert(self.mgr, src, self.out, settings={'marker': 'STA'})
        self.assertEqual(report['compression'], ['gzip'])
        self.assertIn(b'STA ', (out / 'Base.obs').read_bytes())

    def test_bad_header(self):
        self.src.write_bytes(sample().split(b'>')[0])
        with self.assertRaises(ValueError):
            convert(self.mgr, self.src, self.out)
        self.assertEqual(list(self.out.iterdir()), [])

    def test_bad_options(self):
        for params in ({'interval': -1}, {'interval': 1, 'tolerance': 1},
                       {'start': 'invalid'}, {'exclude': ['Z']}):
            with self.assertRaises(ValueError):
                options(params)

    def test_cancel(self):
        self.mgr.cancel = lambda: True
        with self.assertRaises(Cancelled):
            convert(self.mgr, self.src, self.out)
        self.assertFalse(self.out.exists())

    def test_unsafe_archives(self):
        src = self.root / 'files.zip'
        for names in (['../file.obs'], ['a.rnx', 'b.rnx'], ['C:/a.rnx']):
            with zipfile.ZipFile(src, 'w') as z:
                for name in names:
                    z.writestr(name, sample())
            with self.assertRaises(ValueError):
                convert(self.mgr, src, self.out)
            self.assertEqual(list(self.out.iterdir()), [])

    def test_limit(self):
        src = self.root / 'large.gz'
        src.write_bytes(gzip.compress(sample()))
        with patch('geocapt.rinex_io.LIMIT', 12), self.assertRaises(ValueError):
            convert(self.mgr, src, self.out)

    def test_missing_crx2rnx(self):
        self.src.write_bytes(b'     3.0  CRINEX VERS   / TYPE\n')
        with self.assertRaisesRegex(ValueError, 'lftools:resources'):
            convert(self.mgr, self.src, self.out)

    def test_no_guess_for_rtcm(self):
        src = self.root / 'base.rtcm3'
        src.write_bytes(bytes.fromhex('d300023ed0a4e000'))
        with self.assertRaisesRegex(ValueError, 'GPST'):
            convert(self.mgr, src, self.out)

    def test_rtcm_integrity(self):
        from geocapt.rtcm import detect, polaris_time
        src = self.root / 'Rover-2026-10-19-18_32_32-Kinematic.rtcm'
        self.assertEqual(polaris_time(src.name), '2026-10-19 18:32:32')
        self.assertIsNone(polaris_time('Base-2026-02-30-18_32_32-M.rtcm'))
        src.write_bytes(bytes.fromhex('d300023ed0a4e001'))
        with self.assertRaisesRegex(ValueError, 'Format'):
            detect(src)

    def test_internal_reference(self):
        from geocapt.rtcm import reference
        path = self.root / 'unknown.rtcm'
        frame = bytes.fromhex('d300093f5000d68a0000003c5efadb')
        path.write_bytes(b'x' * 262140 + frame)
        def select(name, **opts):
            return reference('rtcm3', opts, name, path, path, lambda: False)
        self.assertEqual(select(path.name), ('2009-04-01 00:00:15', 'rtcm1013'))
        name = 'Rover-2026-10-19-18_32_32-Kinematic.rtcm'
        self.assertEqual(select(name, use_mtime=True)[1], 'filename')
        self.assertEqual(select(name, reference='2020-01-01 00:00:00')[1], 'manual')
        path.write_bytes(frame[:-1] + bytes([0]))
        with self.assertRaisesRegex(ValueError, 'GPST'):
            select(path.name)
        self.assertEqual(select(path.name, use_mtime=True)[1], 'mtime')
        self.assertEqual(reference('rtcm2', {'use_mtime': True}, name, path,
                                   path, lambda: False)[1], 'mtime')

    def test_invalid_metadata(self):
        with self.assertRaises(ValueError):
            convert(self.mgr, self.src, self.out, settings={'hen': 'nan/0/0'})
        self.assertEqual(self.src.read_bytes(), sample())

