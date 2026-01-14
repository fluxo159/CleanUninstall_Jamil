ARCHITECTURE

- ui/
  - main_window.py: window layout, navigation, status bar
  - program_list_view.py: program table, search, context menu
  - uninstall_wizard.py: 5-step uninstall flow
- core/
  - registry_reader.py: reads installed apps from registry
  - uninstall_executor.py: runs official uninstall strings
  - leftover_scanner.py: conservative leftover discovery
  - safe_delete.py: preview + guarded delete operations
- safety/
  - path_guard.py: deny-list + allowed roots enforcement
  - registry_guard.py: allowed hives + deny keywords
- models/
  - installed_app.py: app metadata model
  - scan_result.py: leftovers and warnings model
- utils/
  - logger.py: file + console logs
  - helpers.py: formatting + command split helpers

LAYERING
- UI calls core services only; core calls safety guard before any destructive action.
- Safety guard emits explicit errors that UI can show to users.
- Logging is centralized for incident auditing.
