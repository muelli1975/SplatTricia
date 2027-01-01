"""Small application dialogs with explicit actions and native modal keyboard handling."""
from . import ui_standard as ui
from .dialog_buttons import DialogButton
import sys
import tkinter as tk
from tkinter import font, simpledialog, ttk
from .titlebar import restyle_tk_titlebar

PANEL = '#202020'
SURFACE = '#181818'
TEXT = '#f2f2f2'
GOLD = '#c6a95e'


def cancel_dialog_timers(dialog):
    # Tk removes the Python commands on destruction but leaves their Tcl timers
    # queued. A newly opened dialog can reuse a command name before it fires.
    stack = [dialog]
    commands = set()
    while stack:
        widget = stack.pop()
        commands.update(widget._tclCommands or ())
        stack.extend(widget.children.values())
    for timer in dialog.tk.splitlist(dialog.tk.call('after', 'info')):
        script, _ = dialog.tk.call('after', 'info', timer)
        if script in commands:
            # Keep command deletion with the owning widget's destroy().
            dialog.tk.call('after', 'cancel', timer)


def configure_dialog_styles(window):
    style = ttk.Style(window)
    # Native themes can ignore widget colors. Use clam elements only for
    # these dialog controls, preserving the theme of the owner window.
    for element, source in [('Dialog.trough', 'Vertical.Scrollbar.trough'),
                            ('Dialog.thumb', 'Vertical.Scrollbar.thumb')]:
        if element not in style.element_names():
            style.element_create(element, 'from', 'clam', source)
    style.layout('Dialog.Vertical.TScrollbar', [('Dialog.trough', {'sticky': 'ns', 'children': [
        ('Dialog.thumb', {'expand': True, 'sticky': 'nswe'})]})])
    style.configure('Dialog.Vertical.TScrollbar', troughcolor=SURFACE, background='#555555',
                    bordercolor=PANEL, lightcolor='#555555', darkcolor='#555555',
                    arrowcolor=TEXT, gripcount=0)
    return style


