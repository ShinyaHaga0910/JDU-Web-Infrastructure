"""Private, lab-local practice routes that students remove in P5 and M5."""

import re

from botocore.exceptions import ClientError


# The task IDs used by the checker are P6 and M6 for the displayed P5 and M5.
ROUTES = (
    ('P5', 'DbSg', 'WebSg', 8080),
    ('M5', 'BastionSg', 'DbSg', 5432),
)


def rules():
    for lesson, source, destination, port in ROUTES:
        yield lesson, 'ingress', destination, source, port
        yield lesson, 'egress', source, destination, port


def optional_rules(refs, task_id):
    """Return only the exact extra rules allowed for this assessment."""
    allowed = {}
    for lesson, direction, group, peer, port in rules():
        if task_id == 'M6' or (task_id == 'P6' and lesson == 'P5'):
            continue
        allowed.setdefault((group, direction), set()).add(('tcp', port, port, 'UserIdGroupPairs', refs[peer]))
    return allowed


def prepare(cfn, ec2, account, stack_id, receipt):
    """Initialize once per deployment, with repeatable API calls on failure."""
    if receipt.exists():
        return
    resources = {}
    for name in ('Vpc', 'BastionSg', 'WebSg', 'DbSg'):
        item = cfn.describe_stack_resource(StackName=stack_id, LogicalResourceId=name)['StackResourceDetail']
        kind, prefix = ('VPC', 'vpc-') if name == 'Vpc' else ('SecurityGroup', 'sg-')
        physical_id = item['PhysicalResourceId']
        if (item['ResourceType'] != 'AWS::EC2::' + kind
                or not re.fullmatch(prefix + r'[0-9a-f]{8,17}', physical_id)):
            raise ValueError('SG_EXERCISE_RESOURCE')
        resources[name] = physical_id
    groups = {resources[name] for name in ('BastionSg', 'WebSg', 'DbSg')}
    actual = ec2.describe_security_groups(GroupIds=sorted(groups))['SecurityGroups']
    if (len(groups) != 3 or {g['GroupId'] for g in actual} != groups
            or any(g['VpcId'] != resources['Vpc'] or g['OwnerId'] != account for g in actual)):
        raise ValueError('SG_EXERCISE_SCOPE')

    operations = []
    for lesson, direction, group, peer, port in rules():
        operation = getattr(ec2, 'authorize_security_group_' + direction)
        params = {'GroupId': resources[group], 'IpPermissions': [{
            'IpProtocol': 'tcp', 'FromPort': port, 'ToPort': port,
            'UserIdGroupPairs': [{'GroupId': resources[peer], 'Description': f'JDU-{lesson}-exercise'}],
        }]}
        operations.append((operation, params))

    for operation, params in operations:
        try:
            operation(**params, DryRun=True)
        except ClientError as error:
            if error.response['Error']['Code'] != 'DryRunOperation':
                raise
    for operation, params in operations:
        try:
            operation(**params)
        except ClientError as error:
            if error.response['Error']['Code'] != 'InvalidPermission.Duplicate':
                raise
    receipt.touch(mode=0o600, exist_ok=False)
