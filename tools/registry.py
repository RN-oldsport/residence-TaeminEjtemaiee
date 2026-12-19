"""مرجع طراحی را از منبع هر رابطه می‌سازد. اتصال مستقیم صفحه به جدول یا مجوز از نقش استنباط نمی‌شود."""
import json
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field

class Strict(BaseModel):
    model_config=ConfigDict(extra='forbid',strict=True)

class Feature(Strict):
    id:str=Field(pattern=r'^RES-[0-9]{2}A?-[0-9]{2,}$')
    process:str
    screen_role:str=Field(min_length=2)
    action:str
    steps:str
    status:Literal['designed']
    module:None
    policy:None
    route:None
    tests:list[str]
    decisions:list[str]

class Process(Strict):
    id:str
    title:str
    tables:list[str]=Field(min_length=1)
    mapping:list[list[str]]
    roles:list[str]
    test_note:str|None

class Catalogue(Strict):
    features:list[Feature]=Field(min_length=1)
    processes:list[Process]=Field(min_length=1)

def encode(data):
    return json.dumps(data,ensure_ascii=False,indent=2,sort_keys=True)+'\n'

def catalogue():
    import care
    ids=json.loads(care.read(care.DOC/'registry/ids.json'))
    forms=care.extract(care.standard.CLIENT/'Accommodation_Technical_Design_FA.docx')
    rows,roles,_=care.data()
    features=[]
    processes=[]
    for k,title in care.NAMES.items():
        tables=sorted({x for _,names,_ in rows[k] for x in names.split()})
        processes.append(dict(id=k,title=title,tables=tables,mapping=[list(r) for r in rows[k]],
                              roles=roles[k],test_note=care.TESTS.get(k)))
        for row in forms[k]:
            if row[-1] not in ids:
                raise ValueError('Unmapped screen '+row[-1])
            fid=ids[row[-1]]
            if not fid.startswith('RES-'+k+'-'):
                raise ValueError('Wrong process '+fid)
            features.append(dict(id=fid,process=k,screen_role=row[0],action=row[2],steps=row[-1],
                status='designed',module=None,policy=None,route=None,tests=[],decisions=[]))
    if len(set(ids.values()))!=len(ids) or set(ids)!={f['steps'] for f in features} or len(ids)!=len(features):
        raise ValueError('Duplicate ID or stale screen mapping')
    return Catalogue(features=features,processes=processes).model_dump()

def compare(saved,expected):
    Catalogue.model_validate(saved)
    for group in ('processes','features'):
        old={r['id']:r for r in saved[group]}
        new={r['id']:r for r in expected[group]}
        problems=[key for key in sorted(old.keys()|new.keys()) if old.get(key)!=new.get(key)]
        if problems or len(old)!=len(saved[group]):
            raise ValueError(f'{group} need review: {problems}')

def files(doc,packet):
    return {doc/'registry/features.json':encode(packet),
            doc/'registry/features.schema.json':encode(Catalogue.model_json_schema())}
