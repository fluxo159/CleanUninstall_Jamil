import tkinter as tk
from tkinter import ttk
import customtkinter as ctk

from core.registry_reader import RegistryReader
from models.installed_app import InstalledApp
from utils.logger import get_logger
from utils.i18n import t


class ProgramListView(ctk.CTkFrame):
    def __init__(self, master, on_select=None):
        super().__init__(master)
        self._logger = get_logger(self.__class__.__name__)
        self._reader = RegistryReader()
        self._apps: list[InstalledApp] = []
        self._item_map: dict[str, InstalledApp] = {}
        self._on_select = on_select

        self._build_ui()
        self.refresh()

    def _build_ui(self) -> None:
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        search_frame = ctk.CTkFrame(self)
        search_frame.grid(row=0, column=0, sticky='ew', padx=12, pady=(12, 6))
        search_frame.grid_columnconfigure(1, weight=1)

        self.search_entry = ctk.CTkEntry(search_frame, placeholder_text=t('search_placeholder'))
        self.search_entry.grid(row=0, column=1, sticky='ew', padx=(8, 8), pady=8)
        self.search_entry.bind('<KeyRelease>', lambda _e: self._apply_filter())

        self.refresh_btn = ctk.CTkButton(search_frame, text=t('refresh'), command=self.refresh)
        self.refresh_btn.grid(row=0, column=2, padx=(0, 8), pady=8)

        columns = ('name', 'publisher', 'install_date', 'size', 'arch')
        self.tree = ttk.Treeview(self, columns=columns, show='headings', selectmode='browse')
        for col, title in [
            ('name', t('col_name')),
            ('publisher', t('col_publisher')),
            ('install_date', t('col_install_date')),
            ('size', t('col_size')),
            ('arch', t('col_arch')),
        ]:
            self.tree.heading(col, text=title, command=lambda c=col: self._sort_by(c))
            self.tree.column(col, width=160, anchor='w')

        self.tree.bind('<<TreeviewSelect>>', self._on_tree_select)

        tree_scroll = ttk.Scrollbar(self, orient='vertical', command=self.tree.yview)
        self.tree.configure(yscrollcommand=tree_scroll.set)

        self.tree.grid(row=1, column=0, sticky='nsew', padx=(12, 0), pady=(0, 12))
        tree_scroll.grid(row=1, column=1, sticky='ns', pady=(0, 12))

        self._menu = tk.Menu(self, tearoff=0)
        self._menu.add_command(label=t('ctx_uninstall'), command=self._menu_uninstall)
        self._menu.add_command(label=t('ctx_scan'), command=self._menu_scan)
        self._menu.add_command(label=t('ctx_details'), command=self._menu_details)

        self.tree.bind('<Button-3>', self._show_context_menu)

    def refresh(self) -> None:
        try:
            self._apps = self._reader.list_installed_apps()
            self._apply_filter()
        except Exception as exc:
            self._logger.error('Failed to refresh apps: %s', exc)

    def set_language(self) -> None:
        self.search_entry.configure(placeholder_text=t('search_placeholder'))
        self.refresh_btn.configure(text=t('refresh'))
        self.tree.heading('name', text=t('col_name'))
        self.tree.heading('publisher', text=t('col_publisher'))
        self.tree.heading('install_date', text=t('col_install_date'))
        self.tree.heading('size', text=t('col_size'))
        self.tree.heading('arch', text=t('col_arch'))
        self._menu.entryconfigure(0, label=t('ctx_uninstall'))
        self._menu.entryconfigure(1, label=t('ctx_scan'))
        self._menu.entryconfigure(2, label=t('ctx_details'))

    def _apply_filter(self) -> None:
        query = self.search_entry.get().strip().lower()
        self._item_map.clear()
        for item in self.tree.get_children():
            self.tree.delete(item)

        for app in self._apps:
            if query and query not in app.name.lower() and query not in app.publisher.lower():
                continue
            item_id = self.tree.insert('', 'end', values=(
                app.name,
                app.publisher,
                app.install_date,
                app.size_text,
                app.architecture,
            ))
            self._item_map[item_id] = app

    def _sort_by(self, column: str) -> None:
        reverse = getattr(self, '_sort_reverse', False)
        key_map = {
            'name': 'name',
            'publisher': 'publisher',
            'install_date': 'install_date',
            'size': 'size_text',
            'arch': 'architecture',
        }
        attr = key_map.get(column, 'name')
        self._apps.sort(key=lambda a: getattr(a, attr).lower(), reverse=reverse)
        self._sort_reverse = not reverse
        self._apply_filter()

    def _on_tree_select(self, _event=None) -> None:
        if not self._on_select:
            return
        selected = self.get_selected_app()
        if selected:
            self._on_select(selected)

    def get_selected_app(self) -> InstalledApp | None:
        selection = self.tree.selection()
        if not selection:
            return None
        return self._item_map.get(selection[0])

    def _show_context_menu(self, event) -> None:
        if self.tree.identify_row(event.y):
            self.tree.selection_set(self.tree.identify_row(event.y))
            self._menu.tk_popup(event.x_root, event.y_root)

    def _menu_uninstall(self) -> None:
        app = self.get_selected_app()
        if app and self._on_select:
            self._on_select(app, action='uninstall')

    def _menu_scan(self) -> None:
        app = self.get_selected_app()
        if app and self._on_select:
            self._on_select(app, action='scan')

    def _menu_details(self) -> None:
        app = self.get_selected_app()
        if app and self._on_select:
            self._on_select(app, action='details')
