"""Build completeness checks; privacy/publication review is separate."""
import json
NATIVE=('ASSET-NOTICE.md','install.cmd','install.ps1','install.sh','LICENSE','VERSION',
        'pets/doubao/pet.json','pets/doubao/spritesheet.png','pets/mikan/pet.json','pets/mikan/spritesheet.png')
def validate_assets(root):
    data=json.loads((root/'animations/expanded.json').read_text('utf-8'))
    allowed={'animations/expanded.json','fonts/PetsCJK-Regular.ttf','fonts/PetsCJK-Bold.ttf','fonts/OFL.txt','ui/github-preview.png'}
    for pet,clips in data['pets'].items():
        for clip in clips.values():allowed.add('animations/'+clip['file'])
        for name in ('run','run-left','look'):allowed.add(f'animations/{pet}/{name}.png')
    for name in ('doubao-summon','doubao-ball','mikan-summon','mikan-ball','doubao-petting','mikan-petting'):allowed.add('audio/'+name+'.wav')
    actual={p.relative_to(root).as_posix() for p in root.rglob('*') if p.is_file()}
    if actual!=allowed:raise ValueError(f'Resource mismatch: missing={allowed-actual}, extra={actual-allowed}')
