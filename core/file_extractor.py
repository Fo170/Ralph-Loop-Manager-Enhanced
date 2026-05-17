"""Extraction de fichiers code depuis les réponses LLM."""
import re
from pathlib import Path
from typing import List, Tuple


class FileExtractor:
    """Extrait les fichiers code des réponses du LLM via 3 méthodes."""

    def __init__(self, file_patterns: List[str] = None):
        self.file_patterns = file_patterns or [".ino", ".cpp", ".h", ".c"]

    def extract(self, response: str) -> List[Tuple[str, str]]:
        """Tente d'extraire les fichiers par 3 méthodes successives.

        Args:
            response: Le texte brut de la réponse LLM.

        Returns:
            Liste de tuples (nom_fichier, contenu).
        """
        # Méthode 1 : Balises XML <file name="...">...</file>
        files = self._extract_xml(response)
        if files:
            return files

        # Méthode 2 : Blocs Markdown ```ino / ```cpp
        files = self._extract_markdown(response)
        if files:
            return files

        # Méthode 3 : Heuristique (détection setup/loop pour Arduino)
        files = self._extract_heuristic(response)
        if files:
            return files

        return []

    def _extract_xml(self, response: str) -> List[Tuple[str, str]]:
        """Extraction via balises XML <file name="...">."""
        pattern = r'<file\s+name="([^"]+)"\s*>(.*?)</file>'
        matches = re.findall(pattern, response, re.DOTALL)
        return [(name.strip(), content.strip()) for name, content in matches]

    def _extract_markdown(self, response: str) -> List[Tuple[str, str]]:
        """Extraction via blocs Markdown ```lang."""
        # Pattern pour ```ino, ```cpp, ```c, ```h
        pattern = r"```(ino|cpp|c|h)\s*\n(.*?)\n```"
        matches = re.findall(pattern, response, re.DOTALL)

        files = []
        for i, (lang, content) in enumerate(matches):
            # Déterminer l'extension
            ext = ".ino" if lang == "ino" else f".{lang}"
            # Chercher un nom de fichier dans le contexte précédent
            filename = self._find_filename_before(response, matches[i][0] if i > 0 else "")
            if not filename:
                filename = f"extracted_{i+1}{ext}"
            files.append((filename, content.strip()))
        return files

    def _extract_heuristic(self, response: str) -> List[Tuple[str, str]]:
        """Extraction heuristique pour code Arduino sans balises."""
        # Chercher void setup() et void loop()
        if "void setup()" in response and "void loop()" in response:
            # Extraire tout le bloc qui semble être du code
            start = response.find("void setup()")
            # Remonter pour trouver le début du fichier (includes, defines)
            lines = response[:start].split("\n")
            code_start = 0
            for i, line in enumerate(lines):
                if any(line.strip().startswith(x) for x in ["#include", "#define", "//", "/*", "const", "int", "float", "void", "class", "struct"]):
                    code_start = i

            code_lines = lines[code_start:] + response[start:].split("\n")
            # Trouver la fin (arrêter au premier double saut de ligne ou texte explicatif)
            code_content = "\n".join(code_lines)
            return [("sketch.ino", code_content.strip())]
        return []

    def _find_filename_before(self, response: str, marker: str) -> str:
        """Tente de trouver un nom de fichier mentionné avant un bloc de code."""
        # Chercher des patterns comme "fichier : nom.ino" ou "nom.ino"
        patterns = [
            r"(?:fichier|file|crée|nom)\s*[:=]\s*([\w\-\.]+\.(?:ino|cpp|c|h))",
            r"([\w\-\.]+\.(?:ino|cpp|c|h))",
        ]
        for pattern in patterns:
            match = re.search(pattern, response, re.IGNORECASE)
            if match:
                return match.group(1)
        return ""
