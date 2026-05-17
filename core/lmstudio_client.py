"""Client API pour LM Studio (OpenAI-compatible)."""
import requests
from .config import LM_STUDIO_URL, DEFAULT_MODEL, TEMPERATURE, MAX_TOKENS


class LMStudioClient:
    """Client minimaliste pour communiquer avec LM Studio."""

    def __init__(self, base_url: str = LM_STUDIO_URL, model: str = DEFAULT_MODEL):
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.chat_url = f"{self.base_url}/chat/completions"

    def chat(self, messages: list, temperature: float = None, max_tokens: int = None) -> str:
        """Envoie une conversation au LLM et retourne la réponse texte.

        Args:
            messages: Liste de dicts {"role": "system|user|assistant", "content": "..."}
            temperature: Override de la température (optionnel)
            max_tokens: Override du nombre max de tokens (optionnel)

        Returns:
            Le contenu texte de la réponse du LLM.
        """
        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature if temperature is not None else TEMPERATURE,
            "max_tokens": max_tokens if max_tokens is not None else MAX_TOKENS,
            "stream": False,
        }

        try:
            response = requests.post(self.chat_url, json=payload, timeout=120)
            response.raise_for_status()
            data = response.json()
            return data["choices"][0]["message"]["content"]
        except requests.exceptions.ConnectionError as exc:
            raise RuntimeError(
                f"Impossible de se connecter à LM Studio sur {self.base_url}. "
                "Vérifiez que le serveur est démarré."
            ) from exc
        except KeyError as exc:
            raise RuntimeError(f"Réponse inattendue de LM Studio : {data}") from exc
