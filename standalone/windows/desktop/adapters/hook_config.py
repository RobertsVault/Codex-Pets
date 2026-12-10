"""Shared hook merge/removal; host event semantics stay in adapters."""
import base64,json,os,shlex,shutil,subprocess,sys,time,uuid
from pathlib import Path
def windows_hook_command(arguments):
    if any(any(c in str(v) for c in ('\0','\r','\n')) for v in arguments):raise ValueError('Invalid command path')
    quoted=["'"+str(v).replace("'","''")+"'" for v in arguments]
    script=("$ErrorActionPreference='Stop';$ProgressPreference='SilentlyContinue';try{"
        "$OutputEncoding=[Text.UTF8Encoding]::new($false);[Console]::InputEncoding=$OutputEncoding;"
        "$b=[char[]]::new(1048577);$n=[Console]::In.ReadBlock($b,0,$b.Length);"
        "if($n -le 1048576){$s=[string]::new($b,0,$n);$s | & "+' '.join(quoted)+
        " 2>$null | Out-Null}}catch{};exit 0")
    return 'powershell.exe -NoProfile -NonInteractive -WindowStyle Hidden -EncodedCommand '+base64.b64encode(script.encode('utf-16le')).decode('ascii')
def configure(home,host,states,remove=False):
    path=Path(home)/('settings.json' if host=='workbuddy' else 'hooks.json')
    original=path.read_bytes() if path.exists() else None
    if remove and original is None:return path
    config=json.loads(original.decode('utf-8-sig')) if original else {'hooks':{}}
    before=json.loads(json.dumps(config))
    hooks=config.setdefault('hooks',{})
    if not isinstance(hooks,dict):raise ValueError('Existing hooks must be an object')
    if getattr(sys,'frozen',False):
        executable=Path(sys.executable).parent/'helpers/CodexPetsHook/CodexPetsHook.exe'
        if not executable.is_file():raise FileNotFoundError('Task integration helper is missing')
        base=[executable.as_posix()] if host=='workbuddy' else [str(executable)]
    else:
        script=Path(__file__).resolve().parent.parent/'task_hook.py'
        base=[Path(sys.executable).as_posix(),script.as_posix()] if host=='workbuddy' else [sys.executable,str(script)]
    args=base+['--host',host]
    commands={e:windows_hook_command(args+(['--event',e] if host=='workbuddy' else [])) for e in states}
    legacy={subprocess.list2cmdline(args),windows_hook_command(base),subprocess.list2cmdline(base)}
    if host=='workbuddy':
        legacy|={shlex.join(base),shlex.join(args)}
        if len(base)==1:legacy.add('"'+base[0]+'"')
        legacy|={v+' --event '+e for v in tuple(legacy) for e in states}
        legacy|={windows_hook_command(base+['--event',e]) for e in states}
    owned=legacy|set(commands.values())
    removed=False
    for event in states:
        groups=hooks.get(event,[])
        if not isinstance(groups,list):raise ValueError('Invalid hook groups')
        cleaned=[]
        for group in groups:
            if not isinstance(group,dict) or not isinstance(group.get('hooks',[]),list):raise ValueError('Invalid hook group')
            handlers=group.get('hooks',[])
            kept=[h for h in handlers if h.get('command') not in owned]
            removed=removed or len(kept)!=len(handlers)
            if kept:cleaned.append({**group,'hooks':kept})
            elif not handlers:cleaned.append(group)
        if not remove:
            item={'hooks':[{'type':'command','command':commands[event],'timeout':3 if host=='workbuddy' else 10}]}
            if event in ('PreToolUse','PostToolUse','PermissionRequest'):item['matcher']='.*'
            cleaned.append(item)
        if cleaned or not remove:hooks[event]=cleaned
        elif event in hooks and groups:hooks.pop(event)
    if remove and not removed:return path
    if config==before:return path
    path.parent.mkdir(parents=True,exist_ok=True)
    if original is not None:shutil.copyfile(path,path.with_name(path.name+'.backup-'+time.strftime('%Y%m%d-%H%M%S')+'-'+uuid.uuid4().hex[:8]))
    temp=path.with_name(path.name+'.'+uuid.uuid4().hex+'.tmp')
    temp.write_text(json.dumps(config,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    if (path.read_bytes() if path.exists() else None)!=original:
        temp.unlink();raise RuntimeError('Hooks changed during configuration')
    os.replace(temp,path);return path
