"""Validate the authored P/M material and public-resource helpers. Does not use AWS."""
import ast
import argparse
from datetime import date
import hashlib
from html.parser import HTMLParser
import importlib.util
import io
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tarfile
import tempfile
from unittest.mock import patch
from urllib.parse import unquote, urlparse
import zipfile

sys.dont_write_bytecode = True
ROOT=Path(__file__).resolve().parents[1]
PROJECT=Path(os.environ.get('JDU_WEB_PROJECT_ROOT', str(Path(__file__).resolve().parents[3] / 'development')))
from markdown_it import MarkdownIt
from pypdf import PdfReader
from content import MODULES,LANGS,PLACES
from curriculum import ACTIVE_NUMBERS, ACTIVE_ORDER, RAW_MAXIMUM, POLICY, active_registry, display_task, display_task_references, task_page
MODULES_BY_NUMBER = {int(m["id"][1:]): m for m in MODULES}
MODULES = [MODULES_BY_NUMBER[n] for n in ACTIVE_NUMBERS]
from build import P5_SCREENS,KIT,EXPECTED_REGISTRY,MATERIAL_REVISION,L
from p5_diagrams import sg_stem, SG_STAGES, SG_HEIGHT, STEPS as P5_STEPS, WIDTH as P5_WIDTH, HEIGHT as P5_HEIGHT
from p5_review import P5_GRADING_HEADING
from dns_steps import P2_STEP_DIAGRAMS
from postgres_steps import SCREENSHOTS
from postgres_diagrams import P3_STEP_DIAGRAMS
from catalog_diagrams import P4_STEP_DIAGRAMS, WIDTH as CATALOG_WIDTH, diagram_height as catalog_diagram_height
from checks import CHECKS
from diagrams import diagram_stem
from command_notes import annotated_blocks,command_groups,executable_only,explanation,CONFIG_STEPS
from PIL import Image
import xml.etree.ElementTree as ET
from explanations import LABELS,STEP_NOTES,MODULE_NOTES,READING,ROUTES,OUTPUT_EXAMPLES


class Page(HTMLParser):
    def __init__(self):
        super().__init__();self.links=[];self.ids=set();self.lang=None;self.tables=0;self.bad_th=0;self.main=0
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=='html':self.lang=a.get('lang')
        if tag=='a' and a.get('href'):self.links.append(a['href'])
        if tag=='img' and a.get('src'):self.links.append(a['src'])
        if a.get('id'):self.ids.add(a['id'])
        if tag=='main':self.main+=1
        if tag=='table':self.tables+=1
        if tag=='th' and a.get('scope')!='col':self.bad_th+=1


