"""Gestionnaire de création de dossiers projets horodatés."""
import re
from datetime import datetime
from pathlib import Path
from .config import PROJECTS_DIR


def slugify(text: str) -> str:
    """Convertit un texte en slug utilisable pour un nom de dossier."""
    text = text.lower().strip()
    text = re.sub(r"[^\w\s-]", "", text)
    text = re.sub(r"[\s_]+", "-", text)
    return text[:50]


def create_project_folder(request_text: str) -> Path:
    """Crée un dossier projet horodaté basé sur la demande utilisateur.

    Args:
        request_text: La demande originale de l'utilisateur.

    Returns:
        Le chemin du dossier projet créé.
    """
    timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    slug = slugify(request_text)
    folder_name = f"T-{timestamp}-{slug}"
    project_path = PROJECTS_DIR / folder_name
    project_path.mkdir(parents=True, exist_ok=True)
    return project_path
