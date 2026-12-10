"""Verify and unpack the provided app; optionally fetch signed wheels. Does not install or configure."""
import argparse
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import stat
import sys
import tarfile
import urllib.request

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent
APP_HASH = '212cc8faf7a37bf0b3227de69993f5e2c5fa4e403b9b815ce280bf408dd53d24'
CONFIGURATION_BASE_SHA256 = '427db320d4e6d700e296d6614b3b69ac26ae980bd11aab82afeb3b5dcece42e3'
DJANGO_SETTINGS_BASE_SHA256 = 'f8fc646989ba544d2c73d85643ad28638705a7c02c5a2e94301d598bc0ebc83b'

ADMIN_PASSWORD_INPUT = 'catalog/management/password_input.py'


def previous_classroom_configuration(raw):
    """Return the four-character classroom variant of the signed configuration."""
    if hashlib.sha256(raw).hexdigest() != CONFIGURATION_BASE_SHA256:
        raise ValueError('Unrecognized base configuration; no policy change applied')
    before = b"len(config['DB_PASSWORD']) < 16"
    if raw.count(before) != 1:
        raise ValueError('Unrecognized password policy')
    return raw.replace(before, b"len(config['DB_PASSWORD']) < 4")


def classroom_configuration(raw):
    """Allow reuse between DB roles while still confirming each password entry."""
    previous = previous_classroom_configuration(raw)
    before = (b"    if first != second or (phase == 'setup' and first == config['DB_PASSWORD']):\n"
              b"        raise ValueError('Password confirmation differs or setup/runtime passwords are identical')")
    if previous.count(before) != 1:
        raise ValueError('Unrecognized password confirmation')
    after = (b"    if first != second:\n"
             b"        print('CATALOG_CONFIGURATION_STOPPED=PasswordConfirmationMismatch')\n"
             b"        raise SystemExit(2)")
    return previous.replace(before, after)


def classroom_app_overlays(files):
    """Map verified app files to their classroom bytes and approved predecessors."""
    configuration = files['configuration.py']
    name = 'jdu_catalog/settings.py'
    django_settings = files[name]
    before = b"required('DB_PASSWORD',16)"
    if hashlib.sha256(django_settings).hexdigest() != DJANGO_SETTINGS_BASE_SHA256 or django_settings.count(before) != 1:
        raise ValueError('Unrecognized Django DB password policy')
    previous_settings = django_settings.replace(before, b"required('DB_PASSWORD',4)")
    start = previous_settings.index(b'AUTH_PASSWORD_VALIDATORS=')
    end = previous_settings.index(b'LANGUAGE_CODE=', start)
    classroom_settings = previous_settings[:start] + (
        b"AUTH_PASSWORD_VALIDATORS=[\n"
        b"    {'NAME':'django.contrib.auth.password_validation.MinimumLengthValidator','OPTIONS':{'min_length':4}}]\n"
    ) + previous_settings[end:]
    password_input = files[ADMIN_PASSWORD_INPUT]
    if hashlib.sha256(password_input).hexdigest() != 'b46f26c1a22ba4c5537652d45e6b125836c0235806e1d71310ea204862ff86bb':
        raise ValueError('Unrecognized admin password input')
    return {
        'configuration.py': (classroom_configuration(configuration),
                             (configuration, previous_classroom_configuration(configuration))),
        name: (classroom_settings, (django_settings, previous_settings)),
        ADMIN_PASSWORD_INPUT: (password_input.replace(b'12 or more characters', b'4 or more characters'),
                               (password_input,)),
    }


def unpack(raw, registry):
    if len(raw) > 4 * 1024 * 1024 or hashlib.sha256(raw).hexdigest() != APP_HASH or registry['application_archive_sha256'] != APP_HASH:
        raise ValueError('Wrong signed classroom app')
    files = {}
    with tarfile.open(fileobj=io.BytesIO(raw), mode='r:gz') as archive:
        for item in archive:
            path = PurePosixPath(item.name)
            name = item.name.removeprefix('jdu-catalog/')
            if (not item.name.startswith('jdu-catalog/') or not item.isfile() or name in files
                    or any(x in ('', '.', '..') for x in name.split('/')) or '\\' in name or ':' in name
                    or not 0 <= item.size <= 262144 or len(files) >= 100):
                raise ValueError('Unsafe classroom archive')
            files[name] = archive.extractfile(item).read()
    manifest = json.loads(files['APP-MANIFEST.json'])
    if manifest != registry['application_manifest'] or set(files) != {x['path'] for x in manifest['files']} | {'APP-MANIFEST.json'}:
        raise ValueError('Wrong app inventory')
    for item in manifest['files']:
        raw = files[item['path']]
        if (len(raw), hashlib.sha256(raw).hexdigest()) != (item['size_bytes'], item['sha256']):
            raise ValueError('App resource differs')
    return files


