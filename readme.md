# Smart Grocery Assistant (GUI Workspace)

A structured Python workspace for a professional PySide6 GUI of your Smart Grocery Assistant.

## Structure
- `src/smart_grocery/` — core state and helper functions
- `gui/app.py` — PySide6 GUI application
- `.vscode/` — tasks and launch configs

## Setup (Windows)

```powershell
# From workspace root
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## Run the GUI

```powershell
# Ensure PYTHONPATH includes ./src so the package resolves
setx PYTHONPATH "%CD%\src"
python -m gui.app
```

If `setx` was already used before, restart the terminal or VS Code.

## Notes
- The GUI uses shared in-memory lists: `grocery_list`, `purchase_history`, and `inventory`.
- Healthier alternatives are applied when enabled on the Add tab.
- Suggestions and expiry rules mirror your original script.
