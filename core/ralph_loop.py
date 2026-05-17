import subprocess
import shutil
from pathlib import Path
from datetime import datetime

from .project_templates.registry import get_template
from .readme_generator import ReadmeGenerator
from .config import AUTO_GIT_COMMIT, AUTO_SNAPSHOT


class RalphLoop:
    """Moteur principal de generation de projet avec support multi-templates."""
    
    def __init__(self, project_path: Path, template_name: str = "arduino_ide", 
                 original_request: str = "", metadata: dict = None):
        self.project_path = Path(project_path)
        self.template = get_template(template_name)
        self.original_request = original_request
        self.metadata = metadata or {}
        self.tasks = []
        self.intermediate_dir = self.project_path / "src" / "intermediate"
        self.final_dir = self.project_path / "src"
        
        # Initialiser le projet
        self._init_project()
    
    def _init_project(self):
        """Cree la structure initiale du projet selon le template."""
        self.project_path.mkdir(parents=True, exist_ok=True)
        self.template.create_project_skeleton(self.project_path, self.metadata)
        
        # Creer le dossier pour les fichiers intermediaires
        self.intermediate_dir.mkdir(parents=True, exist_ok=True)
        
        # Initialiser git si pas deja fait
        git_dir = self.project_path / ".git"
        if not git_dir.exists() and AUTO_GIT_COMMIT:
            subprocess.run(["git", "init"], cwd=self.project_path, capture_output=True)
    
    def run_task(self, task_id: str, task_title: str, task_description: str, 
                 llm_client, existing_files: dict = None, is_final: bool = False):
        """Execute une tache de generation."""
        
        existing_files = existing_files or {}
        
        # Charger le prompt specifique au template
        prompt_template_path = Path(self.template.get_prompt_template())
        if prompt_template_path.exists():
            prompt_template = prompt_template_path.read_text(encoding="utf-8")
        else:
            prompt_template = "Generate code for the following task.\n\nTask: {{task_description}}"
        
        # Remplacer les placeholders
        prompt = prompt_template.replace("{{task_description}}", task_description)
        prompt = prompt.replace("{{existing_files}}", str(existing_files))
        
        # Ajouter les metadonnees specifiques
        for key, value in self.metadata.items():
            prompt = prompt.replace("{" + key + "}", str(value))
        
        # Indiquer si c'est la tache finale
        if is_final:
            prompt += "\n\n⚠️ CECI EST LA TACHE FINALE. Genere le code complet et final du projet."
        
        # Appel LLM
        response = llm_client.generate(prompt)
        
        # Extraire les fichiers
        extracted_files = self._extract_files(response)
        
        # Determiner le dossier cible (intermediaire ou final)
        target_dir = self.final_dir if is_final else self.intermediate_dir
        
        # Sauvegarder les fichiers
        saved_files = {}
        for file_name, content in extracted_files.items():
            # Si c'est intermediaire, prefixer avec l'ID de tache
            if not is_final:
                file_name = f"{task_id}_{file_name.replace('/', '_')}"
            
            file_path = target_dir / file_name
            file_path.parent.mkdir(parents=True, exist_ok=True)
            file_path.write_text(content, encoding="utf-8")
            saved_files[file_name] = str(file_path.relative_to(self.project_path))
        
        # Git commit
        if AUTO_GIT_COMMIT:
            self._git_commit(task_id, task_title)
        
        # Snapshot
        if AUTO_SNAPSHOT:
            self._create_snapshot(task_id)
        
        # Mettre a jour les taches
        self.tasks.append({
            "id": task_id,
            "title": task_title,
            "description": task_description,
            "status": "done",
            "is_final": is_final,
            "output_file": list(saved_files.values())[0] if saved_files else "N/A"
        })
        
        return saved_files
    
    def _extract_files(self, response: str) -> dict:
        """Extrait les fichiers depuis la reponse LLM."""
        import re
        files = {}
        
        # Methode 1: Balises XML
        xml_pattern = r'<file name="([^"]+)">(.*?)</file>'
        for match in re.finditer(xml_pattern, response, re.DOTALL):
            file_name = match.group(1)
            content = match.group(2).strip()
            files[file_name] = content
        
        # Methode 2: Markdown code blocks
        if not files:
            md_pattern = r'```(\w+)\n(.*?)```'
            for match in re.finditer(md_pattern, response, re.DOTALL):
                ext = match.group(1)
                content = match.group(2).strip()
                if ext in ["cpp", "c", "h", "ino"]:
                    files[f"main.{ext}"] = content
        
        return files
    
    def _git_commit(self, task_id: str, task_title: str):
        """Cree un commit git."""
        try:
            subprocess.run(["git", "add", "."], cwd=self.project_path, capture_output=True)
            subprocess.run(
                ["git", "commit", "-m", f"{task_id}: {task_title}"],
                cwd=self.project_path, capture_output=True
            )
        except Exception:
            pass
    
    def _create_snapshot(self, task_id: str):
        """Cree un snapshot horodate."""
        snapshot_dir = self.project_path / ".ralph" / "snapshots" / datetime.now().strftime("%Y%m%d-%H%M%S")
        snapshot_dir.mkdir(parents=True, exist_ok=True)
        
        src_dir = self.project_path / "src"
        if src_dir.exists():
            shutil.copytree(src_dir, snapshot_dir / "src", dirs_exist_ok=True)
    
    def generate_readme(self):
        """Genere le README final."""
        generator = ReadmeGenerator(self.template)
        return generator.generate(
            self.project_path,
            self.original_request,
            self.tasks,
            self.metadata
        )