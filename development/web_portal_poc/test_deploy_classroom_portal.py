"""Exercise the operator entry point without paths supplied by other test fixtures."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


class FreshTeacherRegistration(unittest.TestCase):
    def test_teacher_registration_from_a_clean_process_and_unrelated_working_directory(self):
        portal = Path(__file__).resolve().parent
        probe = '''
import sys
from unittest.mock import Mock
sys.path.insert(0, PORTAL)
import deploy_classroom_portal as deploy
from prepare_teacher_access import get
import progress_api
import registry
from pathlib import Path
assert Path(progress_api.__file__).resolve() == Path(PORTAL).parent/'01_roles/cyber_security/tools/web_lab_teacher/progress_api.py'
assert Path(registry.__file__).resolve() == Path(PORTAL).parent/'01_roles/cyber_security/tools/web_lab_assessment/registry.py'
session = Mock()
db = Mock()
secret = Mock()
session.client.side_effect = lambda name: db if name == 'dynamodb' else secret if name == 'secretsmanager' else Mock()
secret.get_secret_value.return_value = {'SecretString':'11'*32}
db.get_item.return_value = {}
deploy.read_stack = lambda cfn,name: {'Outputs': [
 {'OutputKey':'TableName','OutputValue':'fictional-bindings'},
 {'OutputKey':'SubjectKeySecretArn','OutputValue':'fictional-key'}]}
deploy.approve_classroom_teacher(session,'teacher@jdu.uz','a'*64)
assert db.put_item.call_count == 1
row = db.put_item.call_args.kwargs['Item']
assert row['active'] == {'BOOL':True}
assert row['classroom_scope'] == {'S':'a'*64}
db.get_item.return_value = {'Item':row}
deploy.approve_classroom_teacher(session,'teacher@jdu.uz','a'*64)
assert db.put_item.call_count == 1
print('FRESH_TEACHER_REGISTRATION_OK')
'''.replace('PORTAL', repr(str(portal)))
        with tempfile.TemporaryDirectory() as work:
            result = subprocess.run([sys.executable, '-B', '-c', probe], cwd=work,
                env=dict(os.environ, AWS_EC2_METADATA_DISABLED='true'),
                capture_output=True, text=True, timeout=30)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('FRESH_TEACHER_REGISTRATION_OK', result.stdout)


if __name__ == '__main__':
    unittest.main()
