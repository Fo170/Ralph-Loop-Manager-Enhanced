# 🚀 Ralph Loop Manager Enhanced (Multi-Template)

> Application desktop Python (PyQt6) qui orchestre un système de développement autonome par IA via LM Studio ou Ollama. **Multi-template, extensible, et maintenant avec création de templates par chat.**

Collez une demande, choisissez votre type de projet, cliquez sur **🚀 Lancer Ralph**, et obtenez un projet complet et structuré.

---

## ✨ Fonctionnalités

| Fonctionnalité | Description |
|---|---|
| **🎯 Décomposition auto** | Votre demande est découpée en micro-tâches ordonnées (`tasks.json`) |
| **🧠 Génération par itérations** | Chaque tâche est traitée en session fraîche par le LLM |
| **📦 Multi-templates** | 4 types de projet intégrés + création illimitée de templates personnalisés |
| **📄 Extraction auto** | Détection des fichiers dans les réponses LLM (XML / Markdown / heuristique) |
| **📝 README adaptatif** | README.md généré automatiquement, adapté au type de projet |
| **💾 Sauvegarde double** | Git commit + snapshot horodaté à chaque itération |
| **➕ Création de templates** | Discutez avec le LLM pour créer de nouveaux types de projet à la volée |
| **🏷️ Licences** | Choix MIT/GPL/Apache/etc. pour les librairies |
| **🔗 URL GitHub** | Lien repository injecté dans `library.json` et `library.properties` |

---

## 📋 Templates de projet disponibles

| Template | Description | Structure générée |
|---|---|---|
| **Arduino IDE** | Projet classique `.ino` | `src/*.ino` |
| **PlatformIO** | Projet VS Code avec PlatformIO | `src/`, `lib/`, `include/`, `test/`, `platformio.ini` |
| **Embed C pur** | C embarqué sans framework Arduino | `src/`, `inc/`, `Makefile` |
| **Librairie Arduino** | Librairie avec métadonnées | `.h`, `library.json`, `library.properties`, `examples/` |
| **🆕 Personnalisé** | Créé via le chat LLM | Selon vos besoins |

---

## 🏗️ Architecture

```
ralph-loop-manager-enhanced/
├── main.py                      # Point d'entrée GUI
├── core/
│   ├── config.py                # Configuration (URL LM Studio, template par défaut)
│   ├── lmstudio_client.py       # Client API LM Studio
│   ├── ticket_manager.py        # Création dossier projet horodaté
│   ├── task_decomposer.py       # Décomposition demande → tasks.json
│   ├── file_extractor.py        # Extraction fichiers depuis réponses LLM
│   ├── ralph_loop.py            # Moteur boucle Ralph (multi-template)
│   ├── readme_generator.py      # Génération README.md adaptatif
│   └── project_templates/       # 🆕 Système de templates
│       ├── base_template.py     # Classe abstraite
│       ├── arduino_ide.py       # Template Arduino IDE
│       ├── platformio.py        # Template PlatformIO
│       ├── embed_pure.py        # Template C pur + Makefile
│       ├── arduino_library.py   # Template Librairie Arduino
│       ├── template_creator.py  # 🆕 Créateur de templates par LLM
│       └── registry.py          # Registre + chargement dynamique
├── gui/
│   └── main_window.py           # Interface (sélection template + chat créateur)
├── templates/                   # Prompts spécifiques par template
│   ├── task_prompt.md           # Prompt générique de décomposition
│   ├── arduino_ide_prompt.md
│   ├── platformio_prompt.md
│   ├── embed_pure_prompt.md
│   ├── arduino_library_prompt.md
│   └── template_creator_prompt.md
├── custom_templates/            # 🆕 Templates créés par l'utilisateur (auto-généré)
├── projects/                    # Projets générés (créé automatiquement)
│   └── T-YYYYMMDD-HHMMSS-slug/
│       ├── README.md            # Documentation adaptée au template
│       ├── tasks.json           # Graphe de tâches
│       ├── src/                 # Code source généré
│       ├── platformio.ini       # (si PlatformIO)
│       ├── Makefile             # (si Embed pur)
│       ├── library.properties   # (si Librairie)
│       └── .ralph/              # Snapshots + debug
└── requirements.txt
```

---

## 🚀 Démarrage rapide

### Prérequis

- Python 3.8+
- LM Studio lancé avec le serveur API sur `localhost:1234`
- Un modèle code chargé (Qwen2.5-Coder, DeepSeek-Coder, etc.)
- Git (optionnel, pour les commits auto)

### Installation

