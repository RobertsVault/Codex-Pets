"""Explicit process context, configured once by the application entry."""
from dataclasses import dataclass
from pathlib import Path
import os,sys,json
@dataclass(frozen=True)
class AppContext:
    host:str='codex'
    @property
    def name(self):return 'WorkBuddy' if self.host=='workbuddy' else 'Codex'
    @property
    def home(self):return Path(os.environ.get('WORKBUDDY_HOME' if self.host=='workbuddy' else 'CODEX_HOME',str(Path.home()/('.workbuddy' if self.host=='workbuddy' else '.codex'))))
    @property
    def data(self):return Path(os.environ.get('CODEX_PETS_DATA',str(Path(os.environ.get('LOCALAPPDATA',str(Path.home()/'.local/share')))/('CodexPetsWorkBuddy' if self.host=='workbuddy' else 'CodexPets'))))
current=AppContext()
def configure(value):
    global current
    if value not in ('codex','workbuddy'):raise ValueError('Unsupported host')
    current=AppContext(value)
def installed_hosts():
    if not getattr(sys,'frozen',False):return ('codex','workbuddy')
    path=Path(sys.executable).parent/'installation.json'
    if not path.exists():return ('codex','workbuddy')
    data=json.loads(path.read_text('utf-8-sig'))
    return tuple(h for h in data.get('adapters',[]) if h in ('codex','workbuddy'))

def instance_namespace():
    value=os.environ.get('CODEX_PETS_TEST_NAMESPACE','')
    if value:
        import re
        if not re.fullmatch('[0-9a-f]{32}',value):raise ValueError('Invalid test namespace')
        return 'test_'+value+'_'
    return ''
