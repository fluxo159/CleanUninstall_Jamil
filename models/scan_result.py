from dataclasses import dataclass, field
from typing import List


@dataclass
class ScanResult:
    files: List[str] = field(default_factory=list)
    folders: List[str] = field(default_factory=list)
    registry_keys: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