```bash
# 1. Cloner
git clone https://github.com/Fo170/Ralph-Loop-Manager-Enhanced.git
cd ralph-loop-manager

# 2. Installer les dépendances
pip install -r requirements.txt

# 3. Créer le dossier pour les templates personnalisés
mkdir -p custom_templates

# 4. Lancer LM Studio
#    - Ouvrir LM Studio
#    - Onglet "Developer" → "Start Server" (port 1234)
#    - Charger un modèle code

# 5. Lancer Ralph
python main.py
```

---

## 🖥️ Utilisation

### Générer un projet

1. **Choisir le type de projet** dans le menu déroulant (Arduino IDE, PlatformIO, Embed C, Librairie...)
2. *(Si Librairie Arduino)* Renseigner les métadonnées :
   - 📛 Nom du projet
   - 👤 Auteur  
   - 📧 Email
   - 🔗 URL GitHub du repository
   - 🏷️ Licence (MIT, GPL-3.0, Apache-2.0, etc.)
   - 📝 Description courte
3. **Coller votre demande** dans la zone de texte
4. **Cliquer sur 🚀 Lancer Ralph**
5. Attendre la fin de la boucle (progression affichée en temps réel)
6. Consulter le projet dans `projects/T-.../`

### Créer un nouveau template

1. **Cliquer sur ➕ Nouveau template**
2. **Discuter avec le LLM** — il vous posera des questions sur :
   - Le nom technique (snake_case)
   - Le label affiché
   - La structure de dossiers/fichiers
   - Les extensions de fichiers source
   - Les spécificités du prompt LLM
   - Les sections README
3. **Cliquer sur ✅ Finaliser le template**
4. **Redémarrer Ralph** — le template apparaît dans la liste

---

## 🔄 Flux de fonctionnement

### 1. Sélection du template

L'utilisateur choisit un template dans le QComboBox. Le template définit :
- La structure initiale du projet (dossiers, fichiers de config)
- Le prompt spécifique envoyé au LLM
- Les patterns de fichiers attendus pour l'extraction
- Les sections du README auto-généré

### 2. Décomposition en micro-tâches

Le LLM génère un `tasks.json` avec 3 à 7 tâches ordonnées, adaptées au type de projet sélectionné.

### 3. Boucle Ralph — Itération par itération

```
🔄 Itération #1 — T1 : Setup structure
   → Appel LLM avec le prompt spécifique au template
   → Extraction fichier selon les patterns du template
   → Git commit + Snapshot
   → ✅ T1 done

🔄 Itération #2 — T2 : Lecture ADC
   → Appel LLM (session fraîche, contexte via fichiers)
   → Extraction fichier
   → Git commit + Snapshot
   → ✅ T2 done

🏁 Terminé !
   → README.md généré avec les sections spécifiques au template
```

**Principe clé :** Chaque itération utilise une **session fraîche**. Le LLM ne garde aucune mémoire entre les tâches. Tout le contexte passe par les fichiers (`tasks.json`, fichiers `src/` existants).

### 4. Extraction automatique des fichiers

| Méthode | Format attendu | Exemple |
|---|---|---|
| **1. Balises XML** | `<file name="nom.ino">...</file>` | Recommandé — le plus fiable |
| **2. Markdown** | `\`\`\`ino` ou `\`\`\`cpp` | Fallback |
| **3. Heuristique** | Détection selon le template | Dernier recours |

### 5. Sauvegarde double

| Type | Quand | Où |
|---|---|---|
| **Git commit** | Après chaque tâche validée | `.git/` |
| **Snapshot** | Après chaque itération | `.ralph/snapshots/YYYYMMDD-HHMMSS/` |

### 6. README final adaptatif

Un `README.md` est généré automatiquement avec :
- La demande originale
- Le type de projet utilisé
- La liste des tâches et leur statut
- L'arborescence du projet
- Les sections spécifiques au template (installation, compilation, etc.)
- L'historique des itérations

---

## 📁 Exemples de structure générée

### Projet Arduino IDE
```
projects/T-20260517-120345-voltmetre/
├── README.md
├── tasks.json
└── src/
    └── t1_setup.ino
```

### Projet PlatformIO
```
projects/T-20260517-120412-capteur-temp/
├── README.md
├── tasks.json
├── platformio.ini
├── src/
│   └── main.cpp
├── include/
└── lib/
```

### Projet Embed C pur
```
projects/T-20260517-120501-blink-led/
├── README.md
├── tasks.json
├── Makefile
├── src/
│   └── main.c
└── inc/
    └── main.h
```

### Librairie Arduino
```
projects/T-20260517-120623-ma-librairie/
├── README.md
├── tasks.json
├── MaLibrairie.h
├── MaLibrairie.cpp          # Optionnel
├── library.properties
├── library.json
├── keywords.txt
└── examples/
    └── BasicUsage/
        └── BasicUsage.ino
```

---

