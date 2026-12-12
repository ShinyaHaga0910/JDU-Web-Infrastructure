"""IAM-only fixed D11 checks on the student's retained five servers.

The teacher service supplies the resolved owner/spec. No URL, arbitrary shell,
password, key, score, lifecycle operation or grade write is accepted here.
"""
import json
import os
from functools import lru_cache

from assessment_command_jobs import (ACTIVE_PHASES, CommandJobs, JobBusy, JobDenied, checked_spec,
                                     encoded, key, no_retry_ssm, preparation_job_id, read_item, resume_key, sha)
from assessment_observation import Observation
from registry import score, validate_report


class StudentChecker:
    def __init__(self, config, db, table, sts, cfn, ec2, ssm):
        self.config, self.db, self.table = config, db, table
        self.sts, self.cfn, self.ec2, self.ssm = sts, cfn, ec2, ssm

    def scope(self, spec):
        spec = checked_spec(spec)
        state, baseline = self.config['state'], self.config['baseline']
        if (any(spec[k] != state[k] for k in ('account', 'lab_id', 'deployment_id', 'release_id'))
                or spec['instances'] != {r: n['instance_id'] for r, n in baseline['nodes'].items()}):
            raise JobDenied('Wrong retained Lab')
        return spec

    def snapshot(self, spec):
        from setup_internal_ssh import current_nodes
        from aws_readiness import verify
        state, baseline = self.config['state'], self.config['baseline']
        if self.sts.get_caller_identity()['Account'] != spec['account']:
            raise JobDenied('Wrong AWS account')
        # Same retained template, tags, IDs, root volumes and teaching phase as
        # the installed CLI. No start/stop/create fallback on an unavailable Lab.
        nodes = current_nodes(self.ec2, self.cfn, state, baseline)
        infos = self.ssm.describe_instance_information(Filters=[{'Key': 'InstanceIds',
            'Values': list(spec['instances'].values())}])['InstanceInformationList']
        if (len(infos) != 5 or {i['InstanceId'] for i in infos} != set(spec['instances'].values())
                or any(i.get('PingStatus') != 'Online' for i in infos)):
            raise JobDenied('Required servers unavailable')
        template = self.cfn.get_template(StackName=state['stack_id'], TemplateStage='Original')['TemplateBody']
        if isinstance(template, str):
            template = json.loads(template)
        network = verify(self.ec2, self.cfn, self.ssm, state, template, nodes, task_id=spec.get('task_id'))
        web = self.ec2.describe_instances(InstanceIds=[spec['instances']['web']])['Reservations'][0]['Instances'][0]
        return {'spec_sha256': sha(spec), 'private_ips': {r: n['private_ip'] for r, n in nodes.items()},
            'root_volumes': {r: n['root_volumes'] for r, n in nodes.items()},
            'expected_public_key': self.config['public_key'], 'network_baseline': network,
            'public_web_ipv4': web.get('PublicIpAddress')}

    def resume_start(self, spec):
        """Bind a repeated start request to the same owner's active check."""
        if spec['run_id'] != spec['job_id']:
            return None
        alias_key = resume_key(spec)
        def existing_alias():
            row = read_item(self.db, self.table, alias_key)
            if not row:
                return None
            if row['spec_sha256'] != sha(spec):
                raise JobDenied('Wrong resumed job owner')
            return checked_spec({**spec, 'job_id': row['job_id'], 'run_id': row['job_id']})

        alias = existing_alias()
        if alias:
            return alias
        lock_key = CommandJobs.lock_key(spec)
        lock = read_item(self.db, self.table, lock_key)
        if not lock or not lock.get('active'):
            return None
        row = read_item(self.db, self.table, key('CHECK#' + lock['job_id'], 'JOB'))
        if not row or row['phase'] not in ACTIVE_PHASES or lock['spec_sha256'] != row['spec_sha256']:
            return None
        try:
            prior = checked_spec(row['spec'])
        except JobDenied:
            # A pending job from another contract can still age out through enqueue.
            return None
        mode = prior.get('check_mode', '')
        preparing = mode.endswith('_prepare')
        original = checked_spec({**spec, 'job_id': prior['run_id'], 'run_id': prior['run_id']})
        expected = ({**original, 'job_id': preparation_job_id(original['job_id']),
                     'check_mode': original.get('check_mode', 'read_only') + '_prepare'} if preparing else original)
        if (prior != expected or sha(prior) != row['spec_sha256']
                or prior['job_id'] != lock['job_id'] or original['job_id'] == spec['job_id']):
            return None
        # An alias and an independently dispatched job for the same request ID
        # must never coexist. CommandJobs.enqueue makes the reciprocal check.
        requested_ids = [spec['job_id']]
        if spec.get('check_mode') in ('functional', 'storage'):
            requested_ids.append(preparation_job_id(spec['job_id']))
        try:
            self.db.transact_write_items(TransactItems=[
                {'ConditionCheck': {'TableName': self.table, 'Key': lock_key,
                                    'ConditionExpression': 'job_id=:job AND spec_sha256=:digest',
                                    'ExpressionAttributeValues': encoded({':job': lock['job_id'],
                                                                          ':digest': row['spec_sha256']})}},
                *[{'ConditionCheck': {'TableName': self.table, 'Key': key('CHECK#' + job_id, 'JOB'),
                                      'ConditionExpression': 'attribute_not_exists(pk)'}} for job_id in requested_ids],
                {'Put': {'TableName': self.table, 'ConditionExpression': 'attribute_not_exists(pk)',
                         'Item': {**alias_key, **encoded({'job_id': original['job_id'], 'spec_sha256': sha(spec)})}}},
            ])
        except self.db.exceptions.TransactionCanceledException:
            return existing_alias()
        return original

    def serve(self, event):
        if (type(event) is not dict or set(event) not in ({'operation','spec'},{'operation','spec','sealed_password'})
                or event['operation'] not in ('start','start_or_resume','advance','result','report','functional_context','functional_start','storage_observe','storage_resume')
                or ('sealed_password' in event)!=(event['operation']=='functional_start')):
            return {'status': 'unauthorized'}
        try:
            spec = self.scope(event['spec'])
            if event['operation'] != 'start_or_resume':
                return self.run(event, spec)
            original = self.resume_start(spec)
            if not original:
                try:
                    return self.run({'operation': 'start', 'spec': spec}, spec)
                except JobBusy:
                    # A simultaneous request may have acquired the lock after
                    # the first lookup. Resolve once more before reporting busy.
                    original = self.resume_start(spec)
                    if not original:
                        raise
            return {**self.run({'operation': 'advance', 'spec': original}, original), 'resumed': True}
        except JobBusy:
            return {'status': 'busy'}
        except Exception:
            return {'status': 'unavailable'}

    def run(self, event, spec):
        mode=spec.get('check_mode','read_only')
        if mode in ('storage','functional'):
            from special_checks import SpecialChecks
            allowed={'start','advance','result','report'}|({'functional_context','functional_start'} if mode=='functional' else {'storage_observe','storage_resume'})
            if event['operation'] not in allowed:return {'status':'unauthorized'}
            return SpecialChecks(self,spec).serve(event)
        if mode!='read_only' or event['operation'] not in ('start','advance','result','report'):
            return {'status':'unauthorized'}
        saved = read_item(self.db, self.table, key('CHECK#' + spec['job_id'], 'SNAPSHOT'))
        if saved and saved.get('spec') != spec:
            raise JobDenied('Wrong job owner')
        if not saved:
            if event['operation'] != 'start':
                raise JobDenied('Unknown check')
            snapshot = self.snapshot(spec)
            Observation(spec, snapshot)  # Validate before persisting.
            row = {'pk': 'CHECK#' + spec['job_id'], 'sk': 'SNAPSHOT', 'spec': spec, 'snapshot': snapshot}
            try:
                self.db.put_item(TableName=self.table, Item=encoded(row), ConditionExpression='attribute_not_exists(pk)')
                saved = row
            except self.db.exceptions.ConditionalCheckFailedException:
                return self.run(event, spec)
        snapshot = saved['snapshot']
        observer = Observation(spec, snapshot)
        def ready(value):
            # A changed public IP must never send an HTTP probe to the old
            # address. Fixed command inputs are retained for this job.
            return self.snapshot(value) == snapshot
        jobs = CommandJobs(self.db, self.table, self.ssm, observer.command, ready,
            finish_observation=observer.finish)
        if event['operation'] == 'start':
            view = jobs.enqueue(spec)
            view = jobs.advance(spec)
        elif event['operation'] == 'advance':
            view = jobs.advance(spec)
        else:
            view = jobs.current(spec)  # Viewing cannot launch a command.
        answer = {'status': 'ok', 'job': view}
        if view['phase'] == 'report_ready':
            report = jobs.retained_report(spec)
            validate_report(report, spec['instances'])
            if event['operation'] == 'report':
                # IAM-only original report transfer to the teacher saver.
                # The public portal gateway never forwards this envelope.
                return {'status': 'ok', 'job': view, 'report': report}
            answer['result'] = {'task_id': spec['task_id'], 'checked_at': report['checked_at'],
                'request_id': report['request_id'], 'checks': [{'id': c['id'], 'status': c['status']} for c in report['checks']],
                'score': score(report), 'saved_grade_changed': False}
            if spec['task_id'] in ('P1', 'M1'):
                from registry import HTTP_CONTRACT_SHA256
                answer['result']['current_rubric'] = report['contract_sha256'] == HTTP_CONTRACT_SHA256
        return answer


