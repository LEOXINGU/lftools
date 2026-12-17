import tempfile
import unittest
from datetime import datetime
from pathlib import Path

from geocapt.ppp_products import obtain, validate
from geocapt.resource_manager import ResourceManager


class Products(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        self.manager = ResourceManager(self.folder)
        self.start = datetime(2026, 9, 2, 11)
        self.end = self.start.replace(hour=13)

    def test_no_network_offline(self):
        with self.assertRaisesRegex(ValueError, 'IGS SP3'):
            obtain(self.manager, self.start, self.end, {}, True, self.fail, self.fail, self.folder)
        self.assertEqual(list(self.folder.iterdir()), [])

    def test_incomplete_pair(self):
        with self.assertRaisesRegex(ValueError, 'SP3'):
            obtain(self.manager, self.start, self.end, {'sp3': 'one.sp3'}, True,
                   self.fail, self.fail, self.folder)

    def test_reject_html(self):
        path = self.folder / 'invalid'
        path.write_text('<html>login</html>')
        for kind in ('nav', 'sp3', 'clk', 'atx'):
            with self.assertRaises(ValueError):
                validate(path, kind, self.start, self.end, self.manager.cancel)

    def test_reject_clock_gap(self):
        path = self.folder / 'gap.clk'
        path.write_text('RINEX VERSION / TYPE\nAS G01 2026 09 02 11 00 00\nAS G01 2026 09 02 13 00 00\n')
        with self.assertRaisesRegex(ValueError, 'gap'):
            validate(path, 'clk', self.start, self.end, self.manager.cancel)

    def test_nav_only(self):
        nav = self.folder / 'test.nav'
        nav.write_text('     3.04           N: GNSS NAV DATA    M: MIXED            RINEX VERSION / TYPE')
        products = obtain(self.manager, self.start, self.end, {'nav': nav}, True,
                          self.fail, self.fail, self.folder, 'broadcast', 'G')
        self.assertEqual(set(products), {'nav'})

    def test_valid_constellations(self):
        from geocapt.ppp import satellites_used
        stat = self.folder / 'test.stat'
        stat.write_text('$SAT,1,1,G01,1,0,0,0,0,1,1\n$SAT,1,1,R01,1,0,0,0,0,0,1\n')
        with self.assertRaisesRegex(ValueError, 'R'):
            satellites_used(stat, 'GR', self.manager.cancel)
        self.assertEqual(satellites_used(stat, 'G', self.manager.cancel), {'G': ['G01']})
