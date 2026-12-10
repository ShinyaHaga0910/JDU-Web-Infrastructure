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
import types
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
        previous = assets.previous_classroom_configuration(original)
        revised = assets.classroom_configuration(original)
        self.assertIn(hashlib.sha256(revised).hexdigest(), Path(system_observer.__file__).read_text())
        self.assertIn(hashlib.sha256(previous).hexdigest(), Path(system_observer.__file__).read_text())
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
        for old in (original, previous, revised):
            path.write_bytes(old)
            path.chmod(0o644)
            assets.retain(path, revised, previous=(original, previous))
            self.assertEqual(path.read_bytes(), revised)
        path.write_bytes(b'user changes')
        with self.assertRaises(ValueError):
            assets.retain(path, revised, previous=(original, previous))
        self.assertEqual(path.read_bytes(), b'user changes')

    def test_setup_accepts_runtime_password_and_rejects_confirmation_mismatch(self):
        original = (ROOT/'development/01_roles/cyber_security/tools/web_lab_catalog/configuration.py').read_bytes()
        revised = assets.classroom_configuration(original)
        module = {}
        exec(compile(revised.replace(b"Path('/etc/jdu-catalog')", f"Path({str(self.root)!r})".encode()),
                     '<fixture-configuration>', 'exec'), module)
        profiles = self.root/'profiles'
        profiles.mkdir(mode=0o700)
        runtime = dict(DJANGO_SECRET_KEY='x'*50, DJANGO_ALLOWED_HOSTS='web.lab.test,admin.lab.test,10.20.1.20',
            DB_HOST='db.lab.test', DB_PORT='5432', DB_NAME='jdu_catalog_practice', DB_USER='catalog_practice_app',
            DB_PASSWORD='1234', DJANGO_STATIC_ROOT='/var/lib/jdu-catalog/static', CATALOG_SITE_NAME='Fixture')
        for path in (self.root/'app.env', profiles/'practice.app.env'):
            module['private_create'](path, runtime, 'runtime')
        with patch('sys.argv', ['configuration.py', 'create-setup', '--profile', 'practice']), \
             patch('sys.stdin.isatty', return_value=True), contextlib.redirect_stdout(io.StringIO()) as output:
            with patch('getpass.getpass', side_effect=['1234', '5678']), self.assertRaises(SystemExit) as caught:
                module['main']()
            self.assertEqual(caught.exception.code, 2)
            self.assertIn('PasswordConfirmationMismatch', output.getvalue())
            self.assertFalse((self.root/'setup.env').exists())
            self.assertFalse((profiles/'practice.setup.env').exists())
            with patch('getpass.getpass', side_effect=['1234', '1234']):
                module['main']()
        setup = module['private_read'](self.root/'setup.env', 'setup')
        self.assertEqual((setup['DB_USER'], setup['DB_PASSWORD']), ('catalog_practice_setup', '1234'))
        self.assertEqual(module['private_read'](self.root/'app.env', 'runtime'), runtime)
        self.assertNotIn('1234', output.getvalue())
        self.assertNotIn('5678', output.getvalue())

    def test_django_settings_use_the_same_four_character_db_minimum(self):
        app = ROOT/'development/01_roles/cyber_security/tools/web_lab_catalog'
        name = 'jdu_catalog/settings.py'
        names = ('configuration.py', name, assets.ADMIN_PASSWORD_INPUT)
        files = {path: (app/path).read_bytes() for path in names}
        overlays = assets.classroom_app_overlays(files)
        revised, previous = overlays[name]
        self.assertEqual(previous, (files[name], files[name].replace(b"required('DB_PASSWORD',16)",
                                                                   b"required('DB_PASSWORD',4)")))
        password_input, _ = overlays[assets.ADMIN_PASSWORD_INPUT]
        self.assertIn(b'4 or more characters', password_input)
        self.assertIn(hashlib.sha256(password_input).hexdigest(), Path(system_observer.__file__).read_text())
        self.assertIn(hashlib.sha256(revised).hexdigest(), Path(system_observer.__file__).read_text())
        with self.assertRaises(ValueError):
            assets.classroom_app_overlays({**files, name: files[name]+b'\n'})
        exception = type('ImproperlyConfigured', (Exception,), {})
        settings_env = dict(DJANGO_SECRET_KEY='x'*50, DJANGO_ALLOWED_HOSTS='web.lab.test,admin.lab.test,10.20.1.20',
                            DB_HOST='db.lab.test', DB_NAME='jdu_catalog_practice')
        with patch.dict('sys.modules', {'django.core.exceptions': types.SimpleNamespace(ImproperlyConfigured=exception)}):
            for user in ('catalog_practice_setup', 'catalog_practice_app'):
                with patch.dict(os.environ, dict(settings_env, DB_USER=user, DB_PASSWORD='1234'), clear=True):
                    settings = {'__file__': str(app/name)}
                    exec(compile(revised, str(app/name), 'exec'), settings)
                    self.assertEqual(settings['DATABASES']['default']['PASSWORD'], '1234')
                    self.assertEqual(settings['AUTH_PASSWORD_VALIDATORS'], [{
                        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
                        'OPTIONS': {'min_length': 4},
                    }])
                    with patch.dict(os.environ, {'DB_PASSWORD': '123'}), self.assertRaisesRegex(exception, 'DB_PASSWORD'):
                        exec(compile(revised, str(app/name), 'exec'), settings)


if __name__ == '__main__':
    unittest.main()
