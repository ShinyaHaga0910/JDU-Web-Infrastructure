"""Isolated Linux fixtures for the current exercise's four-character DB passwords."""
import contextlib
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path
import runpy
import tempfile
import unittest
from unittest.mock import patch

import database_secret
import db_observer
import registry
import system_observer

ROOT = Path(__file__).resolve().parents[5]
spec = importlib.util.spec_from_file_location('offline_policy_test', ROOT/'course/labs/resources/offline_assets.py')
assets = importlib.util.module_from_spec(spec)
spec.loader.exec_module(assets)


@unittest.skipUnless(hasattr(os, 'geteuid') and os.geteuid() == 0, 'isolated Linux root fixture')
class DatabasePasswordPolicy(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.target = self.root/'runtime.env'
        self.profiles = {'profiles': {'practice': dict(db_runtime_env=str(self.target),
            db_name='jdu_catalog_practice', runtime_role='catalog_practice_app')}}
        self.patch = patch.object(database_secret, 'REGISTRY', self.profiles)
        self.patch.start()
        self.addCleanup(self.patch.stop)

    def test_four_characters_save_and_observer_accepts_without_password_change(self):
        database_secret.save('practice', '1234')
        self.assertEqual(self.target.stat().st_mode & 0o777, 0o600)
        with patch.object(db_observer, 'REGISTRY', self.profiles):
            self.assertEqual(db_observer.read_runtime('practice')['DB_PASSWORD'], '1234')
        before = self.target.read_bytes()
        with self.assertRaises(FileExistsError):
            database_secret.save('practice', '5678')
        self.assertEqual(self.target.read_bytes(), before)

    def test_short_or_control_characters_are_not_written(self):
        for value in ('', '123', '1234\n', '1234\x7f'):
            with self.assertRaises(ValueError):
                database_secret.save('practice', value)
            self.assertFalse(self.target.exists())

    def test_complete_output_and_confirmation_error_do_not_print_secret(self):
        for values, success in ((['1234', '1234'], True), (['1234', '5678'], False)):
            if self.target.exists():
                self.target.unlink()
            output = io.StringIO()
            with patch.object(registry, 'REGISTRY', self.profiles), patch('getpass.getpass', side_effect=values), \
                    patch('sys.stdin.isatty', return_value=True), \
                    patch('sys.argv', ['database_secret.py', '--profile', 'practice']), contextlib.redirect_stdout(output):
                if success:
                    runpy.run_path(str(Path(database_secret.__file__)), run_name='__main__')
                else:
                    with self.assertRaises(SystemExit):
                        runpy.run_path(str(Path(database_secret.__file__)), run_name='__main__')
            text = output.getvalue()
            self.assertIn('Complete:' if success else 'Confirmation differs', text)
            self.assertNotIn('1234', text)
            self.assertNotIn('5678', text)

    def test_verified_app_overlay_accepts_four_rejects_three_and_is_hash_pinned(self):
        original = (ROOT/'development/01_roles/cyber_security/tools/web_lab_catalog/configuration.py').read_bytes()
        revised = assets.classroom_configuration(original)
        self.assertIn(hashlib.sha256(revised).hexdigest(), Path(system_observer.__file__).read_text())
        with self.assertRaises(ValueError):
            assets.classroom_configuration(original + b'\n')
        module = {}
        exec(compile(revised, '<fixture-configuration>', 'exec'), module)
        config = dict(DJANGO_SECRET_KEY='x'*50, DJANGO_ALLOWED_HOSTS='web.lab.test,admin.lab.test,10.20.1.20',
            DB_HOST='db.lab.test', DB_PORT='5432', DB_NAME='jdu_catalog_practice', DB_USER='catalog_practice_app',
            DB_PASSWORD='1234', DJANGO_STATIC_ROOT='/var/lib/jdu-catalog/static', CATALOG_SITE_NAME='Fixture')
        self.assertEqual(module['decode'](module['encode'](config, 'runtime'), 'runtime'), config)
        with self.assertRaises(ValueError):
            module['encode'](dict(config, DB_PASSWORD='123'), 'runtime')
        path = self.root/'configuration.py'
        path.write_bytes(original)
        path.chmod(0o644)
        assets.retain(path, revised, previous=original)
        assets.retain(path, revised, previous=original)
        self.assertEqual(path.read_bytes(), revised)
        path.write_bytes(b'user changes')
        with self.assertRaises(ValueError):
            assets.retain(path, revised, previous=original)


if __name__ == '__main__':
    unittest.main()
