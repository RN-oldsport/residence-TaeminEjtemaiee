"""قواعد ثبت شواهد، بررسی تغییرات و کنترل اندازه فایل. ثبت محلی به معنی تأیید مالک نیست."""
from datetime import date, datetime
from pathlib import Path
import hashlib, json, os, re, subprocess

ROOT=Path(__file__).resolve().parents[1]
DOC=ROOT/"docs/development agent's docs"
PREFIX=DOC.relative_to(ROOT).as_posix()+'/'
CLIENT=ROOT/'docs/اسناد کارفرما'
OWNER=ROOT/'docs/اسناد انسانی تولید شده من'
PLATFORM=ROOT/'docs/اسناد شرکت رستانو'
CODE=set('.py .ts .tsx .js .jsx .cjs .mjs .cs .vue .go .sql .html .java .rb .rs .php .sh .ps1'.split())
KINDS={'DEC':'decision','GAP':'issue','BUG':'issue','RUN':'evidence','CHG':'change'}
STATUSES={'DEC':{'proposed','approved-by-owner','rejected','superseded','deprecated'},
          'GAP':{'open','resolved'},'BUG':{'open','fixed-local','verified'},
          'CHG':{'proposed','local','released'},'RUN':{'pass','fail','partial'}}
LEGACY={'DEC-001':'proposed','GAP-001':'open','BUG-001':'fixed-local','CHG-001':'local','RUN-001':'pass'}

def text(p):
    return p.read_text(encoding='utf-8-sig')

def source_id(sources):
    data=json.dumps(sources,sort_keys=True,separators=(',',':')).encode()
    return hashlib.sha256(data).hexdigest()

def validate_review(r,sources):
    if r.get('fingerprint')!=source_id(sources):
        raise ValueError('Review does not match these exact inputs')
    if not re.fullmatch(r'REV-\d{3,}',r.get('id','')) or not re.fullmatch(r'RUN-\d{3,}',r.get('evidence','')):
        raise ValueError('Review ID / evidence missing')
    prefix={'control':'CHG','behavior':'CHG','schema':'CHG','permission':'CHG','contract':'CHG',
            'maintenance':'(?:GAP|BUG|DEC|RUN)'}.get(r.get('scope'))
    if not prefix or not re.fullmatch(prefix+r'-\d{3,}',r.get('record','')):
        raise ValueError('Wrong record for this scope')
    if datetime.fromisoformat(r['at']).tzinfo is None:
        raise ValueError('Timezone missing')
    for key in ('reviewer','reason','findings','risk'):
        v=r.get(key,'').strip()
        if len(v)<(3 if key=='reviewer' else 16) or len(set(v))<4 or re.search(r'\b(todo|tbd)\b',v,re.I):
            raise ValueError('Incomplete review: '+key)

def review_file(code,sources):
    if not re.fullmatch(r'REV-\d{3,}',code):
        raise ValueError('Use a new REV number')
    p=DOC/'reviews'/(code+'.json')
    r=json.loads(text(p))
    validate_review(r,sources)
    if r['id']!=code:
        raise ValueError('Review ID mismatch')
    for k in ('record','evidence'):
        if len(text(DOC/'records'/(r[k]+'.md')).strip())<120:
            raise ValueError('Thin evidence '+r[k])
    record=text(DOC/'records'/(r['record']+'.md'))
    evidence=text(DOC/'records'/(r['evidence']+'.md'))
    lines=evidence.splitlines()
    if not lines[0].startswith('# '+r['evidence']+' · ') or not re.fullmatch(r'evidence \| [^|]+ \| (pass|partial)',lines[2]):
        raise ValueError('Run metadata is missing or failed')
    if re.findall(r'^Fingerprint: (.*)$',evidence,re.M)!=[r['fingerprint']]:
        raise ValueError('Run is not bound to the reviewed inputs')
    return hashlib.sha256((text(p)+'\0'+record+'\0'+evidence).encode()).hexdigest()

def owner_approvals():
    # Bind this approval to the reviewed text, independent of Git line endings.
    proof=text(DOC/'records/DEC/APPROVAL-001.md')
    entries=re.findall(r'^\| \[(DEC-\d+)\]\(\.\./\1\.md\) \| ([a-f0-9]{64}) \|$',proof,re.M)
    if (len(entries)!=3 or set(dict(entries))!={'DEC-001','DEC-002','DEC-003'}
            or 'مرجع تأیید مالک' not in proof or 'approved-by-owner' not in proof):
        raise ValueError('Missing approval evidence')
    for key,expected in entries:
        actual=text(DOC/'records'/(key+'.md'))
        if hashlib.sha256(actual.encode()).hexdigest()!=expected:
            raise ValueError('Decision text changed after approval: '+key)
    return dict(entries)

def indexes():
    approved=owner_approvals()
    items={kind:[] for kind in KINDS}
    for path in sorted((DOC/'records').glob('*.md')):
        key=path.stem
        kind=key.split('-')[0]
        if kind not in KINDS or not re.fullmatch('[A-Z]+-[0-9]{3,}',key):
            raise ValueError('Bad record name '+key)
        content=text(path)
        heading,_,meta=content.splitlines()[:3]
        fields=meta.split(' | ')
        if not heading.startswith('# '+key+' · ') or fields[0]!=KINDS[kind] or len(content.strip())<120:
            raise ValueError('Incomplete record '+key)
        if datetime.fromisoformat(fields[1]).tzinfo is None:
            raise ValueError('Missing timezone '+key)
        state=fields[2] if len(fields)==3 else LEGACY.get(key)
        if state not in STATUSES[kind]:
            raise ValueError('Invalid status '+key)
        if state=='approved-by-owner' and 'مرجع تأیید مالک' not in content:
            raise ValueError('Owner evidence required')
        if key in approved:
            state='approved-by-owner · [مصوبه مالک](APPROVAL-001.md)'
        items[kind].append(f'- [{heading[2:]}](../{path.name}) · {state} · {fields[1][:10]}')
    return {DOC/'records'/k/'INDEX.md':'# '+k+'\n\n'+'\n'.join(reversed(v))+'\n' for k,v in items.items()}

