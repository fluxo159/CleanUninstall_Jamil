from dataclasses import dataclass
from typing import Optional


@dataclass
class InstalledApp:
    name: str
    publisher: str
    install_date: str
    size_text: str
    architecture: str
    uninstall_string: Optional[str]
    version: Optional[str]
    key_path: str
