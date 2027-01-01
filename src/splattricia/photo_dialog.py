"""Edit exports as a single transaction. Only Apply changes the caller."""
from pathlib import Path
import tkinter as tk
import customtkinter as ctk

from . import ui_standard as ui, ui_ctk as widgets
from .dialog_buttons import DialogButton
from .photo_profiles import Photos, PROFILES, ANA
from .theme import BG_MAIN, PANEL, PANEL_HOVER, TEXT, INPUT_BG, BORDER, TEXT_DISABLED


def _dialog_origin(area_at, center, size, saved):
    """Reuse a fitting position, otherwise center on the owner's work area."""
    w, h = size
    if saved is not None:
        x, y = saved
        left, top, right, bottom = area_at(x + w // 2, y + h // 2)
        if left <= x <= right - w - 12 and top <= y <= bottom - h - 40:
            return saved
    cx, cy = center
    left, top, right, bottom = area_at(cx, cy)
    return (max(left, min(cx - w // 2, right - w - 12)),
            max(top, min(cy - h // 2, bottom - h - 40)))


class PhotoDialog(ctk.CTkToplevel):
    _deactivate_windows_window_header_manipulation = True

    def iconbitmap(self, bitmap=None, default=None):
        if bitmap and Path(bitmap).name == 'CustomTkinter_icon_Windows.ico':
            return
        return super().iconbitmap(bitmap, default)

    def __init__(self, owner, language, photos, flags, accept, *, wiggle=None, editor=None):
        super().__init__(owner)
        self.attributes('-alpha', 0)
        self.transient(owner)
        self.configure(fg_color=BG_MAIN)
        self.app_dir = getattr(owner, 'app_dir', Path(__file__).parent.parent)
        self.tr = getattr(owner, 'tr', None)
        if self.tk.call('tk', 'windowingsystem') == 'win32':
            icon = self.app_dir / 'assets' / (__package__.split('.')[-1] + '.ico')
            if icon.is_file():
                self.iconbitmap(str(icon))
        self.wiggle = wiggle
        self.accept = accept
        self.en = language == 'en'
        def tr(de, en):
            return en if self.en else de
        self.title(tr('Ausgabeoptionen', 'Output options'))
        self.protocol('WM_DELETE_WINDOW', self.cancel)
        self.bind('<Escape>', lambda e: self.cancel())
        self.resizable(False, False)
        self.flags = {k: tk.BooleanVar(self, v) for k, v in flags.items()}
        self.enabled = tk.BooleanVar(self, photos.enabled)
        self.labels = {k: v[0].replace('verlustfrei', tr('verlustfrei', 'lossless')) for k, v in PROFILES.items()}
        self.suffixes = {'_sbs': '_sbs', '_s': '_s (m.objects)', '_cs': '_cs (COSIMA)',
                         '-lr': '-lr (Bino)', '': tr('Ohne Zusatz', 'No suffix')}
        self.modes = [tr('Farbe', 'Color'), tr('Graustufen', 'Grayscale')]
        self.style = dict(fg_color=PANEL, button_color=PANEL_HOVER, button_hover_color=BORDER,
                          dropdown_fg_color=INPUT_BG, dropdown_hover_color=PANEL_HOVER,
                          text_color=TEXT, dropdown_text_color=TEXT, text_color_disabled=TEXT_DISABLED)
        def put(widget, row, column=0, span=1):
            widget.grid(row=row, column=column, columnspan=span, sticky='ew',
                        padx=(ui.INSET if not column else ui.GAP_CONTROL, ui.INSET if column + span == 3 else 0),
                        pady=(ui.INSET if not row else ui.GAP_CONTROL, 0))
            return widget
        def label(text, row, span=1):
            return put(ctk.CTkLabel(self, text=text, anchor='w', text_color=TEXT), row, 0, span)
        def check(text, variable, row, span=1):
            return put(widgets.CTkCheckBox(self, text=text, text_color=TEXT, text_color_disabled=TEXT_DISABLED,
                                           variable=variable, command=self.refresh), row, 0, span)
        def menu(values, row, column, width):
            return put(widgets.CTkOptionMenu(self, values=list(values), width=width, **self.style), row, column)
        label('SBS', 0)
        self.sbs = menu(self.labels.values(), 0, 2, 185)
        self.ana_box = check('Anaglyph', self.enabled, 1)
        self.mode = menu(self.modes, 1, 1, 132)
        self.ana = menu([self.labels[k] for k in ANA], 1, 2, 185)
        self.cross_box = check(tr('Kreuzblick', 'Cross-eye'), self.flags['cross'], 2)
        self.cross = menu(self.labels.values(), 2, 2, 185)
        row = 3
        if 'depth' in flags:
            check(tr('Tiefenkarte', 'Depth map'), self.flags['depth'], row)
            put(ctk.CTkLabel(self, text='PNG · 16 Bit', anchor='w', text_color=TEXT), row, 2)
            row += 1
        if editor:
            self.wiggle_box = check('Wiggle', self.flags['wiggle'], row)
            def edit():
                child = editor(self, self.wiggle, lambda value: setattr(self, 'wiggle', value))
                def restore(event):
                    if event.widget is child and self.winfo_exists():
                        self.after_idle(self.grab_set)
                child.bind('<Destroy>', restore, add='+')
            self.wiggle_button = put(widgets.CTkButton(self, text=tr('Einstellungen …', 'Settings …'),
                                                       command=edit), row, 2)
            row += 1
        label(tr('Dateinamen', 'File names'), row, 3)
        self.entries = {}
        for key, title in [('sbs_suffix', 'SBS'), ('ana_suffix', 'Anaglyph'),
                           ('cross_suffix', tr('Kreuzblick', 'Cross-eye'))]:
            row += 1
            label(title, row)
            if key == 'sbs_suffix':
                entry = ctk.CTkComboBox(self, values=list(self.suffixes.values()), corner_radius=0,
                                        border_width=1, border_color=BORDER, **self.style)
            else:
                entry = ctk.CTkEntry(self, fg_color=INPUT_BG, border_color=BORDER,
                                     border_width=1, corner_radius=0, text_color=TEXT)
            self.entries[key] = put(entry, row, 1, 2)
        check(tr('Dateiname um Einstellungen ergänzen', 'Append settings to file name')
              if 'depth' in flags else tr('Deviation im Dateinamen', 'Deviation in file name'),
              self.flags['append'], row + 1, 3)
        self.error = put(ctk.CTkLabel(self, text='', height=16, anchor='w', text_color=TEXT), row + 2, 0, 3)
        buttons = ctk.CTkFrame(self, fg_color='transparent')
        buttons.grid(row=row + 3, column=0, columnspan=3, sticky='ew', padx=ui.INSET, pady=(0, ui.INSET))
        buttons.grid_columnconfigure(1, weight=1)
        self.reset_button = DialogButton(buttons, text=tr('Standardeinstellungen', 'Defaults'), command=self.reset)
        self.cancel_button = DialogButton(buttons, text=tr('Abbrechen', 'Cancel'), command=self.cancel)
        self.apply_button = DialogButton(buttons, text=tr('Übernehmen', 'Apply'), command=self.apply)
        for col, button in ((0, self.reset_button), (2, self.cancel_button), (3, self.apply_button)):
            button.grid(row=0, column=col, padx=(ui.GAP_CONTROL if col else 0, 0))
        self.fill(photos, flags['gray'])
        self.update_idletasks()
        w, h = self.winfo_reqwidth(), self.winfo_reqheight()
        cx = owner.winfo_rootx() + owner.winfo_width() // 2
        cy = owner.winfo_rooty() + owner.winfo_height() // 2
        x, y = _dialog_origin(lambda x, y: ui.hint_area(self, x, y), (cx, cy), (w, h),
                              getattr(owner, '_photo_position', None))
        tk.Wm.geometry(self, f'{w}x{h}+{x}+{y}')
        self.update_idletasks()
        self.attributes('-alpha', 1)
        self.grab_set()
        # Focus the interactive menu, not its internal text label.
        tk.Misc.focus_set(self.sbs)

    def refresh(self):
        for active, fields in [(self.enabled.get(), (self.ana, self.mode, self.entries['ana_suffix'])),
                               (self.flags['cross'].get(), (self.cross, self.entries['cross_suffix']))]:
            for field in fields:
                field.configure(state='normal' if active else 'disabled')
        if self.wiggle is not None:
            self.wiggle_button.configure(state='normal' if self.flags['wiggle'].get() else 'disabled')

    def fill(self, photos, gray):
        self.enabled.set(photos.enabled)
        self.sbs.set(self.labels[photos.sbs])
        self.ana.set(self.labels[photos.anaglyph])
        self.mode.set(self.modes[int(gray)])
        self.cross.set(self.labels[photos.cross])
        for key, field in self.entries.items():
            value = getattr(photos, key)
            if key == 'sbs_suffix':
                field.set(self.suffixes.get(value, value))
            else:
                field.configure(state='normal')
                field.delete(0, 'end')
                field.insert(0, value)
        self.error.configure(text='')
        self.refresh()

    def reset(self):
        for flag in self.flags.values():
            flag.set(False)
        if self.wiggle is not None:
            self.wiggle = type(self.wiggle)()
        self.fill(Photos(), False)

    def apply(self):
        suffix = {key: entry.get() for key, entry in self.entries.items()}
        names = {v: k for k, v in self.suffixes.items()}
        suffix['sbs_suffix'] = names.get(suffix['sbs_suffix'], suffix['sbs_suffix'])
        formats = {v: k for k, v in self.labels.items()}
        try:
            values = Photos(sbs=formats[self.sbs.get()], anaglyph=formats[self.ana.get()],
                            cross=formats[self.cross.get()], enabled=self.enabled.get(), **suffix)
        except (ValueError, KeyError):
            self.error.configure(text='Invalid suffix.' if self.en else 'Ungültiger Dateinamenzusatz.')
            return
        flags = {k: v.get() for k, v in self.flags.items()}
        flags['gray'] = self.mode.get() == self.modes[1]
        self.accept(values, flags, self.wiggle)
        self.cancel()

    def destroy(self):
        # Tk removes the Python commands on destruction but leaves their Tcl timers
        # queued. A newly opened dialog can reuse a command name before it fires.
        stack = [self]
        commands = set()
        while stack:
            widget = stack.pop()
            commands.update(widget._tclCommands or ())
            stack.extend(widget.children.values())
        for timer in self.tk.splitlist(self.tk.call('after', 'info')):
            script, _ = self.tk.call('after', 'info', timer)
            if script in commands:
                # Keep command deletion with the owning widget's destroy().
                self.tk.call('after', 'cancel', timer)
        super().destroy()

    def cancel(self):
        self.master._photo_position = (self.winfo_x(), self.winfo_y())
        self.destroy()
