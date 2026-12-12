"""Owned browser checks through real job/observer code with Moto and fake AWS."""
import copy
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from uuid import uuid4
from zipfile import ZipFile

import test_assessment_observation as observation_fixtures
from test_identity_grade import Bindings
from identity_keys import subject_key
from portal_checker_handler import serve
from student_checker_handler import StudentChecker
import build_checker_package


class BrowserChecksTest(unittest.TestCase):
    def setUp(self):
        f = observation_fixtures.ObservationTest()
        f.setUp()
        self.addCleanup(f.doCleanups)
        self.addCleanup(f.fixture.doCleanups)
        self.f, self.spec = f, f.spec
        self.spec['run_id'] = self.spec['job_id']
        self.pepper, self.subject = b'synthetic-pepper-for-test-only!!!', '98765432109876543210'
        self.person_pk = subject_key(self.subject, self.pepper)
        self.spec['owner_hash'] = self.person_pk.removeprefix('SUBJECT#')
        from assessment_command_jobs import sha
        f.snapshot['spec_sha256'] = sha(self.spec)
        self.config = {'state': {k: self.spec[k] for k in ('account', 'lab_id', 'deployment_id', 'release_id')},
            'baseline': {'nodes': {r: {'instance_id': v} for r, v in self.spec['instances'].items()}}}
        self.student = StudentChecker(self.config, f.fixture.db, 'jobs', None, None, None, f.fixture.ssm)
        self.student.snapshot = lambda spec: copy.deepcopy(f.snapshot)
        self.context = {k: self.spec[k] for k in ('account', 'lab_id', 'deployment_id')}
        self.context['connector'] = 'b' * 64
        self.meta = {'pk': 'LAB#' + self.spec['lab_id'], 'active': True, 'token_hash': 'c' * 64,
            **{k: self.spec[k] for k in ('lab_id', 'deployment_id', 'release_id', 'instances')}}
        self.approval = 'APPROVAL#' + 'd' * 64
        self.bindings = Bindings({
            (self.person_pk, 'BINDING'): {**self.context, 'active': True, 'token_hash': 'c' * 64, 'approval_pk': self.approval},
            ('LAB#' + self.spec['lab_id'], 'SUBJECT'): {'subject_pk': self.person_pk},
            ('LAB#' + self.spec['lab_id'], 'BINDING'): self.context,
            ('ACCOUNT#' + self.spec['account'], 'BINDING'): self.context,
            (self.approval, 'LAB'): {'active': True, 'bound_subject': self.person_pk,
                'grant': {**{k: self.meta[k] for k in ('lab_id', 'deployment_id', 'token_hash', 'instances')}, 'account': self.spec['account']}}})
        meta = self.meta
        class Grades:
            def get(self, pk, sk):
                return copy.deepcopy(meta) if pk == meta['pk'] and sk == 'META' else None
            def labs(self, lab):
                return [copy.deepcopy(meta)] if lab == meta['lab_id'] else []
        self.grades = Grades()
        self.calls = []
        outer = self
        class Client:
            def invoke(self, **kwargs):
                outer.calls.append(kwargs)
                event = json.loads(kwargs['Payload'])
                with patch('student_checker_handler.Observation', side_effect=f.observer):
                    answer = outer.student.serve(event)
                return {'StatusCode': 200, 'Payload': io.BytesIO(json.dumps(answer).encode())}
        self.client = Client()

    def call(self, operation='start', **extra):
        return serve({'subject': self.subject, 'operation': operation,
            'task_id': self.spec['task_id'], 'job_id': self.spec['job_id'], **extra},
            self.pepper, self.bindings, self.grades, self.client)

    def test_version_read_distinguishes_legacy_current_and_unreachable(self):
        from unittest.mock import Mock
        from student_checker_handler import handler
        self.config['state']['foundation'] = 'classroom'
        event = {'operation': 'classroom-version', 'subject': self.subject}

        def read(client):
            return serve(event, self.pepper, self.bindings, self.grades, client)

        from classroom_version import CURRENT
        self.assertEqual(read(self.client), {'status': 'ok', 'installed': 'v1.0', 'latest': CURRENT})
        client = Mock()
        with patch('student_checker_handler.runtime', return_value=self.student):
            def invoke(**args):
                payload = json.loads(args['Payload'])
                self.assertEqual(set(payload), {'operation', 'lab_id', 'deployment_id'})
                return {'StatusCode': 200, 'Payload': io.BytesIO(json.dumps(handler(payload, None)).encode())}
            client.invoke.side_effect = invoke
            self.assertEqual(read(client), {'status': 'ok', 'installed': CURRENT, 'latest': CURRENT})
        client.invoke.side_effect = OSError('temporary offline')
        self.assertEqual(read(client), {'status': 'unavailable'})
        client.reset_mock()
        event['subject'] = '1'
        self.assertEqual(read(client), {'status': 'unauthorized'})
        client.invoke.assert_not_called()
        self.assertEqual(self.f.fixture.ssm.sends, [])

    def test_real_job_flow_owned_check_to_saved_result_without_grade_changes(self):
        original = copy.deepcopy(self.meta)
        self.f.fixture.ssm.output = json.dumps(self.f.legacy_http())
        start = self.call()
        self.assertEqual(start['job']['phase'], 'observing')
        self.assertNotIn('result', self.call('result'))
        result = self.call('advance')
        self.assertEqual(result['status'], 'ok')
        self.assertEqual(result['job']['phase'], 'report_ready')
        self.assertEqual(result['result']['score']['raw_earned'], 8)
        self.assertFalse(result['result']['saved_grade_changed'])
        for _ in range(3):
            self.assertEqual(self.call('result')['result'], result['result'])
        self.assertEqual(len(self.f.fixture.ssm.sends), 1)
        self.assertEqual(self.meta, original)
        payload = json.loads(self.calls[0]['Payload'])
        self.assertEqual(payload['spec']['owner_hash'], self.spec['owner_hash'])
        self.assertNotIn(self.subject, json.dumps(payload))
        self.assertNotIn('token_hash', json.dumps(payload))
        self.assertTrue(self.calls[0]['FunctionName'].endswith(':function:jdu-web-check-' + self.spec['lab_id']))

    def test_unknown_identity_unapproved_and_revoked_never_invoke_student(self):
        self.assertEqual(self.call(subject='999')['status'], 'unauthorized')
        self.bindings.rows[(self.approval, 'LAB')]['active'] = False
        self.assertEqual(self.call()['status'], 'unauthorized')
        self.bindings.rows[(self.approval, 'LAB')]['active'] = True
        self.bindings.rows[(self.person_pk, 'BINDING')].pop('approval_pk')
        self.assertEqual(self.call()['status'], 'unauthorized')
        self.assertEqual(self.calls, [])

    def test_repeated_start_resumes_the_same_check_and_replay_cannot_dispatch_again(self):
        from assessment_command_jobs import sha
        self.student.snapshot = lambda spec: {**self.f.snapshot, 'spec_sha256': sha(spec)}
        ssm = self.f.fixture.ssm
        ssm.output = json.dumps(self.f.legacy_http())
        ssm.status = 'InProgress'
        self.assertEqual(self.call()['job']['phase'], 'observing')
        other = str(uuid4())
        self.assertEqual(self.call(task_id='P2', job_id=str(uuid4()))['status'], 'busy')
        again = self.call(job_id=other)
        self.assertTrue(again['resumed'])
        self.assertEqual((again['job']['job_id'], again['job']['phase']), (self.spec['job_id'], 'observing'))
        ssm.status = 'Success'
        finished = self.call(job_id=other)
        self.assertEqual(finished['job']['phase'], 'report_ready')
        self.assertEqual(self.call(job_id=other), finished)
        self.assertEqual(len(ssm.sends), 1)
        new_id = str(uuid4())
        fresh = self.call(job_id=new_id)
        self.assertEqual((fresh['job']['job_id'], fresh['job']['phase']), (new_id, 'observing'))
        self.assertEqual(len(ssm.sends), 2)

    def test_functional_preparation_resumes_its_parent_and_never_the_read_only_mode(self):
        from assessment_command_jobs import preparation_job_id
        original = {**self.spec, 'task_id': 'M5', 'check_mode': 'functional'}
        prepared = {**original, 'job_id': preparation_job_id(original['job_id']), 'check_mode': 'functional_prepare'}
        self.f.fixture.jobs.enqueue(prepared)
        new_id = str(uuid4())
        request = {**original, 'job_id': new_id, 'run_id': new_id}
        read_only = {k: v for k, v in request.items() if k != 'check_mode'}
        self.assertIsNone(self.student.resume_start(read_only))
        self.assertIsNone(self.student.resume_start({**request, 'owner_hash': 'b' * 64}))
        self.assertEqual(self.student.resume_start(request), original)
        with patch.object(self.student, 'run', return_value={'status': 'ok'}) as run:
            result = self.student.serve({'operation': 'start_or_resume', 'spec': request})
        self.assertTrue(result['resumed'])
        run.assert_called_once_with({'operation': 'advance', 'spec': original}, original)

    def test_teacher_start_falls_back_for_checkers_from_before_resume_support(self):
        from unittest.mock import Mock
        old = {'status': 'ok', 'job': {'job_id': self.spec['job_id'], 'task_id': self.spec['task_id'], 'phase': 'observing'}}
        self.client = Mock()
        self.client.invoke.side_effect = [
            {'StatusCode': 200, 'Payload': io.BytesIO(json.dumps(value).encode())}
            for value in ({'status': 'unauthorized'}, old)]
        self.assertEqual(self.call(), old)
        self.assertEqual([json.loads(call.kwargs['Payload'])['operation'] for call in self.client.invoke.call_args_list],
                         ['start_or_resume', 'start'])

    def test_no_free_targets_scores_shell_or_noncanonical_job_id(self):
        for extra in ({'command':'whoami'}, {'account':'999999999999'}, {'score':62}, {'job_id':'bad'}, {'task_id':'M7'}):
            self.assertEqual(self.call(**extra)['status'], 'unauthorized')
        self.assertEqual(self.calls, [])

    def test_get_cannot_create_job_and_student_fixed_deployment_is_enforced(self):
        self.assertEqual(self.call('result')['status'], 'unavailable')
        wrong = copy.deepcopy(self.spec)
        wrong['instances']['web'] = 'i-' + 'f' * 17
        self.assertEqual(self.student.serve({'operation':'start','spec':wrong})['status'], 'unavailable')
        self.assertEqual(self.f.fixture.ssm.sends, [])

    def test_lab_unavailable_does_not_send_or_create_grade(self):
        def unavailable(spec):
            raise PermissionError('synthetic-private-value')
        self.student.snapshot = unavailable
        self.assertEqual(self.call()['status'], 'unavailable')
        self.assertEqual(self.f.fixture.ssm.sends, [])
        self.assertNotIn('synthetic-private-value', json.dumps(self.call()))

    def test_functional_gateway_preserves_owner_and_forwards_only_encrypted_delivery(self):
        calls=[];job=self.spec['job_id'];sealed=__import__('base64').b64encode(b'x'*512).decode()
        class Client:
            def invoke(self,**kw):
                calls.append(kw);value=json.loads(kw['Payload'])
                return {'StatusCode':200,'Payload':io.BytesIO(json.dumps({'status':'ok','job':{
                    'job_id':job,'task_id':'M5','check_mode':'functional','phase':'observing'}}).encode())}
        self.client=Client()
        result=self.call('functional_start',task_id='M5',check_mode='functional',sealed_password=sealed)
        self.assertEqual(result['status'],'ok')
        sent=json.loads(calls[0]['Payload'])
        self.assertEqual(sent['sealed_password'],sealed)
        self.assertEqual(sent['spec']['check_mode'],'functional')
        self.assertEqual(sent['spec']['owner_hash'],self.spec['owner_hash'])
        self.assertNotIn('password',sent);self.assertNotIn(self.subject,json.dumps(sent))
        before=len(calls)
        self.assertEqual(self.call('functional_start',task_id='M5',check_mode='functional',password='PlainCanary')['status'],'unauthorized')
        self.assertEqual(self.call('start',task_id='M1',check_mode='functional')['status'],'unauthorized')
        self.assertEqual(len(calls),before)

    def test_package_flat_imports_pinned_assets_and_contains_no_configuration(self):
        with tempfile.TemporaryDirectory() as directory:
            archive = Path(directory) / 'checks.zip'
            build_checker_package.build(archive)
            with ZipFile(archive) as z:
                self.assertNotIn('CHECK_CONFIG', z.namelist())
                self.assertFalse(any('test_' in name or 'fixture' in name or 'private.json' in name for name in z.namelist()))
                z.extractall(Path(directory) / 'code')
            result = subprocess.run([sys.executable, '-B', '-c',
                'import sys,types; sys.modules.setdefault("pwd",types.ModuleType("pwd")); import student_checker_handler,portal_checker_handler,setup_internal_ssh,aws_readiness; from assessment_observation import ASSESSMENT,TEACHER; assert (ASSESSMENT/"assessment-registry.json").is_file(); assert (TEACHER/"http_task_guest.py").is_file()'],
                cwd=Path(directory) / 'code', capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)


if __name__ == '__main__':
    unittest.main()