## ⚙️ Configuration

Modifiez `core/config.py` pour adapter à votre environnement :

```python
LM_STUDIO_URL = "http://localhost:1234/v1"    # URL du serveur LM Studio
DEFAULT_MODEL = "qwen/qwen2.5-coder-14b"       # Modèle par défaut
PROJECTS_DIR = Path("projects")                 # Dossier des projets générés
DEFAULT_PROJECT_TEMPLATE = "arduino_ide"        # Template par défaut
TEMPERATURE = 0.2                                # Température LLM
MAX_TOKENS = 4096                              # Tokens max par réponse
```

---

## 🔧 Créer un template manuellement

Pour les utilisateurs avancés, vous pouvez créer un template en Python pur :

```python
# core/project_templates/mon_template.py
from .base_template import ProjectTemplate

class MonTemplate(ProjectTemplate):
    name = "mon_template"
    label = "Mon Template"
    description = "Description de mon template"

    def get_structure(self):
        return {
            "dirs": ["src", "tests"],
            "files": {
                "config.ini": "[default]\nkey=value"
            }
        }

    def get_prompt_template(self):
        return "templates/mon_template_prompt.md"

    def get_file_patterns(self):
        return [".cpp", ".h"]

    def get_readme_sections(self):
        return [
            "## Installation",
            "Instructions spécifiques..."
        ]
```

Puis enregistrez-le dans `core/project_templates/registry.py`.

---

## ⚠️ Dépannage

| Problème | Cause | Solution |
|---|---|---|
| `Aucun fichier détecté` | Le LLM n'a pas respecté le format | Vérifiez `.ralph/debug_response.txt` et ajustez le prompt dans `templates/` |
| `ModuleNotFoundError` | Fichier manquant ou mauvais imports | Vérifiez que tous les fichiers `core/*.py` sont présents |
| Template introuvable | Mauvais nom ou non chargé | Vérifiez `custom_templates/` et redémarrez |
| `[Errno 17] Le fichier existe` | Snapshot qui tente de recréer un dossier existant | Mettez à jour `ralph_loop.py` |
| LM Studio ne répond pas | Serveur non démarré | Vérifiez que LM Studio est ouvert et que le serveur est actif sur le port 1234 |

---

## 🛠️ Stack technique

| Composant | Technologie |
|---|---|
| GUI | PyQt6 |
| API LLM | `requests` → API OpenAI-compatible LM Studio |
| Extraction fichiers | Regex (XML + Markdown + heuristique) |
| Snapshots | `shutil.copytree` + horodatage |
| Git | `subprocess` (`git` CLI) |
| Templates | Classes Python abstraites + registre dynamique |
| README | Génération markdown adaptative |

---

## 📝 Changelog

### v2.1.0 (2026-05-17)

- ✅ **URL GitHub configurable** : Champ dédié pour `library.properties` et `library.json`
- ✅ **Sélecteur de licence** : MIT, GPL-3.0, LGPL-3.0, Apache-2.0, BSD, Unlicense, Proprietary
- ✅ **Génération auto du fichier LICENSE** : Texte complet selon la licence choisie
- ✅ **Correction URL** : Plus d'concaténation bête du nom d'auteur
- ✅ **Emojis conservés** : 🏷️ 🔗 📛 👤 📧 dans l'interface

### v2.0.0 (2026-05-17)

- ✅ **Système multi-templates** : 4 templates intégrés (Arduino IDE, PlatformIO, Embed C, Librairie)
- ✅ **Template Librairie Arduino** : `library.json`, `library.properties`, `keywords.txt`, exemples
- ✅ **README adaptatif** : Généré automatiquement selon le type de projet
- ✅ **Création de templates par chat** : Dialogue LLM pour créer de nouveaux types de projet
- ✅ **Chargement dynamique** : Templates personnalisés dans `custom_templates/`
- ✅ **Métadonnées injectées** : Nom, auteur, description dans les fichiers de config

### v1.0.0 (2026-05-17)
Projet initial : https://github.com/Fo170/ralph-loop-manager

- ✅ Interface GUI minimaliste (PyQt6)
- ✅ Décomposition automatique en micro-tâches
- ✅ Boucle Ralph avec session fraîche
- ✅ Extraction multi-méthodes (XML / Markdown / Heuristique)
- ✅ Snapshots horodatés + Git commits
- ✅ README.md auto-généré
- ✅ Gestion des erreurs et debug

---

## 📚 Références

- Vidéo sur la boucle Ralph : [[YouTube](https://www.youtube.com/watch?v=2TLXsxkz0zI)]
- Repo original pomodoro-workshop : [[GitHub](https://github.com/chrismdp/pomodoro-workshop)]

---

## 📝 License

GNU General Public License v3.0
