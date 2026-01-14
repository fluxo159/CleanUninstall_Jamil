import os
from typing import List


class PathGuard:
    def __init__(self) -> None:
        self._deny_prefixes = [
            r"c:\\windows",
            r"c:\\windows\\system32",
            r"c:\\windows\\syswow64",
            r"c:\\windows\\boot",
            r"c:\\boot",
            r"c:\\efi",
            r"c:\\windows\\system32\\drivers",
        ]
        self._deny_keywords = [
            'anticheat',
            'antivirus',
            'defender',
            'drm',
            'anti-cheat',
        ]

    def allowed_roots(self) -> List[str]:
        roots = []
        for env_key in ['ProgramFiles', 'ProgramFiles(x86)', 'ProgramData', 'LocalAppData', 'AppData']:
            value = os.environ.get(env_key)
            if value:
                roots.append(os.path.normcase(os.path.normpath(value)))
        return list(dict.fromkeys(roots))

    def _normalize(self, path: str) -> str:
        return os.path.normcase(os.path.normpath(path))

    def is_denied(self, path: str) -> bool:
        norm = self._normalize(path)
        for prefix in self._deny_prefixes:
            if norm.startswith(self._normalize(prefix)):
                return True
        lower = norm.lower()
        return any(keyword in lower for keyword in self._deny_keywords)

    def is_allowed_root(self, path: str) -> bool:
        norm = self._normalize(path)
        return any(norm.startswith(root) for root in self.allowed_roots())

    def validate_path_for_delete(self, path: str) -> None:
        if not path:
            raise ValueError('Empty path provided')
        if self.is_denied(path):
            raise ValueError(f'Path denied by safety policy: {path}')
        if not self.is_allowed_root(path):
            raise ValueError(f'Path outside allowed roots: {path}')
