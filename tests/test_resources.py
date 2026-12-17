import hashlib
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from geocapt.resource_manager import BASE, Cancelled, ResourceManager


class ResourcesTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix='GNSS perfil ')
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.manager = ResourceManager(self.root)
        self.key = 'hgeohnor2020_imbituba'
        self.files = self.manager.entries[self.key]['files']
        for i, f in enumerate(self.files):
            data = bytes([i]) * 16
            f.update(size=16, sha256=hashlib.sha256(data).hexdigest())
            (self.root / f['name']).write_bytes(data)

    def install(self):
        self.assertTrue(self.manager.install(self.key, offline=self.root))

    def test_no_startup_writes(self):
        self.assertIsNone(self.manager.locate(self.key))
        self.assertFalse((self.root / 'lftools-resources').exists())

    def test_installed_models(self):
        self.assertEqual(self.manager.installed_models(), {})
        self.install()
        self.assertEqual(self.manager.installed_models('magnetic'), {})
        self.assertEqual(list(self.manager.installed_models('vertical')), [self.key])
        self.manager.locate(self.key)[1].write_bytes(b'x' * 16)
        self.assertEqual(self.manager.installed_models(), {})

    def test_cache_across_instances(self):
        self.install()
        other = ResourceManager(self.root)
        other.entries[self.key]['files'] = self.files
        self.assertFalse(other.install(self.key, fetch=lambda *_: self.fail()))
        other.locate(self.key)[0].write_bytes(b'broken')
        self.assertIsNone(other.locate(self.key))
        self.assertTrue(other.install(self.key, offline=self.root))

    def test_failed_replacement(self):
        self.install()
        before = self.manager.locate(self.key)
        (self.root / self.files[1]['name']).write_bytes(b'x' * 16)
        with self.assertRaises(ValueError):
            self.manager.install(self.key, force=True, offline=self.root)
        self.assertEqual(before, self.manager.locate(self.key))
        self.assertFalse(list(self.root.rglob('pending-*')))

    def test_cancel(self):
        self.manager.cancel = lambda: bool(list(self.root.rglob('pending-*')))
        with self.assertRaises(Cancelled):
            self.install()
        self.assertIsNone(self.manager.locate(self.key))
        self.assertFalse(list(self.root.rglob('pending-*')))

    def test_offline_never_uses_network(self):
        (self.root / self.files[1]['name']).unlink()
        with self.assertRaises(FileNotFoundError):
            self.manager.install(self.key, offline=self.root, fetch=lambda *_: self.fail())

    def test_size_limit(self):
        with self.assertRaises(ValueError):
            self.manager.install(self.key, fetch=lambda *_: [bytes(17)])
        self.assertIsNone(self.manager.locate(self.key))

    def test_unsafe_name(self):
        self.files[0]['name'] = '../escape.tif'
        with self.assertRaises(ValueError):
            self.install()

    def test_untrusted_url(self):
        self.files[0]['url'] = BASE + 'other/file.tif'
        with self.assertRaises(ValueError):
            self.manager.install(self.key, fetch=lambda *_: self.fail())

    def test_no_archives(self):
        with self.assertRaises(ValueError):
            self.manager.install('rnxcmp-windows-x64', offline=self.root)

    def test_external(self):
        with patch('platform.system', return_value='Windows'), patch('platform.machine', return_value='AMD64'):
            commands = self.manager.entries['rnxcmp-windows-x64']['commands']
            for name in commands:
                p = self.root / name
                p.write_bytes(b'fixture')
                p.chmod(0o755)
                commands[name] = hashlib.sha256(b'fixture').hexdigest()
            self.assertEqual(set(self.manager.external('rnxcmp', self.root)), {'crx2rnx','rnx2crx'})
            p.write_bytes(b'corrupt')
            with self.assertRaises(ValueError):
                self.manager.external('rnxcmp', self.root)

    def test_targets(self):
        for system, cpu, target in [('Windows','AMD64','windows-x64'),
                                    ('Linux','x86_64','linux-x64'),
                                    ('Linux','aarch64','linux-arm64'),
                                    ('Darwin','x86_64','macos-x64'),
                                    ('Darwin','arm64','macos-arm64')]:
            with patch('platform.system', return_value=system), patch('platform.machine', return_value=cpu):
                self.assertEqual(self.manager.native_target(), target)
                for engine in ('rtklib-ex','rnxcmp'):
                    entry = self.manager.engine_entry(engine)
                    if engine == 'rtklib-ex' and target == 'macos-arm64':
                        self.assertIsNone(entry)
                    else:
                        self.assertTrue(entry['files'][0]['url'].endswith(target+'.zip'))

    @patch('platform.system', return_value='Windows')
    @patch('platform.machine', return_value='AMD64')
    def test_engine_locations(self, *_):
        mgr = self.manager
        default = mgr.engine_folder('rnxcmp')
        self.assertFalse(default.exists())
        self.assertFalse(mgr.configure_engine('rnxcmp', default))
        self.assertTrue(default.is_dir())
        custom = self.root / 'GNSS externo'
        self.assertFalse(mgr.configure_engine('rnxcmp', custom))
        self.assertFalse(custom.exists())
        self.assertEqual(ResourceManager(self.root).engine_folder('rnxcmp'), custom)
        (default / 'crx2rnx.exe').write_bytes(b'bad')
        with self.assertRaises((ValueError, FileNotFoundError)):
            mgr.configure_engine('rnxcmp', default)
        self.assertEqual(mgr.engine_folder('rnxcmp'), custom)
        with self.assertRaises(ValueError):
            mgr.configure_engine('rnxcmp', '../relative')

    def test_bad_pointer(self):
        self.install()
        (self.manager._base(self.key) / 'current').write_bytes(b'../../other')
        self.assertIsNone(self.manager.locate(self.key))

    def test_link(self):
        with patch('geocapt.resource_manager.stat.S_ISLNK', return_value=True):
            with self.assertRaises(ValueError):
                self.manager.locate(self.key, self.root)

    def test_pinned_download_rejects_mismatch(self):
        with patch.object(self.manager, 'native_target', return_value='windows-x64'):
            asset = self.manager.engine_entry('rtklib-ex')['files'][0]
            with self.assertRaisesRegex(ValueError, 'SHA-256'):
                self.manager.install_engine('rtklib-ex', fetch=lambda *_: [bytes(asset['size'])])
            self.assertFalse(list(self.root.rglob('pending-*')))
            self.assertFalse(list(self.root.rglob('*.exe')))

    def test_zip_validation(self):
        from zipfile import ZipFile, ZipInfo
        archive = self.root / 'test.zip'
        link = ZipInfo('convbin.exe')
        link.external_attr = 0o120777 << 16
        for names in (['../convbin.exe'], ['convbin.exe'], [link, 'rnx2rtkp.exe'],
                      ['convbin.exe', 'rnx2rtkp.exe'],
                      ['convbin.exe', 'a/convbin.exe', 'rnx2rtkp.exe']):
            with ZipFile(archive, 'w') as z:
                for name in names:
                    z.writestr(name, b'wrong format')
            with patch.object(self.manager, 'native_target', return_value='windows-x64'):
                with self.assertRaises(ValueError):
                    self.manager.install_engine('rtklib-ex', archive=archive)
                self.assertIsNone(self.manager.manual_rtklib())
                self.assertFalse(list(self.root.rglob('*.exe')))

    def test_install_engine_cache_and_rollback(self):
        from zipfile import ZipFile
        mgr = self.manager
        with patch.object(mgr, 'native_target', return_value='linux-x64'):
            entry = mgr.engine_entry('rtklib-ex')
            asset = entry['files'][0]
            archive = self.root / asset['name']
            with ZipFile(archive, 'w') as z:
                for name in entry['commands']:
                    data = bytes.fromhex('7f454c460201') + bytes(12) + bytes([62, 0]) + name.encode()
                    entry['commands'][name] = hashlib.sha256(data).hexdigest()
                    z.writestr(name, data)
            data = archive.read_bytes()
            asset.update(size=len(data), sha256=hashlib.sha256(data).hexdigest())
            state, path, _ = mgr.install_engine('rtklib-ex', fetch=lambda *_: [data])
            self.assertEqual(state, 'installed')
            self.assertEqual(mgr.install_engine('rtklib-ex', fetch=lambda *_: self.fail())[0], 'cached')
            with self.assertRaises(ValueError):
                mgr.install_engine('rtklib-ex', force=True, fetch=lambda *_: [b'bad'])
            self.assertEqual(mgr.engine_folder('rtklib-ex'), path)
            self.assertEqual(len(mgr.external('rtklib-ex')), 2)
