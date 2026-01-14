import customtkinter as ctk

from ui.program_list_view import ProgramListView
from ui.uninstall_wizard import UninstallWizard
from utils.i18n import get_language, set_language, t
from utils.logger import get_logger


class MainWindow(ctk.CTk):
    def __init__(self) -> None:
        super().__init__()
        self._logger = get_logger(self.__class__.__name__)
        set_language('en')
        self.title(t('app_title'))
        self.geometry('1100x720')

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self._build_sidebar()
        self._build_content()
        self._build_status_bar()

        self._show_view('installed')

    def _build_sidebar(self) -> None:
        sidebar = ctk.CTkFrame(self, width=220)
        sidebar.grid(row=0, column=0, sticky='ns')
        sidebar.grid_rowconfigure(5, weight=1)

        self.sidebar_title = ctk.CTkLabel(sidebar, text=t('app_title'), font=ctk.CTkFont(size=18, weight='bold'))
        self.sidebar_title.grid(row=0, column=0, padx=16, pady=(16, 8))

        self.nav_buttons = {}
        self.view_keys = ['installed', 'forced', 'logs', 'settings']
        view_labels = [
            t('nav_installed'),
            t('nav_forced'),
            t('nav_logs'),
            t('nav_settings'),
        ]
        for idx, (key, label) in enumerate(zip(self.view_keys, view_labels)):
            btn = ctk.CTkButton(sidebar, text=label, width=200, command=lambda k=key: self._show_view(k))
            btn.grid(row=idx + 1, column=0, padx=12, pady=6)
            self.nav_buttons[key] = btn

    def _build_content(self) -> None:
        self.content = ctk.CTkFrame(self)
        self.content.grid(row=0, column=1, sticky='nsew')
        self.content.grid_rowconfigure(0, weight=1)
        self.content.grid_columnconfigure(0, weight=1)

        self.installed_programs_view = ctk.CTkFrame(self.content)
        self.installed_programs_view.grid_columnconfigure(0, weight=3)
        self.installed_programs_view.grid_columnconfigure(1, weight=2)
        self.installed_programs_view.grid_rowconfigure(0, weight=1)

        self.program_list_view = ProgramListView(self.installed_programs_view, on_select=self._handle_program_action)
        self.program_list_view.grid(row=0, column=0, sticky='nsew')

        self.uninstall_wizard = UninstallWizard(self.installed_programs_view)
        self.uninstall_wizard.grid(row=0, column=1, sticky='nsew')
        self.forced_uninstall_view = self._build_forced_uninstall()
        self.scan_logs_view = self._build_placeholder('logs_title')
        self.settings_view = self._build_settings()

        self.views = {
            'installed': self.installed_programs_view,
            'forced': self.forced_uninstall_view,
            'logs': self.scan_logs_view,
            'settings': self.settings_view,
        }

    def _build_status_bar(self) -> None:
        self.status_bar = ctk.CTkLabel(self, text=t('status_ready'), anchor='w')
        self.status_bar.grid(row=1, column=0, columnspan=2, sticky='ew', padx=12, pady=(0, 8))

    def _build_placeholder(self, title_key: str) -> ctk.CTkFrame:
        frame = ctk.CTkFrame(self.content)
        frame.grid_columnconfigure(0, weight=1)
        frame.grid_rowconfigure(0, weight=1)
        title_label = ctk.CTkLabel(frame, text=t(title_key), font=ctk.CTkFont(size=18, weight='bold'))
        title_label.grid(
            row=0, column=0, padx=12, pady=12, sticky='nw'
        )
        if title_key == 'logs_title':
            self.logs_title_label = title_label
        return frame

    def _build_forced_uninstall(self) -> ctk.CTkFrame:
        frame = ctk.CTkFrame(self.content)
        frame.grid_columnconfigure(0, weight=1)

        self.forced_title = ctk.CTkLabel(frame, text=t('forced_title'), font=ctk.CTkFont(size=18, weight='bold'))
        self.forced_title.grid(row=0, column=0, padx=12, pady=(12, 6), sticky='w')
        self.forced_desc = ctk.CTkLabel(frame, text=t('forced_desc'))
        self.forced_desc.grid(row=1, column=0, padx=12, sticky='w')

        self.forced_target_entry = ctk.CTkEntry(frame, placeholder_text=t('forced_placeholder'))
        self.forced_target_entry.grid(row=2, column=0, padx=12, pady=8, sticky='ew')

        self.forced_warning = ctk.CTkLabel(frame, text=t('forced_warning'), text_color='#C62828')
        self.forced_warning.grid(row=3, column=0, padx=12, sticky='w')

        return frame

    def _build_settings(self) -> ctk.CTkFrame:
        frame = ctk.CTkFrame(self.content)
        frame.grid_columnconfigure(0, weight=1)

        self.settings_title = ctk.CTkLabel(frame, text=t('settings_title'), font=ctk.CTkFont(size=18, weight='bold'))
        self.settings_title.grid(row=0, column=0, padx=12, pady=(12, 6), sticky='w')

        self.language_label = ctk.CTkLabel(frame, text=t('settings_language'))
        self.language_label.grid(row=1, column=0, padx=12, pady=(8, 4), sticky='w')

        self.language_selector = ctk.CTkOptionMenu(
            frame,
            values=['English', 'Русский'],
            command=self._on_language_change,
        )
        self.language_selector.grid(row=2, column=0, padx=12, pady=(0, 12), sticky='w')
        self.language_selector.set('English')

        return frame

    def _show_view(self, name: str) -> None:
        for view in self.views.values():
            view.grid_forget()
        self.views[name].grid(row=0, column=0, sticky='nsew')
        view_label = {
            'installed': t('nav_installed'),
            'forced': t('nav_forced'),
            'logs': t('nav_logs'),
            'settings': t('nav_settings'),
        }.get(name, name)
        self.status_bar.configure(text=t('status_viewing').format(view=view_label))

    def _handle_program_action(self, app, action='select') -> None:
        self.uninstall_wizard.set_app(app)
        if action in ['uninstall', 'scan', 'details', 'select']:
            self._show_view('installed')
            self.status_bar.configure(text=t('status_selected').format(name=app.name))

    def _on_language_change(self, selection: str) -> None:
        lang = 'ru' if selection.strip().lower().startswith('рус') else 'en'
        set_language(lang)
        self._apply_language()

    def _apply_language(self) -> None:
        self.title(t('app_title'))
        self.sidebar_title.configure(text=t('app_title'))
        self.nav_buttons['installed'].configure(text=t('nav_installed'))
        self.nav_buttons['forced'].configure(text=t('nav_forced'))
        self.nav_buttons['logs'].configure(text=t('nav_logs'))
        self.nav_buttons['settings'].configure(text=t('nav_settings'))
        self.status_bar.configure(text=t('status_ready'))
        self.program_list_view.set_language()
        self.uninstall_wizard.set_language()
        self.forced_title.configure(text=t('forced_title'))
        self.forced_desc.configure(text=t('forced_desc'))
        self.forced_target_entry.configure(placeholder_text=t('forced_placeholder'))
        self.forced_warning.configure(text=t('forced_warning'))
        self.settings_title.configure(text=t('settings_title'))
        self.language_label.configure(text=t('settings_language'))
        current_lang = get_language()
        self.language_selector.set('Русский' if current_lang == 'ru' else 'English')
        if hasattr(self, 'logs_title_label'):
            self.logs_title_label.configure(text=t('logs_title'))


def run_app() -> None:
    ctk.set_appearance_mode('light')
    ctk.set_default_color_theme('blue')
    app = MainWindow()
    app.mainloop()


if __name__ == '__main__':
    run_app()
