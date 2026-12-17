"""No PostgreSQL server or database operations required."""
from unittest import TestCase
from unittest.mock import patch
from geocapt import postgres as pg


class PostgreSQLTests(TestCase):
    def test_identifier(self):
        self.assertEqual(pg.identifier(' survey_01 '),'survey_01')
        for text in ('', 'bad;name', 'two names', '0start', 'bad.name', 'a'*64):
            with self.assertRaises(ValueError):
                pg.identifier(text)

    @patch.object(pg, 'executable', side_effect=lambda version, name: name)
    @patch.object(pg.subprocess, 'run')
    def test_client(self, run, exe):
        run.return_value.returncode = 0
        for statement in ('DROP DATABASE test1','ALTER DATABASE test1 RENAME TO test2',
                          'CREATE DATABASE test1 WITH TEMPLATE template1'):
            pg.run('16','name','localhost','5432',sql=[statement])
            self.assertEqual(run.call_args.args[0][-2:],['-c',statement])
            self.assertFalse(run.call_args.kwargs['shell'])
        for kind,command in [('backup','pg_dump'),('restore','psql')]:
            path='a folder/my file.sql'
            pg.run('16','name','localhost','5432',**{kind:path})
            self.assertEqual(run.call_args.args[0][0],command)
            self.assertIn(path,run.call_args.args[0])
        with self.assertRaises(ValueError):
            pg.run('16','name','localhost','5432','host=other',restore='x')
        run.reset_mock()
        pg.run('16','name','localhost','5432',raster=['a folder/test.tif','public.test'])
        self.assertEqual([c.args[0][0] for c in run.call_args_list],['raster2pgsql','psql'])
        run.reset_mock()
        run.return_value.returncode = 1
        self.assertEqual(pg.run('16','name','localhost','5432',raster=['file.tif']),1)
        self.assertEqual(run.call_count,1)
