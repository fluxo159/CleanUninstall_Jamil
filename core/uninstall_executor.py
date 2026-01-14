import errno
import os
import subprocess
from typing import Tuple

from utils.helpers import split_command
from utils.logger import get_logger


class UninstallExecutor:
    def __init__(self) -> None:
        self._logger = get_logger(self.__class__.__name__)

    def run_standard_uninstall(self, uninstall_string: str | None) -> Tuple[bool, str]:
        if not uninstall_string:
            return False, 'No uninstall command provided.'
        try:
            args = split_command(uninstall_string)
            if not args:
                return False, 'Uninstall command could not be parsed.'
            if not os.path.exists(args[0]):
                return False, f'Uninstaller not found: {args[0]}'
            self._logger.info("Launching uninstall: %s", uninstall_string)
            subprocess.Popen(args, shell=False)
            return True, 'Uninstaller started. Follow vendor prompts.'
        except OSError as exc:
            if exc.errno == errno.EACCES:
                return False, 'Access denied. Try running the app as administrator.'
            if exc.errno == errno.ENOENT:
                return False, 'Uninstaller not found. The path may be invalid.'
            self._logger.error("Uninstall failed: %s", exc)
            return False, f'Failed to launch uninstaller: {exc}'
        except Exception as exc:
            self._logger.error("Uninstall failed: %s", exc)
            return False, f'Failed to launch uninstaller: {exc}'
