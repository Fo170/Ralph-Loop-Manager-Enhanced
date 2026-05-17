from pathlib import Path
from .base_template import ProjectTemplate


class ArduinoLibraryTemplate(ProjectTemplate):
    name = "arduino_library"
    label = "Librairie Arduino"
    description = "Librairie Arduino avec .h, library.json, library.properties et README"

    def get_structure(self):
        return {
            "dirs": ["examples"],
            "files": {
                "library.properties": """name={project_name}
version=1.0.0
author={author}
maintainer={author}
sentence={short_description}
paragraph={long_description}
category=Other
url=https://github.com/{author}/{project_name}
architectures=*
includes={project_name}.h
""",
                "library.json": """{
  "name": "{project_name}",
  "version": "1.0.0",
  "keywords": "arduino, library",
  "description": "{short_description}",
  "repository": {
    "type": "git",
    "url": "https://github.com/{author}/{project_name}.git"
  },
  "authors": [{
    "name": "{author}",
    "email": "{email}",
    "maintainer": true
  }],
  "license": "MIT",
  "frameworks": "arduino",
  "platforms": "*",
  "headers": "{project_name}.h"
}
""",
                "keywords.txt": """# Syntaxe: mot-cle	TYPE	REFERENCE
{project_name}	KEYWORD1
begin	KEYWORD2
""",
            }
        }

    def get_prompt_template(self):
        return "templates/arduino_library_prompt.md"

    def get_file_patterns(self):
        return [".h", ".cpp", ".ino"]

    def get_readme_sections(self):
        return [
            "## 📦 Installation",
            "### Arduino IDE",
            "Telecharge ce dossier et place-le dans `Documents/Arduino/libraries/`.",
            "Redemarre l'IDE.",
            "",
            "### PlatformIO",
            "Ajoute dans `platformio.ini` :",
            "```ini",
            "lib_deps = ",
            "    https://github.com/{author}/{project_name}.git",
            "```",
            "",
            "## 🚀 Utilisation",
            "```cpp",
            '#include <{project_name}.h>',
            "",
            "// Creer une instance",
            "{project_name} monInstance;",
            "",
            "void setup() {",
            "  monInstance.begin();",
            "}",
            "",
            "void loop() {",
            "  monInstance.update();",
            "}",
            "```",
            "",
            "## 📖 Reference API",
            "| Methode | Description | Parametres | Retour |",
            "|---------|-------------|------------|--------|",
            "| `begin()` | Initialisation | void | bool |",
            "| `update()` | Mise a jour | void | void |",
            "",
            "## 📝 Licence",
            "MIT License",
        ]

    def create_project_skeleton(self, project_path: Path, metadata: dict = None):
        """Surcharge pour injecter les metadonnees dans les fichiers de config."""
        super().create_project_skeleton(project_path, metadata)

        # Creer aussi le dossier d'exemple et un exemple basique
        if metadata:
            example_dir = project_path / "examples" / "BasicUsage"
            example_dir.mkdir(parents=True, exist_ok=True)
            example_ino = example_dir / "BasicUsage.ino"
            example_content = f"""/*
  Exemple basique pour la librairie {metadata.get('project_name', 'MaLib')}
*/

#include <{metadata.get('project_name', 'MaLib')}.h>

{metadata.get('project_name', 'MaLib')} monInstance;

void setup() {{
  Serial.begin(115200);
  if (monInstance.begin()) {{
    Serial.println("OK");
  }}
}}

void loop() {{
  monInstance.update();
  delay(100);
}}
"""
            example_ino.write_text(example_content, encoding="utf-8")
