"""Fresh Linux processes exercise the exact downloaded/published student file sets."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[5]
BOOT = Path(__file__).resolve().parent


@unittest.skipUnless(sys.platform == 'linux', 'CloudShell and EC2 use Linux')
class FreshStudentImports(unittest.TestCase):
    def probe(self, code):
        prefix = f'''
import importlib.util,sys
from pathlib import Path
ROOT=Path({str(ROOT)!r})
spec=importlib.util.spec_from_file_location('classroom_probe', {str(BOOT/'classroom.py')!r})
classroom=importlib.util.module_from_spec(spec)
spec.loader.exec_module(classroom)
classroom.remote_source=lambda ref,path:(ROOT/path).read_bytes()
'''
        with tempfile.TemporaryDirectory() as work:
            result = subprocess.run([sys.executable,'-B','-c',prefix+code],cwd=work,
                env=dict(os.environ,AWS_EC2_METADATA_DISABLED='true'),capture_output=True,text=True,timeout=90)
        self.assertEqual(result.returncode,0,result.stderr+'\n'+result.stdout)
        self.assertIn('STUDENT_IMPORTS_OK',result.stdout)

    def test_student_cli_imports_only_downloaded_modules_including_resume_helpers(self):
        self.probe('''
from unittest.mock import Mock,patch
import tempfile,types
boto=types.ModuleType('boto3')
session=Mock()
session.client.return_value.get_caller_identity.return_value={'Account':'123456789012'}
boto.Session=Mock(return_value=session)
sys.modules['boto3']=boto
def exercise(args,screen,session,account,work):
 import install_teacher,web_progress,enroll_five_node_progress,classroom_checker,sg_exercise
 modules=(install_teacher,web_progress,enroll_five_node_progress,classroom_checker,sg_exercise)
 downloaded=Path(install_teacher.__file__).parent
 assert all(Path(m.__file__).parent==downloaded for m in modules)
 assert set(p.name for p in downloaded.iterdir())=={m.__name__+'.py' for m in modules}
 assert callable(install_teacher.find_stack) and callable(install_teacher.read_private)
 assert callable(web_progress.ProgressHttpError) and callable(enroll_five_node_progress.encrypt)
 assert callable(classroom_checker.checker_archive) and callable(classroom_checker.provision)
 assert callable(sg_exercise.prepare)
 return '192.0.2.10'
with tempfile.TemporaryDirectory() as home,patch.object(classroom.Path,'home',return_value=Path(home)),patch.object(sys.stdin,'isatty',return_value=True),patch.object(classroom,'student_run',side_effect=exercise):
 sys.argv=['classroom.py','student','--lang','en','--ref','a'*40]
 assert classroom.main()==0
print('STUDENT_IMPORTS_OK')
''')

    def test_checker_package_imports_real_entry_point_and_deferred_check_dependencies(self):
        self.probe(f'''
import tempfile,zipfile
sys.path.insert(0,{str(BOOT)!r})
from classroom_checker import checker_archive
raw=checker_archive(lambda path:(ROOT/path).read_bytes())
sys.path.remove({str(BOOT)!r})
with tempfile.TemporaryDirectory() as target:
 import io
 with zipfile.ZipFile(io.BytesIO(raw)) as archive:archive.extractall(target)
 sys.path.insert(0,target)
 import index,student_checker_handler,assessment_observation,transport,remote_guest,system_observer,db_observer,special_checks,setup_internal_ssh,aws_readiness,registry
 assert callable(index.handler) and index.handler is student_checker_handler.handler
 assert callable(transport.ssm_command) and callable(aws_readiness.verify)
 assert registry.COURSE_MAXIMUM==123
 assert assessment_observation.ASSESSMENT==Path(target)
 assert assessment_observation.TEACHER==Path(target)
 for module in (index,remote_guest,system_observer,db_observer,setup_internal_ssh):
  assert Path(module.__file__).parent==Path(target)
print('STUDENT_IMPORTS_OK')
''')

    def test_ec2_downloaded_helpers_can_import_without_repository_paths(self):
        self.probe('''
import base64,shlex,tempfile
with tempfile.TemporaryDirectory() as target:
 def capture(ssm,node,shell):
  args=shlex.split(shell)
  assert node=='fictional-bastion'
  raw=base64.b64decode(args[args.index('printf')+2],validate=True)
  (Path(target)/Path(args[-1]).name).write_bytes(raw)
 classroom.command=capture
 classroom.deploy_guest('a'*40,None,{'bastion':'fictional-bastion'},'a'*40)
 sys.path.insert(0,target)
 import classroom_guest,node_bootstrap,payload_runtime,release_validation,internal_ssh_guest,progress_enrollment_guest,web_progress
 for module in (classroom_guest,node_bootstrap,payload_runtime,release_validation,internal_ssh_guest,progress_enrollment_guest,web_progress):
  assert Path(module.__file__).parent==Path(target)
print('STUDENT_IMPORTS_OK')
''')

    def test_student_portal_link_command_loads_only_its_downloaded_helpers(self):
        self.probe('''
from unittest.mock import Mock,patch
import tempfile,types
boto=types.ModuleType('boto3')
session=Mock()
session.client.return_value.get_caller_identity.return_value={'Account':'123456789012'}
boto.Session=Mock(return_value=session)
sys.modules['boto3']=boto
args=types.SimpleNamespace(ref='a'*40,lang='en',challenge='b'*64,lab_id=None)
with tempfile.TemporaryDirectory() as home,patch.object(classroom.Path,'home',return_value=Path(home)),patch.object(classroom,'reset_labs',return_value={}):
 try:classroom.student_link_code(args)
 except ValueError as error:assert str(error)=='NO_REGISTERED_STUDENT_LAB'
 else:raise AssertionError('An unregistered fictional Lab must be rejected')
 import install_teacher,lab_link_code
 assert Path(install_teacher.__file__).parent==Path(lab_link_code.__file__).parent
 assert callable(lab_link_code.signed_code)
print('STUDENT_IMPORTS_OK')
''')


if __name__=='__main__':
    unittest.main()
