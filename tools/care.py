"""راهنمای مالک، کنترل اختلاف و آزمایش مجزای مدل را اجرا می‌کند. هیچ تصمیم محصول را تأیید نمی‌کند."""
import standard, registry
from pathlib import Path
from zipfile import ZipFile
from xml.etree import ElementTree as ET
import argparse, datetime, hashlib, json, os, re, secrets, subprocess, sys, tempfile

ROOT=Path(__file__).resolve().parents[1]
MODEL=ROOT/'residence-model-v02'
DOC=standard.DOC
NAMES=dict(zip('01 02 03 04 06 07 08 08A'.split(),[
    'سازمان، دسترسی و سیاست‌ها','آماده‌سازی و عرضه','تحویل، اقامت، خروج و نظافت',
    'جست‌وجو، رزرو و تغییر درخواست','پشتیبانی و رسیدگی','پرداخت و تطبیق مالی',
    'اختلال و توقف فروش','رسیدگی به هر رزرو متأثر']))
TESTS={'02':'نرخ و ظرفیت فقط در سناریوی رزرو','04':'درخواست تکراری، تخصیص شب، سقف مهمان، ریزقیمت و سهم سازمان','06':'پرونده باز تکراری'}
NS='{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'

def read(f):
    return f.read_text(encoding='utf-8-sig')

def digest(data):
    return hashlib.sha256(data.replace(b'\r\n',b'\n')).hexdigest()

def diff(old,new):
    return sorted(k for k in old.keys()|new.keys() if old.get(k)!=new.get(k))

def clean(s):
    return re.sub('[\u200e\u200f\u2060]', '',s).strip()

def extract(path):
    """خواندن جدول صفحه و نقش از فایل ورد بدون اجرای ماکرو."""
    with ZipFile(path) as z:
        doc=ET.fromstring(z.read('word/document.xml'))
    result={k:[] for k in NAMES}
    for t in doc.iter(NS+'tbl'):
        rows=[[clean(' / '.join(''.join(' / ' if n.tag==NS+'br' else (n.text or '') for n in p.iter() if n.tag in (NS+'t',NS+'br')) for p in c.iter(NS+'p')))
               for c in r.findall(NS+'tc')] for r in t.findall(NS+'tr')]
        if rows and rows[0][0].startswith('صفحه یا فرم'):
            for r in rows[1:]:
                result[r[-1].split('-')[0]].append(r)
    if not all(result.values()):
        raise ValueError('Missing process in screen tables')
    return result

def graph(sql):
    """فقط ساختار فعلی DDL با نام ساده و کلید خارجی صریح."""
    tables=set()
    edges=set()
    for stmt in re.sub(r'--[^\n]*','',sql).split(';'):
        m=re.match(r'\s*(create|alter)\s+table\s+(\w+)',stmt,re.I)
        if not m:
            continue
        name=m[2].lower()
        if m[1].lower()=='create':
            tables.add(name)
        for ref in re.findall(r'\breferences\s+(\w+)',stmt,re.I):
            edges.add((name,ref.lower()))
    missing={x for e in edges for x in e}-tables
    if missing:
        raise ValueError(f'Unknown FK {missing}')
    return tables,edges

def data():
    tables,edges=graph(read(MODEL/'schema.sql'))
    rows={k:[] for k in NAMES}
    roles={k:[] for k in NAMES}
    for line in read(MODEL/'trace.md').splitlines():
        if not line.startswith('|'):
            continue
        cells=list(map(clean,line.strip().strip('|').split('|')))
        if len(cells) not in (3,6):
            continue
        code=cells[4 if len(cells)==6 else 2].split('-')[0]
        if code not in NAMES:
            continue
        if len(cells)==6:
            rows[code].append((cells[0],cells[5],cells[4]))
        else:
            roles[code].append(cells[0])
    rows['01'].append(('شرایط مزایا','benefit_rule quota','مصوبه ۰۱'))
    rows['04'].append(('تفکیک مبلغ مهمان و سازمان','benefit_split quote quota_use','مصوبه ۰۱'))
    used={t for items in rows.values() for _,names,_ in items for t in names.split()}
    if used!=tables or not all(roles.values()) or not all(rows.values()):
        raise ValueError(f'Check trace / schema: {used^tables}')
    return rows,roles,edges

