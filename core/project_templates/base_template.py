from abc import ABC, abstractmethod
from pathlib import Path
from typing import List, Dict, Any


class ProjectTemplate(ABC):
    """Classe de base pour tous les canevas de projet."""

    name: str = "base"
    label: str = "Template de base"
    description: str = ""

    @abstractmethod
    def get_structure(self) -> Dict[str, Any]:
        """
        Retourne la structure de dossiers/fichiers initiale.
        Ex: {"dirs": ["src", "lib"], "files": {"platformio.ini": "..."}}
        """
        pass

    @abstractmethod
    def get_prompt_template(self) -> str:
        """Chemin vers le fichier .md de prompt specifique."""
        pass

    @abstractmethod
    def get_file_patterns(self) -> List[str]:
        """Patterns de fichiers attendus pour l'extraction (extensions, noms)."""
        pass

    @abstractmethod
    def get_readme_sections(self) -> List[str]:
        """Sections specifiques au type de projet pour le README auto-genere."""
        pass

    def create_project_skeleton(self, project_path: Path, metadata: dict = None):
        """Cree la structure de dossiers/fichiers initiale."""
        structure = self.get_structure()
        for dir_name in structure.get("dirs", []):
            (project_path / dir_name).mkdir(parents=True, exist_ok=True)
        for file_name, content in structure.get("files", {}).items():
            file_path = project_path / file_name
            file_path.parent.mkdir(parents=True, exist_ok=True)
            # Remplacer les placeholders
            final_content = content
            if metadata:
                for key, value in metadata.items():
                    final_content = final_content.replace("{" + key + "}", str(value))
            file_path.write_text(final_content, encoding="utf-8")
