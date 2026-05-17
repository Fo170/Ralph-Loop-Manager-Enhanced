from typing import Dict, Type
from pathlib import Path
from .base_template import ProjectTemplate
from .arduino_ide import ArduinoIDETemplate
from .platformio import PlatformIOTemplate
from .embed_pure import EmbedPureTemplate
from .arduino_library import ArduinoLibraryTemplate

# Registre des templates integres
TEMPLATES: Dict[str, Type[ProjectTemplate]] = {
    "arduino_ide": ArduinoIDETemplate,
    "platformio": PlatformIOTemplate,
    "embed_pure": EmbedPureTemplate,
    "arduino_library": ArduinoLibraryTemplate,
}


def _load_custom_templates():
    """Charge dynamiquement les templates personnalises depuis custom_templates/."""
    custom_dir = Path("custom_templates")
    if not custom_dir.exists():
        return

    import importlib.util

    for template_dir in custom_dir.iterdir():
        if not template_dir.is_dir():
            continue

        py_file = template_dir / f"{template_dir.name}.py"
        if not py_file.exists():
            continue

        try:
            spec = importlib.util.spec_from_file_location(
                f"custom_{template_dir.name}", py_file
            )
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)

            # Trouver la classe Template
            for attr_name in dir(module):
                attr = getattr(module, attr_name)
                if (isinstance(attr, type) and 
                    issubclass(attr, ProjectTemplate) and 
                    attr is not ProjectTemplate and
                    hasattr(attr, 'name')):
                    TEMPLATES[attr.name] = attr
                    print(f"[Registry] Template personnalise charge : {attr.name}")
                    break
        except Exception as e:
            print(f"[Registry] Erreur chargement {template_dir.name}: {e}")


# Charger les templates personnalises au demarrage
_load_custom_templates()


def get_template(name: str) -> ProjectTemplate:
    if name not in TEMPLATES:
        available = ", ".join(TEMPLATES.keys())
        raise ValueError(f"Template '{name}' inconnu. Disponibles : {available}")
    return TEMPLATES[name]()


def list_templates() -> Dict[str, str]:
    """Retourne {name: label} pour l'interface."""
    return {name: cls.label for name, cls in TEMPLATES.items()}


def register_template(name: str, template_class: Type[ProjectTemplate]):
    """Enregistre un nouveau template a la volee."""
    TEMPLATES[name] = template_class
