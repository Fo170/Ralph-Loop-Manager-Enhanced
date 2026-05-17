# Ralph Loop Manager - Agent Guide

## Entry Point & Setup
- **Run**: `python main_gui.py`
- **Requires**: Python 3.8+, PyQt6, LM Studio running on localhost:1234

## Architecture
```
 core/               - Business logic
   config.py         - LM Studio URL, model, paths
   ralph_loop.py     - Main loop engine
   project_templates/ - Template registry (base + 4 built-in)
 templates/           - Prompt templates (.md files)
 custom_templates/    - User-created templates (runtime)
```

## Template System
- Templates extend `ProjectTemplate` base class
- Register in `core/project_templates/registry.py`
- Built-ins: `arduino_ide`, `platformio`, `embed_pure`, `arduino_library`

## Backends
- LM Studio (default): `http://localhost:1234/v1`
- Ollama: `http://localhost:11434/v1`

## Key Files for Edits
- `core/config.py` - Connection settings, paths
- `templates/*_prompt.md` - Template-specific prompts
- `core/ralph_loop.py` - Loop logic, file extraction
- `core/project_templates/base_template.py` - Template interface

## Commands
```bash
pip install -r requirements.txt  # Setup
python main_gui.py                 # Run app
```