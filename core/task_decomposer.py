"""Décompose une demande utilisateur en micro-tâches ordonnées."""
import json
import re
from pathlib import Path
from .lmstudio_client import LMStudioClient
from .config import TEMPLATES_DIR


class TaskDecomposer:
    """Décompose une demande en graphe de tâches via LLM."""

    SYSTEM_PROMPT = """Tu es un architecte logiciel expert en systèmes embarqués.
Tu dois décomposer une demande en 3 à 10 micro-tâches ordonnées.

Règles :
- Chaque tâche doit être réalisable en UNE SEULE itération LLM
- Les dépendances doivent former un DAG valide
- Les tâches doivent être une partie simple et élémentaire du projet global
- Le premier ID est T1, puis T2, etc.
- La priorité va de 1 (basse) à 10 (haute)

Réponds UNIQUEMENT avec un JSON valide au format :
{
  "tasks": [
    {
      "id": "T1",
      "title": "Titre court",
      "description": "Description détaillée de ce que le LLM doit faire",
      "priority_score": 10,
      "dependencies": [],
      "status": "pending"
    }
  ]
}"""

    def __init__(self, lm_client: LMStudioClient):
        self.lm_client = lm_client

    def decompose(self, request: str, template_name: str = "arduino_ide") -> list:
        """Décompose la demande en tâches.

        Args:
            request: La demande originale de l'utilisateur.
            template_name: Le type de projet choisi.

        Returns:
            Liste de dictionnaires représentant les tâches.
        """
        user_prompt = f"Type de projet : {template_name}\n\nDemande : {request}\n\nDécompose en tâches :"

        response = self.lm_client.chat([
            {"role": "system", "content": self.SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt}
        ])

        # Extraction du JSON
        json_match = re.search(r"```json\s*(.*?)\s*```", response, re.DOTALL)
        if json_match:
            json_str = json_match.group(1)
        else:
            # Essayer de trouver un JSON brut
            json_match = re.search(r'(\{\s*"tasks".*\})', response, re.DOTALL)
            if json_match:
                json_str = json_match.group(1)
            else:
                raise ValueError(f"Aucun JSON trouvé dans la réponse : {response[:200]}")

        try:
            data = json.loads(json_str)
            tasks = data.get("tasks", [])
            # Validation basique
            for task in tasks:
                task["status"] = "pending"
            return tasks
        except json.JSONDecodeError as exc:
            raise ValueError(f"JSON invalide : {json_str[:200]}") from exc
