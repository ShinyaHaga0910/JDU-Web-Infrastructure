"""Public classroom patch releases, independent of the signed course ID."""

import json
import re

BASELINE = 'v1.0'
CURRENT = 'v1.2.6'
VERSION_PATTERN = r'v[0-9]{1,3}(?:\.[0-9]{1,3}){1,2}'


def read_lab_version(client, account, lab_id, deployment_id):
    """Read one previously authorized Lab. Transport failures leave its version unknown."""
    if (not isinstance(account, str) or not re.fullmatch(r'[0-9]{12}', account)
            or not isinstance(lab_id, str) or not re.fullmatch(r'[a-z0-9][a-z0-9-]{2,31}', lab_id)
            or not isinstance(deployment_id, str) or not 1 <= len(deployment_id) <= 64):
        return None
    reply = client.invoke(
        FunctionName=f'arn:aws:lambda:us-east-1:{account}:function:jdu-web-check-{lab_id}',
        InvocationType='RequestResponse', Payload=json.dumps({
            'operation': 'classroom-version', 'lab_id': lab_id, 'deployment_id': deployment_id}).encode())
    if reply.get('StatusCode') != 200 or reply.get('FunctionError'):
        return None
    body = json.loads(reply['Payload'].read(256))
    # v1.0 already has the checker, but does not recognize this operation.
    if body == {'status': 'unauthorized'}:
        return BASELINE
    installed = body.get('version') if isinstance(body, dict) and body.get('status') == 'ok' else None
    return installed if isinstance(installed, str) and re.fullmatch(VERSION_PATTERN, installed) else None
