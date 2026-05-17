from .base_template import ProjectTemplate


class ArduinoIDETemplate(ProjectTemplate):
    name = "arduino_ide"
    label = "Arduino IDE"
    description = "Projet classique .ino pour Arduino IDE"

    def get_structure(self):
        return {
            "dirs": ["src"],
            "files": {}
        }

    def get_prompt_template(self):
        return "templates/arduino_ide_prompt.md"

    def get_file_patterns(self):
        return [".ino", ".cpp", ".h"]

    def get_readme_sections(self):
        return [
            "## 🔌 Materiel requis",
            "Liste le materiel necessaire (carte Arduino, capteurs, ecrans, etc.)",
            "",
            "## 📥 Installation (Arduino IDE)",
            "1. Ouvrir `src/*.ino` dans Arduino IDE",
            "2. Selectionner la carte et le port COM",
            "3. Installer les librairies requises via le gestionnaire",
            "4. Televerser le programme",
            "",
            "## ⚙️ Configuration",
            "Decris ici les broches utilisees et les parametres modifiables.",
        ]
