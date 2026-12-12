"""Private verified-owner checker gateway and canonical grade submission."""
import json
import os
import re
from functools import lru_cache

import progress_api as legacy
from grade_reader import scored_checks
from identity_grade import resolve_student
from identity_keys import subject_key
from assessment_command_jobs import checked_spec, JobDenied
from registry import COURSE_TASKS as TASKS, CONTRACT_SHA256
from classroom_version import BASELINE, CURRENT, VERSION_PATTERN


def serve(event, pepper, bindings, grades, client, submissions=None):
    if type(event) is dict and set(event) == {'subject', 'operation'} and event['operation'] == 'classroom-version':
        return classroom_version(event['subject'], pepper, bindings, grades, client)
    base={'subject','operation','task_id','job_id'}
    if (type(event) is not dict or not base<=set(event)
            or set(event)-base-{'check_mode','sealed_password'}
            or ('sealed_password' in event)!=(event.get('operation')=='functional_start')
            or event.get('check_mode','read_only') not in ('read_only','storage','functional')
            or event['operation'] not in ('start','advance','result','submit','functional_context','functional_start','storage_observe','storage_resume')
            or not isinstance(event['task_id'], str) or event['task_id'] not in TASKS):
        return {'status': 'unauthorized'}
    try:
        context, meta = resolve_student(event['subject'], pepper, bindings, grades)
        person = bindings.get(subject_key(event['subject'], pepper), 'BINDING')
        # Old synthetic bindings without a teacher approval never gain command
        # execution just because the read-only viewer can resolve them.
        if not person or not person.get('approval_pk'):
            return {'status': 'unauthorized'}
        mode=event.get('check_mode','read_only')
        if event['operation'].startswith('functional_') and mode!='functional' or event['operation'].startswith('storage_') and mode!='storage':
            return {'status':'unauthorized'}
        spec = checked_spec({'job_id': event['job_id'], 'run_id': event['job_id'],
            'owner_hash': subject_key(event['subject'], pepper).removeprefix('SUBJECT#'),
            'account': context['account'], 'lab_id': context['lab_id'],
            'deployment_id': meta['deployment_id'], 'release_id': meta['release_id'],
            'instances': meta['instances'], 'task_id': event['task_id'], 'contract_sha256': CONTRACT_SHA256,
            **({'check_mode':mode} if mode!='read_only' else {})})
        arn = f"arn:aws:lambda:us-east-1:{context['account']}:function:jdu-web-check-{context['lab_id']}"
        def invoke(operation):
            value = client.invoke(FunctionName=arn, InvocationType='RequestResponse',
                Payload=json.dumps({'operation': operation, 'spec': spec,
                    **({'sealed_password':event['sealed_password']} if operation=='functional_start' else {})}).encode())
            if value.get('FunctionError') or value.get('StatusCode') != 200:
                raise RuntimeError('Student checker unavailable')
            raw = value['Payload'].read(65537)
            if len(raw) > 65536:
                raise RuntimeError('Student checker response too large')
            return json.loads(raw)
        if event['operation'] == 'start':
            answer = invoke('start_or_resume')
            if answer == {'status': 'unauthorized'}:  # Student checker from before resume support.
                answer = invoke('start')
        else:
            answer = invoke('result' if event['operation'] == 'submit' else event['operation'])
        # Recheck current ownership after the remote read/command operation.
        current, latest = resolve_student(event['subject'], pepper, bindings, grades)
        if current != context or any(latest.get(k) != meta.get(k) for k in ('instances', 'deployment_id', 'release_id', 'token_hash')):
            return {'status': 'unauthorized'}
        if answer.get('status') not in ('ok', 'busy', 'unavailable'):
            return {'status': 'unavailable'}
        if answer['status'] == 'ok':
            job = answer.get('job', {})
            if job.get('task_id') != spec['task_id']:
                return {'status': 'unavailable'}
            if answer.get('resumed') is True:
                if event['operation'] != 'start' or job.get('check_mode', 'read_only') != mode:
                    return {'status': 'unavailable'}
                spec = checked_spec({**spec, 'job_id': job.get('job_id'), 'run_id': job.get('job_id')})
            elif job.get('job_id') != spec['job_id']:
                return {'status': 'unavailable'}
        if submissions is not None and answer['status'] == 'ok' and answer['job'].get('phase') == 'report_ready':
            answer['result'].pop('saved_grade_changed', None)
            try:
                if event['operation'] == 'result':
                    # GET only reads an existing receipt; never saves a grade.
                    saved = submissions.lookup(spec, meta, answer['result']['request_id'])
                else:
                    original = invoke('report')
                    if (original.get('status') != 'ok' or original.get('job', {}).get('job_id') != spec['job_id']
                            or original.get('report', {}).get('request_id') != answer['result']['request_id']):
                        raise ValueError('Original report unavailable')
                    saved = submissions.save(spec, meta, original['report'])
                answer['submission'] = saved
            except legacy.ApiError as exc:
                if exc.status == 401:
                    raise
                answer['submission'] = {'status': 'pending'}
            except Exception:
                answer['submission'] = {'status': 'pending'}
            # A write changes result metadata, never the authorized identity.
            final, _ = resolve_student(event['subject'], pepper, bindings, grades)
            if final != context:
                return {'status': 'unauthorized'}
        if answer['status'] == 'ok' and answer['job'].get('phase') == 'report_ready':
            answer['result']['checks'] = scored_checks(spec['task_id'], answer['result'].get('checks'))
        return answer
    except (legacy.ApiError, JobDenied, ValueError, TypeError, KeyError):
        return {'status': 'unauthorized'}
    except Exception:
        return {'status': 'unavailable'}


