#!/usr/bin/env python3
"""
🚀 Ralph Loop Manager - Point d'entrée principal
Application desktop PyQt6 pour génération de projets embarqués par IA.
"""

import sys
import json
import re
from pathlib import Path

# S'assurer que le dossier courant est dans le PYTHONPATH
project_root = Path(__file__).parent.resolve()
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QLineEdit, QTextEdit, QPushButton, QComboBox,
    QProgressBar, QMessageBox, QDialog, QApplication,
    QFrame, QGridLayout, QGroupBox
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal, QTimer

from core.project_templates.registry import list_templates, get_template
from core.project_templates.template_creator import TemplateCreator
from core.ralph_loop import RalphLoop


# =============================================================================
# 🔧 CONFIGURATION DES BACKENDS
# =============================================================================

class LLMBackend:
    """Configuration d'un backend LLM."""
    
    def __init__(self, name, label, default_url, default_model):
        self.name = name
        self.label = label
        self.default_url = default_url
        self.default_model = default_model


BACKENDS = {
    "lm_studio": LLMBackend("lm_studio", "🖥️ LM Studio", "http://localhost:1234/v1", "qwen/qwen2.5-coder-14b"),
    "ollama": LLMBackend("ollama", "🦙 Ollama", "http://localhost:11434/v1", "qwen2.5-coder:14b"),
}


# =============================================================================
# 🌐 CLIENT LLM UNIVERSEL
# =============================================================================

class UniversalLLMClient:
    """Client universel pour LM Studio et Ollama."""
    
    def __init__(self, backend_name="lm_studio", url=None, model=None):
        self.backend = BACKENDS.get(backend_name, BACKENDS["lm_studio"])
        self.url = url or self.backend.default_url
        self.model = model or self.backend.default_model
        self.backend_name = backend_name
        
        import requests
        self.requests = requests
    
    def generate(self, prompt, temperature=0.2, max_tokens=4096):
        """Envoie un prompt au LLM et retourne la réponse."""
        try:
            response = self.requests.post(
                f"{self.url}/chat/completions",
                json={
                    "model": self.model,
                    "messages": [{"role": "user", "content": prompt}],
                    "temperature": temperature,
                    "max_tokens": max_tokens
                }
            )
            data = response.json()
            return data["choices"][0]["message"]["content"]
        except Exception as e:
            raise Exception(f"❌ Erreur {self.backend.label}: {str(e)}")
    
    def chat(self, messages, temperature=0.2, max_tokens=4096):
        """Chat avec historique de messages."""
        try:
            response = self.requests.post(
                f"{self.url}/chat/completions",
                json={
                    "model": self.model,
                    "messages": messages,
                    "temperature": temperature,
                    "max_tokens": max_tokens
                }
            )
            data = response.json()
            return data["choices"][0]["message"]["content"]
        except Exception as e:
            raise Exception(f"❌ Erreur {self.backend.label}: {str(e)}")
    
    def check_connection(self):
        """Vérifie la connexion et retourne les infos du modèle."""
        try:
            if self.backend_name == "ollama":
                response = self.requests.get(f"{self.url.replace('/v1', '')}/api/tags")
                data = response.json()
                models = data.get("models", [])
                if models:
                    model_id = models[0].get("name", "Inconnu")
                    return True, model_id
                return True, "Modèle disponible"
            else:
                response = self.requests.get(f"{self.url}/models")
                data = response.json()
                models = data.get("data", [])
                if models:
                    model_id = models[0].get("id", "Inconnu")
                    return True, model_id
                return True, "Modèle chargé"
        except Exception as e:
            return False, str(e)


# =============================================================================
# 🔍 VÉRIFICATEUR DE STATUT
# =============================================================================

