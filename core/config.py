from pathlib import Path

# Configuration LM Studio
LM_STUDIO_URL = "http://localhost:1234/v1"
DEFAULT_MODEL = "qwen/qwen2.5-coder-14b"
TEMPERATURE = 0.2
MAX_TOKENS = 4096

# Chemins
PROJECTS_DIR = Path("projects")
TEMPLATES_DIR = Path("templates")
CUSTOM_TEMPLATES_DIR = Path("custom_templates")

# Template par defaut
DEFAULT_PROJECT_TEMPLATE = "arduino_ide"

# Git
AUTO_GIT_COMMIT = True

# Snapshots
AUTO_SNAPSHOT = True
