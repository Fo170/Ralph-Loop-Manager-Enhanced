import json
import re
from pathlib import Path
from typing import Dict, List


class TemplateCreator:
    """
    Permet a l'utilisateur de creer un nouveau template de projet
    en discutant avec le LLM via le chat existant.
    """

    SYSTEM_PROMPT = """Tu es un assistant specialise dans la creation de templates de projet pour ralph-loop-manager.

L'utilisateur veut creer un nouveau type de projet. Pose-lui les questions necessaires pour comprendre :
1. Le nom technique (snake_case) du template
2. Le label affiche dans l'interface
3. La description
4. La structure de dossiers/fichiers initiale
5. Les extensions de fichiers attendues
6. Les specificites du prompt LLM
7. Les sections README specifiques

Sois concis, pose UNE question a la fois.

Une fois toutes les infos collectees, genere UNIQUEMENT un bloc JSON entre balises ```json ... ``` 
contenant la definition complete du template.

Format JSON attendu :
```json
{
    "name": "mon_template",
    "label": "Mon Super Template",
    "description": "...",
    "structure": {
        "dirs": ["src", "tests"],
        "files": {
            "config.txt": "contenu par defaut"
        }
    },
    "file_patterns": [".cpp", ".h"],
    "prompt_specifics": "Instructions specifiques pour le LLM...",
    "readme_sections": [
        "## Section 1",
        "Contenu markdown..."
    ]
}
```"""

    def __init__(self, lm_client):
        self.lm_client = lm_client
        self.custom_templates_dir = Path("custom_templates")
        self.custom_templates_dir.mkdir(exist_ok=True)

    def create_template_from_chat(self, messages: List[Dict]) -> Dict:
        """
        Appele apres une conversation complete avec l'utilisateur.
        Extrait le JSON et cree les fichiers du template.
        """
        # Trouver la derniere reponse assistant contenant le JSON
        assistant_messages = [m for m in messages if m.get("role") == "assistant"]
        if not assistant_messages:
            raise ValueError("Aucun message assistant trouve")

        last_response = assistant_messages[-1]["content"]

        # Extraire le JSON
        json_match = re.search(r'`{3}json\s*(.*?)\s*`{3}', last_response, re.DOTALL)
        if not json_match:
            # Essayer sans les balises code
            json_match = re.search(r'{\s*"name"[\s\S]*}', last_response)

        if not json_match:
            raise ValueError("Pas de JSON trouve dans la reponse du LLM. Verifie que le LLM a bien genere un bloc JSON.")

        template_def = json.loads(json_match.group(1))
        self._build_template_files(template_def)
        return template_def

    def _build_template_files(self, definition: Dict):
        """Cree les fichiers physiques du template dans custom_templates/."""
        name = definition["name"]
        template_dir = self.custom_templates_dir / name
        template_dir.mkdir(parents=True, exist_ok=True)

        # 1. Fichier Python du template
        py_content = self._generate_python_file(definition)
        (template_dir / f"{name}.py").write_text(py_content, encoding="utf-8")

        # 2. Fichier prompt MD
        prompt_content = self._generate_prompt_file(definition)
        (template_dir / f"{name}_prompt.md").write_text(prompt_content, encoding="utf-8")

        # 3. Fichier __init__.py
        class_name = self._class_name(name)
        init_content = f"from .{name} import {class_name}Template\n"
        (template_dir / "__init__.py").write_text(init_content, encoding="utf-8")

        print(f"✅ Template '{name}' cree dans custom_templates/{name}/")
        print(f"   Redemarre l'application pour l'utiliser.")

    def _generate_python_file(self, definition: Dict) -> str:
        """Genere le code Python du template."""
        class_name = self._class_name(definition["name"])

        dirs = definition["structure"].get("dirs", [])
        dirs_str = repr(dirs)

        files = definition["structure"].get("files", {})
        files_entries = []
        for k, v in files.items():
            files_entries.append(f'            "{k}": """{v}"""')
        files_str = "\n".join(files_entries) if files_entries else ""

        patterns = definition.get("file_patterns", [".cpp", ".h"])
        patterns_str = ", ".join([f'"{p}"' for p in patterns])

        readme_sections = definition.get("readme_sections", [])
        readme_entries = []
        for s in readme_sections:
            readme_entries.append(f'            "{s}"')
        readme_str = "\n".join(readme_entries) if readme_entries else ""

        return f"""from pathlib import Path
from core.project_templates.base_template import ProjectTemplate


class {class_name}Template(ProjectTemplate):
    name = "{definition['name']}" 
    label = "{definition['label']}" 
    description = "{definition['description']}" 

    def get_structure(self):
        return {{
            "dirs": {dirs_str},
            "files": {{
{files_str}
            }}
        }}

    def get_prompt_template(self):
        return "custom_templates/{definition['name']}/{definition['name']}_prompt.md"

    def get_file_patterns(self):
        return [{patterns_str}]

    def get_readme_sections(self):
        return [
{readme_str}
        ]
"""

    def _generate_prompt_file(self, definition: Dict) -> str:
        """Genere le fichier prompt MD."""
        specifics = definition.get('prompt_specifics', 'Genere du code propre et documente.')
        dirs = definition['structure'].get('dirs', [])
        files = definition['structure'].get('files', {})

        structure_lines = []
        for d in dirs:
            structure_lines.append(f"{d}/")
        for f in files.keys():
            structure_lines.append(f)

        structure_str = "\n".join(structure_lines)

        return f"""Tu es un developpeur expert. Tu generes du code pour un projet de type **{definition['label']}**.

## Regles du projet
{specifics}

## Structure attendue
```
{structure_str}
```

## Tache
{{{{task_description}}}}

## Contexte existant
{{{{existing_files}}}}

Genere le code demande. Respecte strictement la structure du projet.
"""

    def _class_name(self, name: str) -> str:
        """Convertit snake_case en PascalCase."""
        return "".join(word.capitalize() for word in name.split("_"))
