from pathlib import Path
from typing import List
from datetime import datetime


class ReadmeGenerator:
    def __init__(self, template):
        self.template = template
    
    def generate(self, project_path: Path, original_request: str, tasks: list, metadata: dict = None):
        """Genere un README.md adapte au type de projet."""
        
        sections = []
        metadata = metadata or {}
        project_name = metadata.get('project_name', 'Projet Ralph')
        
        # En-tete
        sections.append(f"# {project_name}")
        sections.append("")
        sections.append(f"> Genere automatiquement par **Ralph Loop Manager** le {datetime.now().strftime('%d/%m/%Y a %H:%M')}")
        sections.append("")
        
        # Description
        sections.append("## 📝 Description")
        sections.append("")
        sections.append(f"{original_request}")
        sections.append("")
        
        # Type de projet
        sections.append(f"**Type de projet :** {self.template.label}")
        sections.append("")
        
        # Statut des taches
        sections.append("## ✅ Taches realisees")
        sections.append("")
        
        # Separer les taches intermediaires et finale
        intermediate_tasks = [t for t in tasks if not t.get('is_final', False)]
        final_tasks = [t for t in tasks if t.get('is_final', False)]
        
        if intermediate_tasks:
            sections.append("### 🔧 Etapes intermediaires")
            for task in intermediate_tasks:
                status = "✅" if task.get("status") == "done" else "⏳"
                file_info = f" → `{task.get('output_file', 'N/A')}`"
                sections.append(f"- {status} **{task.get('id', '?')}** : {task.get('title', 'Sans titre')}{file_info}")
            sections.append("")
        
        if final_tasks:
            sections.append("### 🏁 Fichier final")
            for task in final_tasks:
                status = "✅" if task.get("status") == "done" else "⏳"
                file_info = f" → `{task.get('output_file', 'N/A')}`"
                sections.append(f"- {status} **{task.get('id', '?')}** : {task.get('title', 'Sans titre')}{file_info}")
            sections.append("")
        
        # Structure du projet
        sections.append("## 📁 Structure du projet")
        sections.append("")
        sections.append("```")
        self._add_tree(sections, project_path, prefix="")
        sections.append("```")
        sections.append("")
        
        # Sections specifiques au template
        sections.append("## 🔧 Informations specifiques")
        sections.append("")
        for section in self.template.get_readme_sections():
            formatted = section
            for key, value in metadata.items():
                formatted = formatted.replace("{" + key + "}", str(value))
            sections.append(formatted)
        sections.append("")
        
        # Fichiers source generes
        sections.append("## 📄 Fichiers source")
        sections.append("")
        
        # Fichiers intermediaires
        intermediate_files = list((project_path / "src" / "intermediate").glob("*")) if (project_path / "src" / "intermediate").exists() else []
        if intermediate_files:
            sections.append("### 🔧 Fichiers intermediaires (etapes de construction)")
            for f in sorted(intermediate_files):
                rel = f.relative_to(project_path)
                sections.append(f"- `{rel}`")
            sections.append("")
        
        # Fichiers finaux
        final_files = []
        for pattern in self.template.get_file_patterns():
            final_files.extend(project_path.glob(f"*{pattern}"))
            final_files.extend((project_path / "src").glob(f"*{pattern}"))
        
        # Filtrer les intermediaires
        final_files = [f for f in final_files if "intermediate" not in str(f)]
        
        if final_files:
            sections.append("### 🏁 Fichiers finaux")
            for f in sorted(set(final_files)):
                rel = f.relative_to(project_path)
                sections.append(f"- 🏁 `{rel}` **← RESULTAT FINAL**")
            sections.append("")
        else:
            sections.append("_Aucun fichier source detecte._")
            sections.append("")
        
        # Historique / meta
        sections.append("## 🏗️ Historique de generation")
        sections.append("")
        sections.append("| Iteration | Tache | Fichier | Final |")
        sections.append("|-----------|-------|---------|-------|")
        for task in tasks:
            file_name = task.get('output_file', 'N/A')
            is_final = "🏁 OUI" if task.get('is_final') else "Non"
            sections.append(f"| {task.get('id', '?')} | {task.get('title', '?')} | `{file_name}` | {is_final} |")
        sections.append("")
        
        # Footer
        sections.append("---")
        sections.append("")
        sections.append("*Projet genere avec [Ralph Loop Manager](https://github.com/Fo170/ralph-loop-manager)*")
        
        readme_path = project_path / "README.md"
        readme_path.write_text("\n".join(sections), encoding="utf-8")
        return readme_path
    
    def _add_tree(self, sections: List[str], path: Path, prefix: str, ignore: tuple = (".git", ".ralph", "__pycache__", ".pio", ".vscode")):
        """Ajoute l'arborescence en ASCII."""
        try:
            entries = sorted(
                [e for e in path.iterdir() if e.name not in ignore and not e.name.startswith('.')],
                key=lambda e: (e.is_file(), e.name.lower())
            )
        except PermissionError:
            return
            
        for i, entry in enumerate(entries):
            is_last = i == len(entries) - 1
            connector = "└── " if is_last else "├── "
            
            # Ajouter emoji si c'est un fichier final
            name = entry.name
            if entry.is_file() and "intermediate" not in str(entry):
                # Verifier si c'est dans src/ et pas dans intermediate/
                rel_path = entry.relative_to(path)
                if str(rel_path).startswith("src/") and not str(rel_path).startswith("src/intermediate/"):
                    name = f"🏁 {name}"
            
            sections.append(f"{prefix}{connector}{name}")
            if entry.is_dir():
                extension = "    " if is_last else "│   "
                self._add_tree(sections, entry, prefix + extension, ignore)