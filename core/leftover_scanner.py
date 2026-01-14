import os
import winreg
from typing import Iterable

from models.scan_result import ScanResult
from safety.path_guard import PathGuard
from safety.registry_guard import RegistryGuard
from utils.logger import get_logger


class LeftoverScanner:
    def __init__(self) -> None:
        self._logger = get_logger(self.__class__.__name__)
        self._guard = PathGuard()
        self._reg_guard = RegistryGuard()

    def _candidate_roots(self) -> list[str]:
        roots = []
        for env_key in ['ProgramFiles', 'ProgramFiles(x86)', 'ProgramData', 'LocalAppData', 'AppData']:
            value = os.environ.get(env_key)
            if value:
                roots.append(value)
        return list(dict.fromkeys(roots))

    def _name_tokens(self, app_name: str, publisher: str | None) -> list[str]:
        tokens = [app_name]
        if publisher:
            tokens.append(publisher)
        normalized = []
        for token in tokens:
            token = token.strip()
            if len(token) >= 3:
                normalized.append(token.lower())
        return normalized

    def _scan_root(self, root: str, tokens: Iterable[str], result: ScanResult) -> None:
        try:
            for entry in os.listdir(root):
                full_path = os.path.join(root, entry)
                if not os.path.isdir(full_path):
                    continue
                lower_name = entry.lower()
                if any(token in lower_name for token in tokens):
                    result.folders.append(full_path)
        except OSError as exc:
            warning = f"Skipped {root}: {exc}"
            self._logger.warning(warning)
            result.warnings.append(warning)

    def scan(self, app_name: str, publisher: str | None = None, target_dir: str | None = None) -> ScanResult:
        result = ScanResult()
        tokens = self._name_tokens(app_name, publisher)

        roots = self._candidate_roots()
        for root in roots:
            if self._guard.is_denied(root):
                continue
            self._scan_root(root, tokens, result)

        if target_dir:
            try:
                self._guard.validate_path_for_delete(target_dir)
                if os.path.isdir(target_dir):
                    result.folders.append(target_dir)
                else:
                    result.warnings.append(f"Target directory does not exist: {target_dir}")
            except ValueError as exc:
                result.warnings.append(str(exc))

        self._scan_registry(app_name, publisher, result)
        return result

    def _scan_registry(self, app_name: str, publisher: str | None, result: ScanResult) -> None:
        candidates = [app_name]
        if publisher:
            candidates.append(f"{publisher}\\{app_name}")
        hives = [
            (winreg.HKEY_CURRENT_USER, 'HKCU'),
            (winreg.HKEY_LOCAL_MACHINE, 'HKLM'),
        ]
        for hive, hive_label in hives:
            for candidate in candidates:
                key_path = f"{hive_label}\\Software\\{candidate}"
                try:
                    if not self._reg_guard.is_allowed(key_path):
                        continue
                    with winreg.OpenKey(hive, fr"Software\{candidate}"):
                        result.registry_keys.append(key_path)
                except FileNotFoundError:
                    continue
                except OSError as exc:
                    warning = f"Registry scan skipped for {key_path}: {exc}"
                    self._logger.warning(warning)
                    result.warnings.append(warning)