def build(packet=None):
    packet=packet or registry.catalogue()
    forms={k:[] for k in NAMES}
    for feature in packet['features']:
        forms[feature['process']].append(feature)
    rows={r['id']:r['mapping'] for r in packet['processes']}
    roles={r['id']:r['roles'] for r in packet['processes']}
    edges=data()[2]
    out={}
    for k,name in NAMES.items():
        tables={x for _,names,_ in rows[k] for x in names.split()}
        incoming=sorted({a for a,b in edges if b in tables}-tables)
        outgoing=sorted({b for a,b in edges if a in tables}-tables)
        lines=[f'# {k} · {name}', '', 'نقش‌های سند فرایندها شامل '+ '، '.join(roles[k])+' است. مجوزهای اجرایی هنوز تأیید نشده‌اند.',
               '', '## صفحه و نقش پیشنهادی در سند فنی','','| صفحه و نقش | اقدام | گام |','|---|---|---|']
        lines.extend(f"| {r['id']} · {r['screen_role']} | {r['action']} | {r['steps']} |" for r in forms[k])
        lines+=['','## اطلاعات و دلیل ارتباط','','| کار | جدول | منبع |','|---|---|---|']
        lines.extend(f'| {a} | {b} | {c} |' for a,b,c in rows[k])
        lines+=['','## اثر تغییر خارج از این فهرست','',
                'این جدول‌ها به داده‌های این بخش ارجاع دارند‌ '+(', '.join(incoming) or '—'),
                '', 'این بخش به جدول‌های زیر ارجاع دارد '+(', '.join(outgoing) or '—'),
                '', 'فقط کلید خارجی مستقیم بررسی شده است. اثر تغییر در منطق برنامه نیاز به بازبینی دارد.',
                '', '[کد مدل](../../residence-model-v02/schema.sql) · [تصمیم‌ها و گزینه‌ها](../../residence-model-v02/questions.md) · [راهنما](../../README.md)',
                '', 'کد صفحه و سرویس در این مخزن شناسایی نشده است. طراحی فرم به معنی پیاده‌سازی نیست.',
                '', 'پوشش در [آزمون SQL](../../residence-model-v02/test.sql) — '+TESTS.get(k,'آزمون اختصاصی در فهرست ثبت نشده است.')]
        out[k]='\n'.join(lines)+'\n'
    return out

def db_result(code,output):
    return (code==0 and not re.search(r'(ERROR|FATAL|PANIC)\s*:',output) and
            re.findall(r'test_result\s*=\s*"([^"]*)"',output)==['PASS'])

def db(mutate=False):
    """فقط روی کلاستر موقت با اجرای تک‌کاربره، بدون اتصال شبکه."""
    sql=read(MODEL/'schema.sql')
    if mutate:
        sql,n=re.subn(r'CREATE UNIQUE INDEX one_night [^;]+;', '',sql)
        if n!=1:
            raise ValueError('Expected exactly one index one_night')
    with tempfile.TemporaryDirectory() as tmp:
        password=Path(tmp)/'pw'
        password.write_text(secrets.token_hex(24))
        env=dict(os.environ, LC_ALL='C', LC_MESSAGES='C')
        subprocess.run(['initdb','-D','db','-A','scram-sha-256','--pwfile=pw','--locale=C','-E','UTF8','--no-sync'],
                       cwd=tmp,env=env,check=True,stdout=subprocess.DEVNULL,timeout=90)
        source=sql+'\n'+read(MODEL/'test.sql')
        p=subprocess.run(['postgres','--single','-D','db','postgres'],cwd=tmp,env=env,
                         input=source.encode(),stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=90)
        output=p.stdout.decode(errors='replace')
        errors=[l for l in output.splitlines() if re.search(r'(?:ERROR|FATAL|PANIC):',l)]
        if mutate:
            if p.returncode!=0 or 'test_result =' in output or not errors or not re.search(r'ERROR:\s+double booking\s*$',errors[0]) or any('current transaction is aborted' not in e for e in errors[1:]):
                raise ValueError('Mutation was not detected correctly: '+str(errors[:2]))
            print('PASS: test detected double booking without one_night')
        elif not db_result(p.returncode,output):
            raise ValueError('No verified SQL pass: '+str(errors[:2] or output[-500:]))
        else:
            print('PASS: isolated SQL fixtures')



