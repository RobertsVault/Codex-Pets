"""Deploy only this installation's skill; retain foreign and edited files."""
import hashlib,json,os,shutil,sys,uuid
from datetime import datetime
from pathlib import Path

MARKER='.codex-pets-install.json'

def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()

def executable():return Path(sys.executable).resolve()

def source_path():
    if getattr(sys,'frozen',False):return executable().parent/'skills/codex-pets'
    return next(p/'skills/codex-pets' for p in Path(__file__).resolve().parents if (p/'skills/codex-pets/SKILL.md').is_file())

def read_json(path):
    try:
        value=json.loads(path.read_text('utf-8-sig'))
        return value if isinstance(value,dict) else {}
    except (ValueError,OSError):return {}

def linked(path):return path.is_symlink() or (path.exists() and path.is_junction())

def safe_file(target,name):
    relative=Path(name)
    if relative.is_absolute() or '..' in relative.parts:raise ValueError('Invalid skill manifest')
    path=target/relative
    if any(linked(p) for p in (path,*path.parents) if p==target or target in p.parents):
        raise ValueError('Linked skill file cannot be changed')
    return path

def configure(home,disable=False,*,source=None,exe=None):
    home=Path(home);target=home/'skills/codex-pets'
    exe=Path(exe or executable()).resolve();owner=os.path.normcase(str(exe))
    if linked(home/'skills') or linked(target):raise ValueError('Skill directory is a link')
    if target.exists():
        for folder,dirs,files in os.walk(target):
            if any(linked(Path(folder)/name) for name in dirs+files):raise ValueError('Linked skill content cannot be changed')
    marker=read_json(target/MARKER)
    owned=marker.get('project')=='Codex-Pets' and marker.get('owner')==owner
    if disable:
        if not owned:return
        for name,expected in marker.get('files',{}).items():
            path=safe_file(target,name)
            if path.is_file() and not path.is_symlink() and digest(path)==expected:path.unlink()
        (target/MARKER).unlink(missing_ok=True)
        for path in sorted(target.rglob('*'),key=lambda p:len(p.parts),reverse=True):
            if path.is_dir() and not path.is_symlink():
                try:path.rmdir()
                except OSError:pass
        try:target.rmdir()
        except OSError:pass
        return
    source=Path(source or source_path())
    if not (source/'SKILL.md').is_file():raise FileNotFoundError('Packaged skill is missing')
    source_files=[p for p in source.rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.suffix!='.pyc' and p.name not in (MARKER,'runtime.local.json')]
    if owned and marker.get('files'):
        expected={p.relative_to(source).as_posix():digest(p) for p in source_files}
        binding=target/'runtime.local.json'
        expected['runtime.local.json']=digest(binding) if read_json(binding)=={'executable':str(exe)} else ''
        if expected==marker['files'] and all(safe_file(target,n).is_file() and digest(safe_file(target,n))==h for n,h in expected.items()):return
    if target.exists():
        binding=read_json(target/'runtime.local.json').get('executable','')
        adopt=binding and os.path.normcase(str(Path(binding).resolve()))==owner and (target/'SKILL.md').is_file()
        if not (owned or marker.get('project')=='Codex-Pets' or adopt):
            raise FileExistsError('An unowned codex-pets skill already exists; it was left unchanged')
        backup=home/'skill-backups'/('codex-pets-'+datetime.now().strftime('%Y%m%d-%H%M%S')+'-'+uuid.uuid4().hex[:8])
        shutil.copytree(target,backup)
    # Stage the complete update first. Unknown extra files remain at the destination.
    stage=home/'skills'/('.codex-pets-'+uuid.uuid4().hex)
    try:
        shutil.copytree(source,stage,ignore=shutil.ignore_patterns('__pycache__','*.pyc',MARKER,'runtime.local.json'))
        from settings import write
        write(stage/'runtime.local.json',{'executable':str(exe)})
        files={p.relative_to(stage).as_posix():digest(p) for p in stage.rglob('*') if p.is_file()}
        write(stage/MARKER,{'project':'Codex-Pets','owner':owner,'files':files})
        target.mkdir(parents=True,exist_ok=True)
        staged=[p for p in stage.rglob('*') if p.is_file() and p.name!=MARKER]+[stage/MARKER]
        for path in staged:
            if path.is_file():
                dest=safe_file(target,path.relative_to(stage));dest.parent.mkdir(parents=True,exist_ok=True)
                os.replace(path,dest)
        # Remove retired owned files only when unchanged; keep local edits.
        for name,expected in marker.get('files',{}).items():
            if name in files or Path(name).is_absolute() or '..' in Path(name).parts:continue
            path=safe_file(target,name)
            if path.is_file() and not path.is_symlink() and digest(path)==expected:path.unlink()
    finally:
        if stage.exists():shutil.rmtree(stage)
