SAFETY DESIGN

NON-NEGOTIABLE RULES
- Mandatory preview mode: SafeDelete defaults to preview-only.
- Hard deny-list: Windows folders and sensitive components are blocked.
- Registry deletion: allowed only in HKCU\Software, HKLM\Software, HKLM\Software\WOW6432Node.
- Every delete operation validated, logged, and recorded for rollback planning.

PATH SAFETY
- safety/path_guard.py blocks Windows roots (System32, SysWOW64, EFI, Boot, Drivers).
- Allowed roots restricted to Program Files, ProgramData, AppData, and user profile.
- Keyword deny list blocks anticheat/antivirus/DRM components by name.

REGISTRY SAFETY
- safety/registry_guard.py allows only software hives and blocks Services.
- Any ambiguous key results in a hard failure with explanation.

FAIL-STOP BEHAVIOR
- Any guard failure raises and aborts the operation.
- Error is logged and intended to be surfaced in UI.
