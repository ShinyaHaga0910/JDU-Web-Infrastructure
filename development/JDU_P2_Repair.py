"""JDU Web Infrastructure v1.2.7. Run from the original student's CloudShell.
Default is read-only. --apply restores missing lab-internal SG rules and
runs the course updater. Does not delete rules or replace the baseline.
Checks adapted from JDU-Web-Infrastructure web_lab_bootstrap and aws_readiness.
"""
import json, re, hashlib, sys, time, subprocess, argparse, tempfile
from pathlib import Path
REF='91c5824ea3cb7d84c670b89de3751760f55ab252'
REGION='us-east-1'
def permissions(values):
    result=set()
    for item in values:
        base=(str(item['IpProtocol']),item.get('FromPort'),item.get('ToPort'))
        for key,field in (('IpRanges','CidrIp'),('Ipv6Ranges','CidrIpv6'),('UserIdGroupPairs','GroupId'),('PrefixListIds','PrefixListId')):
            for target in item.get(key,[]):result.add(base+(key,target[field]))
    return result


def profile_matches(instance, properties):
    expected = properties.get('IamInstanceProfile')
    actual = instance.get('IamInstanceProfile')
    if expected is None:
        return not actual
    return (isinstance(expected, str) and bool(actual)
            and actual.get('Arn', '').rsplit('/', 1)[-1] == expected)


def ssm_endpoint_matches(endpoint, properties):
    return (endpoint.get('State') == 'available'
            and endpoint.get('VpcEndpointType') == 'Interface'
            and endpoint.get('VpcId') == properties['VpcId']
            and endpoint.get('ServiceName') == properties['ServiceName']
            and endpoint.get('PrivateDnsEnabled') is True
            and set(endpoint.get('SubnetIds', [])) == set(properties['SubnetIds'])
            and {g['GroupId'] for g in endpoint.get('Groups', [])} == set(properties['SecurityGroupIds']))


def resolve(value,refs,phase):
    if isinstance(value,list):return [resolve(v,refs,phase) for v in value if v!={'Ref':'AWS::NoValue'}]
    if not isinstance(value,dict):return value
    if 'Ref' in value:return refs[value['Ref']]
    if 'Fn::If' in value:return resolve(value['Fn::If'][1 if phase=='bootstrap' else 2],refs,phase)
    if 'Fn::Join' in value:return value['Fn::Join'][0].join(resolve(value['Fn::Join'][1],refs,phase))
    if 'Fn::Sub' in value:return re.sub(r'\$\{([A-Za-z0-9]+)\}',lambda m:refs[m[1]],value['Fn::Sub'])
    return {k:resolve(v,refs,phase) for k,v in value.items()}


def expected_permissions(template,refs,phase):
    groups={name:{'ingress':[],'egress':[]} for name,r in template['Resources'].items() if r['Type']=='AWS::EC2::SecurityGroup'}
    def rule(p):
        if 'CidrIp' in p:
            target=('IpRanges',[{'CidrIp':p['CidrIp']}])
        else:
            target=('UserIdGroupPairs',[{'GroupId':p.get('SourceSecurityGroupId',p.get('DestinationSecurityGroupId'))}]) if 'SourceSecurityGroupId' in p or 'DestinationSecurityGroupId' in p else ('PrefixListIds',[{'PrefixListId':p['DestinationPrefixListId']}])
        return dict({k:p[k] for k in ('IpProtocol','FromPort','ToPort') if k in p},**{target[0]:target[1]})
    for name,r in template['Resources'].items():
        if r['Type']=='AWS::EC2::SecurityGroup':
            for field,direction in (('SecurityGroupIngress','ingress'),('SecurityGroupEgress','egress')):
                for value in r['Properties'].get(field,[]):
                    if 'Fn::If' in value and phase=='teaching':continue
                    groups[name][direction].append(rule(resolve(value,refs,phase)))
        elif r['Type'] in ('AWS::EC2::SecurityGroupIngress','AWS::EC2::SecurityGroupEgress'):
            group=r['Properties']['GroupId']['Ref'];direction='ingress' if r['Type'].endswith('Ingress') else 'egress'
            groups[group][direction].append(rule(resolve(r['Properties'],refs,phase)))
    return {k:{d:permissions(p) for d,p in v.items()} for k,v in groups.items()}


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


