"""Assemble the classroom launcher and AWS code packages from one commit."""
import argparse
import hashlib
import json
from pathlib import Path
import re
from runpy import run_path
import subprocess
import sys
from zipfile import ZipFile

DEVELOPMENT = Path(__file__).resolve().parent
ROOT = DEVELOPMENT.parent
PORTAL = DEVELOPMENT / 'web_portal_poc'
ASSESSMENT = DEVELOPMENT / '01_roles/cyber_security/tools/web_lab_assessment'
PACKAGES = (
    (ASSESSMENT / 'build_teacher.py', 'teacher-template.json'),
    (PORTAL / 'build_checker_package.py', 'checker.zip'),
    (PORTAL / 'build_portal_services_package.py', 'portal-services.zip'),
    (PORTAL / 'web/build_web_package.py', 'portal-web.zip'),
)
PORTAL_TEMPLATES = ('teacher-checker.template.json', 'student-checker.template.json',
                    'portal-services.template.json', 'web/portal-web.template.json')


def build(output):
    # The launcher fetches the commit from GitHub, so tracked local edits cannot
    # be included in the ZIPs alongside a launcher for different source bytes.
    subprocess.run(['git', 'diff', '--exit-code', '--quiet', 'HEAD', '--',
                    'development', 'course/curriculum.json'], cwd=ROOT, check=True)
    ref = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
    if not re.fullmatch('[0-9a-f]{40}', ref):
        raise ValueError('Expected a full Git commit')
    launcher = (DEVELOPMENT / 'setup-classroom.sh').read_text(encoding='utf-8')
    if launcher.count("\nref=''\n") != 1:
        raise ValueError('Cannot pin the classroom launcher')
    classroom_version = run_path(str(PORTAL / 'classroom_version.py'))['CURRENT']
    public_release = json.loads((DEVELOPMENT / 'classroom-release.json').read_bytes())
    if public_release != {'version': classroom_version} or f'source_ref=refs/tags/{classroom_version};' not in launcher:
        raise ValueError('Classroom release metadata, installed version, and update tag must agree')
    output.mkdir(parents=True)
    (output / 'setup-classroom.sh').write_text(
        launcher.replace("\nref=''\n", f"\nref='{ref}'\n"), encoding='utf-8', newline='\n')

    for builder, filename in PACKAGES:
        subprocess.run([sys.executable, '-B', str(builder), '--output', str(output / filename)], check=True)
    for relative in PORTAL_TEMPLATES:
        template = PORTAL / relative
        (output / template.name).write_bytes(template.read_bytes())

    grade_sources = ('registry.py', 'assessment-registry.json', 'grading.py', 'progress_api_v2.py')
    for filename, sources in (
        ('checker.zip', grade_sources + ('remote_guest.py', 'system_observer.py', 'transport.py', 'http_guest_v2.py', 'http_task_current.py')),
        ('portal-services.zip', grade_sources + ('grade_reader.py', 'teacher_progress.py', 'classroom_version.py')),
    ):
        with ZipFile(output / filename) as package:
            for source in sources:
                source_path = (PORTAL if source in ('grade_reader.py', 'teacher_progress.py', 'classroom_version.py') else ASSESSMENT) / source
                if package.read(source) != source_path.read_bytes():
                    raise ValueError(f'{filename} does not contain the current {source}')
    with ZipFile(output / 'portal-web.zip') as package:
        for source in ('checks.mjs', 'check-labels.json', 'check-points.json', 'router.mjs', 'teacher-progress.mjs',
                       'classroom-release.mjs', 'student-update.mjs'):
            if package.read(source) != (PORTAL / 'web' / source).read_bytes():
                raise ValueError(f'portal-web.zip does not contain the current {source}')

    manifest = {
        'commit': ref,
        'classroom_version': classroom_version,
        'sha256': {path.name: hashlib.sha256(path.read_bytes()).hexdigest() for path in sorted(output.iterdir())},
    }
    (output / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n', encoding='utf-8', newline='\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True, type=Path)
    build(parser.parse_args().output.resolve())