def dashboard(pages,source):
    edges=data()[2]
    tables={r['id']:r['tables'] for r in source['processes']}
    packet=dict(pages=pages,tables=tables,edges=sorted(edges),tests=TESTS)
    payload=json.dumps(packet,ensure_ascii=False).replace('<',r'\u003c')
    return read(ROOT/'tools/index.html').replace('__PAYLOAD__',payload).replace('۵۲ جدول',str(len(set().union(*tables.values())))+' جدول')

def platform_delta(paths,base,root):
    """فایل پایه فقط در صورت تغییر وارد گراف می‌شود. حذف نیز در اثر انگشت می‌آید."""
    seen=set()
    changed=[]
    for p in paths:
        name=p.relative_to(root).as_posix()
        seen.add(name)
        if name not in base or digest(p.read_bytes())!=base[name]:
            changed.append(p)
    missing=sorted(k for k in base.keys()-seen if not (root/k).is_file())
    return changed,missing

def fingerprint():
    """اثر انگشت منابع ثبت‌شده. خروجی‌های تولیدی جداگانه با محتوای تازه مقایسه می‌شوند."""
    paths=[ROOT/'README.md',ROOT/'AGENTS.md',standard.PLATFORM/'INTEGRATED-SYSTEMS-BASELINE.md',
           standard.OWNER/'دفتر تصمیم‌های سامانه اقامتگاه.docx',
           standard.CLIENT/'Accommodation_Business_Processes_FA.docx', standard.CLIENT/'Accommodation_Technical_Design_FA.docx',
           *standard.CLIENT.glob('*.bpmn'),*MODEL.glob('*.md'),*MODEL.glob('*.sql')]
    for sub in ('tools','.agents/skills','.github/workflows','src','apps','tests','migrations','services','packages','lib','frontends','databases','scripts'):
        paths.extend(p for p in (ROOT/sub).rglob('*') if p.is_file() and
                     not set(p.parts)&{'node_modules','__pycache__','.venv','dist','build'} and
                     p.suffix.lower() in standard.CODE|{'.md','.yml','.yaml','.json','.css','.scss','.mts','.cts','.tsx','.bpmn'})
    paths.extend(p for p in ROOT.iterdir() if p.is_file() and p.suffix.lower() in standard.CODE)
    paths.extend([DOC/'records/DEC/APPROVAL-001.md',DOC/'registry/ids.json',DOC/'standard.md',DOC/'nfr.md',ROOT/'.github/pull_request_template.md',
                  ROOT/'tools/limits.json',ROOT/'tools/requirements.txt'])
    manifest=ROOT/'tools/is-base.json'
    paths.extend(ROOT/k for k in ('docs/residence-is.md','RULE.md','package.json','docker-compose.sandbox.yml'))
    paths,missing=platform_delta(paths,json.loads(read(manifest)),ROOT)
    sizes={p.relative_to(ROOT).as_posix():len(read(p).splitlines()) for p in paths
           if p.suffix.lower() in standard.CODE}
    standard.size_check(sizes,json.loads(read(ROOT/'tools/limits.json')),datetime.date.today())
    result={p.relative_to(ROOT).as_posix():digest(p.read_bytes()) for p in sorted(paths)}
    if missing:
        result['platform-deletions']=standard.source_id(missing)
    return result

def now():
    return datetime.datetime.now().astimezone().isoformat(timespec='seconds')

def record(kind,code,status,title,body):
    prefix=code.split('-')[0]
    if standard.KINDS.get(prefix)!=kind or status not in standard.STATUSES[prefix] or len(body.strip())<120:
        raise ValueError('Check ID, status and record detail')
    if not re.fullmatch('[A-Z]+-[0-9]{3,}',code) or len(body.strip())<30:
        raise ValueError('Use CODE-001 and a descriptive body')
    folder=DOC/'records'
    folder.mkdir(exist_ok=True)
    with (folder/(code+'.md')).open('x',encoding='utf8') as f:
        f.write(f'# {code} · {title}\n\n{kind} | {now()} | {status}\n\n{body.strip()}\n')

def code_sources(sources):
    return {k:v for k,v in sources.items() if Path(k).suffix.lower() in standard.CODE-{'.html'}}