def current_nodes(ec2, cfn, state, baseline):
    stack = cfn.describe_stacks(StackName=state['stack_id'])['Stacks'][0]
    params = {x['ParameterKey']: x['ParameterValue'] for x in stack['Parameters']}
    classroom = state.get('foundation') == 'classroom'
    expected_statuses = ('CREATE_COMPLETE', 'UPDATE_COMPLETE') if classroom else ('UPDATE_COMPLETE',)
    if (stack['StackStatus'] not in expected_statuses or (not classroom and params.get('DeploymentPhase') != 'teaching')
            or any(params[x] != state[y] for x, y in [('LabId', 'lab_id'), ('DeploymentId', 'deployment_id')])):
        raise ValueError('Accepted teaching deployment required')
    template=cfn.get_template(StackName=state['stack_id'],TemplateStage='Original')['TemplateBody']
    if isinstance(template,str):template=json.loads(template)
    canonical = (json.dumps(template, sort_keys=classroom, separators=(',', ':'))
                 + ('' if classroom else '\n')).encode()
    if hashlib.sha256(canonical).hexdigest()!=baseline['proposed_sha256']:
        raise ValueError('Live template differs from approved SSM configuration')
    resources = []
    for page in cfn.get_paginator('list_stack_resources').paginate(StackName=state['stack_id']):
        resources.extend(page['StackResourceSummaries'])
    refs = {x['LogicalResourceId']: x.get('PhysicalResourceId') for x in resources}
    nodes = {}
    for role, label in LABELS.items():
        instance_id = refs[label + 'Instance']
        i = ec2.describe_instances(InstanceIds=[instance_id])['Reservations'][0]['Instances'][0]
        node = {'instance_id': instance_id, 'private_ip': i['PrivateIpAddress'],
                'root_volumes': [v['Ebs']['VolumeId'] for v in i['BlockDeviceMappings']]}
        tags = {x['Key']: x['Value'] for x in i.get('Tags', [])}
        if (node != baseline['nodes'][role] or i['State']['Name'] != 'running'
                or tags.get('DeploymentId') != state['deployment_id'] or tags.get('LabId') != state['lab_id']
                or {x['GroupId'] for x in i['SecurityGroups']} != {refs[label + 'Sg'], refs['BootstrapSg']}):
            raise ValueError('Instance, root or SG identity changed')
        nodes[role] = dict(node, availability_zone=i['Placement']['AvailabilityZone'])
    return nodes


LABELS = {'bastion': 'Bastion', 'web': 'Web', 'dns': 'Dns', 'db': 'Db', 'repo': 'Repo'}


