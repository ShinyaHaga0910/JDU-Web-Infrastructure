import base64
import hashlib
from io import BytesIO
import json
from pathlib import Path
import os
import subprocess
import sys
import tempfile
import unittest
import zlib
from unittest.mock import Mock, patch
from zipfile import ZipFile
from botocore.exceptions import ClientError

from classroom_checker import checker_archive, provision

ROOT = Path(__file__).resolve().parents[5]


@unittest.skipUnless(sys.platform.startswith('linux'), 'Requires Bash')
class StudentConnectionTests(unittest.TestCase):
    def test_launcher_uses_commit_for_annotated_and_lightweight_tags_and_main(self):
        launcher = ROOT / 'development/setup-classroom.sh'
        release = json.loads((ROOT / 'development/classroom-release.json').read_text())['version']
        tag = 'refs/tags/' + release
        commit = 'a' * 40
        annotated = f'{"b"*40}\t{tag}\n{commit}\t{tag}^{{}}'
        with tempfile.TemporaryDirectory() as directory:
            env = dict(os.environ, PATH=directory + os.pathsep + os.environ['PATH'])
            for tool, script in {
                'git': '[[ "$1" == ls-remote && "$4" == "$EXPECTED" && "$5" == "$EXPECTED^{}" ]] || exit 1\necho "$REFS"',
                'curl': 'echo "$@"',
                'python3': 'echo "$@"',
            }.items():
                path = Path(directory, tool)
                path.write_text('#!/usr/bin/env bash\n' + script + '\n')
                path.chmod(0o700)
            for action, expected, refs in (
                ('student-update', tag, annotated),
                ('student-update', tag, f'{commit}\t{tag}'),
                ('student', 'refs/heads/main', f'{commit}\trefs/heads/main'),
                ('student-update', tag, f'{commit}\trefs/heads/main'),
            ):
                with self.subTest(action=action, refs=refs):
                    result = subprocess.run(['bash', str(launcher), action],
                        env=dict(env, EXPECTED=expected, REFS=refs), text=True, capture_output=True, timeout=10)
                    if expected not in refs:
                        self.assertNotEqual(result.returncode, 0)
                        self.assertEqual(result.stdout, '')
                    else:
                        self.assertEqual(result.returncode, 0, result.stderr)
                        self.assertIn('/' + commit + '/development/', result.stdout)
                        self.assertIn('--ref ' + commit, result.stdout)

    def test_portal_guidance_uses_the_shared_class_url_even_when_checker_is_missing(self):
        origin = 'https://testportal1.v1.lambda-web.us-east-1.on.aws'
        command = ['bash', str(ROOT / 'development/setup-classroom.sh'), 'student-check']
        with tempfile.TemporaryDirectory() as directory:
            aws = Path(directory, 'aws')
            aws.write_text('#!/usr/bin/env bash\n[[ "$2" == list-functions ]]\n', encoding='utf-8')
            aws.chmod(0o700)
            env = dict(os.environ, PATH=directory + os.pathsep + os.environ['PATH'])
            for language, link_hint, setup_hint in (
                ('ja', '初回登録', '教師の共通登録コード'),
                ('ru', 'Если Lab не привязана', 'общим кодом от преподавателя'),
                ('uz', 'Lab bog‘lanmagan bo‘lsa', 'o‘qituvchi bergan umumiy kod'),
            ):
                with self.subTest(language=language):
                    result = subprocess.run(
                        command + ['--lang', language, '--portal-url', origin + '/link?lang=ja'],
                        env=env, capture_output=True, text=True, timeout=10)
                    self.assertEqual(result.returncode, 1)
                    self.assertEqual(result.stdout.strip(), 'STUDENT_CHECK=no_checker')
                    self.assertIn(origin + '/checks?lang=' + language, result.stderr)
                    self.assertIn(link_hint, result.stderr)
                    self.assertIn(setup_hint, result.stderr)
                    inherited = subprocess.run(
                        command + ['--portal-url', origin + '/?lang=' + language],
                        env=env, capture_output=True, text=True, timeout=10)
                    self.assertEqual((inherited.returncode, inherited.stdout), (result.returncode, result.stdout))
                    self.assertEqual(inherited.stderr, result.stderr)

            lms = subprocess.run(command, env=env, capture_output=True, text=True, timeout=10)
            self.assertIn('LMSで教師から案内された採点ページ', lms.stderr)
            self.assertIn('初回登録', lms.stderr)

            invalid = subprocess.run(command + ['--portal-url', 'https://other.example.com'],
                                     env=env, capture_output=True, text=True, timeout=10)
            self.assertEqual(invalid.returncode, 2)
            self.assertEqual(invalid.stdout, '')

    def test_student_check_selects_only_its_checker_and_requires_ready_response(self):
        checker = 'jdu-web-check-lab-demo'
        cases = (
            ('', '', '', 'no_checker', False),
            (checker + '\njdu-web-check-lab-other', '', '', 'multiple_checkers', False),
            (checker, '{"StatusCode":200}', '{"status":"ready"}', 'ready', True),
            (checker, '{"StatusCode":200}', '{"status":"unavailable"}', 'unavailable', True),
            (checker, '{"StatusCode":200,"FunctionError":"Unhandled"}',
             '{"status":"ready"}', 'function_error', True),
            (checker, '{"StatusCode":200}', 'invalid response', 'function_error', True),
        )
        with tempfile.TemporaryDirectory() as directory:
            aws = Path(directory, 'aws')
            aws.write_text(r"""#!/usr/bin/env bash
set -eu
[[ "$1" == lambda && "$3" == --region && "$4" == us-east-1 ]]
case "$2" in
  list-functions) printf '%s\n' "$TEST_CHECKERS" ;;
  invoke)
    [[ "$5" == --function-name && "$6" == jdu-web-check-lab-demo ]]
    [[ "$9" == --payload && "${10}" == '{"operation":"installation-check"}' ]]
    touch "$TEST_INVOKED"
    printf '%s' "$TEST_RESPONSE" > "${@: -1}"
    printf '%s\n' "$TEST_METADATA"
    ;;
  *) exit 2 ;;
esac
""", encoding='utf-8')
            aws.chmod(0o700)
            marker = Path(directory, 'invoked')
            for names, metadata, response, status, invoked in cases:
                with self.subTest(status=status, response=response):
                    marker.unlink(missing_ok=True)
                    result = subprocess.run(
                        ['bash', str(ROOT / 'development/setup-classroom.sh'), 'student-check'],
                        stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=10,
                        env=dict(os.environ, PATH=directory + os.pathsep + os.environ['PATH'],
                                 TEST_CHECKERS=names, TEST_METADATA=metadata, TEST_RESPONSE=response,
                                 TEST_INVOKED=str(marker)))
                    self.assertEqual(result.stdout.strip(), f'STUDENT_CHECK={status}', result.stderr)
                    self.assertEqual(result.returncode, 0 if status == 'ready' else 1)
                    self.assertEqual(marker.exists(), invoked)


