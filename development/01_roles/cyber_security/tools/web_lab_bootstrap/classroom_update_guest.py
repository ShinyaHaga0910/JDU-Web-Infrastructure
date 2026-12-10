"""Update only verified classroom application files on the selected Web or DB server."""
import base64
import hashlib
import json
import os
import shutil
from pathlib import Path
import stat
import subprocess
import sys
import zlib


def apply(request, root=Path('/var/lib/jdu-web/lesson-resources-r1'),
          bootstrap=Path('/etc/jdu-web/bootstrap.json'), app=Path('/opt/jdu-catalog/app')):
    binding = json.loads(bootstrap.read_bytes())
    fields = ('lab_id', 'deployment_id', 'instance_id', 'role')
    if (os.geteuid() != 0 or request['role'] not in ('web', 'db')
            or any(request[k] != binding.get(k) for k in fields)):
        raise ValueError('UPDATE_WRONG_SERVER')
    source = zlib.decompress(base64.b64decode(request['helper'], validate=True))
    digest = hashlib.sha256
    if digest(source).hexdigest() != 'f359f53bc0f6cff1a316bb79bdd8ae2518c2b2875f1053b00569181d312d6c78':
        raise ValueError('UPDATE_UNRECOGNIZED_HELPER')
    helper = root/'offline_assets.py'
    for path in (helper, root/'catalog-app.tar.gz', root/'assessment-registry.json'):
        if any(parent.is_symlink() for parent in (path, *path.parents)):
            raise ValueError('UPDATE_LINKED_FILE')
        if path.exists():
            info = path.stat()
            if not stat.S_ISREG(info.st_mode) or info.st_uid != 0 or info.st_nlink != 1 or stat.S_IMODE(info.st_mode) != 0o644:
                raise ValueError('UPDATE_UNSAFE_FILE')
    original_helper = helper.read_bytes()
    if original_helper != source and digest(original_helper).hexdigest() not in {
        '1d4738b785d8e4d885e40dd6138bef8cfe4bb4a771e8245b07f796e491dd6815',
        '8df98f2156b9759322434e25155fbff3f2d551a7cfbc024b0cc1ae723ec8bb0e',
        '17a811f6e35b9185d9b4c6010726871f8f07b03258abe1f5141c12fcd2a5ddba',
        '4b700e81946016ed21cd2488553baf6bfc023d801d4a63298489fc693fbd16f5',
        '00be31df38751f84700d9dd17d05af57a3713ec21585ceb4d091be4d6fbe3061',
    }:
        raise ValueError('UPDATE_UNRECOGNIZED_EXISTING_HELPER')
    module = {'__file__': str(helper), '__name__': 'approved_classroom_helper'}
    exec(compile(source, str(helper), 'exec'), module)
    registry = json.loads((root/'assessment-registry.json').read_bytes())
    files = module['unpack']((root/'catalog-app.tar.gz').read_bytes(), registry)
    overlays = module['classroom_app_overlays'](files)
    locations = (root/'app', app) if request['role'] == 'web' else (root/'app',)
    prepared = set()
    for directory in locations:
        manifest = directory/'APP-MANIFEST.json'
        if manifest.is_symlink():
            raise ValueError('UPDATE_LINKED_FILE')
        if manifest.is_file() and manifest.read_bytes() == files['APP-MANIFEST.json']:
            prepared.add(directory)
    updates = {
        directory/name: (patched, accepted)
        for directory in locations for name, (patched, accepted) in overlays.items()
        if (directory/name).exists() or (name not in files and directory in prepared)
    }
    for path, (patched, accepted) in updates.items():
        for parent in path.parents:
            if parent.is_symlink():
                raise ValueError('UPDATE_LINKED_FILE')
            if parent.exists():
                info = parent.stat()
                if info.st_uid != 0 or (info.st_mode & 0o022 and not info.st_mode & stat.S_ISVTX):
                    raise ValueError('UPDATE_UNSAFE_DIRECTORY')
        if path.is_symlink():
            raise ValueError('UPDATE_LINKED_FILE')
        if path.exists():
            info = path.stat()
            if not stat.S_ISREG(info.st_mode) or info.st_uid != 0 or info.st_nlink != 1 or stat.S_IMODE(info.st_mode) != 0o644:
                raise ValueError('UPDATE_UNSAFE_FILE')
            if path.read_bytes() not in (*accepted, patched):
                raise ValueError('UPDATE_UNRECOGNIZED_CONFIGURATION')
    for path, (patched, accepted) in updates.items():
        module['retain'](path, patched, previous=accepted)
    module['retain'](helper, source, previous=(original_helper,))
    return {'updated': True, 'role': request['role']}


def grant_catalog_delete(root):
    patch = root/'app/sql/05_enable_catalog_delete.sql'
    if not patch.is_file():
        return
    if not shutil.which('psql') or not shutil.which('pg_isready'):
        raise ValueError('UPDATE_POSTGRESQL_CLIENT_REQUIRED')
    if subprocess.run(['pg_isready', '-q']).returncode != 0:
        raise ValueError('UPDATE_START_POSTGRESQL_FOR_CATALOG_PERMISSION')
    psql = ['runuser', '-u', 'postgres', '--', 'psql', '-X', '-v', 'ON_ERROR_STOP=1']
    profiles = subprocess.run(
        [*psql, '-At', '-d', 'postgres', '-c',
         "SELECT datname FROM pg_database WHERE datname IN ('jdu_catalog_practice', 'jdu_catalog')"],
        capture_output=True, text=True, check=True,
    )
    for database in profiles.stdout.splitlines():
        if database not in ('jdu_catalog_practice', 'jdu_catalog'):
            raise ValueError('UPDATE_UNKNOWN_CATALOG_DATABASE')
        subprocess.run([*psql, '-q', '-d', database], input=patch.read_bytes(), stdout=subprocess.DEVNULL, check=True)


if __name__ == '__main__':
    result = apply(json.load(sys.stdin))
    if result['role'] == 'db':
        grant_catalog_delete(Path('/var/lib/jdu-web/lesson-resources-r1'))
    if result['role'] == 'web' and Path('/etc/systemd/system/jdu-catalog.service').is_file():
        subprocess.run(['systemctl', 'try-restart', 'jdu-catalog.service'], check=True)
    print(json.dumps(result))
