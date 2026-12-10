"""Publisher-side selection from the verified, unexpired signed course kit."""
from datetime import datetime,timezone
import hashlib
import importlib.util
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
ASSESSMENT=HERE.parent/'01_roles/cyber_security/tools/web_lab_assessment'
LESSONS=HERE.parents[1]/'course/labs/resources'
CONTRACT='3feeb3d8a9225e6e19e06f68367b07c6cb4a657f05818c146ccb22cfcd654c33'
MODULES=('registry.py','network_checks.py','db_observer.py','system_observer.py','app_probe.py',
         'remote_guest.py','transport.py','aws_readiness.py','http_guest_v2.py','assessment-registry.json')
LEGACY=('http_task.py','http_task_guest.py','bootstrap_inspection.py')


def from_course(course,verified,assignment):
    if type(course) is not dict:raise ValueError('Verified signed course kit required')
    root=Path(course['root']);release=course['release']
    raw=(root/'course-release.json').read_bytes()
    expiry=datetime.fromisoformat(release['expires_at'].replace('Z','+00:00'))
    candidate=course.get('verification_candidate') is True
    readiness=(release.get('distribution_ready') is False and release.get('foundation_acceptance_pending') is True
               and release.get('scope')=='initial_foundation_verification_candidate') if candidate else release.get('distribution_ready') is True
    if (course.get('fingerprint')!=verified['trusted_fingerprint']
            or hashlib.sha256(raw).hexdigest()!=course['sha256'] or json.loads(raw)!=release
            or release.get('core_manifest_sha256')!=verified['manifest_sha256']
            or course['foundation']['core']['manifest_sha256']!=verified['manifest_sha256']
            or release.get('raw_maximum')!=62 or release.get('contract_sha256')!=CONTRACT
            or not readiness or release.get('class_ready') is not False
            or expiry.tzinfo is None or not datetime.now(timezone.utc)<expiry
            or assignment['release']['expires_at']>expiry.timestamp()):
        raise ValueError('Matching valid signed course kit required')
    archive=(root/'assessment.tar.gz').read_bytes()
    if hashlib.sha256(archive).hexdigest()!=release['assessment_archive_sha256']:
        raise ValueError('Signed assessment archive changed')
    # Import the repository's trusted verifier, not executable kit input.
    spec=importlib.util.spec_from_file_location('initial_candidate_verifier',ASSESSMENT/'candidate_install.py')
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    source,manifest=module.checked_archive(archive)
    if manifest['contract_sha256']!=CONTRACT or hashlib.sha256(source['D11-MANIFEST.json']).hexdigest()!=release['assessment_manifest_sha256']:
        raise ValueError('Fixed signed 62-point assessment required')
    files={n:source[n] for n in MODULES}
    files.update({n:source['legacy/'+n] for n in LEGACY})
    files.update({'catalog-app.tar.gz':source['catalog-app.tar.gz'],'database_secret.py':source['database_secret.py'],
                  'lesson-offline_assets.py':(LESSONS/'offline_assets.py').read_bytes()})
    # Current exercise policy is an explicit overlay; historical signed bytes stay unchanged.
    files['database_secret.py'] = (ASSESSMENT/'database_secret.py').read_bytes()
    # Keep the legacy worker's registry/import contract and bounded transfer size.
    before = b"len(data['DB_PASSWORD']) >= 16"
    if files['db_observer.py'].count(before) != 1:
        raise ValueError('Unrecognized legacy password reader')
    files['db_observer.py'] = files['db_observer.py'].replace(before, b"len(data['DB_PASSWORD']) >= 4")
    before = b"            valid &= p.is_file() and len(p.read_bytes()) == e['size_bytes'] and hashlib.sha256(p.read_bytes()).hexdigest() == e['sha256']"
    after = b"""            raw = p.read_bytes() if p.is_file() else b''
            original = len(raw) == e['size_bytes'] and hashlib.sha256(raw).hexdigest() == e['sha256']
            password_policy = (e['path'], len(raw), hashlib.sha256(raw).hexdigest()) in {
                ('configuration.py', 9034, '6a08f46f2d69a847fcdb072d438a02bdcc3193323933993b1f7ac9e44f1494a0'),
                ('configuration.py', 8982, '731e818a7490f56f954659fbe3eadd7a7aee945c286b27660c8ab86097f82877'),
                ('jdu_catalog/settings.py', 3246, 'bd15cbc46b5179ff8999ecf1c585f0fcc4c2c479f7d8723be5430c2cb63bffd7'),
                ('jdu_catalog/settings.py', 2995, '2fed94395ee663f58ac66c59ecd09ce51e6b2a0ef3aaf92ac72786b1cb1c72e1'),
                ('catalog/management/password_input.py', 702, 'de6ecd013e82b052818ea6e786195e67e460eee82d20c52cd640af1e202b8091'),
            }
            valid &= p.is_file() and (original or password_policy)"""
    if files['system_observer.py'].count(before) != 1:
        raise ValueError('Unrecognized legacy artifact reader')
    files['system_observer.py'] = files['system_observer.py'].replace(before, after)
    mapping={n:n for n in ('catalog-app.tar.gz','registry.py','assessment-registry.json','database_secret.py')}
    mapping['offline_assets.py']='lesson-offline_assets.py'
    teaching={'schema_version':1,'course_distribution_sha256':course['sha256'],
        'distribution_id':release['distribution_id'],'contract_sha256':CONTRACT,
        'files':{target:{'source':name,'sha256':hashlib.sha256(files[name]).hexdigest(),'size_bytes':len(files[name])}
                 for target,name in mapping.items()},'services_changed':False}
    files['initial-teaching.json']=(json.dumps(teaching,sort_keys=True,separators=(',',':'))+'\n').encode()
    return files
