import re


class RegistryGuard:
    def __init__(self) -> None:
        self._allowed_roots = [
            r'HKCU\\Software',
            r'HKEY_CURRENT_USER\\Software',
            r'HKLM\\Software',
            r'HKEY_LOCAL_MACHINE\\Software',
            r'HKLM\\Software\\WOW6432Node',
            r'HKEY_LOCAL_MACHINE\\Software\\WOW6432Node',
        ]
        self._deny_keywords = [
            r'\\SYSTEM\\CurrentControlSet\\Services',
            r'\\Services\\',
            'anticheat',
            'antivirus',
            'defender',
            'drm',
        ]

    def _normalize(self, key_path: str) -> str:
        return re.sub(r'\s+', '', key_path).upper()

    def is_allowed(self, key_path: str) -> bool:
        if not key_path:
            return False
        norm = self._normalize(key_path)
        if not any(norm.startswith(self._normalize(root)) for root in self._allowed_roots):
            return False
        lower = key_path.lower()
        return not any(keyword.lower() in lower for keyword in self._deny_keywords)

    def validate_key_for_delete(self, key_path: str) -> None:
        if not self.is_allowed(key_path):
            raise ValueError(f'Registry key denied by safety policy: {key_path}')
