from .base_template import ProjectTemplate


class PlatformIOTemplate(ProjectTemplate):
    name = "platformio"
    label = "PlatformIO (VS Code)"
    description = "Projet PlatformIO avec platformio.ini, lib/, include/, test/"

    def get_structure(self):
        return {
            "dirs": ["src", "lib", "include", "test"],
            "files": {
                "platformio.ini": """[platformio]
default_envs = uno

[env:uno]
platform = atmelavr
board = uno
framework = arduino
monitor_speed = 115200

; Dependances (decommenter si besoin)
; lib_deps = 
;     adafruit/Adafruit Unified Sensor @ ^1.1.14
"""
            }
        }

    def get_prompt_template(self):
        return "templates/platformio_prompt.md"

    def get_file_patterns(self):
        return [".cpp", ".h", ".ino", ".c"]

    def get_readme_sections(self):
        return [
            "## 🔌 Materiel requis",
            "Liste le materiel necessaire.",
            "",
            "## 📥 Installation (PlatformIO)",
            "1. Ouvrir le dossier dans VS Code avec l'extension PlatformIO",
            "2. Cliquer sur 'Build' (coche) puis 'Upload' (fleche)",
            "3. Ouvrir le moniteur serie (icone prise)",
            "4. Pour les tests : `pio test`",
            "",
            "## ⚙️ Configuration",
            "Modifie `platformio.ini` pour changer de carte ou ajouter des dependances.",
        ]
