"""Build the self-contained Windows application and per-user installer."""
import argparse
import importlib.metadata
import json
from pathlib import Path
import shutil
import subprocess
import sys
import zipfile

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--compiler',required=True)
    parser.add_argument('--work-dir',type=Path,default=Path('build'))
    parser.add_argument('--output-dir',type=Path,default=Path('dist'))
    parser.add_argument('--standalone-only',action='store_true')
    args=parser.parse_args()
    package=Path(__file__).resolve().parent
    windows=package.parent
    root=next(parent for parent in package.parents if (parent/'VERSION').is_file() and (parent/'native/pets').is_dir())
    version=(root/'VERSION').read_text(encoding='utf-8-sig').strip()
    work=args.work_dir.resolve();output=args.output_dir.resolve()
    work.mkdir(parents=True,exist_ok=True);output.mkdir(parents=True,exist_ok=True)
    desktop=windows/'desktop'
    from payload import validate_assets,NATIVE
    validate_assets(desktop/'assets')
    numeric=version.split('+')[0]+'.0'
    resource=work/'version_info.txt'
    template=(package/'version_info.txt').read_text()
    resource.write_text(template.replace('{VERSION}',version).replace('{VERSION_TUPLE}',str(tuple(int(v) for v in numeric.split('.')))),encoding='utf-8')
    icon_file=work/'CodexPets.ico'
    shutil.copyfile(package/'CodexPets.ico',icon_file)
    for name,entry in (('CodexPets','app.py'),('CodexPetsHook','hook_entry.py')):
        command=[sys.executable,'-I','-m','PyInstaller','--noconfirm','--clean','--onedir','--windowed',
            '--name',name,'--specpath',str(work/'specs'),'--distpath',str(work/'frozen'),
            '--workpath',str(work/'analysis'/name),'--version-file',str(resource),
            '--icon',str(icon_file),'--exclude-module','fontTools']
        if name=='CodexPets':command.extend(['--manifest',str(package/'dpi.manifest'),'--add-data',str(desktop/'assets')+':assets'])
        command.append(str(desktop/entry))
        with (work/(name+'-build.log')).open('w',encoding='utf-8') as log:
            subprocess.run(command,check=True,stdout=log,stderr=subprocess.STDOUT)
        print(name+' bundle completed',flush=True)
    bundle=work/'frozen/CodexPets'
    helper=bundle/'helpers/CodexPetsHook';helper.parent.mkdir(exist_ok=True)
    shutil.copytree(work/'frozen/CodexPetsHook',helper,dirs_exist_ok=True)
    shutil.copyfile(icon_file,bundle/'CodexPets.ico')
    shutil.copytree(root/'skills/codex-pets',bundle/'skills/codex-pets',dirs_exist_ok=True)
    for name in ('LICENSE','VERSION'):
        shutil.copyfile(root/name,bundle/name)
    shutil.copyfile(root/'ASSET-NOTICE.md',bundle/'ASSET-NOTICE.md')
    licenses=bundle/'licenses';licenses.mkdir(exist_ok=True)
    python_license=Path(sys.base_prefix)/'LICENSE.txt'
    if not python_license.exists():raise FileNotFoundError('CPython license is required')
    shutil.copyfile(python_license,licenses/'CPython-LICENSE.txt')
    pillow=importlib.metadata.distribution('Pillow')
    for file in pillow.files:
        if 'licenses/' in str(file).replace('\\','/'):
            destination=licenses/'Pillow'/Path(str(file).split('licenses/',1)[1])
            destination.parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(pillow.locate_file(file),destination)
    for dependency in ('defusedxml','PyInstaller'):
        distribution=importlib.metadata.distribution(dependency)
        for file in distribution.files:
            if Path(str(file)).name.lower().startswith(('license','copying')):
                destination=licenses/dependency/Path(str(file)).name
                destination.parent.mkdir(parents=True,exist_ok=True)
                shutil.copyfile(distribution.locate_file(file),destination)
    versions={'CPython':'.'.join(map(str,sys.version_info[:3])),'Pillow':importlib.metadata.version('Pillow'),
        'PyInstaller':importlib.metadata.version('PyInstaller'),'defusedxml':importlib.metadata.version('defusedxml')}
    (bundle/'THIRD-PARTY-NOTICES.txt').write_text('Codex Pets '+version+'\n\nBundled components:\n'+
        ''.join(name+' '+version+'\n' for name,version in versions.items())+
        '\nCPython, Pillow, defusedxml and PyInstaller license notices are included in licenses/. Tcl/Tk license.terms files are retained in the bundled runtime.\nPets CJK is a modified subset of Noto Sans SC. Its SIL Open Font License is included in _internal/assets/fonts/OFL.txt.\n',encoding='utf-8')
    with (work/'installer-build.log').open('w',encoding='utf-8') as log:
        subprocess.run([args.compiler,'/DBuildVersion='+version,'/DNumericVersion='+numeric,'/DBundleDir='+str(bundle),'/DOutputDir='+str(output),str(package/'unified.iss')],check=True,stdout=log,stderr=subprocess.STDOUT)
    native=output/('Codex-Pets-'+version+'-Native.zip')
    if not args.standalone_only:
        with zipfile.ZipFile(native,'w',zipfile.ZIP_DEFLATED) as archive:
            for name in NATIVE:
                file=root/name if name in ('LICENSE','VERSION','ASSET-NOTICE.md') else root/'native'/name
                archive.write(file,name)
    files=sorted(output.glob('*.exe'))+([] if args.standalone_only else [native])
    print(json.dumps({'version':version,'components':versions,'artifacts':[{'name':file.name,'bytes':file.stat().st_size} for file in files]}))

if __name__=='__main__':main()
