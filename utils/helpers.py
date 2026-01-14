import os
import shlex
from typing import List


def format_size_kb(size_kb: int | None) -> str:
    if not size_kb:
        return 'Unknown'
    size_mb = size_kb / 1024
    if size_mb < 1024:
        return f"{size_mb:.1f} MB"
    size_gb = size_mb / 1024
    return f"{size_gb:.2f} GB"


def split_command(cmd: str) -> List[str]:
    # Windows-safe split without invoking shell
    return shlex.split(cmd, posix=False)


def expand_env(path: str) -> str:
    return os.path.expandvars(path)
