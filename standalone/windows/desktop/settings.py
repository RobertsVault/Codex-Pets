"""Validated local preferences and atomic writes."""
import json,os,uuid
from pathlib import Path
def read(path,defaults):
    result=dict(defaults)
    try:data=json.loads(Path(path).read_text('utf-8-sig'))
    except (OSError,ValueError):return result
    if not isinstance(data,dict):return result
    for key,default in defaults.items():
        value=data.get(key,default)
        if type(value) is type(default):result[key]=value
        elif type(default) is float and type(value) in (int,float):result[key]=float(value)
    if 'scale' in result and result['scale'] not in (1,1.5,2):result['scale']=1.0
    for key,allowed in {'host':('codex','workbuddy'),'pet':('mikan','doubao'),'language':('','zh','zh-TW','en')}.items():
        if key in result and result[key] not in allowed:result[key]=defaults[key]
    return result
def write(path,data):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    temp=path.with_suffix('.'+uuid.uuid4().hex+'.tmp')
    temp.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    os.replace(temp,path)
