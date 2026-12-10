from adapters.hook_config import configure as merge,windows_hook_command
from adapters.workbuddy_task import STATES as ALL_STATES
STATES={k:v for k,v in ALL_STATES.items() if k!='StopFailure'}
def configure(home,remove=False):return merge(home,'workbuddy',STATES,remove)