class ActionDialog(ui.DialogPlacement, simpledialog.Dialog):
    action_button = staticmethod(DialogButton)

    def __init__(self, parent, title, message, action, cancel=None, *, entry=False, symbol=''):
        self.message = message
        self.action_text = action
        self.cancel_text = cancel
        self.has_entry = entry
        self.symbol = symbol
        self.entry = None
        origin = parent.focus_get() if parent is not None else None
        previous = parent.grab_current() if parent is not None else None
        try:
            super().__init__(parent, title)
        finally:
            if previous is not None and previous.winfo_exists() and not previous.grab_current():
                previous.grab_set()
        # simpledialog returns focus to the owner. Restore a live keyboard
        # target only if the dialog did not transfer focus somewhere else.
        if (origin is not None and origin is not parent and origin.winfo_exists()
                and origin.winfo_viewable() and origin.winfo_toplevel() is parent
                and parent.focus_lastfor() is parent):
            if isinstance(origin, ttk.Widget):
                disabled = origin.instate(['disabled'])
            elif hasattr(origin, '_state'):
                disabled = origin._state == 'disabled'
            else:
                disabled = 'state' in origin.keys() and str(origin.cget('state')) == 'disabled'
            if not disabled:
                # CTkButton.focus_set delegates to a label without the key bindings.
                tk.Misc.focus_set(origin)

    def body(self, master):
        from .titlebar import set_program_icon
        set_program_icon(self)
        self.configure(background=PANEL)
        self.bind('<Map>', lambda event: restyle_tk_titlebar(self) if event.widget is self else None)
        master.configure(background=PANEL)
        self.resizable(False, False)
        width = min(self.winfo_pixels('300p'), self.winfo_screenwidth() - 70)
        configure_dialog_styles(self)
        if self.symbol:
            tk.Label(master, text=self.symbol, background=PANEL, foreground=GOLD).pack(anchor='w', padx=ui.INSET, pady=(ui.GAP_CONTROL, 0))
        label = tk.Label(master, text=self.message, justify='left', anchor='w', wraplength=width,
                         background=PANEL, foreground=TEXT)
        label.pack(fill='x', padx=ui.INSET, pady=(ui.INSET, ui.GAP_LABEL))
        if label.winfo_reqheight() > self.winfo_screenheight() // 2:
            label.destroy()
            area = tk.Frame(master, background=PANEL)
            area.pack(fill='both', padx=ui.INSET, pady=(ui.INSET, ui.GAP_LABEL))
            line = font.nametofont('TkDefaultFont', root=self).metrics('linespace')
            view = tk.Text(area, wrap='word', width=max(25, width // font.nametofont('TkDefaultFont', root=self).measure('0')),
                           height=max(4, self.winfo_screenheight() // (2 * line)), font='TkDefaultFont',
                           background=PANEL, foreground=TEXT, relief='flat')
            bar = ttk.Scrollbar(area, command=view.yview, style='Dialog.Vertical.TScrollbar')
            view.configure(yscrollcommand=bar.set)
            bar.pack(side='right', fill='y')
            view.pack(side='left', fill='both', expand=True)
            view.insert('1.0', self.message)
            view.configure(state='disabled')
        if self.has_entry:
            self.entry = tk.Entry(master, background=SURFACE, foreground=TEXT, insertbackground=TEXT,
                                  highlightbackground='#333333', highlightcolor=GOLD, highlightthickness=1,
                                  relief='flat', font='TkDefaultFont')
            self.entry.pack(fill='x', padx=ui.INSET, pady=(0, ui.HALF_CONTROL), ipady=3)
            return self.entry

    def buttonbox(self):
        actions = tk.Frame(self, background=PANEL)
        actions.pack(anchor='e', padx=ui.INSET, pady=(ui.HALF_CONTROL, ui.INSET))
        if self.cancel_text:
            cancel = self.action_button(actions, name='cancel', text=self.cancel_text, command=self.cancel)
            cancel.pack(side='left', padx=(0, ui.GAP_CONTROL))
        accept = self.action_button(actions, name='accept', text=self.action_text, command=self.ok)
        accept.pack(side='left')
        if not self.has_entry:
            self.initial_focus = cancel if self.cancel_text else accept
        self.bind('<Escape>', self.cancel)
        for key in ('<Return>', '<KP_Enter>'):
            self.bind(key, self.activate)

    def activate(self, event):
        if isinstance(event.widget, (tk.Button, ttk.Button)):
            event.widget.invoke()
        elif self.has_entry or not self.cancel_text:
            self.ok()
        else:
            self.cancel()
        return 'break'

    def apply(self):
        self.result = self.entry.get() if self.has_entry else True


def refresh_download_caption(window):
    """Refresh this dialog's native frame on older Windows compositors."""
    if sys.platform != 'win32' or sys.getwindowsversion().build >= 22000:
        return
    import ctypes
    from ctypes import wintypes
    from .titlebar import restyle_tk_titlebar

    def refresh():
        if not window.winfo_ismapped() or not restyle_tk_titlebar(window):
            return
        hwnd = int(window.tk.call('wm', 'frame', window._w), 0)
        user = ctypes.WinDLL('user32', winmode=0x00000800)
        user.GetActiveWindow.restype = wintypes.HWND
        message = user.SendMessageW
        message.argtypes = (wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM)
        message.restype = wintypes.LPARAM
        # WM_NCACTIVATE redraws the non-client area without moving keyboard focus.
        active = user.GetActiveWindow() == hwnd
        if active:
            message(hwnd, 0x0086, 0, 0)
        message(hwnd, 0x0086, int(active), 0)

    pending = None

    def schedule(event):
        nonlocal pending
        if event.widget is window:
            if pending is not None:
                window.after_cancel(pending)
            # The shared titlebar handler repeats its repaint after 100 ms.
            pending = window.after(125, refresh)

    def cancel(event):
        if event.widget is window and pending is not None:
            window.after_cancel(pending)

    window.bind('<Map>', schedule, add='+')
    window.bind('<FocusIn>', schedule, add='+')
    window.bind('<Destroy>', cancel, add='+')


class ManualDownloadNotice(ActionDialog):
    @staticmethod
    def action_button(parent, **options):
        return DialogButton(parent, **options)

    def body(self, master):
        widget = super().body(master)
        refresh_download_caption(self)
        return widget


def ask_model_download(title, message, *, parent, language, action):
    english = language == 'en'
    return bool(ManualDownloadNotice(parent, title, message, action[english],
                                     'Cancel' if english else 'Abbrechen').result)


def askyesno(title, message, *, parent, language, action):
    english = language == 'en'
    return bool(ActionDialog(parent, title, message, action[english], 'Cancel' if english else 'Abbrechen').result)


def askstring(title, message, *, parent, language):
    english = language == 'en'
    return ActionDialog(parent, title, message, 'Save' if english else 'Speichern',
                        'Cancel' if english else 'Abbrechen', entry=True).result


def showinfo(title, message, *, parent=None):
    ActionDialog(parent or tk._default_root, title, message, 'OK')
    return 'ok'


def showwarning(title, message, *, parent=None):
    ActionDialog(parent or tk._default_root, title, message, 'OK', symbol='⚠')
    return 'ok'


def showerror(title, message, *, parent=None):
    ActionDialog(parent or tk._default_root, title, message, 'OK', symbol='✕')
    return 'ok'