@lru_cache(maxsize=1)
def runtime():
    # Reuse SDK model caches and connections across warm invocations. Reports,
    # ownership and readiness remain fresh reads inside serve for every event.
    import boto3
    session = boto3.session.Session(region_name='us-east-1')
    return StudentChecker(json.loads(os.environ['CHECK_CONFIG']), session.client('dynamodb'),
        os.environ['CHECK_TABLE'], *(session.client(n) for n in ('sts', 'cloudformation', 'ec2')),
        no_retry_ssm(session))


def handler(event, context):
    try:
        checker = runtime()
        if type(event) is dict and event.get('operation') == 'classroom-version':
            from classroom_version import CURRENT
            state = checker.config['state']
            if (state.get('foundation') == 'classroom' and event == {
                    'operation': 'classroom-version', 'lab_id': state['lab_id'],
                    'deployment_id': state['deployment_id']}):
                return {'status': 'ok', 'version': CURRENT}
            return {'status': 'unavailable'}
        if event == {'operation': 'installation-check'}:
            state = checker.config['state']
            if state.get('foundation') != 'classroom':
                return {'status': 'unavailable'}
            spec = {key: state[key] for key in ('account', 'lab_id', 'deployment_id', 'release_id')}
            spec['instances'] = {role: node['instance_id']
                                 for role, node in checker.config['baseline']['nodes'].items()}
            snapshot = checker.snapshot(spec)
            return {'status': 'ready'} if snapshot['network_baseline'] else {'status': 'unavailable'}
        return checker.serve(event)
    except Exception:
        return {'status': 'unavailable'}
