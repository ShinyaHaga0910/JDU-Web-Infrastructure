"""Update only verified classroom application files on the selected Web or DB server."""
import base64
import hashlib
import json
import os
from pathlib import Path
import stat
import sys


def apply(request, root=Path('/var/lib/jdu-web/lesson-resources-r1'),
          bootstrap=Path('/etc/jdu-web/bootstrap.json'), app=Path('/opt/jdu-catalog/app')):
    binding = json.loads(bootstrap.read_bytes())
    fields = ('lab_id', 'deployment_id', 'instance_id', 'role')
    if (os.geteuid() != 0 or request['role'] not in ('web', 'db')
            or any(request[k] != binding.get(k) for k in fields)):
        raise ValueError('UPDATE_WRONG_SERVER')
    source = base64.b64decode(request['helper'], validate=True)
    digest = hashlib.sha256
    if digest(source).hexdigest() != '8df98f2156b9759322434e25155fbff3f2d551a7cfbc024b0cc1ae723ec8bb0e':
        raise ValueError('UPDATE_UNRECOGNIZED_HELPER')
    helper = root/'offline_assets.py'
    staged = root/'app/configuration.py'
    installed = app/'configuration.py'
    candidates = [helper, staged]
    if request['role'] == 'web':
        candidates.append(installed)
    for path in candidates:
        if any(parent.is_symlink() for parent in (path, *path.parents)):
            raise ValueError('UPDATE_LINKED_FILE')
        if path.exists():
            info = path.stat()
            if not stat.S_ISREG(info.st_mode) or info.st_uid != 0 or info.st_nlink != 1 or stat.S_IMODE(info.st_mode) != 0o644:
                raise ValueError('UPDATE_UNSAFE_FILE')
    original_helper = helper.read_bytes()
    if original_helper != source and digest(original_helper).hexdigest() != '1d4738b785d8e4d885e40dd6138bef8cfe4bb4a771e8245b07f796e491dd6815':
        raise ValueError('UPDATE_UNRECOGNIZED_EXISTING_HELPER')
    module = {'__file__': str(helper), '__name__': 'approved_classroom_helper'}
    exec(compile(source, str(helper), 'exec'), module)
    registry = json.loads((root/'assessment-registry.json').read_bytes())
    original = module['unpack']((root/'catalog-app.tar.gz').read_bytes(), registry)['configuration.py']
    patched = module['classroom_configuration'](original)
    accepted = (original, module['previous_classroom_configuration'](original))
    existing = [p for p in candidates[1:] if p.exists()]
    if any(p.read_bytes() not in (*accepted, patched) for p in existing):
        raise ValueError('UPDATE_UNRECOGNIZED_CONFIGURATION')
    for path in existing:
        module['retain'](path, patched, previous=accepted)
    module['retain'](helper, source, previous=(original_helper,))
    return {'updated': True, 'role': request['role']}


if __name__ == '__main__':
    print(json.dumps(apply(json.load(sys.stdin))))
