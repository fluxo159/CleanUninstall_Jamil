import customtkinter as ctk
from tkinter import ttk

from core.leftover_scanner import LeftoverScanner
from core.safe_delete import SafeDelete
from core.uninstall_executor import UninstallExecutor
from models.installed_app import InstalledApp
from models.scan_result import ScanResult
from utils.logger import get_logger
from utils.i18n import t


class UninstallWizard(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master)
        self._logger = get_logger(self.__class__.__name__)
        self._scanner = LeftoverScanner()
        self._executor = UninstallExecutor()
        self._safe_delete = SafeDelete(preview_only=True)

        self._app: InstalledApp | None = None
        self._scan_result = ScanResult()
        self._step_index = 0
        self._log_empty = True
        self._log_message = t('step5_empty')

        self._build_ui()
        self._update_step()

    def _build_ui(self) -> None:
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        header = ctk.CTkFrame(self)
        header.grid(row=0, column=0, sticky='ew', padx=12, pady=12)
        header.grid_columnconfigure(1, weight=1)

        self.title_label = ctk.CTkLabel(header, text=t('wizard_title'), font=ctk.CTkFont(size=18, weight='bold'))
        self.title_label.grid(row=0, column=0, padx=12, pady=8)

        self.app_label = ctk.CTkLabel(header, text=t('wizard_no_selection'))
        self.app_label.grid(row=0, column=1, sticky='w')

        self.step_frame = ctk.CTkFrame(self)
        self.step_frame.grid(row=1, column=0, sticky='nsew', padx=12, pady=(0, 12))
        self.step_frame.grid_columnconfigure(0, weight=1)
        self.step_frame.grid_rowconfigure(0, weight=1)

        nav = ctk.CTkFrame(self)
        nav.grid(row=2, column=0, sticky='ew', padx=12, pady=(0, 12))
        nav.grid_columnconfigure(1, weight=1)

        self.back_btn = ctk.CTkButton(nav, text=t('btn_back'), command=self._back)
        self.back_btn.grid(row=0, column=0, padx=8, pady=8)

        self.next_btn = ctk.CTkButton(nav, text=t('btn_next'), command=self._next)
        self.next_btn.grid(row=0, column=2, padx=8, pady=8)

        self.status_label = ctk.CTkLabel(nav, text='')
        self.status_label.grid(row=0, column=1)

        self.steps = [
            self._build_step1,
            self._build_step2,
            self._build_step3,
            self._build_step4,
            self._build_step5,
        ]

    def set_app(self, app: InstalledApp | None) -> None:
        self._app = app
        self.app_label.configure(text=app.name if app else t('wizard_no_selection'))
        self._step_index = 0
        self._scan_result = ScanResult()
        self._update_step()

    def _clear_step(self) -> None:
        for child in self.step_frame.winfo_children():
            child.destroy()

    def _update_step(self) -> None:
        self._clear_step()
        self.steps[self._step_index]()
        self.back_btn.configure(state='normal' if self._step_index > 0 else 'disabled')
        self.next_btn.configure(state='normal' if self._step_index < len(self.steps) - 1 else 'disabled')
        self.status_label.configure(text=t('step_status').format(
            current=self._step_index + 1,
            total=len(self.steps),
        ))

    def _build_step1(self) -> None:
        frame = ctk.CTkFrame(self.step_frame)
        frame.grid(row=0, column=0, sticky='nsew', padx=12, pady=12)
        frame.grid_columnconfigure(0, weight=1)

        self.step1_title = ctk.CTkLabel(frame, text=t('step1_title'), font=ctk.CTkFont(size=16, weight='bold'))
        self.step1_title.grid(row=0, column=0, sticky='w', pady=(0, 6))
        self.step1_desc = ctk.CTkLabel(frame, text=t('step1_desc'))
        self.step1_desc.grid(row=1, column=0, sticky='w')

        self.uninstall_msg = ctk.CTkLabel(frame, text='')
        self.uninstall_msg.grid(row=2, column=0, sticky='w', pady=(6, 6))

        self.uninstall_btn = ctk.CTkButton(frame, text=t('run_uninstaller'), command=self._run_uninstall)
        self.uninstall_btn.grid(row=3, column=0, sticky='w')

    def _build_step2(self) -> None:
        frame = ctk.CTkFrame(self.step_frame)
        frame.grid(row=0, column=0, sticky='nsew', padx=12, pady=12)
        frame.grid_columnconfigure(0, weight=1)

        self.step2_title = ctk.CTkLabel(frame, text=t('step2_title'), font=ctk.CTkFont(size=16, weight='bold'))
        self.step2_title.grid(row=0, column=0, sticky='w', pady=(0, 6))
        self.step2_desc = ctk.CTkLabel(frame, text=t('step2_desc'))
        self.step2_desc.grid(row=1, column=0, sticky='w')

        self.scan_btn = ctk.CTkButton(frame, text=t('scan_leftovers'), command=self._scan_leftovers)
        self.scan_btn.grid(row=2, column=0, sticky='w', pady=8)

        self.scan_msg = ctk.CTkLabel(frame, text='')
        self.scan_msg.grid(row=3, column=0, sticky='w')

    def _build_step3(self) -> None:
        frame = ctk.CTkFrame(self.step_frame)
        frame.grid(row=0, column=0, sticky='nsew', padx=12, pady=12)
        frame.grid_columnconfigure(0, weight=1)
        frame.grid_rowconfigure(1, weight=1)

        self.step3_title = ctk.CTkLabel(frame, text=t('step3_title'), font=ctk.CTkFont(size=16, weight='bold'))
        self.step3_title.grid(row=0, column=0, sticky='w', pady=(0, 6))

        columns = ('type', 'path')
        self.review_tree = ttk.Treeview(frame, columns=columns, show='headings')
        self.review_tree.heading('type', text=t('review_type'))
        self.review_tree.heading('path', text=t('review_path'))
        self.review_tree.column('type', width=120)
        self.review_tree.column('path', width=520)
        self.review_tree.grid(row=1, column=0, sticky='nsew')

        self._populate_review_tree()

    def _build_step4(self) -> None:
        frame = ctk.CTkFrame(self.step_frame)
        frame.grid(row=0, column=0, sticky='nsew', padx=12, pady=12)
        frame.grid_columnconfigure(0, weight=1)

        self.step4_title = ctk.CTkLabel(frame, text=t('step4_title'), font=ctk.CTkFont(size=16, weight='bold'))
        self.step4_title.grid(row=0, column=0, sticky='w', pady=(0, 6))
        self.step4_desc = ctk.CTkLabel(frame, text=t('step4_desc'))
        self.step4_desc.grid(row=1, column=0, sticky='w')

        self.confirm_var = ctk.BooleanVar(value=False)
        self.confirm_cb = ctk.CTkCheckBox(frame, text=t('confirm_risk'), variable=self.confirm_var, command=self._toggle_confirm)
        self.confirm_cb.grid(row=2, column=0, sticky='w', pady=8)

        self.delete_btn = ctk.CTkButton(frame, text=t('delete_selected'), state='disabled', command=self._execute_delete)
        self.delete_btn.grid(row=3, column=0, sticky='w')

        self.confirm_warning = ctk.CTkLabel(frame, text=t('confirm_warning'), text_color='#B58900')
        self.confirm_warning.grid(row=4, column=0, sticky='w', pady=(8, 0))

    def _build_step5(self) -> None:
        frame = ctk.CTkFrame(self.step_frame)
        frame.grid(row=0, column=0, sticky='nsew', padx=12, pady=12)
        frame.grid_columnconfigure(0, weight=1)

        self.step5_title = ctk.CTkLabel(frame, text=t('step5_title'), font=ctk.CTkFont(size=16, weight='bold'))
        self.step5_title.grid(row=0, column=0, sticky='w', pady=(0, 6))
        self.log_label = ctk.CTkLabel(frame, text=self._log_message)
        self.log_label.grid(row=1, column=0, sticky='w')

    def _populate_review_tree(self) -> None:
        if not hasattr(self, 'review_tree'):
            return
        for item in self.review_tree.get_children():
            self.review_tree.delete(item)
        for folder in self._scan_result.folders:
            self.review_tree.insert('', 'end', values=('Folder', folder))
        for file_path in self._scan_result.files:
            self.review_tree.insert('', 'end', values=('File', file_path))
        for key in self._scan_result.registry_keys:
            self.review_tree.insert('', 'end', values=('Registry', key))

    def _run_uninstall(self) -> None:
        if not self._app:
            self.uninstall_msg.configure(text=t('select_program_first'), text_color='#B58900')
            return
        success, message = self._executor.run_standard_uninstall(self._app.uninstall_string)
        self.uninstall_msg.configure(text=message, text_color='#2E7D32' if success else '#C62828')

    def _scan_leftovers(self) -> None:
        if not self._app:
            self.scan_msg.configure(text=t('select_program_first'), text_color='#B58900')
            return
        self._scan_result = self._scanner.scan(self._app.name, self._app.publisher)
        self.scan_msg.configure(text=t('found_folders').format(count=len(self._scan_result.folders)), text_color='#2E7D32')

    def _toggle_confirm(self) -> None:
        self.delete_btn.configure(state='normal' if self.confirm_var.get() else 'disabled')

    def _execute_delete(self) -> None:
        try:
            operations = self._safe_delete.delete_paths(self._scan_result.folders)
            operations += self._safe_delete.delete_registry_keys(self._scan_result.registry_keys)
            self._log_message = t('preview_complete').format(count=len(operations))
            self._log_empty = False
            self._step_index = 4
            self._update_step()
        except Exception as exc:
            self._logger.error('Delete failed: %s', exc)
            self._log_message = t('delete_failed').format(error=exc)
            self._log_empty = False
            self._step_index = 4
            self._update_step()

    def _next(self) -> None:
        if self._step_index < len(self.steps) - 1:
            self._step_index += 1
            self._update_step()

    def _back(self) -> None:
        if self._step_index > 0:
            self._step_index -= 1
            self._update_step()

    def set_language(self) -> None:
        self.title_label.configure(text=t('wizard_title'))
        self.app_label.configure(text=self._app.name if self._app else t('wizard_no_selection'))
        self.back_btn.configure(text=t('btn_back'))
        self.next_btn.configure(text=t('btn_next'))
        self.status_label.configure(text=t('step_status').format(
            current=self._step_index + 1,
            total=len(self.steps),
        ))
        if hasattr(self, 'step1_title'):
            self.step1_title.configure(text=t('step1_title'))
            self.step1_desc.configure(text=t('step1_desc'))
            self.uninstall_btn.configure(text=t('run_uninstaller'))
        if hasattr(self, 'step2_title'):
            self.step2_title.configure(text=t('step2_title'))
            self.step2_desc.configure(text=t('step2_desc'))
            self.scan_btn.configure(text=t('scan_leftovers'))
        if hasattr(self, 'step3_title'):
            self.step3_title.configure(text=t('step3_title'))
            self.review_tree.heading('type', text=t('review_type'))
            self.review_tree.heading('path', text=t('review_path'))
        if hasattr(self, 'step4_title'):
            self.step4_title.configure(text=t('step4_title'))
            self.step4_desc.configure(text=t('step4_desc'))
            self.confirm_cb.configure(text=t('confirm_risk'))
            self.delete_btn.configure(text=t('delete_selected'))
            self.confirm_warning.configure(text=t('confirm_warning'))
        if hasattr(self, 'step5_title'):
            self.step5_title.configure(text=t('step5_title'))
            if self._log_empty:
                self._log_message = t('step5_empty')
            if hasattr(self, 'log_label') and self.log_label.winfo_exists():
                self.log_label.configure(text=self._log_message)