def verify(ec2, cfn, ssm, state, template, nodes, *, task_id=None):
    stack = cfn.describe_stacks(StackName=state['stack_id'])['Stacks'][0]
    parameters = {p['ParameterKey']: p['ParameterValue'] for p in stack['Parameters']}
    classroom = state.get('foundation') == 'classroom'
    if not classroom and parameters.get('DeploymentPhase') != 'teaching':
        return False
    refs = dict(parameters)
    for page in cfn.get_paginator('list_stack_resources').paginate(StackName=state['stack_id']):
        refs.update({r['LogicalResourceId']: r.get('PhysicalResourceId') for r in page['StackResourceSummaries']})
    expected = expected_permissions(template, refs, 'teaching')
    optional = {}
    if classroom:

        optional = optional_rules(refs, task_id)
    actual = {g['GroupId']: g for g in ec2.describe_security_groups(GroupIds=[refs[k] for k in expected])['SecurityGroups']}
    checks = []
    plan=[]
    def check(label, ok):
        if not ok: print('BLOCK',label)
        checks.append(bool(ok))
    for name, rules in expected.items():
        group = actual[refs[name]]
        for direction, field in (('ingress', 'IpPermissions'), ('egress', 'IpPermissionsEgress')):
            found=permissions(group[field])-optional.get((name,direction),set())
            for rule in sorted(found-rules[direction],key=str):
                check(f'{name} {direction} EXTRA {rule[:4]}',False)
            for rule in sorted(rules[direction]-found,key=str):
                proto,lo,hi,kind,peer=rule
                other=next((k for k in expected if refs[k]==peer),None)
                if (kind!='UserIdGroupPairs' or not other or proto not in ('tcp','udp')
                    or lo!=hi or not isinstance(lo,int) or not 1<=lo<=65535
                    or any(actual[g].get('VpcId')!=refs['Vpc'] or actual[g].get('OwnerId')!=state['account']
                           for g in (peer,refs[name]))):
                    check(f'{name} {direction} MISSING {rule[:4]}',False)
                    continue
                print('RESTORE',name,direction,proto,lo,other)
                plan.append((direction,dict(GroupId=refs[name],IpPermissions=[dict(IpProtocol=proto,
                    FromPort=lo,ToPort=hi,UserIdGroupPairs=[dict(GroupId=peer)])])))
    for role, label in LABELS.items():
        instance = ec2.describe_instances(InstanceIds=[nodes[role]['instance_id']])['Reservations'][0]['Instances'][0]
        check(role+' IAM', profile_matches(instance, template['Resources'][label + 'Instance']['Properties']))
        check(role+' ENI', all({g['GroupId'] for g in eni['Groups']} == {refs[label + 'Sg'], refs['BootstrapSg']}
                          for eni in instance['NetworkInterfaces']))
        if role in ('dns', 'db', 'repo'):
            check(role+' public IP', not instance.get('PublicIpAddress'))
    for name in ('SsmEndpoint', 'SsmMessagesEndpoint'):
        endpoint = ec2.describe_vpc_endpoints(VpcEndpointIds=[refs[name]])['VpcEndpoints'][0]
        check(name, ssm_endpoint_matches(endpoint, resolve(template['Resources'][name]['Properties'], refs, 'teaching')))
    infos = ssm.describe_instance_information(Filters=[dict(Key='InstanceIds', Values=[n['instance_id'] for n in nodes.values()])])['InstanceInformationList']
    check('SSM registered five', len(infos) == 5 and all(i['PingStatus'] == 'Online' for i in infos))
    tables = {t['RouteTableId']: t for t in ec2.describe_route_tables(RouteTableIds=[refs['PublicRoutes'], refs['PrivateRoutes']])['RouteTables']}
    for side in ('Public', 'Private'):
        routes = tables[refs[side + 'Routes']]['Routes']
        def allowed(route):
            if route.get('GatewayId') == 'local':
                return route.get('DestinationCidrBlock') == '10.20.0.0/16'
            if not classroom and route.get('DestinationPrefixListId') == parameters['S3PrefixListId']:
                return route.get('GatewayId') == refs['S3Endpoint']
            return side == 'Public' and route.get('DestinationCidrBlock') == '0.0.0.0/0' and route.get('GatewayId') == refs['InternetGateway']
        expected_routes = 1 + (side == 'Public') + (not classroom)
        check(side+' routes', len(routes) == expected_routes and all(allowed(r) for r in routes))
    check('NAT', not ec2.describe_nat_gateways(Filter=[dict(Name='vpc-id', Values=[refs['Vpc']]),
        dict(Name='state', Values=['pending', 'available', 'deleting'])])['NatGateways'])
    return all(checks),plan

def require(ok, label):
    if not ok: raise SystemExit('BLOCK '+label)

def repair(ec2,plan):
    for direction,params in plan:
        fn=getattr(ec2,'authorize_security_group_'+direction)
        try: fn(DryRun=True,**params)
        except Exception as e:
            if getattr(e,'response',{}).get('Error',{}).get('Code')!='DryRunOperation': raise
    for direction,params in plan:
        response=getattr(ec2,'authorize_security_group_'+direction)(**params)
        require(response.get('Return'),'SG write failed')
        for item in response.get('SecurityGroupRules',[]):
            print('ADDED',direction,item.get('SecurityGroupRuleId','-'),flush=True)