def size_check(sizes,exceptions,today):
    for path,n in sizes.items():
        if n<=400:
            continue
        x=exceptions.get(path)
        if not x or date.fromisoformat(x['until'])<today or n>x['limit'] or len(x['reason'].strip())<16 or not x['owner'].strip():
            raise ValueError('File limit exceeded: '+path)
        if not re.fullmatch('GAP-[0-9]+',x['record']) or not (DOC/'records'/(x['record']+'.md')).exists():
            raise ValueError('Exception needs a GAP')
    if set(exceptions)-{p for p,n in sizes.items() if n>400}:
        raise ValueError('Remove unused size exception')

def is_test(p):
    return ('tests' in Path(p).parts or '__tests__' in Path(p).parts or
            bool(re.search(r'^(?:test[_.]|.+[._](?:spec|test)\.)',Path(p).name)))

def control(p):
    return p.startswith(('.github/','tools/','.agents/')) or p=='AGENTS.md' or is_test(p)

def protect(paths,existing):
    controls=[]
    product=[]
    for p in paths:
        if control(p):
            if p in existing or not is_test(p) or p.startswith(('tools/','.github/')):
                controls.append(p)
        elif p.startswith(('apps/','src/','services/','migrations/','frontends/','databases/','scripts/','packages/')) or Path(p).suffix.lower() in CODE and p!=PREFIX+'index.html':
            product.append(p)
    if controls and product:
        raise ValueError('Separate protected controls from product changes for review: '+str(controls))

def pr_check(paths,existing,trailers,body):
    body=body.replace('\r\n','\n')
    protect(paths,existing)
    for field in ('Scope','Why','Evidence','Docs','Risk'):
        values=re.findall('^'+field+r':([^\n]*)$',body,re.M)
        if len(values)!=1 or len(values[0].strip())<6 or len(set(values[0].strip()))<3:
            raise ValueError('Missing or duplicated PR field: '+field)
    scope=re.search(r'^Scope:[ \t]*(behavior|schema|permission|contract|control|maintenance)[ \t]*$',body,re.M)
    if not scope:
        raise ValueError('Specify scope')
    if any((Path(p).name=='schema.sql' or p.startswith('migrations/')) for p in paths) and scope[1]!='schema':
        raise ValueError('Schema scope required')
    if scope[1]=='maintenance' and any(
            (control(p) and (not is_test(p) or p in existing)) or
            (Path(p).suffix.lower() in CODE and not is_test(p) and p!=PREFIX+'index.html')
            for p in paths):
        raise ValueError('Control changes need a reviewed change')
    if any(p in existing and p.startswith(PREFIX+'records/') and Path(p).name!='INDEX.md' for p in paths):
        raise ValueError('History is append-only. Reference the previous ID in a new record.')
    refs=set(re.findall(r'^Record: ((?:CHG|BUG|GAP|RUN|DEC)-\d{3,})$',trailers,re.M))
    if scope[1]!='maintenance' and not any(k.startswith('CHG-') and PREFIX+'records/'+k+'.md' in paths and PREFIX+'records/'+k+'.md' not in existing for k in refs):
        raise ValueError('New CHG and Record trailer required')
    for key in refs:
        if not (DOC/'records'/(key+'.md')).is_file():
            raise ValueError('Broken trailer '+key)
    if any(p.startswith(PREFIX+'reviews/') and p in existing for p in paths):
        raise ValueError('Reviews are append-only')
    if PREFIX+'baseline.json' in paths:
        current=json.loads(text(DOC/'baseline.json'))['review']
        file=PREFIX+'reviews/'+current+'.json'
        if file in existing or file not in paths:
            raise ValueError('New review required for baseline')
        review=json.loads(text(ROOT/file))
        run=PREFIX+'records/'+review['evidence']+'.md'
        if run not in paths or run in existing:
            raise ValueError('New run required')
        if scope[1]!='maintenance' and (review['record'] not in refs or PREFIX+'records/'+review['record']+'.md' in existing):
            raise ValueError('Review must reference the commit trailer')
        if scope[1]!=review['scope']:
            raise ValueError('Declared PR scope differs from review')

def git(*args):
    return subprocess.check_output(['git',*args],cwd=ROOT).decode('utf8')

if __name__=='__main__':
    base,head=os.environ['BASE_SHA'],os.environ['HEAD_SHA']
    if not all(re.fullmatch('[a-f0-9]{40}',sha) for sha in [base,head]):
        raise ValueError('Missing commit IDs')
    changed=git('diff','--no-renames','--name-only','-z',base+'...'+head).split('\0')
    prior=set(git('ls-tree','-r','--name-only','-z',git('merge-base',base,head).strip()).split('\0'))
    commits=git('log','--format=%H%n%(trailers:key=Record)',base+'..'+head)
    pr_check(changed,prior,commits,os.environ.get('PR_BODY',''))
    print(commits)
