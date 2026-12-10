"""Single CLI/bootstrap for source and frozen entry points."""
import argparse,logging,sys
from logging.handlers import RotatingFileHandler
from pathlib import Path
import context

def main(argv=None):
    values=list(sys.argv[1:] if argv is None else argv)
    p=argparse.ArgumentParser(description='Codex Pets')
    p.add_argument('--launcher',action='store_true');p.add_argument('--ready-event',help=argparse.SUPPRESS)
    p.add_argument('--host',choices=('codex','workbuddy'),default='codex')
    p.add_argument('--pet',choices=('doubao','mikan'),default='doubao');p.add_argument('--language',choices=('zh','zh-TW','en'))
    p.add_argument('--set-language',choices=('zh','zh-TW','en'))
    p.add_argument('--configure-skills',choices=('enable','disable'))
    p.add_argument('--configure-hooks',choices=('enable','disable'));p.add_argument('--home',type=Path);p.add_argument('--quiet',action='store_true')
    p.add_argument('--control-request',type=Path,help=argparse.SUPPRESS)
    p.add_argument('--control-result',type=Path,help=argparse.SUPPRESS)
    args=p.parse_args(values);context.configure(args.host)
    if args.control_request:
        if not args.control_result:p.error('Control result path is required')
        from skill_control import run
        return run(args.control_request,args.control_result)
    folder=context.current.data;folder.mkdir(parents=True,exist_ok=True)
    logger=logging.getLogger()
    if not logger.handlers:
        logger.addHandler(RotatingFileHandler(folder/'application.error.log',maxBytes=524288,backupCount=3,encoding='utf-8'));logger.setLevel(logging.ERROR)
    try:
        if args.set_language:
            from launch_state import save_language
            save_language(args.set_language);return 0
        if args.configure_skills:
            from skill_deployment import configure
            configure(args.home or context.current.home,args.configure_skills=='disable');return 0
        from display import enable_dpi
        enable_dpi()
        if args.launcher or (not args.configure_hooks and '--host' not in values and '--pet' not in values):
            from launcher import main as show
            return show(force=args.launcher,language=args.language)
        if not args.configure_hooks and args.host not in context.installed_hosts():raise ValueError('This adapter was not selected during installation')
        if args.configure_hooks:
            from setup_hooks import configure
            configure(args.home or context.current.home,args.configure_hooks=='disable')
            if not args.quiet:
                import tkinter as tk
                from tkinter import messagebox
                root=tk.Tk();root.withdraw()
                from i18n import tr
                from launch_state import language
                messagebox.showinfo('Codex Pets',tr(args.language or language(),'hooks_updated'),parent=root);root.destroy()
            return 0
        from companion import main as run
        return run(args.pet,args.language,args.ready_event)
    except Exception:
        logging.exception('Application operation failed')
        if not args.quiet:
            import ctypes
            from i18n import tr
            from launch_state import language
            ctypes.windll.user32.MessageBoxW(None,tr(args.language or language(),'operation_failed'),'Codex Pets',0x10)
        return 1
if __name__=='__main__':raise SystemExit(main())
