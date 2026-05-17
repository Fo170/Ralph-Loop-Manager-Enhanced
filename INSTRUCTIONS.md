# 📦 Ralph Loop Manager Enhanced (Multi-Template)

## 🎯 Qu'est-ce que c'est ?

Cette archive contient les nouveaux fichiers pour transformer **ralph-loop-manager** en application multi-templates.

## 📁 Contenu de l'archive

```
ralph-loop-manager-enhanced/
├── core/
│   ├── config.py                          ← Configuration (template par defaut)
│   ├── readme_generator.py                ← Generateur de README adaptatif
│   ├── ralph_loop.py                      ← Moteur Ralph modifie
│   └── project_templates/                 ← NOUVEAU DOSSIER
│       ├── __init__.py
│       ├── base_template.py               ← Classe de base abstraite
│       ├── arduino_ide.py                 ← Template Arduino IDE
│       ├── platformio.py                  ← Template PlatformIO
│       ├── embed_pure.py                  ← Template C pur + Makefile
│       ├── arduino_library.py             ← Template Librairie Arduino
│       ├── template_creator.py            ← Createur de templates par LLM
│       └── registry.py                    ← Registre des templates
├── gui/
│   └── main_window.py                     ← Interface modifiee
├── templates/
│   ├── arduino_ide_prompt.md              ← Prompt specifique Arduino IDE
│   ├── platformio_prompt.md               ← Prompt specifique PlatformIO
│   ├── embed_pure_prompt.md               ← Prompt specifique Embed C
│   ├── arduino_library_prompt.md          ← Prompt specifique Librairie
│   └── template_creator_prompt.md         ← Prompt pour creer des templates
└── INSTRUCTIONS.md                        ← Ce fichier
```

## 🚀 Installation

### Etape 1 : Sauvegarder ton projet actuel
```bash
cd ralph-loop-manager-enhanced
git add .
git commit -m "Sauvegarde avant multi-template"
```

### Etape 2 : Copier les nouveaux fichiers
```bash
# Depuis l'archive decompressee
cp -r core/project_templates/ ralph-loop-manager-enhanced/core/
cp core/readme_generator.py ralph-loop-manager-enhanced/core/
cp core/config.py ralph-loop-manager-enhanced/core/
cp core/ralph_loop.py ralph-loop-manager-enhanced/core/
cp gui/main_window.py ralph-loop-manager-enhanced/gui/
cp templates/*.md ralph-loop-manager-enhanced/templates/
```

### Etape 3 : Creer le dossier pour les templates personnalises
```bash
mkdir -p ralph-loop-manager-enhanced/custom_templates
```

### Etape 4 : Verifier les dependances
Aucune nouvelle dependance n'est requise. Les modules utilises sont deja dans la bibliotheque standard Python.

## 📋 Templates disponibles

| Template | Description | Fichiers generes |
|----------|-------------|------------------|
| **Arduino IDE** | Projet classique `.ino` | `src/*.ino` |
| **PlatformIO** | Projet VS Code + PlatformIO | `src/`, `lib/`, `include/`, `platformio.ini` |
| **Embed C pur** | C sans framework Arduino | `src/`, `inc/`, `Makefile` |
| **Librairie Arduino** | Librairie avec metadonnees | `.h`, `library.json`, `library.properties`, `examples/` |

## 🆕 Fonctionnalites

### 1. Selection du type de projet
Dans l'interface, un menu deroulant permet de choisir le template avant de lancer Ralph.

### 2. README.md auto-genere
Chaque projet genere un `README.md` adapte a son type :
- Sections specifiques au template
- Arborescence du projet
- Historique des iterations
- Instructions d'installation

### 3. Creation de templates par chat
Clique sur **"➕ Nouveau template"** pour creer un type de projet personnalise en discutant avec le LLM. Le template est sauvegarde dans `custom_templates/` et disponible apres redemarrage.

### 4. Metadonnees pour les librairies
Quand tu choisis **"Librairie Arduino"**, des champs apparaissent pour renseigner :
- Nom du projet
- Auteur
- Email
- Description

Ces infos sont injectees dans `library.properties` et `library.json`.

## ⚠️ Points d'attention

1. **Fichiers existants** : Les fichiers `core/ralph_loop.py`, `core/config.py`, `gui/main_window.py` sont ecrases. Si tu as fait des modifications personnelles, compare-les avant.

2. **Extraction de fichiers** : La logique d'extraction dans `ralph_loop.py` est simplifiee. Adapte-la si tu as une methode d'extraction plus sophistiquee dans ton projet actuel.

3. **Git** : La classe `RalphLoop` suppose que `git` est installe et accessible.

4. **Redemarrage** : Apres avoir cree un template personnalise, redemarre l'application pour le voir dans la liste.

## 🔧 Personnalisation

### Ajouter un template manuellement

1. Creer un fichier dans `core/project_templates/mon_template.py`
2. Heriter de `ProjectTemplate`
3. Implementer les 4 methodes abstraites
4. L'enregistrer dans `registry.py`

### Exemple minimal :
```python
from .base_template import ProjectTemplate

class MonTemplate(ProjectTemplate):
    name = "mon_template"
    label = "Mon Template"
    description = "Description..."

    def get_structure(self):
        return {"dirs": ["src"], "files": {}}

    def get_prompt_template(self):
        return "templates/mon_template_prompt.md"

    def get_file_patterns(self):
        return [".cpp", ".h"]

    def get_readme_sections(self):
        return ["## Ma section", "Contenu..."]
```

## 🐛 Debug

Si un template ne charge pas :
```python
# Dans un terminal Python
from core.project_templates.registry import list_templates
print(list_templates())  # Doit afficher tous les templates
```

---

**Bonne utilisation !** 🚀
