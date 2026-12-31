"""Common focus border for application-owned dialog actions."""
import tkinter as tk
from tkinter import ttk


def dialog_style(parent, source, ink=None, disabled_ink=None):
    styles = ttk.Style(parent)
    if hasattr(parent._root(), '_ui_roles'):
        # Resolve the final layout before a hidden dialog measures its children.
        # Waiting for <Map> can change the requested height of the first dialog.
        from .ui_standard import _button_style
        name = 'DialogAction.TButton'
        # Reconfiguring an unchanged style invalidates all themed windows.
        if not styles.configure(name):
            styles.configure(name, relief='raised', borderwidth=2, font=('Segoe UI', 10),
                             width=-11, anchor='center', padding=(9, 5))
        _button_style(parent._root(), styles, name, menu=False)
        return name
    # Standalone dialogs can also be opened without the main window.
    role = source or 'TButton'
    disabled = disabled_ink or styles.lookup(role, 'foreground', ('disabled',)) or '#727272'
    in_dialog = isinstance(parent.winfo_toplevel(), tk.Toplevel)
    if in_dialog:
        # Match the confirmation dialog, including when a primary action has focus.
        normal = hover = ink or '#f2f2f2'
        hover_bg = '#282828'
    else:
        normal = ink or styles.lookup(role, 'foreground') or '#f2f2f2'
        hover = normal if ink else styles.lookup(role, 'foreground', ('active',)) or normal
        hover_bg = '#282828' if hover == normal else styles.lookup(role, 'background', ('active',)) or '#282828'
    suffix = ''.join(format(c, '04x') for color in (normal, disabled, hover, hover_bg)
                     for c in parent.winfo_rgb(color))
    name = ('DialogHoverAction' if in_dialog else 'DialogAction') + suffix + '.TButton'
    if 'DialogAction.border' not in styles.element_names():
        for part in ('border', 'padding', 'label'):
            styles.element_create('DialogAction.' + part, 'from', 'clam', 'Button.' + part)
    if styles.configure(name):
        return name
    label = ('DialogAction.label', {'sticky': 'nswe'})
    padding = ('DialogAction.padding', {'sticky': 'nswe', 'children': [label]})
    styles.layout(name, [('DialogAction.border', {'sticky': 'nswe', 'children': [padding]})])
    styles.configure(name, background='#181818', foreground=normal, bordercolor='#333333',
                     lightcolor='#181818', darkcolor='#181818', relief='raised', borderwidth=2,
                     font=('Segoe UI', 10), width=-11, anchor='center', padding=(9, 5))
    edges = [('disabled', '#333333'), ('user1', '#333333'), ('focus', '#c6a95e'), ('!focus', '#333333')]
    surfaces = [('disabled', '#181818'), ('active', hover_bg), ('!active', '#181818')]
    bevel = surfaces
    if in_dialog:
        # Keep the existing thin keyboard ring. Use RestoRenate's clam hover edge
        # on all three border elements, including when a pointer click has focus.
        edges = [('disabled', '#333333'), ('focus', '!user1', '#c6a95e'),
                 ('active', '#9c7c38'), ('!active', '#333333')]
        bevel = [('disabled', '#181818'), ('active', '#9c7c38'), ('!active', '#181818')]
    styles.map(name, bordercolor=edges, foreground=[('disabled', disabled), ('active', hover), ('!active', normal)],
               background=surfaces, lightcolor=bevel, darkcolor=bevel)
    return name


class DialogButton(ttk.Button):
    def __init__(self, parent, *, ink=None, disabled_ink=None, **options):
        style = options.pop('style', '')
        super().__init__(parent, style=dialog_style(parent, style, ink, disabled_ink), **options)
        if hasattr(parent._root(), '_ui_roles'):
            return
        self.bind('<ButtonPress-1>', lambda event: self.state(['user1']), add='+')
        self.bind('<FocusOut>', lambda event: self.state(['!user1']), add='+')
        self.bind('<KeyPress>', self._keyboard, add='+')

    def _keyboard(self, event):
        self.state(['!user1'])
        if event.keysym in ('Return', 'KP_Enter', 'space'):
            if not self.instate(['disabled']):
                self.invoke()
            return 'break'

    def configure(self, cnf=None, **options):
        if 'ink' in options or 'style' in options:
            options['style'] = dialog_style(self, options.get('style', ''), options.pop('ink', None))
        return super().configure(cnf, **options)

    config = configure


def window_button(parent, **options):
    if isinstance(parent.winfo_toplevel(), tk.Tk):
        return ttk.Button(parent, **options)
    return DialogButton(parent, **options)
