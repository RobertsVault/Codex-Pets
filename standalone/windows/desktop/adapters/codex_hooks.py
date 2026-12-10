from adapters.hook_config import configure as merge,windows_hook_command
from task_hook import STATES
def configure(home,remove=False):return merge(home,'codex',STATES,remove)
