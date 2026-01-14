import os
import shutil
from typing import List

from safety.path_guard import PathGuard
from safety.registry_guard import RegistryGuard
from utils.logger import get_logger


class SafeDelete:
    def __init__(self, preview_only: bool = True) -> None:
        self._preview_only = preview_only
        self._path_guard = PathGuard()
        self._reg_guard = RegistryGuard()
        self._logger = get_logger(self.__class__.__name__)

    def delete_paths(self, paths: List[str]) -> List[str]:
        operations: List[str] = []
        for path in paths:
            self._path_guard.validate_path_for_delete(path)
            operations.append(f"DELETE_PATH|{path}")
            if self._preview_only:
                self._logger.info("Preview delete: %s", path)
                continue
            if os.path.isdir(path):
                shutil.rmtree(path, ignore_errors=False)
                self._logger.info("Deleted folder: %s", path)
            elif os.path.isfile(path):
                os.remove(path)
                self._logger.info("Deleted file: %s", path)
            else:
                self._logger.warning("Path not found: %s", path)
        return operations

    def delete_registry_keys(self, keys: List[str]) -> List[str]:
        operations: List[str] = []
        for key in keys:
            self._reg_guard.validate_key_for_delete(key)
            operations.append(f"DELETE_REG|{key}")
            if self._preview_only:
                self._logger.info("Preview registry delete: %s", key)
                continue
            raise RuntimeError("Registry deletion is disabled in this build.")
        return operations
