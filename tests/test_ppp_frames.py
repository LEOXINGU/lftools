import tempfile
import unittest
from datetime import datetime
from pathlib import Path
from geocapt.ppp_frames import coordinates, transform, llh, xyz, VELOCITIES
from geocapt.ppp_signals import select_frequency


class FrameTests(unittest.TestCase):
    def test_grs80_round_trip(self):
        point = (-12.8, -38.5, 430.)
        for a, b in zip(point, llh(*xyz(*point))):
            self.assertAlmostEqual(a, b, places=6)

    def test_ibge_coefficients(self):
        point = (4000000, -4000000, -3000000)
        expected = (3999999.9976, -4000000.0047, -3000000.00935)
        for a, b in zip(expected, transform(point, 'IGc20', 'SIRGAS2000', 2026.7)):
            self.assertAlmostEqual(a, b, places=7)

    def test_incompatible(self):
        with self.assertRaises(ValueError):
            transform((1,2,3), 'unknown', 'SIRGAS2000', 2026.7)
        with self.assertRaises(ValueError):
            transform((1,2,3), 'IGc20', 'SIRGAS2000', 2015.)
        with self.assertRaises(ValueError):
            coordinates((51., 1., 0.), 'IGc20', 'SIRGAS2000', 'VEMOS2009', datetime(2026,9,2))

    def test_models(self):
        for model in VELOCITIES:
            result = coordinates((-7.1, -35.1, 10.), 'IGc20', 'SIRGAS2000', model, datetime(2026,9,2))
            self.assertEqual(result['epoch'], result['observation_epoch'] if model == 'None' else 2000.4)
            self.assertAlmostEqual(result['llh'][2], result['observation_llh'][2], places=5)

    def test_itrf2014(self):
        point = (4000000., 4000000., -3000000.)
        dt = 11
        source = [x*(1+0.42e-9)+d for x,d in zip(point, (0.0014,0.0009+dt*1e-4,-0.0014-dt*2e-4))]
        for a,b in zip(transform(source,'IGc20','ITRF2014',2026),point):
            self.assertAlmostEqual(a,b,places=6)

    def test_signal_selection(self):
        with tempfile.TemporaryDirectory() as tmp:
            obs = Path(tmp) / 'test.obs'
            header = ('     3.05'.ljust(60) + 'RINEX VERSION / TYPE\n' +
                      'G    6 C1C L1C C2W L2W C5Q L5Q'.ljust(60) + 'SYS / # / OBS TYPES\n' +
                      ' '.ljust(60) + 'END OF HEADER\n')
            rows = '> 2026 09 02 11 19 01.0000000  0  4\n'
            for i in range(4):
                rows += 'G0' + str(i+1) + ''.join(str(v).rjust(14)+'  ' for v in (1,1,1,0,1,1))+'\n'
            obs.write_text(header+rows)
            self.assertEqual(select_frequency(obs, 0, lambda: False)['pair'], 'L1/L5')
            self.assertEqual(select_frequency(obs, 3, lambda: False)['ionosphere'], 'brdc')
            self.assertEqual(select_frequency(obs, 4, lambda: False)['option'], 'l1+l2+l5+l6')
            with self.assertRaises(ValueError):
                select_frequency(obs, 3, lambda: False, 2)
            with self.assertRaises(ValueError):
                select_frequency(obs, 1, lambda: False)
            obs.write_text(header + rows.replace('             1  ' * 2 + '\n', '             0  ' * 2 + '\n'))
            self.assertEqual(select_frequency(obs, 0, lambda: False)['option'], 'l1')

    def test_no_gps_required(self):
        with tempfile.TemporaryDirectory() as tmp:
            obs = Path(tmp) / 'gal.obs'
            header = ('     3.05'.ljust(60) + 'RINEX VERSION / TYPE\n' +
                      'E    4 C1C L1C C7Q L7Q'.ljust(60) + 'SYS / # / OBS TYPES\n' +
                      ' '.ljust(60) + 'END OF HEADER\n')
            rows = '> 2026 09 02 11 19 01.0000000  0  4\n'
            for i in range(4):
                rows += 'E0' + str(i+1) + '             1  '*4 + '\n'
            obs.write_text(header + rows)
            result = select_frequency(obs, 0, lambda: False, systems='RECJ')
            self.assertEqual(result['observations'], {'R': 0, 'E': 4, 'C': 0, 'J': 0})
            self.assertEqual(result['option'], 'l1+l2')
