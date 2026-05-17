from .base_template import ProjectTemplate
from .arduino_ide import ArduinoIDETemplate
from .platformio import PlatformIOTemplate
from .embed_pure import EmbedPureTemplate
from .arduino_library import ArduinoLibraryTemplate
from .template_creator import TemplateCreator
from .registry import TEMPLATES, get_template, list_templates, register_template

__all__ = [
    "ProjectTemplate",
    "ArduinoIDETemplate",
    "PlatformIOTemplate", 
    "EmbedPureTemplate",
    "ArduinoLibraryTemplate",
    "TemplateCreator",
    "TEMPLATES",
    "get_template",
    "list_templates",
    "register_template",
]
