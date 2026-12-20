"""Small application dialogs with explicit actions and native modal keyboard handling."""
import sys
import tkinter as tk
from tkinter import font, simpledialog, ttk

PANEL = '#202020'
SURFACE = '#181818'
TEXT = '#f2f2f2'
GOLD = '#c6a95e'


class ActionDialog(simpledialog.Dialog):
    button_style = 'Dialog.TButton'

    def __init__(self, parent, title, message, action, cancel=None, *, entry=False, symbol=''):
        self.message = message
        self.action_text = action
        self.cancel_text = cancel
        self.has_entry = entry
        self.symbol = symbol
        self.entry = None
        previous = parent.grab_current() if parent is not None else None
        try:
            super().__init__(parent, title)
        finally:
            if previous is not None and previous.winfo_exists() and not previous.grab_current():
                previous.grab_set()

    def body(self, master):
        if self.tk.call("tk", "windowingsystem") == "win32":
            root = self._root()
            app_dir = getattr(root, "app_dir", None)
            if app_dir is not None:
                self.iconbitmap(str(app_dir / "assets/splattricia.ico"))
        refresh_download_caption(self)
        self.configure(background=PANEL)
        master.configure(background=PANEL)
        self.resizable(False, False)
        width = min(self.winfo_pixels('300p'), self.winfo_screenwidth() - 70)
        style = ttk.Style(self)
        # Native themes can ignore widget colors. Use clam elements only for
        # these dialog controls, preserving the theme of the owner window.
        for element, source in [('Dialog.border', 'Button.border'),
                                ('Dialog.trough', 'Vertical.Scrollbar.trough'),
                                ('Dialog.thumb', 'Vertical.Scrollbar.thumb')]:
            if element not in style.element_names():
                style.element_create(element, 'from', 'clam', source)
        style.layout('Dialog.TButton', [('Dialog.border', {'sticky': 'nswe', 'children': [
            ('Button.padding', {'sticky': 'nswe', 'children': [('Button.label', {'sticky': 'nswe'})]})]})])
        style.configure('Dialog.TButton', background=SURFACE, foreground=TEXT, padding=(9, 5),
                        bordercolor='#333333', lightcolor=SURFACE, darkcolor=SURFACE)
        style.map('Dialog.TButton', background=[('active', '#282828')],
                  bordercolor=[('focus', GOLD), ('active', GOLD)])
        style.layout('Dialog.Vertical.TScrollbar', [('Dialog.trough', {'sticky': 'ns', 'children': [
            ('Dialog.thumb', {'expand': True, 'sticky': 'nswe'})]})])
        style.configure('Dialog.Vertical.TScrollbar', troughcolor=SURFACE, background='#555555',
                        bordercolor=PANEL, lightcolor='#555555', darkcolor='#555555',
                        arrowcolor=TEXT, gripcount=0)
        if self.symbol:
            tk.Label(master, text=self.symbol, background=PANEL, foreground=GOLD).pack(anchor='w', padx=12, pady=(8, 0))
        label = tk.Label(master, text=self.message, justify='left', anchor='w', wraplength=width,
                         background=PANEL, foreground=TEXT)
        label.pack(fill='x', padx=12, pady=(12, 4))
        if label.winfo_reqheight() > self.winfo_screenheight() // 2:
            label.destroy()
            area = tk.Frame(master, background=PANEL)
            area.pack(fill='both', padx=12, pady=(12, 4))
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
            self.entry.pack(fill='x', padx=12, pady=(6, 4), ipady=3)
            return self.entry

    def buttonbox(self):
        actions = tk.Frame(self, background=PANEL)
        actions.pack(anchor='e', padx=17, pady=(4, 14))
        if self.cancel_text:
            cancel = ttk.Button(actions, name='cancel', text=self.cancel_text, command=self.cancel, style=self.button_style)
            cancel.pack(side='left', padx=(0, 8))
        accept = ttk.Button(actions, name='accept', text=self.action_text, command=self.ok, style=self.button_style)
        accept.pack(side='left')
        for button in actions.winfo_children():
            for key in ('<Return>', '<KP_Enter>'):
                button.bind(key, self.activate)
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
    if sys.platform != 'win32':
        return
    import ctypes
    from ctypes import wintypes

    def refresh():
        if not window.winfo_ismapped():
            return
        hwnd = int(window.tk.call('wm', 'frame', window._w), 0)
        dwm = ctypes.WinDLL('dwmapi', winmode=0x00000800)
        set_attr = dwm.DwmSetWindowAttribute
        set_attr.argtypes = (wintypes.HWND, wintypes.DWORD, ctypes.c_void_p, wintypes.DWORD)
        def apply(attribute, value):
            data = wintypes.DWORD(value)
            return set_attr(hwnd, attribute, ctypes.byref(data), ctypes.sizeof(data))
        if apply(20, 1):
            apply(19, 1)
        apply(35, 0x202020)
        apply(36, 0xf2f2f2)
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
    button_style = 'ManualDownload.TButton'

    def body(self, master):
        widget = super().body(master)
        style = ttk.Style(self)
        # Match RestoRenate's clam TButton without switching the owner's native theme.
        for part in ('focus', 'padding', 'label'):
            element = 'DownloadButton.' + part
            if element not in style.element_names():
                style.element_create(element, 'from', 'clam', 'Button.' + part)
        label = ('DownloadButton.label', {'sticky': 'nswe'})
        padding = ('DownloadButton.padding', {'sticky': 'nswe', 'children': [label]})
        focus = ('DownloadButton.focus', {'sticky': 'nswe', 'children': [padding]})
        name = self.button_style
        style.layout(name, [('Dialog.border', {'border': '1', 'sticky': 'nswe', 'children': [focus]})])
        style.configure(name, background=SURFACE, foreground=TEXT, padding=(9, 5),
                        font=('Segoe UI', 10), width=-11, anchor='center', relief='raised',
                        borderwidth=2, bordercolor='#333333', darkcolor='#333333', lightcolor='#333333',
                        focusthickness=1, focuscolor=GOLD)
        edge = [('disabled', '#333333'), ('active', '#9c7c38')]
        style.map(name, background=[('disabled', SURFACE), ('active', '#282828')],
                  foreground=[('disabled', '#727272')], bordercolor=edge, darkcolor=edge, lightcolor=edge)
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