class CheckerSetupTests(unittest.TestCase):
    def test_security_group_practice_is_scoped_and_initialized_only_once(self):
        from sg_exercise import prepare
        cfn, ec2 = Mock(), Mock()
        account = '123456789012'
        resources = {'Vpc': 'vpc-00000000', 'WebSg': 'sg-00000001',
                     'DbSg': 'sg-00000002', 'BastionSg': 'sg-00000003'}

        def describe(*, StackName, LogicalResourceId):
            self.assertEqual(StackName, 'own-stack')
            return {'StackResourceDetail': {'PhysicalResourceId': resources[LogicalResourceId],
                    'ResourceType': 'AWS::EC2::' + ('VPC' if LogicalResourceId == 'Vpc' else 'SecurityGroup')}}

        def authorize(**values):
            if values.pop('DryRun', False):
                raise ClientError({'Error': {'Code': 'DryRunOperation'}}, 'Authorize')

        cfn.describe_stack_resource.side_effect = describe
        ec2.authorize_security_group_ingress.side_effect = authorize
        ec2.authorize_security_group_egress.side_effect = authorize
        groups = [{'GroupId': group, 'VpcId': resources['Vpc'], 'OwnerId': account}
                  for role, group in resources.items() if role != 'Vpc']
        ec2.describe_security_groups.return_value = {'SecurityGroups': groups}
        with tempfile.TemporaryDirectory() as directory:
            receipt = Path(directory, 'complete')
            groups[0]['OwnerId'] = '222222222222'
            with self.assertRaisesRegex(ValueError, 'SG_EXERCISE_SCOPE'):
                prepare(cfn, ec2, account, 'own-stack', receipt)
            ec2.authorize_security_group_ingress.assert_not_called()
            ec2.authorize_security_group_egress.assert_not_called()
            groups[0]['OwnerId'] = account
            prepare(cfn, ec2, account, 'own-stack', receipt)
            self.assertTrue(receipt.exists())
            prepare(cfn, ec2, account, 'own-stack', receipt)

        for method, wanted in (
            (ec2.authorize_security_group_ingress, [('WebSg','DbSg',8080), ('DbSg','BastionSg',5432)]),
            (ec2.authorize_security_group_egress, [('DbSg','WebSg',8080), ('BastionSg','DbSg',5432)]),
        ):
            self.assertEqual(len(method.call_args_list), 4)
            written = [call.kwargs for call in method.call_args_list if not call.kwargs.get('DryRun')]
            self.assertEqual([(entry['GroupId'], p['UserIdGroupPairs'][0]['GroupId'],
                               p['IpProtocol'], p['FromPort'], p['ToPort'])
                              for entry in written for p in entry['IpPermissions']],
                             [(resources[group], resources[peer], 'tcp', port, port)
                              for group, peer, port in wanted])

    def test_sg_checks_preserve_baseline_and_require_each_closure_at_its_own_task(self):
        assessment = str(ROOT / 'development/01_roles/cyber_security/tools/web_lab_assessment')
        with patch.object(sys, 'path', [assessment, *sys.path]):
            import aws_readiness
        groups = dict(WebSg='sg-web', DbSg='sg-db', BastionSg='sg-bastion')
        resources = {**groups, **{name: name for name in
                    ('SsmEndpoint', 'SsmMessagesEndpoint', 'PublicRoutes', 'PrivateRoutes', 'InternetGateway', 'Vpc')}}
        ec2, cfn, ssm = Mock(), Mock(), Mock()
        cfn.describe_stacks.return_value = {'Stacks': [{'Parameters': []}]}
        cfn.get_paginator.return_value.paginate.return_value = [{'StackResourceSummaries': [
            {'LogicalResourceId': name, 'PhysicalResourceId': value} for name, value in resources.items()]}]
        ssm.describe_instance_information.return_value = {'InstanceInformationList': [
            {'PingStatus': 'Online'} for _ in range(5)]}
        local = {'GatewayId': 'local', 'DestinationCidrBlock': '10.20.0.0/16'}
        ec2.describe_nat_gateways.return_value = {'NatGateways': []}
        ec2.describe_vpc_endpoints.return_value = {'VpcEndpoints': [{}]}
        ec2.describe_route_tables.side_effect = lambda RouteTableIds: {'RouteTables': [
            {'RouteTableId': side, 'Routes': [local, {'GatewayId': 'InternetGateway', 'DestinationCidrBlock': '0.0.0.0/0'}]
             if side == 'PublicRoutes' else [local]} for side in RouteTableIds]}
        template = {'Resources': {n: {'Properties': {}} for n in ('SsmEndpoint', 'SsmMessagesEndpoint')}}
        existing = {'IpProtocol': 'tcp', 'FromPort': 8080, 'ToPort': 8080,
                    'UserIdGroupPairs': [{'GroupId': groups['BastionSg']}]}
        expected = {name: {'ingress': set(), 'egress': set()} for name in groups}
        expected['WebSg']['ingress'] = aws_readiness.permissions([existing])
        actual = {name: {'GroupId': value, 'IpPermissions': [], 'IpPermissionsEgress': []}
                  for name, value in groups.items()}
        actual['WebSg']['IpPermissions'].append(existing)
        ec2.describe_security_groups.return_value = {'SecurityGroups': list(actual.values())}
        state = {'stack_id': 'own-stack', 'foundation': 'classroom'}

        from sg_exercise import rules
        exercise = {}
        for lesson, direction, group, peer, port in rules():
            entries = actual[group]['IpPermissions' if direction=='ingress' else 'IpPermissionsEgress']
            value = {'IpProtocol': 'tcp', 'FromPort': port, 'ToPort': port,
                     'UserIdGroupPairs': [{'GroupId': groups[peer]}]}
            entries.append(value)
            exercise.setdefault(lesson, []).append((entries, value))

        with patch.object(aws_readiness, 'LABELS', {}), \
             patch.object(aws_readiness, 'expected_permissions', return_value=expected), \
             patch.object(aws_readiness, 'ssm_endpoint_matches', return_value=True):
            verify = lambda task: aws_readiness.verify(ec2, cfn, ssm, state, template, {}, task_id=task)
            self.assertTrue(verify(None))  # student-check
            self.assertTrue(verify('P4'))
            self.assertFalse(verify('P6'))
            self.assertFalse(verify('M6'))
            for entries, value in exercise['P5']:
                entries.remove(value)
            self.assertTrue(verify('P6'))
            self.assertTrue(verify('M5'))  # displayed M4
            self.assertFalse(verify('M6'))
            for entries, value in exercise['M5']:
                entries.remove(value)
            self.assertTrue(verify('M6'))
            actual['WebSg']['IpPermissions'].remove(existing)
            self.assertFalse(verify('P4'))
            actual['WebSg']['IpPermissions'].append(existing)
            actual['WebSg']['IpPermissions'].append({**existing, 'FromPort': 8081, 'ToPort': 8081})
            self.assertFalse(verify('P6'))

    def test_archive_contains_canonical_student_handler_and_entry_point(self):
        archive = checker_archive(lambda path: (ROOT / path).read_bytes())
        with ZipFile(BytesIO(archive)) as package:
            for name, source in (('index.py', 'student_checker_entry.py'),
                                 ('student_checker_handler.py', 'student_checker_handler.py')):
                self.assertEqual(package.read(name), (ROOT / 'development/web_portal_poc' / source).read_bytes())

    def test_creates_checker_then_refuses_to_rebind_it_to_another_teacher(self):
        cfn, ec2, functions = Mock(), Mock(), Mock()
        session = Mock()
        session.client.side_effect = {'cloudformation': cfn, 'ec2': ec2, 'lambda': functions}.__getitem__
        ec2.describe_instances.return_value = {'Reservations': [{'Instances': [
            {'PrivateIpAddress': '10.20.1.20', 'BlockDeviceMappings': [{'Ebs': {'VolumeId': 'vol-web'}}]}]}]}
        stack = {'StackId': 'checker', 'StackStatus': 'CREATE_COMPLETE'}

        def create(**values):
            stack['Parameters'] = values['Parameters']
            stack['Template'] = values['TemplateBody']
            return {'StackId': stack['StackId']}

        cfn.create_stack.side_effect = create
        cfn.describe_stacks.return_value = {'Stacks': [stack]}
        cfn.get_template.side_effect = lambda **value: {'TemplateBody':
            stack['Template'] if value['StackName'] == 'checker' else {'Resources': {}}}
        cfn.describe_stack_resource.return_value = {'StackResourceDetail': {
            'ResourceType': 'AWS::Lambda::Function', 'PhysicalResourceId': 'jdu-web-check-lab-demo'}}
        archive = b'example zip'
        code_hash = base64.b64encode(hashlib.sha256(archive).digest()).decode()
        functions.get_function_configuration.side_effect = [
            {'CodeSha256': 'old', 'RevisionId': 'revision-1'},
            {'CodeSha256': code_hash, 'Handler': 'index.handler'}]
        functions.invoke.return_value = {'Payload': BytesIO(b'{"status":"ready"}')}
        state = {'lab_id': 'lab-demo', 'stack_id': 'foundation'}
        source = lambda path: (ROOT / path).read_bytes()
        with patch('classroom_checker.checker_archive', return_value=archive):
            provision(session, Mock(return_value=None), source, state, {'web': 'i-web'}, 'key', '123456789012')
            with self.assertRaisesRegex(ValueError, 'CHECKER_STACK_IDENTITY'):
                provision(session, Mock(return_value=stack), source, state, {'web': 'i-web'}, 'key', '222222222222')
        functions.update_function_code.assert_called_once_with(
            FunctionName='jdu-web-check-lab-demo', ZipFile=archive, RevisionId='revision-1')
        cfn.create_stack.assert_called_once()
        self.assertNotIn('ArtifactBucket', json.loads(stack['Template'])['Parameters'])

    def test_student_update_stamps_version_only_after_both_servers(self):
        sys.path.insert(0, str(ROOT/'development/web_portal_poc'))
        self.addCleanup(sys.path.remove, str(ROOT/'development/web_portal_poc'))
        from classroom_update import CURRENT, apply
        account, lab, deployment = '123456789012', 'lab-demo', 'deployment'
        name = 'jdu-web-check-' + lab
        cfn, ec2, ssm, functions = Mock(), Mock(), Mock(), Mock()
        session = Mock()
        session.client.side_effect = dict(cloudformation=cfn, ec2=ec2, ssm=ssm, **{'lambda': functions}).__getitem__
        cfn.describe_stack_resource.return_value = {'StackResourceDetail': {
            'PhysicalResourceId': name, 'ResourceType': 'AWS::Lambda::Function'}}
        state = dict(account=account, lab_id=lab, deployment_id=deployment, stack_id='foundation', foundation='classroom')
        functions.get_function_configuration.return_value = dict(
            FunctionArn=f'arn:aws:lambda:us-east-1:{account}:function:{name}', State='Active',
            Environment={'Variables': {'CHECK_CONFIG': json.dumps(dict(state=state, baseline={}))}})
        nodes = {'web': {'instance_id': 'i-web'}, 'db': {'instance_id': 'i-db'}}
        ssm.describe_instance_information.return_value = {'InstanceInformationList': [
            {'InstanceId': n['instance_id'], 'PingStatus': 'Online'} for n in nodes.values()]}
        events = []
        source = lambda path: (ROOT/path).read_bytes()

        def status(value):
            return {'StatusCode': 200, 'Payload': BytesIO(json.dumps(value).encode())}

        def command(client, instance, shell, *, seconds):
            events.append(instance)
            return json.dumps({'updated': True, 'role': instance.removeprefix('i-')})

        network = Mock()
        latest = status({'status': 'ok', 'version': CURRENT})
        functions.invoke.side_effect = [status({'status': 'ok', 'version': 'v1.2.2'}), latest]
        with patch('classroom_update.current_nodes', return_value=nodes), \
             patch('classroom_update.checker_archive', return_value=b'archive'), \
             patch('classroom_update.install_code', side_effect=lambda *_: events.append('checker')):
            self.assertEqual(apply(session, account, lab, {'StackId': 'foundation'}, deployment, source, command, prepare_network=network), CURRENT)
            self.assertEqual(events, ['i-web', 'i-db', 'checker'])
            events.clear()
            functions.invoke.side_effect = [
                status({'status': 'ok', 'version': 'v1.2.5'}), status({'status': 'ok', 'version': CURRENT})]
            self.assertEqual(apply(session, account, lab, {'StackId': 'foundation'}, deployment, source, command, prepare_network=network), CURRENT)
            self.assertEqual(events, ['checker'])
            self.assertEqual(network.call_count, 2)
            for version in ('v1.2.6', CURRENT):
                events.clear()
                functions.invoke.side_effect = [status({'status': 'ok', 'version': version}),
                                                status({'status': 'ok', 'version': CURRENT})]
                self.assertEqual(apply(session, account, lab, {'StackId': 'foundation'}, deployment,
                                       source, command, prepare_network=network), CURRENT)
                self.assertEqual(events, ['checker'])
                self.assertEqual(network.call_count, 2)
            events.clear()
            functions.invoke.side_effect = [status({'status': 'unauthorized'})]
            with self.assertRaisesRegex(ValueError, 'UPDATE_SERVER_VERIFICATION'):
                apply(session, account, lab, {'StackId': 'foundation'}, deployment, source, lambda *a, **k: '{}', prepare_network=network)
            self.assertEqual(events, [])

    @unittest.skipUnless(hasattr(os, 'geteuid') and os.geteuid() == 0, 'requires a Linux root fixture')
    def test_guest_updates_only_known_app_copies_and_is_idempotent(self):
        from classroom_update_guest import apply
        materials = ROOT/'course/labs/resources'
        kit = ROOT/'development/03_knowledge/aws_official/web_lab_packages_2026-10-15/web-course-class193548-20261103-r3/assessment'
        with tempfile.TemporaryDirectory() as work:
            root = Path(work)
            app, staged = root/'installed', root/'app'
            app.mkdir()
            staged.mkdir()
            bootstrap = root/'bootstrap.json'
            binding = dict(lab_id='lab-example', deployment_id='deployment', instance_id='i-1', role='web')
            bootstrap.write_text(json.dumps(binding))
            source = (materials/'offline_assets.py').read_bytes()
            scope = {'__name__': 'fixture', '__file__': str(root/'offline_assets.py')}
            exec(compile(source, str(root/'offline_assets.py'), 'exec'), scope)
            catalog = ROOT/'development/01_roles/cyber_security/tools/web_lab_catalog'
            archive = (kit/'catalog-app.tar.gz').read_bytes()
            registry = json.loads((kit/'assessment-registry.json').read_bytes())
            manifest = scope['unpack'](archive, registry)['APP-MANIFEST.json']
            baseline = (catalog/'configuration.py').read_bytes()
            settings = 'jdu_catalog/settings.py'
            password_input = 'catalog/management/password_input.py'
            previous_settings = (catalog/settings).read_bytes().replace(b"required('DB_PASSWORD',16)",
                                                                         b"required('DB_PASSWORD',4)")
            for directory in (app, staged):
                (directory/'jdu_catalog').mkdir()
                (directory/password_input).parent.mkdir(parents=True)
            for path, data in {
                root/'offline_assets.py': source,
                app/'APP-MANIFEST.json': manifest,
                staged/'APP-MANIFEST.json': manifest,
                root/'catalog-app.tar.gz': (kit/'catalog-app.tar.gz').read_bytes(),
                root/'assessment-registry.json': (kit/'assessment-registry.json').read_bytes(),
                app/'configuration.py': scope['previous_classroom_configuration'](baseline),
                staged/'configuration.py': baseline,
                app/settings: previous_settings,
                staged/settings: (catalog/settings).read_bytes(),
                app/password_input: (catalog/password_input).read_bytes(),
                staged/password_input: (catalog/password_input).read_bytes(),
            }.items():
                path.write_bytes(data)
                path.chmod(0o644)
            request = dict(binding, helper=base64.b64encode(zlib.compress(source)).decode())
            self.assertEqual(apply(request, root, bootstrap, app), {'updated': True, 'role': 'web'})
            self.assertEqual(apply(request, root, bootstrap, app), {'updated': True, 'role': 'web'})
            self.assertEqual((app/'configuration.py').read_bytes(), scope['classroom_configuration'](baseline))
            for directory in (app, staged):
                self.assertIn(b"required('DB_PASSWORD',4)", (directory/settings).read_bytes())
                self.assertIn(b"'min_length':4", (directory/settings).read_bytes())
                self.assertIn(b'4 or more characters', (directory/password_input).read_bytes())
                self.assertTrue((directory/'locale/ru/LC_MESSAGES/django.mo').is_file())
                self.assertTrue((directory/'locale/uz/LC_MESSAGES/django.mo').is_file())
                self.assertIn(b'aria-current', (directory/'templates/catalog/languages.html').read_bytes())
                self.assertIn(b'min-block-size: 44px', (directory/'templates/catalog/language_styles.html').read_bytes())
                self.assertIn(b'GRANT DELETE ON TABLE public.catalog_item',
                              (directory/'sql/05_enable_catalog_delete.sql').read_bytes())
            (app/'configuration.py').write_bytes(b'other code')
            with self.assertRaisesRegex(ValueError, 'UPDATE_UNRECOGNIZED_CONFIGURATION'):
                apply(request, root, bootstrap, app)
            self.assertEqual((app/'configuration.py').read_bytes(), b'other code')