class StatusChecker(QThread):
    """Thread pour vérifier le statut LLM en arrière-plan."""
    status_changed = pyqtSignal(bool, str)
    
    def __init__(self, llm_client, interval_ms=5000):
        super().__init__()
        self.llm_client = llm_client
        self.interval_ms = interval_ms
        self.running = True
    
    def run(self):
        while self.running:
            connected, info = self.llm_client.check_connection()
            self.status_changed.emit(connected, info)
            self.msleep(self.interval_ms)
    
    def stop(self):
        self.running = False


# =============================================================================
# 🔌 DIALOGUE DE CONNEXION
# =============================================================================

class ConnectionDialog(QDialog):
    """Dialogue pour configurer la connexion au backend LLM."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("🔌 Configuration de la connexion LLM")
        self.setMinimumSize(500, 300)
        
        layout = QVBoxLayout()
        
        # Sélection du backend
        backend_group = QGroupBox("🖥️ Backend LLM")
        backend_layout = QVBoxLayout()
        
        self.backend_combo = QComboBox()
        for key, backend in BACKENDS.items():
            self.backend_combo.addItem(backend.label, key)
        self.backend_combo.currentIndexChanged.connect(self._on_backend_changed)
        backend_layout.addWidget(QLabel("Choisir le backend :"))
        backend_layout.addWidget(self.backend_combo)
        
        backend_group.setLayout(backend_layout)
        layout.addWidget(backend_group)
        
        # Configuration URL et Modèle
        config_group = QGroupBox("⚙️ Configuration")
        config_layout = QGridLayout()
        
        config_layout.addWidget(QLabel("🔗 URL :"), 0, 0)
        self.url_input = QLineEdit()
        config_layout.addWidget(self.url_input, 0, 1)
        
        config_layout.addWidget(QLabel("🤖 Modèle :"), 1, 0)
        self.model_input = QLineEdit()
        config_layout.addWidget(self.model_input, 1, 1)
        
        config_group.setLayout(config_layout)
        layout.addWidget(config_group)
        
        # Infos
        self.info_label = QLabel()
        self.info_label.setWordWrap(True)
        self.info_label.setStyleSheet("color: #666; font-style: italic;")
        layout.addWidget(self.info_label)
        
        # Boutons
        btn_layout = QHBoxLayout()
        
        self.test_btn = QPushButton("🧪 Tester la connexion")
        self.test_btn.clicked.connect(self._test_connection)
        btn_layout.addWidget(self.test_btn)
        
        btn_layout.addStretch()
        
        self.ok_btn = QPushButton("✅ Connecter")
        self.ok_btn.clicked.connect(self.accept)
        btn_layout.addWidget(self.ok_btn)
        
        self.cancel_btn = QPushButton("❌ Annuler")
        self.cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(self.cancel_btn)
        
        layout.addLayout(btn_layout)
        
        # Résultat du test
        self.test_result = QLabel()
        self.test_result.setWordWrap(True)
        layout.addWidget(self.test_result)
        
        self.setLayout(layout)
        
        self._on_backend_changed()
    
    def _on_backend_changed(self):
        """Met à jour les champs quand le backend change."""
        backend_key = self.backend_combo.currentData()
        backend = BACKENDS.get(backend_key)
        
        if backend:
            self.url_input.setText(backend.default_url)
            self.model_input.setText(backend.default_model)
            self.info_label.setText(
                f"🖥️ Backend : {backend.label}\n"
                f"🔗 URL par défaut : {backend.default_url}\n"
                f"🤖 Modèle par défaut : {backend.default_model}"
            )
    
    def _test_connection(self):
        """Teste la connexion avec les paramètres saisis."""
        self.test_result.setText("🧪 Test en cours...")
        
        try:
            client = UniversalLLMClient(
                self.backend_combo.currentData(),
                self.url_input.text(),
                self.model_input.text()
            )
            connected, info = client.check_connection()
            
            if connected:
                self.test_result.setStyleSheet("color: #4CAF50;")
                self.test_result.setText(f"✅ Connexion réussie ! Modèle détecté : {info}")
            else:
                self.test_result.setStyleSheet("color: #f44336;")
                self.test_result.setText(f"❌ Échec de connexion : {info}")
        except Exception as e:
            self.test_result.setStyleSheet("color: #f44336;")
            self.test_result.setText(f"❌ {str(e)}")
    
    def get_config(self):
        """Retourne la configuration choisie."""
        return {
            "backend": self.backend_combo.currentData(),
            "url": self.url_input.text(),
            "model": self.model_input.text()
        }


# =============================================================================
# ➕ DIALOGUE DE CRÉATION DE TEMPLATE
# =============================================================================

class TemplateCreatorDialog(QDialog):
    """Dialogue pour créer un template via conversation avec le LLM."""
    
    def __init__(self, llm_client, parent=None):
        super().__init__(parent)
        self.llm_client = llm_client
        self.messages = []
        self.setWindowTitle("➕ Créer un nouveau template de projet")
        self.setMinimumSize(700, 600)
        
        layout = QVBoxLayout()
        
        instructions = QLabel(
            "📝 Décris le type de projet que tu veux créer.\n"
            "Ralph va te poser des questions précises pour construire le template."
        )
        instructions.setWordWrap(True)
        layout.addWidget(instructions)
        
        self.chat_history = QTextEdit()
        self.chat_history.setReadOnly(True)
        layout.addWidget(self.chat_history)
        
        self.input_field = QTextEdit()
        self.input_field.setPlaceholderText("Écris ta réponse ici...")
        self.input_field.setMaximumHeight(100)
        layout.addWidget(self.input_field)
        
        btn_layout = QHBoxLayout()
        
        self.send_btn = QPushButton("📤 Envoyer")
        self.send_btn.clicked.connect(self.send_message)
        btn_layout.addWidget(self.send_btn)
        
        self.finish_btn = QPushButton("✅ Finaliser le template")
        self.finish_btn.clicked.connect(self.finalize_template)
        self.finish_btn.setEnabled(False)
        self.finish_btn.setStyleSheet("background-color: #4CAF50; color: white;")
        btn_layout.addWidget(self.finish_btn)
        
        self.cancel_btn = QPushButton("❌ Annuler")
        self.cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(self.cancel_btn)
        
        layout.addLayout(btn_layout)
        self.setLayout(layout)
        
        self.system_prompt = TemplateCreator.SYSTEM_PROMPT
        self.messages.append({"role": "system", "content": self.system_prompt})
        
        welcome = (
            "👋 Salut ! Quel type de projet veux-tu créer ?\n"
            "(ex: projet Rust embarqué, librairie Python, firmware STM32, projet ESP-IDF...)"
        )
        self._add_message("🤖 Ralph", welcome)
    
    def _add_message(self, sender: str, text: str):
        color = "#2196F3" if "Ralph" in sender else "#4CAF50"
        self.chat_history.append(f'<b style="color:{color}">{sender}:</b> {text}\n')
    
    def send_message(self):
        user_msg = self.input_field.toPlainText().strip()
        if not user_msg:
            return
        
        self.messages.append({"role": "user", "content": user_msg})
        self._add_message("👤 Toi", user_msg)
        self.input_field.clear()
        
        self.send_btn.setEnabled(False)
        self.send_btn.setText("🧠 Réflexion...")
        
        try:
            response = self.llm_client.chat(self.messages)
            self.messages.append({"role": "assistant", "content": response})
            self._add_message("🤖 Ralph", response)
            
            trigger_words = ["finaliser", "toutes les informations", "tout ce qu'il faut", 
                           "générer le template", "clique sur"]
            if any(word in response.lower() for word in trigger_words):
                self.finish_btn.setEnabled(True)
                self._add_message("🤖 Ralph", "✅ Tu peux maintenant cliquer sur 'Finaliser le template'")
        except Exception as e:
            self._add_message("🤖 Ralph", f"❌ Erreur: {str(e)}")
        finally:
            self.send_btn.setEnabled(True)
            self.send_btn.setText("📤 Envoyer")
    
    def finalize_template(self):
        try:
            creator = TemplateCreator(self.llm_client)
            template_def = creator.create_template_from_chat(self.messages)
            
            QMessageBox.information(
                self, "✅ Template créé",
                f"Template '{template_def['name']}' créé avec succès !\n\n"
                f"🔄 Redémarre Ralph pour l'utiliser."
            )
            self.accept()
        except Exception as e:
            QMessageBox.critical(
                self, "❌ Erreur",
                f"Impossible de créer le template:\n{str(e)}"
            )


# =============================================================================
# ⚙️ WORKER RALPH
# =============================================================================

class RalphWorker(QThread):
    progress = pyqtSignal(str)
    finished_signal = pyqtSignal(bool, str)
    
    def __init__(self, project_path, template_name, request, llm_client, metadata=None):
        super().__init__()
        self.project_path = project_path
        self.template_name = template_name
        self.request = request
        self.llm_client = llm_client
        self.metadata = metadata or {}
    
    def run(self):
        try:
            self.progress.emit("🚀 Initialisation du projet...")
            ralph = RalphLoop(
                self.project_path,
                self.template_name,
                self.request,
                self.metadata
            )
            
            # Décomposition en tâches
            self.progress.emit("🧩 Décomposition en tâches...")
            from core.task_decomposer import TaskDecomposer
            decomposer = TaskDecomposer(self.llm_client)
            tasks = decomposer.decompose(self.request, self.template_name)
            
            # Sauvegarder tasks.json
            tasks_file = Path(self.project_path) / "tasks.json"
            tasks_file.write_text(json.dumps({"tasks": tasks}, indent=2), encoding="utf-8")
            
            # Boucle sur chaque tâche
            total = len(tasks)
            for i, task in enumerate(tasks):
                is_last = (i == total - 1)
                task_type = "🏁 FINALE" if is_last else f"🔧 intermédiaire {i+1}/{total-1}"
                self.progress.emit(f"[{task_type}] Tâche {task['id']}: {task['title']}")
                
                # Vérifier les dépendances
                deps = task.get("dependencies", [])
                if deps:
                    self.progress.emit(f"  ⏳ Attente dépendances: {deps}")
                
                # Générer le code pour cette tâche
                existing_files = self._get_existing_files(self.project_path)
                extracted = ralph.run_task(
                    task["id"],
                    task["title"],
                    task["description"],
                    self.llm_client,
                    existing_files,
                    is_final=is_last
                )
                
                location = "src/" if is_last else "src/intermediate/"
                self.progress.emit(f"  📄 Fichiers générés dans {location}: {list(extracted.keys())}")
            
            # Générer le README final
            self.progress.emit("📝 Génération du README...")
            ralph.generate_readme()
            
            self.finished_signal.emit(True, f"✅ Projet créé dans {self.project_path}")
        except Exception as e:
            self.finished_signal.emit(False, str(e))
    
    def _get_existing_files(self, project_path: str) -> dict:
        """Récupère les fichiers existants pour le contexte."""
        files = {}
        src_dir = Path(project_path) / "src"
        if src_dir.exists():
            for f in src_dir.rglob("*"):
                if f.is_file():
                    files[str(f.relative_to(project_path))] = f.read_text(encoding="utf-8")
        return files


# =============================================================================
# 🏠 FENÊTRE PRINCIPALE
# =============================================================================

class MainWindow(QMainWindow):
    """Fenêtre principale avec support multi-templates et multi-backends."""
    
    def __init__(self, llm_client):
        super().__init__()
        self.llm_client = llm_client
        self.setWindowTitle("🚀 Ralph Loop Manager - Multi-Template")
        self.setMinimumSize(900, 700)
        
        self._setup_ui()
        self._start_status_checker()
    
    def _setup_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)
        
        # ========== BARRE DE STATUT LLM ==========
        status_frame = QFrame()
        status_frame.setFrameShape(QFrame.Shape.StyledPanel)
        status_frame.setStyleSheet("""
            QFrame {
                background-color: #f5f5f5;
                border: 1px solid #ddd;
                border-radius: 6px;
                padding: 4px;
            }
        """)
        status_layout = QHBoxLayout(status_frame)
        status_layout.setContentsMargins(10, 5, 10, 5)
        
        # Icône et label statut
        self.status_icon = QLabel("⭕")
        self.status_icon.setStyleSheet("font-size: 14px; font-weight: bold;")
        status_layout.addWidget(self.status_icon)
        
        self.status_label = QLabel("🔍 Vérification de la connexion...")
        self.status_label.setStyleSheet("font-weight: bold;")
        status_layout.addWidget(self.status_label)
        
        status_layout.addStretch()
        
        # Backend
        self.status_backend = QLabel(f"[{self.llm_client.backend.label}]")
        self.status_backend.setStyleSheet("color: #666; font-size: 11px;")
        status_layout.addWidget(self.status_backend)
        
        status_layout.addSpacing(10)
        
        # URL
        self.status_url = QLabel(f"@{self.llm_client.url.replace('http://', '')}")
        self.status_url.setStyleSheet("color: #666; font-size: 11px;")
        status_layout.addWidget(self.status_url)
        
        status_layout.addSpacing(10)
        
        # Modèle
        self.status_model = QLabel("🤖 Modèle: --")
        self.status_model.setStyleSheet("color: #666; font-size: 11px;")
        status_layout.addWidget(self.status_model)
        
        status_layout.addSpacing(10)
        
        # Bouton config
        self.config_btn = QPushButton("⚙️ Config")
        self.config_btn.setStyleSheet("font-size: 10px; padding: 2px 8px;")
        self.config_btn.clicked.connect(self._open_connection_dialog)
        status_layout.addWidget(self.config_btn)
        
        layout.addWidget(status_frame)
        # ================================================
        
        title = QLabel("🚀 Ralph Loop Manager")
        title.setStyleSheet("font-size: 24px; font-weight: bold; color: #2196F3;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)
        
        template_layout = QHBoxLayout()
        template_layout.addWidget(QLabel("📦 Type de projet :"))
        
        self.template_combo = QComboBox()
        templates = list_templates()
        for name, label in templates.items():
            self.template_combo.addItem(label, name)
        self.template_combo.currentIndexChanged.connect(self._on_template_changed)
        template_layout.addWidget(self.template_combo)
        
        self.new_template_btn = QPushButton("➕ Nouveau template")
        self.new_template_btn.setStyleSheet("background-color: #FF9800; color: white;")
        self.new_template_btn.clicked.connect(self._open_template_creator)
        template_layout.addWidget(self.new_template_btn)
        
        template_layout.addStretch()
        layout.addLayout(template_layout)
        
        self.template_desc = QLabel()
        self.template_desc.setWordWrap(True)
        self.template_desc.setStyleSheet("color: #666; font-style: italic;")
        layout.addWidget(self.template_desc)
        self._on_template_changed()
        
        # ========== MÉTADONNÉES LIBRAIRIE ARDUINO ==========
        self.meta_group = QWidget()
        meta_layout = QVBoxLayout(self.meta_group)
        meta_layout.setContentsMargins(0, 0, 0, 0)
        
        # 📛 Nom du projet
        self.meta_name = QLineEdit()
        self.meta_name.setPlaceholderText("📛 Nom du projet (ex: Capteurs_18B20_18S20)")
        meta_layout.addWidget(QLabel("📛 Nom du projet :"))
        meta_layout.addWidget(self.meta_name)
        
        # 👤 Auteur
        self.meta_author = QLineEdit()
        self.meta_author.setPlaceholderText("👤 Auteur (ex: FOURNET Olivier)")
        meta_layout.addWidget(QLabel("👤 Auteur :"))
        meta_layout.addWidget(self.meta_author)
        
        # 📧 Email
        self.meta_email = QLineEdit()
        self.meta_email.setPlaceholderText("📧 Email (ex: olivier@example.com)")
        meta_layout.addWidget(QLabel("📧 Email :"))
        meta_layout.addWidget(self.meta_email)
        
        # 🔗 URL GitHub (NOUVEAU)
        self.meta_github_url = QLineEdit()
        self.meta_github_url.setPlaceholderText("🔗 URL GitHub (ex: https://github.com/Fo170/Capteurs_18B20_18S20)")
        meta_layout.addWidget(QLabel("🔗 URL GitHub du repository :"))
        meta_layout.addWidget(self.meta_github_url)
        
        # 🏷️ Licence (NOUVEAU)
        from core.project_templates.arduino_library import ArduinoLibraryTemplate
        self.meta_license = QComboBox()
        for key, label in ArduinoLibraryTemplate.LICENSES.items():
            self.meta_license.addItem(f"🏷️ {label}", key)
        meta_layout.addWidget(QLabel("🏷️ Licence :"))
        meta_layout.addWidget(self.meta_license)
        
        # 📝 Description courte
        self.meta_desc = QLineEdit()
        self.meta_desc.setPlaceholderText("📝 Description courte")
        meta_layout.addWidget(QLabel("📝 Description :"))
        meta_layout.addWidget(self.meta_desc)
        
        layout.addWidget(self.meta_group)
        self.meta_group.hide()
        
        layout.addWidget(QLabel("📝 Décris ton projet :"))
        self.request_input = QTextEdit()
        self.request_input.setPlaceholderText(
            "Ex: Crée un voltmètre Arduino sur l'entrée A0 avec affichage LCD I2C..."
        )
        self.request_input.setMinimumHeight(120)
        layout.addWidget(self.request_input)
        
        self.launch_btn = QPushButton("🚀 Lancer Ralph")
        self.launch_btn.setStyleSheet(
            "background-color: #4CAF50; color: white; font-size: 16px; padding: 10px;"
        )
        self.launch_btn.clicked.connect(self._launch_ralph)
        layout.addWidget(self.launch_btn)
        
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        layout.addWidget(self.progress_bar)
        
        self.log_output = QTextEdit()
        self.log_output.setReadOnly(True)
        self.log_output.setPlaceholderText("📋 Logs de génération...")
        layout.addWidget(self.log_output)
    
    def _start_status_checker(self):
        """Démarre la vérification périodique du statut LLM."""
        self.status_checker = StatusChecker(self.llm_client, interval_ms=5000)
        self.status_checker.status_changed.connect(self._update_status)
        self.status_checker.start()
        
        # Vérification immédiate
        QTimer.singleShot(100, self._check_status_now)
    
    def _check_status_now(self):
        """Vérifie immédiatement le statut."""
        connected, info = self.llm_client.check_connection()
        self._update_status(connected, info)
    
    def _update_status(self, connected: bool, info: str):
        """Met à jour l'affichage du statut."""
        if connected:
            self.status_icon.setText("✅")
            self.status_icon.setStyleSheet("font-size: 14px; font-weight: bold; color: #4CAF50;")
            self.status_label.setText(f"{self.llm_client.backend.label} connecté")
            self.status_label.setStyleSheet("font-weight: bold; color: #4CAF50;")
            self.status_model.setText(f"🤖 Modèle: {info}")
            self.launch_btn.setEnabled(True)
        else:
            self.status_icon.setText("❌")
            self.status_icon.setStyleSheet("font-size: 14px; font-weight: bold; color: #f44336;")
            self.status_label.setText(f"{self.llm_client.backend.label} déconnecté")
            self.status_label.setStyleSheet("font-weight: bold; color: #f44336;")
            self.status_model.setText("🤖 Modèle: --")
            self.launch_btn.setEnabled(False)
    
    def _open_connection_dialog(self):
        """Ouvre le dialogue de configuration de connexion."""
        dialog = ConnectionDialog(self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            config = dialog.get_config()
            
            # Créer nouveau client
            self.llm_client = UniversalLLMClient(
                config["backend"],
                config["url"],
                config["model"]
            )
            
            # Mettre à jour l'affichage
            self.status_backend.setText(f"[{self.llm_client.backend.label}]")
            self.status_url.setText(f"@{self.llm_client.url.replace('http://', '')}")
            
            # Redémarrer le checker
            self.status_checker.stop()
            self.status_checker.wait(1000)
            self._start_status_checker()
    
    def closeEvent(self, event):
        """Arrête proprement le thread de vérification."""
        if hasattr(self, 'status_checker'):
            self.status_checker.stop()
            self.status_checker.wait(1000)
        event.accept()
    
    def _on_template_changed(self):
        template_name = self.template_combo.currentData()
        try:
            template = get_template(template_name)
            self.template_desc.setText(f"{template.description}")
            
            if template_name == "arduino_library":
                self.meta_group.show()
            else:
                self.meta_group.hide()
        except Exception:
            self.template_desc.setText("")
    
    def _open_template_creator(self):
        dialog = TemplateCreatorDialog(self.llm_client, self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.template_combo.clear()
            templates = list_templates()
            for name, label in templates.items():
                self.template_combo.addItem(label, name)
    
    def _launch_ralph(self):
        request = self.request_input.toPlainText().strip()
        if not request:
            QMessageBox.warning(self, "⚠️ Attention", "Décris d'abord ton projet !")
            return
        
        template_name = self.template_combo.currentData()
        
        metadata = {}
        if self.meta_name.isVisible():
            license_key = self.meta_license.currentData() if self.meta_license.count() > 0 else "MIT"
            github_url = self.meta_github_url.text().strip()
            
            metadata = {
                "project_name": self.meta_name.text() or "MaLibrairie",
                "author": self.meta_author.text() or "Auteur",
                "email": self.meta_email.text() or "email@example.com",
                "github_url": github_url,
                "license": license_key,
                "short_description": self.meta_desc.text() or "Description de la librairie",
                "long_description": request,
            }
        
        from core.ticket_manager import create_project_folder
        project_path = create_project_folder(request)
        
        self.worker = RalphWorker(project_path, template_name, request, self.llm_client, metadata)
        self.worker.progress.connect(self._log_progress)
        self.worker.finished_signal.connect(self._on_finished)
        
        self.launch_btn.setEnabled(False)
        self.progress_bar.setVisible(True)
        self.progress_bar.setRange(0, 0)
        self.worker.start()
    
    def _log_progress(self, message: str):
        self.log_output.append(message)
    
    def _on_finished(self, success: bool, message: str):
        self.launch_btn.setEnabled(True)
        self.progress_bar.setVisible(False)
        
        if success:
            QMessageBox.information(self, "✅ Terminé", message)
        else:
            QMessageBox.critical(self, "❌ Erreur", message)


# =============================================================================
# 🎯 POINT D'ENTRÉE
# =============================================================================

def main():
    app = QApplication(sys.argv)
    
    # Demander la configuration de connexion au démarrage
    dialog = ConnectionDialog()
    
    # Pré-remplir avec les valeurs par défaut
    if dialog.exec() != QDialog.DialogCode.Accepted:
        sys.exit(0)
    
    config = dialog.get_config()
    llm_client = UniversalLLMClient(
        config["backend"],
        config["url"],
        config["model"]
    )
    
    # Vérifier la connexion
    connected, info = llm_client.check_connection()
    if not connected:
        reply = QMessageBox.question(
            None, "⚠️ Connexion non établie",
            f"Impossible de se connecter à {llm_client.backend.label}:\n{info}\n\n"
            f"Voulez-vous quand même continuer ?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if reply == QMessageBox.StandardButton.No:
            sys.exit(1)
    
    window = MainWindow(llm_client)
    window.show()
    
    sys.exit(app.exec())


if __name__ == "__main__":
    main()