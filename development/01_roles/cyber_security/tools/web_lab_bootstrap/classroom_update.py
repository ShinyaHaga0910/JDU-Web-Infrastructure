"""Update one previously registered student Lab from its own CloudShell."""
import base64
import json
import re
import shlex
import zlib

from classroom_checker import checker_archive, install_code
from classroom_version import CURRENT, VERSION_PATTERN
from setup_internal_ssh import current_nodes

BOOT = 'development/01_roles/cyber_security/tools/web_lab_bootstrap/'


def apply(session, account, lab, stack, deployment, source, command, *, prepare_network):
    cfn, ec2, ssm, functions = (session.client(service) for service in ('cloudformation', 'ec2', 'ssm', 'lambda'))
    name = 'jdu-web-check-' + lab
    resource = cfn.describe_stack_resource(StackName='jdu-web-portal-check-' + lab,
        LogicalResourceId='Checker')['StackResourceDetail']
    expected = f'arn:aws:lambda:us-east-1:{account}:function:{name}'
    info = functions.get_function_configuration(FunctionName=name)
    if (resource['PhysicalResourceId'] != name or resource['ResourceType'] != 'AWS::Lambda::Function'
            or info['FunctionArn'] != expected or info['State'] != 'Active'):
        raise ValueError('UPDATE_CHECKER_IDENTITY')
    config = json.loads(info['Environment']['Variables']['CHECK_CONFIG'])
    state = config['state']
    if ((state['account'], state['lab_id'], state['deployment_id'], state['stack_id'], state['foundation'])
            != (account, lab, deployment, stack['StackId'], 'classroom')):
        raise ValueError('UPDATE_LAB_IDENTITY')
    nodes = current_nodes(ec2, cfn, state, config['baseline'])
    targets = [nodes[role]['instance_id'] for role in ('web', 'db')]
    online = ssm.describe_instance_information(Filters=[{'Key': 'InstanceIds', 'Values': targets}])
    if {record['InstanceId'] for record in online['InstanceInformationList'] if record['PingStatus'] == 'Online'} != set(targets):
        raise ValueError('UPDATE_START_LAB_AND_CHECK_SSM')
    event = {'operation': 'classroom-version', 'lab_id': lab, 'deployment_id': deployment}

    def installed_version():
        reply = functions.invoke(FunctionName=name, InvocationType='RequestResponse', Payload=json.dumps(event).encode())
        if reply.get('StatusCode') != 200 or reply.get('FunctionError'):
            raise ValueError('UPDATE_CHECKER_UNAVAILABLE')
        return json.load(reply['Payload'])

    current = installed_version()
    installed = (1, 0)
    app_current = False
    if current != {'status': 'unauthorized'}:
        version = current.get('version') if current.get('status') == 'ok' else None
        if not isinstance(version, str) or not re.fullmatch(VERSION_PATTERN, version):
            raise ValueError('UPDATE_CHECKER_VERSION_UNKNOWN')
        installed = tuple(map(int, version[1:].split('.')))
        if installed > tuple(map(int, CURRENT[1:].split('.'))):
            raise ValueError('UPDATE_NEWER_VERSION_ALREADY_INSTALLED')
        app_current = installed >= (1, 2, 3)
    archive = checker_archive(source)
    if not app_current:
        helper = base64.b64encode(zlib.compress(source('course/labs/resources/offline_assets.py'))).decode()
        guest = base64.b64encode(source(BOOT + 'classroom_update_guest.py')).decode()
        launcher = 'import base64;exec(base64.b64decode(' + repr(guest) + '))'
        for role in ('web', 'db'):
            instance = nodes[role]['instance_id']
            payload = json.dumps(dict(lab_id=lab, deployment_id=deployment, instance_id=instance,
                                      role=role, helper=helper))
            shell = 'printf %s ' + shlex.quote(payload) + ' | python3 -B -c ' + shlex.quote(launcher)
            if json.loads(command(ssm, instance, shell, seconds=60)) != {'updated': True, 'role': role}:
                raise ValueError('UPDATE_SERVER_VERIFICATION')
    # Never re-open a completed exercise when updating a v1.2.6+ checker.
    if installed < (1, 2, 6):
        prepare_network()
    install_code(functions, name, archive)
    if installed_version() != {'status': 'ok', 'version': CURRENT}:
        raise ValueError('UPDATE_VERSION_NOT_CONFIRMED')
    return CURRENT