def invoke(fn,name,event):
    reply=fn.invoke(FunctionName=name,Payload=json.dumps(event).encode())
    if reply.get('FunctionError'): return {'status':'FunctionError'}
    return json.load(reply['Payload'])

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--apply',action='store_true')
    parser.add_argument('--lab-id')
    args=parser.parse_args()
    import boto3
    session=boto3.Session(region_name=REGION)
    acct=session.client('sts').get_caller_identity()['Account']
    parent=Path.home()/'.local/share/jdu-web-classroom'/acct/'student'
    choices=[p for p in parent.glob('lab-*') if re.fullmatch('lab-[a-z0-9-]{1,28}',p.name)
             and not p.is_symlink() and (p/'stack.json').is_file() and (p/'deployment.json').is_file()
             and (not args.lab_id or p.name==args.lab_id)]
    require(len(choices)==1,'Use original CloudShell and select one --lab-id lab-... '+str([p.name for p in choices]))
    folder=choices[0]
    lab=folder.name
    print('Lab',lab,REGION,flush=True)
    name='jdu-web-check-'+lab
    fn,cfn,ec2,ssm=[session.client(s) for s in ('lambda','cloudformation','ec2','ssm')]
    resource=cfn.describe_stack_resource(StackName='jdu-web-portal-check-'+lab,LogicalResourceId='Checker')['StackResourceDetail']
    require(resource['PhysicalResourceId']==name and resource['ResourceType']=='AWS::Lambda::Function','Checker identity')
    info=fn.get_function_configuration(FunctionName=name)
    require(info['State']=='Active' and info['Handler']=='index.handler','Checker configuration')
    config=json.loads(info['Environment']['Variables']['CHECK_CONFIG'])
    state=config['state']
    stack=json.loads((folder/'stack.json').read_text())['id']
    intent=json.loads((folder/'deployment.json').read_text())
    require(stack.startswith(f'arn:aws:cloudformation:{REGION}:{acct}:stack/jdu-web-infrastructure-student-{lab}/')
        and (state['stack_id'],state['account'],state['lab_id'],state['deployment_id'],state['foundation'])==
        (stack,acct,lab,intent['deployment_id'],'classroom'),'Lab identity')
    version_event=dict(operation='classroom-version',lab_id=lab,deployment_id=state['deployment_id'])
    version=invoke(fn,name,version_event).get('version','')
    print('VERSION',version if re.fullmatch(r'v[0-9.]+',version) else 'unknown')
    require(version in ['v1.2.'+str(i) for i in range(6,8)],'Unsupported release. No downgrade or initial setup.')
    def scan():
        nodes=current_nodes(ec2,cfn,state,config['baseline'])
        template=cfn.get_template(StackName=stack,TemplateStage='Original')['TemplateBody']
        if isinstance(template,str): template=json.loads(template)
        return verify(ec2,cfn,ssm,state,template,nodes)
    ok,plan=scan()
    require(ok,'Review differences. No changes made.')
    print('INTERNAL_RULES_TO_RESTORE',len(plan),flush=True)
    if not args.apply:
        print('CHECK ONLY. Use --apply to repair and update.')
        return
    with tempfile.TemporaryDirectory() as tmp:
        script=Path(tmp)/'classroom.py'
        url='https://raw.githubusercontent.com/ShinyaHaga0910/JDU-Web-Infrastructure/'+REF+'/development/01_roles/cyber_security/tools/web_lab_bootstrap/classroom.py'
        subprocess.run(['curl','-q','-fsS','--proto','=https','--max-time','60',url,'-o',str(script)],check=True)
        if plan:
            repair(ec2,plan)
            time.sleep(4)
            require(scan()==(True,[]),'Recheck after SG changes')
        result=subprocess.run([sys.executable,'-B',str(script),'student-update','--lab-id',lab,'--ref',REF])
    status=invoke(fn,name,{'operation':'installation-check'})
    print('CHECKER',status.get('status','unknown'))
    require(status=={'status':'ready'},'Lambda readiness failed. Check Lambda execution role and logs.')
    require(invoke(fn,name,version_event)=={'status':'ok','version':'v1.2.7'},'Version not verified')
    require(result.returncode==0,'Updater did not finish. Retry --apply.')
    print('READY v1.2.7 - retry P2 in the portal.')

if __name__=='__main__':
    try: main()
    except Exception as exc:
        err=getattr(exc,'response',{}).get('Error',{}).get('Code',type(exc).__name__)
        import traceback
        frame=traceback.extract_tb(exc.__traceback__)[-1]
        print('STOP',err,getattr(exc,'operation_name',''),frame.name,frame.lineno)
        if type(exc)==ValueError and str(exc).startswith(('Instance,','Live template','Accepted teaching')): print(str(exc))
        sys.exit(1)
