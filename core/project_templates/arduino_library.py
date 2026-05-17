from pathlib import Path
from .base_template import ProjectTemplate


class ArduinoLibraryTemplate(ProjectTemplate):
    name = "arduino_library"
    label = "📚 Librairie Arduino"
    description = "Librairie Arduino avec .h, library.json, library.properties, keywords.txt, LICENSE et exemples"

    # 🏷️ Licences disponibles
    LICENSES = {
        "MIT": "MIT",
        "GPL-3.0": "GNU General Public License v3.0",
        "LGPL-3.0": "GNU Lesser General Public License v3.0",
        "Apache-2.0": "Apache License 2.0",
        "BSD-3-Clause": "BSD 3-Clause License",
        "Unlicense": "The Unlicense",
        "Proprietary": "Proprietary - All Rights Reserved",
    }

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
url={github_url}
architectures=*
includes={project_name}.h
""",
                "library.json": """{{
  "name": "{project_name}",
  "version": "1.0.0",
  "keywords": "arduino, library",
  "description": "{short_description}",
  "repository": {{
    "type": "git",
    "url": "{github_url}.git"
  }},
  "authors": [{{
    "name": "{author}",
    "email": "{email}",
    "maintainer": true
  }}],
  "license": "{license}",
  "frameworks": "arduino",
  "platforms": "*",
  "headers": "{project_name}.h"
}}
""",
                "keywords.txt": """# Syntaxe: mot-cle	TYPE	REFERENCE
{project_name}	KEYWORD1
begin	KEYWORD2
""",
                "LICENSE": """{license_full_text}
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
            "Télécharge ce dossier et place-le dans `Documents/Arduino/libraries/`.",
            "Redémarre l'IDE.",
            "",
            "### PlatformIO",
            "Ajoute dans `platformio.ini` :",
            "```ini",
            "lib_deps = ",
            "    {github_url}",
            "```",
            "",
            "## 🚀 Utilisation",
            "```cpp",
            '#include <{project_name}.h>',
            "",
            "// Créer une instance",
            "{project_name} monInstance;",
            "",
            "void setup() {{",
            "  monInstance.begin();",
            "}}",
            "",
            "void loop() {{",
            "  monInstance.update();",
            "}}",
            "```",
            "",
            "## 📖 Référence API",
            "| Méthode | Description | Paramètres | Retour |",
            "|---------|-------------|------------|--------|",
            "| `begin()` | Initialisation | void | bool |",
            "| `update()` | Mise à jour | void | void |",
            "",
            "## 📝 Licence",
            "{license}",
            "",
            "Voir le fichier `LICENSE` pour le texte complet.",
        ]

    def _get_license_text(self, license_key):
        """Retourne le texte de la licence selon la clé."""
        texts = {
            "MIT": """MIT License

Copyright (c) {year} {author}

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.""",
            "GPL-3.0": """GNU GENERAL PUBLIC LICENSE
Version 3, 29 June 2007

Copyright (C) {year}  {author}

This program is free software: you can redistribute it and/or modify
it under the terms of the GNU General Public License as published by
the Free Software Foundation, either version 3 of the License, or
(at your option) any later version.

This program is distributed in the hope that it will be useful,
but WITHOUT ANY WARRANTY; without even the implied warranty of
MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
GNU General Public License for more details.

You should have received a copy of the GNU General Public License
along with this program.  If not, see <https://www.gnu.org/licenses/>.""",
            "Apache-2.0": """Apache License
Version 2.0, January 2004

Copyright {year} {author}

Licensed under the Apache License, Version 2.0 (the "License");
you may not use this file except in compliance with the License.
You may obtain a copy of the License at

    http://www.apache.org/licenses/LICENSE-2.0

Unless required by applicable law or agreed to in writing, software
distributed under the License is distributed on an "AS IS" BASIS,
WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
See the License for the specific language governing permissions and
limitations under the License.""",
            "Unlicense": """This is free and unencumbered software released into the public domain.

Anyone is free to copy, modify, publish, use, compile, sell, or
distribute this software, either in source code form or as a compiled
binary, for any purpose, commercial or non-commercial, and by any
means.

In jurisdictions that recognize copyright laws, the author or authors
of this software dedicate any and all copyright interest in the
software to the public domain. We make this dedication for the benefit
of the public at large and to the detriment of our heirs and
successors. We intend this dedication to be an overt act of
relinquishment in perpetuity of all present and future rights to this
software under copyright law.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND,
EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF
MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT.
IN NO EVENT SHALL THE AUTHORS BE LIABLE FOR ANY CLAIM, DAMAGES OR
OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE,
ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR
OTHER DEALINGS IN THE SOFTWARE.""",
            "Proprietary": """Copyright (c) {year} {author}. All Rights Reserved.

This software is proprietary and confidential. Unauthorized copying,
modification, distribution, or use of this software, via any medium,
is strictly prohibited. Proprietary and confidential.""",
        }
        return texts.get(license_key, texts["MIT"])

    def create_project_skeleton(self, project_path: Path, metadata: dict = None):
        """Surcharge pour injecter les métadonnées et générer le fichier LICENSE."""
        metadata = metadata or {}

        # 📅 Ajouter l'année et le texte de licence
        from datetime import datetime
        metadata["year"] = str(datetime.now().year)
        metadata["license"] = metadata.get("license", "MIT")

        # 🔗 Normaliser l'URL GitHub
        github_url = metadata.get("github_url", "").strip()
        if github_url:
            # Supprimer .git à la fin pour library.properties
            metadata["github_url_clean"] = github_url.rstrip("/").removesuffix(".git")
            # Ajouter .git pour library.json si pas présent
            if not github_url.endswith(".git"):
                metadata["github_url_git"] = github_url + ".git"
            else:
                metadata["github_url_git"] = github_url
        else:
            # Fallback si pas d'URL fournie
            metadata["github_url_clean"] = f"https://github.com/user/{metadata.get('project_name', 'MaLib')}"
            metadata["github_url_git"] = metadata["github_url_clean"] + ".git"

        # 📝 Générer le texte complet de la licence
        license_text = self._get_license_text(metadata["license"])
        metadata["license_full_text"] = license_text.format(
            year=metadata["year"],
            author=metadata.get("author", "Auteur")
        )

        super().create_project_skeleton(project_path, metadata)

        # 📁 Créer aussi le dossier d'exemple et un exemple basique
        if metadata:
            example_dir = project_path / "examples" / "BasicUsage"
            example_dir.mkdir(parents=True, exist_ok=True)
            project_name = metadata.get('project_name', 'MaLib')
            example_content = f"""/*
  📘 Exemple basique pour la librairie {project_name}
*/

#include <{project_name}.h>

{project_name} monInstance;

void setup() {{
  Serial.begin(115200);
  if (monInstance.begin()) {{
    Serial.println("✅ Librairie initialisée avec succès !");
  }} else {{
    Serial.println("❌ Erreur d'initialisation");
  }}
}}

void loop() {{
  monInstance.update();
  delay(100);
}}
"""
            example_ino = example_dir / "BasicUsage.ino"
            example_ino.write_text(example_content, encoding="utf-8")