"""Stage public teaching resources from the accepted personal signed kit; no services or secrets."""
import argparse
import base64
import hashlib
import json
from pathlib import Path
import sys
import zlib
import shlex
import time

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent

GUEST = '''import hashlib,json,os,stat,tempfile
from pathlib import Path
b=json.loads(Path('/etc/jdu-web/bootstrap.json').read_text())
if os.geteuid()!=0 or any(b[k]!=p[k] for k in ('lab_id','deployment_id','instance_id','role')):
 raise ValueError('Wrong registered node')
root=Path('/var/lib/jdu-web/lesson-resources-r1')
for parent in (root,*root.parents):
 if parent.is_symlink(): raise ValueError('Linked destination refused')
 if parent.exists() and (parent.stat().st_uid!=0 or parent.stat().st_mode&0o022):
  raise ValueError('Root-controlled destination required')
files={name:incoming.read(size) for name,size in p['files'].items()}
if any(len(data)!=p['files'][name] for name,data in files.items()) or incoming.read(1):
 raise ValueError('Wrong resource transfer size')
if any(Path(name).name!=name for name in files): raise ValueError('Invalid name')
if root.exists():
 updates={}
 for name,data in files.items():
  target=root/name
  s=target.lstat()
  if not stat.S_ISREG(s.st_mode) or s.st_uid!=0 or stat.S_IMODE(s.st_mode)!=0o644 or s.st_nlink!=1:
   raise ValueError('Existing different resource retained')
  current=target.read_bytes()
  if current!=data:
   if name!='offline_assets.py' or hashlib.sha256(data).hexdigest() != 'f359f53bc0f6cff1a316bb79bdd8ae2518c2b2875f1053b00569181d312d6c78' or hashlib.sha256(current).hexdigest() not in (
       '1d4738b785d8e4d885e40dd6138bef8cfe4bb4a771e8245b07f796e491dd6815',
       '17a811f6e35b9185d9b4c6010726871f8f07b03258abe1f5141c12fcd2a5ddba',
       '4b700e81946016ed21cd2488553baf6bfc023d801d4a63298489fc693fbd16f5',
       '00be31df38751f84700d9dd17d05af57a3713ec21585ceb4d091be4d6fbe3061',
       '8df98f2156b9759322434e25155fbff3f2d551a7cfbc024b0cc1ae723ec8bb0e'):
    raise ValueError('Existing different resource retained')
   updates[target]=data
 for target,data in updates.items():
  fd,staged=tempfile.mkstemp(prefix='.lesson-update-',dir=root)
  try:
   with os.fdopen(fd,'wb') as f: os.fchmod(f.fileno(),0o644);f.write(data)
   os.replace(staged,target)
  finally:
   Path(staged).unlink(missing_ok=True)
else:
 root.mkdir(mode=0o755)
 for name,data in files.items():
  fd=os.open(root/name,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o644)
  with os.fdopen(fd,'wb') as f: os.fchmod(f.fileno(),0o644);f.write(data)
print(json.dumps(dict(public_resources_ready=True,role=b['role'],file_count=len(files),services_changed=False)))
'''


def packed_command(request):
    # Keep the binary files out of the JSON so even offline resources fit in one SSM command.
    files = {name: base64.b64decode(value, validate=True) for name, value in request['files'].items()}
    header = dict(source=GUEST, request=dict(request, files={name: len(raw) for name, raw in files.items()}))
    data = json.dumps(header).encode() + b'\n' + b''.join(files.values())
    packed = base64.b85encode(zlib.compress(data, 9)).decode()
    program = ("import base64,zlib,json,io;incoming=io.BytesIO(zlib.decompress(base64.b85decode("
               + repr(packed) + ")));header=json.loads(incoming.readline());p=header['request'];exec(header['source'])")
    command='python3 -B -c '+shlex.quote(program)
    if len(command.encode())>60000:
        raise ValueError('Public resource command exceeds the bounded staging size')
    return command


def send_stage(ssm,instance_id,request):
    command_id=ssm.send_command(InstanceIds=[instance_id],DocumentName='AWS-RunShellScript',
        Parameters={'commands':[packed_command(request)],'executionTimeout':['90']},
        TimeoutSeconds=30)['Command']['CommandId']
    for _ in range(45):
        try:
            r=ssm.get_command_invocation(CommandId=command_id,InstanceId=instance_id)
        except ssm.exceptions.InvocationDoesNotExist:
            time.sleep(1);continue
        if r['Status']=='Success':
            return json.loads(r['StandardOutputContent'])
        if r['Status'] in ('Failed','Cancelled','TimedOut','Cancelling'):
            raise ValueError('Inspect failed SSM command '+command_id+' before retrying')
        time.sleep(1)
    raise ValueError('SSM command '+command_id+' is still pending; inspect before retrying')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--installation', required=True, type=Path)
    a = p.parse_args()
    pins = json.loads((ROOT / 'release-map.json').read_text())
    installation = a.installation.absolute()
    installation.relative_to(Path.home())
    kit = installation / 'kit'
    for name, digest in pins['import_pins'].items():
        if hashlib.sha256((kit / name).read_bytes()).hexdigest() != digest:
            raise ValueError('Use the accepted signed course installation')
    sys.path.insert(0, str(kit))
    from release_tools import verify, read, parse
    context = verify(kit, pins['fingerprint'])
    if context['release']['distribution_id'] != pins['distribution_id']:
        raise ValueError('This teaching resource is for the recorded distribution')
    import student
    import boto3
    session = boto3.Session(region_name='us-east-1')
    binding = parse(read(installation / 'binding.private.json', private=True))
    selected = student.identity(context, binding['command_state'], session.client('sts').get_caller_identity()['Account'])
    if selected['binding'] != binding:
        raise ValueError('Use your existing personal binding')
    student.current(context, selected, session)
    from setup_internal_ssh import current_nodes
    nodes = current_nodes(session.client('ec2'), session.client('cloudformation'), selected['state'], selected['baseline'])
    files = {name: read(kit / 'assessment' / name) for name in
             ('catalog-app.tar.gz', 'registry.py', 'assessment-registry.json', 'database_secret.py')}
    for name in ('offline_assets.py', 'database_secret.py'):
        data = (ROOT / name).read_bytes()
        if hashlib.sha256(data).hexdigest() != pins['resource_pins'][name]:
            raise ValueError('Teaching resource differs from the reviewed copy')
        files[name] = data
    for role in ('web', 'db'):
        request = {key: selected['state'][key] for key in ('lab_id', 'deployment_id')}
        request.update(role=role, instance_id=nodes[role]['instance_id'],
                       files={name: base64.b64encode(raw).decode() for name, raw in files.items()})
        result = send_stage(session.client('ssm'), nodes[role]['instance_id'], request)
        if result.get('public_resources_ready') is not True or result.get('role') != role:
            raise ValueError('Inspect the SSM command before retrying')
        print('PUBLIC_LESSON_RESOURCES_READY=' + role)
    print('No packages, database roles, passwords, services, SSH keys or grading registration were changed.')


if __name__ == '__main__':
    main()
