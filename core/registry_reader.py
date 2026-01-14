import winreg
from typing import List

from models.installed_app import InstalledApp
from utils.helpers import format_size_kb
from utils.logger import get_logger


UNINSTALL_PATHS = [
    (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Uninstall", "x64"),
    (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\\WOW6432Node\\Microsoft\\Windows\\CurrentVersion\\Uninstall", "x86"),
    (winreg.HKEY_CURRENT_USER, r"SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Uninstall", "x64"),
]


class RegistryReader:
    def __init__(self) -> None:
        self._logger = get_logger(self.__class__.__name__)

    def _read_value(self, key, name: str) -> str | None:
        try:
            value, _ = winreg.QueryValueEx(key, name)
            return str(value) if value is not None else None
        except FileNotFoundError:
            return None
        except OSError as exc:
            self._logger.warning("Registry read failed for %s: %s", name, exc)
            return None

    def list_installed_apps(self) -> List[InstalledApp]:
        apps: List[InstalledApp] = []
        for hive, path, arch in UNINSTALL_PATHS:
            try:
                with winreg.OpenKey(hive, path) as root_key:
                    subkey_count = winreg.QueryInfoKey(root_key)[0]
                    for index in range(subkey_count):
                        try:
                            subkey_name = winreg.EnumKey(root_key, index)
                            subkey_path = f"{path}\\{subkey_name}"
                            with winreg.OpenKey(hive, subkey_path, 0, winreg.KEY_READ) as subkey:
                                display_name = self._read_value(subkey, 'DisplayName')
                                if not display_name:
                                    continue
                                system_component = self._read_value(subkey, 'SystemComponent')
                                if system_component == '1':
                                    continue
                                publisher = self._read_value(subkey, 'Publisher') or 'Unknown'
                                install_date = self._read_value(subkey, 'InstallDate') or 'Unknown'
                                estimated_size = self._read_value(subkey, 'EstimatedSize')
                                size_text = format_size_kb(int(estimated_size)) if estimated_size and estimated_size.isdigit() else 'Unknown'
                                uninstall_string = self._read_value(subkey, 'UninstallString')
                                version = self._read_value(subkey, 'DisplayVersion')
                                apps.append(
                                    InstalledApp(
                                        name=display_name,
                                        publisher=publisher,
                                        install_date=install_date,
                                        size_text=size_text,
                                        architecture=arch,
                                        uninstall_string=uninstall_string,
                                        version=version,
                                        key_path=subkey_path,
                                    )
                                )
                        except OSError:
                            continue
            except OSError as exc:
                self._logger.warning("Failed to open uninstall key %s: %s", path, exc)
        return sorted(apps, key=lambda app: app.name.lower())