def retain(path, raw, *, previous=()):
    if any(parent.is_symlink() for parent in (path, *path.parents)):
        raise ValueError('Linked resources refused')
    if path.exists():
        if not path.is_file() or path.read_bytes() != raw:
            s = path.lstat()
            if (not stat.S_ISREG(s.st_mode) or s.st_uid != 0 or stat.S_IMODE(s.st_mode) != 0o644
                    or s.st_nlink != 1 or path.read_bytes() not in previous):
                raise ValueError('Different existing resource retained')
            staged = path.with_name(path.name + '.policy-new')
            with os.fdopen(os.open(staged, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o644), 'wb') as f:
                os.fchmod(f.fileno(), 0o644)
                f.write(raw)
            os.replace(staged, path)
        return
    path.parent.mkdir(mode=0o755, parents=True, exist_ok=True)
    with os.fdopen(os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o644), 'wb') as f:
        os.fchmod(f.fileno(), 0o644)
        f.write(raw)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--wheels', action='store_true')
    a = p.parse_args()
    if os.geteuid() != 0 or ROOT != Path('/var/lib/jdu-web/lesson-resources-r1'):
        raise ValueError('Use the public resource directory on your registered Web or DB server')
    b = json.loads(Path('/etc/jdu-web/bootstrap.json').read_text())
    if b['role'] not in ('web', 'db') or a.wheels and b['role'] != 'web':
        raise ValueError('Wheels are for the Web server only')
    registry = json.loads((ROOT / 'assessment-registry.json').read_text())
    files = unpack((ROOT / 'catalog-app.tar.gz').read_bytes(), registry)
    overlays = classroom_app_overlays(files)
    for name, raw in files.items():
        desired, previous = overlays.get(name, (raw, ()))
        retain(ROOT / 'app' / name, desired, previous=previous)
    print('Complete: Application and SQL files are ready.')
    print('PUBLIC_APP_RESOURCES_VERIFIED')
    if not a.wheels:
        return
    if (ROOT / 'classroom-python-packages.json').is_file():
        # The CloudShell installer staged this lock from the same immutable GitHub commit.
        wheels = json.loads((ROOT / 'classroom-python-packages.json').read_text())
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        prefix = 'http://10.20.2.30/releases/' + b['release_id'] + '/artifacts/python/wheelhouse/'
        for wheel in wheels:
            name, size = wheel['filename'], wheel['size_bytes']
            if Path(name).name != name or not name.endswith('.whl') or not 0 < size <= 32 * 1024 * 1024:
                raise ValueError('Unsafe wheel lock')
            with opener.open(prefix + name, timeout=45) as response:
                raw = response.read(size + 1)
            if len(raw) != size or hashlib.sha256(raw).hexdigest() != wheel['sha256']:
                raise ValueError('Offline wheel differs from the GitHub lock')
            retain(ROOT / 'wheels' / name, raw)
        retain(ROOT / 'requirements.lock', (ROOT / 'classroom-requirements.lock').read_bytes())
        print('OFFLINE_WHEELS_READY=' + str(len(wheels)) + '; pip has not been run')
        return
    sys.path.insert(0, '/usr/local/lib/jdu-web/' + b['release_id'])
    from payload_runtime import signed_manifest
    _, sums = signed_manifest('/var/lib/jdu-web/initial/client-metadata', '/var/lib/jdu-web/initial/archive-key.asc',
        b['fingerprint'], b['release_id'], allow_package_candidate=True)
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    prefix = 'http://10.20.2.30/releases/' + b['release_id'] + '/'
    def fetch(name, limit):
        with opener.open(prefix + name, timeout=45) as response:
            raw = response.read(limit + 1)
            if response.status != 200 or len(raw) > limit or hashlib.sha256(raw).hexdigest() != sums[name]:
                raise ValueError('Signed offline resource differs')
        return raw
    lock = fetch('artifacts/python/requirements.lock', 65536)
    wheels = json.loads(fetch('manifests/python-packages.json', 65536))
    for wheel in wheels:
        name = wheel['filename']
        if Path(name).name != name or not name.endswith('.whl'):
            raise ValueError('Unsafe wheel name')
        retain(ROOT / 'wheels' / name, fetch('artifacts/python/wheelhouse/' + name, wheel['size_bytes']))
    retain(ROOT / 'requirements.lock', lock)
    print('SIGNED_OFFLINE_WHEELS_READY=' + str(len(wheels)) + '; pip has not been run')


if __name__ == '__main__':
    main()