def main():
    parser_args=argparse.ArgumentParser()
    parser_args.add_argument('--output',type=Path,default=ROOT/'validation.public.json')
    args=parser_args.parse_args()
    checks=[]
    def published(text):
        return display_task_references(text).replace('\u2013','-').replace('\u2014','-')
    def ok(name,condition):
        if not condition:raise AssertionError(name)
        checks.append(name)
    registry_raw=(KIT/'assessment/assessment-registry.json').read_bytes();reg=active_registry(json.loads(registry_raw))
    ok('frozen_registry_sha256',hashlib.sha256(registry_raw).hexdigest()==EXPECTED_REGISTRY)
    ok('active_mission_points_59',reg['raw_points_by_mission']==dict(M1=8,M2=13,M4=9,M5=13,M6=16))
    ok('all_active_tasks_count_toward_the_total',reg['raw_points_by_task']==
       POLICY['intro_points']|POLICY['practice_points']|POLICY['mission_points']
       and sum(reg['raw_points_by_task'].values())==RAW_MAXIMUM)
    parser=MarkdownIt('commonmark',{'html':False}).enable('table')
    docs={};code={};fences=0
    for lang in LANGS:
        for kind in ('practice','missions'):
            path=ROOT/'docs'/lang/(kind+'-full.md');value=path.read_text(encoding='utf-8');docs[lang,kind]=value
            ok(f'{lang}_{kind}_simple_install_commands','--no-install-recommends' not in value)
            tokens=parser.parse(value)
            ok(f'{lang}_{kind}_browser_grading',not any(x in value for x in
                ('jdu-web-check','jdu-web-my-progress','--functional','--no-submit','--retry','--prepare-stop','--observe-stopped')))
            code[lang,kind]=[(t.info,t.content) for t in tokens if t.type=='fence']
            prefix = 'P' if kind=='practice' else 'M'
            ok(f'{lang}_{kind}_tasks',all(re.search(r'^## '+display_task(prefix+str(n))+r'\b',value,re.M) for n in ACTIVE_NUMBERS))
            ok(f'{lang}_{kind}_no_private_student_data',not any(x in value for x in
                ('965244652544','jdutestuser1@','?session=','X-Amz-Signature=','PRIVATE KEY','Fictional-Practice-Admin-Only')))
            if kind=='missions':
                ok(f'{lang}_mission_order',' → '.join(map(display_task,ACTIVE_ORDER)) in value)
                ok(f'{lang}_all_59_criteria',all(published(CHECKS[cid][lang]) in value
                   for t in reg['tasks'] if t['category']=='automated_mission' for cid in t['progress_scored_checks']))
            else:
                ok(f'{lang}_{kind}_working_guide',all(published(p[lang]) in value for p in READING))
                ok(f'{lang}_{kind}_routes',all(published(purpose[lang]) in value for _,_,_,purpose in ROUTES))
                for module in MODULES:
                    for i,step in enumerate(module['steps'],1):
                        key=f"{module['id']}.{i}"
                        heading = published(P5_GRADING_HEADING if key == 'P6.5' else key)
                        block=re.search(r'^#### '+re.escape(heading)+r'\b(.*?)(?=^#### |^## |\Z)',value,re.M|re.S)
                        ok(f'{lang}_explains_{key}',block is not None and (key not in STEP_NOTES or published(STEP_NOTES[key][lang]) in block[0]))
                    ok(f'{lang}_understanding_{module["id"]}',all(published(note[lang]) in value for note in MODULE_NOTES[module['id']].values()))
            pdf=PdfReader(ROOT/'output/pdf'/f'web_lab_{kind}_{lang}.pdf')
            text='\n'.join(page.extract_text() or '' for page in pdf.pages)
            ok(f'{lang}_{kind}_pdf_A4',all(abs(float(p.mediabox.width)-595.276)<1 and abs(float(p.mediabox.height)-841.890)<1 for p in pdf.pages))
            ok(f'{lang}_{kind}_pdf_text',len(text)>5000 and all(display_task(prefix+str(n)) in text for n in ACTIVE_NUMBERS) and '\ufffd' not in text and '\x00' not in text)
            images=sum(sum(obj.get_object().get('/Subtype')=='/Image' for obj in p.get('/Resources',{}).get('/XObject',{}).values()) for p in pdf.pages)
            ok(f'{lang}_{kind}_pdf_figures',images==(25+len(P5_SCREENS)+len(P5_STEPS)+len(SG_STAGES)+len(P2_STEP_DIAGRAMS)+1+len(SCREENSHOTS)+len(P3_STEP_DIAGRAMS)+len(P4_STEP_DIAGRAMS) if kind=='practice' else 9))
            if kind=='practice':
                expected=sum(sum(active for active,_ in command_groups(s['code'])) for m in MODULES for i,s in enumerate(m['steps'],1) if s['code'] and (m['id'],i) not in CONFIG_STEPS)
                # P2.3 has four editor operations; P3.2/P3.3 add two each.
                ok(f'{lang}_pdf_numbered_comments',len(re.findall(r'(?:#|--) \d+\.',text))==expected+8)
                ok(f'{lang}_pdf_comment_text',re.sub(r'\s+','',explanation('id -un',lang)) in re.sub(r'\s+','',text))
    for kind in ('practice','missions'):
        normalized={lang:[(info,executable_only(source)) for info,source in code[lang,kind]] for lang in LANGS}
        ok(kind+'_identical_executable_code_in_3_languages',normalized['ja']==normalized['ru']==normalized['uz'])
    for lang in LANGS:
        for kind,prefix in [('practice','P'),('missions','M')]:
            index=(ROOT/'docs'/lang/(kind+'.md')).read_text(encoding='utf-8')
            ok(f'{lang}_{kind}_index',all(f']({task_page(prefix+str(n))})' in index for n in ACTIVE_NUMBERS))
            for number in ACTIVE_NUMBERS:
                name=prefix+str(number)
                value=(ROOT/'docs'/lang/task_page(name)).read_text(encoding='utf-8')
                ok(f'{lang}_{name}_page',value.startswith('# '+display_task(name)+' '))
                if prefix=='P':
                    for step in range(1,len(MODULES_BY_NUMBER[number]['steps'])+1):
                        key=f'{name}.{step}'
                        heading = published(P5_GRADING_HEADING if key == 'P6.5' else key)
                        ok(f'{lang}_{key}_page_step',f'### {heading} ' in value and (key not in STEP_NOTES or published(STEP_NOTES[key][lang]) in value))
                    if name == 'P6':
                        steps = re.split(r'^### P5\.\d+ ', value, flags=re.M)[1:]
                        ok(f'{lang}_p5_environments',
                           re.findall(r'^### P5\.(\d+) ', value, re.M) == list('123456789')
                           and all(f'**{L["place"][lang]}:**' in step for step in steps)
                           and all(f'-**{role}**' in steps[n-1] for n, role in
                                   ((5, 'db'), (6, 'web'), (7, 'db'), (8, 'bastion')))
                           and 'sudo cat /etc/nginx/sites-available/jdu-catalog' not in value)
                        sg = steps[4]
                        focus = {
                            2: ('catalog_practice_setup', 'catalog_practice_app', 'NOLOGIN', 'Cannot login'),
                            3: ('/etc/jdu-catalog/', 'setup.env', 'profiles/practice.setup.env', 'rm',
                                'profiles/practice.app.env', 'activate', 'app.env', 'active'),
                            4: ('/admin/', '404 Not Found', 'TCP 80'),
                            5: ('WebSg', 'DbSg', 'BastionSg', 'JDU-P5-exercise', 'TCP 8080', 'TCP 5432'),
                            6: ('/etc/jdu-catalog/app.env', '-rw-------', 'root root', '/opt/jdu-catalog/app', 'find'),
                            8: ('practice_admin', 'Practice keyboard', 'Practice mouse', 'TCP 8080'),
                        }
                        for n in P5_STEPS:
                            path = ROOT/'assets'/lang/f'p5-step-{n}.png'
                            source = f'../../assets/{lang}/{path.name}'
                            ok(f'{lang}_p5_{n}_figure_location',
                               steps[n-1].count(source)==1 and value.count(source)==1)
                            with Image.open(path) as img:
                                ok(f'{lang}_p5_{n}_figure_size', img.size==(P5_WIDTH*2, P5_HEIGHT[n]*2))
                            graphic=ET.parse(path.with_suffix('.svg')).getroot()
                            labels=' '.join(graphic.itertext())
                            arrows = graphic.findall('{http://www.w3.org/2000/svg}polygon')
                            if n == 2:
                                ok(f'{lang}_p5_role_connections',
                                   len(arrows) == 2 and 'jdu_catalog_practice' in labels
                                   and [el.text for el in graphic.findall('{http://www.w3.org/2000/svg}text')
                                        if el.text in ('LOGIN', 'NOLOGIN')] == ['NOLOGIN', 'LOGIN'])
                            if n == 3:
                                fields = [el.text for el in graphic.findall('{http://www.w3.org/2000/svg}text')]
                                ok(f'{lang}_p5_setup_files', len(arrows) == 2 and
                                   [v for v in fields if v.endswith('.env')] ==
                                   ['setup.env', 'profiles/practice.setup.env', 'profiles/practice.app.env', 'app.env'])
                            ok(f'{lang}_p5_{n}_figure_content',
                               all(term in labels for term in focus[n])
                               and graphic.attrib['viewBox']==f'0 0 {P5_WIDTH} {P5_HEIGHT[n]}'
                               and len(arrows)>=1)
                            if n == 6:
                                fields = [el.text for el in graphic.findall('{http://www.w3.org/2000/svg}text')]
                                ok(f'{lang}_p5_file_permissions',
                                   all(user in fields for user in ('root', 'catalog'))
                                   and len(arrows) == 2 and arrows[0].get('fill') != arrows[1].get('fill')
                                   and len(graphic.findall('{http://www.w3.org/2000/svg}line')) == 2)
                            if n in (3, 6):
                                ok(f'{lang}_p5_{n}_web_frame',
                                   '10.20.1.20' in labels and '-web' in labels and
                                   any(int(el.get('width',0))>=1000 and int(el.get('height',0))>=420 and el.get('stroke')
                                       for el in graphic.findall('{http://www.w3.org/2000/svg}rect')))
                        ok(f'{lang}_p5_permissions_screenshots_only',
                           steps[0].count('![') == 2 and all(name in steps[0] for name in
                           ('p5-1-role-list.png', 'p5-1-table-privileges.png')))
                        ok(f'{lang}_p5_db_text_only',
                           '![' not in steps[6] and all(v in steps[6] for v in
                           ('pg_hba.conf', '10.20.1.20/32', 'scram-sha-256', 'arwd')))
                        ok(f'{lang}_p5_distinct_browser_checks',
                           'http://web.lab.test/' in steps[3] and 'http://web.lab.test/' not in steps[7]
                           and 'http://admin.lab.test:8080/admin/' in steps[7]
                           and all(item in step for step in (steps[3], steps[7])
                                   for item in ('Practice keyboard','Practice mouse')))
                        ok(f'{lang}_p5_sg_servers', sg.split('\n\n')[2].splitlines() ==
                           ['- ' + PLACES[role][lang] for role in ('db', 'web')])
                        ok(f'{lang}_p5_sg_guide', all(term in sg for term in (
                            'p5-db-security-groups.png', 'BootstrapSg', 'Description', 'JDU-P5-exercise',
                            'p5-db-outbound-rules.jpg', 'BastionSg'))
                            and not re.search(r'[PM]4|JDU-M5|p5-db-inbound-m5|STUDENT-UPDATE|C12', sg))
                        parts = re.split(r'^#### [1-5]\. ', sg, flags=re.M)[1:]
                        probe = 'curl -I --connect-timeout 3 http://10.20.1.20:8080/admin/'
                        ok(f'{lang}_p5_screens_in_order',
                           all('Instance ID' in parts[i] for i in (0,2))
                           and re.findall(r'/shared/(p5-[\w-]+\.(?:jpg|png))', sg) == list(P5_SCREENS)
                           and 'p5-web-save.jpg' not in sg
                           and all('p5-egress-'+name+'.jpg' in parts[4] for name in ('rules','delete','save','result')))
                        for stage in SG_STAGES:
                            path = ROOT/'assets'/lang/(sg_stem(stage)+'.png')
                            graphic = ET.parse(path.with_suffix('.svg')).getroot()
                            labels = ' '.join(graphic.itertext())
                            with Image.open(path) as img:
                                ok(f'{lang}_p5_sg_{stage}_diagram',
                                   img.size == (P5_WIDTH*2, SG_HEIGHT*2) and
                                   parts[stage-1].count(f'../../assets/{lang}/{path.name}') == 1 and
                                   all(term in labels for term in ('DbSg','WebSg','Outbound rules','Inbound rules',
                                       '10.20.2.20','10.20.1.20','TCP 8080','curl','Nginx',
                                       {3:'Source = DbSg',4:'curl: (28)',5:'Destination = WebSg'}[stage])))
                            if stage == 5:
                                frames = [r for r in graphic.findall('{*}rect') if r.get('stroke-width') == '3']
                                servers = [r for r in graphic.findall('{*}rect') if r.get('stroke-width') == '2']
                                titles = [t for t in graphic.findall('{*}text') if t.text.startswith(('WebSg ', 'DbSg '))]
                                ok(f'{lang}_p5_sg_5_outer_labels', len(frames) == len(servers) == len(titles) == 2)
                                for frame,server,title in zip(frames, servers, titles):
                                    x,y,w,h = (float(frame.get(k)) for k in ('x','y','width','height'))
                                    a,b,c,d = (float(server.get(k)) for k in ('x','y','width','height'))
                                    ok(f'{lang}_p5_sg_5_{title.text.split()[0]}_frame',
                                       x < a < a+c < x+w and y < b < b+d < y+h
                                       and x < float(title.get('x')) < x+w and float(title.get('y')) < y)
                        for filename,screen in P5_SCREENS.items():
                            with Image.open(ROOT/'assets/shared'/filename) as photo:
                                w,h = photo.size
                                ok(f'{lang}_{filename}_focus', list(photo.size)==screen['size']
                                   and all(0<=x<x+dx<=w and 0<=y<y+dy<=h for x,y,dx,dy in screen['boxes']))
                        ok(f'{lang}_p5_sg_sequence',
                           re.findall(r'^#### (\d+)\. ', sg, re.M) == list('12345')
                           and all(f'**{L["expect"][lang]}**' in part for part in parts)
                           and all(all(term in part for term in terms) for part, terms in zip(parts, (
                               ('DbSg', 'Outbound rules', 'WebSg'),
                               (probe, 'HTTP/1.1 403 Forbidden', '10.20.1.10', 'Nginx'),
                               ('WebSg', 'Edit inbound rules', 'Source', 'DbSg', 'JDU-P5-exercise', 'Delete', 'BastionSg', 'Save rules'),
                               (probe, 'curl: (28)', 'Nginx'),
                               ('DbSg', 'Edit outbound rules', 'Destination', 'WebSg', 'Save rules'))))
                           and sg.count(probe) == 2)
                else:
                    if name == 'M4':
                        step = value.split('\n2. **', 1)[1].split('\n3. **', 1)[0]
                        ok(f'{lang}_m3_schema_grant_step', all(term in step for term in (
                            'P3.5', '02_prepare_schema.sql', '--profile mission', '-d jdu_catalog',
                            'catalog_app', 'USAGE', 'ALTER ROLE')))
                        ok(f'{lang}_m3_schema_grant_score', 'USAGE' in CHECKS['WEB05_DATABASE_OWNER'][lang])
                    if name == 'M5':
                        after_login = value.split('http://admin.lab.test:8080/admin/', 1)[1]
                        blocks = after_login.split('\n\n')
                        ok(f'{lang}_m4_records_before_overview',
                           blocks[1].startswith('| ') and blocks[2].startswith('## ')
                           and all(row['code'] in blocks[1] and value.count(row['code']) == 1
                                   for row in reg['profiles']['mission']['records']))
                    if name == 'M6':
                        ok(f'{lang}_m5_sg_exercise',
                           all(term in value for term in ('JDU-M5-exercise', 'TCP', '5432')))
                    task=next(t for t in reg['tasks'] if t['id']==name)
                    criteria=task['progress_scored_checks']
                    valid_rows=(all(value.count(cid)==1 for cid in criteria) if name=='M0' else
                                all(f'| {i} | {published(CHECKS[cid][lang])} |' in value for i,cid in enumerate(criteria,1)))
                    ok(f'{lang}_{name}_page_checks',valid_rows)
    for lang in LANGS:
        for task in ('p0','m0'):
            text=(ROOT/'docs'/lang/(task+'.md')).read_text(encoding='utf-8')
            for filename in ('ec2-session-manager-instances.png', 'ec2-session-manager-connect.png'):
                ok(f'{lang}_{task}_{filename}', text.count(filename)==1)
    # Check Markdown paths too: GitHub is the primary reading entrance.
    for path in [ROOT/'README.md',ROOT/'TEACHER-NOTES.md',*(ROOT/'docs').rglob('*.md')]:
        for token in parser.parse(path.read_text(encoding='utf-8')):
            for child in token.children or []:
                if child.type not in ('link_open','image'):continue
                href=child.attrGet('src' if child.type=='image' else 'href');uri=urlparse(href)
                ok('retired_markdown_link_'+str(len(checks)),
                    Path(unquote(uri.path)).name not in ('start.md','portal.md')
                    and not (uri.hostname or '').endswith('.gpb.lambda-web.us-east-1.on.aws'))
                if uri.scheme:continue
                target=path.parent/unquote(uri.path) if uri.path else path
                ok('markdown_link_'+str(len(checks)),target.exists())
    annotations=0
    for module in MODULES:
        for number,step in enumerate(module['steps'],1):
            if not step['code']:continue
            for lang in LANGS:
                blocks=annotated_blocks(module['id'],number,step['code'],lang)
                joined='\n'.join(source for _,source in blocks)
                ok(f'{lang}_{module["id"]}_{number}_executable_preserved',executable_only(joined)==step['code'])
                if (module['id'],number) in CONFIG_STEPS:
                    ok(f'{lang}_{module["id"]}_{number}_config_unchanged',blocks==[('text',step['code'])])
                else:
                    expected=sum(active for active,_ in command_groups(step['code']))
                    comments=re.findall(r'^(?:#|--) (\d+)\. (.+)$',joined,re.M)
                    ok(f'{lang}_{module["id"]}_{number}_every_command_annotated',[int(n) for n,_ in comments]==list(range(1,expected+1)) and all(len(text)>=8 for _,text in comments))
                    if lang=='ja':annotations+=expected
    for lang in LANGS:
        for prefix in ('P','M'):
            for number in ACTIVE_NUMBERS:
                task=prefix+str(number)
                md=(ROOT/'docs'/lang/task_page(task)).read_text(encoding='utf-8')
                images=[c for t in parser.parse(md) for c in t.children or [] if c.type=='image']
                expected_images={'P0': 10, 'M0': 3, 'P1': 5, 'P2': 7, 'P4': 1+len(SCREENSHOTS)+len(P3_STEP_DIAGRAMS),
                                 'P5': 4+len(P4_STEP_DIAGRAMS), 'M4': 2, 'P6': 4+len(P5_SCREENS)+len(P5_STEPS)+len(SG_STAGES)}.get(task, 1)
                diagram_link=f'../../assets/{lang}/{diagram_stem(task)}.png'
                ok(f'{lang}_{task}_diagram_in_page',len(images)==expected_images
                   and images[0].attrGet('src')==diagram_link and bool(images[0].content.strip()))
                if task=='P0':
                    ok(f'{lang}_P0_resources_already_staged','stage_resources.py' not in md and 'YOUR-INSTALLATION-DIRECTORY' not in md)
                if task=='P2':
                    for step in P2_STEP_DIAGRAMS:
                        source=f'../../assets/{lang}/p2-step-{step}.png'
                        ok(f'{lang}_P2_{step}_diagram_once',sum(c.attrGet('src')==source for c in images)==1)
                        step_path=ROOT/'assets'/lang/f'p2-step-{step}.png'
                        with Image.open(step_path) as img:ok(f'{lang}_P2_{step}_diagram_size',img.size==(2080,1360))
                        labels=[t.text for t in ET.parse(step_path.with_suffix('.svg')).iter('{http://www.w3.org/2000/svg}text')]
                        expected_labels={
                            1: {'/etc/bind/named.conf.options','/etc/bind/named.conf.local','/etc/bind/zones/db.lab.test','10.20.2.30'},
                            4: {'Shell / dig','BIND 9','127.0.0.1','NOERROR / 10.20.1.20'},
                            5: {'dig','UDP + TCP 53','10.20.1.10','10.20.1.20','10.20.2.10'},
                            6: {'/etc/netplan/*.yaml','DNS: 10.20.2.10','use-dns: false'},
                            7: {'curl','Firefox','1 DNS / UDP + TCP 53','2 HTTP / TCP 80','guide.lab.test → 10.20.1.20'},
                        }[step]
                        ok(f'{lang}_P2_{step}_diagram_operation',expected_labels<=set(labels))
                    section=re.search(r'### P2\.3 .*?(?=\n### P2\.4 )',md,re.S).group()
                    ok(f'{lang}_P2_3_numbered_shell_commands',re.findall(r'^# (\d+)\.',section,re.M)==['1','2','3','4'])
                    ok(f'{lang}_P2_3_explains_settings','hostmaster@lab.test' in section and '`allow-transfer`' in section
                       and ('**'+L['trouble'][lang]+':**') not in section)
                    ok(f'{lang}_P2_firefox_launch_only',md.count('firefox-launch-menu.png')==1
                       and 'Applications' in md and 'Internet' in md and 'FireFox' in md)
                    options=re.search(r'```text\n(acl .*?)\n```',md,re.S).group(1)
                    addresses=lambda pattern:set(re.search(pattern,options).group(1).replace(';',' ').split())
                    ok(f'{lang}_P2_query_sources',addresses(r'acl "jdu_clients"\s*\{([^}]+)\}')=={'127.0.0.1','10.20.1.10','10.20.1.20'})
                    ok(f'{lang}_P2_dns_listener',addresses(r'listen-on\s*\{([^}]+)\}')=={'127.0.0.1','10.20.2.10'})
                    ok(f'{lang}_P2_forwarder',addresses(r'forwarders\s*\{([^}]+)\}')=={'10.20.0.2'})
                    records=dict(re.findall(r'^(\S+) IN A (10\.20\.\d+\.\d+)$',md,re.M))
                    expected=next(t for t in reg['tasks'] if t['id']=='P2')['expected']['records']
                    ok(f'{lang}_P2_records_match_grader',records=={'dns':'10.20.2.10',**{k.removesuffix('.lab.test'):v for k,v in expected.items()}})
                    ok(f'{lang}_P2_query_destinations',set(re.findall(r'dig @(\d+\.\d+\.\d+\.\d+)',md))=={'127.0.0.1','10.20.2.10'})
                    ok(f'{lang}_P2_os_resolver',bool(re.search(r'nameservers:\s*\n\s*addresses: \[10\.20\.2\.10\]',md)))
                if task=='M2':
                    records=dict(re.findall(r'^\| ([\w-]+\.lab\.test) \| [^|]+ \| (10\.20\.\d+\.\d+) \|$',md,re.M))
                    expected=next(t for t in reg['tasks'] if t['id']=='M2')['expected']['records']
                    ok(f'{lang}_M2_records_match_grader',records==expected)
                    ok(f'{lang}_M2_query_destination',set(re.findall(r'dig @(\d+\.\d+\.\d+\.\d+)',md))=={'10.20.2.10'})
                if task=='P5':
                    p4_9 = re.search(r'^### P4\.9 .*?(?=^### |^## |\Z)', md, re.M | re.S)
                    for screen in ('login', 'items'):
                        source = f'../../assets/shared/catalog-admin-{screen}.png'
                        ok(f'{lang}_P4_9_catalog_{screen}_screenshot', p4_9 and source in p4_9[0]
                           and sum(c.attrGet('src') == source for c in images) == 1)
                    grade_section = re.search(r'^### P4\.11 .*?(?=^### |^## |\Z)', md, re.M | re.S)
                    ok(f'{lang}_P4_11_grading_text_only', grade_section and '![' not in grade_section[0])
                    for step in P4_STEP_DIAGRAMS:
                        source=f'../../assets/{lang}/p4-step-{step}.png'
                        section=re.search(rf'^### P4\.{step} .*?(?=^### |^## |\Z)',md,re.M|re.S)
                        ok(f'{lang}_P4_{step}_component_diagram',section and source in section[0]
                           and sum(c.attrGet('src')==source for c in images)==1)
                        step_path=ROOT/'assets'/lang/f'p4-step-{step}.png'
                        with Image.open(step_path) as img:
                            ok(f'{lang}_P4_{step}_component_diagram_size',img.size==(CATALOG_WIDTH*2,catalog_diagram_height(step)*2))
                image_path=ROOT/'assets'/lang/(diagram_stem(task)+'.png')
                with Image.open(image_path) as img:ok(f'{lang}_{task}_diagram_size',img.size==(2080,1360))
                svg=ET.parse(image_path.with_suffix('.svg')).getroot()
                text_count=len(list(svg.iter('{http://www.w3.org/2000/svg}text')))
                ok(f'{lang}_{task}_editable_svg',svg.attrib['viewBox']=='0 0 1040 680' and text_count>=10)
                if task in ('P2','M2','P4','M4','P5','M5','P6','M6'):
                    tags=list(svg.iter('{http://www.w3.org/2000/svg}text'))
                    if task in ('P2','M2'):
                        ok(f'{lang}_{task}_dns_listener_and_forwarder_in_diagram',
                           any(t.text=='listen-on / UDP + TCP 53' for t in tags)
                           and any(t.text=='forwarders  10.20.0.2' for t in tags)
                           and any(t.text==('guide.lab.test' if task=='P2' else 'web.lab.test') for t in tags))
                    ok(f'{lang}_{task}_subnet_labels',all(any(label in (t.text or '') for t in tags)
                       for label in ('10.20.1.0/24','10.20.2.0/24')))
                    expected=[('10.20.1.20',172,447)]
                    expected += [('10.20.2.10',468,628)] if task.endswith('4') else [('10.20.1.10',172,447)]
                    expected += [('10.20.2.10',468,628)] if task.endswith('2') else [('10.20.2.20',468,628)]
                    if task=='P4':
                        expected += [('10.20.2.30',468,628)]
                        ok(f'{lang}_{task}_package_download_path',any('APT / HTTP / TCP 80'==t.text for t in tags)
                           and any('PostgreSQL' in (t.text or '') for t in tags))
                    nodes=[r for r in svg.iter('{http://www.w3.org/2000/svg}rect')
                           if r.attrib.get('fill') in ('#e7f4f2','#f4f7fa')
                           and float(r.attrib['width'])>=150 and float(r.attrib['height'])>=86]
                    def correct_subnet(ip,low,high):
                        points=[t for t in tags if t.text==ip]
                        if len(points)!=1:return False
                        x,y=float(points[0].attrib['x']),float(points[0].attrib['y'])
                        containers=[r for r in nodes if float(r.attrib['x'])<x<float(r.attrib['x'])+float(r.attrib['width'])
                                    and float(r.attrib['y'])<y<float(r.attrib['y'])+float(r.attrib['height'])]
                        return len(containers)==1 and all(
                            410<=float(r.attrib['x']) and float(r.attrib['x'])+float(r.attrib['width'])<=963
                            and low<=float(r.attrib['y']) and float(r.attrib['y'])+float(r.attrib['height'])<=high for r in containers)
                    ok(f'{lang}_{task}_servers_in_correct_subnets',all(correct_subnet(*item) for item in expected))
                if task in ('P1','P5','P6','M1','M5','M6'):
                    tags=list(svg.iter('{http://www.w3.org/2000/svg}text'))
                    ok(f'{lang}_{task}_internet_aws_boundary',
                       any(t.text=='AWS' for t in tags) and any(t.text=='VPC  10.20.0.0/16' for t in tags)
                       and any(t.text=='IGW' and float(t.attrib['x'])==386 for t in tags)
                       and all(float(t.attrib['x'])>386 for t in tags if t.text=='EC2'))
    ok('41_detailed_steps',sum(len(m['steps']) for m in MODULES)==41)
    for module in MODULES:
        for i,step in enumerate(module['steps'],1):
            fields = ('why','expect')
            if module['id']=='P0' and i in (1,2):
                fields = ('why',) if i==1 else ('why','expect')
            ok(f'{module["id"]}.{i}_step_fields',all(all(step[field].values()) for field in fields))
    bash_check = ['wsl.exe', 'bash', '-n'] if os.name == 'nt' else ['bash', '-n']
    for info,source in code['ja','practice']+code['ja','missions']:
        if info=='bash':
            result=subprocess.run(bash_check,input=source,text=True,encoding='utf-8',capture_output=True)
            ok('bash_fence_'+str(fences+1),result.returncode==0)
            fences+=1
    for path in (ROOT/'output/html').rglob('*.html'):
        page=Page();page.feed(path.read_text(encoding='utf-8'))
        ok('html_structure_'+path.parent.name+'_'+path.stem,page.lang in LANGS and page.main==1 and page.bad_th==0)
        for href in page.links:
            uri=urlparse(href)
            ok('retired_html_link_'+str(len(checks)),
                Path(unquote(uri.path)).name not in ('start.html','portal.html')
                and not (uri.hostname or '').endswith('.gpb.lambda-web.us-east-1.on.aws'))
            if uri.scheme:continue
            target=(path.parent/unquote(uri.path)) if uri.path else path
            ok('html_link_'+str(len(checks))+' '+str(path.relative_to(ROOT))+' -> '+href,target.exists())
            if uri.fragment:
                dest=Page();dest.feed(target.read_text(encoding='utf-8'))
                ok('html_anchor_'+str(len(checks)),uri.fragment in dest.ids)
    for path in (ROOT/'resources').glob('*.py'):
        ast.parse(path.read_text(encoding='utf-8'))
    spec=importlib.util.spec_from_file_location('lesson_assets',ROOT/'resources/offline_assets.py')
    helper=importlib.util.module_from_spec(spec);spec.loader.exec_module(helper)
    raw=(KIT/'assessment/catalog-app.tar.gz').read_bytes()
    files=helper.unpack(raw,reg)
    ok('actual_signed_app_all_files',len(files)==len(reg['application_manifest']['files'])+1)
    try:helper.unpack(raw+b'changed',reg)
    except ValueError:checks.append('modified_app_rejected')
    else:raise AssertionError('modified app accepted')
    for name in ('jdu-catalog/../escape','jdu-catalog/link'):
        output=io.BytesIO()
        with tarfile.open(fileobj=output,mode='w:gz') as tar:
            member=tarfile.TarInfo(name)
            if name.endswith('link'):member.type=tarfile.SYMTYPE;member.linkname='/etc/passwd'
            else:member.size=1
            tar.addfile(member,io.BytesIO(b'x') if member.isfile() else None)
        evil=output.getvalue();digest=hashlib.sha256(evil).hexdigest()
        with patch.object(helper,'APP_HASH',digest):
            try:helper.unpack(evil,dict(reg,application_archive_sha256=digest))
            except ValueError:checks.append('unsafe_tar_rejected_'+name.rsplit('/',1)[-1])
            else:raise AssertionError('unsafe tar accepted')
    with tempfile.TemporaryDirectory() as tmp:
        target=Path(tmp)/'file'
        with patch.object(os,'O_NOFOLLOW',getattr(os,'O_NOFOLLOW',0),create=True), patch.object(os,'fchmod',getattr(os,'fchmod',lambda fd,mode:None),create=True):
            helper.retain(target,b'one');helper.retain(target,b'one')
            try:helper.retain(target,b'two')
            except ValueError:checks.append('different_existing_file_preserved')
            else:raise AssertionError('overwritten resource')
        ok('same_resource_retry',target.read_bytes()==b'one')
    pins=json.loads((ROOT/'resources/release-map.json').read_text())
    ok('resource_hash_pins',all(hashlib.sha256((KIT/n).read_bytes()).hexdigest()==v for n,v in pins['import_pins'].items()) and
       all(hashlib.sha256((ROOT/'resources'/n).read_bytes()).hexdigest()==v for n,v in pins['resource_pins'].items()))
    ok('current_password_helper', (ROOT/'resources/database_secret.py').read_bytes() ==
       (PROJECT/'01_roles/cyber_security/tools/web_lab_assessment/database_secret.py').read_bytes())
    ok('current_app_password_policy', b"len(config['DB_PASSWORD']) < 4" in helper.classroom_configuration(files['configuration.py']))
    ok('current_django_db_password_policy', b"required('DB_PASSWORD',4)" in
       helper.classroom_app_overlays(files)['jdu_catalog/settings.py'][0])
    import base64,zlib
    contents={n:base64.b64encode((KIT/'assessment'/n).read_bytes()).decode() for n in ('catalog-app.tar.gz','registry.py','assessment-registry.json','database_secret.py')}
    contents['offline_assets.py']=base64.b64encode((ROOT/'resources/offline_assets.py').read_bytes()).decode()
    spec=importlib.util.spec_from_file_location('lesson_staging',ROOT/'resources/stage_resources.py')
    staging=importlib.util.module_from_spec(spec);spec.loader.exec_module(staging)
    request=dict(files=contents,lab_id='fictional-lab',deployment_id='00000000-0000-4000-8000-000000000000',instance_id='i-00000000000000000',role='web')
    packed_command=staging.packed_command(request)
    ok('ssm_public_resources_bounded',len(packed_command.encode())<60000)
    ast.parse(staging.GUEST)
    ok('ssm_resources_do_not_configure_services',not any(x in staging.GUEST for x in ('systemctl','ALTER ROLE','CREATE ROLE','chpasswd','apt-get','progress.credentials')))
    for sub in ('','foundation'):
        for name in ('STUDENT.md','TEACHER.md'):
            ok('distribution_reference_'+sub+'_'+name,(ROOT/'distribution'/sub/name).read_bytes()==(KIT/sub/name).read_bytes())
    package=ROOT/'output/web-lab-pm-r1.zip'
    with zipfile.ZipFile(package) as z:
        hashes=json.loads(z.read('web-lab-pm-r1/TEACHING-FILE-HASHES.json'))
        ok('zip_exact_inventory',set(z.namelist())=={'web-lab-pm-r1/'+p for p in hashes}|{'web-lab-pm-r1/TEACHING-FILE-HASHES.json'})
        ok('zip_all_hashes',all(hashlib.sha256(z.read('web-lab-pm-r1/'+p)).hexdigest()==v for p,v in hashes.items()))
    result=dict(scope='D12_P_M_materials_local_checks_not_AWS_walkthrough',checked_on=date.today().isoformat(),
        languages=list(LANGS),material_revision=MATERIAL_REVISION,practice_tasks=6,practice_steps=41,
        task_pages=36,task_diagrams=36,numbered_command_comments_per_language=annotations,executable_source_preserved=True,
        explained_steps=sum(key.split(".")[0] in ACTIVE_ORDER for key in STEP_NOTES),module_understanding_questions=sum('question' in MODULE_NOTES[module['id']] for module in MODULES),communication_routes=len(ROUTES),
        worked_output_examples=len(OUTPUT_EXAMPLES),mission_tasks=6,scored_checks=RAW_MAXIMUM,raw_points=RAW_MAXIMUM,
        checks_passed=len(checks),bash_blocks_syntax_checked=fences,
        pdfs={p.name:dict(pages=len(PdfReader(p).pages),bytes=p.stat().st_size) for p in (ROOT/'output/pdf').glob('*.pdf')},
        distribution_id=pins['distribution_id'],registry_sha256=EXPECTED_REGISTRY,package_sha256=hashlib.sha256(package.read_bytes()).hexdigest(),
        new_material_AWS_walkthrough=False,native_language_review=False,teacher_visual_review=False,class_ready=False)
    args.output.write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n',encoding='utf-8',newline='\n')
    print(json.dumps(result,ensure_ascii=True))

if __name__=='__main__':main()