def refresh(verify=False):
    """گراف مکمل فقط از فایل‌های کد ثبت‌شده ساخته می‌شود. هیچ سندی به مدل زبانی ارسال نمی‌شود."""
    sources=fingerprint()
    chosen=code_sources(sources)
    with tempfile.TemporaryDirectory() as tmp:
        for name in chosen:
            f=Path(tmp)/name
            f.parent.mkdir(parents=True,exist_ok=True)
            f.write_bytes((ROOT/name).read_bytes())
        subprocess.run(['graphify','update','.','--no-cluster'],cwd=tmp,check=True,
                       env=dict(os.environ,PYTHONUTF8='1'),timeout=180)
        graph_data=json.loads(read(Path(tmp)/'graphify-out/graph.json'))
        labels={n['label'] for n in graph_data['nodes'] if n.get('source_file','').endswith('schema.sql')}
        absent=graph(read(MODEL/'schema.sql'))[0]-labels
        if absent:
            raise ValueError('Graphify SQL coverage missing: '+str(absent))
        graph_data['residence_inputs']=chosen
        if verify:
            def topology(g):
                return ({n['id'] for n in g['nodes']},
                        {(e['source'],e['target'],e['relation']) for e in g['links']})
            if topology(graph_data)!=topology(json.loads(read(DOC/'graph.json'))):
                raise ValueError('Graph topology differs')
            print('Graph verified')
            return
        (DOC/'graph.json').write_text(json.dumps(graph_data,ensure_ascii=False),encoding='utf8')
        print(len(graph_data['nodes']),'nodes,',len(graph_data['links']),'links')

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('action',choices=['audit','graph-check','refresh','check','generate','show','impact','db','mutation','record'])
    parser.add_argument('args',nargs='*')
    a=parser.parse_args()
    if a.action in ('refresh','graph-check'):
        refresh(a.action=='graph-check')
        return
    if a.action=='record':
        record(*a.args)
        return
    if a.action in ['db','mutation']:
        db(a.action=='mutation')
        return
    if a.action=='impact':
        name,=a.args
        rows,_,edges=data()
        areas=[k for k,items in rows.items() if any(name in n.split() for _,n,_ in items)]
        if not areas:
            raise ValueError('Use a mapped table name')
        print('processes:',*areas)
        print('references:',*sorted(b for x,b in edges if x==name))
        print('referenced by:',*sorted(x for x,b in edges if b==name))
        return
    packet=registry.catalogue()
    pages=build(packet)
    if a.action=='show':
        print(pages[a.args[0]],end='')
        return
    path=DOC/'baseline.json'
    old=json.loads(read(path)) if path.exists() else {}
    new=fingerprint()
    recorded=json.loads(read(DOC/'graph.json'))['residence_inputs']
    if code_sources(new)!=recorded:
        raise SystemExit('Graph is stale. Review code and refresh')
    changes=diff(old.get('sources',{}),new)
    if a.action=='audit':
        print('Changed inputs:',*changes,sep='\n')
        print('fingerprint:',standard.source_id(new),'at:',now())
        return
    files={DOC/(k+'.md'):v for k,v in pages.items()}
    files[DOC/'index.html']=dashboard(pages,packet)
    files.update(registry.files(DOC,packet))
    files.update(standard.indexes())
    stale=[str(p.relative_to(ROOT)) for p,v in files.items() if not p.exists() or read(p)!=v]
    if a.action=='generate':
        code,=a.args
        checksum=standard.review_file(code,new)
        if changes and code==old.get('review'):
            raise ValueError('New review required')
        if not changes and (code!=old.get('review') or checksum!=old.get('review_digest')):
            raise ValueError('Existing review must be preserved')
        for p,v in files.items():
            p.parent.mkdir(parents=True,exist_ok=True)
            p.write_text(v,encoding='utf8')
        if changes:
            path.write_text(registry.encode(dict(review=code,review_digest=checksum,at=now(),sources=new)),encoding='utf8')
        print('Reviewed inputs:',len(changes))
        return
    if changes or stale:
        raise SystemExit('REVIEW REQUIRED: '+', '.join(changes+stale))
    registry.compare(json.loads(read(DOC/'registry/features.json')),packet)
    if standard.review_file(old['review'],new)!=old['review_digest']:
        raise SystemExit('Review changed')
    print('OK:',len(new),'inputs,',len(pages),'cards,',len(packet['features']),'features,',len(data()[2]),'table pairs')

if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf8')
    main()
