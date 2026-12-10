"""Headless skill entry: validate verbatim user text before any launch/effect."""
import json,subprocess,sys,time,uuid
from pathlib import Path
from skill_gate import parse_utterance

def resolve_intent(intent):
    from skill_intent import validate
    from skill_context import ConversationContext
    command=validate(intent,require_pet=False)
    if command.get('continue'):
        target=ConversationContext().resolve(command['conversation'])
        if command.get('pet') and command['pet']!=target:raise ValueError('Continuation target changed; name the pet explicitly')
        command['pet']=target
    return validate(command)

def record_result(command,answer):
    from skill_context import ConversationContext
    token=command.get('conversation')
    if answer.get('ok') and token:
        if command['command']=='exit':ConversationContext().forget(token)
        else:ConversationContext().remember(token,command['pet'])

def execute(utterance=None,intent=None,batch=None):
    if batch is not None:
        from skill_intent import validate
        from concurrent.futures import ThreadPoolExecutor
        if utterance is not None or intent is not None or not isinstance(batch,list) or not 1<=len(batch)<=2:raise ValueError('Invalid batch')
        commands=[validate(item) for item in batch]
        if any(set(c)!={'pet','command'} or c['command'] in ('chat','forget') for c in commands):raise ValueError('Batch requires explicit desktop targets')
        if len({c['pet'] for c in commands})!=len(commands):raise ValueError('Duplicate batch target')
        def perform(command):
            try:return {**execute(intent=command),'pet':command['pet']}
            except Exception as error:return {'ok':False,'pet':command['pet'],'error':str(error)}
        with ThreadPoolExecutor(max_workers=2) as pool:results=list(pool.map(perform,commands))
        return {'ok':all(r.get('ok') for r in results),'partial':any(r.get('ok') for r in results) and not all(r.get('ok') for r in results),'results':results}
    import context
    from control_channel import send
    from skill_intent import validate
    from skill_context import ConversationContext
    conversation=ConversationContext()
    token=None
    if intent is None:
        command=parse_utterance(utterance)
        payload={'utterance':utterance,'id':uuid.uuid4().hex}
    else:
        command=validate(intent,require_pet=False)
        token=command.get('conversation')
        if command['command']=='forget':
            conversation.forget(token)
            return {'ok':True,'command':'forget'}
        command=resolve_intent(command)
        payload={'intent':command,'id':uuid.uuid4().hex}
    if context.current.host not in context.installed_hosts():raise ValueError('Adapter is not installed')
    if command['command']=='chat':
        conversation.remember(token,command['pet'])
        return {'ok':True,'command':'chat','pet':command['pet'],'host':context.current.host,'desktopChanged':False}
    def deliver():
        answer=send(command['pet'],payload)
        try:record_result(command,answer)
        except OSError:
            __import__('logging').exception('Command accepted but chat context save failed')
            answer['contextSaved']=False
        return answer
    try:return deliver()
    except (FileNotFoundError,ConnectionRefusedError):
        if command['command'] in ('status','hide','exit','cancel','sound_on','sound_off'):
            if command['command'] in ('sound_on','sound_off'):return {'ok':False,'running':False,'error':'Show this pet before changing its sound setting'}
            if command['command']=='exit' and token:conversation.forget(token)
            return {'ok':True,'running':False,'pet':command['pet']}
    import launch_state
    signal,handle=launch_state.request()
    args=([sys.executable] if getattr(sys,'frozen',False) else [sys.executable,str(Path(__file__).with_name('app.py'))])
    try:
        process=subprocess.Popen(args+['--host',context.current.host,'--pet',command['pet'],'--ready-event',signal,'--quiet'],
            creationflags=subprocess.CREATE_NO_WINDOW)
        end=time.monotonic()+20
        while not launch_state.ready(handle) and time.monotonic()<end:
            if process.poll() is not None:raise RuntimeError('Pet exited before becoming ready')
            time.sleep(.05)
        if not launch_state.ready(handle):raise TimeoutError('Pet startup timed out')
        return deliver()
    finally:launch_state.close(handle)

def run(request,result):
    try:
        if request.stat().st_size>4096:raise ValueError('Request too large')
        payload=json.loads(request.read_text(encoding='utf-8-sig'))
        if not isinstance(payload,dict) or set(payload) not in ({'utterance'},{'intent'},{'batch'}):raise ValueError('Invalid request fields')
        answer=execute(**payload)
    except Exception as error:
        answer={'ok':False,'error':str(error)}
    result.write_text(json.dumps(answer,ensure_ascii=False),encoding='utf-8')
    return 0 if answer.get('ok') else 1
