import context
from adapters import codex_hooks,workbuddy_hooks
def configure(home,remove=False):
    return (workbuddy_hooks if context.current.host=='workbuddy' else codex_hooks).configure(home,remove)
if __name__=='__main__':
    import argparse
    from pathlib import Path
    p=argparse.ArgumentParser();p.add_argument('--host',choices=('codex','workbuddy'),default='codex');p.add_argument('--home',type=Path);p.add_argument('--remove',action='store_true')
    args=p.parse_args();context.configure(args.host)
    print(configure(args.home or context.current.home,args.remove))
