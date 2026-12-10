"""Owner-thread Tk teardown and independent, best-effort resource cleanup."""
import logging,threading,tkinter as tk

class Window(tk.Tk):
    def deletecommand(self,name):
        # Tk's after wrapper deletes its command after the callback returns.
        # A close callback may already have disposed the interpreter references.
        if self.tk is not None:super().deletecommand(name)

def widget_tree(widget):
    result=[widget]
    for child in list(widget.children.values()):result.extend(widget_tree(child))
    return result

def detach_widgets(widgets):
    for widget in reversed(widgets):
        widget.children.clear();widget.master=None;widget.tk=None

def destroy_tree(widget):
    widgets=widget_tree(widget)
    try:widget.destroy()
    finally:detach_widgets(widgets)

def cleanup(steps):
    errors=[]
    for name,operation in steps:
        try:operation()
        except Exception as error:
            errors.append((name,type(error).__name__))
            logging.exception('Cleanup failed: %s',name)
    return errors

def dispose_tk(owner):
    if threading.current_thread() is not threading.main_thread():raise RuntimeError('Tk disposal requires owner thread')
    root=owner.root;widgets=widget_tree(root)
    # Tcl commands hold Python callbacks; menu records also retain variables and
    # bound app methods after the native windows have been destroyed.
    variables={id(v):v for v in vars(owner).values() if isinstance(v,tk.Variable)}
    errors=[]
    for variable in variables.values():
        try:variable.__del__()
        except Exception as error:errors.append(error)
        finally:
            # CPython Tk Variable has no public dispose. Clearing its interpreter
            # references after explicit deletion makes its later __del__ a no-op.
            variable._tk=None;variable._root=None
    if hasattr(owner,'preview'):owner.preview=None
    try:root.destroy()
    finally:
        # Release all widget interpreter references on the Tk owner thread. A
        # subsequent worker GC must never be the last owner of this interpreter.
        detach_widgets(widgets)
    if errors:raise RuntimeError('Tk variable disposal failed') from errors[0]