def classroom_version(subject, pepper, bindings, grades, client):
    try:
        context, meta = resolve_student(subject, pepper, bindings, grades)
        person = bindings.get(subject_key(subject, pepper), 'BINDING')
        if not person or not person.get('approval_pk'):
            return {'status': 'unauthorized'}
        arn = f"arn:aws:lambda:us-east-1:{context['account']}:function:jdu-web-check-{context['lab_id']}"
        reply = client.invoke(FunctionName=arn, InvocationType='RequestResponse', Payload=json.dumps({
            'operation': 'classroom-version', 'lab_id': context['lab_id'],
            'deployment_id': meta['deployment_id']}).encode())
        if reply.get('StatusCode') != 200 or reply.get('FunctionError'):
            return {'status': 'unavailable'}
        body = json.loads(reply['Payload'].read(256))
        if resolve_student(subject, pepper, bindings, grades)[0] != context:
            return {'status': 'unauthorized'}
        if body == {'status': 'unauthorized'}:
            return {'status': 'ok', 'installed': BASELINE, 'latest': CURRENT}
        version = body.get('version') if isinstance(body, dict) and body.get('status') == 'ok' else None
        if isinstance(version, str) and re.fullmatch(VERSION_PATTERN, version):
            return {'status': 'ok', 'installed': version, 'latest': CURRENT}
    except legacy.ApiError:
        return {'status': 'unauthorized'}
    except Exception:
        pass
    return {'status': 'unavailable'}


@lru_cache(maxsize=1)
def runtime():
    import boto3
    from progress_api_v2 import AssessmentStore
    return (boto3.client('secretsmanager', region_name='us-east-1'),
        legacy.DynamoStore(os.environ['PORTAL_BINDING_TABLE']),
        AssessmentStore(os.environ['GRADE_TABLE']),
        boto3.client('lambda', region_name='us-east-1'))


def handler(event, context):
    try:
        from portal_submission import PortalSubmissions
        secrets, bindings, grades, client = runtime()
        secret = secrets.get_secret_value(
            SecretId=os.environ['PORTAL_SUBJECT_KEY_SECRET_ARN']).get('SecretString', '')
        if not re.fullmatch(r'[a-f0-9]{64}', secret):
            return {'status': 'unavailable'}
        return serve(event, bytes.fromhex(secret), bindings, grades,
            client, PortalSubmissions(bindings, grades))
    except Exception:
        return {'status': 'unavailable'}
